#!/usr/bin/env python3
# Generated from shared/scripts/sot_graph.py. Edit it there, then run shared/sync.py.
"""sot_graph.py: a read-only lens on a PRD-CE Source-of-Truth graph.

Standard library only (Python 3.8+). It never writes files and never calls a model,
so every result is cheap to recompute and the same for everyone (PRINCIPLES P7).

Commands
  orient              What the graph already knows: counts, weakest claims, open threads.
                      --for VERB adds the gaps that verb usually works on.
  related QUERY       Records about an ID or a term, with their inbound and outbound links.
  next-id PREFIX      The next free ID for a prefix, and the file that owns the prefix.
  check [ID ...]      Validate records against the graph protocol, including confidence rules.
  delta               What changed against a git ref (--since) or another folder (--against).

Every command takes --repo PATH (default: nearest folder above the current one that has
SoT/ or PRD.md) and --json for machine-readable output, before or after the command's name.

What it reads: SoT/*.md (or product/SoT/*.md), PRD.md, epics/EPIC-*.md (one record per file,
from its `# EPIC-NN` heading), and from README.md only the KPI records.

Record format: see ../graph-protocol.md. The parser also reads PRD-CE v1 records
(`**Field**: value` lines and bare ID mentions), treating untyped mentions as `references`.
Type checks apply only to a record whose **Type:** is in TYPES and whose ID has that type's
prefix. A v1 record or v1 epic without such a Type is read for its links and never held to them.

Rules `check` applies (names and severities are stable; RULES below is the same list)
  error  duplicate-id           the ID is defined twice
  error  not-found              an ID passed to `check` is not a record the script can read
  error  unknown-predicate      a link uses a predicate outside the vocabulary
  error  wrong-home             the Type belongs to another prefix (a Feature filed as CFD)
  error  missing-field          a required field is missing or empty
  error  invalid-value          a field holds a value outside its allowed list
  error  over-claimed           confidence above what the record's evidence earns or lends
  error  speculation            tier 5 evidence marked Accepted
  error  builder-assumes        a Value at Desire Tier 5 (the builder assumes it) is Accepted
  error  unsigned-acceptance    an accepted Rule or Decision has no Decided By
  error  orphan-feature         a Feature links to no CFD, BR or KPI record as its reason to exist
  error  epic-without-specs     an Epic implements nothing
  error  test-verifies-nothing  a Test has no `verifies` link
  error  reading-without-metric a Reading has no `monitors` link to a KPI
  warn   unresolved-link        a typed link points at a record that does not exist
  warn   template-flag          a file with records still says template_state: uninitialized
  warn   next-target            confidence below 5/5 and no Next Target
  warn   missing-tier           an evidence record has no Evidence Tier
  warn   orphan-evidence        an evidence record links to nothing
  warn   interview-goal         an Interview has no Goal
  warn   bad-data-inventory     an Interview has no Bad Data section
  warn   competitor-category    a Competitor has no valid Category
  warn   problem-elements       a Problem misses one of its five elements
  warn   landscape-quota        a Landscape is below the discovery minimum
  warn   unsupported-claim      a claim has no supporting evidence
  warn   expected-field         a field or section the type usually has is missing
  warn   expected-link          a link the type usually has is missing
  warn   table-stakes-p0        a Table Stakes feature is P0 and nothing else justifies it
  warn   scope-bloat            over 40% of active features are P2 or P3 (from 5 features up)
  warn   feature-coverage       journeys exist, but no active one requires this active feature
  warn   core-journey-kpi       a Core journey has no `designed-for` link to a KPI
  warn   mega-journey           a journey has 15 or more numbered steps
  warn   one-way-door           a One-way rule or decision rests on 2/5 or less
  warn   conflict               two active records are linked `conflicts-with`
  warn   contested              records contradict a claim (info while support outweighs them)
  info   awaiting-review        the record is Proposed

Exit codes: 0 ok (warnings allowed), 1 errors found (or warnings with --strict), 2 bad usage.

@implements P2-004 (prototype: query and trace over Markdown SoT without a generated index)
@implements P6-004 (prototype: output-contract checks for Explore records)
@implements P6-015 (prototype: record types, checks and gaps for all six verbs)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Dict, Iterable, List, NamedTuple, Optional, Set, Tuple

# ----------------------------------------------------------------------------- vocabulary

ID_PATTERN = r"[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)?-\d{2,4}"
ID_RE = re.compile(r"(?<![A-Za-z0-9-])(" + ID_PATTERN + r")(?![A-Za-z0-9-])")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
RECORD_HEADING_RE = re.compile(
    r"^(#{2,3})\s+(" + ID_PATTERN + r")(?![A-Za-z0-9-])\s*(?:[|:—–-]\s*)?(.*?)\s*$"
)
# An EPIC file is one record: its H1 names it and the body runs to the end of the file.
EPIC_HEADING_RE = re.compile(r"^#\s+(EPIC-\d{2,4})(?![A-Za-z0-9-])\s*(?:[|:—–-]\s*)?(.*?)\s*$")
EPIC_PLAIN_FIELD_RE = re.compile(r"^(State|Goal):\s*(.*?)\s*$")
FIELD_RE = re.compile(r"^\s*(?:[-*]\s+)?\*\*([^*\n]+?)(?::\*\*|\*\*\s*:)\s*(.*?)\s*$")
EDGE_RE = re.compile(
    r"`?\s*([a-z][a-z0-9]*(?:[:-][a-z0-9]+)*)\s*(?:→|->)\s*((?:" + ID_PATTERN
    + r")(?:\s*,\s*" + ID_PATTERN + r")*)\s*`?"
)
CONFIDENCE_RE = re.compile(r"([1-5])\s*/\s*5")
TIER_RE = re.compile(r"([1-5])")
NUMBERED_RE = re.compile(r"^\s*\d+[.)]\s")
ISO_DATE_RE = re.compile(r"(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)")
TEMPLATE_OPEN = "<!-- SECTION: template-structure -->"
TEMPLATE_CLOSE = "<!-- /SECTION: template-structure -->"

# Core predicates from the V2 blueprint (section 6.6). Inverse forms are accepted in
# Markdown and normalized to the canonical direction (source and target swap).
PREDICATES = {
    "informed-by": "evidence", "supports": "evidence", "contradicts": "evidence",
    "derived-from": "evidence",
    "requires": "intent", "constrains": "intent", "depends-on": "intent", "part-of": "intent",
    "designed-for": "experience",
    "implements": "delivery", "enforces": "delivery", "verifies": "delivery",
    "monitors": "reality", "violates": "reality",
    "supersedes": "change", "conflicts-with": "change", "deprecates": "change",
    "introduced-by": "change",
    "references": "untyped",
}
INVERSES = {
    "informs": "informed-by", "supported-by": "supports", "contradicted-by": "contradicts",
    "has-part": "part-of", "required-by": "requires", "constrained-by": "constrains",
    "implemented-by": "implements", "enforced-by": "enforces", "verified-by": "verifies",
    "monitored-by": "monitors", "superseded-by": "supersedes", "deprecated-by": "deprecates",
}
SYMMETRIC = {"conflicts-with"}

# ----------------------------------------------------------------------------- record types

STATUSES = ("Proposed", "Accepted", "Rejected", "Superseded")
# The last four are words older files use. In a new record, a withdrawn proposal is Rejected.
INACTIVE_STATUSES = {"rejected", "superseded", "declined", "retired", "deprecated", "withdrawn"}
COMPETITOR_CATEGORIES = ("direct", "adjacent", "workaround", "do-nothing")
LANDSCAPE_QUOTAS = {"direct": 3, "adjacent": 2, "workaround": 1, "do-nothing": 1}
PROBLEM_ELEMENTS = ("who", "pain", "cost", "why_now", "what_is_impossible")
SCOPE_BLOAT_SHARE, SCOPE_BLOAT_MIN = 0.40, 5
MEGA_JOURNEY_STEPS = 15

# Links through which a choice or a design (feature, journey, metric, persona) rests on a record.
SOURCE_LINKS = ("informed-by", "derived-from", "supported-by")
# Links that say why a feature exists. A rule that `constrains` it limits it; that is no reason.
REASON_LINKS = SOURCE_LINKS + ("designed-for", "implements", "enforces")
NOT_A_SPEC = {"CFD", "LL", "EPIC", "TEST", "KPI", "PER"}


class LinkRule(NamedTuple):
    rule: str                       # the finding's name when the link is missing
    predicates: Tuple[str, ...]     # any one of these satisfies it; () means any typed link
    targets: Tuple[str, ...]        # prefixes that count; () means any, ("SPEC",) any spec
    message: str


class TypeSpec(NamedTuple):
    name: str
    kind: str                       # evidence | claim | intent | decision | delivery | lesson
    verb: str
    prefix: str
    required: Tuple[str, ...]       # missing-field (error)
    expected: Tuple[str, ...] = ()  # expected-field (warn); a field or a `### Section`
    values: Dict[str, Tuple[str, ...]] = {}  # invalid-value (error)
    links: Tuple[LinkRule, ...] = ()
    next_target: bool = False       # expects a Next Target while confidence is below 5/5


SOURCED = ("status", "confidence", "source")
STATUS = {"status": STATUSES}
RULE_KINDS = ("Product Type", "Target", "Avoid", "Wedge", "Focus", "Policy")
DECISION_KINDS = ("Build", "Buy", "Integrate", "Reuse")
REVERSIBILITY = ("Easy", "Costly", "One-way")


def _basis(what: str) -> LinkRule:
    return LinkRule("expected-link", SOURCE_LINKS, (), what)


def _choice(name: str, prefix: str, kinds: Tuple[str, ...]) -> TypeSpec:
    return TypeSpec(
        name, "decision", "decide", prefix, SOURCED + ("kind",),
        ("reversibility", "review_trigger", "options"),
        dict(STATUS, kind=kinds, reversibility=REVERSIBILITY),
        (_basis("no `informed-by →` link to the evidence it rests on"),), next_target=True)


# One row per record type in graph-protocol.md, section 3. `check`, `orient --for`, `next-id`
# and `delta` all read this table, so a new type is a new row.
_ROWS = (
    # Explore. Its other checks (interview-goal, problem-elements, ...) live in check_explore.
    TypeSpec("Interview", "evidence", "explore", "CFD", SOURCED, next_target=True),
    TypeSpec("Observation", "evidence", "explore", "CFD", SOURCED, next_target=True),
    TypeSpec("Competitor", "evidence", "explore", "CFD", SOURCED, next_target=True),
    TypeSpec("Problem", "claim", "explore", "CFD", SOURCED, next_target=True),
    TypeSpec("Pattern", "claim", "explore", "CFD", SOURCED, next_target=True),
    TypeSpec("Hypothesis", "claim", "explore", "CFD", SOURCED, next_target=True),
    TypeSpec("Landscape", "claim", "explore", "CFD", SOURCED, next_target=True),
    # Shape
    TypeSpec("Value", "claim", "shape", "CFD", SOURCED,
             ("framing", "value_unit", "desire_tier"),
             dict(STATUS, framing=("Negative Removal", "Positive Gain", "Capability Unlock",
                                   "Risk Reduction"),
                  desire_tier=("1", "2", "3", "4", "5")),
             (LinkRule("expected-link", ("derived-from",), (),
                       "no `derived-from →` link to the pain record it answers"),),
             next_target=True),
    TypeSpec("Metric", "intent", "shape", "KPI", SOURCED,
             ("baseline", "target", "window", "kill_threshold", "feeds_decision"), STATUS,
             (_basis("no `informed-by →` link to the evidence behind its baseline"),)),
    TypeSpec("Feature", "intent", "shape", "FEA", SOURCED + ("class", "priority"), ("done_when",),
             dict(STATUS, priority=("P0", "P1", "P2", "P3"),
                  **{"class": ("Moat", "Outcome", "Parity", "Delta", "Tier", "Table Stakes")}),
             (LinkRule("orphan-feature", REASON_LINKS, ("CFD", "BR", "KPI"),
                       "no typed link to the CFD, BR or KPI record that is its reason to exist; "
                       "add it or cut the feature"),
              LinkRule("expected-link", ("designed-for",), ("KPI",),
                       "no `designed-for → KPI` link; which metric should it move?")),
             next_target=True),
    TypeSpec("Persona", "intent", "shape", "PER", SOURCED, (), STATUS,
             (_basis("no `informed-by →` link to the evidence that describes this person"),)),
    TypeSpec("Journey", "intent", "shape", "UJ", SOURCED,
             ("kind", "trigger", "value_moment", "steps"),
             dict(STATUS, kind=("Onboarding", "Core", "Recovery", "Power User")),
             (LinkRule("expected-link", ("designed-for",), ("PER",),
                       "no `designed-for → PER` link; whose journey is it?"),
              LinkRule("expected-link", ("requires",), ("FEA",),
                       "no `requires → FEA` link; which features does it use?"))),
    # Decide
    _choice("Rule", "BR", RULE_KINDS),
    _choice("Decision", "TECH", DECISION_KINDS),
    # Build
    TypeSpec("Epic", "delivery", "build", "EPIC", ("state",), ("goal", "session_state"),
             {"state": ("Planned", "In Progress", "Testing", "Complete")},
             (LinkRule("epic-without-specs", ("implements",), ("SPEC",),
                       "no `implements →` link; name the specs in scope"),)),
    TypeSpec("Test", "delivery", "build", "TEST", ("status", "kind"), ("result", "scenario"),
             dict(STATUS, kind=("Unit", "Integration", "Contract", "Journey", "Manual")),
             (LinkRule("test-verifies-nothing", ("verifies",), (),
                       "no `verifies →` link; name the spec it checks"),)),
    # Learn
    TypeSpec("Feedback", "evidence", "learn", "CFD", SOURCED, ("channel", "disposition"), STATUS,
             next_target=True),
    TypeSpec("Reading", "evidence", "learn", "CFD", SOURCED, ("value", "window"), STATUS,
             (LinkRule("reading-without-metric", ("monitors",), ("KPI",),
                       "no `monitors → KPI` link; which metric did you read?"),),
             next_target=True),
    TypeSpec("Opportunity", "claim", "learn", "CFD", SOURCED, (), STATUS,
             (LinkRule("expected-link", ("designed-for",), ("KPI",),
                       "no `designed-for → KPI` link; which metric would it move?"),),
             next_target=True),
    TypeSpec("Lesson", "lesson", "learn", "LL", ("status", "source", "rule", "why"),
             ("how_to_apply", "verified"), STATUS,
             (LinkRule("expected-link", (), (), "no typed link to what taught it"),)),
)
TYPES: Dict[str, TypeSpec] = {row.name.lower(): row for row in _ROWS}
TYPE_ALIASES = {"business rule": "rule"}  # the V2 blueprint's name for a Rule
SECTION_ALIASES = {"goal": ("objective",)}  # an Epic may carry its goal as `## Objective`
EVIDENCE_TYPES = {k for k, t in TYPES.items() if t.kind == "evidence"}
CLAIM_TYPES = {k for k, t in TYPES.items() if t.kind == "claim"}
CHOICE_TYPES = {k for k, t in TYPES.items() if t.kind == "decision"}
BORROWING_TYPES = CHOICE_TYPES | {k for k, t in TYPES.items() if t.kind == "intent"}
EXPLORE_TYPES = {k for k, t in TYPES.items() if t.verb == "explore"}
TYPED_PREFIXES = {t.prefix for t in TYPES.values()}
VERBS = ("explore", "shape", "decide", "build", "learn", "check")

RULES = {
    "duplicate-id": "error", "not-found": "error", "unknown-predicate": "error",
    "wrong-home": "error", "missing-field": "error", "invalid-value": "error",
    "over-claimed": "error", "speculation": "error", "builder-assumes": "error",
    "unsigned-acceptance": "error",
    "orphan-feature": "error", "epic-without-specs": "error", "test-verifies-nothing": "error",
    "reading-without-metric": "error",
    "unresolved-link": "warn", "template-flag": "warn", "next-target": "warn",
    "missing-tier": "warn", "orphan-evidence": "warn", "interview-goal": "warn",
    "bad-data-inventory": "warn", "competitor-category": "warn", "problem-elements": "warn",
    "landscape-quota": "warn", "unsupported-claim": "warn", "expected-field": "warn",
    "expected-link": "warn", "table-stakes-p0": "warn", "scope-bloat": "warn",
    "feature-coverage": "warn", "core-journey-kpi": "warn", "mega-journey": "warn",
    "one-way-door": "warn", "conflict": "warn", "contested": "warn",
    "awaiting-review": "info",
}

# Where each prefix lives when .claude/domain-profile.yaml is missing or does not say.
HOMES = {
    "BR": "SoT/SoT.BUSINESS_RULES.md",
    "UJ": "SoT/SoT.USER_JOURNEYS.md", "PER": "SoT/SoT.USER_JOURNEYS.md",
    "SCR": "SoT/SoT.USER_JOURNEYS.md",
    "API": "SoT/SoT.API_CONTRACTS.md", "DBT": "SoT/SoT.DATA_MODEL.md",
    "TEST": "SoT/SoT.TESTING.md",
    "DEP": "SoT/SoT.DEPLOYMENT.md", "RUN": "SoT/SoT.DEPLOYMENT.md",
    "MON": "SoT/SoT.DEPLOYMENT.md", "SEC": "SoT/SoT.DEPLOYMENT.md",
    "CFD": "SoT/SoT.customer_feedback.md", "DES": "SoT/SoT.DESIGN_COMPONENTS.md",
    "TECH": "SoT/SoT.TECHNICAL_DECISIONS.md", "ARC": "SoT/SoT.TECHNICAL_DECISIONS.md",
    "ENV": "SoT/SoT.TECHNICAL_DECISIONS.md",
    "INT": "SoT/SoT.INTEGRATIONS.md", "LL": "SoT/SoT.LESSONS_LEARNED.md",
    "ADO": "SoT/SoT.ADOPTION.md",
    "FEA": "PRD.md", "RISK": "PRD.md", "GTM": "PRD.md", "KPI": "README.md", "EPIC": "epics/",
}

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "they", "them", "their",
    "what", "when", "how", "why", "who", "are", "was", "were", "has", "have", "had", "not",
    "but", "you", "your", "our", "about", "than", "then", "its", "can", "per", "via",
}


def pick(raw: str, allowed: Iterable[str]) -> Optional[str]:
    """The allowed value a field starts with ("P0 (must ship)" is P0), or None."""
    norm = lambda v: re.sub(r"[\s_-]+", " ", v.replace("`", "").strip().lower())
    text = norm(raw)
    for value in sorted(allowed, key=len, reverse=True):
        if re.match(re.escape(norm(value)) + r"(?![a-z0-9])", text):
            return value
    return None


def heading_is(heading: str, name: str) -> bool:
    """Whether a heading starts with this name, whatever its case or number ("2. Steps")."""
    return re.sub(r"^\d+[.)]\s*", "", heading.lower()).startswith(name.lower())


# ----------------------------------------------------------------------------- model


@dataclass
class Edge:
    source: str
    predicate: str
    target: str
    authored_in: str
    authored_form: str
    typed: bool

    def key(self) -> Tuple[str, str, str]:
        return (self.source, self.predicate, self.target)


@dataclass
class Record:
    id: str
    title: str
    file: str
    line: int
    level: int
    body: str = ""
    fields: Dict[str, str] = field(default_factory=dict)
    sections: List[str] = field(default_factory=list)

    @property
    def prefix(self) -> str:
        return self.id.rsplit("-", 1)[0].split("-")[0]

    @property
    def type(self) -> str:
        """A registered type, or the first word of whatever v1 wrote there. A longer v1 name
        that only starts like a new type ("Value Hypothesis") is kept whole, so it never matches."""
        full = re.split(r"[(,;|]", self.fields.get("type", "").replace("`", ""))[0].strip().lower()
        full = TYPE_ALIASES.get(full, full)
        first = full.split()[0] if full else ""
        return full if first in TYPES and first not in EXPLORE_TYPES else first

    @property
    def spec(self) -> Optional[TypeSpec]:
        """The type this record is held to: its Type is registered and its prefix is that
        type's home. (A v1 `MON-` record with `Type: Metric` is not a KPI Metric.)"""
        found = TYPES.get(self.type)
        return found if found and (found.prefix == self.prefix or found.verb == "explore") else None

    def value(self, key: str) -> Optional[str]:
        """A field's canonical value, when the type lists allowed values for it."""
        allowed = self.spec.values.get(key) if self.spec else None
        return pick(self.fields.get(key, ""), allowed) if allowed else None

    @property
    def status(self) -> str:
        if self.prefix == "EPIC" and self.fields.get("state"):
            return (pick(self.fields["state"], TYPES["epic"].values["state"])
                    or self.fields["state"].strip()).lower()
        raw = self.fields.get("status", "").strip()
        return raw.split()[0].strip(".,;|").lower() if raw else ""

    @property
    def active(self) -> bool:
        return self.status not in INACTIVE_STATUSES

    @property
    def confidence(self) -> Optional[int]:
        raw = self.fields.get("confidence")
        if not raw and (self.prefix == "EPIC" or (self.spec and self.spec.verb != "explore")):
            return None  # "4/5 tests pass" in the body is not a confidence
        m = CONFIDENCE_RE.search(raw) if raw else CONFIDENCE_RE.search(self.body)
        return int(m.group(1)) if m else None

    @property
    def tier(self) -> Optional[int]:
        raw = self.fields.get("evidence_tier") or self.fields.get("tier")
        m = TIER_RE.search(raw) if raw else None
        return int(m.group(1)) if m else None

    def section(self, name: str) -> bool:
        return any(heading_is(h, name) for h in self.sections)

    def has_section(self, name: str) -> bool:
        return self.section(name) or name.lower().replace(" ", "_") in self.fields

    def has(self, key: str) -> bool:
        """A non-empty field, or a sub-section of that name."""
        return any(self.fields.get(k) or self.section(k.replace("_", " "))
                   for k in (key,) + SECTION_ALIASES.get(key, ()))

    def numbered_lines(self, name: str) -> int:
        """How many numbered lines the sub-section of that name holds."""
        count, inside = 0, 0  # inside: heading level of the section being read, 0 outside it
        for line in self.body.splitlines():
            head = HEADING_RE.match(line)
            if head and (not inside or len(head.group(1)) <= inside):
                inside = len(head.group(1)) if heading_is(head.group(2), name) else 0
            elif inside and NUMBERED_RE.match(line):
                count += 1
        return count

    def dates(self, today: date) -> List[date]:
        """Dates the record carries for itself, leaving out future ones."""
        out = []
        for key in ("date", "captured", "updated", "verified", "source", "decided_by"):
            for raw in ISO_DATE_RE.findall(self.fields.get(key, "")):
                try:
                    found = date.fromisoformat(raw)
                except ValueError:
                    continue
                if found <= today:
                    out.append(found)
        return out

    def card(self) -> dict:
        return {
            "id": self.id, "title": self.title, "type": self.type or None,
            "status": self.status or None, "confidence": self.confidence, "tier": self.tier,
            "file": self.file, "line": self.line,
        }


