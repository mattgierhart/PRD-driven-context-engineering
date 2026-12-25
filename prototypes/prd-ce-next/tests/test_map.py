"""Tests for the product map: the script, the page it writes, and the promises its front door makes.

The map must never score the project, never edit a record, and never let a record's text break the page.

@verifies P6-017 (prototype: the product map, "see your whole product")

Run: python3 -m pytest prototypes/prd-ce-next/tests -q
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from graph_helpers import AFTER, HEALTHY, PLUGIN, render, write_graph

SKILL = PLUGIN / "skills" / "map"
SCRIPT = SKILL / "scripts" / "product_map.py"
CHECK_SCRIPTS = PLUGIN / "skills" / "check" / "scripts"


def load(name: str, path: Path):
    """A script as a module, leaving no __pycache__ in the skill folder it ships from."""
    sys.path.insert(0, str(path.parent))
    was, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(str(path.parent))
        sys.dont_write_bytecode = was


pm = load("map_product_map", SCRIPT)


def run(*args) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8")


def project(tmp_path: Path, records=None, code=None) -> Path:
    root = tmp_path / "project"
    (root / "SoT").mkdir(parents=True)
    (root / "PRD.md").write_text("# PRD: Menu screens (test)\n", encoding="utf-8")
    write_graph(root, copy.deepcopy(HEALTHY) if records is None else records)
    for rel, text in (code or {}).items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


def by_id(data: dict) -> dict:
    return {n["id"]: n for n in data["nodes"]}


def files_under(root: Path, leave_out: Path) -> dict:
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and leave_out not in p.parents}


# ----------------------------------------------------------------------------- what goes on the map


def test_every_record_lands_in_its_layer(tmp_path):
    data = pm.build_map(project(tmp_path))
    nodes = by_id(data)
    assert set(HEALTHY) <= set(nodes)
    want = {"PER-001": "experience", "UJ-001": "experience", "CFD-001": "customers", "CFD-013": "offer",
            "FEA-001": "offer", "BR-001": "market", "BR-002": "market", "TECH-001": "build", "EPIC-01": "build",
            "TEST-001": "build", "KPI-001": "learning", "CFD-015": "learning", "CFD-016": "learning",
            "CFD-018": "learning", "LL-001": "learning"}
    assert {rid: nodes[rid]["layer"] for rid in want} == want
    assert [layer["key"] for layer in data["layers"]] == [key for key, _, _ in pm.LAYERS]
    assert sum(data["summary"]["layers"].values()) == len(HEALTHY)


def test_a_choice_shows_the_evidence_behind_it_and_never_a_score(tmp_path):
    nodes = pm.build_map(project(tmp_path))["nodes"]
    choices = [n for n in nodes if n["kind"] in ("intent", "decision")]
    assert {n["id"] for n in choices} >= {"PER-001", "KPI-001", "FEA-001", "UJ-001", "BR-001", "TECH-001"}
    for n in choices:
        assert "confidence" not in n and "earned" not in n, n["id"]
        assert re.match(r"(evidence behind it [0-5]/5 \(|no evidence behind it)", n["behind"]), n["id"]
    scored = [n for n in nodes if n["kind"] in ("evidence", "claim")]
    assert scored and all(isinstance(n["confidence"], int) and "behind" not in n for n in scored)


def test_an_older_record_without_a_type_is_placed_by_its_prefix(tmp_path):
    records = copy.deepcopy(HEALTHY)
    records["SCR-001"] = {"fields": {"Status": "Accepted"}, "links": ["requires → FEA-001"], "sections": {}}
    data = pm.build_map(project(tmp_path, records))
    assert by_id(data)["SCR-001"]["layer"] == "experience"
    assert "screen" not in {m["label"] for m in data["summary"]["missing"]}


def test_rests_on_runs_the_way_check_reads_it(tmp_path):
    findings = load("check_findings", CHECK_SCRIPTS / "findings.py")
    assert pm.RESTS_ON_TARGET == findings.RESTS_ON_TARGET
    assert pm.RESTS_ON_SOURCE == findings.RESTS_ON_SOURCE
    data = pm.build_map(project(tmp_path))
    links = data["links"]
    resting = pm.dependents({n["id"] for n in data["nodes"]}, links)
    # Evidence supports the value, the feature derives from the value, the epic and a test rest on the feature.
    assert {"CFD-013", "FEA-001", "UJ-001", "EPIC-01", "TEST-001"} <= resting["CFD-002"]
    assert "CFD-002" not in resting["FEA-001"]
    assert by_id(data)["CFD-002"]["rests"] == len(resting["CFD-002"])


def test_a_retired_record_is_drawn_but_not_counted(tmp_path):
    records = copy.deepcopy(HEALTHY)
    records["CFD-020"] = copy.deepcopy(records["CFD-002"])
    records["CFD-020"]["fields"]["Status"] = "Superseded"
    data = pm.build_map(project(tmp_path, records))
    node = by_id(data)["CFD-020"]
    assert node["active"] is False and node["rests"] == 0
    assert data["summary"]["records"] == len(HEALTHY)


def test_what_is_not_recorded_names_who_writes_it(tmp_path):
    missing = pm.build_map(project(tmp_path))["summary"]["missing"]
    assert {(m["label"], m["verb"]) for m in missing} == {  # the healthy graph holds no Explore research
        ("interview", "explore"), ("competitor", "explore"), ("landscape", "explore"),
        ("pricing", pm.pricing_verb()), ("positioning", None), ("screen", None), ("code", "build")}
    assert all(verb in {"explore", "shape", "decide", "build", "learn", None} for _, _, verb in pm.EXPECTED)


def test_a_price_goes_to_decide_once_its_rules_know_the_pricing_kind(tmp_path, monkeypatch):
    knows = pm.pricing_verb() == "decide"  # true once Decide's pricing playbook is in
    assert ("market", "pricing", pm.pricing_verb()) in pm.EXPECTED
    monkeypatch.setattr(pm.sg, "RULE_KINDS", ("Product Type", "Target", "Pricing", "Policy"), raising=False)
    assert pm.pricing_verb() == "decide"
    monkeypatch.setattr(pm.sg, "RULE_KINDS", ("Product Type", "Target", "Policy"), raising=False)
    assert pm.pricing_verb() is None
    monkeypatch.undo()
    records = copy.deepcopy(HEALTHY)  # a Pricing rule fills the hole only where the rules know that kind
    records["BR-003"] = copy.deepcopy(records["BR-002"])
    records["BR-003"]["fields"]["Kind"] = "Pricing"
    labels = {m["label"] for m in pm.build_map(project(tmp_path, records))["summary"]["missing"]}
    assert ("pricing" in labels) is not knows and "positioning" in labels


# ----------------------------------------------------------------------------- code that names a record


CODE = {
    "src/cards.py": '"""Cards.\n\n@implements FEA-001 (the whole module)\n"""\n\nimport json\n\n\n'
                    "# @implements FEA-001\n@cached\ndef swap(menu, old, new):\n    return menu\n\n\n"
                    "def page(dishes):\n    \"\"\"@implements FEA-001, UJ-001\"\"\"\n    return ''\n",
    "web/app.ts": "// @implements FEA-999 (gone)\nexport async function load() {}\n",
    "tests/test_cards.py": "class SwapTest:\n    # @verifies UJ-001\n    def test_one(self):\n        pass\n",
    "node_modules/lib/index.js": "// @implements FEA-001\nfunction vendored() {}\n",
    ".venv/x.py": "# @implements FEA-001\ndef hidden(): pass\n",
    "SoT/notes.py": "# @implements FEA-001\ndef among_records(): pass\n",
}


def test_tagged_code_joins_the_map(tmp_path):
    data = pm.build_map(project(tmp_path, code=CODE))
    code = {n["id"]: n for n in data["nodes"] if n["type"] == "code"}
    assert set(code) == {"code:src/cards.py", "code:src/cards.py#swap", "code:src/cards.py#page",
                         "code:web/app.ts#load", "code:tests/test_cards.py#test_one"}
    links = {(l["source"], l["predicate"], l["target"]) for l in data["links"] if l["source"].startswith("code:")}
    assert links == {("code:src/cards.py", "implements", "FEA-001"), ("code:src/cards.py#swap", "implements", "FEA-001"),
                     ("code:src/cards.py#page", "implements", "FEA-001"), ("code:src/cards.py#page", "implements", "UJ-001"),
                     ("code:tests/test_cards.py#test_one", "verifies", "UJ-001")}
    s = data["summary"]
    assert s["code_names_unknown"] == [{"file": "web/app.ts", "line": 1, "id": "FEA-999"}]
    assert s["features_without_code"] == [] and s["code_units"] == 5 and not s["no_code_yet"]
    assert "code" not in {m["label"] for m in s["missing"]}


def test_no_code_yet_is_said_once_not_per_feature(tmp_path):
    s = pm.build_map(project(tmp_path))["summary"]
    assert s["no_code_yet"] and s["features_without_code"] == []


def test_a_feature_with_no_code_is_a_gap_once_code_exists(tmp_path):
    records = copy.deepcopy(HEALTHY)
    records["FEA-002"] = copy.deepcopy(records["FEA-001"])
    s = pm.build_map(project(tmp_path, records, {"src/a.py": "# @implements FEA-001\ndef a(): pass\n"}))["summary"]
    assert s["features_without_code"] == ["FEA-002"]
    assert "FEA-002" in s["untested"] and "FEA-001" not in s["untested"]


# ----------------------------------------------------------------------------- writing


def test_writes_three_files_and_touches_no_record(tmp_path):
    root = project(tmp_path, code={"src/a.py": "# @implements FEA-001\ndef a(): pass\n"})
    out = root / "product-map"
    before = files_under(root, out)
    result = run("--repo", root)
    assert result.returncode == 0, result.stderr
    assert sorted(p.name for p in out.iterdir()) == sorted(pm.FILES)
    assert files_under(root, out) == before
    assert "Nothing in the records was changed." in result.stdout
    assert not list(SKILL.rglob("__pycache__"))


def test_the_same_records_draw_the_same_files(tmp_path):
    root = project(tmp_path, code=CODE)
    run("--repo", root, "--out", tmp_path / "one")
    run("--repo", root, "--out", tmp_path / "two")
    for name in pm.FILES:
        assert (tmp_path / "one" / name).read_bytes() == (tmp_path / "two" / name).read_bytes(), name


def test_it_refuses_to_write_among_the_records(tmp_path):
    root = project(tmp_path)
    for out in (root, root / "SoT", root / "SoT" / "map"):
        result = run("--repo", root, "--out", out)
        assert result.returncode == 2 and "among the records" in result.stderr, out
    assert not (root / "SoT" / "map").exists()


def test_a_title_cannot_break_out_of_the_page(tmp_path):
    records = copy.deepcopy(HEALTHY)
    root = project(tmp_path, records)
    path = root / "SoT" / "SoT.customer_feedback.md"
    path.write_text(path.read_text(encoding="utf-8").replace(
        "Title of CFD-001", "Pain</script><script>alert(1)</script> <!-- \u2028"), encoding="utf-8")
    run("--repo", root)
    html = (root / "product-map" / "product-map.html").read_text(encoding="utf-8")
    script = html.split("const DATA = ", 1)[1].split(";\nconst NS", 1)[0]
    assert "<" not in script and "\u2028" not in script
    assert html.count("</script>") == 1
    data = json.loads(script)
    assert by_id(data)["CFD-001"]["title"].startswith("Pain</script><script>")


def test_a_new_project_gets_a_map_of_what_is_not_recorded(tmp_path):
    root = tmp_path / "new"
    (root / "SoT").mkdir(parents=True)
    result = run("--repo", root, "--json")
    assert result.returncode == 0, result.stderr
    assert "No records yet" in result.stdout
    summary = json.loads(result.stdout[result.stdout.index("{"):])
    assert summary["records"] == 0 and len(summary["missing"]) == len(pm.EXPECTED)
    report = (root / "product-map" / "PRODUCT_MAP.md").read_text(encoding="utf-8")
    assert "Plan against code" not in report and "No records yet" in report


def test_the_report_gives_no_score_and_no_verdict(tmp_path):
    root = project(tmp_path, code=CODE)
    run("--repo", root)
    report = (root / "product-map" / "PRODUCT_MAP.md").read_text(encoding="utf-8")
    assert not re.search(r"\d\s*%|\b(PASS|WARN|BLOCK)\b|readiness|complete\b", report)
    assert "evidence behind it" in report and "FEA-999, which no record holds" in report
    assert "—" not in report


def test_the_example_project(tmp_path):
    result = run("--repo", AFTER, "--out", tmp_path / "map", "--json")
    assert result.returncode == 0, result.stderr
    summary = json.loads(result.stdout[result.stdout.index("{"):])
    assert summary["records"] == 13 and summary["code_units"] == 0 and not summary["plan_started"]
    assert summary["weak_claims"] and summary["hubs"]
    assert {"product type", "target", "feature"} <= {m["label"] for m in summary["missing"]}
    assert not (AFTER / "product-map").exists()


@pytest.mark.skipif(not shutil.which("node"), reason="needs node with playwright to load the page")
def test_the_page_loads_without_a_script_error(tmp_path):
    root = project(tmp_path, code=CODE)
    run("--repo", root)
    probe = tmp_path / "probe.js"
    probe.write_text("""
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { console.log('SKIP'); process.exit(0); }
(async () => {
  const browser = await chromium.launch(); const page = await browser.newPage(); const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('file://' + process.argv[2]);
  await page.click('button.idlink >> nth=0');
  const chips = await page.locator('.chip').count(), detail = await page.locator('#detail .title').count();
  console.log(JSON.stringify({ errors, chips, detail })); await browser.close();
})();
""", encoding="utf-8")
    out = subprocess.run(["node", str(probe), str(root / "product-map" / "product-map.html")], capture_output=True,
                         text=True, timeout=120).stdout.strip()
    if out == "SKIP" or not out:
        pytest.skip("playwright is not installed for node")
    assert json.loads(out.splitlines()[-1]) == {"errors": [], "chips": 6, "detail": 1}


# ----------------------------------------------------------------------------- the front door


def test_the_front_door_costs_nothing_until_it_is_called():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    front = text.split("---", 2)[1]
    assert re.search(r"^disable-model-invocation: true$", front, re.M)
    assert re.search(r"^disallowed-tools: Edit Write NotebookEdit$", front, re.M)
    assert 'python3 "${CLAUDE_SKILL_DIR}/scripts/product_map.py"' in text
    assert "Nothing in the records was changed." in text
    assert pm.TEMPLATE.is_file() and "/*DATA*/null" in pm.TEMPLATE.read_text(encoding="utf-8")


def test_the_front_door_and_the_script_name_the_same_holes():
    text = " ".join((SKILL / "SKILL.md").read_text(encoding="utf-8").split())
    no_type = [label for _, label, verb in pm.EXPECTED if verb is None]
    assert no_type == (["pricing"] if pm.pricing_verb() is None else []) + ["positioning", "screen"]
    assert ('Positioning, screens and whatever else the report lists as "no record type yet" have no record '
            "type in this release") in text and '"no record type yet"' in pm.Path(pm.__file__).read_text()
