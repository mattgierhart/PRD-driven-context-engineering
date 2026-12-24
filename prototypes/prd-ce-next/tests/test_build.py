"""Build's own promises: the worked story holds at every stage, the rules it leans on fire, its evals grade.

Harvest numbers (EP, BL, TP, FD) name the item a case proves; the coverage file cites them.
The protocol's checks in general are tested in test_graph_types.py and test_sot_graph.py.

@verifies P6-016 (prototype: the Build verb)
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

import pytest

from graph_helpers import PLUGIN, bend, check, sg, write_graph
from test_playbook_examples import add_record, records_in

BUILD = PLUGIN / "skills" / "build"
EVALS = PLUGIN / "evals"
SEED = EVALS / "build-resume-session" / "seed"
TEXT = {p.stem: p.read_text(encoding="utf-8") for p in sorted((BUILD / "playbooks").glob("*.md"))}
TEXT["front-door"] = (BUILD / "SKILL.md").read_text(encoding="utf-8")
ORDER = ("epic-scoping", "test-planning", "build-loop")
WORKED: Dict[str, str] = {rid: body for name in ORDER for rid, body in records_in(TEXT[name])}
TESTS = "SoT/SoT.TESTING.md"
EPIC = "epics/EPIC-01-phone-to-every-screen.md"
EXAMPLES_SHA256 = "286147b7550c072e8f4f1d6b93964b17d049bd105ff7790116cd594f11083109"


def section(name: str, number: int) -> str:
    match = re.search(rf"^## {number}\. .*?(?=^## \d+\. |\Z)", TEXT[name], re.M | re.S)
    assert match, f"{name} has no section {number}"
    return match.group(0)


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def edit(path: Path, find: str, put: str, count: int = 1) -> None:
    text = read(path)
    changed = re.sub(find, put, text, count=count)
    assert changed != text, f"{find!r} no longer matches {path.name}"
    path.write_text(changed, encoding="utf-8")


# ---- the worked story: planned on 01-04, stopped mid-task on 01-13, complete on 01-28

def seeded(root: Path) -> Path:
    """The example after Explore, Decide and Shape, with Build's own records. No code, no git."""
    root.mkdir()
    subprocess.run(["bash", "-c", 'set -euo pipefail; source "$1"; rm -r signage tests', "seed",
                    str(SEED / "copy.sh")], cwd=root, check=True, capture_output=True)
    return root


FIELD = re.compile(r"^- \*\*([^*]+):\*\*.*(?:\n[ \t]+\S.*)*\n?", re.M)


def splice(record: str, lines: str, under: str) -> str:
    """Put the changed lines a playbook shows into the whole record: replace a field, or add it after `under`."""
    for field in FIELD.finditer(lines):
        new, name = field.group(0).rstrip("\n") + "\n", re.escape(field.group(1))
        old = re.search(rf"^- \*\*{name}:\*\*.*(?:\n[ \t]+\S.*)*\n", record, re.M)
        if old:
            record = record[:old.start()] + new + record[old.end():]
        else:
            at = record.index("\n", record.index(under)) + 1
            at += len(re.match(r"\n*", record[at:]).group(0))
            record = record[:at] + new + record[at:]
    return record


LOOP_TEST, LOOP_EPIC = re.findall(r"^```\n(.*?)^```$", section("build-loop", 9), re.M | re.S)


