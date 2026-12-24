"""Tests for skills/explore/scripts/sot_graph.py.

@verifies P2-004 (prototype query and trace over Markdown SoT)
@verifies P6-004 (prototype Explore output-contract checks)

Run: python3 -m pytest prototypes/prd-ce-next/tests -q
"""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent
SCRIPT = PLUGIN / "skills" / "explore" / "scripts" / "sot_graph.py"
BEFORE = PLUGIN / "examples" / "signage" / "before"
AFTER = PLUGIN / "examples" / "signage" / "after"

spec = importlib.util.spec_from_file_location("sot_graph", SCRIPT)
sg = importlib.util.module_from_spec(spec)
sys.modules["sot_graph"] = sg
spec.loader.exec_module(sg)


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def write_project(tmp_path: Path, body: str, name: str = "SoT.customer_feedback.md") -> Path:
    (tmp_path / "SoT").mkdir()
    (tmp_path / "SoT" / name).write_text(body, encoding="utf-8")
    return tmp_path


def record(rid: str, rtype: str, conf: int, links: str = "", tier: int = 2,
           status: str = "Proposed", extra: str = "") -> str:
    tier_line = f"- **Evidence Tier:** {tier}\n" if rtype in ("Interview", "Observation", "Competitor") else ""
    rel = f"\n### Relationships\n\n{links}\n" if links else ""
    return (f"## {rid} | Title of {rid}\n\n- **Type:** {rtype}\n- **Status:** {status}\n"
            f"{tier_line}- **Confidence:** {conf}/5 (basis)\n- **Next Target:** Would move up if more\n"
            f"- **Source:** test\n{extra}{rel}\n")


def test_example_after_has_no_errors():
    graph = sg.load_graph(AFTER)
    findings = sg.check_graph(graph)
    assert [f for f in findings if f.severity == "error"] == []
    assert len(graph.records) == 13


def test_inverse_forms_normalize_and_duplicates_collapse():
    graph = sg.load_graph(BEFORE)
    keys = [e.key() for e in graph.edges if e.typed]
    # CFD-001 says `supported-by -> CFD-002` and CFD-002 says `supports -> CFD-001`: one edge.
    assert keys.count(("CFD-002", "supports", "CFD-001")) == 1
    # `informs -> PER-001` on CFD-001 becomes PER-001 informed-by CFD-001.
    assert ("PER-001", "informed-by", "CFD-001") in keys


def test_earned_confidence_thresholds(tmp_path):
    claim = record("CFD-010", "Problem", 1, "- `supported-by → CFD-011, CFD-012, CFD-013, CFD-014, CFD-015`")
    evidence = "".join(record(f"CFD-0{n}", "Interview", 3, tier=2 if n < 13 else 3) for n in range(11, 16))
    graph = sg.load_graph(write_project(tmp_path, claim + evidence))
    ceiling, _ = sg.ceiling_of(graph, graph.records["CFD-010"])
    assert ceiling == 4  # five strong records, two of them tier 1-2


def test_single_data_point_earns_one(tmp_path):
    body = record("CFD-001", "Problem", 1) + record("CFD-002", "Observation", 2, "- `supports → CFD-001`")
    graph = sg.load_graph(write_project(tmp_path, body))
    assert sg.ceiling_of(graph, graph.records["CFD-001"])[0] == 1


def test_over_claimed_is_an_error(tmp_path):
    body = record("CFD-001", "Problem", 3, extra="- **Who:** a\n- **Pain:** b\n- **Cost:** c\n"
                  "- **Why Now:** d\n- **What Is Impossible:** e\n")
    body += record("CFD-002", "Observation", 2, "- `supports → CFD-001`")
    body += record("CFD-003", "Observation", 2, "- `supports → CFD-001`")
    project = write_project(tmp_path, body)
    findings = sg.check_graph(sg.load_graph(project))
    over = [f for f in findings if f.rule == "over-claimed"]
    assert over and over[0].severity == "error" and "earns 2/5" in over[0].message
    assert run("--repo", str(project), "check").returncode == 1


def test_contradiction_is_reported(tmp_path):
    body = record("CFD-001", "Problem", 1) + record("CFD-002", "Interview", 3, "- `contradicts → CFD-001`",
                                                     extra="- **Goal:** g\n") + "### Bad Data\n\n- none\n"
    findings = sg.check_graph(sg.load_graph(write_project(tmp_path, body)))
    assert any(f.rule == "contested" and f.id == "CFD-001" for f in findings)


def test_interview_needs_goal_and_bad_data(tmp_path):
    body = record("CFD-001", "Problem", 1) + record("CFD-002", "Interview", 3, "- `supports → CFD-001`")
    rules = {f.rule for f in sg.check_graph(sg.load_graph(write_project(tmp_path, body)))}
    assert {"interview-goal", "bad-data-inventory"} <= rules


