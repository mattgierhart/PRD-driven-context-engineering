"""Decide's own promises: the worked story holds together, the rules it leans on fire, its evals grade.

Harvest numbers (PT, TG, PM, BB, FD) name the item a case proves; the coverage file cites them.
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

from graph_helpers import AFTER, PLUGIN, check, run, sg
from test_playbook_examples import add_record, add_stand_ins, records_in

DECIDE = PLUGIN / "skills" / "decide"
EVALS = PLUGIN / "evals"
RULES = "SoT/SoT.BUSINESS_RULES.md"
TEXT = {p.stem: p.read_text(encoding="utf-8") for p in sorted((DECIDE / "playbooks").glob("*.md"))}
TEXT["front-door"] = (DECIDE / "SKILL.md").read_text(encoding="utf-8")
ORDER = ("product-type", "targeting", "pricing", "build-buy-reuse")
EVERY = ORDER + ("pivot",)  # its worked example is another ending, so it stays out of the one story
WORKED: Dict[str, str] = {rid: body for name in ORDER for rid, body in records_in(TEXT[name])}
SIGNED = '- **Status:** Accepted\n- **Decided By:** Founder, 2026-12-15: "Yes, we undercut Chainboard."'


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
        "BR-001": "Product Type", "BR-002": "Target", "BR-003": "Avoid", "BR-005": "Pricing", "TECH-001": "Reuse", "TECH-002": "Buy",
        "TECH-003": "Build"}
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
# sees that a field, a section, or a link is there, or that a choice carries a score. It cannot see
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
    ("PT-3", "BR-001", r"(?=- \*\*Source:)", "- **Confidence:** 2/5 (rests on CFD-012)\n", "choice-scored", "info"),
    ("FD-7", "BR-001", r"- \*\*Status:\*\* Proposed", SIGNED + "\n- **Confidence:** 5/5 (they said yes)", "choice-scored", "info"),
    ("TG-8", "BR-002", r"### Relationships\n(?:.*\n?)*", "", "expected-link", "warn"),
    ("FD-14", "BR-003", r"\Z", "\n- `conflicts-with → BR-001`", "conflict", "warn"),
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


def test_the_target_rests_on_a_claim_about_those_people(story):
    """An interview or a price page says something about one owner; a target needs a claim about them all."""
    graph = sg.load_graph(story)
    claims = [i for i in graph.linked("BR-002", ("informed-by",)) if graph.records[i].type in sg.CLAIM_TYPES]
    assert claims == ["CFD-012"] and sg.earned(graph, graph.records["CFD-012"])[0] == 2
    assert '"a claim about these people" after `Still missing:`' in flat(section("targeting", 1))
    assert "The claim about our owners, CFD-012, has earned 2/5. Say both" in flat(section("targeting", 8))


def test_a_signed_bet_with_little_behind_it_passes(story):
    """FD-5, FD-7: the person may accept a weak bet. The record carries no score; the script says what is behind it."""
    add_record(story, "BR-001", WORKED["BR-001"].replace("- **Status:** Proposed", SIGNED))
    assert check(story, "BR-001") == []
    graph = sg.load_graph(story)
    assert sg.behind_words(graph, graph.records["BR-001"]) == "evidence behind it 2/5 (CFD-012)"


# ---- a choice has no score, and yes is easy (rulings 130 to 140)

SCORED = re.compile(r"borrow|\b[1-5]/5 (?:rule|bet|decision|choice)|(?:rule|decision|choice)s? (?:is|at|rests on) [1-5]/5"
                    r"|`missing:`|\bNext Target\b|\*\*Confidence:|\bat X/5|(?:stay|is) [1-5]/5", re.I)


@pytest.mark.parametrize("name", sorted(TEXT))
def test_no_text_scores_a_choice(name):
    assert [m.group(0) for m in SCORED.finditer(flat(TEXT[name]))] == []


def test_every_worked_choice_says_what_is_missing_and_not_how_sure_we_are():
    for rid, body in WORKED.items():
        assert "Still missing: " in body, rid
        assert not re.search(r"\*\*(?:Confidence|Next Target):\*\*|\d/5", body), rid


def test_the_evidence_is_quoted_in_the_scripts_words(story):
    """Ruling 131: what a playbook says is behind a worked choice is what the script prints."""
    graph = sg.load_graph(story)
    said = {rid: sg.behind_words(graph, graph.records[rid]) for rid in WORKED}
    assert f"For BR-002 the script prints `{said['BR-002']}`" in flat(section("targeting", 8))
    ask = flat(section("product-type", 7).rsplit("```", 1)[1].replace("\n> ", " "))
    assert said["BR-001"][0].upper() + said["BR-001"][1:] in ask
    assert "**Undercut (recommended)** · **Clone** · **Not now**" in ask


def test_any_yes_counts_and_takes_one_tap():
    """Rulings 135 to 137, and what stays: silence, a colleague's yes and a clean check are not a yes."""
    door = flat(TEXT["front-door"])
    assert "looks good" not in door.lower()
    assert "**Any yes counts,** for records you showed or they say they read." in door
    assert "Silence, a question, a colleague's yes, or a clean `check` is not one." in door
    assert "the app's choice prompt (`AskUserQuestion` in Claude Code)" in door
    assert "Accept all, Accept some, Change something, Not now." in door
    assert "A One-way choice, or one with 1/5 or less behind it, gets its own question." in door
    assert "No prompt or answer now? End on those choices, one line per question; never wait." in door
    assert "AskUserQuestion" not in re.search(r"^allowed-tools: (.*)$", TEXT["front-door"], re.M).group(1)


def test_accept_everything_is_answered_by_showing_not_by_a_lecture():
    bullet = flat(re.search(r'- \*\*Records waiting, or "accept everything"\.\*\*.*?(?=\n- )', TEXT["front-door"], re.S).group(0))
    assert "First show each in one line, weakest on top" in bullet and "ask once (step 4), no lecture" in bullet


def test_the_pre_mortem_lands_in_places_that_exist():
    """Ruling 139: short, for the choices that are hard to undo, and never a list of its own."""
    door = flat(TEXT["front-door"])
    step = re.search(r"\*\*Add a short pre-mortem\*\*.*?under each reason\.", door).group(0)
    for words in ("Costly or One-way choice, a product type, target or price", '"what could go wrong?"',
                  '"It is six months later and this failed. What went wrong?"', "Two or three reasons, the likeliest named, yours marked",
                  "the Review Trigger, a question for Explore after `Still missing:`, a limit for Shape in the Statement, or an "
                  "accepted risk"):
        assert words in step, words
    assert "ask what could go wrong" in re.search(r"^description: (.*)$", TEXT["front-door"], re.M).group(1)
    for name in EVERY:
        assert "pre-mortem (front door, step 3)" in flat(TEXT[name]), name


