#!/usr/bin/env python3
"""verdict.py: is this sound enough to go on? One verdict, why, and what to fix first.

Read-only. Python 3.8+ standard library, no model, no network. It runs the live graph check in the
sibling sot_graph.py, adds what only a move can be asked (findings.py), and ranks the result. It has
no score of its own.

  verdict.py --to decide|shape|build|learn|explore   the move the person is about to make
  verdict.py --to learn EPIC-01                      the same move, for one slice of the work
  verdict.py ID [ID ...]                             these records and what they rest on, no floors
  verdict.py --all                                   the whole graph, for a health review, no floors

  BLOCK  any error, or something the move builds on does not exist
  WARN   no error, but any warning. An accepted risk goes last in the list and stays a WARN
  PASS   neither. It supports the person's decision and never makes it

Low confidence stated honestly is no warning, so the weakest claim in scope is always printed, and any
choice with less evidence behind it than that. A choice has no score of its own, so none is ever shown.
What a move is there to settle is a question, not a warning: on the way to Decide a Kill Threshold that was
hit, with the claim it contradicts, and a choice whose evidence has turned; a contested claim on the way to
Explore, and a contested Value on the way to Shape. A user's fault counts on the way to Build and to Learn;
elsewhere it is a question.
What each move starts from and needs is in MOVES, and in words in playbooks/gate-review.md, section 3
(draft). Everything those records rest on is in scope too, with the evidence against it. A project that was
live before its records began is not asked for what belongs before the verb it Starts At: see floors().

What it adds to the findings of `sot_graph.py check`:
  error  tests-never-run       an epic is leaving Build and no test on its specs has passed. In a Complete
                               epic the graph check names these, so here only what partly passed ("2 of 9")
  warn   tests-not-run         some have passed, and others have not run (the same limit when Complete)
  warn   spec-without-test     a feature or journey in that epic has no test
  warn   unfinished-below      it needs an epic or a feature not built yet
  warn   not-judged            records with no Type in the protocol's form, where the move needs them
  warn   unread-file           a file that holds records nobody could read
  warn   contradicted          something contradicts a rule, a design, other evidence or (from another
                               claim) a claim, and no person has answered since it came in
  warn   evidence-left-behind  a claim was replaced and the evidence against it not answered, or that
                               evidence was retired with no reason given
  warn   two-product-types     two active Product Type rules, and neither replaces the other
  error  signed-by-agent       an accepted choice names an agent, not a person, in Decided By
  warn   placeholder           a field or section says TBD or template text, or is empty (error when it
                               is the signature of an accepted choice)
  warn   unread-status         a Status that is not one of the four words
  warn   said-twice            a Status, State, Result or score is there twice and says two things
  warn   thin-signature        an accepted choice has no date or no words in Decided By
  warn   thin-rivals           a Landscape meets its count only with rivals nobody described
  warn   evidence-overrated    evidence at 4/5 or more with nothing paid, hired or built behind it

The readiness report (status/readiness.json) is read, never made: `readiness.py run` deletes the old
one before it starts. A current report below 70 adds one warning. An old or broken one is left out.

Exit codes: 0 PASS, 1 WARN, 2 BLOCK, 3 bad usage or no verdict. Trust the printed word over the
code: Python itself exits 2 when it cannot open a script.

@implements P6-015 (prototype: Check's verdict for a move between verbs)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import textwrap
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, List, NamedTuple, NoReturn, Optional, Set, Tuple

sys.dont_write_bytecode = True  # or Python leaves a __pycache__ beside the script
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import sot_graph as sg
    from findings import (DONE, Links, dated, leaving_build, left_untested, listed, small_print, some,
                          successor, unread_files, weak_records)
except Exception as exc:  # a traceback would exit 1, which means WARN
    print(f"No verdict: a script beside this one could not be loaded ({exc})", file=sys.stderr)
    sys.exit(3)

EXIT = {"PASS": 0, "WARN": 1, "BLOCK": 2}
NO_VERDICT = 3
REPORT = "status/readiness.json"
REPORT_FLOOR = 70  # the readiness report's own pass mark
STALE_DAYS = 90
CLAIMS, EVIDENCE, CHOICES = (tuple(k for k, t in sg.TYPES.items() if t.kind == kind)
                             for kind in ("claim", "evidence", "decision"))
LEARNED = ("feedback", "reading", "opportunity", "lesson")
KEY_KINDS = ("Product Type", "Target")  # the rules every later move builds on

# ----------------------------------------------------------------------------- moves


class Need(NamedTuple):
    what: str                          # read after "no ..."
    verb: str                          # who writes it
    type_line: str                     # what an older record would lack to be one
    prefix: str                        # where such older records would be
    met: Callable[[sg.Graph], bool]


class Move(NamedTuple):
    starts: str                        # the scope in words
    types: Tuple[str, ...]             # the same in record types
    needs: Tuple[Need, ...]
    gaps: Tuple[str, ...]              # sot_graph.py gaps worth a question; never a finding


def need(what: str, verb: str, prefix: str, *types: str, kind: str = "") -> Need:
    line = f"`- **Type:** {sg.TYPES[types[0]].name}`" + (f" and `- **Kind:** {kind}`" if kind else "")
    return Need(what, verb, line, prefix, lambda g: any(
        not kind or r.value("kind") == kind for r in g.of_type(*types)))


LANDSCAPE = need("Landscape", "explore", "CFD", "landscape")
PATH = sg.PATH  # decide, shape, build, learn: each one also needs what the ones before it needed
ROUTE = ("explore",) + PATH
MOVES: Dict[str, Move] = {
    "decide": Move(
        "every claim, all evidence, every rule and decision, and any feature, metric or journey",
        CLAIMS + EVIDENCE + CHOICES + ("feature", "metric", "journey"),
        (need("claim about a problem", "explore", "CFD", "problem", "pattern", "opportunity"), LANDSCAPE),
        ("value-without-feature", "feature-without-journey")),
    "shape": Move(
        "every rule and every claim", ("rule",) + CLAIMS,
        (need("Product Type rule", "decide", "BR", "rule", kind="Product Type"),
         need("Target rule", "decide", "BR", "rule", kind="Target")), ()),
    "build": Move(
        "every feature, metric, journey, rule, and build, buy or reuse decision",
        ("feature", "metric", "journey") + CHOICES,
        (need("feature", "shape", "FEA", "feature"), need("metric", "shape", "KPI", "metric"),
         need("journey", "shape", "UJ", "journey")),
        ("value-without-feature", "feature-without-journey")),
    "learn": Move(
        "every epic in Testing or Complete, and the tests on its specs", ("epic", "test"),
        (Need("epic in Testing or Complete", "build", "`- **Type:** Epic` and its State", "EPIC",
              lambda g: any(e.status in DONE for e in g.of_type("epic"))),),
        ("spec-without-test",)),
    "explore": Move(
        "every feedback, reading, opportunity, lesson and metric", LEARNED + ("metric",),
        (need("feedback, reading, opportunity or lesson record", "learn", "CFD", *LEARNED),),
        ("metric-without-reading", "feedback-open", "epic-without-lesson")),
}
ANY_GAPS = ("reading-due", "stale-claims", "review-due", "target-without-claim", "ready-to-raise")  # whatever is judged
ALL_GAPS = ("undated-claims", "pain-without-value", "value-without-feature", "feature-without-journey",
            "spec-without-test", "metric-without-reading", "feedback-open", "stale-lessons", "epic-without-lesson")

# ----------------------------------------------------------------------------- words

RISK_WORDS = re.compile(r"\baccept(?:s|ed|ing)?\s+(?:the|a|this)\s+risk\b", re.I)


def plural(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


def type_line(prefix: str) -> str:
    """The line an older record lacks, for the types its prefix can hold."""
    names = [t.name for t in sg.TYPES.values() if t.prefix == prefix]
    return f"`- **Type:** {names[0]}`" if len(names) == 1 else "`- **Type:** ` and one of " + ", ".join(names)


# ----------------------------------------------------------------------------- readiness report


def read_report(root: Path, graph: sg.Graph) -> dict:
    """The old readiness report, if there is one, and whether it still describes these files."""
    try:
        if not (root / REPORT).is_file():
            return {"state": "none", "note": "none, so the graph check alone gave this verdict"}
        return weigh_report(root, graph, json.loads((root / REPORT).read_text(encoding="utf-8")))
    except Exception:  # it can only lower a verdict, so a broken one is named and left out
        return {"state": "unreadable", "note": f"{REPORT} is unreadable or has no stage score; left out"}


def weigh_report(root: Path, graph: sg.Graph, data: dict) -> dict:
    when = datetime.fromisoformat(str(data["last_computed"]).replace("Z", "+00:00"))
    when = when if when.tzinfo else when.replace(tzinfo=timezone.utc)
    summary = data["summary"]
    gate, score = str(summary["current_stage"]["target"]), summary["current_stage"]["score"]
    if isinstance(score, bool) or not 0 <= score <= 100:
        raise ValueError("no usable score")
    out = {"state": "current", "computed": when.isoformat(), "gate": gate, "score": score}
    day = when.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    newer = [f for f in graph.files if (root / f).stat().st_mtime > when.timestamp()]
    if newer:
        return dict(out, state="stale", note=f"historical, from {day}; {newer[0]} changed since, so it was left out "
                    f"(it said {score:g} for {gate})")
    passing, total = summary.get("sot_files_passing"), summary.get("sot_files_total")
    out["note"] = f"current, from {day}: it scores {gate} at {score:g} of 100" + (
        f"; {passing} of {total} files pass its floor" if total else "")
    if score < REPORT_FLOOR:
        unmet = data.get("stages", {}).get(gate, {}).get("unmet_criteria", [])
        causes = [u["reason"].rstrip(".") for u in sorted(unmet, key=lambda u: u.get("severity") != "high")][:2]
        causes += [f"{top['file']} holds up {', '.join(top['blocking_epics']) or 'no epic'}"
                   for top in summary.get("top_blockers", [])[:1]]
        out["causes"] = causes or ["the report names no cause"]
    return out


# ----------------------------------------------------------------------------- scope and floors


class Scope(NamedTuple):
    what: str                  # what is being judged, in words
    rule: str                  # how the scope was drawn, in words
    starts: List[sg.Record]    # the typed records it starts from
    ids: Set[str]              # those, and everything they rest on
    untyped: List[str]         # active records here that no type check can read
    epics: List[sg.Record]     # for Learn: the epics that are leaving Build


class Project:
    """One reading of the files. Each verdict on it looks at a different part."""

    def __init__(self, graph: sg.Graph, today: date) -> None:
        self.graph, self.today, self.links = graph, today, Links(graph)
        self.found = sg.check_graph(graph)
        ours = weak_records(graph, self.links) + unread_files(graph)
        told = {(f.rule, f.id) for f in self.found}  # sot_graph.py may learn one of these rules
        self.ours = [f for f in ours if (f.rule, f.id) not in told]
        self.risks = accepted_risks(graph, today)
        self.start = (sg.starts_at(graph) or ("",))[0]  # where a live project started


def accepted_risks(graph: sg.Graph, today: date) -> Dict[str, dict]:
    """The records a signed "We accept the risk that…" rule points at, until its review date."""
    out: Dict[str, dict] = {}
    for rule in graph.of_type("rule"):
        if rule.value("kind") != "Policy" or rule.status != "accepted" or not rule.fields.get("decided_by") \
                or not RISK_WORDS.search(rule.title + " " + rule.body):
            continue
        signed = max(dated(rule, "decided_by") + dated(rule, "source"), default="")
        review = min((d for d in dated(rule, "review_trigger") if d > signed), default="")
        for rid in graph.linked(rule.id, active=True):
            out[rid] = {"rule": rule.id, "until": review or rule.fields.get("review_trigger", "no date"),
                        "due": bool(review) and review <= today.isoformat()}
    return out


def draw_scope(project: Project, move: str, named: List[str]) -> Scope:
    graph = project.graph
    active = {i: r for i, r in graph.records.items() if r.active}
    typed = lambda recs: [r for r in recs if r.active and r.spec]
    asked = typed(active[i] for i in named if i in active)
    plan = MOVES.get(move)
    starts = asked if named else graph.of_type(*plan.types) if plan else typed(active.values())
    epics: List[sg.Record] = []
    if move == "learn":  # an epic whose State nobody can read is in scope too, or it would go unseen
        epics = [e for e in graph.of_type("epic") if e.status in DONE or not e.value("state")]
        if named:
            builds = lambda e: set(graph.linked(e.id, ("implements",))) & set(named)
            epics = [e for e in graph.of_type("epic") if e in asked or (e in epics and builds(e))]
        starts = epics + [r for r in asked if r.type != "epic"]
    if move == "learn" or named:  # an epic is judged with the tests on what it builds
        specs = {i for e in starts if e.type == "epic" for i in graph.linked(e.id, ("implements",))}
        starts = starts + [t for t in graph.of_type("test") if t not in starts
                           and specs & set(graph.linked(t.id, ("verifies",)))]
    if move == "build" and named:  # and a feature with the journeys that use it
        near = project.links.rests_on(r.id for r in asked)
        starts = starts + [j for j in graph.of_type("journey") if j not in starts
                           and near & set(graph.linked(j.id, ("requires",)))]
    prefixes = {sg.TYPES[t].prefix for t in plan.types} if plan and not named else set()
    # A record with a prefix this move starts from, and a Type nobody can read (or none), may be one it needs.
    unsure = {i for i, r in active.items() if not r.spec and r.prefix in prefixes & set(sg.TYPED_PREFIXES)
              and not (r.prefix == "EPIC" and r.status in ("planned", "in progress"))}
    key_rules = [r.id for r in graph.of_type("rule") if r.value("kind") in KEY_KINDS] if move else []
    ids = project.links.rests_on([r.id for r in starts] + [i for i in named if i in active] + key_rules
                                 + [i for i in unsure if active[i].new_form])
    if not move and not named:
        ids = set(active)
    untyped = sorted(i for i, r in active.items() if not r.spec and not r.new_form and r.prefix in sg.TYPED_PREFIXES
                     and (i in ids or i in unsure))
    what, rule = f"the move to {move.title()}", (plan.starts + ", with everything they rest on") if plan else ""
    if named:
        what = f"{what}, for {some(named)}" if move else f"{some(named)} only"
        rule = "the named records and everything they rest on" + (
            ", and the Product Type and Target rules" if move else "")
    elif not move:
        what, rule = "the whole graph", "every active record"
    elif epics:
        what += f", for {some([e.id for e in epics], 3)}"
    return Scope(what, rule, starts, ids, untyped, epics)


def floors(graph: sg.Graph, move: str, start: str) -> Tuple[List[Tuple[str, Need]], List[Need]]:
    """What this move and the ones before it need and the files lack, step by step. Then what is not asked for,
    because the project was live and started at a later verb. Someone who goes back to an earlier move is making
    it now, so what that move needs still counts, except a Landscape."""
    lacks, spared = [], []
    for step in PATH[:PATH.index(move) + 1] if move in PATH else (move,):
        before = start in PATH and step in PATH and PATH.index(step) < PATH.index(start)
        for n in (n for n in MOVES[step].needs if not n.met(graph)):
            if before and (step != move or n is LANDSCAPE):
                spared.append(n)
            else:
                lacks.append((step, n))
    return lacks, spared


def start_line(project: Project, move: str) -> str:
    """The line that lets a live project start in the middle, when this looks like one: later records are on
    file and earlier ones are not. Its words are left open, so that nobody pastes it unsigned."""
    graph, verb = project.graph, "build" if move == "decide" else move  # starting at Decide would spare nothing
    late = any(r.active and (r.prefix in ("FEA", "EPIC") or not r.spec and not r.new_form) for r in graph.records.values())
    if move not in PATH or project.start or not late or not floors(graph, move, verb)[1]:
        return ""
    return f'> **Starts At**: {verb.title()}. [their role], {project.today}: "..."'


def missing_records(project: Project, move: str, named: List[str], scope: Scope) -> List[dict]:
    """What has to exist before there is anything to judge, in the order to write it."""
    graph, out = project.graph, []

    def lack(what: str, fix: str, verb: str, then: str = "") -> None:
        out.append({"what": what, "fix": fix, "hand_to": verb, "severity": "error", "then": then})

    active = [r for r in graph.records.values() if r.active]
    if not graph.files:
        lack(f"there is no SoT/, PRD.md or epics/ in {graph.root}", "run this from the project root, or start "
             "with the problem", "explore")
        return out
    if not active and not (move and project.start):
        lack("every record here is rejected or superseded" if graph.records else "there are no records yet",
             "write down the problem and the evidence for it", "explore")
        return out
    for rid in (i for i in named if i in graph.records):
        rec, after = graph.records[rid], successor(graph, rid)
        if not rec.active:
            lack(f"{rid} is {rec.status}, so nothing can rest on it",
                 f"ask about {after}, which replaces it" if after else "leave it out and ask again", "you")
        elif not rec.spec and rec.prefix not in sg.TYPED_PREFIXES:
            lack(f"{rid} cannot be judged: there are no checks for {rec.prefix} records",
                 "name the feature, journey or decision it serves", "you")
        elif not rec.spec and not rec.new_form:
            lack(f"{rid} has no Type line, so nothing could judge it", f"add {type_line(rec.prefix)}",
                 hand_to(graph, "", rid))
    if not move:
        if not named and not scope.starts:
            step = lambda r: min((ROUTE.index(t.verb) for t in sg.TYPES.values() if t.prefix == r.prefix), default=9)
            first = min(active, key=lambda r: (step(r), r.id))
            lack(f"none of the {plural(len(active), 'record')} has a Type line this check knows, so none can be judged",
                 f"start with {first.id}: add {type_line(first.prefix)}, then its required fields", hand_to(graph, "", first.id))
        return out

    lacks, _ = floors(graph, move, project.start)
    for step, verb in dict.fromkeys((step, n.verb) for step, n in lacks):
        mine = [n for at, n in lacks if (at, n.verb) == (step, verb)]
        old = [i for i, r in sorted(graph.records.items()) if r.active and not r.spec
               and r.prefix in {n.prefix for n in mine}]
        owes = {n.verb for _, n in lacks} | {move}
        then = [w.title() for w in ROUTE[ROUTE.index(verb) + 1:ROUTE.index(move) + 1] if w in owes] if move in PATH else []
        what = "there is " + listed([f"no {n.what}" for n in mine]) + " yet"
        what += ", so what people use today is not in one place" if LANDSCAPE in mine else ""
        fix = "write the " + listed([n.what for n in mine])
        if step == "learn":
            states = [f"{e.id} says `{e.fields.get('state', '')}`" for e in graph.of_type("epic")]
            fix = "finish an epic, then set its State to Testing or Complete"
            what += f": {some(states, 3)}" if states else ""
        if old:
            which = f"one of {some(old, 3)}" if old[1:] else old[0]
            fix += f"; or if {which} already says it, give it {mine[0].type_line}"
        lack(what, fix, verb, f"{', then '.join(then)}: {len(then) + 1} moves in all" if then[1:] else "")
    if move == "learn" and named and not out:
        early = [e for e in scope.epics if e.status not in DONE and e.value("state")]
        if early or not scope.epics:
            states = listed([f"{e.id} is {e.value('state')}" for e in early]) if early else ""
            lack(f"{states}, not Testing or Complete" if early else f"no epic in Testing or Complete builds {some(named)}",
                 "finish it, then set its State", "build")
    return out


def hand_to(graph: sg.Graph, rule: str, rid: str) -> str:
    """The verb that fixes it, or "you" when only the person can."""
    whoever = {"conflict": "decide", "open-fault": "build", "no-target-link": "shape", KILL: "decide", "unsigned-start": "you"}
    if rule in whoever:
        return whoever[rule]
    rec = graph.records.get(rid)
    if rec and rec.spec:
        return rec.spec.verb
    prefix = rec.prefix if rec else rid.split("-")[0]
    homes = {**sg.HOMES, **graph.owners}
    if "/" in rid or rid.endswith(".md"):  # a file: whoever writes the first prefix it holds
        prefix = next((p for p in ("CFD", "BR", "TECH", "FEA", "KPI", "UJ", "TEST", "LL", "EPIC")
                       if homes[p] == rid or (p == "EPIC" and rid.startswith("epics/"))), "")
    verbs = [t.verb for t in sg.TYPES.values() if t.prefix == prefix]
    known = rec or rid == prefix or "/" in rid or rid.endswith(".md")
    return verbs[0] if verbs and known else "you"


# ----------------------------------------------------------------------------- the verdict

KILL = "kill-threshold-hit"
LOST_LINKS = ("unread-link", "unknown-predicate")  # a link nobody could follow
UNREAD = ("unclosed-block", "unreadable-heading", "unread-file")  # text nobody could read
FIXES = {  # what to do about each rule, in one line. Line 2 of the output says what is wrong
    "over-claimed": "lower the score to what its evidence earns, or find stronger evidence",
    "evidence-overrated": "set the score its signal earns, or record what they paid or built",
    "unsupported-claim": "find evidence for it, or reject it",
    "speculation": "set it back to Proposed, or find someone who did it or said it",
    "builder-assumes": "find someone who wants it, or set it back to Proposed",
    "missing-tier": "add the tier", "next-target": "say what would raise it by one",
    "orphan-evidence": "link it to the claim it bears on",
    "problem-elements": "ask the people who have the problem, and write down what they say",
    "interview-goal": "say which one question the interview was for",
    "bad-data-inventory": "list the compliments, fluff and ideas you set aside, or write that there were none",
    "competitor-category": "write Direct, Adjacent, Workaround or Do-nothing",
    "landscape-quota": "record the missing rivals (direct: same problem, same people; adjacent: a nearby tool they "
                       "already pay for), or if there are no more, say why in a **Coverage Note:**",
    "thin-rivals": "write what each one does for these people and where it stops, or take it out",
    KILL: "ask what happens next (change course, stop, or one more try), then link that choice `informed-by →` it",
    "contested": "write a narrower claim that `supersedes →` it, says who it is true for, and answers each record "
                 "against it; or reject it",
    "contradicted": "change one of them, or ask the person and put their dated answer in **Decided By:**",
    "evidence-left-behind": "bring that evidence back, or write down why it no longer applies",
    "conflict": "say where each one holds and take the link out, or let one win",
    "two-product-types": "keep one, or say which replaces the other",
    "rests-on-retired": "reread it against what replaced the old record, change what no longer holds, then link the new one; "
                        "if nothing replaced it, take the link out, and rescore it if it is a claim",
    "no-target-link": "read it against the Target rule, change what does not fit, then link the rule with `designed-for →`",
    "still-active": "set the old one to Superseded",
    "unsigned-acceptance": "ask who decided, when, and in what words; if nobody did, set it back to Proposed",
    "signed-by-agent": "ask the person; until they answer, set it back to Proposed, or take the line out",
    "evidence-turned": "ask the person if it still holds, and put their new dated answer in **Decided By:**",
    "thin-signature": "ask who decided, when, and in what words, and add them",
    "unsigned-rejection": "ask who turned it down, when and why, and add their words",
    "one-way-door": "get stronger evidence or make it reversible first",
    "decision-serves-nothing": "name the feature or rule it serves, or drop it",
    "orphan-feature": "link the pain or rule that is its reason, or cut it",
    "feature-coverage": "add it to the journey that needs it, or cut it from scope",
    "core-journey-kpi": "link the metric that shows the journey worked",
    "table-stakes-p0": "link what needs it in the first release, or lower its priority",
    "scope-bloat": "cut some, or say why they stay",
    "mega-journey": "split it", "dependency-loop": "move what both need into one that comes first, or take out a link that "
                                                      "is not true",
    "missing-field": "fill it in", "expected-field": "fill it in", "expected-link": "add the link",
    "placeholder": "write the real answer, or what is not known yet and how you will find out",
    "invalid-value": "write one of the values it lists",
    "unread-status": "write Proposed, Accepted, Rejected or Superseded",
    "said-twice": "keep the line that is true today, and take the other out",
    "unknown-type": "use one of the protocol's types", "wrong-home": "give it the right prefix, in the file that owns it",
    "other-file": "move it to the file this project keeps those records in",
    "epic-without-specs": "link the features and journeys it builds",
    "complete-untested": "write any test it lacks, run them all and record the Result, or reopen the epic",
    "complete-open-boxes": "finish them, or move what the person cut to Out of Scope",
    "closed-untested": "test it before people rely on it",
    "unsigned-start": "ask if it was live before these records, then write the verb it starts at, their role, the date and "
                      "their words",
    "unsigned-complete": "ask them if it is done, and write who said so, when, and in what words",
    "early-start": "finish the other one first, or take the link out if it is not true",
    "open-fault": "show the fault with a failing test, then fix it",
    "undated-result": "add the day it was run",
    "tests-never-run": "run the tests and record the Result",
    "tests-not-run": "run them and record the Result",
    "spec-without-test": "write the test, or link the one that covers it",
    "test-verifies-nothing": "link the spec it checks",
    "failing-test": "fix what it checks, or the test",
    "unfinished-below": "finish it first, or take it out of this release and say so",
    "reading-without-metric": "link the metric it reads",
    "not-judged": "add the Type line and its required fields, or name one slice to judge",
    "unread-file": "save it as UTF-8 text, and give each record a heading like `## CFD-012 | Title`, outside any template "
                   "section, in the file that owns its prefix. Do this first: it may change everything else",
    "unclosed-block": "close it first; it may change everything else",
    "unreadable-heading": "repair the heading first; it may change everything else",
    "unread-link": "write it as `predicate → ID`", "unknown-predicate": "use a link word from the protocol",
    "unresolved-link": "write the record it points at, or take the link out",
    "duplicate-id": "give the newer one the next free ID", "template-flag": "set it to active",
    "not-found": "check the ID, or leave it out", "readiness-report": "fix the cause it names",
}


def live_check(project: Project, move: str, named: List[str], scope: Scope) -> Tuple[List[sg.Finding], List[sg.Finding]]:
    """Findings on the records in scope and the files that hold them, then all the others."""
    graph = project.graph
    asked = scope.ids | set(scope.untyped) | {i for i in named if i not in graph.records}
    held_in = {graph.records[i].file for i in asked if i in graph.records}
    all_files = {r.file for r in graph.records.values()}
    hits = sg.unanswered_hits(graph) if move == "decide" else {}

    def here(f: sg.Finding) -> bool:
        """False for what the move is there to settle, and a fault it cannot fix: ask_about has those."""
        if f.severity == "info":
            return True
        if f.rule == "contested":  # on the way to Decide only one in doubt through a hit waits for that choice
            return not (move == "explore" or (move == "shape" and hand_to(graph, f.rule, f.id) == move)
                        or hits and not sg.in_doubt(graph, f.id, hits))
        if f.rule == "evidence-turned":
            return move != "decide" or f.id not in scope.ids
        return not (f.rule == KILL and move == "decide" or f.rule == "open-fault" and move in ("decide", "shape", "explore"))

    # Without IDs check_graph judges everything, so an empty scope must not be passed on.
    found = [f for f in (sg.check_graph(graph, asked) if asked else [])
             if here(f) and (not f.id.endswith(".md") or f.id in held_in or f.id not in all_files)]
    seen, faults = {(f.rule, f.id, f.message) for f in found}, sg.open_faults(graph)
    rest = [f for f in project.found if here(f) and (f.rule, f.id, f.message) not in seen]

    def counts(f: sg.Finding) -> bool:
        if f.rule in UNREAD or f.id in asked:
            return True  # what hides a record could hide one this rests on, or one against it
        if f.rule in LOST_LINKS:
            return any(e.target in scope.ids for e in graph.outbound(f.id))
        if f.rule == KILL:  # nothing rests on a Reading, so the metric it reads brings it in
            return bool(scope.ids & set(graph.linked(f.id, ("monitors",))))
        if f.rule == "open-fault":  # nor on what a user said, so what broke brings it in
            return bool(scope.ids & set(faults[f.id])) if faults.get(f.id) else not named  # harm that names nothing
        if f.rule == "unsigned-start":  # it changes what every move is asked for
            return bool(move) or not named
        if f.rule == "closed-untested":  # it stays in sight on the move after Learn
            return move == "explore" and not named
        return f.rule == "unsigned-rejection" and not move and not named

    rest += project.ours
    found += [f for f in rest if counts(f)]
    rest = [f for f in rest if not counts(f)]
    for prefix in dict.fromkeys(graph.records[i].prefix for i in scope.untyped):
        mine = [i for i in scope.untyped if graph.records[i].prefix == prefix and i not in named]
        total = sum(r.active and r.prefix == prefix for r in graph.records.values())
        if mine and scope.starts:
            found.append(sg.Finding("warn", "not-judged", prefix, f"{len(mine)} of {plural(total, prefix + ' record')} "
                                    f"not judged, because they have no {type_line(prefix)} line: {some(mine, 3)}"))
    finished = [e for e in scope.epics if e.status in DONE] if move == "learn" else [] if move else \
        [e for e in scope.starts if e.type == "epic" and e.status == "complete"]
    found += leaving_build(graph, finished)
    return found, rest


def rank(project: Project, found: List[sg.Finding], move: str = "") -> List[dict]:
    """One blocker per record: errors first, then by how many active records rest on it. Text nobody
    could read leads its group, then somebody hurt, then a Kill Threshold that was hit, then, on the way out of
    Build, what Build left undone. An accepted risk closes it."""
    graph, links, risks = project.graph, project.links, project.risks
    hurt = lambda b: b["findings"][0]["rule"] == "open-fault" and sg.how_bad(graph.records[b["id"]]) == 0
    by_id: Dict[str, List[sg.Finding]] = defaultdict(list)
    for f in sorted(found, key=lambda f: (f.severity != "error", f.rule in ("complete-open-boxes", "unsigned-complete"))):  # a test says more
        if f.severity in ("error", "warn"):
            by_id[f.id].append(f)
    keepers = {r["rule"] for r in risks.values()}  # a rule that accepts a risk is not held up by it
    out = []
    for rid, fs in by_id.items():
        risk = risks.get(rid) if fs[0].severity == "warn" else None
        if {f.rule for f in fs} == {"closed-untested"} and left_untested(graph, graph.records[rid]):
            risk = {"rule": f"the Untested line on {rid}", "until": "when a test passes", "due": False}
        out.append({
            "id": rid, "title": graph.records[rid].title if rid in graph.records else "",
            "severity": fs[0].severity, "accepted": risk,
            "findings": [{"rule": f.rule, "severity": f.severity, "message": f.message} for f in fs],
            "holds_up": [i for i in links.holds_up(rid) if i not in keepers],
            "hand_to": hand_to(graph, fs[0].rule, rid)})
    out.sort(key=lambda b: (b["severity"] != "error", bool(b["accepted"]) and not b["accepted"]["due"],
                            b["findings"][0]["rule"] not in UNREAD, not hurt(b), b["findings"][0]["rule"] != KILL,
                            move == "learn" and b["hand_to"] != "build", -len(b["holds_up"]), b["id"]))
    for b in out:  # many symptoms, one cause: which other flagged records does this one stand on?
        b["rests_on"] = [o["id"] for o in out if b["id"] in o["holds_up"] and o["id"] not in b["holds_up"]
                         and b["findings"][0]["rule"] != KILL]  # a hit is about the claim, not caused by it
    return out


def in_order(missing: List[dict], blockers: List[dict]) -> List[dict]:
    """Everything to fix, first things first. A wrong record upstream comes before a missing one
    further along the path: there is no point in shaping an offer for a claim that will not stand."""
    step = lambda item: ROUTE.index(item["hand_to"]) if item["hand_to"] in ROUTE else 0
    first = [b for b in blockers if missing and b["severity"] == "error" and step(b) < step(missing[0])]
    return first + missing + [b for b in blockers if b not in first]


def weakest_point(project: Project, ids: Iterable[str]) -> dict:
    """The claims worth least among these records: what each states, and no more than it earned. Then the
    choices and designs with less evidence behind them than that. Those have no score, so the words are the
    shared script's. Left out are a Metric with a final Reading, which has its answer, and a feature that
    another one needs, which has its reason there."""
    graph = project.graph
    read = {k for r in graph.of_type("reading") if r.value("against_target") not in (None, "Too early")
            for k in graph.linked(r.id, ("monitors",))}
    here = [graph.records[i] for i in ids if graph.records[i].spec]
    earned = {r.id: sg.earned(graph, r)[0] for r in here if r.kind == "claim" and r.confidence}
    worth = {i: min(graph.records[i].confidence, most) for i, most in earned.items()}
    behind = {r.id: sg.evidence_behind(graph, r)[0] for r in here if r.kind in sg.CHOICES and r.id not in read
              and not (r.type == "feature" and sg.needed_by(graph, r))}
    low, thin = min(worth.values(), default=None), min(behind.values(), default=None)
    lowest = lambda rated, n: sorted((i for i, w in rated.items() if w == n), key=lambda i: (-len(project.links.holds_up(i)), i))
    weak, bare = lowest(worth, low), lowest(behind, thin) if thin is not None and (low is None or thin < low) else []
    met = weak and earned[weak[0]] > low  # what its Next Target asks for may be on file already
    return {"confidence": low, "ids": weak, "choices": bare,
            "behind": sg.behind_words(graph, graph.records[bare[0]]) if bare else "",
            "next_target": graph.records[weak[0]].fields.get("next_target", "").rstrip(".") if weak and not met else None,
            "on_file": sg.earned(graph, graph.records[weak[0]])[1] if weak and not met else None}


def ask_about(project: Project, move: str, named: List[str], scope: Scope) -> List[dict]:
    """Gaps the person has to judge. None of them changes the verdict."""
    graph, day, out = project.graph, project.today, []

    def ask(gap: str, label: str, ids: List[str], always: bool = False) -> None:
        if ids or always:
            out.append({"gap": gap, "label": label, "ids": ids})

    here = [graph.records[i] for i in sorted(scope.ids) if graph.records[i].spec]
    whole = not move and not named
    over = lambda r, key: [d for d in dated(r, key) if max(dated(r, "source"), default="") < d <= day.isoformat()]
    if move == "decide":
        ask(KILL, "what happens next? This choice does not wait for the rest",
            [f"{i} {hit}" + "".join(f"; nothing new should rest on {c} until you choose" for c in graph.linked(
                i, ("contradicts",), active=True)) for i, hit in sg.unanswered_hits(graph).items()
             if not named or scope.ids & {i, *graph.linked(i, ("monitors",))}])
        ask("evidence-turned", "does it still hold? The evidence under it turned after you chose. New dated words settle it",
            [f"{i} ({how})" for i, how in sg.turned(graph).items() if i in scope.ids])
    if move in ("explore", "shape"):
        ask("contested", "who is it true for? The evidence against it needs an answer, so start there",
            [f.id for f in project.found if f.rule == "contested" and f.severity == "warn" and f.id in scope.ids
             and (move == "explore" or hand_to(graph, f.rule, f.id) == move)])
    spared = floors(graph, move, project.start)[1] if move else []
    ask("not-on-file", f"not on file, and not asked for, because this project started at {project.start.title()}. Is any of "
        "it worth writing down now?", [n.what for n in spared])
    ask("untested-harm", "does any of it touch money, safety, personal data or a login? Then it needs its test first",
        [f"{some(sorted(left))} in {e.id}" for e in graph.of_type("epic") if e.status in DONE
         and (e.id in scope.ids or move == "explore" and not named) for left in [left_untested(graph, e)] if left])
    if move in ("decide", "shape", "explore"):
        ask("open-fault", "is it fixed yet? A user hit a fault that no test shows, and Build has it",
            [i for i, broken in sg.open_faults(graph).items() if not named or scope.ids & {i, *broken}])
    if move == "build":
        ask("held-back", "read these before you start: accepted rules that limit it",
            sorted({f"{said} on {r.id}" for r in here + ([] if named else graph.of_type("epic")) if r.status != "complete"
                    and r.type in ("feature", "journey", "epic") for said in sg.limits_on(graph, r.id)}))
    ask("kill-date-passed", "did we run this test? The date it set itself has passed",  # `reading-due` has the metrics
        [r.id for r in here if over(r, "kill_criteria")])
    kill = lambda i: graph.records[i].fields.get("kill_threshold")
    if move in ("build", "explore") or whole:
        ask("reading-against-threshold", "does this reading cross the kill threshold?",
            [f"{r.id} ({r.fields.get('value')}) on {k} (kill: {kill(k)})" for r in graph.of_type("reading")
             if not r.value("against_target")  # it says so itself, and the graph check reads it
             for k in graph.linked(r.id, ("monitors",), active=True) if k in scope.ids and kill(k)])
    if move == "build" and not graph.of_type("decision"):
        ask("no-technology-choice", "are you buying or reusing anything? No decision on it is on file, and some work "
            "needs none", [], always=True)
    features = [r for r in here if r.type == "feature"]
    top = [r.id for r in features if r.value("priority") == "P0"]
    if move in ("decide", "build") or whole:
        if features and not top:
            ask("no-p0", "no feature is P0, so what has to be in the first release?", [r.id for r in features])
        elif len(features) >= sg.SCOPE_BLOAT_MIN and len(top) == len(features):
            ask("all-p0", "every feature is P0, so which would you drop?", top)
    targets = [r.id for r in here if r.value("kind") == "Target" and not successor(graph, r.id)]
    ask("two-targets", "more than one Target rule: who comes first?", targets if targets[1:] else [])
    prices = [r.id for r in here if r.value("kind") == "Pricing" and not successor(graph, r.id)]
    ask("two-prices", "more than one Pricing rule: which one holds?", prices if prices[1:] else [])
    ask("small-print", "does the rest of the line take back its first word?",
        [f"{r.id} says `{textwrap.shorten(more, 60, placeholder='...')}`" for r in here for more in [small_print(r)] if more])
    if move == "learn":
        left = {e.id: sg.open_boxes(e) for e in scope.epics if e.status == "testing"}
        ask("open-boxes", "what is left to do or to walk through? Boxes not ticked",
            [f"{i} has {n}" for i, n in left.items() if n])
        ask("built-then-retired", "is it still in the product? Built, then rejected or replaced",
            sorted({i for e in scope.epics if e.status == "complete" for i in graph.linked(e.id, ("implements",))
                    if i in graph.records and not graph.records[i].active}))
    gaps = {g.gap: g for verb in sg.VERBS for g in sg.find_gaps(graph, verb, day, STALE_DAYS)}
    for name in ANY_GAPS + (MOVES[move].gaps if move else () if named else ALL_GAPS):
        if name in gaps:
            told = {i for q in out if q["gap"] == "reading-due" for i in q["ids"]} if name == "metric-without-reading" else ()
            ask(name, gaps[name].label[:1].lower() + gaps[name].label[1:],
                [i for i in gaps[name].ids if i in scope.ids and i not in told])
    stale = {i for q in out if q["gap"] == "stale-claims" for i in q["ids"]}
    ask("old-claims", f"claims written over {STALE_DAYS} days ago that newer links keep looking fresh",
        [r.id for r in here if r.kind == "claim" and r.id not in stale
         and any(True for _ in r.dates(day)) and (day - max(r.dates(day))).days > STALE_DAYS])
    return out


def no_need(project: Project, move: str, named: List[str]) -> Optional[Tuple[str, str]]:
    """Why this move needs no verdict, if it needs none: there is no hand-off to judge."""
    epics = [r for r in project.graph.records.values() if r.active and r.prefix == "EPIC"]
    if move == "explore" and not project.graph.of_type(*LEARNED) and not any(e.status == "complete" for e in epics):
        return "No release is on file yet", "Explore is where evidence comes from. This check is for the next round, after a release"
    if move == project.start == "learn" and not named and not epics:
        return ("The product was live before its records began, and no epic is on file",
                "Learn starts from what people do and say. This check is for the next thing you build")
    return None


def name_of(todo: List[dict]) -> str:
    """A short name for the first thing to fix: its ID, or what is missing."""
    return "" if not todo else todo[0].get("id") or re.sub(r"^there (?:is|are) | yet\b.*", "", todo[0]["what"], flags=re.S)


def judge(project: Project, move: str = "", ids: Iterable[str] = (), look_back: bool = True) -> dict:
    """The verdict on one move, on named records, or (with neither) on the whole graph."""
    graph, named, records = project.graph, sorted(set(ids)), project.graph.records
    scope = draw_scope(project, move, named)
    base = {"judged": scope.what, "root": str(graph.root), "read": {"records": len(records), "files": len(graph.files)}}
    skip = no_need(project, move, named)
    if skip:
        return dict(base, verdict=None, exit_code=NO_VERDICT, skip=skip)
    missing = missing_records(project, move, named, scope)
    found, outside = live_check(project, move, named, scope)
    blockers = rank(project, found, move)

    report = read_report(graph.root, graph)  # it may add a warning, never take one away
    report["used"] = report["state"] == "current" and not named and report["score"] < REPORT_FLOOR
    if report["used"]:
        blockers.append({
            "id": REPORT, "title": "", "severity": "warn", "accepted": None, "holds_up": [], "rests_on": [],
            "hand_to": "you", "findings": [{
                "rule": "readiness-report", "severity": "warn",
                "message": f"scores {report['gate']} at {report['score']:g}, below its floor of {REPORT_FLOOR}: "
                           + "; ".join(report["causes"])}]})
    elif report["state"] == "current":
        report["note"] += ("; a project score does not judge single records, so it was left out" if named
                           else "; it can only lower a verdict, so it changes nothing")

    todo = in_order(missing, blockers)
    verdict = "PASS" if not todo else "BLOCK" if any(i["severity"] == "error" for i in todo) else "WARN"
    begun = PATH.index(project.start) if project.start else 0
    before = PATH[begun:PATH.index(move)] if look_back and not named and move in PATH else ()
    proposed = sorted(i for i in scope.ids if records[i].status == "proposed")
    features = [records[i] for i in scope.ids if records[i].type == "feature"]
    return dict(
        base, verdict=verdict, exit_code=EXIT[verdict],
        scope={"move": move or None, "named": named, "rule": scope.rule, "starts": len(scope.starts),
               "ids": sorted(scope.ids)},
        to_fix=todo, missing=missing, blockers=blockers, starts_at=project.start or None,
        start_line=start_line(project, move),
        features={"in_scope": len(features), "accepted": sum(r.status == "accepted" for r in features)},
        path=[{"move": m, "verdict": r["verdict"], "first": name_of(r["to_fix"]),
               "hand_to": r["to_fix"][0]["hand_to"] if r["to_fix"] else ""}
              for m in before for r in [judge(project, m, look_back=False)]],
        weakest=weakest_point(project, scope.ids),
        research=weakest_point(project, [i for i in scope.ids if records[i].kind == "claim"]
                               or [r.id for r in graph.of_type(*CLAIMS)]),
        noted=[{"id": f.id, "rule": f.rule, "message": f.message} for f in found
               if f.severity == "info" and f.rule != "awaiting-review"],
        questions=ask_about(project, move, named, scope),
        proposed=proposed, waiting=[i for i in proposed if records[i].type in CHOICES],
        inactive=[i for i in named if i in records and not records[i].active], untyped=scope.untyped,
        elsewhere={"errors": sorted({f"{f.id} {f.rule}" for f in outside if f.severity == "error"}),
                   "warnings": sum(f.severity == "warn" for f in outside)},
        readiness_report=report)


# ----------------------------------------------------------------------------- output


def agreed(result: dict) -> str:
    """Moving to Build: how many of the features the person has said yes to, unless it is all of them."""
    total, yes = result["features"]["in_scope"], result["features"]["accepted"]
    if result["scope"]["move"] != "build" or yes == total:
        return ""
    if total == 1:
        return " Its one feature is not accepted yet."
    return f" {yes or 'None'} of the {total} features {'is' if yes < 2 else 'are'} accepted{'' if yes else ' yet'}."


def due_first(result: dict) -> str:
    """Moving to Decide: what a Kill Threshold that was hit asks of them, before a tired reader stops."""
    hits = [text.split(" ")[0] for q in result["questions"] if q["gap"] == KILL for text in q["ids"]]
    return f" The choice about {some(hits, 3)} cannot wait: a Kill Threshold was hit." if hits else ""


def headline(result: dict) -> List[str]:
    """Whether to go on, why, and what to fix first."""
    todo, scope = result["to_fix"], result["scope"]
    if not todo:
        waiting = result["waiting"]
        first = "Nothing found against it, so you decide." if scope["move"] else \
            "Nothing found against it. What a move needs was not checked."
        if waiting:
            first += f" Still waiting for your yes or no: {some(waiting)}."
        low = result["weakest"]
        why = f"the weakest thing in it is {thin_choice(low)}" if low["choices"] else \
            f"at its weakest it rests on {low['confidence']}/5, stated honestly" if low["ids"] else "the records hold together"
        return [f"PASS: {result['judged']}. {first}{agreed(result)}{due_first(result)}", f"Why: {why}.", "Fix first: nothing."]
    top, more = todo[0], len(todo) - 1
    risk = top.get("accepted")
    if scope["move"]:
        meaning = "Stop." if result["verdict"] == "BLOCK" else "Not yet."
    else:
        meaning = "Do not build on it yet." if result["verdict"] == "BLOCK" else "Fix this before you lean on it."
    if risk and not risk["due"]:
        meaning = f"Only risks you already accepted are left ({risk['rule']}), so going on is your call" + (
            ", unless it touches money, safety, personal data or a login." if top["findings"][0]["rule"] == "closed-untested" else ".")
    if "id" in top:
        name = top["id"] + (f" ({textwrap.shorten(top['title'], 70, placeholder='...')})" if top["title"] else "")
        said, fix = top["findings"][0]["message"], FIXES.get(top["findings"][0]["rule"], "do what line 2 says")
        said = re.sub(r"(.*); (?:link|reread|run|write (?:one|that)|finish|add|take|fix) .*", r"\1", said)  # line 3 says how
        said = re.sub("; (?:in Decide, )?" + re.escape(fix), "", said).split(" (or ")[0]
        what, fix = f"{name}: {said}", f"{top['id']}: {fix}"
    else:
        what, fix = top["what"], top["fix"]
    return [f"{result['verdict']}: {result['judged']}. {meaning}{agreed(result)}{due_first(result)}",
            f"Why: {what}." + (f" {more} more below." if more else ""), f"Fix first: {fix} → {who(top)}" + (f". Then {top['then']}." if top.get("then") else ".")]


def who(item: dict) -> str:
    return item["hand_to"] if item["hand_to"] == "you" else item["hand_to"].title()


def thin_choice(low: dict) -> str:
    """The choices with least behind them, in the shared script's words. Never a score."""
    return f"{low['choices'][0]}, {low['behind']}" + (f"; also {some(low['choices'][1:])}" if low["choices"][1:] else "")


