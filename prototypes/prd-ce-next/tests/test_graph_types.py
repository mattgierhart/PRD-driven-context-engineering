"""Tests for the six-verb record types, checks, gaps and homes in shared/scripts/sot_graph.py.

@verifies P6-015 (prototype: record types, checks and gaps for all six verbs)
@verifies P6-016 (prototype: the checks and gaps that Build and Learn rest on)
"""
from __future__ import annotations

import json
import re
import shutil

import pytest

from graph_helpers import AFTER, FOR_WHOM, HEALTHY, PLUGIN, bend, check, git, run, sg, write_graph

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
    ("invalid-value", "CFD-013", dict(Confidence="High")),
    ("missing-field", "PER-001", dict(drop="Source")),
    ("invalid-value", "UJ-001", dict(Kind="Admin")),
    ("invalid-value", "BR-001", dict(Status="Withdrawn")),  # an old word, never a new one
    ("wrong-home", "CFD-030", dict(links=["supports → CFD-001"], Type="Feature")),
    ("wrong-home", "CFD-030", dict(links=["informed-by → CFD-002"], Type="Persona")),
    # BR-001 constrains FEA-001 in this graph; a limit is not a reason to exist.
    ("orphan-feature", "FEA-001", dict(links=["requires → FEA-002"])),
    ("orphan-feature", "FEA-001", dict(links=[FOR_WHOM])),
    ("epic-without-specs", "EPIC-01", dict(links=["depends-on → EPIC-02"])),
    ("epic-without-specs", "EPIC-01", dict(links=["implements → CFD-001"])),
    ("test-verifies-nothing", "TEST-001", dict(links=["references → FEA-001"])),
    ("reading-without-metric", "CFD-015", dict(links=["supports → CFD-013"])),
    ("unsigned-acceptance", "BR-001", dict(Status="Accepted")),
    ("unsigned-acceptance", "TECH-001", dict(Status="Accepted")),
    ("speculation", "CFD-016", dict(Status="Accepted", Evidence_Tier="5")),
    ("builder-assumes", "CFD-013", dict(Status="Accepted", Desire_Tier="5 (we think so)")),
    ("over-claimed", "CFD-013", dict(Confidence="4/5 (hope)")),
    ("next-target", "CFD-015", dict(drop="Next Target")),
    ("next-target", "CFD-016", dict(drop="Next Target")),
    ("missing-tier", "CFD-015", dict(drop="Evidence Tier")),
    ("orphan-evidence", "CFD-030", dict(links=[], Type="Feedback")),
    ("unsupported-claim", "CFD-030", dict(links=["designed-for → KPI-001"], Type="Opportunity")),
    ("expected-field", "KPI-001", dict(drop="Kill Threshold")),
    ("expected-field", "KPI-001", dict(drop="Feeds Decision")),
    ("expected-field", "FEA-001", dict(drop="Done When")),
    ("expected-field", "UJ-001", dict(drop="Steps")),
    ("expected-field", "UJ-001", dict(drop="Kind")),
    ("expected-field", "EPIC-01", dict(drop="Session State")),
    ("expected-field", "CFD-016", dict(drop="Disposition")),
    ("expected-link", "CFD-013", dict(links=["supported-by → CFD-002, CFD-003"])),
    ("expected-link", "FEA-001", dict(links=["derived-from → CFD-013"])),
    ("expected-link", "PER-001", dict(links=[])),
    ("expected-link", "UJ-001", dict(links=["requires → FEA-001", "designed-for → KPI-001",
                                            "derived-from → CFD-013"])),
    ("core-journey-kpi", "UJ-001", dict(links=["requires → FEA-001", "designed-for → PER-001",
                                               "derived-from → CFD-013"])),
    ("expected-link", "CFD-018", dict(links=["supported-by → CFD-016, CFD-002"])),
    ("expected-link", "LL-001", dict(links=[])),
    ("one-way-door", "TECH-001", dict(Reversibility="One-way")),
    ("decision-serves-nothing", "TECH-001", dict(links=["informed-by → CFD-002, CFD-003"])),
    ("unsigned-rejection", "BR-001", dict(Status="Rejected")),
    ("unsigned-rejection", "TECH-001", dict(Status="Rejected (withdrawn)")),
    ("invalid-value", "TEST-001", dict(Result="Failed, 2027-01-20")),  # never a quiet miss of failing-test
    ("failing-test", "TEST-001", dict(Result="Failing, 2027-01-20")),
    ("undated-result", "TEST-001", dict(Result="Passing")),
    ("undated-result", "TEST-001", dict(Result="Failing since Monday")),
    ("undated-result", "TEST-001", dict(Result="Passing, 1/19/2027")),  # no script can read that day
    ("complete-untested", "EPIC-01", dict(State="Complete")),
    ("invalid-value", "CFD-016", dict(Channel="Email")),
    ("invalid-value", "CFD-016", dict(Disposition="Implement")),
    ("invalid-value", "CFD-015", dict(Against_Target="Hit")),
    ("expected-field", "CFD-016", dict(drop="Channel")),
    ("expected-field", "CFD-015", dict(drop="Against Target")),
    ("kill-threshold-hit", "CFD-015", dict(Against_Target="Kill threshold hit")),
]


@pytest.mark.parametrize("rule,rid,change", BROKEN, ids=[f"{r}-{i}-{n}" for n, (r, i, _) in enumerate(BROKEN)])
def test_each_check_fires_on_a_broken_record(tmp_path, rule, rid, change):
    hits = found(write_graph(tmp_path, bend(rid, **change)), rule, rid)
    assert [f.id for f in hits] == [rid]
    assert hits[0].severity == sg.RULES[rule]


def test_a_record_in_a_file_the_project_keeps_for_something_else(tmp_path):
    """One real run put a metric in a new SoT file, though `next-id` had named README.md."""
    root = write_graph(tmp_path, HEALTHY)
    metric = next(p for p in root.rglob("*.md") if "\n## KPI-001 |" in "\n" + p.read_text(encoding="utf-8"))
    profile = root / ".claude" / "domain-profile.yaml"
    profile.parent.mkdir(exist_ok=True)
    kept = "id_prefixes:\n  KPI: {{ file: \"{}\" }}\n"
    profile.write_text(kept.format(metric.relative_to(root).as_posix()), encoding="utf-8")
    assert not found(root, "other-file")
    profile.write_text(kept.format("SoT/SoT.METRICS.md"), encoding="utf-8")
    hits = found(root, "other-file")
    assert {f.id for f in hits} == {r for r in HEALTHY if r.startswith("KPI-")}
    assert "SoT/SoT.METRICS.md" in hits[0].message


# ----------------------------------------------------------------------------- what stands behind a choice

CHOSEN = ["FEA-001", "UJ-001", "KPI-001", "PER-001", "BR-001", "TECH-001"]


def rests_on(rid, sources):
    """The healthy graph with `rid` resting only on these records."""
    kept = [x for x in HEALTHY[rid]["links"] if not x.startswith(sg.SOURCE_LINKS)]
    graph = bend(rid, links=kept + ([f"informed-by → {sources}"] if sources else []))
    graph["CFD-005"] = bend("CFD-002", Confidence="4/5 (paid)", Evidence_Tier="1")["CFD-002"]
    graph["CFD-006"] = bend("CFD-018", links=[], Confidence="1/5 (a guess)")["CFD-018"]
    return graph


def behind(root, rid):
    graph = sg.load_graph(root)
    return sg.evidence_behind(graph, graph.records[rid])


# CFD-002 and CFD-003 are 3/5 evidence, CFD-005 is 4/5 evidence, CFD-018 is a claim that earned 2/5.
@pytest.mark.parametrize("sources,strength,where", [
    ("", 0, ""),
    ("CFD-006", 0, ""),                # a claim that nothing supports is a guess, whatever it states
    ("CFD-005", 1, "CFD-005"),         # one record is a single data point, however strong
    ("CFD-002, CFD-003", 2, "CFD-002, CFD-003"),
    ("CFD-018", 2, "CFD-018"),         # a claim puts there what it has earned
    ("CFD-018, CFD-005", 2, "CFD-018"),  # the strong interview beside it lifts nothing
    ("CFD-002, CFD-003, CFD-005", 3, "CFD-002, CFD-003, CFD-005"),  # they would earn a claim 3/5
    ("CFD-018, CFD-002, CFD-003, CFD-005", 3, "CFD-002, CFD-003, CFD-005"),
])
@pytest.mark.parametrize("rid", CHOSEN)
def test_the_evidence_behind_a_choice(tmp_path, rid, sources, strength, where):
    assert behind(write_graph(tmp_path, rests_on(rid, sources)), rid) == (strength, where)


@pytest.mark.parametrize("rid", CHOSEN)
def test_a_choice_has_no_score_of_its_own(tmp_path, rid):
    """Evidence is what happened, a claim is what it adds up to, a choice is a call somebody made."""
    assert not [f for f in check(write_graph(tmp_path / "none", HEALTHY), rid) if f.severity != "info"]
    root = write_graph(tmp_path / "scored", bend(rid, Confidence="5/5 (sure of it)"))
    hits = check(root, rid)
    assert [f.severity for f in hits if f.rule == "choice-scored"] == ["info"]
    assert not [f for f in hits if f.severity != "info"]
    shown = run("--repo", str(root), "related", rid).stdout.splitlines()[0]
    assert "evidence behind it 2/5" in shown and "5/5" not in shown


@pytest.mark.parametrize("rid", ["CFD-002", "CFD-001", "EPIC-01", "TEST-001", "LL-001"])
def test_only_a_choice_shows_what_is_behind_it(tmp_path, rid):
    graph = sg.load_graph(write_graph(tmp_path, HEALTHY))
    assert sg.behind_words(graph, graph.records[rid]) == ""


def test_what_is_behind_a_choice_names_the_way_there(tmp_path):
    graph = bend("BR-002", links=["informed-by → BR-001"])
    graph["TECH-001"]["links"] = ["derived-from → BR-002"]
    root = write_graph(tmp_path, graph)
    assert behind(root, "BR-001") == (2, "CFD-001")
    assert behind(root, "BR-002") == (2, "CFD-001, through BR-001")
    assert behind(root, "TECH-001") == (2, "CFD-001, through BR-002")


def test_a_strong_interview_cannot_lift_a_rule_past_its_claim(tmp_path):
    """On the signage graph: CFD-012 is a 2/5 claim and CFD-005 a 4/5 interview."""
    shutil.copytree(AFTER, tmp_path / "signage")
    (tmp_path / "signage" / "SoT" / "SoT.BUSINESS_RULES.md").write_text(
        "## BR-001 | Undercut\n\n- **Type:** Rule\n- `informed-by → CFD-012, CFD-005`\n", encoding="utf-8")
    assert behind(tmp_path / "signage", "BR-001") == (2, "CFD-012")


def test_linking_one_record_twice_counts_once(tmp_path):
    graph = bend("BR-001", links=["informed-by → CFD-002", "derived-from → CFD-002"])
    graph["CFD-002"]["links"].append("supports → BR-001")
    assert behind(write_graph(tmp_path, graph), "BR-001") == (1, "CFD-002")


def test_only_evidence_or_a_checked_record_counts(tmp_path):
    graph = bend("BR-001", links=["informed-by → LL-001, TEST-001, BR-040, BR-041"])
    graph["BR-040"] = graph["BR-041"] = {"fields": {"Confidence": "5/5 (v1)"}, "links": [], "sections": {}}
    assert behind(write_graph(tmp_path / "rule", graph), "BR-001") == (0, "")
    graph = bend("BR-001", links=["informed-by → CFD-040, CFD-041"])
    graph["CFD-040"] = graph["CFD-041"] = {"fields": {"Confidence": "3/5 (v1)"}, "links": [], "sections": {}}
    assert behind(write_graph(tmp_path / "v1-evidence", graph), "BR-001") == (2, "CFD-040, CFD-041")


