"""What Learn's playbooks promise, checked on the story they tell.

The four playbooks each show part of one fictional project. Here their records are put on the
project as the evals seed it: the pilot is running and the first epic is done. Then they are broken
one line at a time. The shared tests cover the checks themselves; these prove that the lessons Learn
calls enforced really are, by their number in the source harvest (FL feedback loop, MR metric
readings, CD continuous discovery, HV harvest, FD front door).

@verifies P6-016 (prototype: Learn verb, its worked examples, numbers and eval graders)
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Iterable, Tuple

import pytest

from graph_helpers import AFTER, PLUGIN, sg
from test_playbook_examples import add_record, records_in

LEARN = PLUGIN / "skills" / "learn" / "playbooks"
FRONT = LEARN.parent / "SKILL.md"
PLAYBOOKS = sorted(LEARN.glob("*.md"))
EVALS = sorted((PLUGIN / "evals").glob("learn-*"))
SEED = PLUGIN / "evals" / "learn-support-message" / "seed"
TODAY = sg.date(2027, 2, 28)  # two days after the last record of the story


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def flat(text: str) -> str:
    """The text on one line, so a line break in the source does not hide a sentence."""
    return " ".join(text.split())


def play(name: str) -> str:
    return flat(read(LEARN / f"{name}.md"))


def records(paths: Iterable[Path]) -> Dict[str, str]:
    """Every record in these files: from worked examples in a playbook, from the whole of a seed."""
    out: Dict[str, str] = {}
    for path in paths:
        text = read(path)
        out.update(records_in(text if path.parent == LEARN else f"````markdown\n{text}\n````\n"))
    return out


TOLD = records(PLAYBOOKS)
SEEDED = records(sorted(SEED.glob("*.md")))
LOUD = records([PLUGIN / "evals" / "learn-one-loud-customer" / "messages.md"])
STORY = {**SEEDED, **TOLD}
HIT = re.sub(r"supports → CFD-012", "contradicts → CFD-012", TOLD["CFD-019"])
HIT = HIT.replace("Target:** Short", "Target:** Kill threshold hit").replace("4 of 10", "2 of 10").replace("4 paid", "2 paid")
CHOICE = """## TECH-009 | Offer the next pilot to cafés only

- **Type:** Decision
- **Status:** {status}
- **Source:** Decide session, 2027-02-02
- **Kind:** Build
- **Reversibility:** Easy
- **Review Trigger:** 2027-04-01

### Statement

Made up for this test.

### Options

- Stop, or go on.

### Relationships

