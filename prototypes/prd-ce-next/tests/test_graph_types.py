"""Tests for the six-verb record types, checks, gaps and homes in shared/scripts/sot_graph.py.

@verifies P6-015 (prototype: record types, checks and gaps for all six verbs)
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest

from graph_helpers import AFTER, HEALTHY, bend, check, run, sg, write_graph

TODAY = "2027-04-01"


def found(root, rule, *ids):
    return [f for f in check(root, *ids) if f.rule == rule]


# ----------------------------------------------------------------------------- checks


def test_every_type_in_the_healthy_graph_passes(tmp_path):
    root = write_graph(tmp_path, HEALTHY)
    assert [f for f in check(root) if f.severity != "info"] == []
    covered = {r.spec.name for r in sg.load_graph(root).records.values() if r.spec}
    assert {t.name for t in sg.TYPES.values() if t.verb != "explore"} <= covered


# (rule, record that breaks it, the change). The healthy graph above is the passing case for each.
BROKEN = [
    ("missing-field", "FEA-001", dict(drop="Class")),
    ("missing-field", "BR-001", dict(drop="Kind")),
    ("missing-field", "KPI-001", dict(drop="Source")),
    ("missing-field", "EPIC-01", dict(drop="State")),
    ("missing-field", "LL-001", dict(drop="Why")),
    ("missing-field", "TEST-001", dict(drop="Status")),
    ("invalid-value", "FEA-001", dict(Priority="High")),
    ("invalid-value", "BR-001", dict(Kind="Positioning")),
    ("invalid-value", "BR-001", dict(Status="Approved")),
    ("invalid-value", "TECH-001", dict(Reversibility="Maybe")),
    ("invalid-value", "CFD-013", dict(Desire_Tier="9")),
    ("invalid-value", "EPIC-01", dict(State="Nearly")),
    ("invalid-value", "FEA-001", dict(Confidence="High")),
    ("wrong-home", "CFD-030", dict(links=["supports → CFD-001"], Type="Feature")),
    # BR-001 constrains FEA-001 in this graph; a limit is not a reason to exist.
    ("orphan-feature", "FEA-001", dict(links=["requires → FEA-002"], Confidence="1/5 (guess)")),
    ("epic-without-specs", "EPIC-01", dict(links=["depends-on → EPIC-02"])),
    ("epic-without-specs", "EPIC-01", dict(links=["implements → CFD-001"])),
    ("test-verifies-nothing", "TEST-001", dict(links=["references → FEA-001"])),
    ("reading-without-metric", "CFD-015", dict(links=["supports → CFD-013"])),
    ("unsigned-acceptance", "BR-001", dict(Status="Accepted")),
    ("unsigned-acceptance", "TECH-001", dict(Status="Accepted")),
    ("speculation", "CFD-016", dict(Status="Accepted", Evidence_Tier="5")),
    ("over-claimed", "CFD-013", dict(Confidence="4/5 (hope)")),
    ("next-target", "FEA-001", dict(drop="Next Target")),
    ("missing-tier", "CFD-015", dict(drop="Evidence Tier")),
    ("orphan-evidence", "CFD-030", dict(links=[], Type="Feedback")),
    ("unsupported-claim", "CFD-030", dict(links=["designed-for → KPI-001"], Type="Opportunity")),
    ("expected-field", "KPI-001", dict(drop="Kill Threshold")),
    ("expected-field", "UJ-001", dict(drop="Steps")),
    ("expected-field", "EPIC-01", dict(drop="Session State")),
    ("expected-field", "CFD-016", dict(drop="Disposition")),
    ("expected-link", "CFD-013", dict(links=["supported-by → CFD-002, CFD-003"])),
    ("expected-link", "FEA-001", dict(links=["derived-from → CFD-013"])),
    ("expected-link", "UJ-001", dict(links=["requires → FEA-001", "informed-by → CFD-002"])),
    ("expected-link", "CFD-018", dict(links=["supported-by → CFD-016, CFD-002"])),
    ("expected-link", "LL-001", dict(links=[])),
    ("one-way-door", "TECH-001", dict(Reversibility="One-way")),
]


@pytest.mark.parametrize("rule,rid,change", BROKEN, ids=[f"{r}-{i}-{n}" for n, (r, i, _) in enumerate(BROKEN)])
def test_each_check_fires_on_a_broken_record(tmp_path, rule, rid, change):
    hits = found(write_graph(tmp_path, bend(rid, **change)), rule, rid)
    assert [f.id for f in hits] == [rid]
    assert hits[0].severity == sg.RULES[rule]


@pytest.mark.parametrize("rid", ["FEA-001", "UJ-001", "KPI-001", "BR-001", "TECH-001"])
def test_borrowed_confidence(tmp_path, rid):
    links = HEALTHY[rid]["links"]
    with_none = [x for x in links if not x.startswith(sg.SOURCE_LINKS)]
    root = write_graph(tmp_path / "strong", bend(rid, links=with_none + ["informed-by → CFD-002"], Confidence="3/5 (x)"))
    assert not found(root, "over-claimed", rid)  # CFD-002 is 3/5
    root = write_graph(tmp_path / "above", bend(rid, links=with_none + ["informed-by → CFD-002"], Confidence="4/5 (x)"))
    assert "borrow only 3/5" in found(root, "over-claimed", rid)[0].message
    root = write_graph(tmp_path / "alone", bend(rid, links=with_none, Confidence="2/5 (x)"))
    assert "borrow only 1/5" in found(root, "over-claimed", rid)[0].message
    root = write_graph(tmp_path / "honest", bend(rid, links=with_none, Confidence="1/5 (x)"))
    assert not found(root, "over-claimed", rid)


def test_borrowed_confidence_ignores_inactive_and_missing_sources(tmp_path):
    graph = bend("BR-001", links=["informed-by → CFD-002, CFD-999"], Confidence="2/5 (x)")
    graph["CFD-002"]["fields"]["Status"] = "Superseded"
    assert found(write_graph(tmp_path, graph), "over-claimed", "BR-001")


def test_a_source_lends_only_what_it_earned(tmp_path):
    graph = bend("CFD-001", Confidence="5/5 (hope)")  # two supporting records earn 2/5
    graph["BR-002"]["fields"]["Confidence"] = "3/5 (x)"
    assert "borrow only 2/5" in found(write_graph(tmp_path, graph), "over-claimed", "BR-002")[0].message


def test_two_records_cannot_vouch_for_each_other(tmp_path):
    graph = bend("BR-001", links=["informed-by → BR-002"], Confidence="5/5 (x)")
    graph["BR-002"].update(links=["informed-by → BR-001"])
    graph["BR-002"]["fields"]["Confidence"] = "5/5 (x)"
    assert {f.id for f in found(write_graph(tmp_path, graph), "over-claimed")} == {"BR-001", "BR-002"}


def test_accepted_with_decided_by_passes_even_at_two_of_five(tmp_path):
    graph = bend("BR-001", Status="Accepted", Decided_By='Owner, 2026-12-15: "Small venues only."')
    assert not [f for f in check(write_graph(tmp_path, graph), "BR-001") if f.severity != "info"]


def test_one_way_door_passes_on_strong_evidence(tmp_path):
    root = write_graph(tmp_path, bend("TECH-001", Reversibility="One-way", Confidence="3/5 (x)"))
    assert not found(root, "one-way-door")


def test_table_stakes_at_p0(tmp_path):
    alone = bend("FEA-001", links=["derived-from → CFD-013"], Class="Table Stakes")
    assert found(write_graph(tmp_path / "alone", alone), "table-stakes-p0")
    metric = bend("FEA-001", Class="Table Stakes")
    assert not found(write_graph(tmp_path / "metric", metric), "table-stakes-p0")
    needed = bend("FEA-001", links=["derived-from → CFD-013"], Class="Table Stakes")
    needed["FEA-002"] = dict(HEALTHY["FEA-001"], links=["designed-for → KPI-001", "requires → FEA-001"])
    assert not found(write_graph(tmp_path / "needed", needed), "table-stakes-p0")


def features(tmp_path, name, priorities):
    graph = {k: v for k, v in bend("PER-001").items() if k != "FEA-001"}
    for n, priority in enumerate(priorities, start=1):
        graph[f"FEA-{n:03d}"] = bend("FEA-001", Priority=priority)["FEA-001"]
    return write_graph(tmp_path / name, graph)


def test_scope_bloat(tmp_path):
    assert found(features(tmp_path, "bloated", ["P0", "P0", "P1", "P2", "P2", "P3"]), "scope-bloat")
    assert not found(features(tmp_path, "at-forty", ["P0", "P0", "P1", "P2", "P3"]), "scope-bloat")
    assert not found(features(tmp_path, "too-few", ["P0", "P2", "P2", "P3"]), "scope-bloat")


def test_conflicts_between_active_records(tmp_path):
    graph = bend("BR-002", links=["informed-by → CFD-001", "conflicts-with → BR-001"])
    hits = found(write_graph(tmp_path / "open", graph), "conflict")
    assert len(hits) == 1 and hits[0].severity == "warn"
    graph["BR-001"]["fields"]["Status"] = "Superseded"
    assert not found(write_graph(tmp_path / "settled", graph), "conflict")


def test_unknown_ids_and_untyped_records_do_not_pass_quietly(tmp_path):
    root = write_graph(tmp_path, HEALTHY)
    assert run("--repo", str(root), "check", "FEA-999").returncode == 1
    out = run("--repo", str(root), "check", "PER-001")
    assert out.returncode == 0 and "type checks did not run: PER-001" in out.stdout


def test_docstring_lists_every_rule_with_its_severity():
    listed = dict(reversed(m) for m in re.findall(r"^  (error|warn|info)\s+([a-z0-9-]+) ", sg.__doc__, re.M))
    assert listed == sg.RULES


# ----------------------------------------------------------------------------- parsing


def test_blueprint_alias_and_v1_types(tmp_path):
    graph = bend("BR-001", Type="Business Rule")
    graph["CFD-040"] = {"fields": {"Type": "Value Hypothesis", "Status": "New"}, "links": [], "sections": {}}
    graph["MON-001"] = {"fields": {"Type": "Metric", "Status": "Active"}, "links": [], "sections": {}}
    loaded = sg.load_graph(write_graph(tmp_path, graph))
    assert loaded.records["BR-001"].spec.name == "Rule"
    assert loaded.records["CFD-040"].spec is None and loaded.records["MON-001"].spec is None
    assert [f for f in sg.check_graph(loaded) if f.severity == "error"] == []


V1_EPIC = """---
readiness_inputs:
  work_type: epic
  depends_on_epics: [EPIC-02]