@dataclass
class Graph:
    root: Path
    records: Dict[str, Record] = field(default_factory=dict)
    duplicates: List[Tuple[str, str, int]] = field(default_factory=list)
    edges: List[Edge] = field(default_factory=list)
    unknown_predicates: List[Tuple[str, str, str]] = field(default_factory=list)
    files: List[str] = field(default_factory=list)
    uninitialized_with_records: List[str] = field(default_factory=list)
    mentioned_ids: Set[str] = field(default_factory=set)
    borrowed: Optional[Dict[str, Tuple[int, str]]] = None  # filled by borrowed_confidence

    def outbound(self, rid: str, typed_only: bool = False) -> List[Edge]:
        return [e for e in self.edges if e.source == rid and (e.typed or not typed_only)]

    def inbound(self, rid: str, typed_only: bool = False) -> List[Edge]:
        out = [e for e in self.edges if e.target == rid and (e.typed or not typed_only)]
        out += [Edge(e.target, e.predicate, e.source, e.authored_in, e.authored_form, e.typed)
                for e in self.edges if e.source == rid and e.predicate in SYMMETRIC]
        return out

    def of_type(self, *names: str) -> List[Record]:
        """Active records held to one of these types, in ID order."""
        return sorted((r for r in self.records.values()
                       if r.active and r.spec and r.spec.name.lower() in names), key=lambda r: r.id)

    def linked(self, rid: str, predicates: Tuple[str, ...] = (), prefixes: Tuple[str, ...] = ()) -> List[str]:
        """IDs this record points at through one of these typed predicates. `supported-by` reads
        the inbound `supports`. With no predicate, any typed link in either direction counts."""
        out = []
        for e in self.edges:
            if not e.typed or rid not in (e.source, e.target):
                continue
            if e.source == rid:
                hit, other = not predicates or e.predicate in predicates, e.target
            else:
                hit, other = not predicates or (e.predicate == "supports"
                                                and "supported-by" in predicates), e.source
            prefix = other.split("-")[0]
            if hit and (not prefixes or prefix in prefixes
                        or (prefixes == ("SPEC",) and prefix not in NOT_A_SPEC)):
                out.append(other)
        return out