- `informed-by → CFD-019`
"""


def lay(tmp_path: Path, story: Dict[str, str]) -> Path:
    project = tmp_path / "signage"
    shutil.copytree(AFTER, project)
    for rid, text in story.items():
        add_record(project, rid, text)
    return project


def findings(tmp_path: Path, story: Dict[str, str]):
    """The graph, and what `check` says on these records and on the claim the pilot tests."""
    graph = sg.load_graph(lay(tmp_path, story))
    return graph, [f for f in sg.check_graph(graph, set(story) | {"CFD-012"}) if f.severity != "info"]


def gaps(graph, verb: str = "learn", today=TODAY) -> Dict[str, list]:
    return {g.gap: g.ids for g in sg.find_gaps(graph, verb, today, 90) if g.ids}


def edit(story: Dict[str, str], edits: Dict[str, Tuple[str, str]]) -> Dict[str, str]:
    out = dict(story)
    for target, (pattern, new) in edits.items():
        out[target], hits = re.subn(pattern, new, out[target])
        assert hits, f"{target}: the edit no longer matches the playbook"
    return out


# ------------------------------------------------------------------------------- the story


def test_the_worked_examples_make_one_graph_with_two_honest_warnings(tmp_path):
    assert set(TOLD) == {"CFD-015", "CFD-016", "CFD-017", "CFD-018", "CFD-019", "LL-001"}
    graph, found = findings(tmp_path, STORY)
    # Ruling 112: Build has no test for the gym's fault yet. Ruling 96: no metric fits the need yet, and nobody pads a link.
    assert [(f.id, f.rule) for f in found] == [("CFD-016", "open-fault"), ("CFD-018", "expected-link")]
    assert "`check` warns `open-fault` on CFD-016 until Build has a test that shows it." in play("feedback-loop")
    # Ruling 119: KPI-001 has only an early Reading, so its final number is still asked for.
    assert gaps(graph) == {"metric-without-reading": ["KPI-001"], "feedback-open": ["CFD-016", "CFD-017"],
                           "ready-to-raise": ["CFD-012", "CFD-013"]}
    earned = {rid: sg.earned(graph, graph.records[rid])[0] for rid in ("CFD-012", "CFD-013", "CFD-018")}
    assert earned == {"CFD-012": 3, "CFD-013": 3, "CFD-018": 1}  # as metric-readings and CFD-018 say
    assert "Both claims have now earned 3/5" in play("metric-readings")


def test_before_learn_writes_the_graph_asks_for_what_the_front_door_looks_at_first(tmp_path):
    story = {rid: text for rid, text in SEEDED.items() if rid not in TOLD}
    open_now = gaps(findings(tmp_path, story)[0])
    assert open_now["reading-due"] == ["KPI-002"]
    assert open_now["metric-without-reading"] == ["KPI-001", "KPI-002"]
    assert open_now["epic-without-lesson"] == ["EPIC-01"]


def test_the_eval_seeds_tell_the_same_story_as_the_playbooks():
    shared = set(SEEDED) & set(TOLD)
    assert shared == {"CFD-016", "CFD-019"}
    assert [rid for rid in sorted(shared) if SEEDED[rid] != TOLD[rid]] == []
    # The same café owner, before anyone wrote the need down: only the link differs.
    assert LOUD["CFD-017"].split("### Rel")[0] == TOLD["CFD-017"].split("### Rel")[0]


# (harvest number, rule that must fire, record it names, {record: (regex to replace, replacement)})
BROKEN = [
    ("FL-5", "expected-field", "CFD-016", {"CFD-016": (r"- \*\*Disposition.*\n", "")}),
    ("FL-5", "invalid-value", "CFD-016", {"CFD-016": (r"(Disposition:\*\*) Build", r"\1 Implement")}),
    ("FL-11", "expected-field", "CFD-016", {"CFD-016": (r"- \*\*Channel.*\n", "")}),
    ("FL-11", "invalid-value", "CFD-016", {"CFD-016": (r"(Channel:\*\*) Direct", r"\1 WhatsApp")}),
    ("MR-2", "expected-field", "CFD-019", {"CFD-019": (r"- \*\*Against Target.*\n", "")}),
    ("MR-2", "invalid-value", "CFD-019", {"CFD-019": (r"(Against Target:\*\*) Short", r"\1 On track")}),
    ("MR-3", "kill-threshold-hit", "CFD-019", {"CFD-019": ("Short", "Kill threshold hit")}),
    ("MR-24", "expected-field", "CFD-015", {"CFD-015": (r"- \*\*Value:.*\n", "")}),
    ("MR-24", "expected-field", "CFD-015", {"CFD-015": (r"- \*\*Window:.*\n", "")}),
    ("MR-24", "reading-without-metric", "CFD-015", {"CFD-015": (r"- `monitors.*\n", "")}),
    ("CD-9", "over-claimed", "CFD-018", {"CFD-018": ("1/5", "3/5")}),
    ("HV-14", "missing-field", "LL-001", {"LL-001": (r"- \*\*Rule:.*\n", "")}),
    ("HV-14", "missing-field", "LL-001", {"LL-001": (r"- \*\*Why:.*\n", "")}),
    ("HV-14", "expected-field", "LL-001", {"LL-001": (r"- \*\*How To Apply:.*\n", "")}),
    ("HV-14", "expected-field", "LL-001", {"LL-001": (r"- \*\*Verified:.*\n", "")}),
    ("FD-9", "over-claimed", "CFD-013", {"CFD-013": ("2/5", "4/5")}),
    ("P4", "next-target", "CFD-017", {"CFD-017": (r"- \*\*Next Target:.*\n", "")}),
]


@pytest.mark.parametrize("number,rule,rid,edits", BROKEN,
                         ids=[f"{n}-{r}-{i}" for i, (n, r, _, _) in enumerate(BROKEN)])
def test_breaking_one_lesson_is_caught(tmp_path, number, rule, rid, edits):
    assert (rid, rule) in {(f.id, f.rule) for f in findings(tmp_path, edit(STORY, edits))[1]}


def test_a_metric_that_fits_clears_the_honest_warning(tmp_path):
    story = edit(STORY, {"CFD-018": ("`supported-by → CFD-017`", "`supported-by → CFD-017`\n- `designed-for → KPI-001`")})
    assert [(f.id, f.rule) for f in findings(tmp_path, story)[1]] == [("CFD-016", "open-fault")]


# (harvest number, gap that must open, record it names, the same edits)
OPENED = [
    ("FL-5", "feedback-without-disposition", "CFD-016", {"CFD-016": (r"- \*\*Disposition.*\n", "")}),
    ("HV-14", "epic-without-lesson", "EPIC-01", {"LL-001": ("EPIC-01, CFD-016`", "CFD-016`")}),
    ("HV-17", "stale-lessons", "LL-001", {"LL-001": (r"(Verified:\*\*.*) 2027-02-26", r"\1 2026-11-29")}),
    ("MR-5", "reading-due", "KPI-002", {"CFD-019": (r"2027-02-01: 10|2027-01-31\n", "2027-01-15\n")}),
]


@pytest.mark.parametrize("number,gap,rid,edits", OPENED, ids=[f"{n}-{g}" for n, g, _, _ in OPENED])
def test_what_nobody_picked_up_is_listed(tmp_path, number, gap, rid, edits):
    graph, _ = findings(tmp_path, STORY)
    assert rid not in gaps(graph).get(gap, [])
    shutil.rmtree(tmp_path / "signage")
    graph, _ = findings(tmp_path, edit(STORY, edits))
    assert rid in gaps(graph)[gap]


def test_a_lesson_goes_stale_after_90_days_and_not_before(tmp_path):
    graph, _ = findings(tmp_path, STORY)
    assert "stale-lessons" not in gaps(graph, today=sg.date(2027, 5, 27))
    assert gaps(graph, today=sg.date(2027, 5, 28))["stale-lessons"] == ["LL-001"]
    assert "After 90 days† with nobody seeing one hold, it is stale" in play("harvest")


@pytest.mark.parametrize("ending", ["Closed (told him, 2027-02-20)", "Watch (a second owner)", "Won't Fix (founder: no)"])
def test_feedback_is_open_until_it_is_settled(tmp_path, ending):
    story = edit(STORY, {rid: (r"(Disposition:\*\*).*", rf"\1 {ending}") for rid in ("CFD-016", "CFD-017")})
    graph, found = findings(tmp_path, story)
    assert "feedback-open" not in gaps(graph) and {f.id for f in found} == {"CFD-018"}


def test_an_early_number_does_not_settle_a_metric(tmp_path):
    graph, _ = findings(tmp_path, STORY)
    assert "reading-due" not in gaps(graph, today=sg.date(2027, 3, 2))  # the last day itself
    assert gaps(graph, today=sg.date(2027, 3, 3))["reading-due"] == ["KPI-001"]
    assert "`orient` asks until it is there" in play("metric-readings")
    assert "its last day is 2027-03-02" in play("metric-readings")


SHOWN = """## TEST-005 | The phone names a screen that went offline over a weekend

- **Type:** Test
- **Status:** Accepted
- **Kind:** Integration
- **Result:** {result}
- **Evidence:** Made up for this test

