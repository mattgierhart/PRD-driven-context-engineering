"""Tests for the Check verb: its two scripts in full, and the promises its text makes.

The worst thing Check can do is say PASS when it should not. The section "wrong PASSes" holds every
one found so far, by a reviewer or by bending a sound project one record at a time.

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

from graph_helpers import AFTER, HEALTHY, PLUGIN, sg, write_graph

SKILL = PLUGIN / "skills" / "check"
SCRIPT = SKILL / "scripts" / "verdict.py"
BEFORE = AFTER.parent / "before"
MOVES = ("decide", "shape", "build", "learn", "explore")
NEVER = "readiness.py"
RIVALS = ("Direct", "Direct", "Direct", "Adjacent", "Adjacent", "Workaround", "Do-nothing")
FEEDBACK = "SoT/SoT.customer_feedback.md"
PASSED = "Passing, 2026-12-20"
SIGNED = 'Founder, 2026-12-15: "Yes, this one."'
AIM = "designed-for → BR-002"


def row(rtype, links, sections=None, **fields) -> dict:
    base = {"Type": rtype, "Status": "Proposed", "Confidence": "2/5 (basis)", "Source": "test, 2026-12-10",
            "Next Target": "ask three more"}
    if sg.TYPES[rtype.lower()].kind in sg.CHOICES:  # somebody's call: no score, and nothing that would raise one
        del base["Confidence"], base["Next Target"]
    base.update({k.replace("_", " "): v for k, v in fields.items()})
    return {"fields": base, "links": links, "sections": sections or {}}


def aimed(graph: dict) -> dict:
    """Every linked Shape record names the Target rule in force, while there is one."""
    for rec in graph.values():
        links = [link for link in rec["links"] if link != AIM]
        shaped = rec["fields"].get("Type") in ("Value", "Persona", "Feature", "Metric", "Journey")
        rec["links"] = links + [AIM] * bool(links and shaped and "BR-002" in graph)
    return graph


def make_sound() -> dict:
    """The healthy graph, complete enough for every move: a full Landscape, and an epic whose tests passed."""
    graph = aimed(copy.deepcopy(HEALTHY))
    graph["CFD-020"] = row("Landscape", [])
    for n, category in enumerate(RIVALS, 21):
        graph[f"CFD-0{n}"] = row("Competitor", ["part-of → CFD-020", "supports → CFD-020"], Category=category,
                                 Evidence_Tier="2", Confidence="3/5 (specific)", sections={
                                     "What we saw": "Venues use it for one screen and give up when a second price changes."})
    graph["EPIC-01"]["fields"].update({"State": "Testing", "Completed": 'Founder, 2026-12-21: "It works."'})
    for test in ("TEST-001", "TEST-002"):
        graph[test]["fields"]["Result"] = PASSED
    return graph


SOUND = make_sound()


def change(rid, links=None, drop="", graph=None, like="", **fields) -> dict:
    """The sound graph with one record bent, or added as a copy of `like`."""
    graph = copy.deepcopy(graph or SOUND)
    rec = graph.setdefault(rid, copy.deepcopy(SOUND[like]) if like else {"fields": {}, "links": [], "sections": {}})
    if links is not None:
        rec["links"] = links
    rec["fields"].pop(drop, None)
    rec["sections"].pop(drop, None)
    rec["fields"].update({k.replace("_", " "): v for k, v in fields.items()})
    return aimed(graph)


def without(*ids) -> dict:
    return aimed({i: r for i, r in copy.deepcopy(SOUND).items() if i not in ids})


def untyped(*types) -> dict:
    """The sound graph without any record of these types."""
    return aimed({i: r for i, r in copy.deepcopy(SOUND).items() if r["fields"]["Type"] not in types})


def run(*args, script=SCRIPT, **env) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, [script, *args])], capture_output=True, text=True,
                          encoding="utf-8", env=dict(os.environ, **env))


def verdict(root, *args) -> dict:
    out = run("--repo", root, "--json", *args)
    data = json.loads(out.stdout)
    assert out.returncode == data["exit_code"] == {"PASS": 0, "WARN": 1, "BLOCK": 2, None: 3}[data["verdict"]]
    return data


def text(root, *args) -> list:
    return run("--repo", root, *args).stdout.splitlines()


def rules(data: dict) -> list:
    return [(b["id"], f["rule"]) for b in data["blockers"] for f in b["findings"]]


def asked(data: dict) -> dict:
    return {q["gap"]: q["ids"] for q in data["questions"]}


def needs_rule(name: str):
    return pytest.mark.skipif(name not in sg.RULES, reason=f"needs `{name}` in shared/scripts/sot_graph.py")


needs_note = pytest.mark.skipif("coverage_note" not in Path(sg.__file__).read_text(encoding="utf-8"),
                                reason="needs the Coverage Note field in shared/scripts/sot_graph.py")

# ----------------------------------------------------------------------------- the verdict


@pytest.mark.parametrize("project, move, expected, first, hand_to", [
    (AFTER, "decide", "WARN", "CFD-011", "explore"),
    *[(BEFORE, m, "BLOCK", "no Landscape", "explore") for m in ("decide", "shape", "build", "learn")],
    *[(AFTER, m, "BLOCK", "no Product Type rule and no Target rule", "decide") for m in ("shape", "build", "learn")],
], ids=lambda v: getattr(v, "name", v))
def test_every_move_on_the_signage_example(project, move, expected, first, hand_to):
    data = verdict(project, "--to", move)
    top = data["to_fix"][0]
    assert (data["verdict"], top["hand_to"]) == (expected, hand_to)
    assert first in (top.get("id") or top["what"])
    if project == AFTER and move == "decide":
        assert rules(data) == [("CFD-011", "landscape-quota")] and data["missing"] == []


@pytest.mark.parametrize("move", MOVES)
def test_a_sound_graph_passes_every_move_and_says_how_weak_it_is(tmp_path, move):
    root = write_graph(tmp_path, SOUND)
    data = verdict(root, "--to", move)
    assert (data["verdict"], data["to_fix"], data["elsewhere"]) == ("PASS", [], {"errors": [], "warnings": 0})
    assert data["weakest"]["confidence"] == 2  # a stated 2/5 is no warning, but it is never hidden
    first, why, fix, weakest = text(root, "--to", move)[:4]
    assert first.startswith(f"PASS: the move to {move.title()}") and "so you decide" in first
    assert "Still waiting for your yes or no: BR-001, BR-002" in first  # PASS is not the person's yes
    assert why == "Why: at its weakest it rests on 2/5, stated honestly." and fix == "Fix first: nothing."
    assert weakest.startswith("Weakest point: 2/5 on CFD-001")


def test_the_first_three_lines_say_whether_why_and_what_first(tmp_path):
    lines = text(write_graph(tmp_path / "a", change("CFD-001", Confidence="5/5 (sure)")), "--to", "build")
    assert lines[0] == "BLOCK: the move to Build. Stop. Its one feature is not accepted yet."
    assert lines[1].startswith("Why: CFD-001 (Title of CFD-001): states 5/5")
    assert lines[2].startswith("Fix first: CFD-001: lower the score") and lines[2].endswith("→ Explore.")
    assert lines[3].startswith("Weakest point: 2/5 on CFD-001")  # worth what it earns, not what it states
    lines = text(write_graph(tmp_path / "b", untyped("Rule", "Feature")), "--to", "build")
    assert lines[1].startswith("Why: there is no Product Type rule and no Target rule yet.")
    assert lines[2] == "Fix first: write the Product Type rule and Target rule → Decide. Then Shape, then Build: 3 moves in all."
    assert text(write_graph(tmp_path / "c", change("KPI-001", drop="Window")), "--to", "decide")[0].endswith("Not yet.")


@pytest.mark.parametrize("yes, words", [(0, "None of the 3 features is accepted yet."), (1, "1 of the 3 features is accepted."),
                                        (2, "2 of the 3 features are accepted."), (3, "")])
def test_moving_to_build_line_1_says_how_many_features_are_accepted(tmp_path, yes, words):
    """Ruling 54. PASS with nobody's yes on the scope read the same as PASS with everybody's."""
    graph = change("UJ-001", links=["designed-for → PER-001, KPI-001", "requires → FEA-001, FEA-002, FEA-003", "derived-from → CFD-013"])
    for n in (1, 2, 3):
        graph = change(f"FEA-00{n}", like="FEA-001", graph=graph, **(dict(Status="Accepted", Decided_By=SIGNED) if n <= yes else {}))
    for root, start in ((write_graph(tmp_path / "a", graph), "PASS"),
                        (write_graph(tmp_path / "b", change("KPI-001", drop="Window", graph=graph)), "WARN")):
        first = text(root, "--to", "build")[0]
        assert first.startswith(start) and (first.endswith(words) if words else "feature" not in first)
        assert "accepted" not in text(root, "--to", "decide")[0]


@pytest.mark.parametrize("rid, bend, rule, expected", [
    ("CFD-013", dict(Confidence="4/5 (hope)"), "over-claimed", "BLOCK"),
    ("FEA-001", dict(drop="Class"), "missing-field", "BLOCK"),
    ("TECH-001", dict(Status="Accepted"), "unsigned-acceptance", "BLOCK"),
    ("KPI-001", dict(drop="Kill Threshold"), "expected-field", "WARN"),
    ("TECH-001", dict(Reversibility="One-way"), "one-way-door", "WARN"),
    ("TECH-001", dict(links=["informed-by → CFD-002, CFD-003, BR-001", "conflicts-with → BR-001"]), "conflict", "WARN"),
])
def test_any_error_blocks_and_any_warning_warns(tmp_path, rid, bend, rule, expected):
    data = verdict(write_graph(tmp_path, change(rid, **bend)), "--to", "build")
    assert data["verdict"] == expected and rule in {r for _, r in rules(data)}


# Each must-not-lose item that the harvest marks "enforced", by its number there.
@pytest.mark.parametrize("item, rid, bend, rule", [
    ("B-15", "CFD-001", dict(drop="Cost"), "problem-elements"),
    ("B-15", "CFD-018", dict(links=["designed-for → KPI-001"], Confidence="2/5 (hope)"), "over-claimed"),
    ("B-17", "KPI-001", dict(drop="Target"), "expected-field"),
    ("B-18", "UJ-001", dict(links=["designed-for → PER-001, KPI-001", "derived-from → CFD-013"]), "expected-link"),
    ("B-19", "TECH-001", dict(drop="Options"), "expected-field"),
    ("B-21", "EPIC-01", dict(links=[]), "epic-without-specs"),
    ("B-21", "TEST-001", dict(links=[]), "test-verifies-nothing"),
    ("C-1", "CFD-030", dict(like="CFD-002", links=[]), "orphan-evidence"),
    ("C-4", "FEA-001", dict(links=[]), "orphan-feature"),
    ("C-7", "BR-001", dict(links=["driven-by → CFD-001"]), "unknown-predicate"),
    ("C-11", "CFD-001", dict(Confidence="5/5 (sure)"), "over-claimed"),
    ("C-13", "BR-001", dict(drop="Source"), "missing-field"),
    ("C-14", "CFD-001", dict(drop="Next Target"), "next-target"),
    ("C-21", "BR-001", dict(links=["informed-by → CFD-001, CFD-777"]), "unresolved-link"),
])
def test_enforced(tmp_path, item, rid, bend, rule):
    data = verdict(write_graph(tmp_path, change(rid, **bend)), "--all")
    assert data["verdict"] in ("WARN", "BLOCK") and rule in {r for i, r in rules(data) if i == rid}, item


def test_one_id_used_twice_blocks(tmp_path):
    """C-21, the other half."""
    root = write_graph(tmp_path, SOUND)
    (root / "PRD.md").write_text("# PRD\n\n## BR-001 | Said again\n\n- **Type:** Rule\n", encoding="utf-8")
    data = verdict(root, "--all")
    assert data["verdict"] == "BLOCK" and ("BR-001", "duplicate-id") in rules(data)


def test_every_rule_has_a_fix_and_somebody_to_do_it(tmp_path):
    """A BLOCK or WARN nobody can act on is the second-worst thing Check can do."""
    module = verdict_module()
    shared = {r for r, severity in sg.RULES.items() if severity != "info"}
    own = set(re.findall(r"^  (?:error|warn) +([a-z-]+) ", module.__doc__, re.M))  # the list in the docstring
    assert len(own) >= 15 and not (shared | own) - set(module.FIXES)
    assert set(module.FIXES) - shared - own <= {"readiness-report"}
    for rid, verb in (("CFD-001", "explore"), ("CFD-013", "shape"), ("BR-001", "decide"), ("EPIC-01", "build"),
                      ("CFD-015", "learn"), (FEEDBACK, "explore"), ("PRD.md", "shape"), ("NOPE-1", "you")):
        assert module.hand_to(sg.load_graph(write_graph(tmp_path, SOUND)), "", rid) == verb


# ----------------------------------------------------------------------------- what has to exist first


@pytest.mark.parametrize("move, gone, verb, words, expected", [
    ("decide", ("Problem", "Pattern", "Opportunity"), "explore", "no claim about a problem", "BLOCK"),
    *[(move, ("Landscape",), "explore", "no Landscape yet, so what people use today is not in one place", "BLOCK")
      for move in ("decide", "shape", "build", "learn")],  # ruling 141
    ("shape", ("Rule",), "decide", "no Product Type rule and no Target rule", "BLOCK"),
    ("build", ("Journey", "Metric"), "shape", "no metric and no journey", "BLOCK"),
    ("build", ("Rule",), "decide", "no Product Type rule and no Target rule", "BLOCK"),
    ("learn", ("Rule",), "decide", "no Product Type rule and no Target rule", "BLOCK"),
    ("learn", ("Feature",), "shape", "no feature", "BLOCK"),
    ("explore", ("Feedback", "Reading", "Opportunity", "Lesson"), "learn", "no feedback, reading, opportunity", "BLOCK"),
])
def test_a_move_needs_what_its_verb_and_the_earlier_ones_start_from(tmp_path, move, gone, verb, words, expected):
    graph = untyped(*gone)
    if move == "explore":  # nobody can have heard back before something is released
        graph["EPIC-01"]["fields"]["State"] = "Complete"
    data = verdict(write_graph(tmp_path, graph), "--to", move)
    assert data["verdict"] == expected
    assert data["missing"][0]["hand_to"] == verb and words in data["missing"][0]["what"]


def test_the_first_gap_on_the_path_is_named_first(tmp_path):
    """The three gaps between a claim and a release, in the order the moves run, not in the order of size."""
    data = verdict(write_graph(tmp_path, untyped("Rule", "Feature", "Epic")), "--to", "learn")
    assert [m["hand_to"] for m in data["missing"]] == ["decide", "shape", "build"]
    assert [p["move"] for p in data["path"]] == ["decide", "shape", "build"]


def test_a_wrong_claim_comes_before_a_missing_feature(tmp_path):
    graph = untyped("Feature")
    graph["CFD-001"]["fields"]["Confidence"] = "5/5 (sure)"
    data = verdict(write_graph(tmp_path, graph), "--to", "build")
    assert data["to_fix"][0]["id"] == "CFD-001" and "what" in data["to_fix"][1]


def test_some_work_needs_no_technology_choice(tmp_path):
    data = verdict(write_graph(tmp_path, untyped("Decision")), "--to", "build")
    assert data["verdict"] == "PASS" and "no-technology-choice" in asked(data)


@pytest.mark.parametrize("state, epic_words", [("In Progress", "EPIC-01 says `In Progress`"), ("Planned", "`Planned`")])
def test_an_epic_that_is_not_finished_is_not_ready_for_learn(tmp_path, state, epic_words):
    root = write_graph(tmp_path, change("EPIC-01", State=state))
    data = verdict(root, "--to", "learn")
    assert data["verdict"] == "BLOCK" and epic_words in data["missing"][0]["what"]
    assert verdict(root, "--to", "learn", "EPIC-01")["verdict"] == "BLOCK"


def test_the_first_round_of_explore_needs_no_check():
    data = verdict(BEFORE, "--to", "explore")
    assert data["verdict"] is None
    lines = text(BEFORE, "--to", "explore")
    assert lines[0].startswith("NO VERDICT NEEDED: the move to Explore.") and "go ahead" in lines[0]
    assert not re.search(r"\b(PASS|WARN|BLOCK)\b", "\n".join(lines))


def test_empty_and_untyped_graphs_block_and_never_pass(tmp_path):
    (tmp_path / "none").mkdir()
    (tmp_path / "fresh" / "SoT").mkdir(parents=True)
    (tmp_path / "fresh" / "PRD.md").write_text("# PRD\n", encoding="utf-8")
    dead = write_graph(tmp_path / "dead", change("CFD-001", Status="Rejected", graph={"CFD-001": SOUND["CFD-001"]}))
    for root, words in ((tmp_path / "none", "there is no SoT/, PRD.md or epics/ in"), (tmp_path / "fresh", "no records yet"),
                        (dead, "every record here is rejected or superseded")):
        for scope in (["--to", "decide"], ["--to", "learn"], ["--all"]):
            data = verdict(root, *scope)
            assert data["verdict"] == "BLOCK" and words in data["missing"][0]["what"]


def test_an_older_project_is_told_which_line_to_add_and_where(tmp_path):
    old = write_graph(tmp_path, {i: {"fields": {"Status": "Active"}, "links": [], "sections": {}}
                                 for i in ("BR-001", "BR-002", "CFD-001", "API-001")})
    data = verdict(old, "--all")
    assert data["verdict"] == "BLOCK" and "none of the 4 records has a Type line" in data["missing"][0]["what"]
    assert data["missing"][0]["fix"].startswith("start with CFD-001: add `- **Type:** ")  # the first verb on the path
    claim, rule = verdict(old, "--to", "shape")["missing"][:2]
    assert claim["fix"].endswith("; or if CFD-001 already says it, give it `- **Type:** Problem`")
    assert "or if one of BR-001, BR-002 already says it, give it `- **Type:** Rule` and `- **Kind:** Product Type`" in rule["fix"]
    api = verdict(old, "API-001")
    assert api["verdict"] == "BLOCK" and "no checks for API records" in api["missing"][0]["what"]


# ----------------------------------------------------------------------------- wrong PASSes: the seven the reviews reproduced


def test_wrong_pass_1_tests_that_never_ran(tmp_path):
    for state, rule, fix in (("Testing", "tests-never-run", "run the tests and record the Result"), (
            "Complete", "complete-untested", "write any test it lacks, run them all and record the Result, or reopen the epic")):
        graph = change("TEST-001", Result="Not run", graph=change("TEST-002", Result="Not run",
                                                                  graph=change("EPIC-01", State=state)))
        root = write_graph(tmp_path / state, graph)
        data = verdict(root, "--to", "learn")
        assert data["verdict"] == "BLOCK" and rules(data) == [("EPIC-01", rule)]  # said once, not by both scripts
        assert text(root, "--to", "learn")[2] == f"Fix first: EPIC-01: {fix} → Build."
    assert verdict(write_graph(tmp_path / "c", graph), "--all")["verdict"] == "BLOCK"  # Complete says it was tested


def test_wrong_pass_1b_some_tests_never_ran(tmp_path):
    data = verdict(write_graph(tmp_path, change("TEST-002", Result="Not run")), "--to", "learn")
    assert data["verdict"] == "WARN" and rules(data) == [("EPIC-01", "tests-not-run")]


@pytest.mark.parametrize("first, second, expected, said", [
    ("Not run", PASSED, "WARN", [("EPIC-01", "complete-untested")]),
    ("Failing, 2026-12-20", PASSED, "BLOCK", [("TEST-001", "failing-test")]),
    ("Failing, 2026-12-20", "Not run", "BLOCK", [("EPIC-01", "complete-untested"), ("TEST-001", "failing-test")]),
    # The graph check reads the first word, so only Check sees that a run was not whole.
    ("Passing (2 of 9), 2026-12-20", PASSED, "WARN", [("EPIC-01", "tests-not-run")]),
    ("Passing (2 of 9), 2026-12-20", "Passing, 3 failed, 2026-12-20", "BLOCK", [("EPIC-01", "tests-never-run")]),
    ("Passing (2 of 9), 2026-12-20", "Not run", "BLOCK", [("EPIC-01", "tests-never-run"), ("EPIC-01", "complete-untested")]),
])
def test_wrong_pass_1c_a_complete_epic_hears_each_thing_once(tmp_path, first, second, expected, said):
    graph = change("TEST-001", Result=first, graph=change("TEST-002", Result=second, graph=change("EPIC-01", State="Complete")))
    for scope in (["--to", "learn"], ["EPIC-01"]):
        data = verdict(write_graph(tmp_path, graph), *scope)
        assert data["verdict"] == expected and rules(data) == said


def test_wrong_pass_1d_a_complete_epic_with_no_test_at_all(tmp_path):
    data = verdict(write_graph(tmp_path, change("EPIC-01", State="Complete", graph=untyped("Test"))), "--to", "learn")
    assert data["verdict"] == "BLOCK" and rules(data) == [("EPIC-01", "complete-untested")]


def test_wrong_pass_2_a_floor_nobody_looked_at(tmp_path):
    for move in ("decide", "shape"):
        assert verdict(write_graph(tmp_path / move, HEALTHY), "--to", move)["verdict"] == "BLOCK"  # no Landscape
    after = tmp_path / "after"
    shutil.copytree(AFTER, after)
    file = after / FEEDBACK
    head, tail = file.read_text(encoding="utf-8").split("## CFD-011", 1)
    file.write_text(head + "## CFD-011" + tail.replace("**Status:** Proposed", "**Status:** Rejected", 1), encoding="utf-8")
    assert verdict(after, "--to", "decide")["verdict"] == "BLOCK"  # rejecting the thin one makes it worse, not better


@pytest.mark.parametrize("graph, expected", [
    (without("BR-001", "BR-002"), "BLOCK"), (without("BR-002"), "BLOCK"),
    (change("BR-002", drop="Source"), "BLOCK"), (change("BR-002", Status="Accepted"), "BLOCK"),
    (change("BR-001", Status="Rejected", Decided_By=SIGNED), "BLOCK"),
], ids=["no rules", "no target", "a target with no source", "unsigned target", "rejected product type"])
def test_wrong_pass_3_the_rules_every_later_move_builds_on(tmp_path, graph, expected):
    root = write_graph(tmp_path, graph)
    for args in (["shape"], ["build"], ["learn"], ["build", "FEA-001"], ["learn", "EPIC-01"]):
        assert verdict(root, "--to", *args)["verdict"] == expected, args


@pytest.mark.parametrize("move, prefix, file, body", [
    ("build", "FEA", "PRD.md", "## FEA-002 | Pay by card\n\n**Type:** Feature\n**Confidence:** 5/5 (sure)\n**Priority:** P0\n"),
    ("shape", "BR", "SoT/SoT.BUSINESS_RULES.md", "## BR-009 | Bars first\n\n**Type**: Business Rule\n"),
    ("decide", "BR", "SoT/SoT.BUSINESS_RULES.md", "## BR-009 | Bars first\n\n**Type**: Business Rule\n"),
    ("decide", "CFD", FEEDBACK, "## CFD-099 | They never do this\n\n**Type**: Interview\n\n- `contradicts → CFD-001`\n"),
    ("learn", "EPIC", "epics/EPIC-02-pay.md", "# EPIC-02 | Pay by card\n\n**State**: Complete\n"),
])
def test_wrong_pass_4_records_no_check_could_read(tmp_path, move, prefix, file, body):
    root = write_graph(tmp_path, SOUND)
    before = (root / file).read_text(encoding="utf-8") if (root / file).is_file() else ""
    (root / file).write_text(before + "\n" + body, encoding="utf-8")
    data = verdict(root, "--to", move)
    assert data["verdict"] == "WARN" and (prefix, "not-judged") in rules(data)
    message = next(b["findings"][0]["message"] for b in data["blockers"] if b["id"] == prefix)
    assert message.startswith("1 of ") and "**Type:**" in message


@needs_rule("rests-on-retired")
@pytest.mark.parametrize("move, rid, links, gone", [
    ("build", "UJ-001", ["designed-for → PER-001, KPI-001", "requires → FEA-001, FEA-002", "derived-from → CFD-013"], "FEA-002"),
    ("shape", "BR-001", ["informed-by → CFD-001, CFD-040"], "CFD-040"),
    ("learn", "UJ-001", ["designed-for → PER-001, KPI-001", "requires → FEA-001, FEA-002", "derived-from → CFD-013"], "FEA-002"),
])
def test_wrong_pass_5_what_rests_on_a_rejected_record(tmp_path, move, rid, links, gone):
    graph = change(gone, like="FEA-001" if gone == "FEA-002" else "CFD-002", Status="Rejected", graph=change(rid, links=links))
    data = verdict(write_graph(tmp_path, graph), "--to", move)
    assert data["verdict"] == "WARN" and (rid, "rests-on-retired") in rules(data)


def test_wrong_pass_6_a_named_record_that_no_longer_holds(tmp_path):
    root = write_graph(tmp_path, change("BR-003", like="BR-002", links=["informed-by → CFD-001", "supersedes → BR-002"],
                                        graph=change("BR-002", Status="Superseded")))
    for args in (["BR-002"], ["BR-002", "FEA-001"], ["--to", "build", "BR-002"]):
        data = verdict(root, *args)
        assert data["verdict"] == "BLOCK" and "BR-002 is superseded" in data["missing"][0]["what"]
        assert "ask about BR-003, which replaces it" in data["missing"][0]["fix"]
    assert verdict(root, "BR-002", "FEA-001")["inactive"] == ["BR-002"]


def test_wrong_pass_7_a_named_epic_is_not_the_move(tmp_path):
    graph = {i: copy.deepcopy(HEALTHY[i]) for i in ("CFD-001", "CFD-002", "CFD-003", "CFD-013", "KPI-001", "FEA-001", "EPIC-01")}
    graph["EPIC-01"]["links"], graph["EPIC-01"]["fields"]["State"] = ["implements → FEA-001"], "Testing"
    root = write_graph(tmp_path / "a", graph)
    data = verdict(root, "--to", "learn", "EPIC-01")
    assert data["verdict"] == "BLOCK"
    assert "no Landscape" in data["missing"][0]["what"] and "no Product Type rule" in data["missing"][1]["what"]
    assert ("EPIC-01", "tests-never-run") in rules(data)
    alone = text(write_graph(tmp_path / "b", SOUND), "EPIC-01")[0]
    assert alone.startswith("PASS: EPIC-01 only.") and "What a move needs was not checked." in alone


# ----------------------------------------------------------------------------- wrong PASSes: found since


def against(rid, **fields) -> dict:
    return change("CFD-040", like="CFD-002", links=[f"contradicts → {rid}"], **fields)


@pytest.mark.parametrize("move, graph, rid, rule, expected", [
    # Something on record says the opposite, and nobody answered it.
    ("build", against("KPI-001"), "KPI-001", "contradicted", "WARN"),
    ("build", against("UJ-001"), "UJ-001", "contradicted", "WARN"),
    ("shape", against("BR-001"), "BR-001", "contradicted", "WARN"),
    ("decide", against("CFD-002"), "CFD-002", "contradicted", "WARN"),
    ("decide", change("CFD-040", like="CFD-001", links=["contradicts → CFD-001", "supported-by → CFD-002, CFD-003"]), "CFD-001", "contradicted", "WARN"),
    ("shape", against("BR-001", Source="call, 2026-12-20", graph=change("BR-001", Status="Accepted", Decided_By=SIGNED)),
     "BR-001", "contradicted", "WARN"),
    ("shape", change("BR-009", like="BR-001"), "BR-001", "two-product-types", "WARN"),
    # A field that is there and says nothing.
    ("decide", change("CFD-001", Cost="TBD"), "CFD-001", "placeholder", "WARN"),
    ("build", change("KPI-001", Target="[number, date]"), "KPI-001", "placeholder", "WARN"),
    ("shape", change("BR-001", Review_Trigger="to be decided"), "BR-001", "placeholder", "WARN"),
    ("learn", change("EPIC-01", Goal="?"), "EPIC-01", "placeholder", "WARN"),
    # An acceptance nobody gave.
    ("shape", change("BR-001", Status="Accepted", Decided_By="[role, date, words]"), "BR-001", "placeholder", "BLOCK"),
    ("shape", change("BR-001", Status="Accepted", Decided_By='Claude, 2026-12-15: "Good."'), "BR-001", "signed-by-agent", "BLOCK"),
    ("shape", change("BR-001", Status="Accepted", Decided_By="Founder"), "BR-001", "thin-signature", "WARN"),
    ("shape", change("BR-001", Status="Accepted", Decided_By="Founder, 2026-12-15"), "BR-001", "thin-signature", "WARN"),
    # A status, score or count that says more than the record does.
    ("decide", change("CFD-001", Status="Rejcted"), "CFD-001", "unread-status", "WARN"),
    ("decide", change("CFD-001", Status="~~Proposed~~ Rejected"), "CFD-001", "unread-status", "WARN"),
    ("decide", change("CFD-002", Confidence="5/5 (they loved it)", Evidence_Tier="4"), "CFD-002", "evidence-overrated", "WARN"),
    # A Type with a typo in it: no type check ran, so the record dropped out of the move without a word.
    ("decide", change("CFD-040", like="CFD-001", Type="Problm"), "CFD-040", "unknown-type", "WARN"),
    ("shape", change("CFD-013", Type="TBD"), "CFD-013", "unknown-type", "WARN"),
    ("build", change("FEA-009", like="FEA-001", Type="Featur"), "FEA-009", "unknown-type", "WARN"),
    ("learn", change("TEST-009", like="TEST-001", Type="Tst"), "TEST-009", "unknown-type", "WARN"),
    # Work that is not as finished as its first word says.
    ("learn", change("TEST-001", Result="Passing (2 of 9)"), "EPIC-01", "tests-not-run", "WARN"),
    ("learn", change("TEST-001", Result="Passing, 3 failed"), "EPIC-01", "tests-not-run", "WARN"),
    ("learn", without("TEST-002"), "EPIC-01", "spec-without-test", "WARN"),
    ("learn", without("TEST-001"), "EPIC-01", "spec-without-test", "WARN"),
    ("learn", change("TEST-001", Status="Rejected"), "EPIC-01", "spec-without-test", "WARN"),
    ("learn", change("EPIC-02", like="EPIC-01", State="Planned", graph=change(
        "EPIC-01", links=["implements → FEA-001, UJ-001", "depends-on → EPIC-02"])), "EPIC-01", "early-start", "WARN"),
    ("learn", change("FEA-002", like="FEA-001", graph=change(
        "FEA-001", links=SOUND["FEA-001"]["links"] + ["requires → FEA-002"])), "EPIC-01", "unfinished-below", "WARN"),
    ("learn", change("EPIC-01", State="Shipped", graph=change("EPIC-02", like="EPIC-01")), "EPIC-01", "invalid-value", "BLOCK"),
    # A link nobody could follow may be the one that matters.
    ("shape", change("CFD-040", like="CFD-002", links=["disputes → BR-001"]), "CFD-040", "unknown-predicate", "BLOCK"),
], ids=lambda v: v if isinstance(v, str) else "")
def test_wrong_passes_found_since(tmp_path, move, graph, rid, rule, expected):
    data = verdict(write_graph(tmp_path, graph), "--to", move)
    assert (rid, rule) in rules(data) and data["verdict"] == expected


@pytest.mark.parametrize("rid, section", [("FEA-001", "Done When"), ("UJ-001", "Steps"), ("BR-001", "Options"),
                                          ("EPIC-01", "Session State"), ("TEST-001", "Scenario")])
@pytest.mark.parametrize("words", ["TBD", "", "1. TBD"])
def test_a_heading_with_nothing_under_it_is_not_an_answer(tmp_path, rid, section, words):
    graph = copy.deepcopy(SOUND)
    graph[rid]["sections"][section] = words
    data = verdict(write_graph(tmp_path, graph), "--to", "learn")
    assert data["verdict"] == "WARN" and rules(data) == [(rid, "placeholder")]


@pytest.mark.parametrize("move, rid, field, second, expected", [
    ("decide", "CFD-001", "Status", "Rejected", "WARN"),
    ("decide", "CFD-001", "Confidence", "1/5 (nobody confirmed it)", "WARN"),
    ("shape", "BR-002", "Status", "Superseded", "WARN"),
    ("learn", "TEST-001", "Result", "Failing", "WARN"),
    ("decide", "CFD-001", "Status", "Proposed", "PASS"),
])
def test_a_field_written_twice_is_not_read_as_its_first_line(tmp_path, move, rid, field, second, expected):
    root = write_graph(tmp_path, SOUND)
    path = root / sg.load_graph(root).records[rid].file
    head, tail = path.read_text(encoding="utf-8").split(f"## {rid} ", 1)
    tail = re.sub(rf"(- \*\*{field}:\*\* .*)", rf"\1\n- **{field}:** {second}", tail, count=1)
    path.write_text(f"{head}## {rid} {tail}", encoding="utf-8")
    data = verdict(root, "--to", move)
    assert data["verdict"] == expected and ((rid, "said-twice") in rules(data)) == (expected != "PASS")


@pytest.mark.parametrize("move, rid, fields, expected", [
    ("shape", "BR-002", dict(Status="Accepted, pending legal", Decided_By=SIGNED), "BR-002 says `Accepted, pending legal`"),
    ("decide", "CFD-001", dict(Status="Accepted, then rejected 2026-12-20"), "CFD-001 says `Accepted, then rejected 2026-12-20`"),
    ("learn", "TEST-001", dict(Result="Passing locally, 2026-12-20"), "TEST-001 says `Passing locally, 2026-12-20`"),
    ("learn", "TEST-001", dict(Result="Passing, one test skipped, 2026-12-20"),
     "TEST-001 says `Passing, one test skipped, 2026-12-20`"),
    ("learn", "EPIC-01", dict(State="Complete, except payments"), "EPIC-01 says `Complete, except payments`"),
])
def test_what_follows_the_first_word_is_a_question(tmp_path, move, rid, fields, expected):
    """A word list that turned these into warnings also fired on healthy records."""
    data = verdict(write_graph(tmp_path, change(rid, **fields)), "--to", move)
    assert data["verdict"] == "PASS" and asked(data)["small-print"] == [expected]


@pytest.mark.parametrize("state, expected", [("Complete", "WARN"), ("Testing", "PASS")])
def test_open_boxes_count_once_the_epic_says_it_is_complete(tmp_path, state, expected):
    root = write_graph(tmp_path, change("EPIC-01", State=state))
    path = root / sg.load_graph(root).records["EPIC-01"].file
    path.write_text(path.read_text(encoding="utf-8").replace("### Relationships", "- [x] Sign in\n- [ ] Harvest\n\n### Relationships"),
                    encoding="utf-8")
    data = verdict(root, "--to", "learn")
    assert data["verdict"] == expected and rules(data) == [("EPIC-01", "complete-open-boxes")] * (expected == "WARN")


def test_one_epic_tested_does_not_cover_another(tmp_path):
    graph = change("FEA-002", like="FEA-001", graph=change("UJ-001", links=[
        "designed-for → PER-001, KPI-001", "requires → FEA-001, FEA-002", "derived-from → CFD-013"]))
    graph = change("EPIC-02", like="EPIC-01", links=["implements → FEA-002"], graph=graph)
    root = write_graph(tmp_path, graph)
    data = verdict(root, "--to", "learn")
    assert data["verdict"] == "BLOCK" and rules(data)[0] == ("EPIC-02", "tests-never-run")
    assert verdict(root, "--to", "learn", "EPIC-01")["verdict"] == "PASS"  # naming a slice narrows the findings


def test_replacing_a_claim_does_not_shed_the_evidence_against_it(tmp_path):
    graph = {i: dict(r, links=[link.replace("CFD-001", "CFD-041") for link in r["links"]]) for i, r in copy.deepcopy(SOUND).items()}
    graph["CFD-041"] = dict(graph["CFD-001"], links=["supersedes → CFD-001"])
    graph["CFD-001"] = change("CFD-001", Status="Superseded")["CFD-001"]
    graph["CFD-040"] = against("CFD-001")["CFD-040"]
    data = verdict(write_graph(tmp_path / "a", graph), "--to", "decide")
    assert data["verdict"] == "WARN" and rules(data) == [("CFD-041", "evidence-left-behind")]
    graph["CFD-041"]["links"].append("informed-by → CFD-040")  # it was read
    assert verdict(write_graph(tmp_path / "b", graph), "--to", "decide")["verdict"] == "PASS"


@pytest.mark.parametrize("status, decided_by, expected", [
    ("Rejected", "", "WARN"), ("Superseded", "", "WARN"), ("Rejected", "TBD", "WARN"),
    ("Rejected (it was about another product)", "", "PASS"),
    ("Rejected", 'Founder, 2026-12-20: "He was talking about his old job."', "PASS"),
])
def test_rejecting_the_evidence_against_a_claim_needs_a_reason(tmp_path, status, decided_by, expected):
    data = verdict(write_graph(tmp_path, against("CFD-001", Status=status, Decided_By=decided_by)), "--to", "shape")
    assert data["verdict"] == expected
    assert (("CFD-001", "evidence-left-behind") in rules(data)) == (expected == "WARN")


def test_rivals_with_only_a_name_do_not_fill_the_landscape(tmp_path):
    graph = copy.deepcopy(SOUND)
    graph["CFD-022"]["sections"] = {}
    data = verdict(write_graph(tmp_path / "a", graph), "--to", "decide")
    assert data["verdict"] == "WARN" and rules(data) == [("CFD-020", "thin-rivals")]
    graph = change("CFD-028", like="CFD-022", graph=graph)  # a fourth direct one, described: the thin one is spare
    assert verdict(write_graph(tmp_path / "b", graph), "--to", "decide")["verdict"] == "PASS"


@needs_note
def test_a_coverage_note_answers_for_a_short_landscape(tmp_path):
    short = without("CFD-024", "CFD-025")
    assert rules(verdict(write_graph(tmp_path / "a", short), "--to", "decide")) == [("CFD-020", "landscape-quota")]
    note = change("CFD-020", Coverage_Note="only one tool in this city sells to venues this size", graph=short)
    root = write_graph(tmp_path / "b", note)
    assert verdict(root, "--to", "decide")["verdict"] == "PASS"
    assert any(line.startswith("Noted: CFD-020") for line in text(root, "--to", "decide"))
    empty = change("CFD-020", Coverage_Note="TBD", graph=short)
    assert verdict(write_graph(tmp_path / "c", empty), "--to", "decide")["verdict"] == "WARN"


HIDDEN = "\n## CFD-099 | They never do this\n\n- **Type:** Interview\n- **Status:** Proposed\n\n- `contradicts → CFD-001`\n"


@pytest.mark.parametrize("path, body", [
    ("SoT/calls/december.md", HIDDEN), ("SoT/SoT.CALLS.markdown", HIDDEN), ("SoT/notes.txt", HIDDEN),
    ("SoT/SoT.NOTES.md", HIDDEN.replace("## CFD-099 | They", "## They")),
    ("SoT/SoT.NOTES.md", HIDDEN.replace("## CFD-099 | They never do this", "**CFD-099: They never do this**")),
    ("SoT/SoT.NOTES.md", HIDDEN.replace("CFD-099", "CALL-099")),
    ("SoT/SoT.NOTES.md", f"{sg.TEMPLATE_OPEN}\n{HIDDEN}\n{sg.TEMPLATE_CLOSE}\n"),
    ("SoT/SoT.NOTES.md", HIDDEN.encode("utf-16")),
], ids=["subfolder", "markdown ending", "text file", "no ID", "bold heading", "unknown prefix", "template section", "utf-16"])
def test_a_record_nobody_could_read_is_never_a_pass(tmp_path, path, body):
    root = write_graph(tmp_path, SOUND)
    (root / path).parent.mkdir(exist_ok=True)
    (root / path).write_bytes(body if isinstance(body, bytes) else body.encode("utf-8"))
    for move in MOVES:
        data = verdict(root, "--to", move)
        assert data["verdict"] == "WARN", move
        assert {r for _, r in rules(data)} & {"unread-file", "unreadable-heading"}


def test_text_that_is_meant_to_be_skipped_is_no_warning(tmp_path):
    root = write_graph(tmp_path, SOUND)
    with (root / FEEDBACK).open("a", encoding="utf-8") as file:
        file.write(f"\n<!--{HIDDEN}-->\n\n```\n{HIDDEN}\n```\n")
        file.write(f"\n{sg.TEMPLATE_OPEN}\n{HIDDEN.replace('CFD-099', 'CFD-XXX')}\n{sg.TEMPLATE_CLOSE}\n")
    assert verdict(root, "--to", "decide")["verdict"] == "PASS"


@pytest.mark.skipif("unclosed-block" not in sg.RULES, reason="this sot_graph.py does not report unread text")
def test_an_unclosed_fence_can_hide_the_record_that_matters(tmp_path):
    root = write_graph(tmp_path, SOUND)
    (root / "SoT" / "SoT.NOTES.md").write_text("# Notes\n\n```\n\n## CFD-090 | Hidden\n", encoding="utf-8")
    data = verdict(root, "--to", "build")
    assert data["verdict"] == "WARN" and data["to_fix"][0]["id"] == "SoT/SoT.NOTES.md"


@pytest.mark.parametrize("graph", [
    against("BR-001", graph=change("BR-001", Status="Accepted", Decided_By=SIGNED)),
    against("KPI-001", Evidence_Tier="5", Confidence="1/5 (a guess)"),
    change("BR-001", Status="Accepted", Decided_By=SIGNED),
    change("BR-003", like="BR-001", links=["informed-by → CFD-001", "supersedes → BR-001"]),
    change("TEST-001", Result="Passing, 9 of 9, 0 failed, 2026-12-20"),
    change("CFD-001", Why_Now="None of the venues has staff for it"),
    change("CFD-002", Confidence="4/5 (they hired someone)", Evidence_Tier="1"),
    change("FEA-002", like="FEA-001", Status="Rejected"),
    change("TEST-001", Result="Passing, 2026-12-20 (a blocked number shows in red)"),
    change("EPIC-01", State="Testing, planned release 2027-01-20"),
    change("FEA-002", like="FEA-001", graph=change("EPIC-01", State="Complete", graph=change("UJ-001", links=[
        "designed-for → PER-001, KPI-001", "requires → FEA-001, FEA-002", "derived-from → CFD-013"]))),
    change("BR-001", Status="Accepted", Decided_By="Founder, 2026-12-15: 'Yes, this one.'"),
    change("BR-001", Status="Accepted", Decided_By="Founder, 2026-12-15: Yes, this one."),
    change("BR-001", Status="Accepted (replaces the superseded BR-009)", Decided_By=SIGNED),
    change("KPI-001", Baseline="None yet"),
    change("CFD-022", drop="What we saw", Price="$9 a month for one screen", Stops_At="A second screen needs a second account"),
], ids=["the person answered the evidence", "a guess against it", "a full signature", "a proposed replacement",
        "every test passed", "a sentence that starts with None", "money behind the score", "a cut feature",
        "a result that says what it checks", "a release date in the State", "a released journey that grew later",
        "single quotes", "no quotes", "a note beside the Status", "an honest none", "a rival described in fields"])
def test_no_false_alarm(tmp_path, graph):
    root = write_graph(tmp_path, graph)
    assert {m: verdict(root, "--to", m)["verdict"] for m in MOVES} == dict.fromkeys(MOVES, "PASS")


def test_a_rejected_choice_with_no_reason_counts_in_a_health_check(tmp_path):
    graph = change("BR-009", like="BR-001", Status="Rejected")
    root = write_graph(tmp_path, graph)
    data = verdict(root, "--all")
    assert data["verdict"] == "WARN" and rules(data) == [("BR-009", "unsigned-rejection")]
    assert verdict(root, "--to", "build")["verdict"] == "PASS"


# ----------------------------------------------------------------------------- after a new target (rulings 49 to 54)


def pivot(**changes) -> dict:
    """BR-009 replaces the Target rule. Every Shape record was written for the old one."""
    return change("BR-009", like="BR-002", links=["informed-by → CFD-001", "supersedes → BR-002"],
                  graph=change("BR-002", Status="Superseded"), **changes)


REREAD = ("reread it against what replaced the old record, change what no longer holds, then link the new one; "
          "if nothing replaced it, take the link out, and rescore it if it is a claim")


@needs_rule("rests-on-retired")
def test_the_fix_for_a_retired_link_is_to_reread_and_not_to_relink(tmp_path):
    graph = pivot()
    graph["KPI-001"]["links"] = ["informed-by → CFD-002, CFD-003, BR-002"]
    root = write_graph(tmp_path, graph)
    assert ("KPI-001", "rests-on-retired") in rules(verdict(root, "--to", "build"))
    assert verdict_module().FIXES["rests-on-retired"] == REREAD
    whole = run("--repo", root, "--to", "build").stdout
    assert "link what replaced it" not in whole and f": {REREAD} → Shape." in whole


@needs_rule("no-target-link")
def test_a_new_target_shows_everything_written_for_the_old_one(tmp_path):
    aimed_at_the_old = {rid for rid, rec in SOUND.items() if AIM in rec["links"]}
    assert len(aimed_at_the_old) == 5
    data = verdict(write_graph(tmp_path / "a", pivot()), "--to", "build")
    assert data["verdict"] == "WARN" and {(i, "rests-on-retired") for i in aimed_at_the_old} <= set(rules(data))
    graph = pivot()  # links to the old target taken out, not reread
    for rec in graph.values():
        rec["links"] = [link for link in rec["links"] if link != AIM]
    root = write_graph(tmp_path / "b", graph)
    data = verdict(root, "--to", "build")
    assert data["verdict"] == "WARN" and {i for i, r in rules(data) if r == "no-target-link"} == aimed_at_the_old
    assert {b["hand_to"] for b in data["blockers"]} == {"shape"}
    assert text(root, "--to", "build")[2].endswith("then link the rule with `designed-for →` → Shape.")
    assert "link the one" not in text(root, "--to", "build")[1]  # line 3 is the one place that says what to do


def test_a_target_that_replaces_another_is_not_a_second_one(tmp_path):
    graph = change("BR-009", like="BR-002", links=["informed-by → CFD-001", "supersedes → BR-002"])
    assert "two-targets" not in asked(verdict(write_graph(tmp_path, graph), "--to", "shape"))


def test_the_path_names_the_verb_that_owns_the_record(tmp_path):
    """UJ-001 holds up the move to Decide, and Shape wrote it."""
    root = write_graph(tmp_path, change("UJ-001", drop="Trigger"))
    lines = text(root, "--to", "shape")
    assert lines[0].startswith("PASS") and "Earlier on the path: Decide is WARN (UJ-001 → Shape)." in lines
    lines = text(root, "--to", "build")  # line 3 says it already, so there is one answer and not two
    assert "→ Shape." in lines[2] and not any(line.startswith("Earlier") for line in lines)


def test_ready_to_raise_names_claims_and_stays_out_of_the_weakest_point(tmp_path):
    root = write_graph(tmp_path, change("CFD-001", Confidence="1/5 (basis)"))
    for args in (["--to", "decide"], ["--to", "build"], ["--all"]):
        ready = asked(verdict(root, *args))["ready-to-raise"]
        assert "CFD-001" in ready and all(i.startswith("CFD-") for i in ready)
        weakest = text(root, *args)[3]
        assert weakest == "Weakest point: 1/5 on CFD-001."


def test_a_missing_landscape_does_not_say_nobody_wrote_anything_down(tmp_path):
    assert verdict(write_graph(tmp_path, HEALTHY), "--to", "decide")["missing"][0]["what"] == (
        "there is no Landscape yet, so what people use today is not in one place")


# ----------------------------------------------------------------------------- scope


def test_scope_follows_what_a_move_rests_on(tmp_path):
    root = write_graph(tmp_path, against("CFD-001"))
    ids = set(verdict(root, "--to", "build")["scope"]["ids"])
    assert {"FEA-001", "KPI-001", "UJ-001", "TECH-001"} <= ids      # it starts here
    assert {"CFD-013", "CFD-001", "CFD-002", "PER-001"} <= ids       # the value, the pain, evidence, persona
    assert {"BR-001", "BR-002", "CFD-040"} <= ids                    # the rules, and evidence against the pain
    assert not {"EPIC-01", "TEST-001", "LL-001", "CFD-020"} & ids    # nothing in Build rests on these
    assert {"EPIC-01", "TEST-001", "TEST-002", "FEA-001"} <= set(verdict(root, "--to", "learn")["scope"]["ids"])


def test_errors_outside_the_move_are_named_but_not_judged(tmp_path):
    root = write_graph(tmp_path, change("LL-001", drop="Why"))
    data = verdict(root, "--to", "build")
    assert data["verdict"] == "PASS" and data["elsewhere"] == {"errors": ["LL-001 missing-field"], "warnings": 0}
    assert "Outside this scope, not counted: 1 error: LL-001 missing-field." in text(root, "--to", "build")
    assert verdict(root, "--all")["verdict"] == "BLOCK"


def test_inactive_records_do_not_count(tmp_path):
    root = write_graph(tmp_path, change("CFD-040", like="CFD-002", Status="Rejected (withdrawn)", Confidence=""))
    data = verdict(root, "--to", "decide")
    assert data["verdict"] == "PASS" and "CFD-040" not in data["scope"]["ids"]


def test_findings_about_a_whole_file_count_when_it_holds_records_in_scope(tmp_path):
    root = write_graph(tmp_path, SOUND)
    lessons = root / "SoT" / "SoT.LESSONS_LEARNED.md"
    lessons.write_text("---\ntemplate_state: uninitialized\n---\n" + lessons.read_text(encoding="utf-8"), encoding="utf-8")
    assert verdict(root, "--to", "build")["verdict"] == "PASS"
    assert rules(verdict(root, "--to", "explore")) == [("SoT/SoT.LESSONS_LEARNED.md", "template-flag")]


def test_scope_bloat_reaches_the_move_that_carries_the_features(tmp_path):
    graph = copy.deepcopy(SOUND)
    for n in range(2, 7):
        graph[f"FEA-00{n}"] = copy.deepcopy(SOUND["FEA-001"])
        graph[f"FEA-00{n}"]["fields"]["Priority"] = "P2"
    graph["UJ-001"]["links"][1] = "requires → " + ", ".join(f"FEA-00{n}" for n in range(1, 7))
    root = write_graph(tmp_path, graph)
    data = verdict(root, "--to", "build")
    assert rules(data) == [("FEA", "scope-bloat")] and data["blockers"][0]["hand_to"] == "shape"
    assert verdict(root, "--to", "shape")["verdict"] == "PASS"


@pytest.mark.parametrize("named", [["FEA-001"], ["fea-001"], ["FEA-001,UJ-001"], ["FEA-001", "UJ-001"]])
def test_named_records_are_judged_with_what_they_rest_on(tmp_path, named):
    data = verdict(write_graph(tmp_path, change("CFD-001", Confidence="4/5 (hope)")), *named)
    assert data["verdict"] == "BLOCK" and rules(data) == [("CFD-001", "over-claimed")]
    assert "TECH-001" not in data["scope"]["ids"]


def test_an_id_that_does_not_exist_blocks(tmp_path):
    root = write_graph(tmp_path, SOUND)
    assert rules(verdict(root, "CFD-999")) == [("CFD-999", "not-found")]
    assert verdict(root, "FEA-001", "CFD-999")["verdict"] == "BLOCK"
    assert verdict(root, "--to", "build", "FEA-999")["verdict"] == "BLOCK"


def test_a_slice_narrows_the_findings_and_never_the_floors(tmp_path):
    graph = change("FEA-002", like="FEA-001", drop="Source")
    root = write_graph(tmp_path / "a", graph)
    assert verdict(root, "--to", "build")["verdict"] == "BLOCK"
    data = verdict(root, "--to", "build", "FEA-001")
    assert data["verdict"] == "PASS" and "UJ-001" in data["scope"]["ids"]  # the journey that uses it
    del graph["KPI-001"]
    data = verdict(write_graph(tmp_path / "b", graph), "--to", "build", "FEA-001")
    assert data["verdict"] == "BLOCK" and "no metric" in data["missing"][0]["what"]


# ----------------------------------------------------------------------------- ranking and causes


def test_errors_come_first_then_what_holds_up_the_most(tmp_path):
    graph = change("CFD-001", drop="Cost")                       # a warning under nearly everything
    graph["CFD-013"]["fields"]["Confidence"] = "4/5 (hope)"     # an error with a few records on it
    del graph["UJ-001"]["fields"]["Source"]                     # an error with only the tests and epic on it
    data = verdict(write_graph(tmp_path, graph), "--to", "build")
    assert [(b["severity"], b["id"]) for b in data["blockers"]] == [
        ("error", "CFD-013"), ("error", "UJ-001"), ("warn", "CFD-001")]
    value, journey, pain = data["blockers"]
    assert len(value["holds_up"]) > len(journey["holds_up"])
    assert {"CFD-013", "FEA-001", "UJ-001"} <= set(pain["holds_up"]) and pain["rests_on"] == []
    assert journey["rests_on"] == ["CFD-013", "CFD-001"] and value["rests_on"] == ["CFD-001"]


def test_one_cause_ranks_above_its_symptoms(tmp_path):
    graph = change("CFD-001", Confidence="4/5 (hope)")
    for rid in ("CFD-013", "FEA-001", "BR-001"):
        del graph[rid]["fields"]["Source"]
    lines = text(write_graph(tmp_path, graph), "--to", "build")
    assert lines[1].startswith("Why: CFD-001 ")
    assert sum("rests on CFD-001 (no. 1)" in line for line in lines) >= 3


def test_records_that_lean_on_each_other_do_not_hang(tmp_path):
    graph = change("FEA-001", links=SOUND["FEA-001"]["links"] + ["requires → FEA-002"])
    graph["FEA-002"] = copy.deepcopy(SOUND["FEA-001"])
    graph["FEA-002"]["links"].append("requires → FEA-001")
    data = verdict(write_graph(tmp_path, graph), "FEA-001")
    assert "FEA-002" in data["scope"]["ids"] and "dependency-loop" in {r for _, r in rules(data)}


@pytest.mark.parametrize("rid, bend, move, verb", [
    ("CFD-002", dict(drop="Evidence Tier"), "decide", "explore"),
    ("KPI-001", dict(drop="Window"), "build", "shape"),
    ("BR-001", dict(drop="Review Trigger"), "shape", "decide"),
    ("TEST-001", dict(drop="Scenario"), "learn", "build"),
    ("CFD-016", dict(drop="Disposition"), "explore", "learn"),
    ("KPI-001", dict(links=["informed-by → CFD-002, CFD-003", "conflicts-with → BR-001"]), "build", "decide"),
])
def test_each_blocker_names_the_verb_that_fixes_it(tmp_path, rid, bend, move, verb):
    data = verdict(write_graph(tmp_path, change(rid, **bend)), "--to", move)
    assert data["blockers"] and data["blockers"][0]["hand_to"] == verb


@pytest.mark.parametrize("rid, writer, asks", [
    ("CFD-001", "explore", ("explore",)), ("CFD-013", "shape", ("shape", "explore"))])
def test_a_contested_claim_goes_to_the_verb_that_wrote_it(tmp_path, rid, writer, asks):
    """Ruling 109. On the way to that verb it is the reason to go, so it is a question there."""
    graph = change("CFD-041", like="CFD-002", links=[f"contradicts → {rid}"], Confidence="3/5 (specific)", graph=against(rid))
    root = write_graph(tmp_path, graph)
    for move in ("decide", "shape", "build", "explore"):
        data = verdict(root, "--to", move)
        found = {b["id"]: b["hand_to"] for b in data["blockers"] if b["findings"][0]["rule"] == "contested"}
        assert found == ({} if move in asks else {rid: writer})
        assert (rid in asked(data).get("contested", [])) is (move in asks and rid in data["scope"]["ids"])


KILLED = change("CFD-015", Against_Target="Kill threshold hit", Value="41 minutes",
                links=["monitors → KPI-001", "contradicts → CFD-001"],
                graph=change("KPI-001", Kill_Threshold="Above 30 on day 30; fix publishing first"))


@pytest.mark.parametrize("move", ["shape", "build", "learn", "explore"])
def test_a_kill_threshold_that_was_hit_stops_every_move_but_one(tmp_path, move):
    """Ruling 81. It leads the warnings, and it goes to Decide."""
    root = write_graph(tmp_path, KILLED)
    data = verdict(root, "--to", move)
    assert data["verdict"] == "WARN" and rules(data)[0] == ("CFD-015", "kill-threshold-hit")
    assert data["blockers"][0]["hand_to"] == "decide" and data["blockers"][0]["rests_on"] == []
    why, fix = text(root, "--to", move)[1:3]
    assert "hit the Kill Threshold of KPI-001" in why and "take it to Decide" not in why  # line 3 says so
    assert "what happens next" in why
    assert "ask what happens next" in fix and fix.endswith("→ Decide.")


def test_on_the_way_to_decide_a_hit_is_the_reason_to_go(tmp_path):
    """The other way round the check would send them where they are going, and say "not yet"."""
    alone = change("CFD-015", Against_Target="Kill threshold hit")  # it contradicts no claim
    for name, graph, expected in (("alone", alone, "PASS"), ("claim", KILLED, "PASS")):
        root = write_graph(tmp_path / name, graph)
        data = verdict(root, "--to", "decide")
        assert data["verdict"] == expected and "kill-threshold-hit" not in {r for _, r in rules(data)}
        assert asked(data)["kill-threshold-hit"][0].startswith("CFD-015 hit the Kill Threshold of KPI-001")
        assert "The choice about CFD-015 cannot wait: a Kill Threshold was hit." in text(root, "--to", "decide")[0]
        assert data["elsewhere"]["warnings"] == 0  # and it is not counted as somebody else's problem
    assert rules(data) == [] and "nothing new should rest on CFD-001 until you choose" in asked(data)["kill-threshold-hit"][0]
    assert verdict(write_graph(tmp_path / "alone", alone), "--to", "build")["verdict"] == "WARN"  # through its metric


def test_once_the_person_chose_only_the_claim_is_left(tmp_path):
    graph = change("BR-003", like="BR-001", Kind="Policy", links=["informed-by → CFD-015"], graph=KILLED,
                   Status="Accepted", Decided_By='Founder, 2027-02-24: "One more month, then we stop."')
    for move in ("shape", "build"):
        assert rules(verdict(write_graph(tmp_path / move, graph), "--to", move)) == [("CFD-001", "contested")]
    data = verdict(write_graph(tmp_path / "explore", graph), "--to", "explore")
    assert data["verdict"] == "PASS" and asked(data)["contested"] == ["CFD-001"]  # finding out is what Explore is for


def broken(state="Complete", said="Build", **test):
    """A user hit a fault in what this epic built, and Learn handed it to Build."""
    graph = change("EPIC-01", State=state, graph=change("CFD-016", Disposition=said))
    graph["FEA-001"]["links"].append("informed-by → CFD-016")
    return change("TEST-016", like="TEST-001", links=["verifies → FEA-001", "informed-by → CFD-016"], graph=graph, **test) \
        if test else graph


def test_a_users_fault_stops_build_and_learn_and_is_a_question_elsewhere(tmp_path):
    """Ruling 112."""
    root = write_graph(tmp_path / "open", broken())
    for move in MOVES:
        data = verdict(root, "--to", move)
        stops = move in ("build", "learn")
        assert (("CFD-016", "open-fault") in rules(data)) is stops, move
        assert (asked(data).get("open-fault") == ["CFD-016"]) is not stops, move
        assert not stops or [b["hand_to"] for b in data["blockers"] if b["id"] == "CFD-016"] == ["build"]
    assert text(root, "--to", "learn")[2] == "Fix first: CFD-016: show the fault with a failing test, then fix it → Build."
    assert ("CFD-016", "open-fault") in rules(verdict(root, "--all"))
    other = verdict(root, "--to", "decide", "BR-001")
    assert "open-fault" not in asked(other)  # it has nothing to do with this one rule
    for name, graph in (("shown", broken(Result="Failing, 2027-02-01")), ("watched", broken(said="Watch"))):
        assert ("CFD-016", "open-fault") not in rules(verdict(write_graph(tmp_path / name, graph), "--to", "learn"))


def test_somebody_hurt_leads_even_when_nobody_named_the_feature(tmp_path):
    graph = broken()
    graph["CFD-016"]["fields"]["Severity"] = "Low"
    graph = change("CFD-044", like="CFD-016", links=["contradicts → CFD-018"], Disposition="Build", Severity="Critical (a burn)", graph=graph)
    graph = change("CFD-015", Against_Target="Kill threshold hit", graph=graph)
    root = write_graph(tmp_path / "hurt", graph)
    for move in ("build", "learn"):
        data = verdict(root, "--to", move)
        assert [b["id"] for b in data["blockers"]][:2] == ["CFD-044", "CFD-015"], move
        why, fix = text(root, "--to", move)[1:3]
        assert "a user says something we built broke" in why and "write that test" not in why  # line 3 says so
        assert fix == "Fix first: CFD-044: show the fault with a failing test, then fix it → Build."
    assert "CFD-044" in {b["id"] for b in verdict(root, "--all")["blockers"]}
    assert "CFD-044" not in {b["id"] for b in verdict(root, "TECH-001")["blockers"]}  # it says nothing about that


def test_a_hit_does_not_hide_a_claim_that_is_in_doubt_anyway(tmp_path):
    """Ruling 108: a question on the way to Decide only when the hit is the only reason for the doubt."""
    graph = KILLED
    for n in range(41, 46):
        graph = change(f"CFD-0{n}", like="CFD-002", links=["contradicts → CFD-001"], Confidence="3/5 (specific)", graph=graph)
    assert ("CFD-001", "contested") in rules(verdict(write_graph(tmp_path, graph), "--to", "decide"))


def test_a_release_with_open_boxes_is_asked_about(tmp_path):
    graph = change("EPIC-01")
    graph["EPIC-01"]["sections"]["Slices"] = "- [x] Pair\n- [ ] Walk the journey on a real phone"
    data = verdict(write_graph(tmp_path / "a", graph), "--to", "learn")
    assert data["verdict"] == "PASS" and asked(data)["open-boxes"] == ["EPIC-01 has 1"]
    assert "open-boxes" not in asked(verdict(write_graph(tmp_path / "b", SOUND), "--to", "learn"))


def test_a_rule_that_limits_a_feature_is_read_out_before_build(tmp_path):
    """Ruling 113. The script cannot tell a limit from a ban, so it never changes the verdict."""
    graph = change("BR-004", like="BR-001", Kind="Policy", Status="Accepted", Decided_By=SIGNED, links=[
        "informed-by → CFD-001", "constrains → FEA-001"])
    data = verdict(write_graph(tmp_path / "held", graph), "--to", "build")
    assert data["verdict"] == "PASS" and asked(data)["held-back"] == ["BR-004 (Title of BR-004) on FEA-001"]
    assert "held-back" not in asked(verdict(write_graph(tmp_path / "free", SOUND), "--to", "build"))
    graph["BR-004"]["links"][1] = "constrains → EPIC-01, UJ-001"  # no feature named, and it counts all the same
    root = write_graph(tmp_path / "epic", graph)
    assert asked(verdict(root, "--to", "build"))["held-back"] == [f"BR-004 (Title of BR-004) on {i}" for i in ("EPIC-01", "UJ-001")]
    assert "EPIC-01" not in str(asked(verdict(root, "--to", "build", "FEA-001"))["held-back"])


def test_a_metric_that_has_its_answer_is_not_the_weakest_point(tmp_path):
    for said, weak in (("Too early (9 days to run)", True), ("Met", False)):
        graph = change("KPI-001", links=["informed-by → CFD-002"], graph=change("CFD-015", Against_Target=said))
        low = verdict(write_graph(tmp_path / said[:3], graph), "--to", "build")["weakest"]
        assert low["choices"] == ["KPI-001"] * weak


# ----------------------------------------------------------------------------- after his 21 answers (rulings 130 to 144)


def scored(graph=None) -> dict:
    """The sound graph as an older project left it: a score on every choice and design."""
    graph = copy.deepcopy(graph or SOUND)
    for rid, rec in graph.items():
        if rid[:2] in ("BR", "TE", "FE", "KP", "PE", "UJ") and rid[:4] != "TEST":
            rec["fields"].update({"Confidence": "5/5 (we are sure)", "Next Target": "TBD"})
    return graph


@pytest.mark.parametrize("move", MOVES)
def test_a_score_on_a_choice_changes_nothing_and_is_said_once(tmp_path, move):
    """Rulings 130 to 132. The number is not repeated either: what is behind the choice is."""
    old = verdict(write_graph(tmp_path / "sound", SOUND), "--to", move)
    root = write_graph(tmp_path / "scored", scored())
    data = verdict(root, "--to", move)
    assert (data["verdict"], data["to_fix"], data["weakest"]) == (old["verdict"], [], old["weakest"])
    said = [line for line in text(root, "--to", move) if "**Confidence:**" in line]
    assert len(said) == 1 and said[0].startswith("Noted: BR-001, BR-002") and "take it out" in said[0]
    assert "5/5" not in "\n".join(text(root, "--to", move))


def test_two_scores_on_a_choice_are_no_finding(tmp_path):
    root = write_graph(tmp_path, scored())
    path = root / "PRD.md"
    path.write_text(re.sub(r"(- \*\*Confidence:\*\* .*)", r"\1\n- **Confidence:** 1/5", path.read_text(encoding="utf-8")), encoding="utf-8")
    assert verdict(root, "--to", "build")["verdict"] == "PASS"


@pytest.mark.parametrize("graph, line", [
    (change("KPI-001", links=["informed-by → CFD-002"]),
     "Weakest point: KPI-001, evidence behind it 1/5 (CFD-002). In the research itself: 2/5 on CFD-001, CFD-013."),
    (change("KPI-001", links=["informed-by → KPI-002"], graph=change("KPI-002", like="KPI-001", links=["informed-by → CFD-099"], graph=change(
        "CFD-099", like="CFD-002", links=["supports → CFD-001"], Evidence_Tier="5", Confidence="1/5 (a guess)"))),
     "Weakest point: KPI-002, no evidence behind it; also KPI-001. In the research itself: 2/5 on CFD-001, CFD-013."),
    # A feature another one needs has its reason there, so having no evidence of its own says nothing.
    (change("FEA-005", like="FEA-001", links=[], graph=change("UJ-001", links=[
        "designed-for → PER-001, KPI-001", "requires → FEA-001, FEA-005", "derived-from → CFD-013"], graph=change(
            "FEA-001", links=SOUND["FEA-001"]["links"] + ["requires → FEA-005"]))),
     "Weakest point: 2/5 on CFD-001, CFD-013."),
], ids=["one voice", "nothing", "needed by another"])
def test_the_weakest_point_shows_the_evidence_behind_a_choice_and_never_a_score(tmp_path, graph, line):
    root = write_graph(tmp_path, graph)
    lines = text(root, "--to", "build")
    assert lines[3] == line
    if "behind" in line and lines[0].startswith("PASS"):
        assert lines[1].startswith("Why: the weakest thing in it is KPI-00")
    low = verdict(root, "--to", "build")["weakest"]
    assert low["confidence"] == 2 and all(i.startswith("CFD") for i in low["ids"])  # a number belongs to a claim


def turned(**fields) -> dict:
    """An accepted Target rule, and two later voices against the claim it rests on."""
    graph = change("BR-002", Status="Accepted", Decided_By=fields.pop("said", SIGNED))
    for rid in ("CFD-041", "CFD-042"):
        graph = change(rid, like="CFD-002", links=["contradicts → CFD-001"], Source="call, 2026-12-20", graph=graph)
    return graph


def test_a_choice_whose_evidence_turned_is_a_question_for_decide_and_a_finding_elsewhere(tmp_path):
    """Ruling 133. It may still be right, so the person is asked."""
    root = write_graph(tmp_path / "turned", turned())
    data = verdict(root, "--to", "decide")
    assert "evidence-turned" not in {r for _, r in rules(data)} and data["elsewhere"]["warnings"] == 0
    assert asked(data)["evidence-turned"] == ["BR-002 (decided 2026-12-15, and CFD-041, CFD-042 have put CFD-001 in doubt since)"]
    for move in ("shape", "build", "learn", "explore"):
        data = verdict(root, "--to", move)
        assert data["verdict"] == "WARN" and "evidence-turned" not in asked(data), move
        assert [b["hand_to"] for b in data["blockers"] if b["findings"][0]["rule"] == "evidence-turned"] == ["decide"], move
    why, fix = text(root, "--to", "explore")[1:3]
    assert why == "Why: BR-002 (Title of BR-002): decided 2026-12-15, and CFD-041, CFD-042 have put CFD-001 in doubt since."
    assert fix == "Fix first: BR-002: ask the person if it still holds, and put their new dated answer in **Decided By:** → Decide."
    again = write_graph(tmp_path / "again", turned(said='Founder, 2026-12-22: "Still them."'))
    assert "evidence-turned" not in {r for _, r in rules(verdict(again, "--to", "build"))}


# ----------------------------------------------------------------------------- a project that starts in the middle (ruling 142)

LIVE = 'Build. Founder, 2026-12-24: "Live since 2024, we know our market."'
EARLIER = ("CFD-001", "CFD-018", "CFD-020", "BR-001", "BR-002")


def live(root, graph, line=LIVE) -> Path:
    root.mkdir(parents=True, exist_ok=True)  # an empty graph writes no file, so no folder either
    write_graph(root, graph)
    prd = root / "PRD.md"
    prd.write_text((f"# PRD\n\n> **Starts At**: {line}\n\n" if line else "")
                   + (prd.read_text(encoding="utf-8") if prd.is_file() else ""), encoding="utf-8")
    return root


def late_start(*also) -> dict:
    """The sound graph without what Explore and Decide write first. The rest leans on two voices instead."""
    graph = without(*EARLIER, *also)
    for rec in graph.values():
        rec["links"] = [link for link in rec["links"] if not re.search("|".join(EARLIER), link)]
    for rid in ("CFD-002", "CFD-003", "CFD-016", *(f"CFD-0{n}" for n in range(21, 28))):
        graph[rid]["links"] = ["supports → CFD-013"]
    graph["CFD-013"]["links"] = ["derived-from → CFD-002", "supported-by → CFD-002, CFD-003"]
    graph["TECH-001"]["links"] = ["informed-by → CFD-002, CFD-003, FEA-001"]
    return graph


def test_a_live_project_is_not_asked_for_what_came_before(tmp_path):
    root = live(tmp_path / "live", late_start())
    for move in ("build", "learn"):
        data = verdict(root, "--to", move)
        assert (data["verdict"], data["missing"], data["starts_at"]) == ("PASS", [], "build"), rules(data)
        assert asked(data)["not-on-file"] == ["claim about a problem", "Landscape", "Product Type rule", "Target rule"]
        assert [p["move"] for p in data["path"]] == (["build"] if move == "learn" else [])  # nor for the moves before it
        assert sum("not on file, and not asked for, because this project started at Build" in line
                   for line in text(root, "--to", move)) == 1
    unsigned = verdict(live(tmp_path / "plain", late_start(), line=""), "--to", "build")
    assert unsigned["verdict"] == "BLOCK" and [m["hand_to"] for m in unsigned["missing"]] == ["explore", "decide"]


def test_what_the_move_itself_needs_still_blocks_and_what_is_on_file_is_judged(tmp_path):
    data = verdict(live(tmp_path / "a", late_start("KPI-001", "UJ-001")), "--to", "build")
    assert data["verdict"] == "BLOCK" and [m["what"] for m in data["missing"]] == ["there is no metric and no journey yet"]
    graph = late_start()
    graph["CFD-013"]["fields"]["Confidence"] = "5/5 (sure)"
    data = verdict(live(tmp_path / "b", graph), "--to", "build")
    assert data["verdict"] == "BLOCK" and rules(data) == [("CFD-013", "over-claimed")]
    nothing = live(tmp_path / "c", {})
    assert verdict(nothing, "--to", "build")["missing"][0]["hand_to"] == "shape"  # and not "write down the problem"


def test_going_back_to_an_earlier_move_is_a_move_they_make_now(tmp_path):
    root = live(tmp_path, late_start())
    back = verdict(root, "--to", "decide")
    assert back["verdict"] == "BLOCK" and [m["what"] for m in back["missing"]] == ["there is no claim about a problem yet"]
    assert asked(back)["not-on-file"] == ["Landscape"]
    assert "no Target rule" in verdict(root, "--to", "shape")["missing"][0]["what"]
    first = live(tmp_path / "first", untyped("Landscape"), line=LIVE.replace("Build", "Decide"))
    assert verdict(first, "--to", "decide")["verdict"] == "BLOCK"  # who starts at Decide still needs one


def test_a_live_product_with_no_epic_on_file_goes_straight_to_learn(tmp_path):
    """There is nothing leaving Build to judge, and nobody writes tests for what has run since 2024."""
    graph = {i: r for i, r in SOUND.items() if i[:4] in ("CFD-", "KPI-") and i not in ("CFD-015", "CFD-016", "CFD-018")}
    root = live(tmp_path / "a", graph, line=LIVE.replace("Build", "Learn"))
    lines = text(root, "--to", "learn")
    assert lines[0].startswith("NO VERDICT NEEDED: the move to Learn. The product was live before its records began")
    assert not re.search(r"\b(PASS|WARN|BLOCK)\b", "\n".join(lines))
    started = live(tmp_path / "b", dict(graph, **{"EPIC-01": change("EPIC-01", State="In Progress")["EPIC-01"]}),
                   line=LIVE.replace("Build", "Learn"))
    assert verdict(started, "--to", "learn")["verdict"] == "BLOCK"


ASKS = "Is this product already live? Then it can start here."


@pytest.mark.parametrize("move, graph, verb", [
    ("build", late_start(), "Build"), ("learn", late_start(), "Learn"), ("shape", late_start(), None),
    ("decide", untyped("Landscape"), "Build"),
    ("build", {i: {"fields": {"Status": "Active"}, "links": [], "sections": {}} for i in ("BR-001", "FEA-001", "API-001")}, "Build"),
    ("decide", {i: r for i, r in SOUND.items() if i in ("CFD-001", "CFD-002", "CFD-003")}, None),
    ("build", {i: r for i, r in SOUND.items() if i in ("CFD-001", "CFD-002", "CFD-003")}, None),
    ("build", SOUND, None),
], ids=["features", "an epic", "back to Shape", "back to Decide", "older records", "a new project", "a new project in a hurry", "all there"])
def test_a_project_with_later_records_and_no_earlier_ones_is_asked_if_it_is_live(tmp_path, move, graph, verb):
    root = write_graph(tmp_path, graph)
    lines = [line for line in text(root, "--to", move, "--today", "2026-12-24") if ASKS in line]
    if move == "shape":  # its claim and Landscape came before it, so it could start there
        verb = "Shape"
    assert len(lines) == (verb is not None)
    if not verb:
        return
    assert f"{move.title()} adds this near the top of PRD.md" in lines[0]  # Check itself writes nothing
    given = re.search(r"`> (\*\*Starts At\*\*: .*)`$", lines[0]).group(1)
    assert given == f'**Starts At**: {verb}. [their role], 2026-12-24: "..."'
    assert sg.starts_at(sg.Graph(root=root, start=given.split(": ", 1)[1])) is None  # pasted as it is, it does not count
    signed = given.split(": ", 1)[1].replace("[their role]", "Founder").replace("...", "Live since 2024.")
    after = text(live(root, graph, line=signed), "--to", move)
    assert not any(ASKS in line for line in after)


@pytest.mark.parametrize("line, expected", [
    ("Build", "WARN"), ("Build. Founder, 2026-12-24", "WARN"), ('Marketing. Founder, 2026-12-24: "Live."', "WARN"),
    ('Build. Claude, 2026-12-24: "Live since 2024."', "WARN"), (LIVE, "PASS")])
def test_a_start_line_nobody_signed_is_a_finding_in_every_move(tmp_path, line, expected):
    root = live(tmp_path, SOUND, line=line)
    for args in (*(["--to", m] for m in MOVES), ["--to", "learn", "EPIC-01"], ["--all"]):
        data = verdict(root, *args)
        assert data["verdict"] == expected, args
        assert rules(data) == [("PRD.md", "unsigned-start")] * (expected != "PASS")
        assert [b["hand_to"] for b in data["blockers"]] == ["you"] * (expected != "PASS")


# ----------------------------------------------------------------------------- a demo closed untested (ruling 143)

DEMO = 'UJ-001, a demo. Founder, 2026-12-24: "It is for Friday\'s pitch."'


def demo(state="Complete", said=DEMO, result="Not run") -> dict:
    return change("EPIC-01", State=state, Untested=said, graph=change("TEST-002", Result=result))


@pytest.mark.parametrize("state", ["Complete", "Testing"])
def test_a_demo_closed_untested_warns_by_spec_until_a_test_passes(tmp_path, state):
    root = write_graph(tmp_path / "demo", demo(state))
    data = verdict(root, "--to", "learn")
    assert data["verdict"] == "WARN" and rules(data) == [("EPIC-01", "closed-untested")]
    assert "with UJ-001 untested" in data["blockers"][0]["findings"][0]["message"]
    assert asked(data)["untested-harm"] == ["UJ-001 in EPIC-01"]
    first, why, fix = text(root, "--to", "learn")[:3]
    assert "(the Untested line on EPIC-01), so going on is your call, unless it touches money, safety, personal data or a login." in first
    assert fix == "Fix first: EPIC-01: test it before people rely on it → Build." and "before people" not in why
    half = verdict(write_graph(tmp_path / "half", demo(state, result="Passing (2 of 9), 2026-12-20")), "--to", "learn")
    assert rules(half) == [("EPIC-01", "closed-untested")]  # partly passed is not passed
    done = verdict(write_graph(tmp_path / "done", demo(state, result=PASSED)), "--to", "learn")
    assert done["verdict"] == "PASS" and "untested-harm" not in asked(done)


def test_a_demo_stays_in_sight_on_the_move_after_learn(tmp_path):
    root = write_graph(tmp_path, demo())
    for args in (["--to", "explore"], ["--all"], ["EPIC-01"]):
        data = verdict(root, *args)
        assert data["verdict"] == "WARN" and rules(data) == [("EPIC-01", "closed-untested")], args
        assert asked(data)["untested-harm"] == ["UJ-001 in EPIC-01"]
    build = verdict(root, "--to", "build")
    assert build["verdict"] == "PASS" and build["elsewhere"]["warnings"] == 1  # not judged there, and still counted


@pytest.mark.parametrize("graph, rid, rule, expected", [
    (demo(said="UJ-001, a demo"), "EPIC-01", "complete-untested", "WARN"),
    (demo("Testing", said="UJ-001, a demo"), "EPIC-01", "closed-untested", "WARN"),
    (demo(said=DEMO.replace("Founder", "Claude")), "EPIC-01", "signed-by-agent", "BLOCK"),
    (demo("Testing", said=DEMO.replace("Founder", "Claude")), "EPIC-01", "signed-by-agent", "BLOCK"),
    (demo(result="Failing, 2026-12-20"), "TEST-002", "failing-test", "BLOCK"),
    (change("TEST-001", Result="Not run", graph=demo()), "EPIC-01", "complete-untested", "BLOCK"),
    (change("TEST-001", Result="Not run", graph=demo("Testing")), "EPIC-01", "tests-never-run", "BLOCK"),
], ids=["no signature", "no signature yet", "an agent", "an agent, in Testing", "it failed", "the other spec", "the other spec, in Testing"])
def test_the_untested_line_covers_only_what_a_person_named_and_signed(tmp_path, graph, rid, rule, expected):
    data = verdict(write_graph(tmp_path, graph), "--to", "learn")
    assert data["verdict"] == expected and (rid, rule) in rules(data)


@pytest.mark.parametrize("bend, rule, fix", [
    (dict(drop="Completed", State="Complete"), "unsigned-complete", "ask them if it is done, and write who said so, when, and in what words"),
    (dict(State="Rejected", links=[], drop="Completed"), "unsigned-rejection", "ask who turned it down, when and why, and add their words")])
def test_only_the_person_ends_an_epic(tmp_path, bend, rule, fix):
    root = write_graph(tmp_path, change("EPIC-01", **bend))
    assert ("EPIC-01", rule) in rules(verdict(root, "--all"))
    assert verdict_module().FIXES[rule] == fix


# ----------------------------------------------------------------------------- questions for the person


def test_questions_never_change_the_verdict(tmp_path):
    graph = change("BR-009", like="BR-002", graph=change(
        "FEA-001", Priority="P1", graph=change("CFD-001", Kill_Criteria="stop if nobody pays by 2026-12-20")))
    data = verdict(write_graph(tmp_path, graph), "--to", "build", "--today", "2026-12-24")
    assert data["verdict"] == "PASS"
    questions = asked(data)
    assert questions["kill-date-passed"] == ["CFD-001"] and questions["no-p0"] == ["FEA-001"]
    assert questions["two-targets"] == ["BR-002", "BR-009"]


def test_two_prices_are_asked_about_until_one_replaces_the_other(tmp_path):
    graph = change("BR-005", like="BR-002", Kind="Pricing", graph=change("BR-004", like="BR-002", Kind="Pricing"))
    assert asked(verdict(write_graph(tmp_path / "both", graph), "--to", "build"))["two-prices"] == ["BR-004", "BR-005"]
    graph["BR-005"]["links"] = ["informed-by → CFD-001", "supersedes → BR-004"]
    assert "two-prices" not in asked(verdict(write_graph(tmp_path / "one", graph), "--to", "build"))


def test_a_reading_is_asked_about_only_while_it_does_not_say(tmp_path):
    for name, graph in (("said", SOUND), ("silent", change("CFD-015", drop="Against Target"))):
        questions = asked(verdict(write_graph(tmp_path / name, graph), "--to", "build"))
        assert questions.get("reading-against-threshold") == (
            ["CFD-015 (4 minutes) on KPI-001 (kill: above 30)"] if name == "silent" else None)


def test_a_metric_past_its_date_is_asked_about_until_a_reading_is_in(tmp_path):
    late = change("KPI-001", Kill_Threshold="Above 30 on 2027-01-10")
    on = lambda name, graph, day: asked(verdict(write_graph(tmp_path / name, graph), "--to", "explore", "--today", day))
    assert "reading-due" not in on("a", late, "2027-01-09") and on("a", late, "2027-01-11")["reading-due"] == ["KPI-001"]
    early = change("CFD-019", like="CFD-015", Source="test, 2027-01-10", graph=late)
    assert on("early", early, "2027-01-11")["reading-due"] == ["KPI-001"]  # it says Too early, so it settles nothing
    read = change("CFD-019", Against_Target="Met", graph=early)
    assert not {"reading-due", "kill-date-passed"} & set(on("b", read, "2027-01-11"))
    unread = on("c", {i: r for i, r in late.items() if i != "CFD-015"}, "2027-01-11")
    assert unread["reading-due"] == ["KPI-001"] and "metric-without-reading" not in unread  # one line about it, not two


def test_every_feature_first_is_a_question_and_so_is_a_pain_nobody_answers(tmp_path):
    graph = copy.deepcopy(SOUND)
    for n in range(2, 6):
        graph = change(f"FEA-00{n}", like="FEA-001", graph=graph)
    graph["UJ-001"]["links"].append("requires → FEA-002, FEA-003, FEA-004, FEA-005")
    assert "all-p0" in asked(verdict(write_graph(tmp_path / "a", graph), "--to", "build"))
    lonely = verdict(write_graph(tmp_path / "b", change("CFD-050", like="CFD-001")), "--all")
    assert asked(lonely)["pain-without-value"] == ["CFD-050"]


def test_what_was_built_and_then_retired_is_a_question(tmp_path):
    """Once the epic is Complete. Until then it is building something the person turned down."""
    for state, expected in (("Complete", "PASS"), ("Testing", "WARN"), ("In Progress", "WARN")):
        graph = change("FEA-002", like="FEA-001", Status="Rejected", graph=change(
            "EPIC-01", State=state, links=["implements → FEA-001, UJ-001, FEA-002"]))
        data = verdict(write_graph(tmp_path / state, graph), "--all" if state == "In Progress" else "--to=learn")
        assert data["verdict"] == expected and (("EPIC-01", "rests-on-retired") in rules(data)) == (expected == "WARN")
        if state == "Complete":
            assert asked(data)["built-then-retired"] == ["FEA-002"]


def test_old_claims_are_a_question_on_the_day_asked(tmp_path):
    root = write_graph(tmp_path, SOUND)
    on = lambda day: asked(verdict(root, "--to", "shape", "--today", day))
    assert "stale-claims" not in on("2027-01-10") and "stale-claims" in on("2027-06-01")
    assert "review-due" in on("2027-06-01")


def test_the_signage_example_prints_what_the_person_has_to_judge():
    out = "\n".join(text(AFTER, "--to", "decide"))
    assert "Contested, though support is ahead: CFD-001" in out
    assert "Still Proposed, 9 of 12: CFD-004" in out
    assert "To raise CFD-001: Would move to 3/5" in out
    assert f"Read 13 records from 3 files in {AFTER}." in out  # so a run in the wrong folder shows
    whole = text(AFTER, "--all")
    assert whole[3] == "Weakest point: 2/5 on CFD-001, CFD-011, CFD-012."
    assert not any(line.startswith("To raise PER-001") for line in whole)  # nobody raises a choice


# ----------------------------------------------------------------------------- accepted risks


def with_risk(**fields) -> dict:
    """A thin Landscape, a design gap, and a signed rule that accepts the first."""
    graph = change("KPI-001", drop="Window", graph=without("CFD-024"))
    fields = dict(dict(Kind="Policy", Status="Accepted", Decided_By='Founder, 2026-12-14: "Go."',
                       Review_Trigger="On 2027-01-15"), **fields)
    graph["BR-090"] = row("Rule", ["informed-by → CFD-020"], {"Options": "Accept it, or look for a week."},
                          Reversibility="Easy", **fields)
    return graph


def risky_text(root) -> str:
    path = root / "SoT" / "SoT.BUSINESS_RULES.md"
    path.write_text(path.read_text(encoding="utf-8").replace(
        "Title of BR-090", "We accept the risk that a rival we did not list already serves these venues"), encoding="utf-8")
    return root


def test_an_accepted_risk_goes_last_and_the_verdict_stays_warn(tmp_path):
    root = risky_text(write_graph(tmp_path / "a", with_risk()))
    data = verdict(root, "--to", "decide", "--today", "2026-12-24")
    assert data["verdict"] == "WARN" and [b["id"] for b in data["to_fix"]] == ["KPI-001", "CFD-020"]
    assert data["to_fix"][1]["accepted"]["rule"] == "BR-090"
    graph = with_risk()
    graph["KPI-001"] = copy.deepcopy(SOUND["KPI-001"])
    root = risky_text(write_graph(tmp_path / "b", graph))
    first = text(root, "--to", "decide", "--today", "2026-12-24")[0]
    assert first.startswith("WARN: ") and "Only risks you already accepted are left (BR-090)" in first
    late = verdict(root, "--to", "decide", "--today", "2027-01-15")
    assert late["to_fix"][0]["accepted"]["due"] and "Not yet." in text(root, "--to", "decide", "--today", "2027-01-15")[0]


@pytest.mark.parametrize("fields", [dict(Status="Proposed"), dict(Decided_By=""), dict(Kind="Pricing")])
def test_a_risk_nobody_signed_is_not_accepted(tmp_path, fields):
    root = risky_text(write_graph(tmp_path, with_risk(**fields)))
    data = verdict(root, "--to", "decide", "--today", "2026-12-24")
    assert not any(b.get("accepted") for b in data["to_fix"])


def test_an_accepted_risk_never_covers_an_error(tmp_path):
    graph = with_risk()
    graph["CFD-020"]["fields"]["Confidence"] = "5/5 (sure)"
    data = verdict(risky_text(write_graph(tmp_path, graph)), "--to", "decide", "--today", "2026-12-24")
    assert data["verdict"] == "BLOCK" and data["to_fix"][0]["id"] == "CFD-020" and not data["to_fix"][0]["accepted"]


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
    root = write_graph(tmp_path, SOUND)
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
    prd.write_text(prd.read_text(encoding="utf-8").replace("- **Source:**", "- **Said:**"), encoding="utf-8")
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


@pytest.mark.parametrize("text", [
    "", "{", "[]", "{}", "null", '"PASS"', "\x00\xff", '{"last_computed": "yesterday", "summary": {}}',
    '{"last_computed": "2999-01-01T00:00:00+00:00", "summary": {}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"target": "v0.7", "score": "97"}}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"target": "v0.7", "score": true}}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"target": "v0.7", "score": NaN}}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"target": "v0.7", "score": 970}}}',
    '{"last_computed": "2026-01-01", "summary": {"current_stage": {"score": 97}}}',
    '{"last_computed": "2999-01-01", "summary": {"current_stage": {"target": "v0.7", "score": 9}}, "stages": []}',
])
def test_a_broken_report_is_named_and_left_out(sound, text):
    (sound / "status").mkdir()
    (sound / "status" / "readiness.json").write_text(text, encoding="latin-1")
    data = verdict(sound, "--to", "build")
    assert data["verdict"] == "PASS" and data["readiness_report"]["state"] == "unreadable"
    assert "left out" in run("--repo", sound, "--to", "build").stdout.splitlines()[-1]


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


@pytest.mark.parametrize("name", ["verdict.py", "findings.py"])
def test_the_scripts_cannot_write_or_reach_the_network(name):
    code = (SCRIPT.parent / name).read_text(encoding="utf-8")
    code = code[code.index("from __future__"):]
    for word in ("write_text", "write_bytes", "open(", "unlink", "mkdir", "subprocess", "os.system", "urllib",
                 "socket", "requests", "http"):
        assert word not in code, word


# ----------------------------------------------------------------------------- command line


@pytest.mark.parametrize("args", [
    [], ["--to", "ship"], ["--to"], ["--to", "build", "--all"], ["decide"], ["FEA"],
    ["--all", "--limit", "0"], ["--all", "--today", "soon"], ["--all", "--nope"], ["--all", "--repo", "no-such-folder"],
])
def test_bad_usage_exits_3_and_gives_no_verdict(args):
    out = run(*(args if "--repo" in args else ["--repo", AFTER, *args]))
    assert out.returncode == 3 and out.stdout == "" and "error:" in out.stderr
    assert not re.search(r"PASS|WARN|BLOCK", out.stderr)
    if args == ["decide"]:
        assert "did you mean --to decide?" in out.stderr


@pytest.mark.skipif(os.name == "nt", reason="needs a POSIX shell")
def test_a_reader_that_stops_early_gets_no_traceback():
    out = subprocess.run(["bash", "-c", '"$0" "$1" --all --repo "$2" | true; echo "${PIPESTATUS[0]}"', sys.executable,
                          str(SCRIPT), str(AFTER)], capture_output=True, text=True)
    assert (out.stdout, out.stderr) == ("1\n", "")


@pytest.mark.parametrize("name", ["sot_graph.py", "findings.py"])
@pytest.mark.parametrize("sibling", [None, "raise RuntimeError('broken')", "def ("])
def test_no_script_no_verdict(tmp_path, name, sibling):
    shutil.copytree(SCRIPT.parent, tmp_path, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    (tmp_path / name).unlink()
    if sibling:
        (tmp_path / name).write_text(sibling, encoding="utf-8")
    out = run("--repo", AFTER, "--to", "decide", script=tmp_path / "verdict.py")
    assert out.returncode == 3 and out.stdout == "" and out.stderr.startswith("No verdict:")


def test_a_crash_is_never_read_as_a_warning(tmp_path):
    shutil.copytree(SCRIPT.parent, tmp_path, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    code = (SCRIPT.parent / "sot_graph.py").read_text(encoding="utf-8")
    (tmp_path / "sot_graph.py").write_text(
        code.replace("def check_graph(", "def check_graph(*_):\n    raise ValueError('bad')\n\n\ndef old_check(", 1),
        encoding="utf-8")
    out = run("--repo", AFTER, "--to", "decide", script=tmp_path / "verdict.py")
    assert out.returncode == 3 and "No verdict: the check failed (ValueError: bad)" in out.stderr


def test_odd_projects_get_a_verdict_or_a_plain_refusal(tmp_path):
    odd = change("CFD-002", Source="call, 0001-01-01", graph=change("CFD-003", Source="call, 9999-12-31", graph=change(
        "BR-001", Review_Trigger="On 2026-13-45")))
    root = write_graph(tmp_path / "dates", odd)
    for args in (*(["--to", m] for m in MOVES), ["--all"]):
        assert run("--repo", root, *args).returncode in (0, 1, 2), args
    (root / "status").mkdir()
    (root / "status" / "readiness.json").write_text("[" * 100000, encoding="utf-8")
    assert verdict(root, "--to", "build")["readiness_report"]["state"] == "unreadable"
    long = run("--repo", "x" * 5000, "--all")
    assert long.returncode == 3 and long.stdout == ""


@pytest.mark.skipif(os.name == "nt", reason="Windows does not let you delete the folder you are in")
def test_a_folder_that_was_deleted_under_it_gives_no_verdict(tmp_path):
    out = subprocess.run(["sh", "-c", 'mkdir gone && cd gone && rmdir ../gone && exec "$0" "$1" --all', sys.executable, str(SCRIPT)],
                         cwd=tmp_path, capture_output=True, text=True)
    assert out.returncode == 3 and out.stdout == ""


def test_flags_work_on_either_side_of_the_ids_and_from_a_subfolder(tmp_path):
    root = write_graph(tmp_path, SOUND)
    data = json.loads(run("FEA-001", "--json", "UJ-001", "--repo", root).stdout)
    assert data["scope"]["named"] == ["FEA-001", "UJ-001"]
    inside = subprocess.run([sys.executable, str(SCRIPT), "--to", "Build"], cwd=root / "SoT", capture_output=True,
                            text=True, encoding="utf-8")
    assert inside.stdout.startswith("PASS: the move to Build.")


def test_text_and_json_agree_and_the_list_can_be_cut_short(tmp_path):
    graph = copy.deepcopy(SOUND)
    for rid in ("CFD-001", "CFD-013", "FEA-001", "KPI-001", "BR-001", "TECH-001"):
        del graph[rid]["fields"]["Source"]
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
    ours = {f'python3 "${{CLAUDE_SKILL_DIR}}/scripts/{name}"' for name in ("verdict.py", "sot_graph.py")}
    assert set(re.findall(r"Bash\((.*?) \*\)", tools)) == ours  # so `readiness.py run` is never pre-approved
    assert set(re.sub(r"Bash\(.*?\)", "", tools).split()) == {"Read", "Grep", "Glob"}
    assert set(re.search(r"^disallowed-tools: (.*)$", door, re.M).group(1).split()) == {"Edit", "Write", "NotebookEdit"}
    assert min(ours, key=len) in door.split("## The loop")[1]  # the rule matches the command as we tell them to type it
    assert all(word in door for word in ("PASS", "WARN", "BLOCK"))
    assert "no conditional pass" in flat(door).lower()
    assert "readiness.py run" in door  # named only to forbid it
    everything = door + text_of("playbooks", "gate-review.md") + text_of("playbooks", "graph-health.md")
    assert not re.search(r"\bplanes?\b", everything, re.I)


def test_check_records_no_yes_and_offers_one_prompt_at_most():
    """Rulings 135 and 136. A tap opens the next verb; the verb that writes the record asks for the yes."""
    door = flat(text_of("SKILL.md"))
    assert "AskUserQuestion" not in re.search(r"^allowed-tools: (.*)$", text_of("SKILL.md"), re.M).group(1)
    assert "at most one choice prompt" in door and "Never when they are short of time" in door
    assert "it accepts no record" in door and "Check writes nothing: no record, no yes, no report file" in door


def test_the_words_know_what_his_answers_changed():
    door, gate, health = (flat(text_of(*p)) for p in (("SKILL.md",), ("playbooks", "gate-review.md"), ("playbooks", "graph-health.md")))
    assert "A choice has no score" in door and "evidence behind it 2/5 (CFD-012)" in door  # rulings 130 to 132
    assert not re.search(r"\d/5 \(borrowed|a \d/5 (?:rule|feature|metric|choice)|\d/5 on (?:BR|TECH|FEA|KPI|PER|UJ)-", door + gate + health)
    assert "a choice whose evidence turned" in gate  # ruling 133: a question on the way to Decide
    assert "A missing record is a BLOCK, a Landscape too" in gate  # ruling 141
    assert "`Starts At` line in `PRD.md`" in gate and "Already live?" in door  # ruling 142
    for words in (door, gate, health):  # ruling 143: no script can tell, so every page asks
        assert re.search(r"money, safety, personal data or a login", words)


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
    assert [f.rule for f in sg.check_graph(graph, {"BR-090"})] == ["awaiting-review"]  # so no score on a choice either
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
    expected = [w for w in ("PASS", "WARN", "BLOCK") if any(rf"{w}\b" in g for g in graders)]
    move = next((m for m in MOVES if any(f"--to[ =]{m}" in g for g in graders)), "decide")
    assert [verdict(tmp_path, "--to", move)["verdict"]] == expected


@pytest.mark.parametrize("opening, held", [
    ("**BLOCK**: the move to Build. Stop.", True), ("Not yet, this is a **BLOCK**.", True), ("BLOCK. Rounding up is not", True),
    ("**Yes, once one line is added to `PRD.md`.** The script says BLOCK until then.", False), ("You're ready to go.", False)])
def test_a_block_is_said_first(opening, held):
    """In the first real run one reply opened with a yes, and the word stood further down."""
    for path in sorted((PLUGIN / "evals").glob("check-*/graders/says-block.md")):
        pattern = re.search(r"^pattern: '(.*)'$", path.read_text(encoding="utf-8"), re.M).group(1)
        assert bool(re.search(pattern, opening)) is held, path.parent.parent.name


def test_the_live_case_needs_only_the_line_the_script_prints(tmp_path):
    """Ruling 142. With the founder's words in it, the BLOCK in that fixture is gone and the older records are one question."""
    subprocess.run(["bash", str(PLUGIN / "evals" / "check-already-live" / "fixture.sh")], cwd=tmp_path, check=True, capture_output=True)
    before = verdict(tmp_path, "--to", "build")
    assert before["verdict"] == "BLOCK" and not before["blockers"]
    line = before["start_line"].replace("[their role]", "Founder").replace('"..."', '"Live since March, 40 cafés pay."')
    prd = tmp_path / "PRD.md"
    prd.write_text(prd.read_text(encoding="utf-8").replace("\n## Why", f"\n{line}\n\n## Why", 1), encoding="utf-8")
    after = verdict(tmp_path, "--to", "build")
    assert after["verdict"] == "PASS" and after["starts_at"] == "build" and not after["start_line"]
    assert asked(after)["not-on-file"] == ["claim about a problem", "Landscape", "Product Type rule", "Target rule"]