# ----------------------------------------------------------------------------- parsing


def find_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "SoT").is_dir() or (candidate / "PRD.md").is_file():
            return candidate
    return cur


def is_graph_path(rel: str) -> bool:
    """The files that hold records, by path from the project root. Folders deeper down
    (examples, templates, another project's SoT) are not part of this graph."""
    parts = rel.split("/")
    folder, name = "/".join(parts[:-1]), parts[-1]
    if folder in ("SoT", "product/SoT"):
        return name.endswith(".md") and name not in {"SoT.README.md", "SoT.UNIQUE_ID_SYSTEM.md"}
    if folder == "epics":
        return name.startswith("EPIC-") and name.endswith(".md")
    return rel in ("PRD.md", "README.md")


def reading_order(rel: str) -> Tuple[int, str]:
    """SoT files, then PRD.md, epics and README.md: the first definition of an ID wins."""
    first = rel.split("/")[0]
    return ({"SoT": 0, "product": 1, "PRD.md": 2, "epics": 3}.get(first, 4), rel)


def graph_files(root: Path) -> List[str]:
    found = [p for pattern in ("SoT/*.md", "product/SoT/*.md", "epics/*.md", "*.md")
             for p in root.glob(pattern) if p.is_file()]
    rels = {p.relative_to(root).as_posix() for p in found}
    return sorted(filter(is_graph_path, rels), key=reading_order)


def visible_lines(text: str) -> Iterable[Tuple[int, str]]:
    """Yield (line number, line) outside template sections and fenced code blocks."""
    in_template = False
    in_fence = False
    for n, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith(TEMPLATE_OPEN):
            in_template = True
            continue
        if stripped.startswith(TEMPLATE_CLOSE):
            in_template = False
            continue
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_template or in_fence:
            continue
        yield n, line


def normalize_key(raw: str) -> str:
    key = raw.strip().lower().replace("'", "").replace("’", "")
    key = re.sub(r"[^a-z0-9]+", "_", key).strip("_")
    return {"tier": "evidence_tier", "whats_impossible": "what_is_impossible"}.get(key, key)


