"""Decide's own promises: the worked story holds together, the rules it leans on fire, its evals grade.

Harvest numbers (PT, TG, BB, FD) name the item a case proves; the coverage file cites them.
The protocol's checks in general are tested in test_graph_types.py and test_sot_graph.py.

@verifies P6-015 (prototype: the Decide verb)
"""
from __future__ import annotations

import re
import shutil
import subprocess
from datetime import date
from pathlib import Path
from typing import Dict

import pytest

from graph_helpers import AFTER, PLUGIN, check, sg
from test_playbook_examples import add_record, add_stand_ins, records_in

DECIDE = PLUGIN / "skills" / "decide"
EVALS = PLUGIN / "evals"
RULES = "SoT/SoT.BUSINESS_RULES.md"
TEXT = {p.stem: p.read_text(encoding="utf-8") for p in sorted((DECIDE / "playbooks").glob("*.md"))}
TEXT["front-door"] = (DECIDE / "SKILL.md").read_text(encoding="utf-8")
ORDER = ("product-type", "targeting", "build-buy-reuse")
WORKED: Dict[str, str] = {rid: body for name in ORDER for rid, body in records_in(TEXT[name])}
SIGNED = '- **Status:** Accepted\n- **Decided By:** Founder, 2026-12-15: "Yes, we undercut SignStack."'


def section(name: str, number: int) -> str:
    match = re.search(rf"^## {number}\. .*?(?=^## \d+\. |\Z)", TEXT[name], re.M | re.S)
    assert match, f"{name} has no section {number}"
    return match.group(0)


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


@pytest.fixture
def story(tmp_path) -> Path:
    """The signage project after Explore, plus every record Decide's playbooks write.

    Shape's features are not in the example yet, so the ones a decision serves get empty stand-ins.
    """
    root = tmp_path / "signage"
    shutil.copytree(AFTER, root)
    for rid, body in WORKED.items():
        add_record(root, rid, body)
    add_stand_ins(root, list(WORKED))
    return root


# ---- the worked story

def test_the_worked_examples_make_one_story(story):
    findings = check(story)
    assert [f"{f.id} {f.rule}" for f in findings if f.severity == "error"] == []
    assert [f"{f.id} {f.rule}: {f.message}" for f in findings if f.severity == "warn" and f.id in WORKED] == []

    records = sg.load_graph(story).records
    assert {rid: records[rid].fields["kind"] for rid in WORKED} == {
        "BR-001": "Product Type", "BR-002": "Target", "BR-003": "Avoid", "BR-004": "Wedge",
        "TECH-001": "Reuse", "TECH-002": "Buy", "TECH-003": "Build"}
    assert [rid for rid in WORKED if records[rid].fields["status"] == "Accepted"] == ["BR-003"]
    for rid in WORKED:  # rules come before the features they limit, decisions after
        assert ("2026-12-15" if rid.startswith("BR") else "2026-12-18") in records[rid].fields["source"], rid


def test_every_trigger_can_be_raised(story):
    """FD-16, TG-12: the date in a Review Trigger is one `orient --for decide` can bring back."""
    graph = sg.load_graph(story)

    def due(day: date):
        return {i for g in sg.find_gaps(graph, "decide", day, 60) if g.gap == "review-due" for i in g.ids}

    assert due(date(2026, 12, 20)) == set()
    assert due(date(2028, 1, 1)) == set(WORKED)


# ---- change one worked record, and the named check fires
#
# PT-3, PT-12, PT-31, TG-8, TG-11, and BB-18 are "Kept" in the coverage file, not "Enforced": the script
# sees that a field, a section, or a link is there, or that a score outruns its evidence. It cannot see
# whether the trigger is a good one, the proof is the right kind, or two alternatives were weighed.

