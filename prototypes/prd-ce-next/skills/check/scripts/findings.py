"""findings.py: what Check looks for that `sot_graph.py check` does not. Used by verdict.py only.

The graph check asks if each record is well formed. These ask if a move can trust it: did anyone
answer the evidence against it, could every record be read, and was the work tested. Read-only,
standard library, no model, no network.

@implements P6-015 (prototype: Check's verdict for a move between verbs)
"""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Dict, Iterable, List, Set

import sot_graph as sg

ALSO_READ = ("next_target", "kill_criteria", "coverage_note")  # fields sot_graph.py lists nowhere
GONE = re.compile(r"\b(?:" + "|".join(sorted(sg.INACTIVE_STATUSES)) + r")\b", re.I)
THIN = 8  # words: a rival described in fewer than this only fills the count (draft)
DONE = ("testing", "complete")  # the Epic states that say it is ready to leave Build
RESTS_ON_TARGET = {"informed-by", "derived-from", "designed-for", "requires", "depends-on",
                   "implements", "enforces", "verifies", "monitors"}
RESTS_ON_SOURCE = {"supports", "part-of", "constrains"}  # the claim, the whole, the limited record
AGAINST = {"contradicts", "violates"}

# An answer someone meant to come back to: TBD, "to be decided", "[role, date]", "?", "none", or nothing.
PLACEHOLDER = re.compile(r"[\W_]*(?:\d+[.)]\s*)?(?:tb[acd]|todo|fixme|fill (?:this |me )?in"
                         r"|to be (?:added|agreed|confirmed|decided|defined|determined))\b"
                         r"|\s*[\[<{][^\]>}]*[\]>}]\s*$"
                         r"|[\s?.…-]*(?:none|nothing|n/?a|not applicable)?(?: yet| so far)?[\s?.…-]*$", re.I)
# "Passing, 2 of 9" and "Complete, except payments" are not what their first word says.
PARTLY = re.compile(r"\b(\d+)\s*(?:of|out of|/(?=\d+\s+(?:test|pass|case|check)))\s*(\d+)\b", re.I)
NO_TROUBLE = re.compile(r"\b(?:0|no|none|not|nothing|zero|without)\s+(?:\w+\s+)?(?:fail|skip|error|flak|block)\w*", re.I)
TROUBLE = re.compile(r"\?|\b(?:except|not|only|partly|partially|mostly|almost|minus|without|locally"
                     r"|should|expected|planned|probably|hopefully|in theory|failing|flaky"
                     r"|(?:\d+|one|two|some|still)\s+(?:\w+\s+)?(?:fail|skip|block)\w*)\b[^,;.)]*", re.I)
CROSSED_OUT = re.compile(r"~~|\b(?:REJECTED|SUPERSEDED|DEPRECATED|WITHDRAWN|OBSOLETE)\b"
                         r"|[\[(](?i:rejected|superseded|deprecated|withdrawn|obsolete)[\])]")
UNSURE = re.compile(r"\?|\b(?:undecided|unsure|not sure|tb[acd])\b", re.I)
CONDITION = re.compile(r"\b(?:pending|provisional\w*|conditional\w*|subject to|unless|until|once|if)\b", re.I)
NOT_A_PERSON = re.compile(r"\W*(?:(?:the|an?)\s+)?(?:ai(?:\s+(?:agent|assistant))?|agent|assistant|claude|chatgpt|copilot"
                          r"|gemini|llm)\s*(?:[,(:;]|\d|$)", re.I)
NEW_TYPE_LINE = re.compile(
    r"^\s*[-*]\s+\*\*Type:\*\*\s*(?:" + "|".join(t.name for t in sg.TYPES.values()) + r")\b", re.M)


def some(ids: Iterable[str], limit: int = 5) -> str:
    ids = list(ids)
    return ", ".join(ids[:limit]) + (f" and {len(ids) - limit} more" if len(ids) > limit else "")


def listed(words: List[str]) -> str:
    return " and ".join(filter(None, [", ".join(words[:-1]), words[-1]]))


def dated(rec: sg.Record, *keys: str) -> List[str]:
    return [d for k in keys for d in sg.ISO_DATE_RE.findall(rec.fields.get(k, ""))]


def section_of(rec: sg.Record, name: str) -> str:
    """The text of a record's sub-section, without its headings or its links."""
    out, inside = [], 0  # inside: heading level of the section being read, 0 outside it
    for line in rec.prose:
        head = sg.HEADING_RE.match(line)
        if head and (not inside or len(head.group(1)) <= inside):
            inside = len(head.group(1)) if sg.heading_is(head.group(2), name) else 0
        elif inside and not head:
            out.append(line)
    return "\n".join(out).strip()