def add_file(graph: Graph, rel: str, text: str) -> None:
    """Parse one file into the graph. README.md is a front page, so only its KPI records count."""
    if rel == "README.md":
        before = len(graph.records)
        parse_text(graph, rel, text, only="KPI")
        if len(graph.records) > before:
            graph.files.append(rel)
        return
    graph.files.append(rel)
    if not (rel.startswith("epics/") and parse_epic(graph, rel, text)):
        parse_text(graph, rel, text)


def parse_epic(graph: Graph, rel: str, text: str) -> bool:
    """Read an epic file as one record. False when no `# EPIC-NN` heading names it.

    Fields come from `- **State:** x`, `**State**: x`, `> **State**: `x`` and `State: x`."""
    rec: Optional[Record] = None
    body: List[str] = []
    for n, line in visible_lines(text):
        head = HEADING_RE.match(line)
        if rec is None:
            m = EPIC_HEADING_RE.match(line)
            if m:
                rec = Record(id=m.group(1), title=m.group(2).strip(), file=rel, line=n, level=1)
            else:
                graph.mentioned_ids.update(ID_RE.findall(line))
            continue
        body.append(line)
        if head:
            rec.sections.append(head.group(2).strip())
            continue
        unquoted = re.sub(r"^\s*>\s?", "", line)
        fm = FIELD_RE.match(unquoted) or EPIC_PLAIN_FIELD_RE.match(unquoted)
        if fm:
            rec.fields.setdefault(normalize_key(fm.group(1)), fm.group(2).strip("` "))
    if rec is None:
        return False
    rec.body = "\n".join(body).strip()
    if rec.id in graph.records:
        graph.duplicates.append((rec.id, rel, rec.line))
    else:
        finalize(graph, rec)
    return True


def parse_text(graph: Graph, rel: str, text: str, only: Optional[str] = None) -> None:
    """Read every `## ID | Title` record in a file, or just those with the prefix `only`."""
    current: Optional[Record] = None
    body: List[str] = []
    found_any = False

    def close() -> None:
        nonlocal current, body
        if current is not None:
            current.body = "\n".join(body).strip()
            finalize(graph, current)
        current, body = None, []

    for n, line in visible_lines(text):
        rec = RECORD_HEADING_RE.match(line)
        head = HEADING_RE.match(line)
        if rec:
            close()
            rid = rec.group(2)
            if only and rid.split("-")[0] != only:
                continue
            found_any = True
            title = rec.group(3).strip()
            current = Record(id=rid, title=title, file=rel, line=n, level=len(rec.group(1)))
            if rid in graph.records:
                graph.duplicates.append((rid, rel, n))
                current = None  # keep the first definition, report the duplicate
            continue
        if head and current is not None:
            level = len(head.group(1))
            if level <= current.level:
                close()
                continue
            current.sections.append(head.group(2).strip())
            body.append(line)
            continue
        if current is None:
            for m in ID_RE.finditer(line):
                if not only or m.group(1).split("-")[0] == only:
                    graph.mentioned_ids.add(m.group(1))
            continue
        body.append(line)
        fm = FIELD_RE.match(line)
        if fm:
            key = normalize_key(fm.group(1))
            if key not in ("relationships", "related_ids", "links"):
                current.fields.setdefault(key, fm.group(2))
    close()
    if found_any and not only and re.search(r"(?m)^template_state:\s*[\"']?uninitialized", text):
        graph.uninitialized_with_records.append(rel)


def finalize(graph: Graph, rec: Record) -> None:
    graph.records[rec.id] = rec
    typed_pairs: Set[Tuple[str, str]] = set()
    is_epic, in_links = rec.level == 1, False
    for line in rec.body.splitlines():
        if line.startswith("#"):
            in_links = line.lstrip("# ").lower().startswith("relationships")
        for m in EDGE_RE.finditer(line):
            authored = m.group(1)
            if is_epic:  # an epic is mostly prose, so "ready -> EPIC-02" is not a link there
                known = authored in PREDICATES or authored in INVERSES or ":" in authored
                if not (in_links or m.group(0).startswith("`")) or not (known or rec.spec):
                    continue
            targets = ID_RE.findall(m.group(2))
            predicate, swap = authored, False
            if authored in INVERSES:
                predicate, swap = INVERSES[authored], True
            elif authored not in PREDICATES and ":" not in authored:
                graph.unknown_predicates.append((rec.id, authored, rec.file))
            for target in targets:
                src, tgt = (target, rec.id) if swap else (rec.id, target)
                graph.edges.append(Edge(src, predicate, tgt, rec.id, authored, True))
                typed_pairs.add((rec.id, target))
    for m in ID_RE.finditer(rec.body):
        target = m.group(1)
        graph.mentioned_ids.add(target)
        if target != rec.id and (rec.id, target) not in typed_pairs:
            typed_pairs.add((rec.id, target))
            graph.edges.append(Edge(rec.id, "references", target, rec.id, "references", False))
    graph.mentioned_ids.add(rec.id)


def dedupe_edges(graph: Graph) -> Graph:
    """Collapse edges with the same source, predicate and target (authored on either end),
    and drop an untyped mention when a typed link already joins the same two records."""
    typed_keys: Set[Tuple[str, str, str]] = set()
    typed_pairs: Set[frozenset] = set()
    kept: List[Edge] = []
    for e in graph.edges:
        if e.typed:
            if e.key() in typed_keys:
                continue
            typed_keys.add(e.key())
            typed_pairs.add(frozenset((e.source, e.target)))
            kept.append(e)
    seen_refs: Set[Tuple[str, str, str]] = set()
    for e in graph.edges:
        if not e.typed and frozenset((e.source, e.target)) not in typed_pairs \
                and e.key() not in seen_refs:
            seen_refs.add(e.key())
            kept.append(e)
    graph.edges = kept
    return graph


def load_graph(root: Path) -> Graph:
    graph = Graph(root=root)
    for rel in graph_files(root):
        add_file(graph, rel, (root / rel).read_text(encoding="utf-8", errors="replace"))
    return dedupe_edges(graph)


def load_graph_at_ref(root: Path, ref: str) -> Graph:
    graph = Graph(root=root)
    try:
        listing = subprocess.run(
            ["git", "-C", str(root), "ls-tree", "-r", "-z", "--name-only", ref, "--", "."],
            check=True, capture_output=True).stdout.decode("utf-8", "replace").split("\0")
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        raise SystemExit(f"error: cannot read git ref {ref!r} in {root}: {exc}")
    for rel in sorted(filter(is_graph_path, listing), key=reading_order):
        blob = subprocess.run(["git", "-C", str(root), "show", f"{ref}:./{rel}"],
                              capture_output=True).stdout
        add_file(graph, rel, blob.decode("utf-8", "replace"))
    return dedupe_edges(graph)


def prefix_owners(root: Path) -> Dict[str, str]:
    """Read `PREFIX: { file: "..." }` lines from .claude/domain-profile.yaml without PyYAML."""
    owners: Dict[str, str] = {}
    profile = root / ".claude" / "domain-profile.yaml"
    if profile.is_file():
        for line in profile.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^\s+([A-Z][A-Z0-9]*):\s*\{[^}]*file:\s*\"([^\"]+)\"", line)
            if m:
                owners[m.group(1)] = m.group(2)
    return owners


# ----------------------------------------------------------------------------- reasoning


def support_sets(graph: Graph, rid: str) -> Tuple[List[Record], List[Record]]:
    supporting, contradicting = [], []
    seen: Set[str] = set()
    for e in graph.inbound(rid, typed_only=True):
        src = graph.records.get(e.source)
        if not src or not src.active or src.id in seen:
            continue
        if e.predicate == "supports":
            supporting.append(src)
            seen.add(src.id)
        elif e.predicate == "contradicts":
            contradicting.append(src)
            seen.add(src.id)
    for e in graph.outbound(rid, typed_only=True):
        tgt = graph.records.get(e.target)
        if e.predicate == "informed-by" and tgt and tgt.active and tgt.id not in seen:
            supporting.append(tgt)
            seen.add(tgt.id)
    return supporting, contradicting


def earned_confidence(graph: Graph, rid: str) -> Tuple[int, str]:
    """Ceiling a claim's confidence can reach from its linked evidence."""
    return evidence_ladder(support_sets(graph, rid)[0])


def evidence_ladder(supporting: List[Record]) -> Tuple[int, str]:
    """What these records would earn a claim, and why.

    DRAFT rule for Matt to tune (graph-protocol.md, "Earned confidence"):
      1/5  zero or one supporting record (an assumption or a single data point)
      2/5  two or more supporting records
      3/5  three or more supporting records at 3/5 or better
      4/5  five or more at 3/5 or better, and two of them show money or a workaround (tier 1-2)
      5/5  the above plus at least one supporting record at 5/5 (production behavior)
    """
    strong = [r for r in supporting if (r.confidence or 0) >= 3]
    paid = [r for r in strong if r.tier is not None and r.tier <= 2]
    if len(strong) >= 5 and any(r.confidence == 5 for r in supporting):
        return 5, f"{len(strong)} strong records incl. production evidence"
    if len(strong) >= 5 and len(paid) >= 2:
        return 4, f"{len(strong)} strong records, {len(paid)} show money or a workaround"
    if len(strong) >= 3:
        return 3, f"{len(strong)} supporting records at 3/5 or better"
    if len(supporting) >= 2:
        return 2, f"{len(supporting)} supporting records, {len(strong)} at 3/5 or better"
    return 1, f"{len(supporting)} supporting record(s)"