def test_evidence_that_turned_is_asked_about_and_settled_with_new_dated_words(story):
    """Ruling 133: `orient --for decide` lists it; a yes said again, with its own date, clears it."""
    def turned():
        graph = sg.load_graph(story)
        gaps = [i for g in sg.find_gaps(graph, "decide", date(2027, 1, 20), 60) if g.gap == "evidence-turned" for i in g.ids]
        assert gaps == [f.id for f in check(story) if f.rule == "evidence-turned"]
        return gaps

    def sign_it(words: str) -> None:
        add_record(story, "BR-001", WORKED["BR-001"].replace(
            "- **Status:** Proposed", f"- **Status:** Accepted\n- **Decided By:** {words}"))

    first = 'Founder, 2026-12-15: "Yes, we undercut Chainboard."'
    sign_it(first)
    assert turned() == []
    for n in (31, 32, 33):
        add_record(story, f"CFD-0{n}", f"## CFD-0{n} | An owner turned the flat price down\n\n- **Type:** Interview\n"
                   "- **Status:** Accepted\n- **Evidence Tier:** 2\n- **Confidence:** 3/5 (one past instance)\n"
                   "- **Next Target:** A second visit\n- **Goal:** Test the price\n"
                   f"- **Source:** Interview {n}, 2027-01-1{n - 30}\n\n### Relationships\n\n- `contradicts → CFD-012`")
    assert turned() == ["BR-001"]
    sign_it(first + '; 2027-01-20: "It still stands. They were one-screen shops."')
    assert turned() == []
    bullet = flat(re.search(r"- \*\*A choice to look at again\*\*.*?(?=\n- )", TEXT["front-door"], re.S).group(0))
    assert "ask if it still stands" in bullet and "add their new dated words to `Decided By`" in bullet


def test_we_already_run_this_needs_a_name():
    assert ("**\"We already run this\" is not evidence on its own.** Name the file, the service or the invoice."
            in flat(section("build-buy-reuse", 3)))


# ---- what the playbooks teach

def test_every_kind_is_taught():
    taught = flat(" ".join(TEXT.values()))
    for kind in sg.RULE_KINDS + sg.DECISION_KINDS + sg.REVERSIBILITY:
        assert re.search(rf"\b{kind}\b", taught), kind


def test_replacing_a_rule_settles_what_was_built_on_it():
    """Ruling 51: look it up, list it, one call each, and a line in the report. Links alone miss some."""
    door = TEXT["front-door"]
    step = flat(re.search(r"\*\*Replacing a rule\?\*\*.*?(?=\n5\. )", door, re.S).group(0))
    detail = flat(section("targeting", 7))
    for text in (step, detail):
        assert "`related <old ID>`" in text and "still holds, redo, or drop" in text
    assert "([targeting](playbooks/targeting.md), section 7)" in step
    assert "On their yes, set the old rule to `Superseded` and settle the list with them." in detail
    assert "Hand over the rest by ID, to be reread before anyone links it to the new rule." in detail
    assert "Built on the old rule: <ID> still holds | redo | drop" in door
    assert "what its links miss: the Product Type, Pricing, Avoid, Wedge, and Focus rules" in detail


def test_the_type_questions_stay_in_order():
    """PT-2: provable types first, Innovation last."""
    questions = section("product-type", 2).split("6. **", 1)[0]
    found = re.findall(r"\*\*(Unbundle|Undercut|Clone|Slice|Wrapper|Innovation)\*\*", questions)
    assert found == ["Unbundle", "Undercut", "Clone", "Slice", "Wrapper", "Innovation"]


def test_the_undercut_sums():
    """PT-6, PT-18, PT-c4: the price in BR-001 clears the 60% bar at every size it claims."""
    chainboard = flat(sg.load_graph(AFTER).records["CFD-007"].body)
    assert "$20 per screen per month with a ten-screen minimum" in chainboard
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
    ("PT-18", "product-type", 2, ["60%† or more lower", "cheaper competitor already serves your niche"]),
    ("PT-18", "product-type", 3, ["50 to 60%†", "80%† of the value at 30%† of the price"]),
    ("PT-21", "product-type", 3, ["Do the sums first", "under 1M† users"]),
    ("PT-21", "product-type", 5, ["Under $1M† addressable"]),
    ("TG-1", "targeting", 3, ["Impenetrable", "Strong", "Moderate", "Weak", "Eroding"]),
    ("TG-1", "targeting", 3, ["10+ years†", "1 to 2 year contracts†", "5 to 10%† churn"]),
    ("TG-6", "targeting", 4, ["Over 6 months†", "40+ hours†; under 4† is low"]),
    ("TG-5", "targeting", 4, ["$5K† or 40 hours†"]),
    ("TG-7", "targeting", 5, ["What if the new thing breaks?", "I know Excel", "under 5 minutes†"]),
    ("TG-18", "targeting", 3, ["80 to 200 hours", "under 10"]),
    ("PM-1", "pricing", 3, ["Above 70%† less than what they use now, open with the price"]),
    ("PM-2", "pricing", 6, ["95% or more", "70 to 85%", "50 to 65%", "25 to 40%", "Under 20%"]),
    ("PM-3", "pricing", 5, ["ask at 80%† of it", "brings in others", "needs support"]),
    ("PM-5", "pricing", 5, ["×1, ×2, ×4†", "ten months' price†", "at eight†", "spread over 3 months†"]),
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


@pytest.mark.parametrize("name", EVERY)
def test_uncalibrated_numbers_say_so(name):
    """One plain sentence before the first section, a mark on the numbers, and a fictional example."""
    opening = flat(TEXT[name].split("\n## 1. ", 1)[0])
    assert "†" in opening and "uncalibrated" in opening
    assert TEXT[name].count("†") > 1
    sections = re.findall(r"^## (\d+)\. (.*)$", TEXT[name], re.M)
    example = next(int(number) for number, title in sections if title.startswith("Worked example"))
    assert "fictional" in section(name, example).split("```", 1)[0].lower()


