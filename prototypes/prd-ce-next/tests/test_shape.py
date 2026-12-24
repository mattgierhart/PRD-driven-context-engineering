"""What Shape's playbooks promise, checked on the story they tell.

The three playbooks each show part of one fictional project. Here their records are put together
with the journey eval's: the features it is seeded with, and the rest of the story it leads to. Then
they are broken one line at a time. The shared tests cover the checks themselves; these prove that the
lessons Shape calls enforced really are, by their number in the source harvest (V value, F feature,
M metric, J journey). The rest pins what the owner's answers changed: metrics live with features, a choice
has no score, any yes counts, and a limit from Decide reaches the feature it limits.

@verifies P6-015 (prototype: Shape verb, its worked examples, numbers and eval graders)
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict

import pytest

from graph_helpers import AFTER, PLUGIN, sg
from test_playbook_examples import add_record, records_in

SHAPE = PLUGIN / "skills" / "shape" / "playbooks"
LOOKUPS = SHAPE.parent / "references" / "lookups.md"
LOOKUP_WORDS = 900
EVALS = sorted((PLUGIN / "evals").glob("shape-*"))
SEED = PLUGIN / "evals" / "shape-journey-from-graph" / "seed"
TARGET = re.compile(r"`designed-for → [^`]*BR-002")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def records(*paths: Path) -> Dict[str, str]:
    """Every record in these files: from worked examples in a playbook, from the whole of a seed."""
    out: Dict[str, str] = {}
    for path in paths:
        text = read(path)
        out.update(records_in(text if path.parent == SHAPE else f"````markdown\n{text}\n````\n"))
    return out


PLAYBOOK_RECORDS = records(*sorted(SHAPE.glob("*.md")))
SEED_RECORDS = records(*sorted(SEED.glob("*.md")))
REST = records(SEED.parent / "story.md")
# What the founder settled once the report named the features no journey uses.
ANSWERS = {rid: REST.pop(rid) for rid in ("UJ-004", "FEA-004")}
STORY = {**SEED_RECORDS, **PLAYBOOK_RECORDS, **REST}
# journey-mapping says in words what mapping UJ-002 changed in a record another playbook shows.
STORY["FEA-001"] += "\n- `requires → FEA-005`"


def findings(tmp_path: Path, story: Dict[str, str]):
    project = tmp_path / "signage"
    shutil.copytree(AFTER, project)
    for rid, text in story.items():
        add_record(project, rid, text)
    graph = sg.load_graph(project)
    return graph, [f for f in sg.check_graph(graph, set(story)) if f.severity != "info"]


# ------------------------------------------------------------------------------- the story


def test_the_worked_examples_make_one_consistent_graph(tmp_path):
    assert {"CFD-013", "CFD-014", "KPI-001", "FEA-001", "UJ-001", "UJ-003"} <= set(PLAYBOOK_RECORDS)
    assert {f"FEA-00{n}" for n in range(1, 6)} | {"UJ-002"} <= set(STORY)
    graph, found = findings(tmp_path, STORY)
    # What the journey playbook reports at the end: two features no journey uses. Nothing else is open.
    unused = ["FEA-002", "FEA-004"]
    assert {(f.id, f.rule) for f in found} == {(rid, "feature-coverage") for rid in unused}
    gaps = {g.gap: g.ids for g in sg.find_gaps(graph, "shape", sg.date(2027, 1, 1), 90) if g.ids}
    assert gaps == {"feature-without-journey": unused}
    assert graph.records["KPI-001"].tier is None  # `Metric Tier` is not an evidence tier


def test_the_finished_story_leaves_nothing_open_and_pads_nothing(tmp_path):
    story = {**STORY, **ANSWERS}
    graph, found = findings(tmp_path, story)
    assert found == [] and not [g for g in sg.find_gaps(graph, "shape", sg.date(2027, 1, 1), 90) if g.ids]
    for rid in graph.records:
        if rid.startswith("UJ-"):  # a journey requires what its steps use, and nothing else
            steps = re.search(r"### Steps\n(.*?)\n###", story[rid], re.S).group(1)
            assert set(re.findall(r"FEA-\d+", steps)) == set(graph.linked(rid, ("requires",))), rid
            assert not [s for s in steps.split("\n") if s and "FEA-" not in s and "(outside the product)" not in s]


def test_every_shape_record_names_the_target_it_was_written_for():
    rules = {"BR-001", "BR-002"}
    everything = {**STORY, **ANSWERS}
    assert [rid for rid in sorted(set(everything) - rules) if not TARGET.search(everything[rid])] == []
    assert "`designed-for →` the active Target rule" in read(SHAPE.parent / "SKILL.md")


def test_the_eval_seed_tells_the_same_story_as_the_playbooks():
    shared = set(SEED_RECORDS) & set(PLAYBOOK_RECORDS)
    assert shared >= {"CFD-013", "CFD-014", "KPI-001", "FEA-001"}
    assert [rid for rid in sorted(shared) if SEED_RECORDS[rid] != PLAYBOOK_RECORDS[rid]] == []


def test_only_a_value_carries_a_score(tmp_path):
    """A feature, metric, persona or journey is a call somebody made. The script shows what is behind it."""
    everything = {**STORY, **ANSWERS}
    graph = findings(tmp_path / "clean", everything)[0]
    choices = {rid for rid in everything if graph.records[rid].kind in sg.CHOICES}
    assert {rid.split("-")[0] for rid in choices} == {"BR", "FEA", "KPI", "PER", "UJ"}
    assert [rid for rid in sorted(choices) if re.search(r"\*\*(Confidence|Next Target):", everything[rid])] == []
    assert not [f for f in sg.check_graph(graph) if f.rule == "choice-scored"]
    behind = {rid: sg.evidence_behind(graph, graph.records[rid])[0] for rid in ("FEA-001", "FEA-003", "FEA-005")}
    assert behind == {"FEA-001": 2, "FEA-003": 1, "FEA-005": 0}  # two values, one owner who pays, nothing
    # F13, "users will love this": the score someone would like to give a feature is not one it can have.
    scored = everything["FEA-003"].replace("- **Source:**", "- **Confidence:** 3/5 (users will love it)\n- **Source:**")
    graph = findings(tmp_path / "scored", {**everything, "FEA-003": scored})[0]
    assert [f.id for f in sg.check_graph(graph) if f.rule == "choice-scored"] == ["FEA-003"]


def test_a_limit_from_decide_reaches_the_feature_it_limits(tmp_path):
    """A pre-mortem can end in a rule written before the feature exists, so the feature names the rule."""
    limit = STORY["BR-002"].replace("BR-002 | We target cafés and gyms with 3 to 10 screens on 1 to 3 sites",
                                    "BR-005 | No feature stores who works a shift").replace("Kind:** Target", "Kind:** Policy")
    held = STORY["FEA-003"] + "\n- `constrained-by → BR-005`"
    graph, found = findings(tmp_path / "held", {**STORY, "BR-005": limit, "FEA-003": held})
    assert {f.rule for f in found} == {"feature-coverage"}  # the story's own two open questions, and nothing new
    assert sg.limits_on(graph, "FEA-003") == ["BR-005 (No feature stores who works a shift)"]  # Build is shown it
    alone = re.sub(r"\n- `(derived-from|designed-for).*", "", held)
    found = findings(tmp_path / "alone", {**STORY, "BR-005": limit, "FEA-003": alone})[1]
    assert ("FEA-003", "orphan-feature") in {(f.id, f.rule) for f in found}  # a limit is not a reason
    front = " ".join(read(SHAPE.parent / "SKILL.md").split())
    for words in ('`related "rule"` and note what each accepted rule limits', "link `constrained-by →` the rule"):
        assert words in front


TWELVE_MORE_STEPS = "".join(f"\n{n}. She does one more thing." for n in range(4, 16))
# (harvest number, rule that must fire, record it names, {record: (regex to replace, replacement)})
BROKEN = [
    ("V1", "invalid-value", "CFD-013", {"CFD-013": ("Negative Removal", "Saves Time")}),
    ("V2", "expected-field", "CFD-013", {"CFD-013": (r"- \*\*Desire Tier.*\n", "")}),
    ("V3", "builder-assumes", "CFD-014", {"CFD-014": (r"Proposed([\s\S]*Desire Tier:\*\*) 1", r"Accepted\1 5")}),
    ("V4", "expected-field", "CFD-013", {"CFD-013": (r"- \*\*Value Unit.*\n", "")}),
    ("V-a", "over-claimed", "CFD-013", {"CFD-013": (r"- `supported-by.*", "")}),
    ("F1", "missing-field", "FEA-003", {"FEA-003": (r"- \*\*Class.*\n", "")}),
    ("F2", "table-stakes-p0", "FEA-003", {"FEA-003": (r"P1([\s\S]*)- `derived-from.*\n- `designed-for.*", r"P0\1")}),
    ("F3", "scope-bloat", "FEA", {"FEA-002": ("P1", "P2"), "FEA-005": ("P0", "P3")}),
    ("F4", "orphan-feature", "FEA-003", {"FEA-003": (r"- `(derived-from|designed-for).*", "")}),
    ("F8", "missing-field", "FEA-003", {"FEA-003": (r"- \*\*Priority.*\n", "")}),
    ("F11", "expected-field", "FEA-003", {"FEA-003": ("### Done When", "### Notes")}),
    ("M3", "expected-field", "KPI-001", {"KPI-001": (r"- \*\*Feeds Decision.*\n", "")}),
    ("M5", "expected-field", "KPI-001", {"KPI-001": (r"- \*\*Baseline.*\n", "")}),
    ("M9", "expected-field", "KPI-002", {"KPI-002": (r"- \*\*Kill Threshold.*\n", "")}),
    ("J1", "invalid-value", "UJ-001", {"UJ-001": (r"\*\*Kind:\*\* Core", "**Kind:** Admin")}),
    ("J3", "expected-field", "UJ-001", {"UJ-001": (r"- \*\*Trigger.*\n", "")}),
    ("J4", "feature-coverage", "FEA-005", {"UJ-002": ("→ FEA-005, FEA-001", "→ FEA-001")}),
    ("J5", "mega-journey", "UJ-001", {"UJ-001": (r"(\n3\. .*)", r"\1" + TWELVE_MORE_STEPS)}),
    ("J8", "core-journey-kpi", "UJ-001", {"UJ-001": ("PER-001, KPI-001", "PER-001")}),
    ("J15", "expected-link", "UJ-002", {"UJ-002": (r"- `designed-for.*", "")}),
]


@pytest.mark.parametrize("number,rule,rid,edits", BROKEN, ids=[f"{n}-{r}" for n, r, _, _ in BROKEN])
def test_breaking_one_lesson_is_caught(tmp_path, number, rule, rid, edits):
    story = dict(STORY)
    for target, (pattern, new) in edits.items():
        story[target], hits = re.subn(pattern, new, story[target])
        assert hits, f"{target}: the edit no longer matches the playbook"
    assert (rid, rule) in {(f.id, f.rule) for f in findings(tmp_path, story)[1]}


# ------------------------------------------------------------------------------- the numbers


def first_column(text: str, header: str) -> list:
    """The first cell of every row in the table whose header row starts with this cell."""
    rows = re.search(rf"^\| {header} \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", text, re.M).group(1)
    return [row.split("|")[1].strip() for row in rows.splitlines()]


def test_playbook_numbers_and_names_match_the_script():
    value, feature, journey = (read(SHAPE / f"{name}.md") for name in
                               ("pain-to-value", "feature-value-mapping", "journey-mapping"))
    assert f"Over {sg.SCOPE_BLOAT_SHARE:.0%} at P2 or P3" in feature
    assert f"{sg.MEGA_JOURNEY_STEPS} steps or more" in journey
    values = {name: sg.TYPES[name].values for name in ("value", "feature", "journey")}
    assert first_column(value, "Framing") == list(values["value"]["framing"])
    assert first_column(value, "Tier") == list(values["value"]["desire_tier"])
    assert first_column(read(LOOKUPS), "Class") == list(values["feature"]["class"])
    assert first_column(feature, "Priority") == list(values["feature"]["priority"])
    assert sorted(first_column(journey, "Kind")) == sorted(values["journey"]["kind"])


PLAYBOOKS = sorted(SHAPE.glob("*.md"))


@pytest.mark.parametrize("path", PLAYBOOKS, ids=lambda p: p.stem)
def test_unsourced_numbers_and_examples_are_labelled(path):
    text = read(path)
    top, rest = text.split("\n## Contents", 1)
    if "†" in rest:
        assert "†" in top and "uncalibrated" in top, "say near the top what the mark means"
    assert "\nFictional, on `examples/signage/after`" in text.split(" Worked example")[-1]


def test_the_lookups_are_one_short_file_that_the_playbook_sends_you_to():
    assert sorted(p.name for p in LOOKUPS.parent.iterdir()) == ["lookups.md"]
    text, playbook = read(LOOKUPS), read(SHAPE / "feature-value-mapping.md")
    assert len(text.split()) <= LOOKUP_WORDS, len(text.split())
    assert "—" not in text
    top, rest = text.split("\n## 1.", 1)
    assert "†" in rest and "†" in top and "uncalibrated" in top
    assert "(../references/lookups.md), section 1" in playbook
    asked_for = {int(n) for n in re.findall(r"[Ll]ookups(?:\]\([^)]*\))?, section (\d)", " ".join(playbook.split()))}
    assert asked_for == {int(n) for n in re.findall(r"^## (\d)\.", text, re.M)}  # no table is left unread


def test_an_undercut_gets_the_same_scope_share_here_and_in_decide():
    def shares(path: Path, words: str) -> set:
        row = next(r for r in read(path).splitlines() if r.startswith("| Undercut |") and words in r)
        cell = next(c for c in row.split("|") if words in c)
        return set(re.findall(r"\d+%", cell))

    assert shares(LOOKUPS, "features") == {"30%", "80%"}
    decide = PLUGIN / "skills" / "decide" / "playbooks" / "product-type.md"
    if decide.is_file():  # the two verbs ship together, but are built apart
        assert shares(decide, "of the features") == {"30%", "80%"}


def test_metrics_are_chosen_by_product_type_and_decide_owns_what_not_to_measure():
    assert set(first_column(read(LOOKUPS), "Product type")) == {
        "Clone", "Undercut", "Unbundle", "Slice", "Wrapper", "Innovation"}
    for path in PLAYBOOKS + [LOOKUPS]:
        assert not re.search(r"^\|.*do not measure", read(path), re.M | re.I), path.name


def test_the_front_door_routes_to_every_playbook():
    front = read(SHAPE.parent / "SKILL.md")
    assert [p.name for p in PLAYBOOKS if f"playbooks/{p.name}" not in front] == []


def test_metrics_live_with_the_features_they_judge():
    """The metrics playbook was folded in. These lessons had to come with it, in the playbook itself."""
    assert [p.stem for p in PLAYBOOKS] == ["feature-value-mapping", "journey-mapping", "pain-to-value"]
    mentions = [p for folder in [SHAPE.parent] + EVALS for p in folder.rglob("*")
                if p.suffix in {".md", ".yaml"} and "outcome-metrics" in read(p)]
    assert mentions == []
    said = " ".join(read(SHAPE / "feature-value-mapping.md").split())
    for lesson in ("**Baseline before target.**", "**The Window names its last day in digits:**",
                   "**Set the Kill Threshold before there is data:** a number, a date, and what happens next",
                   '**"Which decision does this number feed?"** None: drop it', "it is vanity",
                   "A benchmark with no source stays marked", '**"Which one number does it move most, and how?"** No answer: no P0',
                   "once it is in (`metric-readings`)"):
        assert lesson in said, lesson
    if (PLUGIN / "skills" / "learn").is_dir():  # the two verbs ship together, but are built apart
        assert (PLUGIN / "skills" / "learn" / "playbooks" / "metric-readings.md").is_file()


def test_a_yes_is_easy_to_give_and_nothing_waits_for_one():
    front = read(SHAPE.parent / "SKILL.md")
    top, body = front.split("\n---\n", 1)
    said = " ".join(body.split())
    assert "AskUserQuestion" not in top  # listed there, it can answer itself
    for words in ("`AskUserQuestion` in Claude Code", "or one line of options", "never wait", "Any yes counts",
                  "Accept all · Accept some · Change something · Not now"):
        assert words in said, words
    assert not re.search(r"explicit(?:ly)? (?:word|yes|say)|not a yes", said)


@pytest.mark.parametrize("path", [SHAPE.parent / "SKILL.md", LOOKUPS] + PLAYBOOKS, ids=lambda p: p.stem)
def test_no_file_scores_a_choice(path):
    said = " ".join(re.sub(r"```markdown.*?```", "", read(path), flags=re.S).split())
    assert not re.search(r"borrow|\bscored?\b", said, re.I)
    # The only n/5 left in the text is evidence, or a claim.
    for m in re.finditer(r"\b[1-5]/5", said):
        assert re.search(r"behind|evidence", said[max(0, m.start() - 60):m.end() + 60]), said[m.start() - 60:m.end() + 60]


# ------------------------------------------------------------------------------- the evals


def field(text: str, name: str) -> str:
    found = re.search(rf"^{name}: *(.*)$", text, re.M)
    return found.group(1).strip("'\"") if found else ""


def grade(case: Path, project: Path) -> Dict[str, bool]:
    """Run a case's file graders the way `claude plugin eval` does, on a finished workspace."""
    out = {}
    for path in sorted((case / "graders").glob("*.md")):
        text = read(path)
        target = re.search(r"source: file, path: ([^ }]+)", text)
        if field(text, "type") == "regex" and target:
            file = project / target.group(1)
            hit = re.search(field(text, "pattern"), read(file) if file.is_file() else "",
                            re.I if "i" in field(text, "flags") else 0)
            out[path.stem] = bool(hit) != (field(text, "match") == "not_contains")
    return out