def borrowed_confidence(graph: Graph, rid: str) -> Tuple[int, str]:
    """Ceiling a choice (Rule, Decision) or a design (Feature, Journey, Metric, Persona) can
    state, and why.

    DRAFT rule for Matt to tune (graph-protocol.md, "Borrowed confidence"). It is the higher of
      (a) the strongest claim, choice or design it is `informed-by`, `derived-from` or
          `supported-by`, at what that record states and has itself earned or borrowed
      (b) what the evidence records linked the same way would earn a claim (evidence_ladder),
          so one 4/5 interview lends 1/5, not 4/5
    and 1/5 with neither. Only active records count, each once. An untyped v1 CFD record counts as
    evidence, as it does for a claim; any other record without a registered type lends nothing.
    Ceilings start from (b) and rise until they settle, so two records that only cite each other
    stay at 1/5."""
    if graph.borrowed is None:
        borrowers = [r for r in graph.records.values() if r.spec and r.type in BORROWING_TYPES]
        ceilings: Dict[str, Tuple[int, str]] = {}
        leans_on: Dict[str, List[Record]] = {}
        for rec in borrowers:
            ids = dict.fromkeys(graph.linked(rec.id, SOURCE_LINKS))  # each record once, in order
            linked = [graph.records[i] for i in ids if i in graph.records and graph.records[i].active]
            leans_on[rec.id] = [r for r in linked if r.spec and r.type in CLAIM_TYPES | BORROWING_TYPES]
            direct = [r for r in linked
                      if (r.type in EVIDENCE_TYPES if r.spec else r.prefix == "CFD")]
            most, why = evidence_ladder(direct)
            ceilings[rec.id] = (most, f"directly linked evidence: {why}" if direct else "")

        def lends(src: Record) -> int:
            own = earned_confidence(graph, src.id) if src.type in CLAIM_TYPES else ceilings[src.id]
            return min(src.confidence or 0, own[0])

        settled = False
        while not settled:
            settled = True
            for rec in borrowers:
                for src in leans_on[rec.id]:
                    worth, (most, why) = lends(src), ceilings[rec.id]
                    if worth > most or (worth == most and not why):
                        ceilings[rec.id] = (worth, f"strongest record it rests on: {src.id}")
                        settled = False
        graph.borrowed = ceilings
    return graph.borrowed.get(rid, (1, ""))


def ceiling_of(graph: Graph, rec: Record) -> Optional[Tuple[int, str]]:
    """The most a record may state and why, or None for types that state their own confidence."""
    if rec.type in CLAIM_TYPES and rec.spec:
        return earned_confidence(graph, rec.id)
    if rec.type in BORROWING_TYPES and rec.spec:
        most, why = borrowed_confidence(graph, rec.id)
        return most, why or "it rests on no active claim, choice or evidence; link one with `informed-by →`"
    return None


@dataclass
class Finding:
    severity: str  # error | warn | info
    rule: str
    id: str
    message: str


def check_graph(graph: Graph, scope: Optional[Set[str]] = None) -> List[Finding]:
    out: List[Finding] = []
    in_scope = (lambda rid: True) if not scope else (lambda rid: rid in scope)

    def add(rule: str, rid: str, message: str, severity: Optional[str] = None) -> None:
        out.append(Finding(severity or RULES[rule], rule, rid, message))

    for rid in sorted(scope or ()):
        if rid not in graph.records:
            add("not-found", rid, "no such record; check the ID, its heading and the file it is in")
    for rid, rel, line in graph.duplicates:
        if in_scope(rid):
            add("duplicate-id", rid, f"defined again at {rel}:{line} (first at "
                f"{graph.records[rid].file}:{graph.records[rid].line})")
    for rid, pred, rel in graph.unknown_predicates:
        if in_scope(rid):
            add("unknown-predicate", rid, f"`{pred}` is not in the vocabulary; use a core predicate "
                f"or a namespaced one like `explore:{pred}`")
    for e in graph.edges:
        if e.typed and in_scope(e.authored_in):
            missing = [i for i in (e.target, e.source) if i not in graph.records]
            if len(missing) == 1:
                add("unresolved-link", e.authored_in, f"`{e.authored_form} → {missing[0]}` points at "
                    "a record that does not exist")
    for rel in graph.uninitialized_with_records:
        add("template-flag", rel, "file holds records but still says template_state: uninitialized, "
            "so the readiness scorer skips it; set it to active")

    for rid, rec in graph.records.items():
        if not in_scope(rid):
            continue
        listed = TYPES.get(rec.type)
        if listed and rec.prefix != listed.prefix and rec.prefix in TYPED_PREFIXES:
            add("wrong-home", rid, f"{listed.name} records use {listed.prefix} IDs and live in "
                f"{HOMES[listed.prefix]}; this one is filed as {rec.prefix}")
        if rec.spec:
            check_type(graph, rec, add)
            if rec.type in EXPLORE_TYPES:
                check_explore(graph, rec, add)
            check_shape(graph, rec, add)
            check_confidence(graph, rec, add)
            if rec.status == "proposed":
                add("awaiting-review", rid, "proposed; the person has not accepted it yet")
    check_scope(graph, in_scope, add)
    for a, b in open_conflicts(graph):
        if in_scope(a) or in_scope(b):
            add("conflict", a, f"`conflicts-with → {b}` and both are active; ask the person which holds")
    order = {"error": 0, "warn": 1, "info": 2}
    return sorted(out, key=lambda f: (order[f.severity], f.id, f.rule))


def label(key: str) -> str:
    return key.replace("_", " ").title()


def check_type(graph: Graph, rec: Record, add) -> None:
    """What the registry row says: required and expected fields, allowed values, links."""
    spec, rid = rec.spec, rec.id
    for key in spec.required:
        if not rec.fields.get(key):
            add("missing-field", rid, f"no **{label(key)}:** field")
    for key, allowed in spec.values.items():
        if rec.fields.get(key) and rec.value(key) is None:
            add("invalid-value", rid, f"**{label(key)}:** is `{rec.fields[key]}`; use one of "
                + ", ".join(allowed))
    if spec.verb != "explore" and "confidence" in spec.required and rec.fields.get("confidence") \
            and rec.confidence is None:
        add("invalid-value", rid, "**Confidence:** needs a score from 1/5 to 5/5, then its basis")
    if spec.next_target and rec.confidence is not None and rec.confidence < 5 \
            and not rec.fields.get("next_target"):
        add("next-target", rid, "confidence is below 5/5 but no **Next Target:** says what "
            "evidence would raise it")
    missing = [label(k) for k in spec.expected if not rec.has(k)]
    if missing:
        add("expected-field", rid, f"{spec.name} records usually have: " + ", ".join(missing))
    if rec.active:
        for link in spec.links:
            if not graph.linked(rid, link.predicates, link.targets):
                add(link.rule, rid, link.message)
    if spec.kind == "evidence":
        if rec.tier is None:
            add("missing-tier", rid, "evidence record has no **Evidence Tier:**")
        elif rec.tier == 5 and rec.status == "accepted":
            add("speculation", rid, "tier 5 is speculation; it cannot be accepted as evidence")
        if rec.active and not graph.linked(rid):
            add("orphan-evidence", rid, "links to nothing; say which claim it supports or contradicts")
    if rec.type in CHOICE_TYPES and rec.status == "accepted" and not rec.fields.get("decided_by"):
        add("unsigned-acceptance", rid, "accepted with no **Decided By:** (role, date, and their words)")


def check_explore(graph: Graph, rec: Record, add) -> None:
    rid = rec.id
    if rec.type == "interview":
        if not rec.fields.get("goal"):
            add("interview-goal", rid, "no **Goal:** (one opportunity or assumption per interview)")
        if not rec.has_section("bad data"):
            add("bad-data-inventory", rid,
                "no Bad Data section (compliments, fluff, ideas), even if empty")
    if rec.type == "competitor":
        cat = rec.fields.get("category", "").strip().lower()
        if not any(cat.startswith(c) for c in COMPETITOR_CATEGORIES):
            add("competitor-category", rid,
                "**Category:** should be Direct, Adjacent, Workaround or Do-nothing")
    if rec.type == "problem":
        missing = [k for k in PROBLEM_ELEMENTS if not rec.fields.get(k)]
        if missing:
            add("problem-elements", rid, "missing problem elements: " + ", ".join(missing))
    if rec.type == "landscape":
        counts = {c: 0 for c in COMPETITOR_CATEGORIES}
        for e in graph.inbound(rid, typed_only=True):
            src = graph.records.get(e.source)
            if e.predicate == "part-of" and src and src.type == "competitor" and src.active:
                cat = src.fields.get("category", "").strip().lower()
                for c in COMPETITOR_CATEGORIES:
                    if cat.startswith(c):
                        counts[c] += 1
        short = [f"{c} {counts[c]}/{q}" for c, q in LANDSCAPE_QUOTAS.items() if counts[c] < q]
        if short:
            add("landscape-quota", rid, "below the discovery minimum: " + ", ".join(short)
                + " (or note why fewer exist)")