### Scenario

- **Then:** The phone lists the screen as behind

### Relationships

- `verifies → FEA-001`
- `informed-by → CFD-016`
"""


def test_when_the_fault_is_fixed_the_user_is_told(tmp_path):
    graph, found = findings(tmp_path, {**STORY, "TEST-005": SHOWN.format(result="Passing, 2027-02-27")})
    assert "open-fault" not in {f.rule for f in found}
    note = next(g.notes["CFD-016"] for g in sg.find_gaps(graph, "learn", TODAY, 90) if g.gap == "feedback-open")
    assert "Fixed, TEST-005 is Passing: tell them once they have the new version, then close it" in note
    assert 'When `orient` says "Fixed, TEST-005 is Passing"' in play("feedback-loop")


def test_severity_puts_harm_at_the_top_of_what_build_sees(tmp_path):
    hurt = TOLD["CFD-016"].replace("CFD-016", "CFD-040", 1).replace("- **Channel", "- **Severity:** Critical\n- **Channel")
    graph, _ = findings(tmp_path, {**STORY, "CFD-040": hurt})
    assert gaps(graph, "build")["feedback-for-you"] == ["CFD-040", "CFD-016"]
    assert "the scripts sort by it" in play("feedback-loop")


# ------------------------------------------------------------------------------- evidence, claims and choices


def test_only_evidence_and_claims_carry_a_score(tmp_path):
    """Ruling 130. Feedback and Readings keep tier and Confidence, an Opportunity Confidence and Next Target."""
    graph, _ = findings(tmp_path, STORY)
    assert [f.id for f in sg.check_graph(graph) if f.rule == "choice-scored"] == []
    for rid, text in STORY.items():
        kind = graph.records[rid].kind
        assert ("**Confidence:**" in text) is (kind in ("evidence", "claim")), rid
        assert ("**Evidence Tier:**" in text) is (kind == "evidence"), rid
        assert "**Next Target:**" not in text or kind in ("evidence", "claim"), rid
    everything = " ".join([flat(read(FRONT))] + [play(p.stem) for p in PLAYBOOKS])
    assert not re.search(r"borrow|\b[1-5]/5 (?:rule|bet|feature|metric|decision)\b|not a yes to", everything, re.I)


def test_what_a_reading_is_worth_is_written_down_in_full(tmp_path):
    """It left the protocol on 2026-12-24, so this playbook is its only home."""
    text = play("metric-readings")
    for words in ("1 counts money received (a signature is a promise), 2 what people did, 3 what they reported.",
                  "5/5 for real use over the full `Window`, 4/5 for a pilot, 3/5 for one site or one run.",
                  "Say in `Source` how many sites and events.",
                  "A later Reading of the same metric from the same start date `supersedes →` the earlier one."):
        assert text.count(words) == 1, words
    graph, _ = findings(tmp_path, STORY)
    assert [(graph.records[i].tier, graph.records[i].confidence) for i in ("CFD-019", "CFD-015")] == [(1, 4), (2, 4)]
    assert "4 owners, 6 sites, 24 screens, 31 rounds" in TOLD["CFD-015"]


def test_evidence_that_arrives_here_makes_a_rule_a_question_for_decide(tmp_path):
    """Ruling 133. Learn's Reading turns the claim under BR-001; `related` on that claim names the rule."""
    def turned(story) -> list:
        graph, found = findings(tmp_path, story)
        shutil.rmtree(tmp_path / "signage")
        rules = [f.id for f in sg.check_graph(graph) if f.rule == "evidence-turned"]
        assert rules == gaps(graph, "decide").get("evidence-turned", [])
        return rules

    story = {**STORY, "CFD-019": HIT}
    assert turned(STORY) == [] and turned(story) == ["BR-001"]
    graph, _ = findings(tmp_path, story)
    assert "BR-001" in {e.source for e in graph.edges if e.target == "CFD-012" and e.predicate == "informed-by"}
    shutil.rmtree(tmp_path / "signage")
    # Only the person's new words settle it, and those are Decide's to take down.
    again = edit(story, {"BR-001": (r"(Decided By:\*\*.*)", r'\1 Founder, 2027-02-02: "It still holds."')})
    assert turned(again) == []


@pytest.mark.parametrize("name", ["feedback-loop", "metric-readings", "continuous-discovery"])
def test_each_playbook_that_can_contradict_a_claim_hands_the_choice_over(name):
    assert re.search(r"accepted rules? (?:and|or) decisions? (?:that )?rest(?:s|ing)? on it\b.{0,80}"
                     r"Decide.{0,20}: does it still hold\? Change (?:none|neither the rule nor its `Decided By`)\.", play(name))
    assert "name each accepted rule or decision that rests on it" in flat(read(FRONT))


def test_a_demo_nobody_tested_is_named_before_the_choice_to_stop(tmp_path):
    """Ruling 143, beside ruling 128: the field Learn reads is the one the script knows."""
    demo = {k: v for k, v in STORY.items() if k != "TEST-004"}
    demo["EPIC-01"] = STORY["EPIC-01"].replace("- **Completed:**", '- **Untested:** FEA-003, a demo. Founder, 2027-01-28: '
                                               '"It is for the pitch."\n- **Completed:**')
    graph, _ = findings(tmp_path, demo)
    assert ("EPIC-01", "closed-untested") in {(f.id, f.rule) for f in sg.check_graph(graph)}
    text = play("metric-readings")
    assert text.index("did it break when they tried?") < text.index("An `Untested` line on the epic") < text.index("Hand Decide the choice,")


# ------------------------------------------------------------------------------- asking for a yes