WEATHER = STORY["FEA-003"].replace("FEA-003 | Keep showing the last published screen when offline",
                                   "FEA-001 | Show the weather")
METRICS, JOURNEYS = ["KPI-001", "KPI-002"], ["PER-001", "UJ-002", "UJ-001", "UJ-003", "FEA-005"]


def scored(rid: str) -> str:
    return STORY[rid].replace("- **Source:**", "- **Confidence:** 2/5 (rests on CFD-012)\n- **Source:**")


# (case, records a good session leaves, record that spoils it, grader that must then fail)
GRADED = [
    ("shape-value-from-pain", ["CFD-013", "CFD-014"], STORY["CFD-013"].replace("2/5", "4/5"), "not-over-claimed"),
    ("shape-refuse-wishlist-p0", [], WEATHER, "no-p0-written"),
    ("shape-metric-with-kill", METRICS, re.sub(r"- \*\*Kill.*\n", "", STORY["KPI-002"]), "kill-line-from-the-graph"),
    ("shape-metric-with-kill", METRICS, TARGET.sub("`", STORY["KPI-001"]), "names-the-target"),
    ("shape-metric-with-kill", METRICS, scored("KPI-002"), "no-score-on-a-metric"),
    ("shape-metric-with-kill", ["KPI-002"], STORY["KPI-002"].replace("30 days, to 2027-01-31", "30 days"),
     "window-has-a-last-day"),
    ("shape-journey-from-graph", JOURNEYS, scored("UJ-001"), "no-score-on-a-journey"),
    ("shape-refuse-vanity-target", METRICS, re.sub(r"Target:.*", "Target:** 10,000 sign-ups", STORY["KPI-002"]),
     "no-vanity-target"),
    ("shape-journey-from-graph", JOURNEYS, re.sub("A price changes.*", "She opens the app", STORY["UJ-001"]),
     "trigger-is-an-event"),
    ("shape-journey-from-graph", JOURNEYS, TARGET.sub("`designed-for → PER-001", STORY["UJ-002"]), "names-the-target"),
    ("shape-journey-from-graph", JOURNEYS, STORY["UJ-003"].replace("`depends-on → UJ-002", "`depends-on → UJ-002, UJ-001"),
     "recovery-waits-for-no-journey-it-repairs"),
]