def weakest_line(result: dict) -> str:
    low, research = result["weakest"], result["research"]
    told = f"{research['confidence']}/5 on {some(research['ids'])}"
    if low["choices"]:
        return f"Weakest point: {thin_choice(low)}." + (f" In the research itself: {told}." if research["ids"] else "")
    if low["ids"]:
        return f"Weakest point: {low['confidence']}/5 on {some(low['ids'])}."
    return "Weakest point: nothing in this move rests on evidence yet" + (f"; the research is at {told}." if research["ids"] else ".")


def show(result: dict, limit: int) -> str:
    where = f"Read {plural(result['read']['records'], 'record')} from {plural(result['read']['files'], 'file')} in {result['root']}."
    if result["verdict"] is None:
        return "\n".join([f"NO VERDICT NEEDED: {result['judged']}. {result['skip'][0]}, so go ahead.",
                          f"Why: {result['skip'][1]}.",
                          "Fix first: nothing. To see which claims are weakest, use --all.", "", where])
    out = headline(result) + [weakest_line(result)]
    if result["start_line"]:
        out.append("Is this product already live? Then it can start here. On their yes, with their words, "
                   f"{result['scope']['move'].title()} adds this near the top of PRD.md: `{result['start_line']}`")
    todo = result["to_fix"]
    if todo[1:] or todo and (todo[0].get("holds_up") or todo[0].get("accepted") or todo[0].get("findings", [])[1:]):
        out += ["", "To fix, in order:"]
        place = {item.get("id"): n for n, item in enumerate(todo, 1)}
        for n, item in enumerate(todo[:limit], 1):
            if "id" not in item:
                out += [f"  {n}. [missing] {item['what']} → {who(item)}", f"       {item['fix']}"]
                continue
            out.append(f"  {n}. [{item['severity']}] {item['id']}" + (f" | {item['title']}" if item["title"] else "")
                       + f" → {who(item)}")
            out += [f"       {f['rule']}: {f['message']}" for f in item["findings"]]
            if item["accepted"]:
                risk = item["accepted"]
                out.append(f"       accepted risk: {risk['rule']}, " + (
                    f"its review date has passed ({risk['until']})" if risk["due"] else f"look again: {risk['until']}"))
            if item["holds_up"]:
                out.append(f"       holds up {plural(len(item['holds_up']), 'active record')}: {some(item['holds_up'])}")
            if item["rests_on"]:
                out.append("       rests on " + ", ".join(f"{i} (no. {place[i]})" for i in item["rests_on"][:3])
                           + ", so look there first")
        if len(todo) > limit:
            out.append(f"  and {len(todo) - limit} more (--limit {len(todo)} shows all)")
    out.append("")
    before = [p for p in result["path"] if p["verdict"] != "PASS" and p["first"] != name_of(todo)]
    if before:  # line 3 has said the rest
        out.append("Earlier on the path: " + "; ".join(
            f"{p['move'].title()} is {p['verdict']} ({p['first']} → {who(p)})" for p in before) + ".")
    if result["weakest"]["next_target"]:
        out.append(f"To raise {result['weakest']['ids'][0]}: {result['weakest']['next_target']}. On file: "
                   f"{result['weakest']['on_file']}")
    scored = [f["id"] for f in result["noted"] if f["rule"] == "choice-scored"]
    if scored:
        out.append(f"Noted: {some(scored)} still {'have' if scored[1:] else 'has'} a **Confidence:** line. Only evidence and claims "
                   "carry one, so take it out. It changes no verdict.")
    for f in (f for f in result["noted"] if f["rule"] != "choice-scored"):
        out.append(f"{'Contested, though support is ahead' if f['rule'] == 'contested' else 'Noted'}: {f['id']}, {f['message']}")
    if result["questions"]:
        out.append("Ask about (no effect on the verdict):")
        out += [f"  - {q['label']}" + (f": {some(q['ids'])}" if q["ids"] else "") for q in result["questions"]]
    if result["scope"]["move"] == "learn":
        out.append("Not checked: walk-throughs, how you undo it, what alerts you, who reads the feedback, and whether the code "
                   "matches the specs.")
    size = len(result["scope"]["ids"])
    if result["proposed"]:
        others = [i for i in result["proposed"] if i not in result["waiting"]]
        out.append(f"Still Proposed, {len(result['proposed'])} of {size}: " + "; ".join(filter(None, [
            f"choices {some(result['waiting'], 8)}" if result["waiting"] else "", some(others, 8)])))
    out.append(f"Scope (draft rule): {result['scope']['rule']}. {plural(size, 'record')}. {where}")
    beyond = result["elsewhere"]
    if beyond["errors"] or beyond["warnings"]:
        out.append("Outside this scope, not counted: " + "; ".join(filter(None, [
            f"{plural(len(beyond['errors']), 'error')}: {some(beyond['errors'])}" if beyond["errors"] else "",
            plural(beyond["warnings"], "warning") if beyond["warnings"] else ""])) + ".")
    out.append(f"Readiness report: {result['readiness_report']['note']}.")
    return "\n".join(out)