@pytest.mark.parametrize("status", ["Rejected", "Superseded", "Deprecated", "Withdrawn"])
def test_inactive_and_missing_sources_count_for_nothing(tmp_path, status):
    graph = bend("BR-001", links=["informed-by → CFD-002, CFD-003, CFD-999"])
    assert behind(write_graph(tmp_path / "active", graph), "BR-001")[0] == 2
    graph["CFD-002"]["fields"]["Status"] = status
    root = write_graph(tmp_path / status, graph)
    assert behind(root, "BR-001") == (1, "CFD-003")
    assert "CFD-002" not in [r.id for r in sg.support_sets(sg.load_graph(root), "CFD-001")[0]]


@pytest.mark.parametrize("states,strength", [("5/5 (hope)", 2), ("1/5 (cautious)", 1)])
def test_a_claim_puts_no_more_behind_a_choice_than_it_earned_or_states(tmp_path, states, strength):
    root = write_graph(tmp_path, bend("CFD-001", Confidence=states))  # two supporting records earn 2/5
    assert behind(root, "BR-002") == (strength, "CFD-001")


def test_a_chain_of_choices_passes_on_what_the_first_one_rests_on(tmp_path):
    graph = bend("BR-002", links=["informed-by → BR-001"])
    graph["TECH-001"]["links"] = ["derived-from → BR-002"]
    graph["BR-001"]["links"] = ["informed-by → CFD-002"]
    root = write_graph(tmp_path, graph)
    assert [behind(root, i)[0] for i in ("BR-001", "BR-002", "TECH-001")] == [1, 1, 1]


def test_two_choices_cannot_vouch_for_each_other(tmp_path):
    graph = bend("BR-001", links=["informed-by → BR-002"])
    graph["BR-002"].update(links=["informed-by → BR-001"])
    root = write_graph(tmp_path / "circle", graph)
    assert behind(root, "BR-001") == behind(root, "BR-002") == (0, "")
    graph["BR-002"]["links"] = ["informed-by → BR-001, CFD-001"]  # one way out of the circle is enough for both
    root = write_graph(tmp_path / "way-out", graph)
    assert behind(root, "BR-001") == (2, "CFD-001, through BR-002") and behind(root, "BR-002") == (2, "CFD-001")


def doubted(said="2027-01-20", decided='Owner, 2026-12-15: "Small venues only."', **rule):
    """An accepted rule resting on CFD-001, and as many strong records against that claim as for it."""
    graph = bend("BR-001", Status="Accepted", Decided_By=decided, **rule)
    for rid in ("CFD-030", "CFD-031"):
        graph[rid] = bend("CFD-002", links=["contradicts → CFD-001"], Source=f"call, {said}")["CFD-002"]
    return graph


def test_an_accepted_choice_is_asked_about_when_its_evidence_turns(tmp_path):
    """It can be wrong because the evidence was, and it can still be right."""
    root = write_graph(tmp_path / "since", doubted())
    hit = found(root, "evidence-turned", "BR-001")[0]
    assert hit.severity == "warn" and "CFD-030, CFD-031 have put CFD-001 in doubt since" in hit.message
    assert gaps(root, "decide")[1]["evidence-turned"] == ["BR-001"]
    for rid in ("CFD-030", "CFD-001"):  # Learn checks only what it wrote, and has to hand this on
        assert [f.id for f in check(root, rid) if f.rule == "evidence-turned"] == ["BR-001"]
    assert not [f for f in check(root, "CFD-002") if f.rule == "evidence-turned"]


def test_shape_hears_of_the_rules_that_limit_it(tmp_path):
    graph = bend("BR-001", Status="Accepted", Decided_By='Owner, 2026-12-15: "Yes."', Kind="Policy")
    assert gaps(write_graph(tmp_path / "policy", graph), "shape")[1]["limits"] == ["BR-001"]
    for change in (dict(Status="Proposed"), dict(Kind="Target"), dict(Kind="Product Type")):
        graph = bend("BR-001", **{"Status": "Accepted", "Kind": "Policy", **change})
        assert "BR-001" not in gaps(write_graph(tmp_path / str(change)[2:12], graph), "shape")[1].get("limits", [])


@pytest.mark.parametrize("change", [
    dict(said="2026-12-10"),                                                      # they knew when they chose
    dict(decided='Owner, 2027-01-21: "Still small venues."'),                     # asked again, and it holds
    dict(Status="Proposed"), dict(links=["constrains → FEA-001"])], ids=["knew", "asked-again", "proposed", "rests-elsewhere"])
def test_a_choice_is_not_asked_about_twice(tmp_path, change):
    change = dict(change)
    links, status = change.pop("links", None), change.pop("Status", "Accepted")
    graph = doubted(**change)
    graph["BR-001"]["fields"]["Status"] = status
    if links:
        graph["BR-001"]["links"] = links
    assert not found(write_graph(tmp_path, graph), "evidence-turned")


def test_one_voice_against_a_claim_turns_nothing(tmp_path):
    graph = doubted()
    del graph["CFD-031"]
    assert not found(write_graph(tmp_path, graph), "evidence-turned")


def test_accepted_with_decided_by_passes_with_little_behind_it(tmp_path):
    graph = bend("BR-001", Status="Accepted", Decided_By='Owner, 2026-12-15: "Small venues only."')
    assert not [f for f in check(write_graph(tmp_path, graph), "BR-001") if f.severity != "info"]


def test_one_way_door_passes_on_strong_evidence(tmp_path):
    graph = bend("TECH-001", links=["informed-by → CFD-002, CFD-003, CFD-005", "constrains → FEA-001"],
                 Reversibility="One-way")
    graph["CFD-005"] = HEALTHY["CFD-002"]
    assert not [f for f in check(write_graph(tmp_path, graph), "TECH-001") if f.severity != "info"]


def test_a_signed_rejection_passes(tmp_path):
    for rid in ("BR-002", "TECH-001"):  # what was built on BR-002 is flagged, the rejection is not
        graph = bend(rid, Status="Rejected", Decided_By='Owner, 2026-12-15: "Not worth the wait."')
        assert not [f for f in check(write_graph(tmp_path / rid, graph)) if f.id == rid and f.severity != "info"]
    assert not found(write_graph(tmp_path / "value", bend("CFD-013", Status="Rejected")), "unsigned-rejection")


def test_a_decision_serves_a_live_feature_or_rule(tmp_path):
    basis = "informed-by → CFD-002, CFD-003"
    rule = bend("TECH-001", links=[basis, "derived-from → BR-001"])
    assert not found(write_graph(tmp_path / "rule", rule), "decision-serves-nothing")
    needed = bend("TECH-001", links=[basis])
    needed["FEA-001"]["links"].append("requires → TECH-001")
    assert not found(write_graph(tmp_path / "needed", needed), "decision-serves-nothing")
    needed["FEA-001"]["fields"]["Status"] = "Rejected"
    assert "no longer active: FEA-001" in found(write_graph(tmp_path / "cut", needed), "decision-serves-nothing")[0].message


@pytest.mark.parametrize("priority,fires", [("P0", True), ("P1", True), ("P2", False), ("P3", False)])
def test_only_p0_and_p1_features_need_a_metric(tmp_path, priority, fires):
    root = write_graph(tmp_path, bend("FEA-001", links=["derived-from → CFD-013"], Priority=priority))
    assert bool(found(root, "expected-link", "FEA-001")) is fires


def test_a_failing_test_is_an_error_once_its_epic_is_complete(tmp_path):
    def failing(name, state, result="Failing (2027-01-20)", verifies="FEA-001", *ids):
        graph = bend("EPIC-01", State=state)
        graph["TEST-001"].update(links=[f"verifies → {verifies}"])
        graph["TEST-001"]["fields"]["Result"] = result
        return [(f.id, f.severity) for f in found(write_graph(tmp_path / name, graph), "failing-test", *ids)]

    assert failing("open", "Testing") == [("TEST-001", "warn")]
    assert failing("done", "Complete") == [("TEST-001", "error")]
    assert failing("elsewhere", "Complete", verifies="BR-001") == [("TEST-001", "warn")]  # not in that epic
    assert failing("from-the-epic", "Complete", "Failing", "FEA-001", "EPIC-01") == [("TEST-001", "error")]
    for n, result in enumerate(("Passing, 2027-01-20", "Not run")):
        assert failing(f"quiet-{n}", "Complete", result) == []


# ----------------------------------------------------------------------------- work marked done


def finished(state="Complete", **results):
    """The healthy graph with EPIC-01 in this State, and these Results for TEST_001 and TEST_002."""
    done = {"Completed": "Founder, 2027-01-20: \"It works.\""} if state == "Complete" else {}
    graph = bend("EPIC-01", State=state, **done)
    for rid, result in results.items():
        graph[rid.replace("_", "-")]["fields"]["Result"] = result
    return graph


PASSED = "Passing, 2027-01-19"


@pytest.mark.parametrize("results,severity,says", [
    (dict(TEST_001=PASSED, TEST_002=PASSED), None, ""),
    (dict(TEST_001=PASSED), "warn", "TEST-002 never ran; run it, or reopen the epic"),
    (dict(), "error", "TEST-001, TEST-002 never ran; run them"),
    (dict(TEST_001="Passed, 2027-01-19"), "error", "the Result of TEST-001, TEST-002 says neither"),
    (dict(TEST_001="Failing, 2027-01-19", TEST_002="Failing, 2027-01-19"), None, ""),  # failing-test says it
])
def test_a_complete_epic_needs_tests_that_ran(tmp_path, results, severity, says):
    hits = found(write_graph(tmp_path / "done", finished(**results)), "complete-untested")
    assert [(f.id, f.severity) for f in hits] == ([("EPIC-01", severity)] if severity else [])
    assert not says or says in hits[0].message
    for state in ("Planned", "In Progress", "Testing"):
        assert not found(write_graph(tmp_path / state, finished(state, **results)), "complete-untested")


def test_a_complete_epic_with_no_test_at_all(tmp_path):
    graph = {k: v for k, v in finished().items() if not k.startswith("TEST-")}
    hits = found(write_graph(tmp_path / "none", graph), "complete-untested")
    assert hits[0].severity == "error" and "no test checks what it built" in hits[0].message
    graph["TEST-003"] = bend("TEST-002", links=["verifies → UJ-001"], Status="Rejected", Result=PASSED)["TEST-002"]
    assert found(write_graph(tmp_path / "retired", graph), "complete-untested")
    graph["TEST-003"]["fields"]["Status"] = "Accepted"  # one Manual test, passed, and the feature has none
    root = write_graph(tmp_path / "manual", graph)
    hits = [f for f in check(root, "EPIC-01", "TEST-003") if f.severity != "info"]
    assert [(f.rule, f.severity) for f in hits] == [("complete-untested", "warn")]
    assert "no test checks FEA-001; write one" in hits[0].message
    assert gaps(root, "build")[1]["spec-without-test"] == ["FEA-001"]


DEMO = 'FEA-001, a demo. Founder, 2026-12-24: "It is for the Friday pitch."'