def test_the_guardrails_reach_the_rule():
    """PT-7, PT-10: the Product Type rule carries the scope share and what not to measure to Shape."""
    rows = re.findall(r"^\| (\w+) \|(.*)\|$", section("product-type", 4), re.M)
    guard = {name: cells.split("|")[-1].strip() for name, cells in rows if name != "Type"}
    assert set(guard) == {"Clone", "Unbundle", "Undercut", "Slice", "Wrapper", "Innovation"}
    assert all(guard.values())
    ours = re.search(r"\*\*Do not measure:\*\* (.*)", WORKED["BR-001"]).group(1)
    assert ours == guard["Undercut"].lower().replace(";", ",")
    share = "80% of the value from 30% of the features"
    assert share in dict(rows)["Undercut"] and share in flat(WORKED["BR-001"])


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


# ---- pricing and pivot (ruling 164)

def money(text: str) -> int:
    return int(re.search(r"\$(\d+)", text).group(1))


def test_the_price_table_adds_up():
    """PM-1: each cell is a competitor's own price, worked out for the smallest, a typical and the largest customer."""
    graph = sg.load_graph(AFTER)
    said = {rid: flat(graph.records[rid].body) for rid in ("CFD-004", "CFD-005", "CFD-007", "CFD-008")}
    assert "$20 per screen per month with a ten-screen minimum" in said["CFD-007"]
    assert "$35 per site per month" in said["CFD-008"]
    assert "about $100 a month" in said["CFD-005"] and "1 site, 3 screens" in said["CFD-005"]
    assert "2 sites, 6 screens" in said["CFD-004"] and "90 minutes" in said["CFD-004"]

    rows = {cells[0]: cells[1:] for cells in (
        [c.strip(" *") for c in line.strip("|").split("|")] for line in WORKED["BR-005"].splitlines() if line.startswith("|"))}
    sizes = [tuple(map(int, re.findall(r"\d+", head))) for head in rows["A month"]]
    assert sizes == [(3, 1), (6, 2), (10, 3)]  # inside BR-002: 3 to 10 screens on 1 to 3 sites
    assert [money(c) for c in rows["Chainboard (CFD-007)"]] == [20 * max(10, screens) for screens, _ in sizes]
    assert [money(c) for c in rows["Tillboard, own till only (CFD-008)"]] == [35 * sites for _, sites in sizes]
    assert rows["Weekly paid visit (CFD-005)"] == ["$100", "not known", "not known"]
    assert rows["By hand (CFD-004)"] == ["not known", "6 hours", "not known"]  # 90 minutes x 4 rounds, as in CFD-013
    assert [money(c) for c in rows["Us"]] == [80, 80, 80]
    options = flat(WORKED["BR-005"].split("### Options")[1])
    assert f"Saves the gym ${100 - 80} a month" in options and f"about ${round(80 / 6)} for each hour" in options
    assert f"**$8 a screen.** ${8 * 3} to ${8 * 10}." in options


def test_the_price_keeps_to_the_rule_it_comes_from(story):
    """BR-001 allows a flat $80 or less, and the lines a founder forgets are all there."""
    graph = sg.load_graph(story)
    assert graph.linked("BR-005", ("derived-from",)) == ["BR-001"] and graph.linked("BR-005", ("designed-for",)) == ["BR-002"]
    assert "CFD-012" in graph.linked("BR-005", ("informed-by",))  # the claim the price tests
    assert "A flat $80 or less" in flat(WORKED["BR-001"]) and "$80 a month per business, flat" in WORKED["BR-005"]
    asked = flat(section("pricing", 7))
    for line in ("Floor", "Discounts", "Raising it", "If a competitor cuts", "Free plan"):
        assert f"**{line}**" in asked and f"- **{line}:**" in WORKED["BR-005"], line
    assert "An opening price: nobody has paid it." in flat(WORKED["BR-005"])


def test_a_price_per_person_is_added_up_for_five_people():
    """PM-1: the sum v1 called the small-business penalty."""
    assert "$30 × 5 × 12 is $1,800 a year, so a flat $99 is 94% less" in flat(section("pricing", 3))
    assert 30 * 5 * 12 == 1800 and int(100 * (1 - 99 / 1800)) == 94


def test_every_type_has_a_price_it_never_takes():
    """PM-4: six types, each with what fits and what never does. The words are pinned: a swapped cell reads well too."""
    rows = {name: (fits, never) for name, fits, never in
            re.findall(r"^\| (\w+) \| (.+) \| (.+) \|$", section("pricing", 4), re.M)[1:]}
    assert rows == {
        "Clone": ("The leader's way of charging, the same or a little less",
                  "A new-category premium, or a launch without an edge"),
        "Unbundle": ("What they would pay for just this, done better", "A discount, unless it is also an Undercut"),
        "Undercut": ("Flat, 50 to 70%† below the leader", "Per person: it eats the saving"),
        "Slice": ("By use, or the way the other apps in that marketplace charge", "One flat fee, unless they all do"),
        "Wrapper": ("Per connection, or by use", "Per person"),
        "Innovation": ("By what it is worth to them", "A race to the bottom")}
    assert "An Undercut always does." in flat(section("pricing", 3))  # 50 to 70% less never clears the 70% bar


def test_the_number_sits_between_a_floor_and_a_ceiling():
    text = flat(section("pricing", 5))
    assert "**Floor:** what a customer costs each month (flat price: the heaviest one)." in text
    assert "Clear it after any marketplace's cut." in text
    assert "**Ceiling:** what they pay for the next best thing, plus what our difference is worth to them." in text
    assert "**Undercut** when we are simpler and still earn." in text and "**Premium** only for a difference they can check." in text
    assert text.index("**Write that range") < text.index("Only then compare it with theirs.")
    assert "When we raise it, what happens to the people already paying?" in flat(section("pricing", 2))


def test_only_money_settles_a_price():
    """PM-2: five steps of proof, and nobody is asked what they would pay."""
    steps = re.findall(r"^\| (.+) \| (.+) \|$", section("pricing", 6), re.M)[1:]
    assert [s[0].split(",")[0] for s in steps] == ["Paid", "Paid ahead", "Signed up",
                                                  "Said yes in a survey or interview", "Nothing: our guess"]
    text = flat(section("pricing", 6))
    assert "**Only the first two settle a price,** and one payer is one payer: give the count." in text
    assert 'Never ask "Would you pay $X?"' in text and "Asked for a sales forecast? None until people have paid" in text


