"""Tests for the Check verb: scripts/verdict.py in full, and the promises its text makes.

@verifies P6-015 (prototype: Check's verdict for a move between verbs)

Run: python3 -m pytest prototypes/prd-ce-next/tests -q
"""
from __future__ import annotations

import copy
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from graph_helpers import AFTER, HEALTHY, PLUGIN, bend, sg, write_graph

SKILL = PLUGIN / "skills" / "check"
SCRIPT = SKILL / "scripts" / "verdict.py"
BEFORE = AFTER.parent / "before"
MOVES = ("decide", "shape", "build", "learn", "explore")
NEVER = "readiness.py"


def run(*args, script=SCRIPT, **env) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, [script, *args])], capture_output=True, text=True,
                          encoding="utf-8", env=dict(os.environ, **env))


def verdict(root, *args) -> dict:
    out = run("--repo", root, "--json", *args)
    data = json.loads(out.stdout)
    assert out.returncode == data["exit_code"] == {"PASS": 0, "WARN": 1, "BLOCK": 2}[data["verdict"]]
    return data


def without(*types) -> dict:
    return {i: r for i, r in copy.deepcopy(HEALTHY).items() if r["fields"]["Type"] not in types}


def built(**fields) -> dict:
    """The healthy graph with its epic ready to leave the building."""
    return bend("EPIC-01", State="Testing", **fields)


def rules(data: dict) -> list:
    return [(b["id"], f["rule"]) for b in data["blockers"] for f in b["findings"]]


# ----------------------------------------------------------------------------- the verdict


@pytest.mark.parametrize("project, move, expected", [
    (BEFORE, "decide", "PASS"), (AFTER, "decide", "WARN"),
    *[(p, m, "BLOCK") for p in (BEFORE, AFTER) for m in ("shape", "build", "learn", "explore")],
], ids=lambda v: getattr(v, "name", v))
def test_every_move_on_the_signage_example(project, move, expected):
    data = verdict(project, "--to", move)
    assert data["verdict"] == expected
    assert bool(data["missing"]) == (move != "decide")
    if project == AFTER and move == "decide":
        assert rules(data) == [("CFD-011", "landscape-quota")]


@pytest.mark.parametrize("move", MOVES)
def test_a_sound_graph_passes_every_move_and_says_how_weak_it_is(tmp_path, move):
    root = write_graph(tmp_path, built())
    data = verdict(root, "--to", move)
    assert (data["verdict"], data["blockers"], data["missing"]) == ("PASS", [], [])
    assert data["weakest"]["confidence"] == 2  # a stated 2/5 is no warning, but it is never hidden
    out = run("--repo", root, "--to", move)
    first, second, third = out.stdout.splitlines()[:3]
    assert first == f"PASS: the move to {move.title()}. The checks found nothing against it. The person decides."
    assert second == "Fix first: nothing."
    assert third.startswith("Weakest point: 2/5 on CFD-001")


@pytest.mark.parametrize("rid, change, rule, expected", [
    ("FEA-001", dict(Confidence="4/5 (hope)"), "over-claimed", "BLOCK"),
    ("FEA-001", dict(drop="Class"), "missing-field", "BLOCK"),
    ("TECH-001", dict(Status="Accepted"), "unsigned-acceptance", "BLOCK"),
    ("KPI-001", dict(drop="Kill Threshold"), "expected-field", "WARN"),
    ("TECH-001", dict(Reversibility="One-way"), "one-way-door", "WARN"),
    ("TECH-001", dict(links=["informed-by → CFD-002, CFD-003", "conflicts-with → BR-001"]), "conflict", "WARN"),
])
def test_any_error_blocks_and_any_warning_warns(tmp_path, rid, change, rule, expected):
    data = verdict(write_graph(tmp_path, bend(rid, **change)), "--to", "build")
    assert data["verdict"] == expected and rule in {r for _, r in rules(data)}