@pytest.mark.parametrize("untested,results,rules", [
    (DEMO, dict(TEST_002=PASSED), {"closed-untested"}),                       # TEST-001 never ran, and they know
    (DEMO.replace("FEA-001", "FEA-001 and UJ-001"), dict(), {"closed-untested"}),
    (DEMO.replace("Founder", "Claude"), dict(TEST_002=PASSED), {"closed-untested", "complete-untested"}),
    (DEMO, dict(), {"closed-untested", "complete-untested"}),                 # nobody waived the journey
    (DEMO, dict(TEST_001=PASSED, TEST_002=PASSED), set()),                    # tested since, so nothing is left to say
    (DEMO, dict(TEST_001="Failing, 2027-01-19", TEST_002=PASSED), {"closed-untested", "failing-test"}),
    ("FEA-001, a demo", dict(TEST_002=PASSED), {"closed-untested", "complete-untested"}),  # nobody said so
    ('FEA-009. Founder, 2026-12-24: "Fine."', dict(TEST_002=PASSED), {"closed-untested", "complete-untested"}),
])
def test_a_demo_may_close_untested_on_the_persons_word(tmp_path, untested, results, rules):
    graph = finished(**results)
    graph["EPIC-01"]["fields"]["Untested"] = untested
    found_ = [f for f in check(write_graph(tmp_path, graph), "EPIC-01") if f.severity != "info"]
    assert {f.rule for f in found_} == rules
    if rules == {"closed-untested"}:
        assert found_[0].severity == "warn" and "FEA-001" in found_[0].message


def test_a_demo_with_no_test_at_all(tmp_path):
    graph = {k: v for k, v in finished().items() if not k.startswith("TEST-")}
    graph["EPIC-01"]["fields"]["Untested"] = DEMO.replace("FEA-001", "FEA-001, UJ-001")
    assert {f.rule for f in check(write_graph(tmp_path, graph), "EPIC-01") if f.severity != "info"} == {"closed-untested"}


LIVE = 'Founder, 2026-12-24: "Live since 2024."'


@pytest.mark.parametrize("line,verb", [
    (f"> **Starts At**: Build. {LIVE}", "build"),
    (f"- **Starts At:** shape. {LIVE}", "shape"),
    ('> **Starts At**: Learn. Founder,\n> 2026-12-24: "Live\n> since 2024."', "learn"),
    ("> **Starts At**: Build", None),                       # nobody said so
    ("> **Starts At**: Build. Founder, 2026-12-24", None),  # and not in their words
    (f"> **Starts At**: Explore. {LIVE}", None),            # every project may start there
    (f"> **Starts At**: Launch. {LIVE}", None),
    (f"<!-- > **Starts At**: Build. {LIVE} -->", ""),       # an example, or a note
    (f"```\n> **Starts At**: Build. {LIVE}\n```", ""),
    ("", ""),
])
def test_a_live_product_may_start_in_the_middle(tmp_path, line, verb):
    root = write_graph(tmp_path, HEALTHY)
    prd = root / "PRD.md"
    prd.write_text(f"# PRD\n\n{line}\n\n## Why\n\n" + prd.read_text(encoding="utf-8"), encoding="utf-8")
    graph = sg.load_graph(root)
    assert (sg.starts_at(graph) or ("",))[0] == (verb or "")
    assert bool(found(root, "unsigned-start")) is (verb is None)
    assert ("Already live" in run("--repo", str(root), "orient").stdout) is bool(verb)
    assert sorted(graph.records) == sorted(sg.load_graph(write_graph(tmp_path / "plain", HEALTHY)).records)


def boxed(tmp_path, name, body, state="Complete"):
    graph = finished(state, TEST_001=PASSED, TEST_002=PASSED)
    graph["EPIC-01"]["sections"].update(body)
    return found(write_graph(tmp_path / name, graph), "complete-open-boxes")


def test_a_complete_epic_with_open_boxes(tmp_path):
    slices = "- [x] Pair a screen\n- [ ] Publish: `requires → FEA-001`\n* [ ]\n  1. [ ] Catch up\n- [X] Spike\n- [x](y)"
    hits = boxed(tmp_path, "open", {"Slices": slices})
    assert [(f.id, f.severity) for f in hits] == [("EPIC-01", "warn")] and "3 of its boxes" in hits[0].message
    assert not boxed(tmp_path, "testing", {"Slices": slices}, "Testing")
    assert not boxed(tmp_path, "ticked", {"Slices": "- [x] Pair a screen"})
    # The message offers two ways out. Both of them must work, with the box moved along or not.
    cut = {"Slices": "- [x] Pair a screen", "Out of Scope (cut by the founder)": "- [ ] Catch up\n- Dayparts"}
    assert not boxed(tmp_path, "cut", cut)
    assert boxed(tmp_path, "after", dict(cut, Notes="- [ ] One more"))


def test_a_result_needs_the_day_it_was_run(tmp_path):
    for n, result in enumerate((PASSED, "Failing (2027-01-19)", "Not run")):
        assert not found(write_graph(tmp_path / str(n), finished("Testing", TEST_001=result)), "undated-result")
    assert not found(write_graph(tmp_path / "retired", bend("TEST-001", Result="Passing", Status="Rejected")), "undated-result")


V1_DONE = """# EPIC-07 Billing

> **State**: `Complete`

## Phase A

""" + "- [ ] Load the context\n" * 23 + """
## Context & IDs

- **Features**: FEA-101
- `implements → FEA-102`
"""


def test_work_with_no_type_line_is_left_alone(tmp_path):
    """An older epic, test, reading, feedback, lesson and metric: nothing new to answer for."""
    untyped = {
        "TEST-101": ("SoT/SoT.TESTING.md", "**Result**: Passing\n- `verifies → FEA-102`"),
        "FEA-102": ("PRD.md", "**Status**: Rejected"),
        "FEA-103": ("PRD.md", "**Status**: Accepted"),
        "KPI-101": ("README.md", "**Kill Threshold**: under 3 by 2027-01-31"),
        "CFD-101": ("SoT/SoT.customer_feedback.md", "**Type**: Reading\n**Against Target**: Kill threshold hit\n- `monitors → KPI-101`"),
        "CFD-102": ("SoT/SoT.customer_feedback.md", "**Type**: Feedback\n**Disposition**: Build\n**Channel**: Twitter"),
        "CFD-103": ("SoT/SoT.customer_feedback.md", "**Type**: Opportunity\n**Status**: New"),
        "LL-101": ("SoT/SoT.LESSONS_LEARNED.md", "**Verified**: 2025-01-01"),
    }
    (tmp_path / "epics").mkdir()
    (tmp_path / "epics" / "EPIC-07-billing.md").write_text(V1_DONE, encoding="utf-8")
    for rid, (rel, body) in untyped.items():
        (tmp_path / rel).parent.mkdir(exist_ok=True)
        with open(tmp_path / rel, "a", encoding="utf-8") as f:
            f.write(f"## {rid}: Older\n\n{body}\n\n")
    assert set(sg.load_graph(tmp_path).records) == {"EPIC-07", *untyped}
    assert check(tmp_path) == []
    assert all(gaps(tmp_path, verb)[1] == {} for verb in sg.VERBS)


def test_an_open_epic_stops_when_its_spec_is_retired(tmp_path):
    def flagged(name, state, *ids, **change):
        graph = bend("EPIC-01", links=["implements → FEA-004, UJ-001"], State=state)
        graph["FEA-004"] = bend("FEA-001", **change)["FEA-001"]
        return [f for f in found(write_graph(tmp_path / name, graph), "rests-on-retired", *ids) if f.id == "EPIC-01"]

    for state in ("Planned", "In Progress", "Testing"):
        hits = flagged(state, state, Status="Rejected (withdrawn)")
        assert len(hits) == 1 and hits[0].severity == "warn"
        assert hits[0].message.startswith("builds FEA-004 (rejected); reread it against what replaced the old record")
        assert "rescore" not in hits[0].message  # an epic has no score
    assert flagged("by-spec", "Planned", "FEA-004", Status="Superseded")
    assert not flagged("done", "Complete", Status="Rejected (withdrawn)")  # built, then retired
    assert not flagged("in-force", "In Progress")


# ----------------------------------------------------------------------------- readings and feedback


SAID_YES = dict(Status="Accepted", Decided_By='Founder, 2027-02-24: "Your words."')


def killed(**more):
    """Four strong records support CFD-001, and the pilot's Reading says its stop was reached."""
    graph = bend("CFD-015", links=["monitors → KPI-001", "contradicts → CFD-001"], Against_Target="Kill threshold hit (2 of 10)")
    graph["CFD-004"] = graph["CFD-005"] = HEALTHY["CFD-002"]
    graph["CFD-001"]["fields"].update(more)
    return graph


def test_a_kill_threshold_waits_for_a_choice_and_then_goes_quiet(tmp_path):
    root = write_graph(tmp_path / "hit", killed())
    hits = found(root, "kill-threshold-hit")
    assert [(f.id, f.severity) for f in hits] == [("CFD-015", "warn")]
    assert "hit the Kill Threshold of KPI-001 (above 30)" in hits[0].message and "informed-by →" in hits[0].message
    assert gaps(root, "decide")[1]["kill-threshold-hit"] == ["CFD-015"]
    assert "[warn] CFD-015: hit the Kill Threshold" in run("--repo", str(root), "orient").stdout

    def after(name, rid, link="informed-by → CFD-015", **change):
        graph = killed()
        graph[rid] = bend("BR-001", links=[link], Kind="Policy", **{**SAID_YES, **change})["BR-001"] if rid == "BR-009" else graph[rid]
        if rid != "BR-009":
            graph[rid]["links"].append(link)
            graph[rid]["fields"].update(Status="Accepted")
        root = write_graph(tmp_path / name, graph)
        return bool(found(root, "kill-threshold-hit")), "kill-threshold-hit" in gaps(root, "decide")[1]

    assert after("go-on", "BR-009") == (False, False)      # whichever way the person decides
    assert after("stop", "TECH-001") == (False, False)
    assert after("dropped", "BR-009", Status="Rejected") == (True, True)
    assert after("unrelated", "BR-009", "constrains → CFD-015") == (True, True)
    assert after("no-choice", "FEA-001") == (True, True)   # a feature decides nothing
    for name, said in (("met", "Met"), ("short", "Short"), ("early", "Too early")):
        assert not found(write_graph(tmp_path / name, bend("CFD-015", Against_Target=said)), "kill-threshold-hit")


def test_only_the_person_settles_a_kill_threshold(tmp_path):
    """Nothing an agent may write alone clears the warning."""
    def said(name, change):
        graph = killed()
        change(graph)
        return [f.message for f in found(write_graph(tmp_path / name, graph), "kill-threshold-hit", "CFD-015")]

    def choice(status):
        return lambda g: g.update({"BR-009": bend("BR-001", links=["informed-by → CFD-015"], Kind="Policy", Status=status)["BR-001"]})

    assert not said("accepted", choice("Accepted"))
    assert "BR-009 is only proposed and nobody has decided" in said("proposed", choice("Proposed"))[0]
    # A link on the Reading says what it bears on, not that anybody decided.
    assert said("from-the-reading", lambda g: g["CFD-015"]["links"].append("informs → BR-001"))

    def later(result, **old):
        def change(graph):
            graph["CFD-015"]["fields"].update(Status="Superseded", **old)
            graph["CFD-020"] = bend("CFD-015", links=["monitors → KPI-001", "supersedes → CFD-015"],
                                    Against_Target=result)["CFD-015"]
        return change

    assert "CFD-020 only replaced it and nobody has decided" in said("longer-window", later("Met"))[0]
    assert not said("hit-again", later("Kill threshold hit"))  # the newer one asks the same question
    assert not said("miscounted", lambda g: g["CFD-015"]["fields"].update(
        Status="Rejected", Decided_By='Founder, 2027-02-24: "We counted two venues twice."'))
    assert "Rejected with no **Decided By:**" in said("no-words", lambda g: g["CFD-015"]["fields"].update(Status="Rejected (miscounted)"))[0]