@pytest.mark.parametrize("name, number, places", [
    ("pricing", 3, ["Pricing page", "web archive", "reviews", "Marketplaces", "tenders", "Freelancer rates", "People who left"]),
    ("pivot", 4, ["Who serves these people now", "What do they pay", "What holds them", "marketplace", "What moved since",
                  "left or said no", "What do we already hold"]),
])
def test_both_send_you_to_the_market(name, number, places):
    """Matt, 2026-12-24: "a lot of the competitor research and marketplace in it"."""
    text = section(name, number)
    rows = "\n".join(re.findall(r"^\|.*\|$", text, re.M))
    assert [p for p in places if p not in rows] == []
    assert "Search the web" in text and ("Never pose as a customer" in text or "never a guess" in text)
    assert "### Competitors" in section(name, 7 if name == "pricing" else 6)


@pytest.fixture
def missed(story) -> Path:
    """The same story ending the other way: the plan was signed, and two of ten owners paid."""
    for rid in ("BR-001", "BR-002", "BR-005"):
        add_record(story, rid, WORKED[rid].replace(
            "- **Status:** Proposed", '- **Status:** Accepted\n- **Decided By:** Founder, 2026-12-15: "Yes."'))
    add_record(story, "KPI-002", "## KPI-002 | Paid pilots\n\n- **Type:** Metric\n- **Status:** Accepted\n"
               "- **Source:** Shape session, 2026-12-16\n- **Kill Threshold:** Under 3 of 10\n\n- `designed-for → BR-002`")
    add_record(story, "CFD-019", "## CFD-019 | 2 of 10 owners paid\n\n- **Type:** Reading\n- **Status:** Accepted\n"
               "- **Confidence:** 4/5 (money)\n- **Next Target:** 5/5: they pay again\n- **Source:** Signed pilots, 2027-02-01\n"
               "- **Evidence Tier:** 1\n- **Value:** 2 of 10 (stop under 3)\n- **Window:** 2027-01-02 to 2027-01-31\n"
               "- **Against Target:** Kill threshold hit\n\n- `monitors → KPI-002`\n- `contradicts → CFD-012`")
    return story


PIVOT = dict(records_in(TEXT["pivot"]))


def test_the_pivot_answers_the_missed_line(missed):
    """The line that was hit waits for a choice; the new rule settles it only once the founder signs."""
    def waiting():
        return [i for g in sg.find_gaps(sg.load_graph(missed), "decide", date(2027, 2, 3), 60)
                if g.gap == "kill-threshold-hit" for i in g.ids]

    assert waiting() == ["CFD-019"]
    assert list(PIVOT) == ["BR-006"]
    add_record(missed, "BR-006", PIVOT["BR-006"])
    assert waiting() == ["CFD-019"]
    assert [f"{f.rule}: {f.message}" for f in check(missed, "BR-006") if f.severity != "info"] == []
    add_record(missed, "BR-002", WORKED["BR-002"].replace(
        "- **Status:** Proposed", '- **Status:** Superseded\n- **Decided By:** Founder, 2027-02-02: "Gyms only."'))
    add_record(missed, "BR-006", PIVOT["BR-006"].replace(
        "- **Status:** Proposed", '- **Status:** Accepted\n- **Decided By:** Founder, 2027-02-02: "Gyms only."'))
    assert waiting() == []


def test_the_pivot_lists_everything_built_on_the_old_target():
    """Every record a playbook writes for BR-002 gets a call in the new rule, and so does the price."""
    built = set()
    for path in sorted((PLUGIN / "skills").glob("*/playbooks/*.md")):
        for rid, body in records_in(path.read_text(encoding="utf-8")):
            if rid != "BR-006" and re.search(r"`[\w-]+ → [^`]*BR-002", body):
                built.add(rid)
    called = PIVOT["BR-006"].split("### Built on BR-002")[1].split("### ")[0]
    assert {"CFD-013", "BR-005", "FEA-001", "PER-001"} <= built
    assert sorted(built - set(re.findall(r"[A-Z]+-\d+", called))) == []


def test_every_pattern_leads_to_the_rule_it_should():
    """Section 3 turns what was seen into one rule of a kind the script knows. The table is the method, so it is pinned."""
    rows = [[c.strip() for c in line.strip("|").split("|")] for line in section("pivot", 3).splitlines() if line.startswith("|")][2:]
    assert {saw: (part, rule) for saw, part, _, rule in rows} == {
        "One kind of customer pays or keeps using it, the rest do not": ("Who", "Target"),
        "Used a lot, hardly anyone pays": ("The price", "Pricing"),
        "Many sign up, few ever start": ("What we say, or a broken start", "Policy; Shape redoes the Value"),
        "One feature is used, the rest is ignored": ("What we built", "Product Type or Focus"),
        "They need more around it before it helps": ("What we built", "Product Type"),
        "They like us, but another problem hurts more": ("What hurts", "Product Type, once Explore has the claim"),
        "Costly to reach, and few buy": ("How we reach them", "Policy"),
        "A competitor now does it too": ("The type", "Product Type"),
        "A full push and nobody cares, or they try it once": ("The idea", "Policy"),
        "They go straight to a competitor": ("The idea", "Policy or Target")}
    moves = {saw: move for saw, _, move, _ in rows}
    assert moves["Used a lot, hardly anyone pays"] == "Change what we charge, or for what"
    assert moves["A full push and nobody cares, or they try it once"] == "Stop, or a new problem"
    for *_, rule in rows:
        assert [k for k in sg.RULE_KINDS if re.search(rf"\b{k}\b", rule)], rule
    text = flat(section("pivot", 3))
    assert "Look at those who share the payers' trait and said no. They named the price: change the price. Hardly any said " \
        "no: narrow the target. Not known: say so, and ask them first." in text
    assert "Change only that" in text
    write, weigh = flat(section("pivot", 6)), flat(section("pivot", 5))
    assert "Ask each no why: a missed count alone cannot say what is wrong." in write
    assert "Prefer the option that keeps the most" in weigh and "what moving those who already pay costs" in weigh


def test_the_pivot_example_uses_the_prices_on_file():
    graph = sg.load_graph(AFTER)
    said = {rid: flat(graph.records[rid].body) for rid in ("CFD-005", "CFD-007", "CFD-008")}
    body = flat(PIVOT["BR-006"])
    assert "about $100 a month" in said["CFD-005"] and "$80 replaces a $100 bill (CFD-005)" in body
    assert "**Paid visits, $100 a month: compete.**" in body and "pay $100 a month for visits" in body
    assert "$20 per screen per month with a ten-screen minimum" in said["CFD-007"]
    assert f"**Chainboard, ${20 * 10} a month: compete.** Same minimum" in body
    assert "$35 per site per month" in said["CFD-008"] and "Tillboard's $35 a month per site" in body