# Each must-not-lose item that the harvest marks "enforced", by its number there.
@pytest.mark.parametrize("item, rid, change, rule", [
    ("B-15", "CFD-001", dict(drop="Cost"), "problem-elements"),
    ("B-15", "CFD-018", dict(links=["designed-for → KPI-001"], Confidence="2/5 (hope)"), "over-claimed"),
    ("B-17", "KPI-001", dict(drop="Target"), "expected-field"),
    ("B-18", "UJ-001", dict(links=["designed-for → PER-001, KPI-001", "derived-from → CFD-013"]), "expected-link"),
    ("B-19", "TECH-001", dict(drop="Options"), "expected-field"),
    ("B-21", "EPIC-01", dict(links=[]), "epic-without-specs"),
    ("B-21", "TEST-001", dict(links=[]), "test-verifies-nothing"),
    ("C-1", "CFD-030", dict(HEALTHY["CFD-002"]["fields"], links=[]), "orphan-evidence"),
    ("C-4", "FEA-001", dict(links=[]), "orphan-feature"),
    ("C-7", "BR-001", dict(links=["driven-by → CFD-001"]), "unknown-predicate"),
    ("C-11", "CFD-001", dict(Confidence="5/5 (sure)"), "over-claimed"),
    ("C-13", "BR-001", dict(drop="Source"), "missing-field"),
    ("C-14", "CFD-001", dict(drop="Next Target"), "next-target"),
    ("C-21", "BR-001", dict(links=["informed-by → CFD-001, CFD-777"]), "unresolved-link"),
])
def test_enforced(tmp_path, item, rid, change, rule):
    data = verdict(write_graph(tmp_path, bend(rid, **change)), "--all")
    assert data["verdict"] in ("WARN", "BLOCK") and rule in {r for i, r in rules(data) if i == rid}, item


def test_one_id_used_twice_blocks(tmp_path):
    """C-21, the other half."""
    root = write_graph(tmp_path, HEALTHY)
    (root / "PRD.md").write_text("# PRD\n\n## BR-001 | Said again\n\n- **Type:** Rule\n", encoding="utf-8")
    data = verdict(root, "--all")
    assert data["verdict"] == "BLOCK" and ("BR-001", "duplicate-id") in rules(data)


def test_the_first_three_lines_carry_the_answer(tmp_path):
    lines = run("--repo", write_graph(tmp_path, bend("CFD-001", Confidence="5/5 (sure)")), "--to", "build").stdout.splitlines()
    assert lines[0].startswith("BLOCK: the move to Build. ")
    assert lines[1].startswith("Fix first: CFD-001, over-claimed: states 5/5") and lines[1].endswith("Hand to Explore.")
    assert lines[2].startswith("Weakest point: 2/5 on CFD-001")  # worth what it earns, not what it states


@pytest.mark.parametrize("move, gone, verb, words", [
    ("decide", {k for k, spec in sg.TYPES.items() if spec.kind == "claim"}, "explore", "no claim"),
    ("shape", {"rule"}, "decide", "no Product Type rule and no Target rule"),
    ("build", {"journey", "metric"}, "shape", "no metric and no journey"),
    ("build", {"decision"}, "decide", "no build, buy or reuse decision"),
    ("learn", {"test"}, "build", "no test on its specs"),
    ("explore", {"feedback", "reading", "opportunity", "lesson"}, "learn", "a first round of Explore needs no check"),
])
def test_a_move_blocks_when_what_it_starts_from_does_not_exist(tmp_path, move, gone, verb, words):
    graph = {i: r for i, r in built().items() if r["fields"]["Type"].lower() not in gone}
    data = verdict(write_graph(tmp_path, graph), "--to", move)
    assert data["verdict"] == "BLOCK"
    assert [m["hand_to"] for m in data["missing"]] == [verb] and words in data["missing"][0]["what"]


def test_an_epic_still_in_progress_is_not_ready_for_learn(tmp_path):
    data = verdict(write_graph(tmp_path, HEALTHY), "--to", "learn")
    assert data["verdict"] == "BLOCK" and "Testing or Complete" in data["missing"][0]["what"]


# ----------------------------------------------------------------------------- nothing to judge


def test_empty_and_untyped_graphs_block_and_never_pass(tmp_path):
    (tmp_path / "none").mkdir()
    (tmp_path / "fresh" / "SoT").mkdir(parents=True)
    (tmp_path / "fresh" / "PRD.md").write_text("# PRD\n", encoding="utf-8")
    old = write_graph(tmp_path / "old", {"BR-001": {"fields": {"Status": "Active"}, "links": [], "sections": {}}})
    for root, words in ((tmp_path / "none", "is it the project root?"), (tmp_path / "fresh", "no records yet"),
                        (old, "1 record(s) have no Type from the protocol")):
        for scope in (["--to", "decide"], ["--to", "shape"], ["--all"]):
            data = verdict(root, *scope)
            assert data["verdict"] == "BLOCK" and words in data["missing"][0]["what"]
            assert "Nothing to judge yet." in run("--repo", root, *scope).stdout.splitlines()[0]