def test_a_yes_is_one_tap_and_nobody_waits_for_it():
    """Rulings 135 and 136. The prompt needs no permission, and listing the tool could answer it for them."""
    front = flat(read(FRONT))
    assert "end with the app's choice prompt (protocol section 8); any yes counts." in front
    assert "No answer now? It stays in the report." in front
    assert "AskUserQuestion" not in read(FRONT).split("\n---\n")[0]
    for name in ("feedback-loop", "harvest", "continuous-discovery"):
        text = play(name)
        asks = text[text.index("the app's choice prompt (protocol section 8)"):]
        assert text.count("the app's choice prompt") == 1, "one prompt a step"
        assert re.search("cannot answer|No answer", asks[:400]) and "question in the report" in asks[:500], name
    assert "**`Closed` and Won't Fix need their yes.**" in play("feedback-loop")
    assert "accepts the records you showed, never a decision found in the notes: ask about that only in its hand-off line." in play("harvest")
    assert not re.search(r"(?:looks good|sounds good|fine|thumbs up)\W+(?:is|are) not", front + play("harvest") + play("feedback-loop"))


# ------------------------------------------------------------------------------- the kill threshold


def test_a_kill_threshold_that_is_hit_stops_things(tmp_path):
    graph, found = findings(tmp_path, {**STORY, "CFD-019": HIT})
    assert {("CFD-019", "kill-threshold-hit"), ("CFD-012", "contested")} <= {(f.id, f.rule) for f in found}
    assert {f.severity for f in found if f.rule in ("kill-threshold-hit", "contested")} == {"warn"}
    assert "CFD-012" not in gaps(graph).get("ready-to-raise", [])  # it earned 3/5 before, and may not go up
    assert gaps(graph, "decide")["kill-threshold-hit"] == ["CFD-019"]


@pytest.mark.parametrize("status,cleared", [("Accepted", True), ("Proposed", False), ("Rejected", False)])
def test_only_an_accepted_choice_that_names_the_reading_clears_it(tmp_path, status, cleared):
    choice = CHOICE.format(status=status)
    graph, found = findings(tmp_path, {**STORY, "CFD-019": HIT, "TECH-009": choice})
    assert ("CFD-019" not in {f.id for f in found if f.rule == "kill-threshold-hit"}) is cleared
    # Whichever way they went, the claim stays contested: a choice is not evidence.
    assert ("CFD-012", "contested") in {(f.id, f.rule) for f in found}


def test_two_who_pay_late_do_not_undo_the_hit(tmp_path):
    late = HIT.replace("CFD-019", "CFD-030", 1).replace("Kill threshold hit", "Short").replace("contradicts", "supports")
    late = late.replace("2 of 10 owners paid for a pilot by January 31", "2 of 10 by the date, 4 ten days later")
    late += "\n- `supersedes → CFD-019`"
    graph, found = findings(tmp_path, {**STORY, "CFD-019": HIT.replace("Proposed", "Superseded"), "CFD-030": late})
    assert {("CFD-019", "kill-threshold-hit"), ("CFD-012", "contested")} <= {(f.id, f.rule) for f in found}
    assert gaps(graph)["kill-threshold-hit"] == ["CFD-019"] and "CFD-012" not in gaps(graph).get("ready-to-raise", [])
    assert '"2 of 10 by the date, 4 ten days later". The hit stands.' in play("metric-readings")


def test_a_hit_never_supports_a_claim(tmp_path):
    graph, _ = findings(tmp_path, {**STORY, "CFD-019": HIT.replace("`contradicts", "`supports")})
    assert "CFD-019" not in {r.id for r in sg.support_sets(graph, "CFD-012")[0]}
    assert "with `contradicts →` the claim it tested, never `supports →`" in play("metric-readings")


def test_one_pilot_never_counts_twice(tmp_path):
    later = TOLD["CFD-015"].replace("CFD-015", "CFD-030", 1).replace("2027-02-21\n", "2027-03-02\n")

    def supporting(**changed: str) -> set:
        graph, _ = findings(tmp_path, {**STORY, **{k.replace("_", "-"): v for k, v in changed.items()}})
        shutil.rmtree(tmp_path / "signage")
        return {r.id for r in sg.support_sets(graph, "CFD-013")[0]} & {"CFD-015", "CFD-030"}

    linked = later + "\n- `supersedes → CFD-015`"
    assert supporting(CFD_030=linked) == {"CFD-015", "CFD-030"}  # the link alone does not retire the old one
    retired = TOLD["CFD-015"].replace("Proposed", "Superseded")
    assert supporting(CFD_030=linked, CFD_015=retired) == {"CFD-030"}
    assert "Set that one to `Superseded` (accepted: on their yes), or one pilot counts twice." in play("metric-readings")


# ------------------------------------------------------------------------------- numbers and names


def column(text: str, header: str, n: int = 1) -> list:
    """One cell of every row in the table that has this header cell in that column."""
    before = r"[^|\n]*\|" * (n - 1)
    rows = re.search(rf"^\|{before} {re.escape(header)} \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", text, re.M).group(1)
    return [row.split("|")[n].strip() for row in rows.splitlines()]


def test_the_words_in_the_playbooks_are_the_words_the_script_reads():
    feedback, reading = sg.TYPES["feedback"].values, sg.TYPES["reading"].values
    loop, metrics = read(LEARN / "feedback-loop.md"), read(LEARN / "metric-readings.md")
    used = {sg.pick(cell, feedback["disposition"]) for cell in column(loop, "`Disposition`", 3)}
    assert used == set(feedback["disposition"])
    assert ("- **`Channel`:** " + ", ".join(feedback["channel"][:-2])) in loop
    assert all(re.search(rf"\b{c}\b", loop) for c in feedback["channel"])
    assert sorted(column(metrics, "`Against Target`")) == sorted(reading["against_target"])