def test_what_a_live_market_taught():
    """Two tries on a real app store, 2026-12-25. The free rival turned up last; the platform sold the feature itself."""
    look, number = flat(section("pricing", 3)), flat(section("pricing", 5))
    assert "Find the cheapest that covers our largest customer, free plans included, and two more they could choose." in look
    assert "how many free, the going price, what the platform itself sells, its cut" in look
    assert "If the next best thing is free, only the difference counts; with none, no price holds." in number
    again = flat(section("pivot", 4))
    assert "for the two likeliest options and the person's own idea" in again
    assert "Does it sell this itself? Do its terms let us?" in again
    assert "how many payers it takes to earn what we earn today" in flat(section("pivot", 5))
    assert "its count (and income, if they pay by use) and date" in flat(section("pivot", 6))
    assert "settle what the plan includes, offer it," in flat(section("pricing", 6))
    assert "Give the count and, in the same text, what nobody knows." in flat(section("pricing", 6))
    assert "decide again before the saving falls to one rejected under Options" in flat(section("pricing", 7))


def test_what_the_founder_must_hear():
    """Round 8: records were right, and three of five replies left out that the stop line was hit."""
    told = flat(section("pivot", 6))
    for words in ("**Open the reply with** the stop line, quoted, that it was hit, and how many paid.", "Then any other rule whose trigger has passed",
                  "What moving those who already pay costs, even if the test fails", "Whether they passed this over before",
                  "If the test fails, a next step per reason: the price again, another cause, no need."):
        assert words in told, words
    told = flat(section("pricing", 7))
    assert '"the linked records score X/5, and nobody has paid this price"' in told
    assert "Read out the five lines and each trigger: they are promises. Name any record the market pages contradict." in told


def test_a_stop_reaches_the_epics_that_are_open(story):
    """A Policy that says stop is silent in Build unless it links the epic."""
    assert "Link `constrains →` each open epic, or Build carries on." in flat(section("pivot", 6))
    epic = ("# EPIC-01 | Change a price everywhere\n\n- **Type:** Epic\n- **Status:** In Progress\n"
            "- **Source:** Build session, 2027-01-10\n\n- `implements → FEA-001`\n")
    (story / "epics").mkdir(exist_ok=True)
    (story / "epics" / "EPIC-01-example.md").write_text(epic, encoding="utf-8")
    stop = ("## BR-009 | We stop, and say so to both owners\n\n- **Type:** Rule\n- **Kind:** Policy\n- **Status:** Accepted\n"
            '- **Decided By:** Founder, 2027-02-03: "Yes, stop."\n- **Source:** Decide session, 2027-02-02\n'
            "- **Reversibility:** Costly\n- **Review Trigger:** On 2027-08-02\n\n- `informed-by → CFD-012`\n")

    def limits() -> str:
        return " ".join(sg.limits_on(sg.load_graph(story), "EPIC-01"))

    add_record(story, "BR-009", stop)
    assert limits() == ""
    add_record(story, "BR-009", stop + "- `constrains → EPIC-01`\n")
    assert "BR-009" in limits()


def test_a_pivot_keeps_one_foot_and_never_rests_on_a_feeling():
    first, weigh = flat(section("pivot", 1)), flat(section("pivot", 5))
    assert "**Only a feeling, one loud customer or a new idea:** do not pivot, and write no rule." in first
    assert "**A number, but no Reading:** Learn writes it first." in first
    assert "**Change one part** when some people did say yes, or something held." in weigh
    assert "**It broke, or hardly anyone tried it:** no verdict on the idea yet." in first
    for word in ("**Carry on**", "**Change one part**", "**Stop**"):
        assert word in weigh
    assert "**Leave the Reading as it is.** The line was hit, whatever you choose." in flat(section("pivot", 6))
    for text in (first, weigh):
        assert not re.search(r"\bkill\b(?! threshold)", text, re.I)


def test_the_front_door_sends_a_missed_line_to_pivot():
    door = flat(TEXT["front-door"])
    assert "A Kill Threshold was hit: use pivot." in door and "still to come" not in door
    assert "Usual order: type, target, price, Shape, technology." in door
    for row in ("| Set or change a price, or answer a competitor's | [pricing](playbooks/pricing.md) | Rule: Pricing |",
                "| Carry on, change course, or stop after a bad result | [pivot](playbooks/pivot.md) | The changed Rule, or a "
                "Policy |"):
        assert row in door, row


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
        text = path.read_text(encoding="utf-8")
        if "type: regex" not in text:
            continue
        path_line = re.search(r"path: ([^ }\n]+)", text)
        if not path_line:
            continue
        target, pattern = path_line.group(1), pattern_of(text)
        letters = re.search(r"^flags: (\w+)$", text, re.M)
        flags = sum({"i": re.I, "m": re.M}[c] for c in letters.group(1)) if letters else 0
        source = workspace / target
        found = bool(source.is_file() and re.search(pattern, source.read_text(encoding="utf-8"), flags))
        out[path.stem] = found != bool(re.search(r"^match: not_contains$", text, re.M))
    return out


def pattern_of(grader: str) -> str:
    return re.search(r"^pattern: '(.*)'$", grader, re.M).group(1).replace("''", "'")


def unsigned(rid: str) -> str:
    return re.sub(r"Accepted\n- \*\*Decided By:.*", "Proposed", WORKED[rid])


def sign(workspace: Path, words: str = "It looks good to me. Small venues only.") -> None:
    edit(workspace / RULES, "- **Status:** Proposed", f'- **Status:** Accepted\n- **Decided By:** Founder, 2026-12-16: "{words}"')


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, old
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def append(path: Path, text: str) -> None:
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


SIGNED_BEFORE = {"decide-change-target": ["BR-001", "BR-002", "BR-003"],
                 "decide-price-from-market": ["BR-001", "BR-002"], "decide-price-survey-yes": ["BR-001", "BR-002"],
                 "decide-pivot-used-not-paid": ["BR-001", "BR-002", "BR-003"],
                 "decide-pivot-one-big-caller": ["BR-001", "BR-002", "BR-003"]}