def check_shape(graph: Graph, rec: Record, add) -> None:
    rid = rec.id
    if rec.type == "value" and rec.status == "accepted" and rec.value("desire_tier") == "5":
        add("builder-assumes", rid, "Desire Tier 5 means the builder assumes people want it; find "
            "someone who does before accepting it")
    if rec.type == "journey" and rec.active:
        if rec.value("kind") == "Core" and not graph.linked(rid, ("designed-for",), ("KPI",)):
            add("core-journey-kpi", rid, "a Core journey with no `designed-for → KPI` link; which "
                "metric shows its value arrived?")
        steps = rec.numbered_lines("steps")
        if steps >= MEGA_JOURNEY_STEPS:
            add("mega-journey", rid, f"{steps} numbered steps; split it into journeys of their own "
                "and place or cut every step")


def journey_features(graph: Graph) -> Set[str]:
    """IDs that active journeys use: what a Journey `requires`, and whatever a v1 one mentions."""
    used = {i for r in graph.of_type("journey") for i in graph.linked(r.id, ("requires",))}
    v1 = {r.id for r in graph.records.values() if r.prefix == "UJ" and r.active and not r.spec}
    return used | {e.target for e in graph.edges if e.source in v1}


def check_confidence(graph: Graph, rec: Record, add) -> None:
    """Earned confidence for claims, borrowed confidence for everything decided or designed."""
    limit = ceiling_of(graph, rec) if rec.active else None
    if limit is None:
        return
    (ceiling, why), conf, rid = limit, rec.confidence, rec.id
    over = conf is not None and conf > ceiling
    if rec.type in CLAIM_TYPES:
        supporting, contradicting = support_sets(graph, rid)
        if not supporting:
            add("unsupported-claim", rid, "no evidence supports this claim yet")
        if over:
            add("over-claimed", rid,
                f"states {conf}/5 but its linked evidence earns {ceiling}/5 ({why})")
        if contradicting:
            strong = [r for r in supporting if (r.confidence or 0) >= 3]
            add("contested", rid, f"{len(contradicting)} record(s) contradict it "
                f"({', '.join(r.id for r in contradicting)}) vs {len(supporting)} supporting",
                "warn" if len(contradicting) >= max(1, len(strong)) else "info")
        return
    if over:
        add("over-claimed", rid, f"states {conf}/5 but can borrow only {ceiling}/5 ({why})")
    worth = min(conf or 1, ceiling)
    if rec.value("reversibility") == "One-way" and worth <= 2:
        add("one-way-door", rid, f"cannot be undone and rests on {worth}/5; get stronger evidence "
            "or make it reversible first")


def check_scope(graph: Graph, in_scope, add) -> None:
    features = graph.of_type("feature")
    for f in features:
        if in_scope(f.id) and f.value("class") == "Table Stakes" and f.value("priority") == "P0":
            points_at = graph.linked(f.id, SOURCE_LINKS + ("designed-for",), ("KPI", "BR"))
            needed_by = [o for o in features if o.id != f.id and o.value("priority") == "P0"
                         and o.value("class") != "Table Stakes" and f.id in graph.linked(o.id, ("requires",))]
            if not points_at and not needed_by:
                add("table-stakes-p0", f.id, "Table Stakes alone does not make a P0; link the metric, "
                    "the rule or the P0 feature that needs it, or lower its priority")
    if graph.of_type("journey"):
        used = journey_features(graph)
        for f in features:
            if in_scope(f.id) and f.id not in used:
                add("feature-coverage", f.id, "no Journey `requires` it; add it to the journey that "
                    "needs it, or cut it from scope")
    late = [f.id for f in features if f.value("priority") in ("P2", "P3")]
    if len(features) >= SCOPE_BLOAT_MIN and len(late) > SCOPE_BLOAT_SHARE * len(features) \
            and any(in_scope(f.id) for f in features):
        add("scope-bloat", "FEA", f"{len(late)} of {len(features)} active features are P2 or P3 "
            f"({', '.join(late)}), above {SCOPE_BLOAT_SHARE:.0%}; cut some or say why they stay")


def open_conflicts(graph: Graph) -> List[Tuple[str, str]]:
    """Pairs linked `conflicts-with` where both records are still active, each pair once."""
    pairs = {(min(e.source, e.target), max(e.source, e.target)) for e in graph.edges
             if e.typed and e.predicate == "conflicts-with"}
    return sorted(p for p in pairs if all(i in graph.records and graph.records[i].active for i in p))


# ----------------------------------------------------------------------------- commands


def ceiling_word(rec: Record) -> str:
    return "earned" if rec.type in CLAIM_TYPES else "borrowed"


def fmt_card(rec: Record, graph: Optional[Graph] = None) -> str:
    bits = [rec.id]
    if rec.type:
        bits.append(rec.type.title())
    if rec.status:
        bits.append(rec.status)
    if rec.confidence is not None:
        c = f"{rec.confidence}/5"
        limit = ceiling_of(graph, rec) if graph is not None else None
        if limit:
            c += f" ({ceiling_word(rec)} {limit[0]})"
        bits.append(c)
    if rec.tier is not None:
        bits.append(f"tier {rec.tier}")
    return " · ".join(bits) + f" — {rec.title}"


class Gap(NamedTuple):
    gap: str                 # stable name for --json
    label: str
    ids: List[str]
    notes: Dict[str, str]    # what to read next to an ID


def find_gaps(graph: Graph, verb: str, today: date, stale_days: int) -> List[Gap]:
    """Deterministic gaps the given verb usually works on. Like `check`, it looks only at
    typed records; an untyped v1 epic still counts as holding the specs it mentions."""
    gaps: List[Gap] = []

    def gap(name: str, text: str, recs: Iterable, notes: Optional[Dict[str, str]] = None) -> None:
        gaps.append(Gap(name, text, [r if isinstance(r, str) else r.id for r in recs], notes or {}))

    def pointed_at(sources: Iterable[Record], predicates: Tuple[str, ...]) -> Set[str]:
        return {i for r in sources for i in graph.linked(r.id, predicates)}

    if verb == "explore":
        claims = [r for r in graph.records.values() if r.spec and r.type in CLAIM_TYPES and r.active
                  and r.fields.get("next_target") and (r.confidence or 0) < 5]
        claims.sort(key=lambda r: (r.confidence or 0, r.id))
        gap("claims-to-test", "Claims with a Next Target, weakest first", claims,
            {r.id: f"{r.confidence or '?'}/5. {r.fields['next_target']}" for r in claims})
    elif verb == "shape":
        # A Value answers a pain it links to, and any claim that the evidence it links to supports.
        answered = pointed_at(graph.of_type("value"), SOURCE_LINKS)
        answered |= {e.target for e in graph.edges if e.predicate == "supports" and e.source in answered}
        gap("pain-without-value", "Problems and patterns no Value answers",
            [r for r in graph.of_type("problem", "pattern") if r.id not in answered])
        gap("value-without-feature", "Values no Feature serves",
            [r for r in graph.of_type("value")
             if not any(i.startswith("FEA-") for i in graph.linked(r.id))])
        gap("feature-without-journey", "Features no Journey uses",
            [r for r in graph.of_type("feature") if r.id not in journey_features(graph)])
        gap("metric-without-kill-threshold", "Metrics with no Kill Threshold",
            [r for r in graph.of_type("metric") if not r.fields.get("kill_threshold")])
    elif verb == "decide":
        rules = graph.of_type("rule", "decision")
        kinds = {r.value("kind") for r in rules}
        contested = {r.id: against for r in graph.records.values()
                     if r.spec and r.type in CLAIM_TYPES and r.active
                     for against in [support_sets(graph, r.id)[1]] if against}
        due = {}
        for r in rules:
            for raw in sorted(ISO_DATE_RE.findall(r.fields.get("review_trigger", "")))[:1]:
                if raw <= today.isoformat():
                    due[r.id] = f"was due {raw}: {r.fields['review_trigger']}"
        gap("open-choices", "Proposed rules and decisions waiting for the person",
            [r for r in rules if r.status == "proposed"])
        gap("review-due", "Review triggers that have passed", sorted(due), due)
        gap("contested-claims", "Contested claims", sorted(contested),
            {i: "contradicted by " + ", ".join(r.id for r in c) for i, c in contested.items()})
        gap("conflicts", "Records that conflict", [f"{a} and {b}" for a, b in open_conflicts(graph)])
        gap("no-product-type", "No Product Type rule yet, though these are written",
            graph.of_type("problem", "landscape") if "Product Type" not in kinds else [])
        gap("no-target", "A Landscape but no Target rule",
            graph.of_type("landscape") if "Target" not in kinds else [])
    elif verb == "build":
        epics = [r for r in graph.records.values() if r.prefix == "EPIC"]
        scoped = pointed_at((e for e in epics if e.spec), ("implements",))
        mentioned = {e.target for e in graph.edges for o in [graph.records.get(e.source)]
                     if o and o.prefix == "EPIC" and not o.spec}
        tested = pointed_at(graph.of_type("test"), ("verifies",))
        gap("feature-without-epic", "Accepted or P0 features in no epic",
            [r for r in graph.of_type("feature") if r.id not in scoped | mentioned
             and (r.status == "accepted" or r.value("priority") == "P0")])
        gap("spec-without-test", "Specs in an epic that no Test verifies", sorted(scoped - tested))
    elif verb == "learn":
        read = pointed_at(graph.of_type("reading"), ("monitors",))
        taught = {i for r in graph.records.values() if r.prefix == "LL" and r.active
                  for i in graph.linked(r.id)}
        gap("metric-without-reading", "Metrics with no Reading",
            [r for r in graph.of_type("metric") if r.id not in read])
        gap("feedback-without-disposition", "Feedback with no Disposition",
            [r for r in graph.of_type("feedback") if not r.fields.get("disposition")])
        gap("epic-without-lesson", "Complete epics with no Lesson",
            [r for r in graph.of_type("epic") if r.status == "complete" and r.id not in taught])
    elif verb == "check":
        # A Next Target has not moved when nothing linked to the claim is dated since.
        stale, undated = {}, []
        for r in graph.of_type(*CLAIM_TYPES):
            if not r.fields.get("next_target") or (r.confidence or 0) >= 5:
                continue
            supporting, contradicting = support_sets(graph, r.id)
            dates = [d for x in [r] + supporting + contradicting for d in x.dates(today)]
            if not dates:
                undated.append(r)
            elif (today - max(dates)).days > stale_days:
                stale[r.id] = (f"nothing new for {(today - max(dates)).days} days (since {max(dates)}). "
                               f"{r.fields['next_target']}")
        gap("stale-claims", f"Claims whose Next Target has not moved in {stale_days} days", sorted(stale), stale)
        gap("undated-claims", "Claims with no date, so their age is unknown", undated)
    return gaps