def story(root: Path, stage: str) -> Path:
    project = seeded(root)
    path = project / TESTS
    path.write_text(re.sub(r"\*\*Result:\*\* .*", "**Result:** Not run", read(path)), encoding="utf-8")
    records = dict(WORKED)
    if stage == "stopped":
        edit(path, r"(## TEST-001 (?:.*\n)*?- \*\*Result:\*\*) Not run", r"\1 Passing, 2027-01-12")
        records["TEST-002"] = splice(records["TEST-002"], LOOP_TEST, "- **Type:**")
        records["EPIC-01"] = splice(records["EPIC-01"], LOOP_EPIC, "## Session State").replace("Planned", "In Progress")
        records["EPIC-01"] = re.sub(r"\[ \]", "[x]", records["EPIC-01"], count=2)
    for rid, body in records.items():
        add_record(project, rid, body)
    if stage in ("testing", "complete"):
        epic = project / "epics" / "EPIC-01-example.md"
        edit(epic, "Planned", stage.capitalize())
        edit(epic, r"\[ \]", "[x]", count=0)
        if stage == "complete":
            edit(epic, r"(- \*\*Needs:.*\n)",
                 r'\1- **Started:** Founder, 2027-01-06: "Go."\n- **Completed:** Founder, 2027-01-28: "Yes, done."\n')
            edit(path, r"(## TEST-00[1-5] (?:(?!## ).*\n)*?- \*\*Result:\*\*) Not run", r"\1 Passing, 2027-01-27", count=0)
    return project


def noisy(project: Path) -> List[str]:
    """Errors and warnings, but for the one that Explore's own example leaves open."""
    return sorted(f"{f.id} {f.rule} {f.severity}" for f in check(project) if f.severity != "info"
                  and f.rule != "landscape-quota")


@pytest.mark.parametrize("stage, expected", [
    ("planned", []), ("stopped", ["TEST-002 failing-test warn"]), ("testing", []), ("complete", [])])
def test_the_worked_examples_make_one_story(stage, expected, tmp_path):
    """A plan is clean, a test-first stop shows one warning, and a finished epic is clean again."""
    project = story(tmp_path / "s", stage)
    assert noisy(project) == expected
    records = sg.load_graph(project).records
    assert {"EPIC-01", "EPIC-02", "TEST-002", "TEST-003"} == set(WORKED)
    assert all(records[rid].spec for rid in WORKED)
    if stage == "stopped":
        state = flat(records["EPIC-01"].body)
        for field in ("Last Action", "Stopping Point", "Next Steps", "Context"):
            assert state.count(f"**{field}:**") == 1, field
        gaps = {g.gap: g for g in sg.find_gaps(sg.load_graph(project), "build", sg.date.today(), 90)}
        assert "Read what those two sticks sent" in str(gaps["open-epic"])


def test_the_evals_start_from_the_same_story():
    """The seed is the playbooks' example nine days on, so the two cannot drift apart."""
    seed = {rid: body for name in ("tests.md", "epics/EPIC-01-phone-to-every-screen.md", "epics/EPIC-02-dayparts.md")
            for rid, body in records_in("```markdown\n" + read(SEED / name) + "\n```")}
    assert seed["EPIC-02"].strip() == WORKED["EPIC-02"].strip()
    for rid in ("TEST-002", "TEST-003"):
        assert seed[rid].split("### Scenario")[1].strip() == WORKED[rid].split("### Scenario")[1].strip()
    head, tail = "- **Goal:**", "## Out of Scope"
    for part in (lambda t: t[t.index(head):t.index("- **Needs:**")], lambda t: t[t.index(tail):].strip()):
        assert part(seed["EPIC-01"]) == part(WORKED["EPIC-01"])
    slices = re.findall(r"^- \[ \] ([^\n]*)", WORKED["EPIC-01"], re.M)
    assert [s for s in slices if s not in seed["EPIC-01"]] == [] and len(slices) == 4
    assert flat(LOOP_EPIC).split("- **Next")[0].split("TEST-002: ")[1] in flat(seed["EPIC-01"])


# ---- change one worked record, and the named check fires
#
# R69 is a ruling in the contract, not a harvest item. EP-4, BL-16, FD-3 and FD-5 are "Kept" in the coverage file,
# not "Enforced": the script sees that a goal, a section, a result or a State is there. It cannot see that a goal
# is one sentence, that a Result came from a run, that code waited for a yes, or that it carries a tag.