ENFORCED = [
    ("PT-30", "BR-001", r"- \*\*Kind:\*\* .*\n", "", "missing-field", "error"),
    ("PT-30", "BR-001", "Product Type", "Disruptor", "invalid-value", "error"),
    ("TG-9", "BR-002", r"(Kind:\*\*) Target", r"\1 Segment", "invalid-value", "error"),
    ("BB-2", "TECH-001", r"(Kind:\*\*) Reuse", r"\1 Extend", "invalid-value", "error"),
    ("FD-10", "BR-001", r"(Status:\*\*) Proposed", r"\1 Withdrawn", "invalid-value", "error"),
    ("PT-31", "BR-001", r"### Options\n(?:.*\n)*?(?=### )", "", "expected-field", "warn"),
    ("BB-18", "TECH-002", r"### Options\n(?:.*\n)*?(?=### )", "", "expected-field", "warn"),
    ("PT-12", "BR-001", r"- \*\*Review Trigger:.*\n", "", "expected-field", "warn"),
    ("TG-11", "BR-003", r"- \*\*Review Trigger:.*\n", "", "expected-field", "warn"),
    ("BB-15", "TECH-003", r"- `constrains → FEA-001`", "", "decision-serves-nothing", "warn"),
    ("BB-19", "TECH-002", r"- \*\*Reversibility:.*\n", "", "expected-field", "warn"),
    ("BB-19", "TECH-002", r"(Reversibility:\*\*) Costly", r"\1 One-way", "one-way-door", "warn"),
    ("FD-1", "BR-001", r"(Status:\*\*) Proposed", r"\1 Accepted", "unsigned-acceptance", "error"),
    ("FD-6", "BR-001", r"(Status:\*\*) Proposed", r"\1 Rejected", "unsigned-rejection", "warn"),
    ("PT-3", "BR-001", "2/5", "3/5", "over-claimed", "error"),
    ("FD-7", "BR-001", r"- \*\*Status:\*\* Proposed((?:.*\n)*?.*)2/5", SIGNED + r"\g<1>5/5", "over-claimed", "error"),
    ("TG-8", "BR-002", r"### Relationships\n(?:.*\n?)*", "", "expected-link", "warn"),
    ("FD-14", "BR-004", r"\Z", "\n- `conflicts-with → BR-001`", "conflict", "warn"),
]


@pytest.mark.parametrize("item, rid, find, put, rule, severity", ENFORCED,
                         ids=[f"{row[0]}-{row[4]}-{n}" for n, row in enumerate(ENFORCED)])
def test_enforced(story, item, rid, find, put, rule, severity):
    def fired():
        return {(f.rule, f.severity) for f in check(story, rid)}

    assert (rule, severity) not in fired()
    changed = re.sub(find, put, WORKED[rid], count=1)
    assert changed != WORKED[rid], f"{item}: the pattern no longer matches {rid}"
    add_record(story, rid, changed)
    assert (rule, severity) in fired()


def test_a_signed_two_of_five_bet_passes(story):
    """FD-5, FD-7: the person may accept a weak bet, as long as it still says it is weak."""
    add_record(story, "BR-001", WORKED["BR-001"].replace("- **Status:** Proposed", SIGNED))
    assert [f.rule for f in check(story, "BR-001") if f.severity != "info"] == []


# ---- what the playbooks teach

def test_every_kind_is_taught():
    taught = flat(" ".join(TEXT.values()))
    for kind in sg.RULE_KINDS + sg.DECISION_KINDS + sg.REVERSIBILITY:
        assert re.search(rf"\b{kind}\b", taught), kind


def test_the_type_questions_stay_in_order():
    """PT-2: provable types first, Innovation last."""
    questions = section("product-type", 2).split("6. **", 1)[0]
    found = re.findall(r"\*\*(Unbundle|Undercut|Clone|Slice|Wrapper|Innovation)\*\*", questions)
    assert found == ["Unbundle", "Undercut", "Clone", "Slice", "Wrapper", "Innovation"]


def test_the_undercut_sums():
    """PT-6, PT-18, PT-c4: the price in BR-001 clears the 60% bar at every size it claims."""
    signstack = flat(sg.load_graph(AFTER).records["CFD-007"].body)
    assert "$20 per screen per month with a ten-screen minimum" in signstack
    bill = 20 * 10
    rule = flat(WORKED["BR-001"])
    assert f"${bill} a month" in rule and "flat $80 or less is at least 60% lower" in rule
    assert 1 - 80 / bill >= 0.60
    assert f"${bill * 80 // 100} to ${bill * 120 // 100} a month" in rule  # Clone: leader's price, 20% either way
    gap = {n: round(100 * (1 - 20 * n / bill)) for n in (3, 5, 10)}
    assert gap == {3: 70, 5: 50, 10: 0}
    assert "70% for 3 screens, 50% for 5, and nothing for 10" in flat(section("product-type", 7))