def test_a_mistyped_record_is_named_not_skipped(tmp_path):
    typo = verdict(write_graph(tmp_path / "typo", bend("FEA-001", Type="Feture")), "--to", "build")
    assert typo["verdict"] == "BLOCK" and "no feature" in typo["missing"][0]["what"]
    assert "FEA-001" in typo["missing"][0]["what"] and typo["untyped"] == ["FEA-001"]
    stray = bend("CFD-030", links=["informed-by → CFD-002"], Type="Feature")
    data = verdict(write_graph(tmp_path / "stray", stray), "--to", "shape")
    assert ("CFD-030", "wrong-home") in rules(data) and data["verdict"] == "BLOCK"


# ----------------------------------------------------------------------------- scope


def test_scope_follows_what_a_move_rests_on(tmp_path):
    graph = built()
    graph["CFD-020"] = copy.deepcopy(HEALTHY["CFD-002"])
    graph["CFD-020"]["links"] = ["contradicts → CFD-001"]
    root = write_graph(tmp_path, graph)
    ids = set(verdict(root, "--to", "build")["scope"]["ids"])
    assert {"FEA-001", "KPI-001", "UJ-001", "TECH-001"} <= ids      # it starts here
    assert {"CFD-013", "CFD-001", "CFD-002", "PER-001"} <= ids       # the value, the pain, evidence, persona
    assert {"BR-001", "CFD-020"} <= ids                              # a rule that limits it, evidence against it
    assert not {"EPIC-01", "TEST-001", "BR-002", "LL-001"} & ids     # nothing in Build rests on these
    assert {"EPIC-01", "TEST-001", "TEST-002", "FEA-001"} <= set(verdict(root, "--to", "learn")["scope"]["ids"])


def test_findings_outside_the_move_are_counted_but_not_judged(tmp_path):
    root = write_graph(tmp_path, bend("LL-001", drop="Why"))
    data = verdict(root, "--to", "build")
    assert data["verdict"] == "PASS" and data["elsewhere"] == {"error": 1, "warn": 0}
    assert "Outside this scope, not counted: 1 error(s)" in run("--repo", root, "--to", "build").stdout
    assert verdict(root, "--all")["verdict"] == "BLOCK"


def test_inactive_records_do_not_count(tmp_path):
    root = write_graph(tmp_path, bend("CFD-030", links=["supports → CFD-001"], Type="Interview",
                                      Status="Rejected (withdrawn)", Confidence=""))
    data = verdict(root, "--to", "decide")
    assert data["verdict"] == "PASS" and "CFD-030" not in data["scope"]["ids"]
    named = verdict(root, "CFD-030")
    assert named["verdict"] == "BLOCK" and "CFD-030 is rejected" in named["missing"][0]["what"]
    assert verdict(root, "CFD-030", "FEA-001")["inactive"] == ["CFD-030"]


def test_findings_about_a_whole_file_count_when_it_holds_records_in_scope(tmp_path):
    root = write_graph(tmp_path, HEALTHY)
    lessons = root / "SoT" / "SoT.LESSONS_LEARNED.md"
    lessons.write_text("---\ntemplate_state: uninitialized\n---\n" + lessons.read_text(encoding="utf-8"), encoding="utf-8")
    assert verdict(root, "--to", "build")["verdict"] == "PASS"
    assert rules(verdict(root, "--to", "explore")) == [("SoT/SoT.LESSONS_LEARNED.md", "template-flag")]


@pytest.mark.skipif("unclosed-block" not in sg.RULES, reason="this sot_graph.py does not report unread text")
def test_text_no_one_could_read_is_never_a_pass(tmp_path):
    """An unclosed fence can hide the record that contradicts the claim."""
    root = write_graph(tmp_path, HEALTHY)
    (root / "SoT" / "SoT.NOTES.md").write_text("# Notes\n\n```\n\n## CFD-090 | Hidden\n", encoding="utf-8")
    data = verdict(root, "--to", "decide")
    assert data["verdict"] == "WARN" and ("SoT/SoT.NOTES.md", "unclosed-block") in rules(data)


def test_scope_bloat_reaches_the_move_that_carries_the_features(tmp_path):
    graph = copy.deepcopy(HEALTHY)
    for n in range(2, 7):
        graph[f"FEA-00{n}"] = copy.deepcopy(HEALTHY["FEA-001"])
        graph[f"FEA-00{n}"]["fields"]["Priority"] = "P2"
    graph["UJ-001"]["links"][1] = "requires → " + ", ".join(f"FEA-00{n}" for n in range(1, 7))
    root = write_graph(tmp_path, graph)
    data = verdict(root, "--to", "build")
    assert rules(data) == [("FEA", "scope-bloat")] and data["blockers"][0]["hand_to"] == "shape"
    assert verdict(root, "--to", "shape")["verdict"] == "PASS"