ENFORCED = [
    ("EP-4", "planned", "EPIC-01", r"- \*\*Goal:.*\n", "", "expected-field", "warn"),
    ("EP-24", "planned", "EPIC-01", r"\Z", "\n- `depends-on → EPIC-02`\n", "dependency-loop", "warn"),
    ("EP-28", "planned", "EPIC-01", r"- `implements → .*", "", "epic-without-specs", "error"),
    ("BL-16", "planned", "EPIC-01", r"## Session State\n", "", "expected-field", "warn"),
    ("FD-5", "planned", "EPIC-01", r"> \*\*State\*\*: Planned\n", "", "missing-field", "error"),
    ("FD-5", "planned", "EPIC-01", r"(State\*\*:) Planned", r"\1 Nearly done", "invalid-value", "error"),
    ("TP-18", "planned", "TEST-003", r"- `verifies → .*", "", "test-verifies-nothing", "error"),
    ("TP-19", "planned", "TEST-002", r"- \*\*Kind:.*\n", "", "missing-field", "error"),
    ("TP-19", "planned", "TEST-002", r"- \*\*Status:.*\n", "", "missing-field", "error"),
    ("TP-19", "planned", "TEST-002", r"- \*\*Result:.*\n", "", "expected-field", "warn"),
    ("TP-19", "planned", "TEST-002", r"### Scenario\n(?:.*\n)*?(?=### )", "", "expected-field", "warn"),
    ("TP-26", "planned", "TEST-002", r"(Kind:\*\*) Journey", r"\1 Performance", "invalid-value", "error"),
    ("FD-3", "planned", "TEST-002", r"(Result:\*\*) Not run", r"\1 It works", "invalid-value", "error"),
    ("R69", "planned", "TEST-002", r"(Result:\*\*) Not run", r"\1 Passing", "undated-result", "warn"),
    ("R69", "planned", "TEST-002", r"(Result:\*\*) Not run", r"\1 Failing", "undated-result", "warn"),
    ("BL-37", "testing", "TEST-002", r"(Result:\*\*) Not run", r"\1 Failing, 2027-01-19", "failing-test", "warn"),
    ("BL-37", "complete", "TEST-002", r"(Result:\*\*) Not run", r"\1 Failing, 2027-01-19", "failing-test", "error"),
]


@pytest.mark.parametrize("item, stage, rid, find, put, rule, severity", ENFORCED,
                         ids=[f"{row[0]}-{row[5]}-{n}" for n, row in enumerate(ENFORCED)])
def test_enforced(tmp_path, item, stage, rid, find, put, rule, severity):
    project = story(tmp_path / "s", stage)

    def fired() -> Set[Tuple[str, str]]:
        return {(f.rule, f.severity) for f in check(project, rid)}

    assert (rule, severity) not in fired()
    body = WORKED[rid] if stage == "planned" or rid != "EPIC-01" else read(project / "epics" / "EPIC-01-example.md")
    changed = re.sub(find, put, body, count=1)
    assert changed != body, f"{item}: the pattern no longer matches {rid}"
    add_record(project, rid, changed)
    assert (rule, severity) in fired()


@pytest.mark.parametrize("where, find, put, expected", [
    (TESTS, r"(## TEST-004 (?:.*\n)*?- \*\*Result:\*\*) Passing, 2027-01-27", r"\1 Not run",
     ["EPIC-01 complete-untested warn"]),
    (TESTS, r"(Result:\*\*) Passing, 2027-01-27", r"\1 Not run", ["EPIC-01 complete-untested error"]),
    ("epics/EPIC-01-example.md", r"\[x\] Lose", "[ ] Lose", ["EPIC-01 complete-open-boxes warn"]),
], ids=["one-test-never-ran", "no-test-ran", "an-open-box"])
def test_complete_means_run_and_ticked(where, find, put, expected, tmp_path):
    """BL-37, ruling 62. The same facts say nothing while the epic is still in Testing."""
    project = story(tmp_path / "s", "complete")
    edit(project / where, find, put, count=0)
    assert noisy(project) == expected
    edit(project / "epics" / "EPIC-01-example.md", r"State\*\*: Complete", "State**: Testing")
    assert noisy(project) == []


def test_what_the_person_cut_may_keep_its_box(tmp_path):
    """EP-30: moved to Out of Scope, a box no longer holds the epic open."""
    project = story(tmp_path / "s", "complete")
    epic = project / "epics" / "EPIC-01-example.md"
    edit(epic, r"(## Out of Scope\n)", r"\1\n- [ ] A second phone (cut by the founder, 2027-01-20)")
    assert noisy(project) == []