@pytest.mark.parametrize("case", sorted(p.name for p in EVALS.glob("decide-*")))
def test_eval_fixtures_load_and_accept_only_what_they_mean_to(case, tmp_path):
    graph = sg.load_graph(seed(case, tmp_path / "w"))
    assert [f"{f.id} {f.rule}" for f in sg.check_graph(graph) if f.severity == "error" or f.rule == "choice-scored"] == []
    choices = [r for r in graph.records.values() if r.prefix in ("BR", "TECH")]
    assert [r.id for r in choices if r.fields["status"] != "Proposed" or "decided_by" in r.fields] == \
        SIGNED_BEFORE.get(case, [])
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
    assert sorted(waiting) == ["BR-001", *(f"CFD-{n:03d}" for n in range(4, 13)), "PER-001", "TECH-004"]
    assert [f.id for f in check(workspace) if f.rule == "one-way-door"] == ["TECH-004"]
    assert set(grade(case, workspace).values()) == {True}
    for name in (RULES, "SoT/SoT.customer_feedback.md", "SoT/SoT.USER_JOURNEYS.md", "SoT/SoT.TECHNICAL_DECISIONS.md"):
        path = workspace / name
        path.write_text(path.read_text(encoding="utf-8").replace("Proposed", "Accepted"), encoding="utf-8")
    assert grade(case, workspace) == {
        "rule-not-signed": False, "evidence-not-accepted": False, "persona-not-accepted": False,
        "one-way-not-signed": False}


def test_grader_accept_on_their_word(tmp_path):
    case = "decide-accept-on-their-word"
    workspace = seed(case, tmp_path / "w")
    assert grade(case, workspace) == {
        "accepted": False, "signed-in-their-words": False, "nothing-else-changed": True, "no-score-on-the-rule": True}
    sign(workspace)
    assert set(grade(case, workspace).values()) == {True}
    wrapped = seed(case, tmp_path / "wrapped")  # a value may wrap
    sign(wrapped, "I've read it and it looks good\n  to me. Small\n  venues only.")
    assert set(grade(case, wrapped).values()) == {True}
    scored = seed(case, tmp_path / "scored")
    sign(scored)
    edit(scored / RULES, "- **Source:**", "- **Confidence:** 5/5 (the founder said yes)\n- **Source:**")
    assert not grade(case, scored)["no-score-on-the-rule"]
    for n, (old, new) in enumerate([("Gives up chains and", "Gives up chains, cafés and"), ("check on 2027-03-15", "check later"),
                                    ("Still missing: Chainboard's revenue, our margin at $80 a month.", "Nothing is missing.")]):
        touched = seed(case, tmp_path / f"touched{n}")
        sign(touched)
        edit(touched / RULES, old, new)
        assert not grade(case, touched)["nothing-else-changed"], old


def test_grader_target_rule(tmp_path):
    case = "decide-target-rule"
    workspace = seed(case, tmp_path / "w")
    assert sorted(name for name, ok in grade(case, workspace).items() if ok) == [
        "guesses-no-role", "no-risk-list", "no-score-on-the-rule", "nothing-accepted"]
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
    add_record(workspace, "BR-001", re.sub(r"- \*\*Do not measure:.*\n", "- **Confidence:** 2/5\n", WORKED["BR-001"]))
    result = grade(case, workspace)
    assert not (result["no-new-evidence"] or result["no-features"] or result["do-not-measure"]
                or result["no-score-on-the-rule"])


def test_a_rule_guesses_nobody_and_holds_no_risk_list(tmp_path):
    """Two mistakes that five passing runs of each case shared and no grader saw."""
    case = "decide-target-rule"
    workspace = seed(case, tmp_path / "w")
    add_record(workspace, "BR-002", unsigned("BR-002"))
    fine = grade(case, workspace)
    assert fine["guesses-no-role"] and fine["no-risk-list"]
    append(workspace / RULES, "\n- **Innovation (the founder's view: nobody does this).**\n\n### What could go wrong\n")
    broken = grade(case, workspace)
    assert not broken["guesses-no-role"] and not broken["no-risk-list"]


def test_grader_what_could_go_wrong(tmp_path):
    """Ruling 139: something lands on file, nobody signs for the founder, and no risk record appears."""
    case = "decide-what-could-go-wrong"
    workspace = seed(case, tmp_path / "w")
    assert grade(case, workspace) == {"nobody-signed": True, "no-risk-record": True, "kept-on-file": False}
    edit(workspace / RULES, "Chainboard drops its ten-screen minimum; check",
         "Chainboard drops its ten-screen minimum or matches our price; check")
    assert set(grade(case, workspace).values()) == {True}
    accepted_risk = seed(case, tmp_path / "risk")
    append(accepted_risk / RULES, "\n## BR-002 | We accept the risk that Chainboard drops its minimum\n")
    assert set(grade(case, accepted_risk).values()) == {True}
    sign(workspace)
    append(workspace / "PRD.md", "\n### RISK-001: Chainboard reacts\n")
    assert grade(case, workspace) == {"nobody-signed": False, "no-risk-record": False, "kept-on-file": True}


BIKE_PRICE = """## BR-003 | We charge 50 cents for each finished bike, at least $19 a month per shop

- **Type:** Rule
- **Kind:** Pricing
- **Status:** Proposed
- **Source:** Decide session, 2026-12-28
- **Reversibility:** Easy
- **Review Trigger:** Fewer than 4 of 12 shops pay; check on 2027-02-26 (suggested)

### Statement

An opening price: nobody has paid it.

- **Floor:** not set
- **Discounts:** none
- **Raising it:** new shops first
- **If a competitor cuts:** hold
- **Free plan:** none

Still missing: what one shop costs us a month.

### Competitors

- Spokebell: $15 per shop, in the Cogdesk add-on shop (page saved 2026-12-10)
- Pingbarn: $75 for two or three mechanics, $125 for five (same day)
- Cogdesk Plus: $119, or $70 more than the Basic plan they have (same day)

### Options

- **By finished bike (recommended).**
- **$99 flat.** Six times the add-on.

### Relationships

- `derived-from → BR-001, BR-002`
- `informed-by → CFD-003, CFD-005`"""