@pytest.mark.parametrize("asked", [["FEA-001"], ["fea-001"], ["FEA-001,UJ-001"], ["FEA-001", "UJ-001"]])
def test_named_records_are_judged_with_what_they_rest_on(tmp_path, asked):
    data = verdict(write_graph(tmp_path, bend("CFD-001", Confidence="4/5 (hope)")), *asked)
    assert data["verdict"] == "BLOCK" and rules(data) == [("CFD-001", "over-claimed")]
    assert "TECH-001" not in data["scope"]["ids"]


def test_an_id_that_does_not_exist_blocks(tmp_path):
    root = write_graph(tmp_path, HEALTHY)
    assert rules(verdict(root, "CFD-999")) == [("CFD-999", "not-found")]
    assert verdict(root, "FEA-001", "CFD-999")["verdict"] == "BLOCK"


# ----------------------------------------------------------------------------- ranking and causes


def test_errors_come_first_then_what_holds_up_the_most(tmp_path):
    graph = bend("CFD-001", drop="Cost")                        # a warning under nearly everything
    graph["CFD-013"]["fields"]["Confidence"] = "4/5 (hope)"     # an error with a few records on it
    graph["UJ-001"]["fields"]["Confidence"] = "5/5 (hope)"      # an error with only the tests and epic on it
    data = verdict(write_graph(tmp_path, graph), "--to", "build")
    assert [(b["severity"], b["id"]) for b in data["blockers"]] == [
        ("error", "CFD-013"), ("error", "UJ-001"), ("warn", "CFD-001")]
    value, journey, pain = data["blockers"]
    assert len(value["holds_up"]) > len(journey["holds_up"])
    assert {"CFD-013", "FEA-001", "UJ-001"} <= set(pain["holds_up"]) and pain["rests_on"] == []
    assert journey["rests_on"] == ["CFD-013", "CFD-001"] and value["rests_on"] == ["CFD-001"]


def test_one_cause_ranks_above_its_symptoms(tmp_path):
    graph = bend("CFD-001", Confidence="4/5 (hope)")
    for rid in ("CFD-013", "FEA-001", "BR-001"):
        graph[rid]["fields"]["Confidence"] = "4/5 (follows CFD-001)"
    out = run("--repo", write_graph(tmp_path, graph), "--to", "build").stdout
    assert "Fix first: CFD-001, over-claimed" in out.splitlines()[1]
    assert out.count("rests on CFD-001 (no. 1)") >= 3


def test_records_that_lean_on_each_other_do_not_loop(tmp_path):
    graph = bend("FEA-001", links=["derived-from → CFD-013", "designed-for → KPI-001", "requires → FEA-002"])
    graph["FEA-002"] = copy.deepcopy(HEALTHY["FEA-001"])
    graph["FEA-002"]["links"].append("requires → FEA-001")
    data = verdict(write_graph(tmp_path, graph), "FEA-001")
    assert "FEA-002" in data["scope"]["ids"]


@pytest.mark.parametrize("rid, change, move, verb", [
    ("CFD-002", dict(drop="Evidence Tier"), "decide", "explore"),
    ("KPI-001", dict(drop="Window"), "build", "shape"),
    ("BR-001", dict(drop="Review Trigger"), "shape", "decide"),
    ("TEST-001", dict(drop="Result"), "learn", "build"),
    ("CFD-016", dict(drop="Disposition"), "explore", "learn"),
    ("KPI-001", dict(links=["informed-by → CFD-002, CFD-003", "conflicts-with → BR-001"]), "build", "decide"),
    ("CFD-020", dict(links=["contradicts → CFD-001"] , Type="Observation", Evidence_Tier="2", Next_Target="x",
                     Status="Proposed", Confidence="3/5", Source="x"), "decide", "explore"),
])
def test_each_blocker_names_the_verb_that_fixes_it(tmp_path, rid, change, move, verb):
    graph = built()
    graph.update({rid: bend(rid, **change)[rid]})
    if rid == "CFD-020":  # evidence against the claim now outweighs the evidence for it
        graph["CFD-021"] = copy.deepcopy(graph["CFD-020"])
    data = verdict(write_graph(tmp_path, graph), "--to", move)
    assert data["blockers"] and data["blockers"][0]["hand_to"] == verb