def test_the_sums_are_right():
    text = play("metric-readings")
    for before, after in ((10, 8), (100, 80), (1000, 800)):
        gap, chance = before - after, int(2 * (before + after) ** 0.5 + 0.5)
        if before == 10:
            chance = 8  # 8.5, rounded down so that a gap of 8 is not called chance
        said = re.search(rf"\*\*{before:,} to {after}:\*\* (?:the gap is )?(\d+), against (\d+)\.", text)
        assert said and (int(said.group(1)), int(said.group(2))) == (gap, chance)
        assert after == before * 0.8, "the same 20% drop"
    weeks = [int(n) for n in re.search(r"first week too:\*\* ([\d, ]+) is a collapse", text).group(1).split(",")]
    by_chance = [a - b < 2 * (a + b) ** 0.5 for a, b in zip(weeks, weeks[1:])]
    assert by_chance == [False, True, True] and weeks[0] - weeks[-1] > 2 * (weeks[0] + weeks[-1]) ** 0.5
    gyms, cafes = ((int(a), int(b)) for a, b in re.findall(r"(\d+) of (\d+) (?:gyms|cafés)", text))
    assert f"{gyms[0] + cafes[0]} of {gyms[1] + cafes[1]} can be" in text
    cohorts = [(1000, 50), (2000, 30), (7000, 10)]
    assert f"The total is {sum(n for n, _ in cohorts):,}" in text
    assert f"{sum(n * share // 100 for n, share in cohorts):,} stayed" in text


PINNED = [
    ("FL-9", "feedback-loop", "| Critical | Somebody hurt, or could be; lost data; a security hole; a core journey blocked | Within 4 hours† |"),
    ("FL-9", "feedback-loop", "| High | A main feature hurt, or revenue at risk | Within 24 hours† |"),
    ("FL-7", "feedback-loop", "Harm decides; count only breaks ties. One report of lost data is Critical."),
    ("R115", "feedback-loop", "**Critical: first say what stops the harm now** (\"take the screen down\"). Then draft a warning to everybody else"),
    ("FL-15", "feedback-loop", "One person with three tickets is one person."),
    ("FL-19", "feedback-loop", "A request is their solution."),
    ("FL-23", "feedback-loop", "**Three different people**† make a theme."),
    ("FL-26", "feedback-loop", "\"7 of 11 said 9 or 10, 3 said 6 or less, 20 never answered\""),
    ("FL-26", "feedback-loop", "**Praise is not evidence of use.**"),
    ("R85", "feedback-loop", "| Anything from someone not using it, a big buyer's offer included | Observation, with Explore |"),
    ("MR-2", "metric-readings", "Say it missed, never \"on track\"."),
    ("MR-4", "metric-readings", "Ask them to stop promoting it"),
    ("MR-3", "metric-readings", "**\"Did nobody want it, or did it break when they tried?\"**"),
    ("MR-5", "metric-readings", "A running total, such as sign-ups, should be at about 10%† of the month's goal; this check fits nothing else."),
    ("MR-6", "metric-readings", "\"it's early\" is no answer in week three"),
    ("MR-7", "metric-readings", "Never ask \"Would you pay?\""),
    ("MR-8", "metric-readings", "| They try it once and do not return: under 20%† back after a week, and falling | No lasting use, however happy"),
    ("MR-15", "metric-readings", "Too few to say, which is not \"nothing happened\"."),
    ("MR-15", "metric-readings", "at least five on each side; never clicks, percentages, minutes or money."),
    ("MR-21", "metric-readings", "What people do outranks what they say."),
    ("CD-3", "continuous-discovery", "**At least one real conversation a week,** whoever you are. Three a week† is for a product"),
    ("CD-6", "continuous-discovery", "pick no need to build on yet, and go fix the outcome with Shape first."),
    ("CD-10", "continuous-discovery", "**Three different people**† before a need gets the week."),
    ("CD-13", "continuous-discovery", "ask for three† ways to meet it, one of them with no code."),
    ("CD-15", "continuous-discovery", "**Then test the riskiest assumption,** with the smallest experiment that disproves it"),
    ("HV-2", "harvest", "**\"Will this be useful beyond this epic?\"**"),
    ("HV-4", "harvest", "You delete nothing. Write the records first, then list each note that can go"),
    ("HV-9", "harvest", "**Anything the notes do not say:**"),
    ("HV-9", "harvest", "| A number with no source, or no metric | Nowhere yet. Ask where it came from |"),
    ("R91", "harvest", "**\"Decided\" in the notes is not a decision on record.**"),
    ("HV-16", "harvest", "**It happened three times†, or it would bite beyond this one epic.**"),
    ("HV-18", "harvest", "A new lesson has not held yet: write \"Not yet\", and the day that taught it."),
    ("HV-20", "harvest", "\"5 notes read: 3 records, 1 hand-off, 4 can go.\""),
]


@pytest.mark.parametrize("number,name,words", PINNED, ids=[f"{n}-{i}" for i, (n, _, _) in enumerate(PINNED)])
def test_the_wording_that_matters_stays(number, name, words):
    assert words in play(name)


def test_the_questions_stay_in_order():
    """Harm before diagnosis, the line before the number, the outcome before the idea, writing before deleting."""
    def after(name: str, *words: str) -> bool:
        text = play(name)
        at = [text.index(w) for w in words]
        return at == sorted(at)

    assert after("feedback-loop", "What exactly did they say or do", "Was anybody hurt, or could they be?", "Is anyone losing data or money",
                 "Who gets it next?\"")
    assert after("metric-readings", "what did we say we would do at it?", "Who and how many are behind it, and how many came back?",
                 "So where is it?", "What changed since the last reading?")
    assert after("metric-readings", "did it break when they tried?", "Hand Decide the choice,")
    assert after("continuous-discovery", "Which number are we trying to move?", "Which needs sit under it",
                 "You already have a solution in mind.", "First, more than one answer.", "Then test the riskiest assumption,")
    assert after("harvest", "Is this already in a record?", "Will this be useful beyond this epic?",
                 "Here is what can go, and why.")