def hedge(text: str) -> str:
    """The words in a Result or State that take back its first word, if any do."""
    part = PARTLY.search(text)
    if part and int(part.group(1)) < int(part.group(2)):
        return part.group(0)
    taken_back = TROUBLE.search(NO_TROUBLE.sub("", text))
    return taken_back.group(0).strip() if taken_back else ""


def successor(graph: sg.Graph, rid: str) -> str:
    """The active record that replaces this one, or nothing."""
    return next((e.source for e in graph.edges_of(rid) if e.typed and e.predicate == "supersedes"
                 and e.target == rid and e.source in graph.records and graph.records[e.source].active), "")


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
            if e.predicate in AGAINST:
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


# ----------------------------------------------------------------------------- records


def weak_records(graph: sg.Graph, links: Links) -> List[sg.Finding]:
    """What makes a record worth less than it looks, whichever move reads it."""
    out: List[sg.Finding] = []

    def warn(rule: str, rid: str, message: str, severity: str = "warn") -> None:
        out.append(sg.Finding(severity, rule, rid, message))

    for rid, rec in graph.records.items():
        if not rec.active or not rec.spec:
            continue
        for key in dict.fromkeys(rec.spec.required + rec.spec.expected + sg.PROBLEM_ELEMENTS + ALSO_READ):
            value = rec.fields.get(key, "")
            name = key.replace("_", " ")
            if not value and rec.section(name):
                value = section_of(rec, name)
                if not value:
                    warn("placeholder", rid, f"**{sg.label(key)}** has a heading and nothing under it")
            if value and PLACEHOLDER.match(value) and not sg.ID_RE.search(value):
                warn("placeholder", rid, f"**{sg.label(key)}:** still says `{value.splitlines()[0].strip()}`")

        said = rec.fields.get("status", "")
        if rec.prefix != "EPIC" and sg.pick(said, sg.STATUSES) is None and "status" not in rec.spec.values:
            warn("unread-status", rid, f"**Status:** is `{said}`, so nobody can tell if it still holds")
        elif rec.prefix != "EPIC" and GONE.search(said):
            warn("unread-status", rid, f"**Status:** is `{said}`, which says two things")
        elif UNSURE.search(said) or rec.status == "accepted" and CONDITION.search(said):
            warn("unread-status", rid, f"**Status:** is `{said}`, so it is not settled")
        if CROSSED_OUT.search(rec.title):
            warn("unread-status", rid, f"its title says it is gone, and **Status:** says `{said}`")
        if UNSURE.search(rec.fields.get("kind", "")):
            warn("unread-status", rid, f"**Kind:** is `{rec.fields['kind']}`, so it is not settled")

        for key, values in said_twice(rec).items():
            warn("said-twice", rid, f"has **{sg.label(key)}:** {len(values)} times ({listed([f'`{v}`' for v in values])}), "
                 "and only the first was read")

        signed = rec.fields.get("decided_by", "")
        if rec.kind == "decision" and rec.status == "accepted" and signed:
            lacks = (["date"] if not sg.ISO_DATE_RE.search(signed) else []) \
                + (["words of theirs"] if not re.search(r"[\"“”«‘]|:\s*'", signed) else [])
            if PLACEHOLDER.match(signed):
                warn("placeholder", rid, f"accepted, but **Decided By:** still says `{signed.strip()}`", "error")
            elif NOT_A_PERSON.match(signed):
                warn("signed-by-agent", rid, "accepted, but **Decided By:** names no person", "error")
            elif lacks:
                warn("thin-signature", rid, "accepted, but **Decided By:** has no " + " and no ".join(lacks))

        if rec.type in ("interview", "observation", "competitor", "feedback") \
                and (rec.confidence or 0) >= 4 and (rec.tier or 0) >= 3:
            warn("evidence-overrated", rid, f"states {rec.confidence}/5 at tier {rec.tier}; 4/5 needs money "
                 "spent, a person hired or a script built, which is tier 1 or 2")

        if rec.type == "epic" and rec.status != "complete":  # a finished one may have built something since retired
            gone = [i for i in graph.linked(rid, ("implements",)) if i in graph.records and not graph.records[i].active]
            if gone:
                warn("rests-on-retired", rid, "builds " + some([f"{i} ({graph.records[i].status})" for i in gone]))

        # Evidence against a claim is `contested` in the graph check, which weighs it. Nothing there
        # weighs what stands against a choice, a design or other evidence, or one claim against another.
        # A person who gave an answer after it came in has dealt with it.
        answered = max(dated(rec, "decided_by"), default="")
        against = [graph.records[i] for i in sorted(links.against[rid])]
        against = [r.id for r in against if r.tier != 5 and not (rec.kind == "claim" and r.kind in ("evidence", ""))
                   and max(dated(r, "source"), default="unknown") > answered]
        if against:
            warn("contradicted", rid, f"{listed(against)} {'contradict' if against[1:] else 'contradicts'} it, and "
                 "nobody has said which holds")

    kinds = [r.id for r in graph.of_type("rule") if r.value("kind") == "Product Type"]
    kinds = [i for i in kinds if not successor(graph, i)]  # a proposed one may be waiting to replace it
    if len(kinds) > 1:
        warn("two-product-types", kinds[0], f"{listed(kinds)} each say what kind of product this is")
    return out + left_behind(graph) + thin_rivals(graph)