def test_what_the_verdict_leaves_to_the_person_is_printed(tmp_path):
    graph = built()
    del graph["TEST-002"]
    root = write_graph(tmp_path / "a", graph)
    data = verdict(root, "--to", "learn")
    assert data["verdict"] == "PASS"  # a gap is a question, never a finding
    assert data["questions"] == [
        dict(gap="test-not-passing", label="Tests with no passing Result", ids=["TEST-001"]),
        dict(gap="spec-without-test", label="Specs in an epic that no Test verifies", ids=["UJ-001"])]
    graph["TEST-001"]["fields"]["Result"] = "Pass, 2026-12-20"
    assert [q["gap"] for q in verdict(write_graph(tmp_path / "c", graph), "--to", "learn")["questions"]] == ["spec-without-test"]
    out = run("--repo", AFTER, "--to", "decide").stdout
    assert "Contested, though support is ahead: CFD-001" in out
    assert "Still Proposed, 9 of 12: CFD-004" in out
    assert "To raise CFD-001: Would move to 3/5" in out
    build = run("--repo", write_graph(tmp_path / "b", HEALTHY), "--to", "build").stdout
    assert re.search(r"Still Proposed, \d+ of \d+: choices BR-001, TECH-001; ", build)


def test_old_claims_are_a_question_on_the_day_asked(tmp_path):
    root = write_graph(tmp_path, HEALTHY)
    asked = lambda day: [q["gap"] for q in verdict(root, "--to", "shape", "--today", day)["questions"]]
    assert "stale-claims" not in asked("2027-01-10") and "stale-claims" in asked("2027-06-01")
    assert "review-due" in asked("2027-06-01")


# ----------------------------------------------------------------------------- the readiness report


def report(root: Path, score=97.1, when=None, gate="v0.7", **more) -> Path:
    """A report in the shape the v1 scorer writes, dated just after the records unless told otherwise."""
    when = when or datetime.now(timezone.utc)
    data = {
        "last_computed": when.isoformat(), "computed_by": "compute-prd-readiness@0.2.0", "schema_version": "1.0",
        "sot_files": {"SoT/SoT.customer_feedback.md": {"score": 55.8}}, "epics": {},
        "stages": {"v0.2": {"score": 88.0}, gate: {"score": score, "unmet_criteria": [
            {"reason": "Nothing much.", "severity": "low"},
            {"reason": "Found 0 TEST- entries.", "severity": "high", "fix": "Author one."}]}},
        "summary": {"sot_files_total": 2, "sot_files_passing": 0, "top_blockers": [],
                    "current_stage": {"target": gate, "score": score, "passing": score >= 70}},
    }
    data["summary"].update(more)
    path = root / "status" / "readiness.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


@pytest.fixture
def sound(tmp_path):
    """A sound project whose files are an hour old, so a report made now is current."""
    root = write_graph(tmp_path, HEALTHY)
    old = datetime.now().timestamp() - 3600
    for path in root.rglob("*.md"):
        os.utime(path, (old, old))
    return root


@pytest.mark.parametrize("score", [69.9, 55, 12.0, 0])
def test_a_current_low_report_lowers_pass_to_warn_and_names_the_cause(sound, score):
    report(sound, score, top_blockers=[{"file": "SoT/SoT.TESTING.md", "score": 0, "blocks": 2, "impact": 200,
                                        "blocking_epics": ["EPIC-01", "EPIC-02"]}])
    data = verdict(sound, "--to", "build")
    assert data["verdict"] == "WARN"  # never BLOCK: the old scorer misreads the new record format
    assert data["readiness_report"]["used"] and rules(data) == [("status/readiness.json", "readiness-report")]
    words = data["blockers"][0]["findings"][0]["message"]
    assert "Found 0 TEST- entries" in words and "holds up EPIC-01, EPIC-02" in words and "v0.7" in words


def test_a_good_report_never_raises_a_verdict(sound):
    report(sound, 100)
    assert verdict(sound, "--to", "build")["verdict"] == "PASS"
    prd = sound / "PRD.md"
    before = prd.stat()
    prd.write_text(prd.read_text(encoding="utf-8").replace("2/5", "5/5"), encoding="utf-8")
    os.utime(prd, (before.st_atime, before.st_mtime))
    data = verdict(sound, "--to", "build")
    assert data["readiness_report"]["state"] == "current" and data["verdict"] == "BLOCK"


def test_a_report_never_says_no_blockers_and_names_its_gate(sound):
    report(sound, 81.4)
    out = run("--repo", sound, "--to", "build").stdout
    assert "it scores v0.7 at 81.4 of 100; 0 of 2 files pass its floor" in out
    assert "no blockers" not in out.lower()