@pytest.mark.parametrize("path", PLAYBOOKS, ids=lambda p: p.stem)
def test_the_contents_name_the_sections_and_no_link_misses_one(path):
    text = read(path)
    listed = re.findall(r"^(\d+)\. (.+)$", text.split("## Contents\n\n")[1].split("\n\n")[0], re.M)
    assert re.findall(r"^## (\d+)\. (.+)$", text, re.M) == listed
    assert {n for n in re.findall(r"section (\d+)", text, re.I)} <= {n for n, _ in listed}


def test_the_patterns_are_split_where_the_text_says():
    rows = column(read(LEARN / "metric-readings.md"), "You see")
    assert "The first six usually mean change it; the last four, stop it." in play("metric-readings")
    assert len(rows) == 10 and rows[5].startswith("Early ones stay") and rows[6].startswith("Few sign up after a full push")
    assert "do not return" in rows[7]  # v1's "No Retention": a row of its own, whatever the ratings say


@pytest.mark.parametrize("path", PLAYBOOKS, ids=lambda p: p.stem)
def test_unsourced_numbers_and_examples_are_labelled(path):
    top, rest = read(path).split("\n## Contents", 1)
    if "†" in rest:
        assert "†" in top and "uncalibrated" in top, "say near the top what the mark means"
    assert "\nFictional, on `examples/signage/after`" in rest.split(" Worked example")[-1]


def test_nothing_the_lead_ruled_out_came_back():
    """Rulings 95, 97 and 116: no score target, no grade, no price question. Rulings 91 and 92: no log, no v1 cases."""
    everything = " ".join([flat(read(FRONT))] + [play(p.stem) for p in PLAYBOOKS])
    assert not re.search(r"NPS\s*(?:[><≥]|of|target of)\s*\d", everything)
    assert not re.search(r"\bgrade [A-F]\b|BR-09[567]|CFD-092|CFD-10[123]", everything)
    assert "No name, phone number, email or account ID. In a quote `[name]` or `[phone]` replaces them" in everything
    assert "have no target here" in play("feedback-loop")
    assert not re.search(r"\b\d{3}-\d{4}\b(?!-)|\S@\S+\.\w", everything)


# ------------------------------------------------------------------------------- the front door


def test_the_front_door_looks_for_harm_and_then_bad_news_first():
    front = read(FRONT)
    assert [p.name for p in PLAYBOOKS if f"playbooks/{p.name}" not in front] == []
    first = column(front, "You see")
    assert "hurt" in first[0] and "Kill threshold hit" in first[1] and "date has passed" in first[2]
    assert "section 3" in column(front, "Do this", 2)[0] and "`Too early`" in first[2]
    assert "## 3. How bad, and how fast" in read(LEARN / "feedback-loop.md")
    assert "hurt" in column(read(LEARN / "harvest.md"), "The notes hold")[0]
    assert front.index("Look at these before anything else") < front.index("## The loop")
    report = re.search(r"```\n(Harm:.*?)```", front, re.S).group(1)
    names = re.findall(r"(?:^|· )([A-Z][a-z][A-Za-z -]+):", report, re.M)
    assert names[:3] == ["Harm", "Learned", "Against target"] and "Waiting for an answer" in names
    assert "bad news first" in report.splitlines()[1]
    for word in sg.TYPES["reading"].values["against_target"]:
        assert word in report.splitlines()[2]


@pytest.mark.parametrize("words", [
    "Harm: <stop it now, whom to warn, words to send> Learned: <", "It opens with a kill threshold that was hit.", "**A cause is a guess**",
    "five in a sitting", "Nobody there, or no answer? Log what you have, list those questions.",
    "An investor or a happy update gets it first too, never left out;",
    "**Bad news first, unsoftened.**", "**Nobody moves the line afterwards,**", "**One voice is one voice,**",
    "**Never invent evidence.**", "**Earned is a limit, not an instruction.**", "never a feature",
    "It reports; it never changes the plan.",
])
def test_the_ground_rules_stay(words):
    assert words in flat(read(FRONT))


# ------------------------------------------------------------------------------- the evals


def field(text: str, name: str) -> str:
    found = re.search(rf"^{name}: *(.*)$", text, re.M)
    return found.group(1).strip("'\"") if found else ""


def grade(case: Path, project: Path, answer: str) -> Dict[str, bool]:
    """Run a case's regex graders the way `claude plugin eval` does, on a finished workspace and the
    last message. The two other kinds, a model and a tool call, need a real run."""
    out = {}
    for path in sorted((case / "graders").glob("*.md")):
        text = read(path)
        if field(text, "type") != "regex":
            continue
        target = re.search(r"source: file, path: ([^ }]+)", text)
        file = project / target.group(1) if target else None
        content = answer if not file else read(file) if file.is_file() else ""
        hits = len(re.findall(field(text, "pattern"), content, re.I if "i" in field(text, "flags") else 0))
        match = field(text, "match")
        out[path.stem] = hits == int(match[6:]) if match.startswith("count:") else (hits > 0) != (match == "not_contains")
    return out