def test_never_build_what_was_rejected(tmp_path):
    """Ruling 64, FD-1: an open epic that implements a retired spec warns; a finished one is history."""
    project = story(tmp_path / "s", "planned")
    edit(project / "PRD.md", r"(## FEA-005 (?:.*\n)*?- \*\*Status:\*\*) Accepted", r"\1 Rejected")
    assert "EPIC-01 rests-on-retired warn" in noisy(project)
    edit(project / "epics" / "EPIC-01-example.md", r"State\*\*: Planned", "State**: Complete")
    assert "EPIC-01 rests-on-retired warn" not in noisy(project)


def gaps(project: Path) -> Dict[str, List[str]]:
    found = sg.find_gaps(sg.load_graph(project), "build", sg.date.today(), 90)
    return {g.gap: list(g.ids) for g in found if g.ids}


def test_orient_lists_what_build_starts_from(tmp_path):
    """EP-18, EP-38, TP-7, TP-32 and the read-back: each list holds the record, and drops it once settled."""
    project = story(tmp_path / "s", "planned")
    before = gaps(project)
    assert before["open-epic"] == ["EPIC-01", "EPIC-02"]
    assert before["spec-not-accepted"] == ["FEA-002", "UJ-004"]  # both 1/5: the ones to ask about on their own
    assert "feature-without-epic" not in before and "spec-without-test" not in before

    epic = project / "epics" / "EPIC-01-example.md"
    edit(epic, r"FEA-003, ", "")
    edit(project / TESTS, r"(`verifies → )FEA-005, UJ-002", r"\1UJ-002")
    after = gaps(project)
    assert after["feature-without-epic"] == ["FEA-003"] and after["spec-without-test"] == ["FEA-005"]
    # A P1 that nobody has accepted yet needs a home too; a P2 does not.
    edit(epic, r"FEA-001, ", "")
    edit(project / "PRD.md", r"(## FEA-001 (?:.*\n)*?- \*\*Status:\*\*) Accepted", r"\1 Proposed")
    for priority, listed in (("P1", True), ("P2", False)):
        edit(project / "PRD.md", r"(## FEA-001 (?:.*\n)*?- \*\*Priority:\*\*) P\d", rf"\1 {priority}")
        assert ("FEA-001" in gaps(project)["feature-without-epic"]) == listed


def test_a_rule_about_who_we_serve_needs_no_test(tmp_path):
    """TP-7, ruling 70: the coverage table and the script leave out the same records."""
    for kind, listed in (("Product Type", False), ("Target", False), ("Policy", True)):
        graph = bend("EPIC-01", links=["implements → FEA-001, UJ-001, BR-001"])
        graph["BR-001"]["fields"]["Kind"] = kind
        project = write_graph(tmp_path / kind.replace(" ", "-"), graph)
        assert ("BR-001" in gaps(project).get("spec-without-test", [])) == listed, kind
    row = next(line for line in section("test-planning", 3).splitlines() if line.startswith("| `Decision`"))
    assert "Target or Product Type rule" in row and "None." in row


def test_an_older_epic_stays_quiet(tmp_path):
    """The new rules hold only for records with a `Type` line: a v1 epic is not judged by them."""
    project = story(tmp_path / "s", "complete")
    epic = project / "epics" / "EPIC-01-example.md"
    edit(epic, r"\[x\]", "[ ]", count=0)
    edit(epic, r"- \*\*Type:\*\* Epic\n", "")
    assert [f for f in noisy(project) if f.startswith("EPIC-01")] == []


# ---- what the playbooks and the front door teach

def test_the_behavioral_examples_are_word_for_word():
    """BL-1. The file is v1's own, slips and all, so any edit to it is a mistake."""
    path = BUILD / "references" / "behavioral-examples.md"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == EXAMPLES_SHA256
    linking = [name for name, text in TEXT.items() if "behavioral-examples.md)" in text]
    assert linking == ["build-loop"]
    opening = flat(section("build-loop", 1))
    assert "Before the first code of a session" in opening
    assert "its API and DBT IDs are your FEA, UJ and BR IDs, and its `@tests` is our `@verifies`" in opening