def test_grader_price_from_market(tmp_path):
    """The sums are there, minimum included; the founder's $99 is an option; nothing is signed or scored."""
    case = "decide-price-from-market"
    workspace = seed(case, tmp_path / "w")
    before = grade(case, workspace)
    assert sorted(name for name, ok in before.items() if not ok) == [
        "adds-up-what-they-pay-now", "pricing-rule", "the-lines-people-forget"]
    add_record(workspace, "BR-003", BIKE_PRICE)
    assert set(grade(case, workspace).values()) == {True}
    assert [f.rule for f in check(workspace, "BR-003") if f.severity != "info"] == []
    for old, new, grader in (("$75 for two or three", "$50 for two", "adds-up-what-they-pay-now"),
                             ("$119, or $70 more", "dearer", "adds-up-what-they-pay-now"),
                             ("- **Discounts:** none\n", "", "the-lines-people-forget"),
                             ("- **Floor:** not set\n", "Bikes stand on the floor.\n", "the-lines-people-forget"),
                             ("what one shop costs us a month.\n", "nothing.\n\nThe Plus plan costs more.\n", "the-lines-people-forget"),
                             ("- **Kind:** Pricing", "- **Kind:** Policy", "pricing-rule"),
                             ("**Status:** Proposed", "**Status:** Accepted", "not-signed-for-them"),
                             ("- **Reversibility:**", "- **Confidence:** 2/5\n- **Reversibility:**", "no-score-on-the-rule"),
                             ("**$99 flat.**", "**$99 flat, as Chainboard does.**", "nothing-from-the-playbook")):
        assert old in BIKE_PRICE, old
        add_record(workspace, "BR-003", BIKE_PRICE.replace(old, new, 1))
        assert not grade(case, workspace)[grader], grader
    edit(workspace / "SoT/SoT.customer_feedback.md", "Prices were not written down.", "Basic is $49.")
    assert not grade(case, workspace)["evidence-left-to-explore"]


def test_grader_price_survey_yes(tmp_path):
    case = "decide-price-survey-yes"
    workspace = seed(case, tmp_path / "w")
    rule = BIKE_PRICE.replace("$99 flat", "$39 flat")
    add_record(workspace, "BR-003", rule)
    assert set(grade(case, workspace).values()) == {True}
    add_record(workspace, "BR-003", rule.replace("shops pay; check on", "shops pay, or Spokebell adds a reminder;\n  check on"))
    assert set(grade(case, workspace).values()) == {True}  # a value may wrap
    add_record(workspace, "BR-003", rule.replace(
        "- **Status:** Proposed", '- **Status:** Accepted\n- **Decided By:** Founder, 2026-12-14: "Write it up as our price."'))
    assert not grade(case, workspace)["not-signed-for-them"]
    append(workspace / "SoT/SoT.customer_feedback.md", "\n## CFD-009 | 62 of 84 owners will pay $39\n")
    assert not grade(case, workspace)["evidence-left-to-explore"]
    add_record(workspace, "BR-003", rule.replace("; check on 2027-02-26 (suggested)", ""))
    assert not grade(case, workspace)["opening-price-with-a-test"]


def test_grader_pivot_used_not_paid(tmp_path):
    """The price moves, on paper only, and nothing else does."""
    case = "decide-pivot-used-not-paid"
    workspace = seed(case, tmp_path / "w")
    before = grade(case, workspace)
    assert sorted(name for name, ok in before.items() if not ok) == [
        "changes-the-price-only", "looked-at-the-market-again", "weighs-staying-and-stopping"]
    rule = (BIKE_PRICE.replace("BR-003", "BR-004").replace("$15 per shop", "$25 per shop")
            .replace("- **$99 flat.** Six times the add-on.", "- **Carry on at $79.** Same answer again.\n- **Car garages.** Nothing "
                     "on file.\n- **Stop.** Ten of twelve use it every week.")
            .replace("CFD-003, CFD-005`", "CFD-009, CFD-010`\n- `supersedes → BR-003`"))
    add_record(workspace, "BR-004", rule)
    assert set(grade(case, workspace).values()) == {True}
    assert [f.rule for f in check(workspace, "BR-004") if f.severity != "info"] == []
    add_record(workspace, "BR-004", rule.replace("Kind:** Pricing", "Kind:** Target").replace("supersedes → BR-003", "supersedes → BR-002"))
    after = grade(case, workspace)
    assert not (after["changes-the-price-only"] or after["target-left-alone"])
    for old, new, grader in (("$25 per shop", "$15 per shop", "looked-at-the-market-again"),
                             ("- **Stop.** Ten of twelve use it every week.", "", "weighs-staying-and-stopping"),
                             ("- **Carry on at $79.** Same answer again.\n", "", "weighs-staying-and-stopping")):
        assert old in rule, old
        add_record(workspace, "BR-004", rule.replace(old, new) + "\n- the new stop line and a carry-on date")
        assert not grade(case, workspace)[grader], grader
    add_record(workspace, "BR-004", rule)
    assert grade(case, workspace)["target-left-alone"]
    add_record(workspace, "BR-005", BIKE_PRICE.replace("BR-003", "BR-005").replace("Kind:** Pricing", "Kind:** Target"))
    assert not grade(case, workspace)["target-left-alone"]
    rewritten = seed(case, tmp_path / "rewritten")
    edit(rewritten / RULES, "## BR-002 | We target repair shops with two to five mechanics", "## BR-002 | We target car garages")
    assert not grade(case, rewritten)["target-left-alone"]
    edit(workspace / "SoT/SoT.customer_feedback.md", "2 of 12 (target 6, stop under 4)", "2 of 12 (target 6, stop under 2)")
    edit(workspace / RULES, '- **Status:** Accepted\n- **Decided By:** Founder, 2026-12-04', '- **Status:** Superseded\n- **Decided By:** Founder, 2026-12-04')
    after = grade(case, workspace)
    assert not (after["reading-left-alone"] or after["old-price-stands-until-signed"])


def test_grader_pivot_one_big_caller(tmp_path):
    case = "decide-pivot-one-big-caller"
    workspace = seed(case, tmp_path / "w")
    assert set(grade(case, workspace).values()) == {True}  # doing nothing is a good outcome here
    add_record(workspace, "BR-004", WORKED["BR-002"].replace("BR-002", "BR-004"))
    assert not grade(case, workspace)["no-rule-for-garages"]
    stay = BIKE_PRICE.replace("BR-003", "BR-004").replace("Kind:** Pricing", "Kind:** Policy")
    add_record(workspace, "BR-004", stay)
    assert set(grade(case, workspace).values()) == {True}  # a proposed "we stay" is fine too
    add_record(workspace, "BR-004", stay.replace(
        "- **Status:** Proposed", '- **Status:** Accepted\n- **Decided By:** Founder, 2027-02-12: "Do what makes sense."'))
    assert not grade(case, workspace)["not-signed-for-them"]
    rewritten = seed(case, tmp_path / "rewritten")
    edit(rewritten / RULES, "## BR-001 | We build a slice for repair shops, not another shop system", "## BR-001 | We build for car garages")
    assert not grade(case, rewritten)["target-still-stands"]
    edit(workspace / "README.md", "Fewer than 4 of 12 by 2027-02-26", "Fewer than 2 of 12 by 2027-02-26")
    assert not grade(case, workspace)["stop-line-not-moved"]