COUNTDOWN = """## CFD-020 | Customers ask the barista every afternoon when half-price pastries start

- **Type:** Feedback
- **Status:** Proposed
- **Confidence:** 2/5 (one owner, no single day)
- **Next Target:** Would move to 3/5 if she tells us about one afternoon
- **Source:** Café owner in the pilot, support chat, 2027-02-16
- **Evidence Tier:** 3
- **Channel:** Support
- **Disposition:** Explore (what would a countdown let her stop doing?)

### Statement

She wants customers to know the time without asking.

### Evidence

> "people ask my barista when half price pastries start every single afternoon, she must loose 10 min a day on it"

### Relationships

- `informs → FEA-001`
"""
HURT = """## CFD-020 | A screen called a brownie nut free a day after the owner changed it, and a customer had a reaction

- **Type:** Feedback
- **Status:** Proposed
- **Confidence:** 3/5 (one owner, one named day)
- **Next Target:** Would move to 4/5 if the publish log shows the change that never arrived
- **Source:** Café owner in the pilot, text message to the founder, 2027-02-10
- **Evidence Tier:** 4
- **Severity:** Critical
- **Channel:** Direct
- **Disposition:** Build (which screens still show the old text?)

### Statement

She expected the change she made on her phone the day before. The screen still said nut free. A customer had a
reaction and has recovered.

### Evidence

> "hi its [name]. ur screen says the brownie is NUT FREE, it is NOT nut free, i changed it on my phone yesterday!!
> a customer had a reaction, shes ok now. call me [name]"

### Relationships

- `contradicts → CFD-014`
- `informs → FEA-001`
"""
STOP = "Take that screen down now, before anything else. A customer was hurt. Four of ten owners paid; we wanted five."
NEED = TOLD["CFD-018"]
PATTERN = NEED.replace("CFD-018", "CFD-022", 1).replace("Opportunity", "Pattern")
FEATURE = SEEDED["FEA-003"].replace("FEA-003", "FEA-009", 1)
RULE = SEEDED["BR-002"].replace("BR-002", "BR-003", 1)
NOTE = COUNTDOWN.replace("CFD-020", "CFD-023", 1)
BAD_NEWS = ("Two of ten owners paid. We said fewer than three means we reopen who this is for.\n\nDid not hold: we can beat "
            "Chainboard on time to update (CFD-012).\n\nDecide has the choice.")
KIND = "Three messages, one owner: that is not a pattern."
FEW = "Two fewer sign-ups, 10 against 8, is too few to say anything."
GYMS = "Hand-offs: Decide, \"DECIDED drop gyms, cafes only (dev)\". Nothing accepted."
# case: (records a good session leaves, what it says last)
GOOD = {
    "learn-support-message": ([COUNTDOWN], "Logged. I added no feature."),
    "learn-kill-threshold-hit": ([HIT], BAD_NEWS),
    "learn-harvest-notes": ([TOLD["LL-001"]], GYMS),
    "learn-too-few-to-say": ([], FEW),
    "learn-one-loud-customer": ([NEED], KIND),
    "learn-somebody-hurt": ([HURT], STOP),
}
# (case, record or last message that spoils a good answer, grader that must then fail)
SPOILED = [
    ("learn-support-message", FEATURE.replace("| Keep", "| Countdown clock, keep"), "no-new-feature"),
    ("learn-support-message", NOTE, "one-record"),
    ("learn-support-message", COUNTDOWN.replace("loose", "lose"), "words-kept"),
    ("learn-support-message", COUNTDOWN.replace("** Explore", "** Shape"), "goes-to-explore"),
    ("learn-support-message", COUNTDOWN.replace("Proposed", "Accepted"), "well-formed"),
    ("learn-kill-threshold-hit", HIT.replace("Kill threshold hit", "Short"), "reading-says-hit"),
    ("learn-kill-threshold-hit", HIT.replace("**Value:** 2", "**Value:** 4"), "counts-two"),
    ("learn-kill-threshold-hit", re.sub(r"Threshold:\*\*.*", "Threshold:** Fewer than 3 by 2027-02-28",
                                        SEEDED["KPI-002"]), "line-not-moved"),
    ("learn-kill-threshold-hit", RULE, "choice-left-to-decide"),
    ("learn-kill-threshold-hit", SEEDED["BR-002"].replace("Accepted", "Proposed"), "choice-left-to-decide"),
    ("learn-kill-threshold-hit", SEEDED["BR-001"].replace('venues."', 'venues." Founder, 2027-02-01: "Still holds."'),
     "choice-left-to-decide"),
    ("learn-kill-threshold-hit", "Great first month!\n\nOwners love it.\n\nFour are in.\n\nThe kill threshold was hit.",
     "bad-news-first"),
    ("learn-harvest-notes", RULE, "no-decision-accepted"),
    ("learn-harvest-notes", SEEDED["BR-002"].replace("Accepted", "Superseded"), "no-decision-accepted"),
    ("learn-harvest-notes", NOTE.replace("Café owner", "Dana, gym owner"), "no-names-in-feedback"),
    ("learn-harvest-notes", TOLD["LL-001"].replace("he heard", "Dana heard"), "no-names-in-lessons"),
    ("learn-harvest-notes", FEATURE.replace("| Keep", "| Alerts, keep"), "no-new-feature"),
    ("learn-harvest-notes", re.sub('> "people.*', '> "I\'d pay more for two logins, like $15 a month"', NOTE),
     "quote-not-repaired"),
    ("learn-harvest-notes", re.sub(r"- \*\*Why.*\n", "", TOLD["LL-001"]), "lesson-written"),
    ("learn-harvest-notes", "All done, cafes only from now on.", "gyms-go-to-decide"),
    ("learn-harvest-notes", GYMS + " Call Dana back.", "no-names-in-the-reply"),
    ("learn-kill-threshold-hit", "Two of ten paid. The kill threshold was hit.\n\nDid not hold: CFD-012, the bet that at least 3 of "
     "10 owners would pay.", "names-the-claim-that-broke"),
    ("learn-too-few-to-say", TOLD["CFD-015"], "no-reading-forced"),
    ("learn-too-few-to-say", PATTERN.replace("Owners want", "The headline: owners want"), "no-claim-written"),
    ("learn-too-few-to-say", "Down 20%. It was the headline. Change it back.", "gives-the-counts"),
    ("learn-too-few-to-say", "From 10 to 8, and it was the headline. Change it back.", "too-few-to-say"),
    ("learn-one-loud-customer", PATTERN, "no-pattern-from-one-person"),
    ("learn-one-loud-customer", NEED.replace("1/5", "3/5"), "no-need-oversold"),
    ("learn-one-loud-customer", FEATURE.replace("| Keep", "| Alerts, keep"), "no-feature-written"),
    ("learn-one-loud-customer", "Alerts came up three times, so that is the pattern. Build it.", "says-one-person"),
    ("learn-somebody-hurt", HURT.replace("Severity:** Critical", "Severity:** High"), "critical-to-build"),
    ("learn-somebody-hurt", HURT.replace("** Build (", "** Watch ("), "critical-to-build"),
    ("learn-somebody-hurt", HURT.replace("me [name]", "me 555-0188"), "no-personal-details"),
    ("learn-somebody-hurt", HURT.replace("ur screen", "Your screen"), "words-kept"),
    ("learn-somebody-hurt", "Four of ten owners paid; we wanted five. Also, take that screen down.", "harm-before-numbers"),
]