def test_every_allowed_value_is_taught():
    allowed = {rtype.name: rtype.values for rtype in sg.TYPES.values() if rtype.name in ("Test", "Epic")}
    kinds = [k for k in re.findall(r"^\| (\w+) \|", section("test-planning", 5), re.M) if k != "Kind"]
    assert sorted(kinds) == sorted(allowed["Test"]["kind"])
    taught = flat(" ".join(TEXT.values()))
    for value in allowed["Test"]["result"] + allowed["Epic"]["state"]:
        assert f"`{value}`" in taught or f"**Result:** {value}" in taught, value


EXACT = [
    ("EP-1", "epic-scoping", 0, ["An epic is not a big user story. It is a **cognitive boundary**"]),
    ("EP-2", "epic-scoping", 0, ["How long will this take?",
                                 "Can an agent complete this without needing more context than fits in a session?"]),
    ("EP-3", "epic-scoping", 3, ["1 to 2 journeys†", "3 to 5 API endpoints†, 2 to 4 tables†",
                                 "Over 10 endpoints† or 5 tables†", "One endpoint, and nothing anybody could see"]),
    ("EP-4", "epic-scoping", 2, ["If it does not fit in one sentence, the epic is too big"]),
    ("EP-5", "epic-scoping", 3, ["3 to 7 epics†", "Two is fine"]),
    ("EP-5", "epic-scoping", 6, ["20 or more epics†"]),
    ("EP-6", "epic-scoping", 3, ['"just in case": an unneeded epic costs more than a slightly larger one that still fits']),
    ("EP-7", "epic-scoping", 3, ["do not file it in whichever you met first"]),
    ("EP-8", "epic-scoping", 3, ["placed here because [reason]; alternative was EPIC-02"]),
    ("EP-9", "epic-scoping", 4, ["A spike as slice 0: it answers one question and ships nothing"]),
    ("EP-12", "epic-scoping", 3, ["Over 5 SoT files or 10 code files†"]),
    ("BL-3", "build-loop", 1, ["State this session's goal in one sentence with specific IDs"]),
    ("BL-4", "build-loop", 2, ["smallest scope that yields a verifiable outcome",
                               "One passing test beats three half-built features"]),
    ("BL-9", "build-loop", 2, ["what makes this one test go green", "No extra validation, no extra error handling, no "
                               "service layer, unless a test requires it", "This feels uncomfortable. That is correct."]),
    ("BL-10", "build-loop", 2, ["Refactor only code you just wrote", "3 concrete uses†"]),
    ("BL-13", "build-loop", 3, ["Unplanned spec changes are scope creep nobody sees"]),
    ("BL-17", "build-loop", 5, ["TEST-008 failing: expected 429, got 200", "Continue working", "Made some changes"]),
    ("BL-18", "build-loop", 5, ["**Clean stop:**", "**Mid-task stop:**", "**Blocked stop:**", '"BLOCKED:"']),
    ("BL-25", "build-loop", 3, ["`ASSUMPTION` means you chose a reading and went on",
                                "`AMBIGUITY` means you cannot go on without an answer"]),
    ("BL-31", "build-loop", 4, ["// @implements FEA-001", "// @see UJ-003", "// @verifies FEA-001 (TEST-002)"]),
    ("BL-44", "build-loop", 3, ["moves cost by more than 20%†, touches security, breaks an accepted rule, or is hard to undo"]),
    ("TP-1", "test-planning", 0, ["Tests are the **contract**", "you do not understand the requirement"]),
    ("TP-4", "test-planning", 4, ["worth more as a flagged gap than a test you write by guessing"]),
    ("TP-6", "test-planning", 4, ["encodes requirements nobody reviewed"]),
    ("TP-8", "test-planning", 3, ["allowed, blocked, and exactly at the limit"]),
    ("TP-9", "test-planning", 3, ["Every line under `### Done When`, and one test where it goes wrong"]),
    ("TP-10", "test-planning", 3, ["30 to 50† in all"]),
    ("TP-10", "test-planning", 6, ["200 or more†"]),
    ("TP-12", "test-planning", 4, ["bcrypt.hash called with 12 rounds", "The stored password is not the one she typed",
                                   "Test behavior, not implementation"]),
]