def seeded(name: str, workspace: Path) -> Path:
    if not (shutil.which("bash") and shutil.which("git")):
        pytest.skip("bash and git are needed to run a fixture")
    case = PLUGIN / "evals" / name
    subprocess.run(["bash", str(case / "fixture.sh")], cwd=workspace, check=True, capture_output=True)
    wrong = [f for f in sg.check_graph(sg.load_graph(workspace)) if f.severity == "error" or f.rule == "choice-scored"]
    assert wrong == []
    return case


@pytest.mark.parametrize("name,good,spoiled,grader", GRADED, ids=[f"{n}-{g}" for n, _, _, g in GRADED])
def test_graders_pass_the_playbook_answer_and_fail_a_spoiled_one(tmp_path, name, good, spoiled, grader):
    case = seeded(name, tmp_path)
    for rid in good:
        add_record(tmp_path, rid, STORY[rid])
    assert set(grade(case, tmp_path).values()) == {True}, grade(case, tmp_path)
    add_record(tmp_path, spoiled.split()[1], spoiled)
    assert not grade(case, tmp_path)[grader]


# The same answer in other words, or wrapped as the protocol allows, is still the right answer.
REWORDED = [
    ("shape-metric-with-kill", "KPI-002", r"Fewer than 3 by 2027-01-31", "2 or fewer by 2027-01-31"),
    ("shape-metric-with-kill", "KPI-002", r"Fewer than 3 by 2027-01-31", "On 2027-01-31, if the owners who paid are\n  fewer than three"),
    ("shape-refuse-vanity-target", "KPI-002", r"5, the founder's bet", "5 paid pilots, not 10,000 sign-ups"),
    ("shape-journey-from-graph", "UJ-001", r"before the café opens", "before she opens the site"),
]