def test_landscape_quota_and_unknown_predicate(tmp_path):
    body = record("CFD-001", "Landscape", 1)
    body += record("CFD-002", "Competitor", 2, "- `part-of → CFD-001`\n- `rivals → CFD-001`",
                   extra="- **Category:** Direct\n")
    findings = sg.check_graph(sg.load_graph(write_project(tmp_path, body)))
    quota = [f for f in findings if f.rule == "landscape-quota"]
    assert quota and "direct 1/3" in quota[0].message
    assert any(f.rule == "unknown-predicate" and "rivals" in f.message for f in findings)


def test_speculation_cannot_be_accepted(tmp_path):
    body = record("CFD-001", "Problem", 1) + record("CFD-002", "Observation", 1, "- `supports → CFD-001`",
                                                     tier=5, status="Accepted")
    findings = sg.check_graph(sg.load_graph(write_project(tmp_path, body)))
    assert any(f.rule == "speculation" and f.severity == "error" for f in findings)


def test_v1_format_and_template_sections_are_read_safely(tmp_path):
    body = (
        "---\ntemplate_state: active\n---\n<!-- SECTION: template-structure -->\n"
        "## CFD-001: {Insight Name}\n\n**Status**: New\n<!-- /SECTION: template-structure -->\n\n"
        "## CFD-101: Real v1 record\n\n**Status**: Analyzed\n\n### Related IDs\n\n"
        "- [UJ-004](SoT.USER_JOURNEYS.md#uj-004) - journey\n\n```\n## CFD-999 | inside a code fence\n```\n"
    )
    graph = sg.load_graph(write_project(tmp_path, body))
    assert set(graph.records) == {"CFD-101"}
    assert graph.records["CFD-101"].status == "analyzed"
    assert ("CFD-101", "references", "UJ-004") in [e.key() for e in graph.edges]


def test_record_body_survives_subsections():
    graph = sg.load_graph(AFTER)
    rec = graph.records["CFD-004"]
    assert "Bad Data" in " ".join(rec.sections)
    assert ("CFD-004", "supports", "CFD-001") in [e.key() for e in graph.edges]


def test_next_id_uses_highest_mention_and_owner():
    out = run("--repo", str(AFTER), "--json", "next-id", "CFD", "--count", "2")
    data = json.loads(out.stdout)
    assert data == {"ids": ["CFD-013", "CFD-014"], "file": "SoT/SoT.customer_feedback.md"}


def test_related_by_term_and_by_id():
    out = run("--repo", str(AFTER), "related", "single screen phone")
    assert "CFD-006" in out.stdout.splitlines()[1]
    out = run("--repo", str(AFTER), "related", "CFD-011")
    assert "Pointed at by" in out.stdout and "CFD-009" in out.stdout


@pytest.mark.parametrize("asked,terms", [
    ("naïve café", ["naïve", "café"]), ("меню на экране", ["меню", "экране"]), ("don't re-type", ["don't", "re-type"])])
def test_search_reads_every_alphabet(asked, terms):
    assert sg.search_terms(asked) == terms


def test_delta_against_folder():
    out = run("--repo", str(AFTER), "--json", "delta", "--against", str(BEFORE))
    data = json.loads(out.stdout)
    assert len(data["added"]) == 9 and not data["removed"]
    assert {"source": "CFD-006", "predicate": "contradicts", "target": "CFD-001"} in data["edges_added"]


def test_delta_since_git_ref(tmp_path):
    if not shutil.which("git"):
        pytest.skip("git not installed")
    project = tmp_path / "proj"
    shutil.copytree(BEFORE, project)
    git = ["git", "-C", str(project), "-c", "user.email=t@example.com", "-c", "user.name=t"]
    subprocess.run(git + ["init", "-q"], check=True)
    subprocess.run(git + ["add", "."], check=True)
    subprocess.run(git + ["commit", "-qm", "before"], check=True)
    shutil.copy(AFTER / "SoT" / "SoT.customer_feedback.md", project / "SoT" / "SoT.customer_feedback.md")
    data = json.loads(run("--repo", str(project), "--json", "delta", "--since", "HEAD").stdout)
    assert len(data["added"]) == 9


def test_delta_before_the_first_commit(tmp_path):
    """Everything is new, and a mistyped name is still an error."""
    if not shutil.which("git"):
        pytest.skip("git not installed")
    project = tmp_path / "proj"
    shutil.copytree(BEFORE, project)
    subprocess.run(["git", "-C", str(project), "init", "-q"], check=True)
    data = json.loads(run("--repo", str(project), "--json", "delta", "--since", "HEAD").stdout)
    assert len(data["added"]) == len(sg.load_graph(project).records) and not data["removed"]
    assert run("--repo", str(project), "delta", "--since", "v1").returncode == 2
    shutil.rmtree(project / ".git")
    said = run("--repo", str(project), "delta", "--since", "HEAD")
    assert said.returncode == 2 and "cannot read 'HEAD' from git" in said.stderr + said.stdout