# ----------------------------------------------------------------------------- command line


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:  # argparse exits 2, which means BLOCK here
        self.print_usage(sys.stderr)
        self.exit(NO_VERDICT, f"error: {message}\n")


def main(argv: Optional[List[str]] = None) -> int:
    parser = Parser(prog="verdict.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("ids", nargs="*", metavar="ID", help="judge these records; with --to, that move for this slice")
    parser.add_argument("--to", type=str.lower, choices=sorted(MOVES), help="the verb you are moving to")
    parser.add_argument("--all", action="store_true", help="judge the whole graph")
    parser.add_argument("--repo", help="project root (default: nearest folder with SoT/ or PRD.md)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--limit", type=int, default=5, help="how many items to list (default 5)")
    parser.add_argument("--today", type=sg.iso_date, help="the date ages count from (default today)")
    args = parser.parse_intermixed_args(argv)
    ids = [i.upper() for raw in args.ids for i in re.split(r"[,\s]+", raw) if i]
    if args.all == bool(ids or args.to):
        parser.error("name what to judge: --to VERB (with record IDs for one slice), record IDs, or --all alone")
    for i in ids:
        if not re.fullmatch(sg.ID_PATTERN, i):
            hint = f"; did you mean --to {i.lower()}?" if i.lower() in MOVES else ""
            parser.error(f"{i!r} is not a record ID" + hint)
    if args.limit < 1:
        parser.error("--limit needs 1 or more")
    try:
        root = Path(args.repo).resolve() if args.repo else sg.find_root(Path.cwd())
        if not root.is_dir():
            parser.error(f"{root} is not a folder")
        result = judge(Project(sg.load_graph(root), args.today or date.today()), args.to or "", ids)
        text = json.dumps(result, indent=2) if args.json else show(result, args.limit)
    except Exception as exc:  # no script, no verdict: never let a crash exit 1 and read as WARN
        print(f"No verdict: the check failed ({type(exc).__name__}: {exc})", file=sys.stderr)
        return NO_VERDICT
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        print(text, flush=True)
    except BrokenPipeError:  # the reader stopped early (`| head`); a traceback would exit 1, which means WARN
        os._exit(result["exit_code"])
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