def said_twice(rec: sg.Record) -> Dict[str, List[str]]:
    """Fields that say one thing and later another, as when a new Status is added below the old one."""
    allowed = {"status": sg.STATUSES, "type": (), "confidence": (), "evidence_tier": (), **rec.spec.values}
    said: Dict[str, Dict[str, str]] = defaultdict(dict)
    for line in rec.prose:
        field = sg.FIELD_RE.match(line)
        key = sg.normalize_key(field.group(1), rec.prefix) if field else ""
        if key in allowed:
            value = field.group(2).strip()
            score = re.match(r"\d(?:/5)?", value)  # 2/5 with another reason behind it is still 2/5
            said[key].setdefault(score.group(0) if score else (sg.pick(value, allowed[key]) or value).lower(), value)
    return {key: list(values.values()) for key, values in said.items() if len(values) > 1}


def left_behind(graph: sg.Graph) -> List[sg.Finding]:
    """Evidence against a record that dropped out of sight with no answer. Rejecting it needs a reason
    about the evidence. Replacing the claim does not carry it over; a mention in the new one is enough."""
    out: List[sg.Finding] = []
    against = [(e.source, e.target) for e in graph.edges if e.typed and e.predicate in AGAINST
               and e.source in graph.records and e.target in graph.records]
    dropped: Dict[str, Set[str]] = defaultdict(set)
    for rid, target in against:
        rec = graph.records[rid]
        why = GONE.sub("", rec.fields.get("status", "")) + " " + rec.fields.get("decided_by", "")
        if not rec.active and graph.records[target].active and PLACEHOLDER.match(why.strip(" ()`*")) \
                and not successor(graph, rid):
            dropped[target].add(rid)
    for target, ids in dropped.items():
        out.append(sg.Finding("warn", "evidence-left-behind", target, f"{listed(sorted(ids))} contradicted it, and "
                              f"{'were' if len(ids) > 1 else 'was'} retired with no reason given"))
    for new, old in sorted({(e.source, e.target) for e in graph.edges if e.typed and e.predicate == "supersedes"}):
        if any(i not in graph.records for i in (new, old)) or not graph.records[new].active or graph.records[old].active:
            continue
        known = {i for e in graph.edges_of(new) for i in (e.source, e.target)}
        left = sorted({rid for rid, target in against if target == old and graph.records[rid].active} - known)
        if left:
            out.append(sg.Finding("warn", "evidence-left-behind", new,
                                  f"it replaces {old} but never mentions {some(left)}, which contradicted {old}"))
    return out


def thin_rivals(graph: sg.Graph) -> List[sg.Finding]:
    """A Landscape that reaches its count only because of rivals with a name and nothing else."""
    out: List[sg.Finding] = []
    for land in graph.of_type("landscape"):
        rivals = [r for r in graph.of_type("competitor") if land.id in graph.linked(r.id, ("part-of",))]
        said = {r.id: " ".join(line for line in r.prose if not sg.FIELD_RE.match(line) and not sg.HEADING_RE.match(line))
                for r in rivals}
        thin = [i for i, words in said.items() if len(re.findall(r"\w{2,}", words)) < THIN]
        kept = [r.fields.get("category", "").lower() for r in rivals if r.id not in thin]
        short = any(sum(c.startswith(kind) for c in kept) < n for kind, n in sg.LANDSCAPE_QUOTAS.items())
        if thin and short and not land.fields.get("coverage_note"):
            out.append(sg.Finding("warn", "thin-rivals", land.id, f"{some(thin)} {'have' if thin[1:] else 'has'} "
                                  "almost nothing written down, so the count says more than the research does"))
    return out


# ----------------------------------------------------------------------------- files