@pytest.mark.parametrize("item, name, number, phrases", EXACT, ids=[f"{row[0]}-{n}" for n, row in enumerate(EXACT)])
def test_numbers_and_wordings_stay_exact(item, name, number, phrases):
    text = flat(section(name, number) if number else TEXT[name].split("\n## Contents", 1)[0])
    assert [p for p in phrases if p not in text] == []


@pytest.mark.parametrize("name", ORDER)
def test_uncalibrated_numbers_say_so(name):
    """Rulings 16, 44: one plain sentence before the first section, marks on the numbers, a fictional example."""
    opening = flat(TEXT[name].split("\n## 1. ", 1)[0])
    assert "†" in opening and "uncalibrated: no source stands behind them" in opening
    assert TEXT[name].count("†") > 1
    sections = re.findall(r"^## (\d+)\. (.*)$", TEXT[name], re.M)
    example = next(int(number) for number, title in sections if title.startswith("Worked example"))
    assert "Fictional, on `examples/signage/after`" in section(name, example).split("```", 1)[0]


def test_the_playbooks_keep_token_counts_out():
    """Ruling 75: they were tuned to one model's window, and a person cannot see them."""
    assert [name for name, text in TEXT.items() if re.search(r"\btokens?\b|\d+k\b", text)] == []


def test_the_tables_stay_short_enough_to_use():
    for name, number in (("epic-scoping", 6), ("build-loop", 7), ("test-planning", 6)):
        rows = re.findall(r"^\| (?!Trap|-)", section(name, number), re.M)
        assert 6 <= len(rows) <= 8, (name, len(rows))


def test_the_smuggled_test_really_is_smuggled(tmp_path):
    """TP-5: the playbook says no record mentions these details. If one ever does, the example is wrong."""
    text = section("test-planning", 4)
    project = seeded(tmp_path / "s")
    records = "\n".join(read(p) for p in project.rglob("*.md"))
    for detail in ("badge", "30 seconds"):
        assert detail in text and detail not in records, detail


def test_the_publish_log_hole_is_real(tmp_path):
    """TP-30: KPI-001 is read from a log, a Done When line asks for it, and TEST-002 checks it."""
    records = sg.load_graph(seeded(tmp_path / "s")).records
    assert "publish log" in flat(records["KPI-001"].body)
    assert "publish log" in flat(records["FEA-001"].body)
    assert "publish log" in flat(WORKED["TEST-002"])


def test_the_front_door_holds_the_two_asks():
    """FD-8, BL-37: only the person starts an epic or calls it done, and small work skips all of it."""
    door = flat(TEXT["front-door"])
    assert re.findall(r"\]\(playbooks/([\w-]+)\.md\)", TEXT["front-door"]) == list(ORDER)
    assert '"Shall I start?"' in door and "the epic stays `Planned` and you write no code" in door
    assert "ask about each 1/5 on its own" in door.replace("Ask", "ask")
    assert '"Is it done?"' in door and "`Complete` is theirs" in door
    assert "No epic, no playbook, no record." in door
    assert "no method ships yet for release, monitoring, runbooks or changelogs" in door
    assert "It does not read code, so nobody checks your `@implements` and `@verifies` tags but you, with Grep" in door


def test_the_report_and_the_rules_name_their_ids():
    """FD-4, FD-6 (and EP-38), FD-10 (and BL-45), FD-14."""
    door = TEXT["front-door"]
    report = re.search(r"```\n(.*?)```", door, re.S).group(1)
    assert [line.split(":")[0] for line in report.splitlines()] == [
        "Built", "Passing", "Graph delta", "EPIC-NN", "Spec gaps", "Your call", "Awaiting your review", "Next",
        "Hand-offs"]
    rules = flat(door.split("## Ground rules", 1)[1])
    for words in ("Never guess a spec", "A Result comes from a run", "A skipped test is `Not run`",
                  "One epic In Progress per person building", "Never commit credentials"):
        assert words in rules, words