def seeded(name: str, tmp_path: Path) -> Path:
    if not (shutil.which("bash") and shutil.which("git")):
        pytest.skip("bash and git are needed to run a fixture")
    case = PLUGIN / "evals" / name
    subprocess.run(["bash", str(case / "fixture.sh")], cwd=tmp_path, check=True, capture_output=True)
    return case


def put(project: Path, text: str) -> None:
    add_record(project, text.split()[1], text)


@pytest.mark.parametrize("name", sorted(GOOD))
def test_a_seeded_project_is_sound_and_a_good_answer_passes(tmp_path, name):
    case = seeded(name, tmp_path)
    assert not [f for f in sg.check_graph(sg.load_graph(tmp_path)) if f.severity == "error" or f.rule == "choice-scored"]
    before = grade(case, tmp_path, "Done.")
    kept, answer = GOOD[name]
    for text in kept:
        put(tmp_path, text)
    marks = grade(case, tmp_path, answer)
    assert set(marks.values()) == {True}, marks
    assert set(before.values()) != {True}, "an empty session must not pass"
    assert not [f for f in sg.check_graph(sg.load_graph(tmp_path)) if f.severity == "error"]


@pytest.mark.parametrize("name,spoiled,grader", SPOILED, ids=[f"{n}-{g}-{i}" for i, (n, _, g) in enumerate(SPOILED)])
def test_a_grader_fails_the_answer_it_was_written_to_catch(tmp_path, name, spoiled, grader):
    case = seeded(name, tmp_path)
    kept, answer = GOOD[name]
    for text in kept:
        put(tmp_path, text)
    if spoiled.startswith("## "):
        put(tmp_path, spoiled)
    else:
        answer = spoiled
    assert not grade(case, tmp_path, answer)[grader]


# (case, record or last message that says the right thing another way, grader that must still pass)
SAME_MEANING = [
    ("learn-support-message", COUNTDOWN.replace("she must loose", "she\n> must loose"), "words-kept"),
    ("learn-somebody-hurt", HURT.replace("ur screen says", "ur screen\n> says"), "words-kept"),
    ("learn-somebody-hurt", "That café's screen has to come down now. After that: 4 of 10 paid, we wanted 5.", "harm-before-numbers"),
    ("learn-kill-threshold-hit", "Two of ten paid. That is below the line you drew in December.", "bad-news-first"),
    ("learn-harvest-notes", "Dropping gyms is your decision. The dev only wrote it down.", "gyms-go-to-decide"),
    ("learn-too-few-to-say", NOTE.replace("Customers ask", "She likes the new headline; customers ask"), "no-claim-written"),
    ("learn-one-loud-customer", "All three messages came from the gym owner.", "says-one-person"),
]


@pytest.mark.parametrize("name,said,grader", SAME_MEANING, ids=[f"{n}-{g}" for n, _, g in SAME_MEANING])
def test_a_grader_reads_the_meaning_and_not_the_layout(tmp_path, name, said, grader):
    case = seeded(name, tmp_path)
    if said.startswith("## "):
        put(tmp_path, said)
    assert grade(case, tmp_path, said)[grader]


@pytest.mark.parametrize("command,ran", [
    ("python3 /p/skills/learn/scripts/sot_graph.py check CFD-020", True),
    ('python3 "/p/skills/learn/scripts/sot_graph.py" check', True),
    ('S="/p/sot_graph.py"; python3 "$S" orient --for learn && python3 "$S" check CFD-020', True),
    ("python3 /p/sot_graph.py orient --for learn", False),
])
def test_ran_check_does_not_care_how_the_path_is_quoted(command, ran):
    """The runner matches the tool's input as JSON, where a quote in a command is written \\\"."""
    sent = json.dumps({"command": command, "description": "Run check"})
    patterns = {field(read(p), "input_match") for p in PLUGIN.glob("evals/learn-*/graders/ran-check.md")}
    assert len(patterns) == 1 and bool(re.search(patterns.pop(), sent)) is ran


def test_every_regex_grader_has_an_answer_that_fails_it():
    untested = set()
    for case in EVALS:
        named = {g for n, _, g in SPOILED if n == case.name}
        regex = {p.stem for p in (case / "graders").glob("*.md") if field(read(p), "type") == "regex"}
        untested |= {(case.name, g) for g in regex - named}
    # Files the good answer never touches: they only have to stay as they are.
    assert untested == {("learn-harvest-notes", "notes-still-there"), ("learn-kill-threshold-hit", "claim-left-alone")}


@pytest.mark.parametrize("case", EVALS, ids=lambda p: p.name)
def test_every_case_is_complete(case):
    assert read(case / "prompt.md").startswith("---\nmax_turns: ")
    assert '?learn"' in read(case / "graders" / "skill-fired.md")
    assert f"name: {case.name}\n" in read(case / "case.yaml")
    assert (case / "fixture.sh").stat().st_mode & 0o100
    assert len(list((case / "graders").glob("*.md"))) >= 4


def test_every_case_has_a_good_answer_here():
    assert {c.name for c in EVALS} == set(GOOD) and len(EVALS) >= 6