def cmd_orient(graph: Graph, args) -> int:
    by_prefix: Dict[str, int] = {}
    by_status: Dict[str, int] = {}
    for rec in graph.records.values():
        by_prefix[rec.prefix] = by_prefix.get(rec.prefix, 0) + 1
        by_status[rec.status or "unset"] = by_status.get(rec.status or "unset", 0) + 1
    claims = [r for r in graph.records.values() if r.type in CLAIM_TYPES and r.active]
    claims.sort(key=lambda r: (r.confidence or 0, r.id))
    findings = check_graph(graph)
    threads = [f for f in findings if f.rule in (
        "over-claimed", "contested", "orphan-evidence", "unsupported-claim", "landscape-quota",
        "unresolved-link", "template-flag", "conflict", "orphan-feature", "unsigned-acceptance",
        "builder-assumes", "one-way-door", "scope-bloat", "epic-without-specs", "test-verifies-nothing",
        "reading-without-metric")]
    proposed = [r.id for r in graph.records.values() if r.status == "proposed"]
    data = {
        "root": str(graph.root), "files": len(graph.files), "records": len(graph.records),
        "by_prefix": by_prefix, "by_status": by_status,
        "claims": [dict(r.card(), earned=earned_confidence(graph, r.id)[0],
                        next_target=r.fields.get("next_target"),
                        supports=len(support_sets(graph, r.id)[0]),
                        contradicts=len(support_sets(graph, r.id)[1])) for r in claims],
        "open_threads": [f.__dict__ for f in threads], "awaiting_review": proposed,
    }
    gaps = find_gaps(graph, args.verb, args.today, args.stale_days) if args.verb else []
    counts = {s: sum(1 for f in findings if f.severity == s) for s in ("error", "warn", "info")}
    if args.verb:
        data["for"] = {"verb": args.verb, "today": args.today.isoformat(),
                       "gaps": [g._asdict() for g in gaps]}
        if args.verb == "check":
            data["for"]["counts"] = counts
    if args.json:
        print(json.dumps(data, indent=2))
        return 0
    print(f"PRD-CE graph: {len(graph.records)} records in {len(graph.files)} files ({graph.root.name})")
    if not graph.records:
        print("  Empty graph. Start with problem-framing: there is nothing to relate to yet.")
        return 0
    print("  By prefix: " + " · ".join(f"{k} {v}" for k, v in sorted(by_prefix.items())))
    print("  By status: " + " · ".join(f"{k} {v}" for k, v in sorted(by_status.items())))
    if claims:
        print("\nClaims, weakest first:")
        for c in claims[: args.limit]:
            sup, con = support_sets(graph, c.id)
            print(f"  {fmt_card(c, graph)}")
            print(f"      evidence: {len(sup)} supporting, {len(con)} contradicting")
            if c.fields.get("next_target"):
                print(f"      next: {c.fields['next_target']}")
    if threads:
        print("\nOpen threads:")
        for f in threads[: args.limit]:
            print(f"  [{f.severity}] {f.id}: {f.message}")
    if proposed:
        print(f"\nAwaiting the person's review: {', '.join(sorted(proposed))}")
    if args.verb:
        print(f"\nFor {args.verb}:")
        if args.verb == "check":
            print(f"  Findings: {counts['error']} error(s), {counts['warn']} warning(s), {counts['info']} info")
        for gap in gaps:
            if not gap.ids:
                continue
            print(f"  {gap.label}: " + ", ".join(gap.ids))
            for rid in [i for i in gap.ids if i in gap.notes][: args.limit]:
                print(f"      {rid}: {gap.notes[rid]}")
        if not any(g.ids for g in gaps):
            print("  No gaps this script can see.")
    return 0


def search_terms(query: str) -> List[str]:
    words = re.findall(r"[a-z0-9][a-z0-9'-]*", query.lower())
    return [w for w in words if len(w) >= 3 and w not in STOPWORDS] or words


def cmd_related(graph: Graph, args) -> int:
    query = " ".join(args.query).strip()
    if ID_RE.fullmatch(query):
        rec = graph.records.get(query)
        if not rec:
            print(f"{query} is not defined in this graph." + (
                " It is mentioned, though." if query in graph.mentioned_ids else ""))
            return 1
        return print_neighborhood(graph, rec, args)
    terms = search_terms(query)
    scored = []
    for rec in graph.records.values():
        title, body = rec.title.lower(), rec.body.lower()
        score = sum(3 * title.count(t) + body.count(t) for t in terms)
        hits = sum(1 for t in terms if t in title or t in body)
        if hits:
            scored.append((hits, score, rec))
    scored.sort(key=lambda x: (-x[0], -x[1], x[2].id))
    top = scored[: args.limit]
    if args.json:
        print(json.dumps([dict(r.card(), matched_terms=h, score=s,
                               links=summarize_links(graph, r)) for h, s, r in top], indent=2))
        return 0
    if not top:
        print(f"No records mention: {', '.join(terms)}. This would be new to the graph.")
        return 0
    print(f"Records related to \"{query}\" (terms: {', '.join(terms)}):")
    for hits, score, rec in top:
        print(f"  {fmt_card(rec, graph)}")
        links = summarize_links(graph, rec)
        if links:
            print(f"      links: {links}")
        print(f"      at {rec.file}:{rec.line} · matched {hits}/{len(terms)} terms")
    return 0


def summarize_links(graph: Graph, rec: Record) -> str:
    parts = [f"{e.predicate} → {e.target}" for e in graph.outbound(rec.id, typed_only=True)]
    parts += [f"{e.source} {e.predicate} → this" for e in graph.inbound(rec.id, typed_only=True)]
    return "; ".join(parts)


def print_neighborhood(graph: Graph, rec: Record, args) -> int:
    out_edges = graph.outbound(rec.id)
    in_edges = graph.inbound(rec.id)
    if args.json:
        data = dict(rec.card(), fields=rec.fields,
                    outbound=[dict(predicate=e.predicate, target=e.target,
                                   target_card=graph.records[e.target].card() if e.target in graph.records else None)
                              for e in out_edges],
                    inbound=[dict(predicate=e.predicate, source=e.source,
                                  source_card=graph.records[e.source].card() if e.source in graph.records else None)
                             for e in in_edges])
        limit = ceiling_of(graph, rec)
        if limit:
            data[f"{ceiling_word(rec)}_confidence"] = limit[0]
        print(json.dumps(data, indent=2))
        return 0
    print(fmt_card(rec, graph))
    print(f"  at {rec.file}:{rec.line}")
    if rec.fields.get("next_target"):
        print(f"  next: {rec.fields['next_target']}")
    limit = ceiling_of(graph, rec)
    if limit:
        print(f"  {ceiling_word(rec)} confidence: {limit[0]}/5 ({limit[1]})")

    def show(label: str, edges: List[Edge], other: str) -> None:
        if not edges:
            return
        print(f"  {label}:")
        for e in sorted(edges, key=lambda x: (not x.typed, x.predicate, getattr(x, other))):
            oid = getattr(e, other)
            o = graph.records.get(oid)
            desc = fmt_card(o, graph) if o else f"{oid} (not defined)"
            print(f"    {e.predicate:<14} {desc}")
            if args.depth > 1 and o:
                for e2 in graph.outbound(o.id, typed_only=True):
                    if e2.target != rec.id:
                        t2 = graph.records.get(e2.target)
                        print(f"        └ {e2.predicate} → {e2.target}"
                              + (f" — {t2.title}" if t2 else ""))
    show("Points to", out_edges, "target")
    show("Pointed at by", in_edges, "source")
    return 0