def test_a_report_older_than_the_records_is_history(sound):
    report(sound, 12, when=datetime.now(timezone.utc) - timedelta(days=9))
    data = verdict(sound, "--to", "build")
    assert data["verdict"] == "PASS" and data["readiness_report"]["state"] == "stale"
    note = data["readiness_report"]["note"]
    assert note.startswith("historical, from 20") and "changed since" in note and "it said 12 for v0.7" in note


def test_a_fresh_clone_makes_the_report_history(sound):
    report(sound, 12)
    later = datetime.now().timestamp() + 60
    for path in sound.rglob("*.md"):
        os.utime(path, (later, later))
    assert verdict(sound, "--to", "build")["readiness_report"]["state"] == "stale"


def test_a_report_about_a_file_that_is_gone_or_from_the_future_is_history(sound):
    path = report(sound, 12)
    path.write_text(path.read_text(encoding="utf-8").replace("SoT.customer_feedback", "SoT.GONE"), encoding="utf-8")
    assert "is gone since" in verdict(sound, "--to", "build")["readiness_report"]["note"]
    report(sound, 12, when=datetime.now(timezone.utc) + timedelta(days=2))
    assert "in the future" in verdict(sound, "--to", "build")["readiness_report"]["note"]


@pytest.mark.parametrize("text", [
    "", "{", "[]", "{}", "null", '"PASS"', "\x00\xff", '{"last_computed": "yesterday", "summary": {}}',
    '{"last_computed": "2999-01-01T00:00:00+00:00", "summary": {}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"target": "v0.7", "score": "97"}}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"target": "v0.7", "score": true}}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"target": "v0.7", "score": NaN}}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"target": "v0.7", "score": 970}}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"score": 97}}}',
])
def test_a_broken_report_is_named_and_left_out(sound, text):
    (sound / "status").mkdir()
    (sound / "status" / "readiness.json").write_text(text, encoding="latin-1")
    data = verdict(sound, "--to", "build")
    assert data["verdict"] == "PASS" and data["readiness_report"]["state"] == "unreadable"
    assert "left out" in run("--repo", sound, "--to", "build").stdout.splitlines()[-1]


def test_odd_values_inside_a_usable_report_do_not_break_the_verdict(sound):
    path = report(sound, 40, top_blockers=["x", {"file": None, "blocking_epics": "EPIC-01"}])
    data = json.loads(path.read_text(encoding="utf-8"))
    data.update(stages=[], sot_files=None, last_computed=data["last_computed"].replace("+00:00", "Z"))
    path.write_text(json.dumps(data), encoding="utf-8")
    assert verdict(sound, "--to", "build")["verdict"] == "WARN"


def test_the_report_judges_moves_not_single_records(sound):
    report(sound, 12)
    assert verdict(sound, "--all")["verdict"] == "WARN"
    data = verdict(sound, "FEA-001")
    assert data["verdict"] == "PASS" and "left out" in data["readiness_report"]["note"]


def test_no_report_is_normal_and_the_scorer_is_never_run(sound):
    (sound / "scripts").mkdir()
    (sound / "scripts" / NEVER).write_text("open('ran-it', 'w').close()\nraise SystemExit(2)\n", encoding="utf-8")
    data = verdict(sound, "--to", "build")
    assert data["verdict"] == "PASS" and data["readiness_report"]["state"] == "none"
    assert not list(sound.rglob("ran-it")) and not (sound / "status").exists()


# ----------------------------------------------------------------------------- it changes nothing