---

# EPIC-01 Auth Foundation

> **State**: `In Progress`
> **Lifecycle**: v0.7 Build Execution

## Session State (The "Brain Dump")

- **Next Steps**: finish login -> API-002, then `ship → EPIC-03`

## Context & IDs

- **Business Rules**: BR-001, BR-002

### API-001: Sign up

4/5 tests pass.
"""


def test_v1_epic_is_one_record_and_never_an_error(tmp_path):
    (tmp_path / "epics").mkdir()
    (tmp_path / "epics" / "EPIC-01-auth.md").write_text(V1_EPIC, encoding="utf-8")
    graph = sg.load_graph(tmp_path)
    epic = graph.records["EPIC-01"]
    assert set(graph.records) == {"EPIC-01"}
    assert (epic.title, epic.status, epic.confidence) == ("Auth Foundation", "in progress", None)
    assert {e.target for e in graph.outbound("EPIC-01")} >= {"BR-001", "BR-002", "API-001", "API-002"}
    assert sg.check_graph(graph) == []


def test_typed_epic_fields_come_from_every_v1_form(tmp_path):
    (tmp_path / "epics").mkdir()
    for n, line in enumerate(["- **State:** Testing", "**State**: Testing", "> **State**: `Testing`", "State: Testing"], 1):
        (tmp_path / "epics" / f"EPIC-0{n}-x.md").write_text(
            f"# EPIC-0{n} | X\n\n{line}\n\n- **Type:** Epic\n\n## Objective & Scope\n\nx\n\n## Session State\n\n"
            "prose says next -> TEST-003\n\n## Context & IDs\n\n- `implements → FEA-001`\n", encoding="utf-8")
    graph = sg.load_graph(tmp_path)
    assert {r.status for r in graph.records.values()} == {"testing"}
    assert ("EPIC-01", "implements", "FEA-001") in [e.key() for e in graph.edges]
    assert {f.rule for f in sg.check_graph(graph)} == {"unresolved-link"}


def test_readme_gives_only_metrics(tmp_path):
    root = write_graph(tmp_path, HEALTHY)
    readme = root / "README.md"
    readme.write_text("# App\n\nSee CFD-900 and KPI-004.\n\n## BR-050 | Not read here\n\n- **Type:** Rule\n\n"
                      + readme.read_text(encoding="utf-8") + "## Install\n\nRun it.\n", encoding="utf-8")
    graph = sg.load_graph(root)
    assert "KPI-001" in graph.records and "BR-050" not in graph.records
    assert "Run it" not in graph.records["KPI-001"].body
    assert not graph.mentioned_ids & {"CFD-900", "BR-050"}
    assert json.loads(run("--repo", str(root), "--json", "next-id", "KPI").stdout)["ids"] == ["KPI-005"]


# ----------------------------------------------------------------------------- orient --for


def gaps(root, verb, *extra):
    out = run("--repo", str(root), "--json", "orient", "--for", verb, "--today", TODAY, *extra)
    data = json.loads(out.stdout)["for"]
    return data, {g["gap"]: g["ids"] for g in data["gaps"] if g["ids"]}


def test_orient_for_explore(tmp_path):
    graph = bend("CFD-013", Confidence="1/5 (guess)")
    assert gaps(write_graph(tmp_path, graph), "explore")[1] == {"claims-to-test": ["CFD-013", "CFD-001", "CFD-018"]}


def test_orient_for_shape(tmp_path):
    assert gaps(write_graph(tmp_path / "ok", HEALTHY), "shape")[1] == {}
    graph = bend("KPI-001", drop="Kill Threshold")
    graph["CFD-014"] = bend("CFD-013", links=["derived-from → CFD-099"])["CFD-013"]
    graph["FEA-002"] = bend("FEA-001", links=["designed-for → KPI-001"])["FEA-001"]
    graph["CFD-020"] = HEALTHY["CFD-001"]
    assert gaps(write_graph(tmp_path / "gaps", graph), "shape")[1] == {
        "pain-without-value": ["CFD-020"], "value-without-feature": ["CFD-014"],
        "feature-without-journey": ["FEA-002"], "metric-without-kill-threshold": ["KPI-001"]}


def test_a_value_built_on_an_interview_answers_the_problem_it_supports(tmp_path):
    graph = bend("CFD-013", links=["derived-from → CFD-002"])
    assert "pain-without-value" not in gaps(write_graph(tmp_path, graph), "shape")[1]


def test_orient_for_decide(tmp_path):
    graph = bend("BR-001", Kind="Policy", Review_Trigger="On 2027-05-01")
    graph["BR-002"]["fields"].update({"Kind": "Avoid", "Status": "Accepted", "Decided By": "Owner"})
    graph["TECH-001"]["fields"]["Review Trigger"] = "If the stick is discontinued"
    graph["CFD-011"] = bend("CFD-001", Type="Landscape")["CFD-001"]
    graph["CFD-004"] = bend("CFD-002", links=["contradicts → CFD-001"])["CFD-002"]
    graph["BR-002"]["links"].append("conflicts-with → BR-001")
    assert gaps(write_graph(tmp_path, graph), "decide")[1] == {
        "open-choices": ["BR-001", "TECH-001"], "review-due": ["BR-002"], "contested-claims": ["CFD-001"],
        "conflicts": ["BR-001 and BR-002"], "no-product-type": ["CFD-001", "CFD-011"], "no-target": ["CFD-011"]}


def test_orient_for_build(tmp_path):
    graph = bend("TEST-002", links=["verifies → FEA-001"])
    graph["FEA-002"] = HEALTHY["FEA-001"]
    graph["FEA-003"] = bend("FEA-001", Priority="P2")["FEA-001"]
    graph["FEA-004"] = bend("FEA-001", Priority="P1", Status="Accepted")["FEA-001"]
    assert gaps(write_graph(tmp_path, graph), "build")[1] == {
        "feature-without-epic": ["FEA-002", "FEA-004"], "spec-without-test": ["UJ-001"]}


def test_orient_for_learn(tmp_path):
    graph = bend("CFD-016", drop="Disposition")
    graph["KPI-002"] = HEALTHY["KPI-001"]
    graph["EPIC-02"] = bend("EPIC-01", State="Complete")["EPIC-01"]
    assert gaps(write_graph(tmp_path, graph), "learn")[1] == {
        "metric-without-reading": ["KPI-002"], "feedback-without-disposition": ["CFD-016"],
        "epic-without-lesson": ["EPIC-02"]}


def test_orient_for_check(tmp_path):
    graph = bend("CFD-018", links=["supported-by → CFD-015, CFD-016", "designed-for → KPI-001"])
    graph["CFD-015"]["fields"]["Source"] = "Dashboard, 2027-03-20"
    graph["CFD-005"] = bend("CFD-001", Source="a hunch", Confidence="1/5 (guess)")["CFD-001"]
    data, open_gaps = gaps(write_graph(tmp_path, graph), "check")
    assert open_gaps == {"stale-claims": ["CFD-001"], "undated-claims": ["CFD-005"]}  # the rest got news in March
    assert data["counts"]["error"] == 0 and data["counts"]["warn"] == 1
    assert "stale-claims" not in gaps(tmp_path, "check", "--stale-days", "365")[1]


def test_orient_without_for_is_unchanged_and_text_shows_the_section():
    plain = run("--repo", str(AFTER), "orient").stdout
    assert "\nFor " not in plain
    full = run("--repo", str(AFTER), "orient", "--for", "decide", "--today", TODAY).stdout
    assert full.startswith(plain) and "For decide:" in full and "CFD-001: contradicted by CFD-006" in full


# ----------------------------------------------------------------------------- next-id and delta


def next_id(root, prefix, *extra):
    return json.loads(run("--repo", str(root), "--json", "next-id", prefix, *extra).stdout)


def test_next_id_falls_back_to_the_built_in_homes(tmp_path):
    (tmp_path / "PRD.md").write_text("# PRD\n", encoding="utf-8")
    for prefix, home in sg.HOMES.items():
        data = next_id(tmp_path, prefix)
        assert data["file"] == home, prefix
        assert data.get("file_missing", False) == (home != "PRD.md")
        assert data["ids"] == ["EPIC-01" if prefix == "EPIC" else f"{prefix}-001"]
    assert "does not exist yet" in run("--repo", str(tmp_path), "next-id", "BR").stdout
    assert next_id(tmp_path, "XYZ")["file"] is None


def test_next_id_prefers_the_profile_then_existing_records(tmp_path):
    write_graph(tmp_path, HEALTHY)
    (tmp_path / "SoT" / "SoT.BUSINESS_RULES.md").rename(tmp_path / "SoT" / "SoT.RULES.md")
    assert next_id(tmp_path, "BR") == {"ids": ["BR-003"], "file": "SoT/SoT.RULES.md"}
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "domain-profile.yaml").write_text('id_prefixes:\n  BR: { file: "SoT/mine.md" }\n', encoding="utf-8")
    assert next_id(tmp_path, "BR")["file"] == "SoT/mine.md"
    assert next_id(tmp_path, "TEST")["file"] == "SoT/SoT.TESTING.md"  # the profile is silent


def test_next_id_matches_the_width_in_use(tmp_path):
    write_graph(tmp_path, HEALTHY)
    assert next_id(tmp_path, "EPIC", "--count", "2")["ids"] == ["EPIC-02", "EPIC-03"]
    assert next_id(tmp_path, "TEST")["ids"] == ["TEST-003"]
    (tmp_path / "epics" / "EPIC-01-slug.md").write_text("# EPIC-004 | X\n", encoding="utf-8")
    assert next_id(tmp_path, "EPIC")["ids"] == ["EPIC-005"]


def test_next_id_in_a_product_folder(tmp_path):
    (tmp_path / "product" / "SoT").mkdir(parents=True)
    assert next_id(tmp_path, "BR")["file"] == "product/SoT/SoT.BUSINESS_RULES.md"


def test_delta_covers_every_file_and_a_moved_target(tmp_path):
    before = write_graph(tmp_path / "before", {k: v for k, v in HEALTHY.items() if k[:2] in ("CF", "KP", "PE")})
    changed = bend("KPI-001", Target="20", links=[])
    data = json.loads(run("--repo", str(write_graph(tmp_path / "after", changed)), "--json", "delta",
                          "--against", str(before)).stdout)
    assert {r["id"] for r in data["added"]} == {"FEA-001", "UJ-001", "BR-001", "BR-002", "TECH-001", "EPIC-01",
                                               "TEST-001", "TEST-002", "LL-001"}
    assert data["changed"] == [{"id": "KPI-001", "changes": [{"field": "target", "before": "5", "after": "20"}]}]
    assert data["borrowed_confidence_changes"] == [{"id": "KPI-001", "before": 3, "after": 1}]


def test_delta_since_reads_the_same_files_as_the_working_tree(tmp_path):
    if not shutil.which("git"):
        pytest.skip("git not installed")
    root = write_graph(tmp_path, HEALTHY)
    write_graph(root / "examples" / "other", HEALTHY)  # a nested project is not this graph
    git = ["git", "-C", str(root), "-c", "user.email=t@example.com", "-c", "user.name=t"]
    for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "before"]):
        subprocess.run(git + args, check=True)
    data = json.loads(run("--repo", str(root), "--json", "delta", "--since", "HEAD").stdout)
    assert not any(data[k] for k in ("added", "removed", "changed", "edges_added", "edges_removed"))