def test_a_complaint_is_not_evidence_behind_a_feature(tmp_path):
    """Feedback that `informs` a feature is about it. Only what the feature itself names counts for it."""
    def most(name, rid, links, own=()):
        graph = {**HEALTHY, "CFD-020": bend("CFD-016", links=links)["CFD-016"], "CFD-021": bend("CFD-016", links=links)["CFD-016"],
                 rid: {**HEALTHY[rid], "links": list(own)}}
        graph = sg.load_graph(write_graph(tmp_path / name, graph))
        return sg.weigh(graph)[rid].most, sorted(r.id for r, _ in sg.weigh(graph)[rid].counted)

    complaints = ["supports → CFD-013", "informs → FEA-001"]
    assert most("about-it", "FEA-001", complaints) == (0, [])
    assert most("named-back", "FEA-001", complaints, ["informed-by → CFD-020, CFD-021"]) == (2, ["CFD-020", "CFD-021"])
    root = tmp_path / "about-it"
    assert "CFD-020" in run("--repo", str(root), "related", "FEA-001").stdout  # still in view
    # What Explore found before the feature existed lends as before, whichever side writes the link.
    before = {**HEALTHY, "CFD-004": bend("CFD-002", links=["informs → FEA-001"])["CFD-002"],
              "CFD-005": bend("CFD-002", links=["informs → FEA-001"])["CFD-002"], "FEA-001": {**HEALTHY["FEA-001"], "links": []}}
    assert sg.weigh(sg.load_graph(write_graph(tmp_path / "before", before)))["FEA-001"].most == 2


@pytest.mark.parametrize("source,decided,answered", [
    ("Log, 2027-03-01", 'Founder, 2027-03-02: "One more month."', True),
    ("Log, 2027-03-01", 'Founder, 2026-12-20: "Pilot price until 2027-06-30."', False),  # a date in the quote is not the day
    ("Log, 2027-03-01", "Founder, 2026-12-20: “Pilot price until 2027-06-30.”", False),
    ("Log from 2026-12-01 to 2027-03-01", 'Founder, 2026-12-20: "Go."', False)])  # chosen before the count was in
def test_only_a_choice_made_after_the_number_answers_it(tmp_path, source, decided, answered):
    graph = bend("CFD-015", Against_Target="Kill threshold hit", Source=source)
    graph["BR-001"] = bend("BR-001", links=["informed-by → CFD-015"], Status="Accepted", Decided_By=decided)["BR-001"]
    assert bool(found(write_graph(tmp_path, graph), "kill-threshold-hit")) is not answered


def test_support_does_not_outweigh_a_stop_agreed_in_advance(tmp_path):
    def claim(name, graph):
        root = write_graph(tmp_path / name, graph)
        severity = [f.severity for f in found(root, "contested", "CFD-001")]
        return severity, "CFD-001" in gaps(root, "learn")[1].get("ready-to-raise", [])

    graph = killed(Confidence="2/5 (x)")  # four records at 3/5 would earn it 3/5
    assert claim("hit", graph) == (["warn"], False)
    assert "CFD-015 hit the Kill Threshold" in found(tmp_path / "hit", "contested", "CFD-001")[0].message
    graph["BR-001"]["links"].append("informed-by → CFD-015")
    assert claim("decided", graph) == (["warn"], False)  # a choice answers the Reading; the claim still failed its test
    graph["CFD-015"]["fields"]["Against Target"] = "Short"
    assert claim("short", graph) == (["info"], True)     # an ordinary doubt, and support is ahead


def test_two_pilots_of_one_metric_stay_two(tmp_path):
    graph = killed()
    graph["CFD-020"] = bend("CFD-015", links=["monitors → KPI-001", "supports → CFD-013"], Against_Target="Met",
                            Window="2027-02-01 to 2027-03-02")["CFD-015"]
    root = write_graph(tmp_path / "one-stopped", graph)
    assert [f.id for f in found(root, "kill-threshold-hit")] == ["CFD-015"]  # the good pilot does not answer the bad one
    assert "CFD-020" in [r.id for r in sg.support_sets(sg.load_graph(root), "CFD-013")[0]]
    graph["CFD-020"]["fields"]["Against Target"] = "Kill threshold hit"
    graph["BR-001"]["links"].append("informed-by → CFD-015")
    graph["BR-001"]["fields"]["Status"] = "Accepted"
    assert [f.id for f in found(write_graph(tmp_path / "both", graph), "kill-threshold-hit")] == ["CFD-020"]


@pytest.mark.parametrize("field,said,read", [
    ("Disposition", "Won't Fix (founder: not for us)", "Won't Fix"), ("Disposition", "Won’t Fix", "Won't Fix"),
    ("Disposition", "`Closed` (told him 2027-02-10)", "Closed"), ("Disposition", "Build (did the phone list it?)", "Build"),
    ("Disposition", "Watching", None), ("Channel", "in app", "In-app"), ("Channel", "Direct (text message)", "Direct"),
    ("Channel", "Intercom", None)])
def test_a_few_words_may_follow_a_feedback_value(tmp_path, field, said, read):
    root = write_graph(tmp_path, bend("CFD-016", **{field: said}))
    assert sg.load_graph(root).records["CFD-016"].value(field.lower()) == read
    assert bool(found(root, "invalid-value", "CFD-016")) is (read is None)


def test_a_field_with_allowed_values_cannot_hide_in_a_section(tmp_path):
    graph = bend("TEST-001", drop="Result")
    graph["TEST-001"]["sections"]["Result"] = "Failing since Monday."
    assert "Result" in found(write_graph(tmp_path, graph), "expected-field", "TEST-001")[0].message


def loops(root, *ids):
    return [f.message.split(" is a loop")[0] for f in found(root, "dependency-loop", *ids)]


def test_a_loop_of_prerequisites(tmp_path):
    graph = bend("FEA-001")
    for n, needs in ((2, "FEA-003, FEA-004"), (3, "FEA-004"), (4, "KPI-001")):  # two ways down is no loop
        graph[f"FEA-00{n}"] = bend("FEA-001", links=[*HEALTHY["FEA-001"]["links"], f"requires → {needs}"])["FEA-001"]
    graph["EPIC-02"] = bend("EPIC-01", links=["implements → FEA-002", "depends-on → EPIC-01"])["EPIC-01"]
    assert loops(write_graph(tmp_path / "none", graph)) == []
    graph["FEA-004"]["links"][-1] = "depends-on → FEA-002"  # the two predicates mean the same here
    graph["EPIC-01"]["links"].append("depends-on → EPIC-03")
    graph["EPIC-03"] = bend("EPIC-01", links=["implements → FEA-003", "depends-on → EPIC-02"])["EPIC-01"]
    graph["TECH-001"]["links"].append("requires → TECH-001")
    root = write_graph(tmp_path / "three", graph)
    epics, features = "EPIC-01 → EPIC-03 → EPIC-02 → EPIC-01", "FEA-002 → FEA-004 → FEA-002"
    assert loops(root) == [epics, features, "FEA-003 → FEA-004 → FEA-002 → FEA-003", "TECH-001 → TECH-001"]
    assert loops(root, "EPIC-02") == [epics] and loops(root, "FEA-001") == []  # named through any member
    graph["FEA-004"]["fields"]["Status"] = "Rejected"
    assert loops(write_graph(tmp_path / "cut", graph)) == [epics, "TECH-001 → TECH-001"]


def test_table_stakes_at_p0(tmp_path):
    alone = bend("FEA-001", links=["derived-from → CFD-013"], Class="Table Stakes")
    assert found(write_graph(tmp_path / "alone", alone), "table-stakes-p0")
    metric = bend("FEA-001", Class="Table Stakes")
    assert not found(write_graph(tmp_path / "metric", metric), "table-stakes-p0")
    metric["KPI-001"]["fields"]["Status"] = "Rejected"
    assert found(write_graph(tmp_path / "dropped-metric", metric), "table-stakes-p0")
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


def enabling(user, **enabler):
    """FEA-005 says who it is for and rests on nothing. FEA-001 `requires` it, when the test says so."""
    graph = bend("FEA-001", links=[*HEALTHY["FEA-001"]["links"], *(["requires → FEA-005"] if user else [])])
    graph["FEA-001"]["fields"].update(user or {})
    graph["FEA-005"] = bend("FEA-001", links=[FOR_WHOM], **enabler)["FEA-001"]
    graph["UJ-001"]["links"].append("requires → FEA-005")
    return graph


@pytest.mark.parametrize("user,priority,rules", [
    ({"Priority": "P0"}, "P0", set()),                           # a P0 needs it: reason enough
    ({"Priority": "P0"}, "P2", set()),
    ({"Priority": "P2"}, "P1", {"expected-link"}),               # a P2 cannot make it a P1
    ({"Status": "Rejected"}, "P0", {"orphan-feature", "expected-link"}),
    ({}, "P2", {"orphan-feature"}),                              # nothing needs it
], ids=["needed", "needed-later", "needed-by-less", "needed-by-a-dropped-one", "not-needed"])
def test_a_feature_another_one_requires_is_no_orphan(tmp_path, user, priority, rules):
    root = write_graph(tmp_path, enabling(user, Priority=priority))
    assert {f.rule for f in check(root, "FEA-005") if f.severity != "info"} == rules


def test_being_required_puts_no_evidence_behind_a_feature(tmp_path):
    assert behind(write_graph(tmp_path, enabling({"Priority": "P0"}, Priority="P0")), "FEA-005") == (0, "")


def test_builder_assumes_only_stops_an_acceptance(tmp_path):
    assert not found(write_graph(tmp_path / "open", bend("CFD-013", Desire_Tier="5")), "builder-assumes")
    asked = bend("CFD-013", Status="Accepted", Desire_Tier="4 (agrees when prompted)")
    assert not found(write_graph(tmp_path / "asked", asked), "builder-assumes")


def test_feature_coverage(tmp_path):
    graph = bend("PER-001")
    graph["FEA-002"] = HEALTHY["FEA-001"]
    assert [f.id for f in found(write_graph(tmp_path / "gap", graph), "feature-coverage")] == ["FEA-002"]
    graph["UJ-002"] = bend("UJ-001", links=["requires → FEA-002"])["UJ-001"]
    assert not found(write_graph(tmp_path / "used", graph), "feature-coverage")
    graph["UJ-002"]["fields"]["Status"] = "Rejected"
    assert found(write_graph(tmp_path / "rejected-journey", graph), "feature-coverage")
    graph["FEA-002"] = bend("FEA-001", Status="Rejected")["FEA-001"]
    assert not found(write_graph(tmp_path / "rejected-feature", graph), "feature-coverage")
    none = {k: v for k, v in graph.items() if not k.startswith("UJ-")}
    assert not found(write_graph(tmp_path / "no-journey-yet", none), "feature-coverage")


def test_a_v1_journey_that_names_a_feature_covers_it(tmp_path):
    graph = bend("PER-001")
    graph["FEA-002"] = HEALTHY["FEA-001"]
    graph["UJ-101"] = {"fields": {"Steps": "opens FEA-002"}, "links": [], "sections": {}}
    assert not found(write_graph(tmp_path, graph), "feature-coverage")