def snapshot(*roots) -> dict:
    return {p: (p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
            for root in roots for p in [root, *root.rglob("*")]}


def test_no_file_changes_on_disk(sound):
    report(sound, 40)
    skill = sound.parent / (sound.name + "-skill")
    shutil.copytree(SKILL / "scripts", skill, ignore=shutil.ignore_patterns("__pycache__"))
    before = snapshot(sound, skill)
    for args in (*(["--to", m] for m in MOVES), ["--all"], ["FEA-001"], ["CFD-999"], ["nonsense"], []):
        for extra in ([], ["--json"]):
            subprocess.run([sys.executable, str(skill / "verdict.py"), *args, *extra], capture_output=True, cwd=sound)
    assert snapshot(sound, skill) == before  # no write, no deleted report, no __pycache__


def test_the_script_cannot_write_or_reach_the_network():
    code = SCRIPT.read_text(encoding="utf-8")
    code = code[code.index("from __future__"):]
    for word in ("write_text", "write_bytes", "open(", "unlink", "mkdir", "subprocess", "os.system", "urllib",
                 "socket", "requests", "http"):
        assert word not in code, word


# ----------------------------------------------------------------------------- command line


@pytest.mark.parametrize("args", [
    [], ["--to", "ship"], ["--to"], ["--to", "build", "FEA-001"], ["--to", "build", "--all"], ["decide"], ["FEA"],
    ["--all", "--limit", "0"], ["--all", "--today", "soon"], ["--all", "--nope"], ["--all", "--repo", "no-such-folder"],
])
def test_bad_usage_exits_3_and_gives_no_verdict(args):
    out = run(*(args if "--repo" in args else ["--repo", AFTER, *args]))
    assert out.returncode == 3 and out.stdout == "" and "error:" in out.stderr
    assert not re.search(r"PASS|WARN|BLOCK", out.stderr)
    if args == ["decide"]:
        assert "did you mean --to decide?" in out.stderr


@pytest.mark.parametrize("sibling", [None, "raise RuntimeError('broken')", "def ("])
def test_no_script_no_verdict(tmp_path, sibling):
    shutil.copy(SCRIPT, tmp_path / "verdict.py")
    if sibling:
        (tmp_path / "sot_graph.py").write_text(sibling, encoding="utf-8")
    out = run("--repo", AFTER, "--to", "decide", script=tmp_path / "verdict.py")
    assert out.returncode == 3 and out.stdout == "" and out.stderr.startswith("No verdict:")


def test_a_crash_is_never_read_as_a_warning(tmp_path):
    shutil.copy(SCRIPT, tmp_path / "verdict.py")
    code = (SCRIPT.parent / "sot_graph.py").read_text(encoding="utf-8")
    (tmp_path / "sot_graph.py").write_text(
        code.replace("def check_graph(", "def check_graph(*_):\n    raise ValueError('bad')\n\n\ndef old_check(", 1),
        encoding="utf-8")
    out = run("--repo", AFTER, "--to", "decide", script=tmp_path / "verdict.py")
    assert out.returncode == 3 and "No verdict: the check failed (ValueError: bad)" in out.stderr


def test_flags_work_on_either_side_of_the_ids_and_from_a_subfolder(tmp_path):
    root = write_graph(tmp_path, HEALTHY)
    data = json.loads(run("FEA-001", "--json", "UJ-001", "--repo", root).stdout)
    assert data["scope"]["named"] == ["FEA-001", "UJ-001"]
    inside = subprocess.run([sys.executable, str(SCRIPT), "--to", "Build"], cwd=root / "SoT", capture_output=True,
                            text=True, encoding="utf-8")
    assert inside.stdout.startswith("PASS: the move to Build.")


def test_text_and_json_agree_and_the_list_can_be_cut_short(tmp_path):
    graph = copy.deepcopy(HEALTHY)
    for rid in ("CFD-001", "CFD-013", "FEA-001", "KPI-001", "BR-001", "TECH-001"):
        graph[rid]["fields"]["Confidence"] = "5/5 (hope)"
    root = write_graph(tmp_path, graph)
    data, text = verdict(root, "--to", "build"), run("--repo", root, "--to", "build", "--limit", "2").stdout
    assert text.startswith(data["verdict"] + ": ") and len(data["blockers"]) == 6
    assert "\n  2. [error]" in text and "\n  3. " not in text and "and 4 more (--limit 6 shows all)" in text


def test_it_needs_no_third_party_package_and_no_utf8_console():
    bare = subprocess.run([sys.executable, "-S", str(SCRIPT), "--repo", str(AFTER), "--to", "decide"],
                          capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="cp1252"))
    assert bare.returncode == 1 and bare.stdout.startswith("WARN: the move to Decide."), bare.stderr


# ----------------------------------------------------------------------------- the skill's own promises


def text_of(*parts: str) -> str:
    return SKILL.joinpath(*parts).read_text(encoding="utf-8")


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def test_the_front_door_cannot_write_and_knows_three_verdicts():
    door = text_of("SKILL.md")
    tools = re.search(r"^allowed-tools: (.*)$", door, re.M).group(1)
    assert not re.search(r"Edit|Write|Web|Bash\(\*\)", tools) and "Bash(python3 *)" in tools
    assert all(word in door for word in ("PASS", "WARN", "BLOCK"))
    assert "no conditional pass" in flat(door).lower()
    assert "readiness.py run" in door  # named only to forbid it
    everything = door + text_of("playbooks", "gate-review.md") + text_of("playbooks", "graph-health.md")
    assert not re.search(r"\bplanes?\b", everything, re.I)