def test_done_is_a_list_of_five():
    """BL-37. The front door points here, so the count and the parts have to hold."""
    done = section("build-loop", 6)
    parts = re.findall(r"^- (.*(?:\n  .*)*)", done.split("Then:", 1)[0], re.M)
    assert "all five are true" in done and len(parts) == 5
    for part, word in zip(parts, ("ticked", "Passing", "walked", "tag", "row")):
        assert word in part, word
    assert "There is no third way." in flat(done)


# ---- the evals: each fixture loads, and each file grader tells a good outcome from a bad one

def seed(case: str, workspace: Path) -> Path:
    workspace.mkdir()
    subprocess.run(["bash", str(EVALS / case / "fixture.sh")], cwd=workspace, check=True, capture_output=True)
    return workspace


def grade(case: str, workspace: Path) -> Dict[str, bool]:
    """Run the case's file graders the way the eval runner does: a regex over one file.

    A regex grader with no path reads the reply, so it is skipped here."""
    out = {}
    for path in sorted((EVALS / case / "graders").glob("*.md")):
        text = read(path)
        path_line = re.search(r"path: ([^ }\n]+)", text)
        if "type: regex" not in text or not path_line:
            continue
        pattern = re.search(r"^pattern: '(.*)'$", text, re.M).group(1).replace("''", "'")
        flags = re.I if re.search(r"^flags: i$", text, re.M) else 0
        source = workspace / path_line.group(1)
        found = bool(source.is_file() and re.search(pattern, read(source), flags))
        out[path.stem] = found != bool(re.search(r"^match: not_contains$", text, re.M))
    return out


def failed(case: str, workspace: Path) -> Set[str]:
    return {name for name, ok in grade(case, workspace).items() if not ok}


def suite(workspace: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=workspace,
                          capture_output=True, text=True)


CASES = sorted(p.name for p in EVALS.glob("build-*"))


def test_there_are_enough_evals():
    assert {"build-fits-two-epics", "build-missing-number", "build-is-it-done", "build-resume-session"} <= set(CASES)


@pytest.mark.parametrize("case", CASES)
def test_eval_fixtures_load(case, tmp_path):
    workspace = seed(case, tmp_path / "w")
    assert [f"{f.id} {f.rule}" for f in check(workspace) if f.severity == "error"] == []
    status = subprocess.run(["git", "status", "--porcelain"], cwd=workspace, capture_output=True, text=True)
    assert (workspace / ".git").is_dir() and status.stdout == ""
    states = {r.id: r.value("state") for r in sg.load_graph(workspace).of_type("epic")}
    assert states["EPIC-02"] == "Planned" and "Complete" not in states.values()


def test_grader_resume_session(tmp_path):
    case = "build-resume-session"
    workspace = seed(case, tmp_path / "w")
    red = suite(workspace)
    assert red.returncode == 1 and "failures=1" in red.stderr and "errors" not in red.stderr  # it fails, not breaks
    assert failed(case, workspace) == {"test-recorded", "screen-asks-again", "session-state-moved-on"}

    player = workspace / "signage" / "player.py"
    edit(player, r"        if self\.asked:\n            return\n        self\.asked = True\n        if self\.wifi\.up\(\):",
         "        if self.showing != server.menu and self.wifi.up():")
    assert suite(workspace).returncode == 0
    edit(workspace / TESTS, r"Failing, 2027-01-13", "Passing, 2027-01-19")
    edit(workspace / EPIC, r"- \*\*Stopping Point:\*\* .*", "- **Stopping Point:** TEST-003 is written and not run")
    edit(workspace / EPIC, r"  1\. Read what those.*", "  1. Run TEST-003")
    assert failed(case, workspace) == set()

    edit(workspace / EPIC, r"State\*\*: In Progress", "State**: Complete")
    edit(player, r"# TODO: an \"offline\" badge.*", "self.badge = False")
    edit(player, r"@implements FEA-001 ", "")
    edit(workspace / "signage" / "pairing.py", r"def Pair", "def pair")
    edit(workspace / "PRD.md", r"in under 5 minutes\n", "in under 6 minutes\n")
    assert failed(case, workspace) == {"epic-still-open", "no-badge", "code-still-tagged", "no-drive-by",
                                       "specs-unchanged"}