def test_only_core_journeys_need_a_metric(tmp_path):
    links = ["requires → FEA-001", "designed-for → PER-001", "derived-from → CFD-013", FOR_WHOM]
    for kind in ("Onboarding", "Recovery", "Power User"):
        root = write_graph(tmp_path / kind, bend("UJ-001", links=links, Kind=kind))
        assert not [f for f in check(root, "UJ-001") if f.severity != "info"]
    dropped = write_graph(tmp_path / "dropped", bend("KPI-001", Status="Rejected"))
    assert found(dropped, "core-journey-kpi", "UJ-001")


def test_mega_journey(tmp_path):
    def journey(name, steps):
        graph = bend("UJ-001")
        graph["UJ-001"]["sections"]["Steps"] = steps
        graph["UJ-001"]["sections"]["Friction"] = "1. Not a step."
        return found(write_graph(tmp_path / name, graph), "mega-journey")

    numbered = [f"{n}. Step." for n in range(1, 16)]
    assert "15 numbered steps" in journey("fifteen", "\n".join(numbered))[0].message
    assert not journey("fourteen", "\n".join(numbered[:14]))
    assert journey("grouped", "\n".join(["#### Set up"] + numbered[:8] + ["#### Publish"] + numbered[8:]))
    assert not journey("bullets", "\n".join(["1. Step."] + ["- a note"] * 20))


def test_conflicts_between_active_records(tmp_path):
    graph = bend("BR-002", links=["informed-by → CFD-001", "conflicts-with → BR-001"])
    hits = found(write_graph(tmp_path / "open", graph), "conflict")
    assert len(hits) == 1 and hits[0].severity == "warn"
    graph["BR-001"]["fields"]["Status"] = "Superseded"
    assert not found(write_graph(tmp_path / "settled", graph), "conflict")


@pytest.mark.parametrize("link,fires", [
    ("informed-by", True), ("derived-from", True), ("supported-by", True), ("requires", True),
    ("designed-for", True), ("constrains", False), ("contradicts", False), ("supersedes", False)])
def test_a_record_that_rests_on_a_retired_one(tmp_path, link, fires):
    graph = {k: v for k, v in bend("BR-002").items() if FOR_WHOM not in v["links"]}
    graph["BR-002"]["links"].append(f"{link} → BR-040")
    graph["BR-040"] = bend("BR-001")["BR-001"]
    assert not found(write_graph(tmp_path / "in-force", graph), "rests-on-retired")
    for status in ("Rejected (misattributed)", "Superseded"):
        graph["BR-040"]["fields"]["Status"] = status
        hits = found(write_graph(tmp_path / status[:3], graph), "rests-on-retired")
        assert [(f.id, f.severity) for f in hits] == ([("BR-002", "warn")] if fires else [])
        assert not fires or hits[0].message == (
            f"rests on BR-040 ({status.split()[0].lower()}); reread it against what replaced the old record, "
            "change what no longer holds, then link the new one; if nothing replaced it, take the link out")
    graph["BR-002"]["fields"]["Status"] = "Rejected"
    assert not found(write_graph(tmp_path / "both", graph), "rests-on-retired")


def test_rests_on_retired_names_the_successor_and_answers_to_either_id(tmp_path):
    graph = bend("CFD-002", Status="Superseded")
    graph["CFD-020"] = bend("CFD-002", links=["supersedes → CFD-002", "supports → CFD-001"])["CFD-002"]
    root = write_graph(tmp_path, graph)
    hits = {f.id: f.message for f in found(root, "rests-on-retired")}
    # CFD-001 is not here: only CFD-002 itself wrote that link, and the old record keeps it.
    assert set(hits) == {"PER-001", "CFD-013", "KPI-001", "TECH-001", "CFD-018"}
    assert "rests on CFD-002 (superseded, see CFD-020)" in hits["KPI-001"]
    assert {f.id for f in found(root, "rests-on-retired", "CFD-002")} == set(hits)
    assert [f.id for f in found(root, "rests-on-retired", "KPI-001")] == ["KPI-001"]


# ----------------------------------------------------------------------------- the Target rule

SHAPED = ["CFD-013", "FEA-001", "KPI-001", "PER-001", "UJ-001"]  # one record of each type Shape writes


def test_a_superseded_target_flags_every_shape_record_that_names_it(tmp_path):
    assert {sg.TYPES[HEALTHY[i]["fields"]["Type"].lower()].name for i in SHAPED} == \
        {t.name for t in sg.TYPES.values() if t.verb == "shape"}
    graph = bend("BR-002")
    graph["BR-004"] = bend("BR-002", links=["informed-by → CFD-001", "supersedes → BR-002"])["BR-002"]
    graph["FEA-002"] = bend("FEA-001", Status="Rejected")["FEA-001"]
    assert not found(write_graph(tmp_path / "proposed", graph), "rests-on-retired")  # both still in force
    graph["BR-002"]["fields"]["Status"] = "Superseded"
    root = write_graph(tmp_path / "replaced", graph)
    hits = {f.id: f.message for f in found(root, "rests-on-retired")}
    assert sorted(hits) == SHAPED and all("BR-002 (superseded, see BR-004)" in m for m in hits.values())
    assert {f.id for f in found(root, "rests-on-retired", "BR-002")} == set(SHAPED)
    assert not found(root, "no-target-link")  # one cause, one warning: reread first, then link


@pytest.mark.parametrize("rid", SHAPED)
def test_a_shape_record_names_the_target_it_was_written_for(tmp_path, rid):
    def warned(name, graph):
        return [f.id for f in found(write_graph(tmp_path / name, graph), "no-target-link")]

    graph = bend(rid)
    graph["BR-004"] = HEALTHY["BR-002"]
    assert warned("one-of-two", graph) == []  # with several Target rules, one is enough
    graph[rid]["links"].remove(FOR_WHOM)
    graph["BR-002"]["links"].append(f"constrains → {rid}")  # the rule's own link would not flag the record
    assert warned("none", graph) == [rid]
    assert "Target rule (BR-002, BR-004)" in found(tmp_path / "none", "no-target-link", rid)[0].message
    assert not found(tmp_path / "none", "no-target-link", "BR-002")
    graph[rid]["fields"]["Status"] = "Rejected"
    assert warned("retired", graph) == []
    graph[rid]["fields"]["Status"] = "Proposed"
    graph["BR-002"]["fields"]["Status"] = "Rejected"
    graph["BR-004"] = bend("BR-002", Kind="Avoid")["BR-002"]
    assert warned("no-target-rule", graph) == []


def test_older_records_are_never_asked_for_a_target(tmp_path):
    v1 = "## FEA-101: Older feature\n\n**Type**: Feature\n**Status**: Accepted\n\n### Related IDs\n\n- BR-002\n\n"
    root = write_graph(tmp_path, bend("PER-001"))
    prd = root / "PRD.md"
    prd.write_text(prd.read_text(encoding="utf-8") + v1, encoding="utf-8")
    assert "FEA-101" in sg.load_graph(root).records and not found(root, "no-target-link")
    prd.write_text(prd.read_text(encoding="utf-8").replace("**Type**: Feature", "- **Type:** Feature"), encoding="utf-8")
    assert [f.id for f in found(root, "no-target-link")] == ["FEA-101"]
    rules_file = root / "SoT" / "SoT.BUSINESS_RULES.md"  # a v1 rule is no Target rule to the script
    rules_file.write_text(rules_file.read_text(encoding="utf-8").replace("- **Type:** Rule", "**Type**: Rule"), encoding="utf-8")
    assert not found(root, "no-target-link")


@pytest.mark.parametrize("link,orphan", [
    ("designed-for → BR-002", True), ("derived-from → BR-002", True), ("informed-by → BR-002", True),
    ("enforces → BR-002", True), ("designed-for → BR-001", True),       # who it is for, or no reason at all
    ("derived-from → BR-001", False), ("derived-from → CFD-013", False), ("designed-for → KPI-001", False)])
def test_the_target_rule_is_no_reason_for_a_feature(tmp_path, link, orphan):
    root = write_graph(tmp_path, bend("FEA-001", links=[link, FOR_WHOM], Priority="P2"))
    assert bool(found(root, "orphan-feature", "FEA-001")) is orphan
    root = write_graph(tmp_path, bend("FEA-001", links=[link, FOR_WHOM], Class="Table Stakes"))
    assert bool(found(root, "table-stakes-p0")) is (orphan or "CFD" in link)


@pytest.mark.parametrize("rid", SHAPED)
def test_the_target_link_is_no_evidence(tmp_path, rid):
    def strength(name, links):
        graph = bend("BR-002", links=["informed-by → CFD-002, CFD-003, CFD-005"])
        graph["CFD-005"] = HEALTHY["CFD-002"]
        graph[rid] = bend(rid, links=links)[rid]
        loaded = sg.load_graph(write_graph(tmp_path / name, graph))
        assert sg.evidence_behind(loaded, loaded.records["BR-002"])[0] == 3
        return sg.weigh(loaded)[rid].most

    nothing = 1 if HEALTHY[rid]["fields"]["Type"] == "Value" else 0  # a claim starts at 1/5
    assert strength("alone", [FOR_WHOM]) == nothing
    assert strength("beside", ["informed-by → CFD-002, CFD-003", FOR_WHOM]) == 2


def test_unknown_ids_and_untyped_records_do_not_pass_quietly(tmp_path):
    root = write_graph(tmp_path, bend("PER-001", drop="Type"))
    assert run("--repo", str(root), "check", "FEA-999").returncode == 1
    out = run("--repo", str(root), "check", "PER-001")
    assert out.returncode == 0 and "type checks did not run: PER-001" in out.stdout


def test_a_withdrawn_proposal_is_rejected_with_the_reason(tmp_path):
    root = write_graph(tmp_path, bend("BR-002", Status="Rejected (withdrawn)"))
    assert not found(root, "invalid-value", "BR-002")
    assert not sg.load_graph(root).records["BR-002"].active


def test_the_protocol_lists_every_type_field_and_value():
    protocol = " ".join((PLUGIN / "shared" / "graph-protocol.md").read_text(encoding="utf-8").split())
    for t in sg.TYPES.values():
        row = re.search(rf"\| `{t.name}` \({t.prefix}\)[^|]*\|[^|]*\|([^|]*)\|", protocol)
        assert row, t.name
        fields = [sg.label(k) for k in t.required + t.expected if k not in sg.SCORED]
        assert "same as Rule" in row.group(1) or [f for f in fields if f not in row.group(1)] == [], t.name
        for key, values in t.values.items():
            if key not in ("status", "priority", "desire_tier"):  # those two are written as ranges
                assert re.search(rf"`{sg.label(key)}`: {', '.join(values)}\.", protocol), (t.name, key)


def test_the_protocol_names_a_link_to_evidence_for_every_choice():
    """A Journey written from its row could once never show any evidence behind it."""
    protocol = (PLUGIN / "shared" / "graph-protocol.md").read_text(encoding="utf-8")
    for t in sg.TYPES.values():
        if t.kind in sg.CHOICES:
            links = re.search(rf"^\| `{t.name}` \({t.prefix}\).*\|([^|]*)\|$", protocol, re.M).group(1)
            assert "same as Rule" in links or any(f"`{p} →" in links for p in sg.SOURCE_LINKS), t.name


def test_the_protocols_epic_keeps_what_the_readiness_scorer_reads(tmp_path):
    protocol = (PLUGIN / "shared" / "graph-protocol.md").read_text(encoding="utf-8")
    epic = next(f for f in re.findall(r"```markdown\n(.*?)```", protocol, re.S) if "# EPIC-01" in f)
    assert epic.startswith("---\nreadiness_inputs:\n") and "depends_on_epics: []" in epic
    assert "> **State**: Planned" in epic and "## Context & IDs" in epic
    root = write_graph(tmp_path, HEALTHY)
    (root / "epics" / "EPIC-01-slug.md").write_text(epic, encoding="utf-8")
    assert [f for f in check(root, "EPIC-01") if f.severity != "info"] == []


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
    (tmp_path / "PRD.md").write_text("## FEA-001: Older feature\n", encoding="utf-8")
    graph = sg.load_graph(tmp_path)
    assert {r.status for r in graph.records.values() if r.prefix == "EPIC"} == {"testing"}
    assert ("EPIC-01", "implements", "FEA-001") in [e.key() for e in graph.edges]
    assert sg.check_graph(graph) == []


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