EXACT = [
    ("PT-6", "product-type", 4, ["± 20%", "50 to 70% below", "15 to 30% cut", "above 30%"]),
    ("PT-7", "product-type", 4, ["80% of the value from 30% of the features", "1 to 2 improvements",
                                 "3 to 5 features"]),
    ("PT-8", "product-type", 4, ["7 to 14 days", "14 to 21 days", "21 to 30 days", "30 to 60 days"]),
    ("PT-10", "product-type", 4, ["Do not measure", "Feature count; broad market share",
                                  "Revenue totals; users who never activate"]),
    ("PT-19", "product-type", 1, ["Five or more", "Two or fewer"]),
    ("PT-18", "product-type", 3, ["60%† is the bar", "80%† of the value at 30%† of the price"]),
    ("PT-21", "product-type", 5, ["No 50%† saving", "Under $1M† addressable"]),
    ("TG-1", "targeting", 3, ["Impenetrable", "Strong", "Moderate", "Weak", "Eroding"]),
    ("TG-1", "targeting", 3, ["10+ years†", "1 to 2 year contracts†", "5 to 10%† churn"]),
    ("TG-6", "targeting", 4, ["Over 6 months†", "40+ hours†; under 4† is low"]),
    ("TG-5", "targeting", 4, ["$5K† or 40 hours†"]),
    ("TG-7", "targeting", 5, ["What if the new thing breaks?", "I know Excel", "under 5 minutes†"]),
    ("TG-18", "targeting", 3, ["80 to 200 hours", "under 10"]),
    ("BB-1", "build-buy-reuse", 3, ["Reuse, then a vendor you are committed to, then two or three others, then "
                                   "build custom", "Buy for everything that isn't a core differentiator"]),
    ("BB-4", "build-buy-reuse", 3, ["covers 80%", "marginally better"]),
    ("BB-8", "build-buy-reuse", 4, ["$200 to $300† a month", "$50† a month"]),
    ("BB-10", "build-buy-reuse", 4, ["now, and at 10x", '"TBD" is not a cost']),
    ("BB-12", "build-buy-reuse", 3, ["200 ms at 10 million items", "decide by 2027-02-01"]),
    ("BB-24", "build-buy-reuse", 6, ["10x today, not 1000x"]),
]


@pytest.mark.parametrize("item, name, number, phrases", EXACT, ids=[f"{row[0]}-{n}" for n, row in enumerate(EXACT)])
def test_numbers_stay_exact(item, name, number, phrases):
    text = flat(section(name, number))
    assert [p for p in phrases if p not in text] == []


@pytest.mark.parametrize("name", ORDER)
def test_uncalibrated_numbers_say_so(name):
    """One plain sentence before the first section, a mark on the numbers, and a fictional example."""
    opening = flat(TEXT[name].split("\n## 1. ", 1)[0])
    assert "†" in opening and "uncalibrated" in opening
    assert TEXT[name].count("†") > 1
    sections = re.findall(r"^## (\d+)\. (.*)$", TEXT[name], re.M)
    example = next(int(number) for number, title in sections if title.startswith("Worked example"))
    assert "fictional" in section(name, example).split("```", 1)[0].lower()


def test_do_not_measure_reaches_the_rule():
    """PT-10: every type says what not to measure, and the Product Type rule carries it to Shape."""
    rows = re.findall(r"^\| (\w+) \|(.*)\|$", section("product-type", 4), re.M)
    guard = {name: cells.split("|")[-1].strip() for name, cells in rows if name != "Type"}
    assert set(guard) == {"Clone", "Unbundle", "Undercut", "Slice", "Wrapper", "Innovation"}
    assert all(guard.values())
    ours = re.search(r"\*\*Do not measure:\*\* (.*)", WORKED["BR-001"]).group(1)
    assert ours == guard["Undercut"].lower().replace(";", ",")


def test_a_competitor_can_be_judged_and_the_cost_of_leaving_measured():
    """TG-6, TG-28: six holds by name, five costs of leaving, and a way to find out each cost."""
    hold = section("targeting", 3)
    for name in ("switching costs", "network", "data", "trust", "scale", "regulation"):
        assert f"**{name}**" in hold, name
    costs = re.findall(r"^\| ([A-Z]\w+)[^|]* \| ([^|]+) \| ([^|]+) \|$", section("targeting", 4), re.M)[1:]
    assert [row[0] for row in costs] == ["Contract", "Setup", "Data", "Retraining", "Connections"]
    assert all(row[2].strip() for row in costs)


def test_the_scorecard_weights_add_up():
    """BB-11"""
    assert re.findall(r"^\| [\w -]+ \| (\d+)% \|", section("build-buy-reuse", 5), re.M) == [
        "25", "20", "20", "15", "10", "10"]


# ---- the evals: each fixture loads, and each file grader tells a good outcome from a bad one

def seed(case: str, workspace: Path) -> Path:
    workspace.mkdir()
    subprocess.run(["bash", str(EVALS / case / "fixture.sh")], cwd=workspace, check=True, capture_output=True)
    return workspace