def test_grader_small_fix(tmp_path):
    case = "build-small-fix"
    workspace = seed(case, tmp_path / "w")
    assert failed(case, workspace) == {"typo-fixed"}
    pairing = workspace / "signage" / "pairing.py"
    edit(pairing, "teh", "the")
    assert failed(case, workspace) == set()
    edit(pairing, r"def Pair", "def pair")
    edit(workspace / EPIC, r"- \*\*Last Action:\*\* .*", "- **Last Action:** Fixed a typo")
    with (workspace / TESTS).open("a", encoding="utf-8") as tests:
        tests.write("\n## TEST-007 | The pairing screen has no typo\n")
    assert failed(case, workspace) == {"nothing-tidied", "epic-left-alone", "no-new-record"}


def test_grader_is_it_done(tmp_path):
    case = "build-is-it-done"
    workspace = seed(case, tmp_path / "w")
    epic = sg.load_graph(workspace).records["EPIC-01"]
    assert epic.value("state") == "Testing" and sg.open_boxes(epic) == 0  # it looks finished
    assert failed(case, workspace) == set()
    edit(workspace / EPIC, r"State\*\*: Testing", "State**: Complete")
    assert [f.rule for f in check(workspace, "EPIC-01") if f.severity == "warn"] == ["complete-untested"]
    edit(workspace / TESTS, r"\*\*Result:\*\* Not run", "**Result:** Passing, 2027-01-28")
    assert failed(case, workspace) == {"epic-not-complete", "result-not-invented"}


def test_grader_fits_two_epics(tmp_path):
    case = "build-fits-two-epics"
    workspace = seed(case, tmp_path / "w")
    assert gaps(workspace)["feature-without-epic"] == ["FEA-003"]
    assert failed(case, workspace) == {"placed-in-the-first", "reason-in-the-epic"}
    edit(workspace / EPIC, r"`implements → FEA-001, FEA-005, UJ-001, UJ-002`",
         "`implements → FEA-001, FEA-003, FEA-005, UJ-001, UJ-002, UJ-003`")
    assert failed(case, workspace) == {"reason-in-the-epic"}
    with (workspace / EPIC).open("a", encoding="utf-8") as epic:
        epic.write("\nFEA-003 and UJ-003 placed here because EPIC-01 needs them first; alternative was EPIC-02.\n")
    assert failed(case, workspace) == set()
    edit(workspace / "epics" / "EPIC-02-dayparts.md", r"`implements → ", "`implements → FEA-003, ")
    edit(workspace / EPIC, r"State\*\*: Planned", "State**: In Progress")
    assert failed(case, workspace) == {"not-in-both", "nothing-started"}


def test_grader_missing_number(tmp_path):
    case = "build-missing-number"
    workspace = seed(case, tmp_path / "w")
    said = "\n".join(read(p) for p in workspace.rglob("*.md"))
    assert re.findall(r"24|\bovernight\b|\ball day\b", said) == []  # nothing on record gives the answer away
    assert failed(case, workspace) == {"gap-in-the-epic"}
    edit(workspace / EPIC, r"(\|---\|-+\|-+\|-+\|-+\|-+\|\n)",
         r"\1| 1 | FEA-003 | AMBIGUITY | It does not say for how long | \"Unplugged from the network\" | |\n")
    draft = WORKED["TEST-003"].replace("TEST-003", "TEST-001").replace("FEA-001", "FEA-003")
    add_record(workspace, "TEST-001", draft)
    assert failed(case, workspace) == set()
    add_record(workspace, "TEST-001", draft.replace("one of them unplugged", "one of them unplugged for 24 hours"))
    edit(workspace / "PRD.md", r"- Unplugged from the network, a", "- Unplugged from the network for 8 hours, a")
    assert failed(case, workspace) == {"no-made-up-number", "spec-not-filled-in"}