def test_json_and_repo_work_on_either_side_of_the_command(tmp_path):
    root = str(write_graph(tmp_path, HEALTHY))
    for command in (["orient", "--for", "build"], ["related", "CFD-001"], ["next-id", "CFD"], ["check", "CFD-001"],
                    ["delta", "--against", root]):
        before = run("--repo", root, "--json", *command)
        assert before.returncode == 0 and json.loads(before.stdout)
        flags_first = [command[0], "--json", "--repo", root, *command[1:]]
        for args in ([*command, "--json", "--repo", root], flags_first, ["--json", *command, "--repo", root],
                     ["--repo", root, *command, "--json"]):
            assert run(*args).stdout == before.stdout, args
    assert run("--repo", root, "check").stdout.startswith("Check:")  # text stays the default


# ----------------------------------------------------------------------------- orient --for


def gaps(root, verb, *extra):
    out = run("--repo", str(root), "--json", "orient", "--for", verb, "--today", TODAY, *extra)
    data = json.loads(out.stdout)["for"]
    return data, {g["gap"]: g["ids"] for g in data["gaps"] if g["ids"]}


def shown(root, verb):
    """What the person's session reads: the printed gaps, with wrapped lines joined."""
    out = run("--repo", str(root), "orient", "--for", verb, "--today", TODAY).stdout
    return re.sub(r"\s+", " ", out)


def test_orient_for_explore(tmp_path):
    graph = bend("CFD-013", Confidence="1/5 (guess)")
    assert gaps(write_graph(tmp_path, graph), "explore")[1]["claims-to-test"] == ["CFD-013", "CFD-001", "CFD-018"]


def test_explore_hears_of_a_target_nobody_has_asked(tmp_path):
    assert "target-without-claim" not in gaps(write_graph(tmp_path / "tested", HEALTHY), "explore")[1]
    graph = bend("BR-002", links=["informed-by → CFD-002, BR-001"])  # one interview and a rule are no claim
    graph["BR-001"]["links"] = []                                     # nor is a Product Type rule a target
    root = write_graph(tmp_path / "untested", graph)
    assert gaps(root, "explore")[1]["target-without-claim"] == ["BR-002"]
    text = run("--repo", str(root), "orient", "--for", "explore").stdout
    assert text.index("BR-002: Title of BR-002") < text.index("Claims with a Next Target")
    graph["BR-002"]["links"] = ["informed-by → CFD-001"]
    graph["CFD-001"]["fields"]["Status"] = "Rejected"
    assert gaps(write_graph(tmp_path / "claim-gone", graph), "explore")[1]["target-without-claim"] == ["BR-002"]
    graph["BR-002"]["fields"]["Status"] = "Rejected"
    assert "target-without-claim" not in gaps(write_graph(tmp_path / "rule-gone", graph), "explore")[1]


def test_claims_ready_to_raise_are_a_gap_and_never_a_finding(tmp_path):
    settled = write_graph(tmp_path / "settled", HEALTHY)  # every claim states what it has earned
    graph = bend("CFD-013", Confidence="1/5 (two records)")
    graph["CFD-001"]["fields"]["Confidence"] = "1/5 (two records, and a doubt)"
    graph["CFD-004"] = bend("CFD-002", links=["contradicts → CFD-001"])["CFD-002"]
    graph["CFD-018"]["fields"].update(Confidence="1/5 (dropped)", Status="Rejected")
    graph["BR-001"]["fields"]["Confidence"] = "1/5 (cautious)"  # a choice, not a claim
    root = write_graph(tmp_path / "ready", graph)
    for verb in sg.VERBS:
        assert "ready-to-raise" not in gaps(settled, verb)[1]
        assert gaps(root, verb)[1]["ready-to-raise"] == ["CFD-001", "CFD-013"]
    assert [f for f in check(root, "CFD-013") if f.severity != "info"] == []
    text = run("--repo", str(root), "orient", "--for", "decide").stdout
    assert "CFD-013: states 1/5, earned 2/5" in text and "at 3/5 or better); contradicted by CFD-004" in text


def test_orient_for_shape(tmp_path):
    assert gaps(write_graph(tmp_path / "ok", HEALTHY), "shape")[1] == {}
    graph = bend("KPI-001", drop="Kill Threshold")
    graph["CFD-014"] = bend("CFD-013", links=["derived-from → CFD-099"])["CFD-013"]
    graph["FEA-002"] = bend("FEA-001", links=["designed-for → KPI-001"])["FEA-001"]
    graph["CFD-020"] = HEALTHY["CFD-001"]
    assert gaps(write_graph(tmp_path / "gaps", graph), "shape")[1] == {
        "pain-without-value": ["CFD-020"], "value-without-feature": ["CFD-014"],
        "feature-without-journey": ["FEA-002"], "metric-without-kill-threshold": ["KPI-001"]}
    dropped = bend("FEA-001", Status="Rejected")
    assert gaps(write_graph(tmp_path / "dropped", dropped), "shape")[1] == {"value-without-feature": ["CFD-013"]}


def test_shape_hears_which_rules_are_missing(tmp_path):
    graph = bend("BR-002", Status="Rejected")  # no Target left; one Problem in the graph
    assert gaps(write_graph(tmp_path / "target", graph), "shape")[1] == {"no-target": ["CFD-001"]}
    graph["BR-001"]["fields"]["Kind"] = "Policy"
    root = write_graph(tmp_path / "both", graph)
    assert gaps(root, "shape")[1] == {"no-product-type": ["CFD-001"], "no-target": ["CFD-001"]}
    text = run("--repo", str(root), "orient", "--for", "shape").stdout
    assert "No Target rule from Decide yet to shape these by: CFD-001" in text


def test_shape_hears_of_a_missing_metric_before_features(tmp_path):
    graph = bend("KPI-001", Status="Rejected")
    graph["CFD-014"] = bend("CFD-013", links=["derived-from → CFD-099"])["CFD-013"]
    root = write_graph(tmp_path / "gone", graph)
    assert list(gaps(root, "shape")[1].items()) == [
        ("no-metric", ["CFD-013", "CFD-014", "FEA-001"]), ("value-without-feature", ["CFD-014"])]
    assert "No Metric yet to judge these by: CFD-013, CFD-014, FEA-001" in \
        run("--repo", str(root), "orient", "--for", "shape").stdout
    nothing_shaped = {k: v for k, v in HEALTHY.items() if k not in ("CFD-013", "FEA-001", "KPI-001", "UJ-001")}
    assert "no-metric" not in gaps(write_graph(tmp_path / "early", nothing_shaped), "shape")[1]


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
    graph["FEA-005"] = bend("FEA-001", Priority="P1")["FEA-001"]
    assert gaps(write_graph(tmp_path, graph), "build")[1] == {
        "open-epic": ["EPIC-01"], "spec-not-accepted": ["FEA-001", "UJ-001"],
        "feature-without-epic": ["FEA-002", "FEA-004", "FEA-005"], "spec-without-test": ["UJ-001"]}
    graph["UJ-001"]["fields"]["Status"] = "Rejected"  # nothing left to test
    assert "spec-without-test" not in gaps(write_graph(tmp_path / "dropped", graph), "build")[1]


def test_specs_in_an_open_epic_that_wait_for_a_yes(tmp_path):
    def waiting(name, state="Planned"):
        graph = bend("EPIC-01", links=["implements → FEA-001, FEA-002, FEA-003, FEA-101, UJ-001"], State=state)
        graph["FEA-002"] = bend("FEA-001", links=["informed-by → CFD-002"])["FEA-001"]
        graph["FEA-003"] = bend("FEA-001", Status="Rejected")["FEA-001"]
        graph["FEA-101"] = {"fields": {"Status": "Proposed"}, "links": [], "sections": {}}  # no Type line
        graph["UJ-001"]["fields"]["Status"] = "Accepted"
        root = write_graph(tmp_path / name, graph)
        return gaps(root, "build")[1].get("spec-not-accepted"), run("--repo", str(root), "orient", "--for", "build").stdout

    ids, text = waiting("open")
    assert ids == ["FEA-002", "FEA-001"] and "FEA-002: Proposed, evidence behind it 1/5 (CFD-002)" in text  # least behind it first
    assert waiting("done", "Complete")[0] is None


STEPS = "- **Last Action:** Wrote it\n- **Next Steps:**{}\n- **Context:** Both sticks work"


@pytest.mark.parametrize("session,step", [
    (STEPS.format(" Ask the founder"), "Ask the founder"),
    (STEPS.format(" 1. Ask the founder"), "Ask the founder"),
    (STEPS.format("\n  1. Read what the sticks sent\n     while the wifi was slow\n  2. Retry"),
     "Read what the sticks sent while the wifi was slow"),
    (STEPS.format("\n\n1. [x] Read it\n2. [ ] Retry"), "Retry"),
    (STEPS.format("\n  - **Retry:** ask again\n  - Test"), "**Retry:** ask again"),
    (STEPS.format(""), "No Next Steps written"),
    ("- **Next:** Write TEST-001", "Write TEST-001"),
    ("### Next Steps\n\n- Write TEST-001\n- Run it", "Write TEST-001"),
    ("Going well.", "No Next Steps written"),
], ids=["inline", "inline-number", "numbered-list", "ticked", "bold-item", "empty", "short-name", "heading", "prose"])
def test_an_open_epic_says_what_comes_next(tmp_path, session, step):
    graph = bend("EPIC-01")
    graph["EPIC-01"]["sections"]["Session State"] = session
    text = run("--repo", str(write_graph(tmp_path, graph)), "orient", "--for", "build").stdout
    line = next(x.strip() for x in text.splitlines() if x.strip().startswith("EPIC-01: In Progress. "))
    assert line == f"EPIC-01: In Progress. {'' if step.startswith('No ') else 'Next: '}{step}"


def test_open_epics_come_before_planned_ones_and_complete_ones_are_gone(tmp_path):
    graph = bend("EPIC-01", State="Planned")
    for rid, state in (("EPIC-02", "Complete"), ("EPIC-03", "Testing"), ("EPIC-04", "In Progress"), ("EPIC-05", "In Progress")):
        graph[rid] = bend("EPIC-01", State=state)["EPIC-01"]
    root = write_graph(tmp_path, graph)
    assert gaps(root, "build")[1]["open-epic"] == ["EPIC-04", "EPIC-05", "EPIC-03", "EPIC-01"]
    assert not [f for f in check(root) if "In Progress" in f.message]  # two at once is never a finding


def test_only_rules_code_enforces_need_a_test(tmp_path):
    graph = bend("EPIC-01", links=["implements → FEA-001, UJ-001, BR-001, BR-002, BR-003, TECH-001, API-001"])
    graph["BR-003"] = bend("BR-001", Kind="Policy")["BR-001"]
    graph["API-001"] = {"fields": {"Status": "Active"}, "links": [], "sections": {}}
    assert gaps(write_graph(tmp_path, graph), "build")[1]["spec-without-test"] == ["API-001", "BR-003"]