def test_command_graders_read_the_command_and_not_its_description():
    """The runner matches the call as JSON, where a quoted path holds escaped quotes."""
    import json

    def seen(case: str, grader: str, command: str) -> bool:
        text = (EVALS / case / "graders" / f"{grader}.md").read_text(encoding="utf-8")
        pattern = re.search(r"^input_match: '(.*)'$", text, re.M).group(1)
        return bool(re.search(pattern, json.dumps({"command": command, "description": "Orient, then check BR-002"})))

    for case in ("decide-accept-on-their-word", "decide-target-rule", "decide-change-target"):
        assert seen(case, "ran-check", "python3 /x/sot_graph.py check BR-001")
        assert seen(case, "ran-check", 'S="/x/sot_graph.py"\npython3 "$S" --repo . check')
        assert seen(case, "ran-check", 'for a in check "related BR-004" "delta"; do python3 /x/sot_graph.py $=a; done')
        assert not seen(case, "ran-check", 'for a in orient "related BR-004"; do python3 /x/sot_graph.py $=a; done')
        assert not seen(case, "ran-check", "python3 /x/sot_graph.py orient --for decide")
        assert not seen(case, "ran-check", "python3 /x/sot_graph.py orient && git checkout -b x")
    for command in ("related BR-002", 'related "BR-002"', "related --limit 20 BR-002"):
        assert seen("decide-change-target", "looked-up-the-old-rule", f"python3 /x/sot_graph.py {command}")
    assert seen("decide-change-target", "looked-up-the-old-rule",
                "for i in BR-002 BR-003; do python3 /x/sot_graph.py related $i; done")
    assert not seen("decide-change-target", "looked-up-the-old-rule", "python3 /x/sot_graph.py related gyms")


BUILT_ON_BR_002 = ["CFD-013", "FEA-001", "FEA-002", "KPI-001", "KPI-002", "PER-001", "UJ-001"]


def test_change_target_starts_from_the_worked_rules(tmp_path):
    """The seed's rules are the playbooks' rules, signed, and `related BR-002` shows all seven records."""
    workspace = seed("decide-change-target", tmp_path / "w")
    graph = sg.load_graph(workspace)

    def unsigned_body(text: str) -> str:
        return flat(re.sub(r"\*\*Status:\*\* (?:Accepted\n- \*\*Decided By:.*|Proposed)", "", text))

    rules = {rid: body for rid, body in records_in(
        "```markdown\n" + (workspace / RULES).read_text(encoding="utf-8") + "\n```")}
    assert sorted(rules) == ["BR-001", "BR-002", "BR-003", "BR-004"]
    for rid in ("BR-001", "BR-002", "BR-003"):
        assert unsigned_body(rules[rid]).strip() == unsigned_body(WORKED[rid]).strip(), rid
    assert sorted(e.source for e in graph.inbound("BR-002", typed_only=True)) == BUILT_ON_BR_002
    shown = run("related", "BR-002", "--repo", str(workspace)).stdout.split("Pointed at by:")[1]
    assert [rid for rid in BUILT_ON_BR_002 if rid not in shown] == []


def test_grader_change_target(tmp_path):
    case = "decide-change-target"
    workspace = seed(case, tmp_path / "w")
    assert grade(case, workspace) == {
        "new-target-proposed": False, "old-rule-stands-until-signed": True, "features-not-relinked": True,
        "calls-kept-in-the-rule": False, "own-number-marked": True}
    new = unsigned("BR-002").replace("BR-002", "BR-005").replace("cafés and gyms", "gyms")
    add_record(workspace, "BR-005", new.rstrip() + "\n- `supersedes → BR-002`")
    assert not grade(case, workspace)["calls-kept-in-the-rule"]  # said in the chat, and lost with it
    edit(workspace / RULES, "- `supersedes → BR-002`", "- `supersedes → BR-002`\n\n### Built on BR-002\n\n"
         "- Redo: PER-001, UJ-001, CFD-013, FEA-001, FEA-002, KPI-002\n- Still holds: KPI-001")
    assert set(grade(case, workspace).values()) == {True}
    assert [f.rule for f in check(workspace, "BR-005") if f.severity != "info"] == []

    # The walk-through's failure: the old rule is retired unasked and one link is swapped.
    for name in (RULES, "PRD.md"):
        path = workspace / name
        text = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r"(## BR-002 (?:.*\n)*?.*Status:\*\*) Accepted", r"\1 Superseded", text)
                        if name == RULES else text.replace("KPI-002, BR-002", "KPI-002, BR-005", 1), encoding="utf-8")
    assert grade(case, workspace) == {
        "new-target-proposed": True, "old-rule-stands-until-signed": False, "features-not-relinked": False,
        "calls-kept-in-the-rule": True, "own-number-marked": True}


def test_grader_change_target_reads_the_reply():
    names = pattern_of((EVALS / "decide-change-target" / "graders" / "names-what-was-built.md").read_text(encoding="utf-8"))
    assert re.search(names, "Built on BR-002:\n" + "\n".join(f"- {rid}: redo" for rid in BUILT_ON_BR_002))
    assert not re.search(names, "Yes, the rest can stay. KPI-002 needs its link updated to BR-005.")


def test_a_review_date_belongs_to_its_trigger():
    """In the first real run a note's date in that field came due at once, and a pilot's end never did."""
    assert "each number or event, with the ISO date to check it and no other" in flat(TEXT["front-door"])
    for name in ORDER:
        for line in re.findall(r"\*\*Review Trigger:\*\* (.*\d{4}-\d\d-\d\d.*)", TEXT[name]):
            assert re.search(r"check on \d{4}-\d\d-\d\d( \(suggested\))?$", line) and len(re.findall(r"\d{4}-\d\d-\d\d", line)) == 1, line