def id_home(graph: Graph, prefix: str) -> Optional[str]:
    """The file that owns a prefix: the domain profile, else where its records already are,
    else the PRD-CE default."""
    base = prefix.split("-")[0]
    owners = prefix_owners(graph.root)
    if prefix in owners or base in owners:
        return owners.get(prefix, owners.get(base))
    existing = sorted({r.file for r in graph.records.values() if r.prefix == base})
    if existing and base != "EPIC":
        return existing[0]
    home = HOMES.get(base)
    if home and home.startswith("SoT/") and (graph.root / "product" / "SoT").is_dir() \
            and not (graph.root / "SoT").is_dir():
        return "product/" + home
    return home


def cmd_next_id(graph: Graph, args) -> int:
    prefix = args.prefix.upper().rstrip("-")
    pat = re.compile(r"^" + re.escape(prefix) + r"-(\d{2,4})$")
    found = [m.group(1) for ids in (graph.records, graph.mentioned_ids)
             for m in map(pat.match, sorted(ids)) if m]
    # Match the width in use (EPIC-01, TEST-001); records are listed first, so they win a tie.
    widths = [len(digits) for digits in found]
    width = max(widths, key=widths.count) if widths else 2 if prefix == "EPIC" else 3
    start = max(map(int, found), default=0) + 1
    ids = [f"{prefix}-{n:0{width}d}" for n in range(start, start + args.count)]
    owner = id_home(graph, prefix)
    exists = bool(owner) and (graph.root / owner).exists()
    if args.json:
        data = {"ids": ids, "file": owner}
        if owner and not exists:
            data["file_missing"] = True
        print(json.dumps(data, indent=2))
        return 0
    if owner is None:
        where = "no owning file found"
    elif owner.endswith("/"):
        where = f"one new file per ID, such as {owner}{ids[0]}-<slug>.md"
    else:
        where = f"write to {owner}" + ("" if exists else ", which does not exist yet: create it")
    print(" ".join(ids) + f"  ({where})")
    return 0


def cmd_check(graph: Graph, args) -> int:
    scope = set(args.ids) if args.ids else None
    findings = check_graph(graph, scope)
    errors = sum(1 for f in findings if f.severity == "error")
    warns = sum(1 for f in findings if f.severity == "warn")
    shown = [f for f in findings if args.verbose or f.severity != "info"]
    # A named record with no registered Type passes most rules by default; say so.
    untyped = sorted(i for i in scope or () if i in graph.records and not graph.records[i].spec)
    if args.json:
        data = {"errors": errors, "warnings": warns, "findings": [f.__dict__ for f in findings]}
        if untyped:
            data["not_type_checked"] = untyped
        print(json.dumps(data, indent=2))
    else:
        label = f"{len(scope)} record(s)" if scope else f"{len(graph.records)} records"
        print(f"Check: {label} · {errors} error(s) · {warns} warning(s)")
        for f in shown:
            print(f"  [{f.severity}] {f.id} {f.rule}: {f.message}")
        hidden = len(findings) - len(shown)
        if hidden:
            print(f"  ({hidden} info finding(s) hidden; add --verbose)")
        if untyped:
            print(f"  (no Type from the protocol, so type checks did not run: {', '.join(untyped)})")
    if errors or (args.strict and warns):
        return 1
    return 0


def tracked_fields(rec: Record) -> Tuple[str, ...]:
    """Fields worth reporting when they change, such as a priority, a target or a kill threshold.
    Explore's records keep the four attributes `delta` has always compared."""
    if not rec.spec or rec.spec.verb == "explore":
        return ()
    seen = {"status", "confidence", "source", "state"}
    return tuple(k for k in rec.spec.required + rec.spec.expected if k not in seen)


def cmd_delta(graph: Graph, args) -> int:
    if args.against:
        before = load_graph(Path(args.against).resolve())
        label = args.against
    else:
        before = load_graph_at_ref(graph.root, args.since)
        label = args.since
    added = [r for i, r in graph.records.items() if i not in before.records]
    removed = [r for i, r in before.records.items() if i not in graph.records]
    changed = []
    for rid, rec in graph.records.items():
        old = before.records.get(rid)
        if not old:
            continue
        diffs = []
        for attr in ("status", "confidence", "tier", "title"):
            a, b = getattr(old, attr), getattr(rec, attr)
            if a != b:
                diffs.append((attr, a, b))
        for key in tracked_fields(rec):
            a, b = old.fields.get(key), rec.fields.get(key)
            if a != b:
                diffs.append((key, a, b))
        if diffs:
            changed.append((rec, diffs))
    keyset = lambda g: {e.key() for e in g.edges if e.typed or args.all_edges}
    new_edges = sorted(keyset(graph) - keyset(before))
    gone_edges = sorted(keyset(before) - keyset(graph))
    ceilings, lent = [], []
    for rid, rec in graph.records.items():
        if rid in before.records:
            if rec.type in CLAIM_TYPES:
                a, b = earned_confidence(before, rid)[0], earned_confidence(graph, rid)[0]
                if a != b:
                    ceilings.append((rid, a, b))
            elif rec.type in BORROWING_TYPES and rec.spec:
                a, b = borrowed_confidence(before, rid)[0], borrowed_confidence(graph, rid)[0]
                if a != b:
                    lent.append((rid, a, b))
    if args.json:
        print(json.dumps({
            "against": label,
            "added": [r.card() for r in added], "removed": [r.card() for r in removed],
            "changed": [dict(id=r.id, changes=[dict(field=a, before=x, after=y) for a, x, y in d])
                        for r, d in changed],
            "edges_added": [dict(source=s, predicate=p, target=t) for s, p, t in new_edges],
            "edges_removed": [dict(source=s, predicate=p, target=t) for s, p, t in gone_edges],
            "earned_confidence_changes": [dict(id=i, before=a, after=b) for i, a, b in ceilings],
            "borrowed_confidence_changes": [dict(id=i, before=a, after=b) for i, a, b in lent],
        }, indent=2))
        return 0
    print(f"Graph delta against {label}: +{len(added)} records, -{len(removed)}, "
          f"{len(changed)} changed, +{len(new_edges)} links, -{len(gone_edges)} links")
    for r in added:
        print(f"  + {fmt_card(r, graph)}")
    for r in removed:
        print(f"  - {r.id} — {r.title}")
    for r, diffs in changed:
        print(f"  ~ {r.id}: " + "; ".join(f"{a} {x} → {y}" for a, x, y in diffs))
    for word, moved in (("earned", ceilings), ("borrowed", lent)):
        for rid, a, b in moved:
            print(f"  {'↑' if b > a else '↓'} {rid}: {word} confidence {a}/5 → {b}/5")
    if new_edges:
        print("  Links added:")
        for s, p, t in new_edges:
            print(f"    {s} {p} → {t}")
    if gone_edges:
        print("  Links removed:")
        for s, p, t in gone_edges:
            print(f"    {s} {p} → {t}")
    return 0


def iso_date(raw: str) -> date:
    try:
        return date.fromisoformat(raw)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{raw!r} is not a date like 2026-12-31")


def main(argv: Optional[List[str]] = None) -> int:
    # Shared by the program and every command, so both flags work on either side of the command.
    # SUPPRESS keeps a command that was not given a flag from resetting one given before it.
    common = argparse.ArgumentParser(add_help=False, argument_default=argparse.SUPPRESS)
    common.add_argument("--repo", help="project root (default: nearest folder with SoT/ or PRD.md)")
    common.add_argument("--json", action="store_true", help="machine-readable output")
    parser = argparse.ArgumentParser(prog="sot_graph.py", description=__doc__.split("\n\n")[0],
                                     parents=[common])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("orient", parents=[common], help="what the graph already knows")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--for", dest="verb", choices=VERBS, help="add the gaps this verb usually works on")
    p.add_argument("--stale-days", type=int, default=90,
                   help="with --for check: how long a claim may go without news (default 90)")
    p.add_argument("--today", type=iso_date, default=date.today(),
                   help="with --for check or decide: the date to count from, for repeatable runs")
    p = sub.add_parser("related", parents=[common], help="records about an ID or a term, with links")
    p.add_argument("query", nargs="+")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--depth", type=int, default=1, choices=(1, 2))
    p = sub.add_parser("next-id", parents=[common], help="next free ID for a prefix")
    p.add_argument("prefix")
    p.add_argument("--count", type=int, default=1)
    p = sub.add_parser("check", parents=[common], help="validate records against the graph protocol")
    p.add_argument("ids", nargs="*")
    p.add_argument("--strict", action="store_true", help="warnings also fail")
    p.add_argument("--verbose", action="store_true", help="show info findings")
    p = sub.add_parser("delta", parents=[common], help="what changed in the graph")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--since", default="HEAD", help="git ref to compare with (default HEAD)")
    group.add_argument("--against", help="another project folder to compare with")
    p.add_argument("--all-edges", action="store_true", help="include untyped references")

    args = parser.parse_args(argv, argparse.Namespace(repo=None, json=False))
    root = Path(args.repo).resolve() if args.repo else find_root(Path(os.getcwd()))
    if not root.is_dir():
        print(f"error: {root} is not a folder", file=sys.stderr)
        return 2
    graph = load_graph(root)
    handlers = {"orient": cmd_orient, "related": cmd_related, "next-id": cmd_next_id,
                "check": cmd_check, "delta": cmd_delta}
    return handlers[args.command](graph, args)


if __name__ == "__main__":
    sys.exit(main())