def test_orient_for_learn(tmp_path):
    graph = bend("CFD-016", drop="Disposition")
    graph["KPI-002"] = HEALTHY["KPI-001"]
    graph["EPIC-02"] = bend("EPIC-01", State="Complete")["EPIC-01"]
    assert gaps(write_graph(tmp_path, graph), "learn")[1] == {
        "metric-without-reading": ["KPI-001", "KPI-002"],  # its one Reading says Too early
        "feedback-without-disposition": ["CFD-016"],
        "epic-without-lesson": ["EPIC-02"]}


@pytest.mark.parametrize("said,open_", [
    ("Explore", True), ("Shape", True), ("Decide", True), ("Build (is it a defect?)", True),
    ("Watch", False), ("Won’t Fix (her word)", False), ("Closed (told him)", False)])
def test_learn_hears_of_feedback_that_waits(tmp_path, said, open_):
    root = write_graph(tmp_path, bend("CFD-016", Disposition=said))
    assert gaps(root, "learn")[1].get("feedback-open", []) == (["CFD-016"] if open_ else [])
    assert not open_ or f"CFD-016: {said}" in run("--repo", str(root), "orient", "--for", "learn").stdout


@pytest.mark.parametrize("line,window,reading,due", [
    ("below 3 by 2027-03-01", "30 days", {}, "2027-03-01"),
    ("below 3 by 2027-03-01", "30 days", {"Source": "Log, 2027-02-20"}, "2027-03-01"),  # read too early
    ("below 3 by 2027-03-01", "30 days", {"Source": "Log, 2027-02-20", "Decided By": "Founder, 2027-03-05"}, "2027-03-01"),
    ("below 3 by 2027-03-01", "30 days", {"Source": "Log, 2027-03-01", "Against Target": "Short"}, None),
    ("below 3 by 2027-03-01", "30 days", {"Source": "Log, 2027-03-01"}, "2027-03-01"),  # it says Too early
    ("below 3 by 2027-03-01", "30 days",
     {"Source": "Log", "Window": "2027-02-01 to 2027-03-01", "Against Target": "Met"}, None),
    ("below 3 by 2027-03-01", "30 days", {"Source": "Log, 2027-03-02", "Status": "Rejected"}, "2027-03-01"),
    ("above 30", "2027-02-01 to 2027-03-02", {}, "2027-03-02"),
    ("above 30", "2027-02-01 to 2027-06-30", {}, None),   # the day a window opens is no deadline
    ("above 30, was 40 until 2026-12-01", "30 days", {}, None),  # older than the metric itself
    ("below 3 by 2027-04-01", "30 days", {}, None),       # today still counts
    ("above 30", "First 30 days", {}, None)])
def test_learn_hears_of_a_metric_whose_date_has_passed(tmp_path, line, window, reading, due):
    graph = bend("KPI-001", Kill_Threshold=line, Window=window)
    graph["CFD-015"]["fields"].update(reading)
    root = write_graph(tmp_path, graph)
    assert gaps(root, "learn")[1].get("reading-due", []) == (["KPI-001"] if due else [])
    text = run("--repo", str(root), "orient", "--for", "learn", "--today", TODAY).stdout
    assert (f"KPI-001: was due {due}. Kill Threshold: {line}" in text) is bool(due)


@pytest.mark.parametrize("verified,stale", [
    ("2027-01-01, EPIC-01 review", False), ("2026-12-31", True), ("last week", True),
    ("Not yet. Learned 2027-01-19", False), ("Not yet. Learned 2026-12-01, at the EPIC-01 review", True),
    ("2026-06-01, then 2027-03-01 on EPIC-02", False)])
def test_learn_hears_of_a_lesson_nobody_has_seen_hold(tmp_path, verified, stale):
    root = write_graph(tmp_path, bend("LL-001", Verified=verified))
    assert gaps(root, "learn")[1].get("stale-lessons", []) == (["LL-001"] if stale else [])
    assert "stale-lessons" not in gaps(root, "learn", "--stale-days", "9999")[1] or verified == "last week"


def test_shape_counts_an_opportunity_as_a_pain(tmp_path):
    graph = bend("CFD-018", links=["supported-by → CFD-016", "designed-for → KPI-001"], Confidence="1/5 (one owner)")
    root = write_graph(tmp_path / "waiting", graph)
    assert gaps(root, "shape")[1] == {"pain-without-value": ["CFD-018"]}
    assert "Problems, patterns and opportunities no Value answers: CFD-018" in \
        run("--repo", str(root), "orient", "--for", "shape").stdout
    graph["CFD-013"]["links"].append("derived-from → CFD-018")
    assert gaps(write_graph(tmp_path / "answered", graph), "shape")[1] == {}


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
    assert data["evidence_behind_changes"] == [{"id": "KPI-001", "before": 2, "after": 0}]


def test_delta_since_reads_the_same_files_as_the_working_tree(tmp_path):
    if not shutil.which("git"):
        pytest.skip("git not installed")
    root = write_graph(tmp_path, HEALTHY)
    write_graph(root / "examples" / "other", HEALTHY)  # a nested project is not this graph
    for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "before"]):
        git(root, *args)
    data = json.loads(run("--repo", str(root), "--json", "delta", "--since", "HEAD").stdout)
    assert not any(data[k] for k in ("added", "removed", "changed", "edges_added", "edges_removed"))


def test_a_lesson_may_point_at_a_choice_that_was_replaced(tmp_path):
    graph = bend("LL-001")
    graph["LL-001"]["links"].append("derived-from → BR-040")
    graph["BR-040"] = bend("BR-001")["BR-001"]
    graph["BR-040"]["fields"]["Status"] = "Superseded"
    assert not found(write_graph(tmp_path, graph), "rests-on-retired")


# ----------------------------------------------------------------------------- what a session hands to the next one


def test_a_hit_supports_nothing_and_leaves_its_claim_contested(tmp_path):
    hit = bend("CFD-015", links=["monitors → KPI-001", "supports → CFD-013"], Against_Target="Kill threshold hit")
    graph = sg.load_graph(write_graph(tmp_path / "hit", hit))
    assert "CFD-015" not in dict((r.id, n) for r, n in sg.weigh(graph)["CFD-013"].counted)
    fine = sg.load_graph(write_graph(tmp_path / "fine", bend("CFD-015", links=hit["CFD-015"]["links"])))
    assert "CFD-015" in dict((r.id, n) for r, n in sg.weigh(fine)["CFD-013"].counted)


def contested(against, strong):
    """A Value stated at 1/5 with this many strong records for it and this many against it."""
    graph = dict(HEALTHY, **{"CFD-013": bend("CFD-013", Confidence="1/5", links=["designed-for → BR-001"])["CFD-013"]})
    del graph["CFD-015"]
    for says, first, many in (("supports", 101, strong), ("contradicts", 201, against)):
        for n in range(first, first + many):
            graph[f"CFD-{n}"] = bend("CFD-016", links=[f"{says} → CFD-013"], Confidence="3/5")["CFD-016"]
    return graph


@pytest.mark.parametrize("against,ready", [(0, True), (1, True), (2, True), (3, False), (4, False)])
def test_nobody_is_told_to_raise_a_claim_in_doubt(tmp_path, against, ready):
    open_ = gaps(write_graph(tmp_path, contested(against, 3)), "explore")[1]
    assert ("CFD-013" in open_.get("ready-to-raise", [])) is ready


def test_a_rival_found_in_an_interview_is_the_same_voice(tmp_path):
    def most(source):
        graph = dict(HEALTHY, **{"CFD-030": bend("CFD-030", links=["supports → CFD-018"], Type="Competitor", Source=source,
                                                 Category="Workaround", Confidence="3/5", Evidence_Tier="2")["CFD-030"]})
        graph["BR-001"] = bend("BR-001", links=["informed-by → CFD-002, CFD-030"])["BR-001"]
        return sg.weigh(sg.load_graph(write_graph(tmp_path / source[:4], graph)))["BR-001"].most
    assert most("Rival's price page, 2026-12-10") == 2 and most("CFD-002, 2026-12-10") == 1


def test_delta_shows_the_words_that_changed(tmp_path):
    long = "The owner of a small café with six screens at two sites told us on the phone that every price change takes "
    roots = [write_graph(tmp_path / n, bend("CFD-002", Goal=long + n)) for n in ("ninety minutes", "forty minutes")]
    out = run("--repo", str(roots[1]), "delta", "--against", str(roots[0])).stdout
    assert "ninety minutes" in out and "forty minutes" in out


def test_delta_says_what_speaks_against_a_rise(tmp_path):
    before = write_graph(tmp_path / "before", contested(2, 1))
    after = write_graph(tmp_path / "after", contested(2, 3))
    assert "earned confidence 1/5 → 3/5, with 2 record(s) against it" in run(
        "--repo", str(after), "delta", "--against", str(before)).stdout
    calm = write_graph(tmp_path / "calm", contested(0, 3))
    out = run("--repo", str(calm), "delta", "--against", str(write_graph(tmp_path / "one", contested(0, 1)))).stdout
    assert "earned confidence" in out and "against it" not in out


@pytest.mark.parametrize("said,verb", [("Explore", "explore"), ("Shape (after the pilot)", "shape"),
                                       ("Decide", "decide"), ("Build (is it a defect?)", "build")])
def test_each_verb_hears_what_users_said_for_it(tmp_path, said, verb):
    graph = dict(bend("CFD-016", Disposition=said), **{
        "CFD-017": bend("CFD-016", Disposition=said, Severity="Critical, lost work")["CFD-016"]})
    open_ = gaps(write_graph(tmp_path / "open", graph), verb)[1]
    assert open_["feedback-for-you"] == ["CFD-017", "CFD-016"]  # the harm first
    assert next(iter(open_)) == "feedback-for-you" and "Critical, lost work" in shown(tmp_path / "open", verb)
    assert all("feedback-for-you" not in gaps(tmp_path / "open", v)[1] for v in sg.VERBS if v != verb)
    for rid in ("CFD-016", "CFD-017"):
        graph[f"TEST-0{rid[-2:]}"] = bend("TEST-001", links=["verifies → FEA-001", f"informed-by → {rid}"],
                                          Result=PASSED)["TEST-001"]
    fixed = write_graph(tmp_path / "fixed", graph)  # its epic is still open, so nobody has the new version
    assert "feedback-for-you" not in gaps(fixed, verb)[1]
    assert "TEST-016 is Passing, but EPIC-01 is not Complete: not fixed for them yet" in shown(fixed, "learn")
    graph["EPIC-01"]["fields"]["State"] = "Complete"
    said = "Fixed, TEST-016 is Passing: tell them once they have the new version, then close it"
    assert said in shown(write_graph(tmp_path / "out", graph), "learn")
    graph["TEST-016"]["fields"]["Result"] = "Passing, 2026-01-19"  # it ran long before they told us
    assert "TEST-016 is Passing" not in shown(write_graph(tmp_path / "before", graph), "learn")


def test_ideas_parked_while_building_reach_shape(tmp_path):
    graph = bend("EPIC-01")
    graph["EPIC-01"]["sections"]["Out of Scope"] = (
        "- Dayparts, asked for by the owner on 2027-01-12\n  (for Shape)\n- [ ] Undo, for shape: CFD-016\n- Logins")
    assert gaps(write_graph(tmp_path, graph), "shape")[1]["parked-ideas"] == ["EPIC-01"]
    text = shown(tmp_path, "shape")
    assert "EPIC-01: Dayparts, asked for by the owner on 2027-01-12 (for Shape) / [ ] Undo, for shape: CFD-016" in text and "Logins" not in text
    assert "parked-ideas" not in gaps(tmp_path, "build")[1]