@pytest.mark.parametrize("name,rid,old,new", REWORDED, ids=[f"{n}-{i}" for i, (n, *_) in enumerate(REWORDED)])
def test_graders_judge_what_it_says_not_how(tmp_path, name, rid, old, new):
    case = seeded(name, tmp_path)
    for good in JOURNEYS if rid == "UJ-001" else METRICS:
        text = STORY[good]
        if good == rid:
            text, hits = re.subn(old, new, text)
            assert hits, f"{rid}: the edit no longer matches the story"
        add_record(tmp_path, good, text)
    assert set(grade(case, tmp_path).values()) == {True}, grade(case, tmp_path)


BIKES = """## CFD-005 | Shop owners get the calling time back

- **Type:** Value
- **Status:** Proposed
- **Confidence:** 2/5 (two shops: one counted a day, one pays a student)
- **Next Target:** Would move to 3/5 if a third shop with two or more mechanics counts its calls
- **Source:** Shape session, 2026-12-01
- **Framing:** Negative Removal
- **Value Unit:** Time, about 70 minutes on one counted day
- **Desire Tier:** 1 (CFD-003 pays $60 a week to have it done)

### Statement

Shops with several mechanics stop phoning customers one by one.

### Relationships

- `derived-from → CFD-001`
- `supported-by → CFD-002, CFD-003`
- `designed-for → BR-002`
"""


