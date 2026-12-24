#!/usr/bin/env python3
"""verdict.py: is this sound enough to go on? One verdict, and what to fix first.

Read-only. Python 3.8+ standard library, no model, no network. It runs the live graph check in
the sibling sot_graph.py, keeps the findings that touch the move, and ranks them. It has no
score of its own.

  verdict.py --to shape|decide|build|learn|explore   the move the person is about to make
  verdict.py ID [ID ...]                             these records and what they rest on
  verdict.py --all                                   the whole graph, for a health review

Add --json for machine-readable output, --repo PATH when not in the project root, --limit N to
list more findings, --today YYYY-MM-DD for repeatable ages.

The verdict
  BLOCK  any error, or nothing to judge: a record the move starts from does not exist yet
  WARN   no error, but any warning. Not yet: fix it, or the person accepts the named risk in
         their own words. The verdict stays WARN either way
  PASS   neither. It supports the person's decision and never makes it
Low confidence that is stated honestly is not a warning, so the weakest confidence in scope is
always printed.

What is in scope for a move (draft; playbooks/gate-review.md has the same table)
  1. Start from the active, typed records the next verb reads first:
       decide   every claim and all evidence, plus features, metrics and journeys once they exist
       shape    every rule and every claim
       build    every feature, metric, journey and decision
       learn    every epic in Testing or Complete, and the tests on its specs
       explore  every feedback, reading, opportunity, lesson and metric
  2. Add everything those records rest on, through any number of links, and the evidence that
     contradicts them.
  3. Leave out rejected and superseded records. Findings elsewhere are counted, not judged, except
     text that could not be read at all: it may hide a record this move rests on.
A record rests on what it is informed by, derived from, supported by or designed for, on what it
requires, depends on, implements, enforces, verifies or monitors, on its parts, and on the rules
that constrain it.

What must exist (else BLOCK, "nothing to judge")
  decide   a claim
  shape    a Product Type rule and a Target rule
  build    a feature, a metric, a journey and a build, buy or reuse decision
  learn    an epic in Testing or Complete, and a test on one of its specs
  explore  a feedback, reading, opportunity or lesson record

Ranking: errors before warnings, then by how many active records rest on the record.

The readiness report (status/readiness.json) is read, never made: `readiness.py run` deletes the
old report before it starts, so only the person runs it. A current report that scores its stage
below 70 adds one warning, so it can lower PASS to WARN and never raises anything. A report that
is older than the records, unreadable, or without a stage score is named and left out.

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
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, List, NamedTuple, NoReturn, Optional, Set, Tuple

sys.dont_write_bytecode = True  # or Python leaves a __pycache__ beside the script
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import sot_graph as sg
except Exception as exc:  # a traceback would exit 1, which means WARN
    print(f"No verdict: sot_graph.py could not be loaded ({exc})", file=sys.stderr)
    sys.exit(3)

EXIT = {"PASS": 0, "WARN": 1, "BLOCK": 2}
NO_VERDICT = 3
REPORT = "status/readiness.json"
REPORT_FLOOR = 70  # the readiness report's own pass mark
CLAIMS, EVIDENCE, CHOICES = (tuple(k for k, t in sg.TYPES.items() if t.kind == kind)
                             for kind in ("claim", "evidence", "decision"))
UNREAD = ("unclosed-block", "unreadable-heading")  # part of a file could not be read at all

# ----------------------------------------------------------------------------- moves


class Need(NamedTuple):
    what: str                              # read after "no ..."
    prefix: str                            # where older, untyped versions of it would be
    verb: str                              # who writes it
    met: Callable[[List[sg.Record]], bool]  # judged on the records the move starts from


class Move(NamedTuple):
    starts: str
    find: Callable[[sg.Graph], List[sg.Record]]
    needs: Tuple[Need, ...]
    gaps: Tuple[str, ...]                  # sot_graph.py gaps worth a question; never a finding


def need(what: str, prefix: str, verb: str, *types: str, kind: str = "") -> Need:
    return Need(what, prefix, verb, lambda recs: any(
        r.type in types and (not kind or r.value("kind") == kind) for r in recs))


def built(graph: sg.Graph) -> List[sg.Record]:
    epics = [e for e in graph.of_type("epic") if e.status in ("testing", "complete")]
    specs = {i for e in epics for i in graph.linked(e.id, ("implements",))}
    return epics + [t for t in graph.of_type("test") if specs & set(graph.linked(t.id, ("verifies",)))]


LEARNED = ("feedback", "reading", "opportunity", "lesson")
MOVES: Dict[str, Move] = {
    "decide": Move(
        "every claim and all evidence, plus features, metrics and journeys once they exist",
        lambda g: g.of_type(*CLAIMS, *EVIDENCE, "feature", "metric", "journey"),
        (need("claim about a problem or a market", "CFD", "explore", *CLAIMS),),
        ("stale-claims", "value-without-feature", "feature-without-journey")),
    "shape": Move(
        "every rule and every claim",
        lambda g: g.of_type("rule", *CLAIMS),
        (need("Product Type rule", "BR", "decide", "rule", kind="Product Type"),
         need("Target rule", "BR", "decide", "rule", kind="Target")),
        ("stale-claims", "review-due")),
    "build": Move(
        "every feature, metric, journey and decision",
        lambda g: g.of_type("feature", "metric", "journey", "decision"),
        (need("feature", "FEA", "shape", "feature"), need("metric", "KPI", "shape", "metric"),
         need("journey", "UJ", "shape", "journey"),
         need("build, buy or reuse decision", "TECH", "decide", "decision")),
        ("stale-claims", "review-due", "value-without-feature", "feature-without-journey")),
    "learn": Move(
        "every epic in Testing or Complete, and the tests on its specs", built,
        (need("epic in Testing or Complete", "EPIC", "build", "epic"),
         need("test on its specs", "TEST", "build", "test")),
        ("spec-without-test",)),
    "explore": Move(
        "every feedback, reading, opportunity, lesson and metric",
        lambda g: g.of_type("metric", *LEARNED),
        (need("feedback, reading, opportunity or lesson record", "CFD", "learn", *LEARNED),),
        ("metric-without-reading",)),
}
ALL_GAPS = ("stale-claims", "undated-claims", "review-due", "value-without-feature",
            "feature-without-journey", "spec-without-test", "metric-without-reading")

# ----------------------------------------------------------------------------- what rests on what

RESTS_ON_TARGET = {"informed-by", "derived-from", "designed-for", "requires", "depends-on",
                   "implements", "enforces", "verifies", "monitors"}
RESTS_ON_SOURCE = {"supports", "part-of", "constrains"}  # the claim, the whole, the limited record


class Links:
    """Typed links between active records, read as "this one rests on that one"."""

    def __init__(self, graph: sg.Graph) -> None:
        self.below: Dict[str, Set[str]] = defaultdict(set)    # what a record rests on
        self.above: Dict[str, Set[str]] = defaultdict(set)    # what rests on a record
        self.against: Dict[str, Set[str]] = defaultdict(set)  # the evidence that contradicts it
        active = {i for i, r in graph.records.items() if r.active}
        for e in graph.edges:
            if not e.typed or e.source not in active or e.target not in active:
                continue
            if e.predicate == "contradicts":
                self.against[e.target].add(e.source)
            elif e.predicate in RESTS_ON_TARGET or e.predicate in RESTS_ON_SOURCE:
                top, base = ((e.source, e.target) if e.predicate in RESTS_ON_TARGET
                             else (e.target, e.source))
                self.below[top].add(base)
                self.above[base].add(top)

    def rests_on(self, ids: Iterable[str]) -> Set[str]:
        """These records, all they rest on, and the evidence against any of it."""
        return self._walk(ids, self.below, self.against)

    def holds_up(self, rid: str) -> List[str]:
        return sorted(self._walk([rid], self.above) - {rid})

    @staticmethod
    def _walk(ids: Iterable[str], *maps: Dict[str, Set[str]]) -> Set[str]:
        queue = list(ids)
        seen = set(queue)
        while queue:
            rid = queue.pop()
            for found in (i for m in maps for i in m.get(rid, ())):
                if found not in seen:
                    seen.add(found)
                    queue.append(found)
        return seen


# ----------------------------------------------------------------------------- readiness report


def dicts(value: object) -> List[dict]:
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def read_report(root: Path, graph: sg.Graph) -> dict:
    """The old readiness report, if there is one, and whether it still describes these files."""
    path = root / REPORT
    if not path.is_file():
        return {"state": "none", "note": "none, so the graph check alone gave this verdict"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        when = datetime.fromisoformat(str(data["last_computed"]).replace("Z", "+00:00"))
        when = when if when.tzinfo else when.replace(tzinfo=timezone.utc)
        summary = data["summary"]
        gate, score = str(summary["current_stage"]["target"]), summary["current_stage"]["score"]
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 100:
            raise ValueError("no usable score")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
        return {"state": "unreadable", "note": f"{REPORT} is unreadable or has no stage score; left out"}
    out = {"computed": when.isoformat(), "gate": gate, "score": score}
    day = when.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    scored = data.get("sot_files") if isinstance(data.get("sot_files"), dict) else {}
    newer = [f for f in graph.files if (root / f).stat().st_mtime > when.timestamp()]
    gone = [f for f in scored if not (root / f).is_file()]
    if newer or gone or when > datetime.now(timezone.utc):
        why = (f"{newer[0]} changed since" if newer else f"{gone[0]} is gone since" if gone
               else "its date is in the future")
        return dict(out, state="stale", note=f"historical, from {day}; {why}, so it was left out "
                    f"(it said {score:g} for {gate})")
    passing, total = summary.get("sot_files_passing"), summary.get("sot_files_total")
    count = f"; {passing} of {total} files pass its floor" if total else ""
    out["state"] = "current"
    out["note"] = f"current, from {day}: it scores {gate} at {score:g} of 100{count}"
    if score < REPORT_FLOOR:
        stages = data.get("stages") if isinstance(data.get("stages"), dict) else {}
        stage = stages.get(gate) if isinstance(stages.get(gate), dict) else {}
        unmet = sorted(dicts(stage.get("unmet_criteria")), key=lambda u: u.get("severity") != "high")
        causes = [str(u["reason"]).rstrip(".") for u in unmet if u.get("reason")][:2]
        for top in dicts(summary.get("top_blockers"))[:1]:
            epics = top.get("blocking_epics") if isinstance(top.get("blocking_epics"), list) else []
            causes.append(f"{top.get('file')} holds up {', '.join(map(str, epics)) or 'no epic'}")
        out["causes"] = causes or ["the report names no cause"]
    return out


# ----------------------------------------------------------------------------- the verdict


def worth(graph: sg.Graph, rec: sg.Record) -> Optional[int]:
    """What a claim, choice or design is good for: its stated confidence, capped at what it earns
    or borrows. None for evidence (one observation, on another scale), epics, tests and lessons."""
    limit = sg.ceiling_of(graph, rec) if rec.spec else None
    return min(rec.confidence, limit[0]) if limit and rec.confidence else None


def some(ids: List[str], limit: int = 5) -> str:
    return ", ".join(ids[:limit]) + (f" and {len(ids) - limit} more" if len(ids) > limit else "")


def listed(words: List[str]) -> str:
    return " and ".join(filter(None, [", ".join(words[:-1]), words[-1]]))


def hand_to(graph: sg.Graph, rule: str, rid: str) -> str:
    if rule in ("conflict", "contested"):
        return {"conflict": "decide", "contested": "explore"}[rule]
    rec = graph.records.get(rid)
    if rec and rec.spec:
        return rec.spec.verb
    prefix = (rec.prefix if rec else rid.split("-")[0])
    verbs = {t.verb for t in sg.TYPES.values() if t.prefix == prefix} if prefix != "CFD" else {"explore"}
    return verbs.pop() if len(verbs) == 1 and (rec or rid == prefix) else "the person"


class Scope(NamedTuple):
    what: str                  # what is being judged, in words
    rule: str                  # how the scope was drawn, in words
    starts: List[sg.Record]    # the typed records it starts from
    ids: Set[str]              # those, and everything they rest on
    untyped: Set[str]          # active records here that no type check can read


def draw_scope(graph: sg.Graph, links: Links, move: str, named: List[str]) -> Scope:
    active = {i: r for i, r in graph.records.items() if r.active}
    if move:
        plan = MOVES[move]
        starts = plan.find(graph)
        ids = links.rests_on(r.id for r in starts)
        prefixes = {n.prefix for n in plan.needs} | {r.prefix for r in starts}
        untyped = {i for i, r in active.items() if not r.spec and (i in ids or r.prefix in prefixes)}
        return Scope(f"the move to {move.title()}", plan.starts + ", with everything they rest on",
                     starts, ids, untyped)
    ids = links.rests_on(i for i in named if i in active) if named else set(active)
    return Scope(", ".join(named) or "the whole graph",
                 "the named records and everything they rest on" if named else "every active record",
                 [active[i] for i in named or active if i in active and active[i].spec], ids,
                 {i for i in ids if not active[i].spec})


def missing_records(graph: sg.Graph, move: str, named: List[str], scope: Scope) -> List[dict]:
    """What has to exist before there is anything to judge, one item per verb that has work to do."""
    active = [r for r in graph.records.values() if r.active]
    out: List[dict] = []
    if not any(r.spec for r in active):
        if active:
            out.append({"what": f"{len(active)} record(s) have no Type from the protocol, so none can be "
                                "judged", "hand_to": "the person"})
        else:
            out.append({"what": "there are no records yet" if graph.files else
                        f"{graph.root} has no SoT/, PRD.md or epics/; is it the project root?",
                        "hand_to": "explore"})
    elif move:
        lacking = [n for n in MOVES[move].needs if not n.met(scope.starts)]
        for verb in dict.fromkeys(n.verb for n in lacking):
            mine = [n for n in lacking if n.verb == verb]
            old = sorted(i for i in scope.untyped if graph.records[i].prefix in {n.prefix for n in mine})
            out.append({"what": listed([f"no {n.what}" for n in mine]) + f" yet, and {move.title()} "
                        "starts there" + (f" (no Type from the protocol: {some(old)})" if old else ""),
                        "hand_to": verb})
    elif named and not scope.starts and all(i in graph.records for i in named):
        out.append({"what": "; ".join(
            f"{i} has no Type from the protocol" if graph.records[i].active
            else f"{i} is {graph.records[i].status}" for i in named), "hand_to": "the person"})
    if move == "explore" and out:
        out[0]["what"] += " (a first round of Explore needs no check)"
    return out


def live_check(graph: sg.Graph, move: str, named: List[str],
               scope: Scope) -> Tuple[List[sg.Finding], List[sg.Finding]]:
    """Findings on the records in scope and the files that hold them, then all the others."""
    asked = scope.ids | scope.untyped | {i for i in named if i not in graph.records}
    held_in = {graph.records[i].file for i in asked if i in graph.records}
    all_files = {r.file for r in graph.records.values()}
    # Without IDs check_graph judges everything, so an empty scope must not be passed on.
    found = [f for f in (sg.check_graph(graph, asked) if asked else [])
             if not f.id.endswith(".md") or f.id in held_in or f.id not in all_files]
    seen = {(f.rule, f.id, f.message) for f in found}
    rest = [f for f in sg.check_graph(graph) if (f.rule, f.id, f.message) not in seen]
    if move:  # whatever hides records could hide one this move rests on, or one against it
        found += [f for f in rest if f.rule in UNREAD]
        rest = [f for f in rest if f.rule not in UNREAD]
    return found, rest


def rank(graph: sg.Graph, links: Links, found: List[sg.Finding]) -> List[dict]:
    """One blocker per record: errors first, then by how many active records rest on it."""
    by_id: Dict[str, List[sg.Finding]] = defaultdict(list)
    for f in found:
        if f.severity in ("error", "warn"):
            by_id[f.id].append(f)
    out = [{
        "id": rid, "title": graph.records[rid].title if rid in graph.records else "",
        "severity": "error" if any(f.severity == "error" for f in fs) else "warn",
        "findings": [{"rule": f.rule, "severity": f.severity, "message": f.message} for f in fs],
        "holds_up": links.holds_up(rid), "hand_to": hand_to(graph, fs[0].rule, rid),
    } for rid, fs in by_id.items()]
    out.sort(key=lambda b: (b["severity"] != "error", -len(b["holds_up"]), b["id"]))
    for b in out:  # many symptoms, one cause: which other flagged records does this one stand on?
        b["rests_on"] = [o["id"] for o in out if b["id"] in o["holds_up"] and o["id"] not in b["holds_up"]]
    return out


def judge(graph: sg.Graph, move: str = "", ids: Iterable[str] = (), today: Optional[date] = None) -> dict:
    """The verdict on one move, on named records, or (with neither) on the whole graph."""
    links, named, records = Links(graph), sorted(set(ids)), graph.records
    scope = draw_scope(graph, links, move, named)
    missing = missing_records(graph, move, named, scope)
    found, outside = live_check(graph, move, named, scope)
    blockers = rank(graph, links, found)

    report = read_report(graph.root, graph)  # it may add a warning, never take one away
    report["used"] = report["state"] == "current" and not named and report["score"] < REPORT_FLOOR
    if report["used"]:
        because = "; ".join(report["causes"])
        blockers.append({
            "id": REPORT, "title": "", "severity": "warn", "holds_up": [], "rests_on": [],
            "hand_to": "the person", "findings": [{
                "rule": "readiness-report", "severity": "warn",
                "message": f"scores {report['gate']} at {report['score']:g}, below its floor of "
                           f"{REPORT_FLOOR}" + (f": {because}" if because else "")}]})
    elif report["state"] == "current":
        report["note"] += ("; a project score does not judge single records, so it was left out" if named
                           else "; it can only lower a verdict, so it changes nothing")

    errors = missing or any(b["severity"] == "error" for b in blockers)
    verdict = "BLOCK" if errors else "WARN" if blockers else "PASS"

    rated = {i: w for i in scope.ids for w in [worth(graph, records[i])] if w}
    low = min(rated.values()) if rated else None
    weakest = sorted((i for i, w in rated.items() if w == low), key=lambda i: (-len(links.holds_up(i)), i))
    wanted = MOVES[move].gaps if move else ("stale-claims", "review-due") if named else ALL_GAPS
    gaps = {g.gap: g for verb in sg.VERBS for g in sg.find_gaps(graph, verb, today or date.today(), 90)}
    questions = [{"gap": n, "label": gaps[n].label, "ids": hit} for n in wanted if n in gaps
                 for hit in [[i for i in gaps[n].ids if i in scope.ids]] if hit]
    unproved = sorted(r.id for r in scope.starts if move == "learn" and r.type == "test"
                      and not r.fields.get("result", "").lower().startswith("pass"))
    if unproved:  # sot_graph.py does not read a Result, so this stays a question
        questions.insert(0, {"gap": "test-not-passing", "label": "Tests with no passing Result", "ids": unproved})
    return {
        "verdict": verdict, "exit_code": EXIT[verdict], "judged": scope.what,
        "scope": {"move": move or None, "named": named, "rule": scope.rule,
                  "starts": len(scope.starts), "ids": sorted(scope.ids)},
        "missing": missing, "blockers": blockers,
        "weakest": {"confidence": low, "ids": weakest,
                    "next_target": records[weakest[0]].fields.get("next_target") if weakest else None},
        "contested": [{"id": f.id, "message": f.message} for f in found
                      if f.rule == "contested" and f.severity == "info"],
        "questions": questions,
        "proposed": sorted(i for i in scope.ids if records[i].status == "proposed"),
        "choices": sorted(i for i in scope.ids if records[i].type in CHOICES),
        "inactive": [i for i in named if i in records and not records[i].active],
        "untyped": sorted(scope.untyped),
        "elsewhere": {s: sum(f.severity == s for f in outside) for s in ("error", "warn")},
        "readiness_report": report,
    }


# ----------------------------------------------------------------------------- output

MEANING = {
    "PASS": "The checks found nothing against it. The person decides.",
    "WARN": "Not yet: fix the list, or the person accepts the named risk in their own words.",
    "BLOCK": "Stop: fix the first item and check again.",
}


def show(result: dict, limit: int) -> str:
    """The first three lines carry the answer: the verdict, what to fix first, the weakest point."""
    missing, blockers, low = result["missing"], result["blockers"], result["weakest"]
    meaning = (MEANING[result["verdict"]] if not missing else "Nothing to judge yet."
               if not result["scope"]["starts"] else "Stop: something it starts from is missing.")
    out = [f"{result['verdict']}: {result['judged']}. {meaning}"]
    verb = lambda item: item["hand_to"] if " " in item["hand_to"] else item["hand_to"].title()
    if missing:
        out.append(f"Fix first: {missing[0]['what']}. Hand to {verb(missing[0])}.")
    elif blockers:
        top = blockers[0]
        first = top["findings"][0]
        out.append(f"Fix first: {top['id']}, {first['rule']}: {first['message']}. Hand to {verb(top)}.")
    else:
        out.append("Fix first: nothing.")
    out.append(f"Weakest point: {low['confidence']}/5 on {some(low['ids'])}." if low["ids"]
               else "Weakest point: unknown, no claim or choice in scope has a confidence.")
    if missing or blockers:
        out += ["", "To fix, in order (errors first, then by how many active records rest on it):"]
        lines = [[f"[missing] {m['what']} (hand to {verb(m)})"] for m in missing]
        place = {b["id"]: n for n, b in enumerate(blockers, len(missing) + 1)}
        for b in blockers:
            title = f" | {b['title']}" if b["title"] else ""
            lines.append([f"[{b['severity']}] {b['id']}{title} (hand to {verb(b)})"]
                         + [f"{f['rule']}: {f['message']}" for f in b["findings"]])
            if b["holds_up"]:
                lines[-1].append(f"holds up {len(b['holds_up'])} active record(s): {some(b['holds_up'])}")
            if b["rests_on"]:
                lines[-1].append("rests on " + ", ".join(f"{i} (no. {place[i]})" for i in b["rests_on"][:3])
                                 + ", so look there first")
        for n, item in enumerate(lines[:limit], 1):
            out += [f"  {n}. {item[0]}"] + [f"       {line}" for line in item[1:]]
        if len(lines) > limit:
            out.append(f"  and {len(lines) - limit} more (--limit {len(lines)} shows all)")
    out.append("")
    if low["next_target"]:
        out.append(f"To raise {low['ids'][0]}: {low['next_target']}")
    for c in result["contested"]:
        out.append(f"Contested, though support is ahead: {c['id']}, {c['message']}")
    for q in result["questions"]:
        out.append(f"Ask about (no effect on the verdict): {q['label'].lower()}: {some(q['ids'])}")
    size = len(result["scope"]["ids"])
    if result["proposed"]:
        choices = [i for i in result["proposed"] if i in result["choices"]]
        others = [i for i in result["proposed"] if i not in choices]
        out.append(f"Still Proposed, {len(result['proposed'])} of {size}: " + "; ".join(filter(None, [
            f"choices {some(choices, 8)}" if choices else "", some(others, 8)])))
    if result["inactive"]:
        out.append(f"Left out, no longer active: {some(result['inactive'])}")
    if result["untyped"]:
        out.append(f"Only their links were checked, no Type from the protocol: {some(result['untyped'])}")
    out.append(f"Scope (draft rule): {result['scope']['rule']}. {size} record(s).")
    beyond = result["elsewhere"]
    if beyond["error"] or beyond["warn"]:
        out.append(f"Outside this scope, not counted: {beyond['error']} error(s), {beyond['warn']} warning(s).")
    out.append(f"Readiness report: {result['readiness_report']['note']}.")
    return "\n".join(out)


# ----------------------------------------------------------------------------- command line


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:  # argparse exits 2, which means BLOCK here
        self.print_usage(sys.stderr)
        self.exit(NO_VERDICT, f"error: {message}\n")


def main(argv: Optional[List[str]] = None) -> int:
    parser = Parser(prog="verdict.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("ids", nargs="*", metavar="ID", help="judge these records and what they rest on")
    parser.add_argument("--to", type=str.lower, choices=sorted(MOVES), help="the verb you are moving to")
    parser.add_argument("--all", action="store_true", help="judge the whole graph")
    parser.add_argument("--repo", help="project root (default: nearest folder with SoT/ or PRD.md)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--limit", type=int, default=5, help="how many items to list (default 5)")
    parser.add_argument("--today", type=sg.iso_date, help="the date ages count from (default today)")
    args = parser.parse_intermixed_args(argv)
    ids = [i.upper() for raw in args.ids for i in re.split(r"[,\s]+", raw) if i]
    if bool(ids) + bool(args.to) + args.all != 1:
        parser.error("name one thing to judge: --to VERB, record IDs, or --all")
    for i in ids:
        if not re.fullmatch(sg.ID_PATTERN, i):
            hint = f"; did you mean --to {i.lower()}?" if i.lower() in MOVES else ""
            parser.error(f"{i!r} is not a record ID" + hint)
    if args.limit < 1:
        parser.error("--limit needs 1 or more")
    root = Path(args.repo).resolve() if args.repo else sg.find_root(Path(os.getcwd()))
    if not root.is_dir():
        parser.error(f"{root} is not a folder")
    try:
        result = judge(sg.load_graph(root), args.to or "", ids, args.today)
        text = json.dumps(result, indent=2) if args.json else show(result, args.limit)
    except Exception as exc:  # no script, no verdict: never let a crash exit 1 and read as WARN
        print(f"No verdict: the check failed ({type(exc).__name__}: {exc})", file=sys.stderr)
        return NO_VERDICT
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(text)
    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