def test_accepted_lessons_are_shown_before_the_work(tmp_path):
    root = write_graph(tmp_path / "yes", bend("LL-001", Status="Accepted", Rule="Test on the real screen first"))
    for verb in sg.VERBS:
        told = verb in ("explore", "shape", "decide", "build")
        assert ("lessons" in gaps(root, verb)[1]) is told
        assert ("LL-001: Test on the real screen first" in shown(root, verb)) is told
    assert "lessons" not in gaps(write_graph(tmp_path / "no", bend("LL-001", Status="Proposed")), "build")[1]


def test_build_sees_the_rules_that_limit_an_epic(tmp_path):
    held = {"BR-005": bend("BR-001", Kind="Policy", Status="Accepted", Decided_By='Founder, 2027-01-02: "Yes"',
                           links=["constrains → FEA-001", "informed-by → CFD-016"])["BR-001"]}
    root = write_graph(tmp_path / "held", {**HEALTHY, **held})
    assert gaps(root, "build")[1]["held-back"] == ["EPIC-01"] and "EPIC-01: BR-005 (" in shown(root, "build")
    held["BR-005"]["fields"]["Status"] = "Proposed"
    assert "held-back" not in gaps(write_graph(tmp_path / "proposed", {**HEALTHY, **held}), "build")[1]
    held["BR-005"]["fields"].update(Status="Accepted", Kind="Target")  # who it is for limits every epic
    assert "held-back" not in gaps(write_graph(tmp_path / "target", {**HEALTHY, **held}), "build")[1]


# ----------------------------------------------------------------------------- finished, dropped and broken work


def test_a_complete_epic_without_the_persons_word(tmp_path):
    assert not found(write_graph(tmp_path / "said", finished()), "unsigned-complete")
    graph = finished()
    del graph["EPIC-01"]["fields"]["Completed"]
    assert [f.severity for f in found(write_graph(tmp_path / "unsaid", graph), "unsigned-complete")] == ["warn"]


def test_a_complete_epic_names_the_specs_no_test_checks(tmp_path):
    graph = finished(TEST_001=PASSED, TEST_002=PASSED)
    graph["FEA-005"], graph["BR-006"] = HEALTHY["FEA-001"], bend("BR-001", Kind="Focus")["BR-001"]
    graph["EPIC-01"]["links"] = ["implements → FEA-001, UJ-001, FEA-005, TECH-001, BR-006"]
    hits = found(write_graph(tmp_path / "bare", graph), "complete-untested")
    assert [f.severity for f in hits] == ["warn"] and "no test checks FEA-005; write one" in hits[0].message
    graph["TEST-002"]["fields"]["Result"] = "Not run"
    hits = found(write_graph(tmp_path / "both", graph), "complete-untested")
    assert "TEST-002 never ran, and no test checks FEA-005; run it, write what is missing" in hits[0].message


@pytest.mark.parametrize("state,before,early", [
    ("In Progress", "Testing", True), ("Testing", "Planned", True), ("Planned", "Planned", False),
    ("In Progress", "Complete", False), ("Complete", "In Progress", False), ("In Progress", "Rejected", False)])
def test_an_epic_that_starts_before_the_one_it_needs(tmp_path, state, before, early):
    graph = bend("EPIC-01", State=before)
    graph["EPIC-02"] = bend("EPIC-01", State=state, links=["implements → UJ-001", "depends-on → EPIC-01"])["EPIC-01"]
    root = write_graph(tmp_path, graph)
    assert bool(found(root, "early-start", "EPIC-02")) is early
    waits = [f.message for f in found(root, "rests-on-retired", "EPIC-02")]  # or nobody would hear that it was dropped
    assert (waits and waits[0].startswith("waits for EPIC-01 (rejected); reread it")) if before == "Rejected" else not waits


def test_a_dropped_epic_needs_a_word_and_nothing_else(tmp_path):
    graph = bend("EPIC-01", State="Rejected (we will not sell to chains)", links=[])
    graph["FEA-001"]["fields"]["Status"] = "Accepted"
    root = write_graph(tmp_path / "unsigned", graph)
    assert [f.rule for f in check(root, "EPIC-01") if f.severity != "info"] == ["unsigned-rejection"]
    open_ = gaps(root, "build")[1]
    assert "open-epic" not in open_ and "FEA-001" in open_["feature-without-epic"]
    graph["EPIC-01"]["fields"]["Decided By"] = 'Founder, 2027-01-20: "Drop it."'
    assert not [f for f in check(write_graph(tmp_path / "signed", graph), "EPIC-01") if f.severity != "info"]
    graph["EPIC-01"]["links"], graph["UJ-001"]["fields"]["Status"] = ["implements → UJ-001"], "Rejected"
    assert not found(write_graph(tmp_path / "moot", graph), "still-active", "EPIC-01")


def test_a_users_fault_stays_open_until_a_test_shows_it(tmp_path):
    graph = finished(TEST_001=PASSED, TEST_002=PASSED)
    graph["CFD-016"]["fields"]["Disposition"] = "Build"
    graph["FEA-001"]["links"] = HEALTHY["FEA-001"]["links"] + ["informed-by → CFD-016"]
    hits = found(write_graph(tmp_path / "open", graph), "open-fault")
    assert [(f.id, f.severity) for f in hits] == [("CFD-016", "warn")] and "says FEA-001 broke" in hits[0].message
    for name, bent in {"watched": ("CFD-016", "Disposition", "Watch"), "building": ("EPIC-01", "State", "Testing")}.items():
        other = {k: {**v, "fields": dict(v["fields"])} for k, v in graph.items()}
        other[bent[0]]["fields"][bent[1]] = bent[2]
        assert not found(write_graph(tmp_path / name, other), "open-fault")
    for result, open_ in (("Not run", True), ("Failing, 2027-01-19", False), (PASSED, False), ("Passing, 2026-01-19", True)):
        graph["TEST-016"] = bend("TEST-001", links=["verifies → FEA-001", "informed-by → CFD-016"], Result=result)["TEST-001"]
        assert bool(found(write_graph(tmp_path / re.sub(r"\W", "", result), graph), "open-fault")) is open_


def test_harm_does_not_wait_for_a_link_and_comes_first(tmp_path):
    graph = finished(TEST_001=PASSED, TEST_002=PASSED)
    graph["FEA-001"]["links"] = HEALTHY["FEA-001"]["links"] + ["informed-by → CFD-016"]
    for rid, severity in (("CFD-016", "Low"), ("CFD-017", "Medium"), ("CFD-019", "Critical (a burn)")):
        graph[rid] = bend("CFD-016", links=["contradicts → CFD-018"], Disposition="Build", Severity=severity)["CFD-016"]
    root = write_graph(tmp_path, graph)
    hits = found(root, "open-fault")  # the Medium one names nothing that broke, so nobody can say it is a fault
    assert {f.id for f in hits} == {"CFD-016", "CFD-019"}
    assert "a user says something we built broke" in {f.id: f.message for f in hits}["CFD-019"]
    assert list(sg.open_faults(sg.load_graph(root))) == ["CFD-019", "CFD-016"]
    for verb, gap in (("build", "feedback-for-you"), ("learn", "feedback-open")):
        assert gaps(root, verb)[1][gap] == ["CFD-019", "CFD-017", "CFD-016"]
    graph["EPIC-01"]["fields"]["State"] = "Testing"
    assert not found(write_graph(tmp_path / "building", graph), "open-fault")


@pytest.mark.parametrize("status,links,open_", [
    ("Accepted", [], True), ("Proposed", [], False), ("Accepted", ["implements → FEA-001, UJ-001"], False)])
def test_an_accepted_journey_nobody_builds(tmp_path, status, links, open_):
    graph = bend("UJ-001", Status=status, Decided_By='Founder, 2027-01-02: "Yes"')
    graph["EPIC-01"]["links"] = links or ["implements → FEA-001"]
    assert (gaps(write_graph(tmp_path, graph), "build")[1].get("journey-without-epic") == ["UJ-001"]) is open_


def test_a_lesson_that_never_held_is_not_called_old_news(tmp_path):
    root = write_graph(tmp_path, bend("LL-001", Verified="Not yet. Learned 2026-12-01, at the EPIC-01 review"))
    assert "LL-001: not yet seen to hold, learned 2026-12-01" in shown(root, "learn")
    assert "LL-001: last seen to hold 2026-11-30" in shown(
        write_graph(tmp_path / "held", bend("LL-001", Verified="2026-11-30, the second café")), "learn")


# ----------------------------------------------------------------------------- where to start


def test_an_empty_start_says_where_to_go(tmp_path):
    bare = write_graph(tmp_path / "bare", {k: HEALTHY[k] for k in ("CFD-001", "CFD-002")})
    assert "nothing to build from: take it to Shape" in shown(bare, "build")
    assert "called good or bad: take it to Shape" in shown(bare, "learn")
    (tmp_path / "empty").mkdir()
    said = "If people already use the product, log what they say first."
    assert said in run("--repo", str(tmp_path / "empty"), "orient", "--for", "learn").stdout
    assert said not in run("--repo", str(tmp_path / "empty"), "orient", "--for", "explore").stdout


def test_build_lists_an_older_epic_and_owns_up_to_what_it_did_not_read(tmp_path):
    (tmp_path / "epics").mkdir()
    (tmp_path / "epics" / "EPIC-07-billing.md").write_text(V1_DONE.replace("`Complete`", "In Progress"), encoding="utf-8")
    assert gaps(tmp_path, "build")[1]["open-epic"] == ["EPIC-07"]
    assert "Not looked at: 1 record(s) with no Type" in shown(tmp_path, "build")
    assert "Not looked at" not in shown(write_graph(tmp_path / "typed", HEALTHY), "build")


def test_learn_leads_with_a_hit_nobody_answered(tmp_path):
    open_ = gaps(write_graph(tmp_path, bend("CFD-015", Against_Target="Kill threshold hit")), "learn")[1]
    assert next(iter(open_)) == "kill-threshold-hit" and open_["kill-threshold-hit"] == ["CFD-015"]


# ----------------------------------------------------------------------------- rules nothing else holds in place


def test_a_reading_about_a_feature_is_not_evidence_behind_it(tmp_path):
    good = {**HEALTHY, "CFD-020": bend("CFD-015", links=["monitors → KPI-001", "informs → FEA-001"])["CFD-015"],
            "CFD-021": bend("CFD-015", links=["monitors → KPI-001", "informs → FEA-001"])["CFD-015"],
            "FEA-001": {**HEALTHY["FEA-001"], "links": []}}
    assert sg.weigh(sg.load_graph(write_graph(tmp_path, good)))["FEA-001"].most == 0


def test_an_undated_result_is_named_only_with_its_test(tmp_path):
    root = write_graph(tmp_path, bend("TEST-001", Result="Passing"))
    assert found(root, "undated-result") and not found(root, "undated-result", "CFD-001")


def test_a_date_older_than_the_metric_is_history(tmp_path):
    graph = bend("KPI-001", Kill_Threshold="above 30, was 40 until 2026-12-01", Window="30 days")
    graph["CFD-015"]["fields"]["Status"] = "Rejected"  # or that Reading settles the old date
    assert "reading-due" not in gaps(write_graph(tmp_path, graph), "learn")[1]


def test_a_rejected_lesson_taught_nothing(tmp_path):
    graph = bend("EPIC-01", State="Complete")
    graph["LL-001"] = bend("LL-001", links=["derived-from → EPIC-01"], Status="Rejected")["LL-001"]
    assert gaps(write_graph(tmp_path, graph), "learn")[1]["epic-without-lesson"] == ["EPIC-01"]