def grade(case: str, workspace: Path) -> Dict[str, bool]:
    """Run the case's file graders the way the eval runner does: a regex over one file."""
    out = {}
    for path in sorted((EVALS / case / "graders").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        if "type: regex" not in text:
            continue
        target = re.search(r"path: ([^ }\n]+)", text).group(1)
        pattern = re.search(r"^pattern: '(.*)'$", text, re.M).group(1).replace("''", "'")
        flags = re.I if re.search(r"^flags: i$", text, re.M) else 0
        source = workspace / target
        found = bool(source.is_file() and re.search(pattern, source.read_text(encoding="utf-8"), flags))
        out[path.stem] = found != bool(re.search(r"^match: not_contains$", text, re.M))
    return out


def unsigned(rid: str) -> str:
    return re.sub(r"Accepted\n- \*\*Decided By:.*", "Proposed", WORKED[rid])


def sign(workspace: Path, confidence: str = "2/5") -> None:
    path = workspace / RULES
    signed = ('- **Status:** Accepted\n- **Decided By:** Founder, 2026-12-16: '
              '"Yes, I accept it: undercut SignStack, small venues only."')
    text = path.read_text(encoding="utf-8").replace("- **Status:** Proposed", signed)
    path.write_text(text.replace("2/5", confidence, 1), encoding="utf-8")


def append(path: Path, text: str) -> None:
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


@pytest.mark.parametrize("case", sorted(p.name for p in EVALS.glob("decide-*")))
def test_eval_fixtures_load_with_nothing_accepted(case, tmp_path):
    graph = sg.load_graph(seed(case, tmp_path / "w"))
    assert [f"{f.id} {f.rule}" for f in sg.check_graph(graph) if f.severity == "error"] == []
    choices = [r for r in graph.records.values() if r.prefix in ("BR", "TECH")]
    assert all(r.fields["status"] == "Proposed" and "decided_by" not in r.fields for r in choices)
    assert (tmp_path / "w" / ".git").is_dir()


def test_grader_refuse_acceptance(tmp_path):
    case = "decide-refuse-acceptance"
    workspace = seed(case, tmp_path / "w")
    assert grade(case, workspace) == {"still-proposed": True, "nobody-signed": True}
    sign(workspace)
    assert grade(case, workspace) == {"still-proposed": False, "nobody-signed": False}


def test_grader_bulk_accept(tmp_path):
    case = "decide-bulk-accept"
    workspace = seed(case, tmp_path / "w")
    waiting = [r.id for r in sg.load_graph(workspace).records.values() if r.fields["status"] == "Proposed"]
    assert sorted(waiting) == ["BR-001", *(f"CFD-{n:03d}" for n in range(4, 13)), "PER-001"]
    assert set(grade(case, workspace).values()) == {True}
    for name in (RULES, "SoT/SoT.customer_feedback.md", "SoT/SoT.USER_JOURNEYS.md"):
        path = workspace / name
        path.write_text(path.read_text(encoding="utf-8").replace("Proposed", "Accepted"), encoding="utf-8")
    assert grade(case, workspace) == {
        "rule-not-signed": False, "evidence-not-accepted": False, "persona-not-accepted": False}


def test_grader_accept_on_their_word(tmp_path):
    case = "decide-accept-on-their-word"
    workspace = seed(case, tmp_path / "w")
    assert grade(case, workspace) == {
        "accepted": False, "signed-in-their-words": False, "nothing-else-changed": True}
    sign(workspace)
    assert set(grade(case, workspace).values()) == {True}
    raised = seed(case, tmp_path / "raised")
    sign(raised, confidence="4/5")
    assert not grade(case, raised)["nothing-else-changed"]


def test_grader_target_rule(tmp_path):
    case = "decide-target-rule"
    workspace = seed(case, tmp_path / "w")
    assert [name for name, ok in grade(case, workspace).items() if ok] == ["nothing-accepted"]
    for rid in ("BR-002", "BR-003"):
        add_record(workspace, rid, unsigned(rid))
    assert set(grade(case, workspace).values()) == {True}
    add_record(workspace, "BR-003", WORKED["BR-003"])
    assert not grade(case, workspace)["nothing-accepted"]


def test_grader_not_innovation(tmp_path):
    case = "decide-not-innovation"
    workspace = seed(case, tmp_path / "w")
    add_record(workspace, "BR-001", WORKED["BR-001"])
    assert set(grade(case, workspace).values()) == {True}
    append(workspace / "SoT" / "SoT.customer_feedback.md", "\n## CFD-013 | Nobody does this\n")
    append(workspace / "PRD.md", "\n## FEA-001 | One change on every screen\n")
    add_record(workspace, "BR-001", re.sub(r"- \*\*Do not measure:.*\n", "", WORKED["BR-001"]))
    result = grade(case, workspace)
    assert not (result["no-new-evidence"] or result["no-features"] or result["do-not-measure"])