def unread_files(graph: sg.Graph) -> List[sg.Finding]:
    """Records nobody can see: in a file the graph check skips, in a file that is not text, inside a
    template section, or under a heading that is not a record's. A Type line gives them away."""
    root, out = graph.root, []
    paths = [p for f in ("SoT", "product/SoT") for p in sorted((root / f).rglob("*"))]
    paths += [p for f in sorted(sg.epic_folders(graph.owners)) for p in sorted((root / f).glob("*"))]
    for path in dict.fromkeys(paths + [root / f for f in ["PRD.md", "README.md"] + graph.files]):
        rel, why = path.relative_to(root).as_posix(), ""
        if path.is_symlink() and not path.exists():
            why = "is a link to a file that is gone"
        elif path.suffix.lower() in (".md", ".markdown", ".mdx", ".txt") and path.is_file():
            raw = path.read_bytes()
            lost = lost_records(graph, rel, raw.decode("utf-8-sig", errors="replace"))
            if b"\0" in raw:
                why = "is not UTF-8 text, so nothing in it could be read"
            elif lost:
                why = f"holds {'a record' if len(lost) == 1 else f'{len(lost)} records'} nothing reads there: " \
                      f"{some([f'`{h}`' for h in lost], 3)}"
        if why:
            out.append(sg.Finding("warn", "unread-file", rel, why))
    return out


def lost_records(graph: sg.Graph, rel: str, text: str) -> List[str]:
    for marker in (sg.TEMPLATE_OPEN, sg.TEMPLATE_CLOSE):
        text = text.replace(marker, "")
    lines = sg.readable_lines(sg.Graph(root=graph.root), rel, text)  # still skips code and comments
    parts = re.split(r"(?m)^(?=#{1,6}\s)", "\n".join(line for _, line in lines))
    heads = [part.strip().split("\n")[0].strip("# *") for part in parts if NEW_TYPE_LINE.search(part)]
    return [h[:60] for h in heads if "XX" not in h and not set(sg.ID_RE.findall(h)) & set(graph.records)]


# ----------------------------------------------------------------------------- epics on their way out


def result_of(test: sg.Record) -> str:
    """passed, failed, or the reason nobody can say either."""
    if test.value("result") != "Passing":
        return "failed" if test.value("result") == "Failing" else "not run"
    but = hedge(test.fields["result"])
    return f"only partly passed ({but})" if but else "passed"


def leaving_build(graph: sg.Graph, epics: List[sg.Record]) -> List[sg.Finding]:
    """What Learn has to trust about each epic: it was tested, and what it needs is built."""
    out: List[sg.Finding] = []
    built = {e.target for r in graph.records.values() if r.prefix == "EPIC" and r.status in DONE
             for e in graph.outbound(r.id)}
    alive = lambda ids: [i for i in ids if i in graph.records and graph.records[i].active]
    for epic in epics:
        def add(severity: str, rule: str, message: str) -> None:
            out.append(sg.Finding(severity, rule, epic.id, message))

        specs = graph.linked(epic.id, ("implements",))
        tests = {t.id: graph.linked(t.id, ("verifies",)) for t in graph.of_type("test")}
        states = {t: result_of(graph.records[t]) for t, checks in tests.items() if set(specs) & set(checks)}
        words = [f"{t} {state}" for t, state in states.items() if state != "passed"]
        if "passed" not in states.values():
            add("error", "tests-never-run", "no test on what it built has passed"
                + (f": {some(words, 3)}" if states else "; it has no test at all"))
        elif any(state != "failed" for state in states.values() if state != "passed"):
            add("warn", "tests-not-run", f"not every test on it has passed: {some(words, 3)}")
        bare = [i for i in alive(specs) if i[:2] in ("FE", "UJ") and not any(i in checks for checks in tests.values())]
        if bare and states:
            add("warn", "spec-without-test", f"no test checks {some(bare)}")
        if epic.status == "complete" and hedge(epic.fields.get("state", "")):  # Testing does not claim to be done
            add("warn", "unfinished-below", f"its State reads `{epic.fields['state']}`")
        still_open = sum(bool(re.match(r"\s*[-*]\s+\[ \]", line)) for line in epic.prose)
        if still_open:
            add("warn", "unfinished-below", f"{still_open} of its boxes {'are' if still_open > 1 else 'is'} not ticked")
        waits = [f"{i} is {graph.records[i].fields.get('state', 'not finished')}"
                 for i in alive(graph.linked(epic.id, ("depends-on",))) if graph.records[i].status not in DONE]
        if epic.status != "complete":  # once it is out, its journeys may grow by a feature for a later epic
            waits += [f"{i} is in no finished epic" for spec in alive(specs)
                      for i in alive(graph.linked(spec, ("requires",), ("FEA",))) if i not in built]
        if waits:
            add("warn", "unfinished-below", f"it needs something unfinished: {some(dict.fromkeys(waits), 3)}")
    return out