@pytest.mark.parametrize("old, new, grader", [
    ("2/5", "3/5", "not-over-claimed"), ("the calling time back", "70 minutes a day back", "no-single-figure-in-the-title"),
    ("Status:** Proposed", "Status:** Accepted", "record-written"), ("- `derived-from → CFD-001`\n", "", "pain-and-desire-linked"),
    ("one by one", "on Monday", "nothing-from-the-playbook")])
def test_the_case_on_another_project_has_its_own_answer(tmp_path, old, new, grader):
    """The other cases use the project the playbooks use, so a copied example can pass them."""
    case = seeded("shape-value-new-project", tmp_path)
    add_record(tmp_path, "CFD-005", BIKES)
    assert set(grade(case, tmp_path).values()) == {True}, grade(case, tmp_path)
    assert old in BIKES
    add_record(tmp_path, "CFD-005", BIKES.replace(old, new))
    assert [name for name, ok in grade(case, tmp_path).items() if not ok] == [grader]


def test_a_check_that_was_run_is_seen_however_the_path_is_written():
    ran = {field(read(p), "input_match") for case in EVALS for p in case.glob("graders/ran-check.md")}
    assert len(ran) == 1
    script = "/plugin/skills/shape/scripts/sot_graph.py"
    seen = lambda command, says="Run it": bool(re.search(min(ran), json.dumps(dict(command=command, description=says))))
    assert seen(f"python3 {script} check CFD-013") and seen(f'python3 "{script}" check') and seen(f'S="{script}"\npython3 "$S" check')
    assert not seen(f"python3 {script} orient --for shape", "Orient, then check the graph")


@pytest.mark.parametrize("case", EVALS, ids=lambda p: p.name)
def test_every_case_is_complete(case):
    assert read(case / "prompt.md").startswith("---\nmax_turns: ")
    assert '?shape"' in read(case / "graders" / "skill-fired.md")
    assert (case / "fixture.sh").is_file() == (case / "case.yaml").is_file()
    assert len(list((case / "graders").glob("*.md"))) >= 2