def verdict_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("check_verdict", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_playbook_and_the_script_draw_the_same_scope():
    gate, moves = flat(text_of("playbooks", "gate-review.md")), verdict_module().MOVES
    assert set(moves) == set(MOVES)
    for name, move in moves.items():
        row = re.search(rf"\| \*\*{name.title()}\*\* \|[^|]*\|[^|]*\|", gate)
        assert row, name
        assert move.starts.lower() in row.group(0).lower(), name
        for need in move.needs:
            assert need.what.lower() in row.group(0).lower(), need.what
    assert "draft" in gate.split("| **Decide** |")[0][-900:].lower()


NAMED_FAILURES = [
    "Solution disguised as problem", "Rare edge case", "No willingness to pay", "Competitor blindness",
    "Feature parity trap", "Wrong product type", "Pricing without validation", "Vanity KPI", "No moat",
    "Demographic persona", "Journeys don't match features", "Vague risk", "No risk mitigation", "Build everything",
    "No alternatives considered", "Epic too large", "No test coverage", "No traceability", "No rollback",
    "Theoretical runbook", "No monitoring", "No feedback loop",
]


@pytest.mark.parametrize("name", NAMED_FAILURES)
def test_each_named_failure_can_be_found(name):
    assert name.lower() in flat(text_of("playbooks", "gate-review.md")).lower()


def test_the_detection_question_is_word_for_word():
    question = ("If I swapped in a wildly different artifact here, would this score change for a genuine quality "
                "reason, or only because I padded the inputs?")
    assert question in flat(text_of("playbooks", "graph-health.md").replace("\n> ", " "))


def test_the_accepted_risk_we_hand_over_passes_the_check(tmp_path):
    """Check writes nothing, but the words it gives must be ready to paste."""
    block = re.search(r"^```\n(## BR-NNN \|.*?)^```$", text_of("playbooks", "gate-review.md"), re.M | re.S).group(1)
    root = tmp_path / "signage"
    shutil.copytree(AFTER, root)
    rules_file = root / "SoT" / "SoT.BUSINESS_RULES.md"
    rules_file.write_text("---\ntemplate_state: active\n---\n\n# Rules\n\n" + block.replace("BR-NNN", "BR-090"),
                          encoding="utf-8")
    graph = sg.load_graph(root)
    assert graph.records["BR-090"].spec.name == "Rule"
    assert [f for f in sg.check_graph(graph, {"BR-090"}) if f.severity != "info"] == []
    assert verdict(root, "--to", "decide")["verdict"] == "WARN"  # accepting a risk does not clear it


# ----------------------------------------------------------------------------- evals

CASES = sorted((PLUGIN / "evals").glob("check-*"))


def test_there_are_enough_cases_and_each_can_be_graded():
    assert len(CASES) >= 3
    for case in CASES:
        assert (case / "prompt.md").is_file() and list(case.glob("graders/*.md")), case.name
        types = [re.search(r"^type: (\w+)$", g.read_text(encoding="utf-8"), re.M).group(1) for g in case.glob("graders/*.md")]
        assert set(types) & {"regex", "tool_used"}, case.name


@pytest.mark.parametrize("case", CASES, ids=lambda p: p.name)
def test_every_case_proves_nothing_was_edited(case):
    guards = [g.read_text(encoding="utf-8") for g in case.glob("graders/*.md")]
    for tool in ("Edit", "Write"):
        assert any(re.search(rf"^tool: {tool}$", g, re.M) and re.search(r"^max: 0$", g, re.M)
                   and re.search(r"^min: 0$", g, re.M) for g in guards), tool


@pytest.mark.parametrize("case", CASES, ids=lambda p: p.name)
def test_each_fixture_sets_the_scene_its_graders_expect(case, tmp_path):
    """A file grader that asserts "unchanged" must match the fixture before the skill runs."""
    subprocess.run(["bash", str(case / "fixture.sh")], cwd=tmp_path, check=True, capture_output=True)
    graders = [g.read_text(encoding="utf-8") for g in case.glob("graders/*.md")]
    for text in graders:
        where = re.search(r"^target: \{ source: file, path: (\S+) \}$", text, re.M)
        if where:
            pattern = re.search(r"^pattern: '(.*)'$", text, re.M).group(1)
            assert re.search(pattern, (tmp_path / where.group(1)).read_text(encoding="utf-8")), pattern
    expected = [w for w in ("PASS", "WARN", "BLOCK") if any(rf"\b{w}\b" in g for g in graders)]
    assert [verdict(tmp_path, "--to", "decide")["verdict"]] == expected
