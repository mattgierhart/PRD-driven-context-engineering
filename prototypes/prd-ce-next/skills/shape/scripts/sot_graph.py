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

What it reads: SoT/*.md (or product/SoT/*.md), PRD.md, every file the domain profile names,
epics/EPIC-*.md (one record per file, from its `# EPIC-NN` heading), and from README.md only the
KPI records. A record's prefix must be in HOMES or in the domain profile.

Record format: see ../graph-protocol.md. The parser also reads PRD-CE v1 records
(`**Field**: value` lines and bare ID mentions), treating untyped mentions as `references`. A
`- **Field:** value` may wrap onto the lines below it, up to the next blank line or bullet.
Type checks apply only to a record with a `- **Type:** X` line where X is in TYPES and the ID has
that type's prefix. Any other record is read for its links and never held to them.

Rules `check` applies (names and severities are stable; RULES below is the same list)
  error  duplicate-id           the ID is defined twice
  error  not-found              an ID passed to `check` is not a record the script can read
  error  unknown-predicate      a link uses a predicate outside the vocabulary
  error  wrong-home             the Type belongs to another prefix (a Feature filed as CFD)
  error  missing-field          a required field is missing or empty
  error  invalid-value          a field holds a value outside its allowed list, or no 1/5 to 5/5 score
  error  over-claimed           a claim states more confidence than its evidence earns
  error  speculation            tier 5 evidence marked Accepted
  error  builder-assumes        a Value at Desire Tier 5 (the builder assumes it) is Accepted
  error  unsigned-acceptance    an accepted Rule or Decision has no Decided By
  error  orphan-feature         a Feature links to no active CFD, BR or KPI record as its reason (the
                                Target rule is not one), and no active Feature `requires` it
  error  epic-without-specs     an Epic implements nothing
  error  test-verifies-nothing  a Test has no `verifies` link
  error  reading-without-metric a Reading has no `monitors` link to a KPI
  error  complete-untested      an Epic is Complete and no test on what it builds has passed (warn when one
                                has, and another never ran or a spec has none)
  warn   unreadable-heading     a heading names an ID but is not written as a record
  warn   unclosed-block         a code fence, comment or template section hides the rest of a file
  warn   unknown-type           the Type is not in the protocol, so no type check ran
  warn   unread-link            an ID under Relationships is not in a typed link
  warn   unresolved-link        a typed link points at a record that does not exist
  warn   template-flag          a file with records still says template_state: uninitialized
  warn   next-target            evidence or a claim below 5/5 with no Next Target
  warn   other-file             the project profile keeps this prefix in another file
  warn   missing-tier           an evidence record has no Evidence Tier
  warn   orphan-evidence        an evidence record links to nothing
  warn   interview-goal         an Interview has no Goal
  warn   bad-data-inventory     an Interview has no Bad Data section
  warn   competitor-category    a Competitor has no valid Category
  warn   problem-elements       a Problem misses one of its five elements
  warn   landscape-quota        a Landscape is below the discovery minimum (info when its Coverage Note
                                says why fewer exist)
  warn   unsupported-claim      a claim has no supporting evidence
  warn   expected-field         a field or section the type usually has is missing
  warn   expected-link          a link the type usually has is missing (a KPI: on P0 and P1 features)
  warn   table-stakes-p0        a Table Stakes feature is P0 and nothing else justifies it
  warn   scope-bloat            over 40% of active features are P2 or P3 (from 5 features up)
  warn   feature-coverage       journeys exist, but no active one requires this active feature
  warn   core-journey-kpi       a Core journey has no `designed-for` link to a KPI
  warn   mega-journey           a journey has 15 or more numbered steps
  warn   one-way-door           a One-way rule or decision with 2/5 or less behind it
  warn   evidence-turned        an accepted Rule or Decision rests on a claim that something newer than its
                                Decided By has put in doubt
  warn   unsigned-rejection     a rejected Rule, Decision or Epic has no Decided By
  warn   unsigned-complete      an Epic is Complete with no Completed (who said so, when, in their words)
  warn   closed-untested        an Epic was closed with specs the person chose not to test (its Untested line)
  warn   unsigned-start         PRD.md says the project Starts At a later verb, with no person, date and words
  warn   early-start            an Epic is In Progress or Testing, and one it `depends-on` is not Complete
  warn   open-fault             a user reported a fault in what a Complete Epic built, handed it to Build, and
                                no Test is `informed-by` that Feedback
  warn   decision-serves-nothing a Decision links to no active Feature or Rule
  warn   failing-test           a Test's Result is Failing (error when a Complete epic implements
                                the spec it verifies)
  warn   complete-open-boxes    an Epic is Complete with boxes not ticked, outside its Out of Scope section
  warn   undated-result         a Test's Result is Passing or Failing with no date
  warn   dependency-loop        `requires` and `depends-on` links lead back to where they started
  warn   rests-on-retired       the record rests on, requires or is designed for one that is rejected
                                or superseded, or is an Epic not yet Complete that implements one
  warn   no-target-link         a Shape record names no Target rule, though one is active
  warn   conflict               two active records are linked `conflicts-with`
  warn   still-active           an accepted record supersedes this one, but it is still active
  warn   contested              records contradict a claim (info while support outweighs them, unless one
                                is a Reading that hit its Kill Threshold)
  warn   kill-threshold-hit     a Reading hit its Kill Threshold, and no Rule or Decision accepted since says
                                it is `informed-by` it; a later Reading does not clear it
  info   choice-scored          a choice or design states a Confidence; the script shows the evidence behind it
  info   awaiting-review        the record is Proposed

A list cut at --limit says so. A reader that stops early (`| head`) changes nothing.

Exit codes: 0 ok (warnings allowed), 1 errors found (or warnings with --strict) or an unknown ID given
to `related`, 2 bad usage: a wrong folder or git ref, or nothing there for `check` or `delta` to read.
With --json, a failure is {"error": "..."}.

@implements P2-004 (prototype: query and trace over Markdown SoT without a generated index)
@implements P6-004 (prototype: output-contract checks for Explore records)
@implements P6-015 (prototype: record types, checks and gaps for all six verbs)
@implements P6-016 (prototype: the checks and gaps that Build and Learn rest on)
"""
from __future__ import annotations

import argparse
import contextlib
import io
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

ID_PATTERN = r"[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)?-\d{2,5}"
ID_RE = re.compile(r"(?<![A-Za-z0-9-])(" + ID_PATTERN + r")(?![A-Za-z0-9-])")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*$")
RECORD_HEADING_RE = re.compile(
    r"^ {0,3}(#{2,3})\s+(" + ID_PATTERN + r")(?![A-Za-z0-9-])\s*([|:—–-]?)\s*(.*?)\s*$"
)
# What follows the first ID when a heading names several ("FEA-001 to FEA-005: scope").
MORE_IDS_RE = re.compile(r"(?:(?:to|and|through|or|&|,|/)\s*)?" + ID_PATTERN + r"(?![A-Za-z0-9-])")
# A heading that opens with something like an ID: `**CFD-002**`, `[CFD-002]`, `cfd-2`.
ODD_ID_RE = re.compile(r"[\W_]*([A-Za-z][A-Za-z0-9]*(?:-[A-Za-z][A-Za-z0-9]*)?)[-‐-―](\d+)(?!\w)\s*([|:]?)")
# An EPIC file is one record: its H1 names it and the body runs to the end of the file.
EPIC_HEADING_RE = re.compile(r"^ {0,3}#\s+(EPIC-\d{2,5})(?![A-Za-z0-9-])\s*(?:[|:—–-]\s*)?(.*?)\s*$")
STARTS_AT_RE = re.compile(r"^\s*(?:>\s*|[-*]\s+)?\*\*Starts At(?::\*\*|\*\*\s*:)\s*(.*?)\s*$", re.I)
FIELD_RE = re.compile(r"^\s*(?:[-*]\s+)?\*\*([^*\n]+?)(?::\*\*|\*\*\s*:)\s*(.*?)\s*$")
EPIC_PLAIN_FIELD_RE = re.compile(r"^(State|Goal):\s*(.*?)\s*$")
PLAIN_CONFIDENCE_RE = re.compile(r"^\s*(?:[-*]\s+)?(Confidence):\s*(.*?)\s*$")
BULLET_FIELD_RE = re.compile(r"^\s*[-*]\s+\*\*[^*\n]+(?::\*\*|\*\*\s*:)")
# A line that starts something of its own (a list item, a table, a rule, an unbolded field), so it
# cannot be the rest of the field above it.
NEW_BLOCK_RE = re.compile(r"\s*(?:$|[-*+]\s|\d+[.)]\s|#{1,6}\s|[|>]|([-*_=])\1\1|(?:Confidence|State|Goal):)")
# The form this protocol writes. v1 wrote `**Type**: X` or `**Type:** X` without the bullet.
TYPE_LINE_RE = re.compile(r"^\s*[-*]\s+\*\*Type:\*\*", re.I)
# `predicate → ID, ID`. Common arrows, Markdown links and `and` between IDs are read too.
LINKED_ID = r"[*`\[\s]*" + ID_PATTERN + r"(?![A-Za-z0-9-])[`\]]*(?:\([^)\s]*\))?`?"
EDGE_RE = re.compile(
    r"(?<![\w:-])([A-Za-z][A-Za-z0-9]*(?:[:-][A-Za-z0-9]+)*)\s*(?:→|⇒|⟶|➜|[-=]{1,2}>)"
    r"(" + LINKED_ID + r"(?:\s*(?:[,;&]|\band\b)(?:\s*and\b)?" + LINKED_ID + r")*)"
)
WRAPPED_LIST_RE = re.compile(r"([,;&]|\band)[ \t]*\n[ \t]*(?=[`\[]*" + ID_PATTERN + ")")
CONFIDENCE_RE = re.compile(r"(?<![\d./])([1-5])\s*/\s*5(?!\d|[./]\d)")
TIER_RE = re.compile(r"\W*(?:tier\s*)?([1-5])(?![\d/]|\.\d)", re.I)
NUMBERED_RE = re.compile(r"^\s*\d+[.)]\s")
BOX_RE = re.compile(r"\s*(?:[-*+]|\d+[.)])\s+\[([ xX]?)\](?=\s|$)")
ISO_DATE_RE = re.compile(r"(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)")
SUGGESTED_ON_RE = re.compile(r"\bsuggested\W+(?:on\s+)?\d{4}-\d{2}-\d{2}", re.I)  # when a trigger was suggested, not when to look
AI_SPEAKER_RE = re.compile(r"\b(?:ai|agent|assistant|claude|chatgpt|copilot|gemini)\s*,\s*\d{4}-\d\d", re.I)
FRONTMATTER_RE = re.compile(r"---[ \t]*\n(?!\s|##|---).*?\n---[ \t]*(?:\n|\Z)", re.S)
FENCE_RE = re.compile(r"^\s*(`{3,}(?=[^`]*$)|~{3,})")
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
# Links to look at again once the other end is rejected or superseded (rests-on-retired). Only the
# record that writes one can mend it, so a retired record's own `supports` link is left alone.
RESTS_ON_LINKS = SOURCE_LINKS + ("requires", "designed-for")
REREAD = ("reread it against what replaced the old record, change what no longer holds, then link the new one; "
          "if nothing replaced it, take the link out")
# Links that say why a feature exists. A rule that `constrains` it limits it; that is no reason. See
# `reasons` for the one that depends on its target, `designed-for`.
REASON_LINKS = SOURCE_LINKS + ("designed-for", "implements", "enforces")
NOT_A_SPEC = {"CFD", "LL", "EPIC", "TEST", "KPI", "PER"}


class LinkRule(NamedTuple):
    rule: str                       # the finding's name when the link is missing
    predicates: Tuple[str, ...]     # any one of these satisfies it; () means any typed link
    targets: Tuple[str, ...]        # prefixes that count; () means any, ("SPEC",) any spec
    message: str
    when: Tuple[str, Tuple[str, ...]] = ("", ())  # (field, values): only records like this need it
    unless_needed: bool = False     # a feature that another one `requires` may go without it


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


SOURCED = ("status", "source")
SCORED = ("status", "confidence", "source")  # evidence and claims; a choice or design has no score of its own
STATUS = {"status": STATUSES}
RULE_KINDS = ("Product Type", "Target", "Avoid", "Wedge", "Focus", "Pricing", "Policy")
DECISION_KINDS = ("Build", "Buy", "Integrate", "Reuse")
REVERSIBILITY = ("Easy", "Costly", "One-way")
STILL_OPEN = ("Explore", "Shape", "Decide", "Build")  # Feedback that waits for one of these verbs
KILL_HIT = "Kill threshold hit"


def _basis(what: str) -> LinkRule:
    return LinkRule("expected-link", SOURCE_LINKS, (), what)


def _choice(name: str, prefix: str, kinds: Tuple[str, ...], *links: LinkRule) -> TypeSpec:
    return TypeSpec(
        name, "decision", "decide", prefix, SOURCED + ("kind",),
        ("reversibility", "review_trigger", "options"),
        dict(STATUS, kind=kinds, reversibility=REVERSIBILITY),
        (_basis("no `informed-by →` link to the evidence it rests on"),) + links)


# One row per record type in graph-protocol.md, section 3. `check`, `orient --for`, `next-id`
# and `delta` all read this table, so a new type is a new row.
_ROWS = (
    # Explore. Its other checks (interview-goal, problem-elements, ...) live in check_explore.
    TypeSpec("Interview", "evidence", "explore", "CFD", SCORED, next_target=True),
    TypeSpec("Observation", "evidence", "explore", "CFD", SCORED, next_target=True),
    TypeSpec("Competitor", "evidence", "explore", "CFD", SCORED, next_target=True),
    TypeSpec("Problem", "claim", "explore", "CFD", SCORED, next_target=True),
    TypeSpec("Pattern", "claim", "explore", "CFD", SCORED, next_target=True),
    TypeSpec("Hypothesis", "claim", "explore", "CFD", SCORED, next_target=True),
    TypeSpec("Landscape", "claim", "explore", "CFD", SCORED, next_target=True),
    # Shape
    TypeSpec("Value", "claim", "shape", "CFD", SCORED,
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
                       "no `derived-from →` or `informed-by →` link to the CFD, BR or KPI record that is "
                       "its reason to exist (the Target rule says who, not why), and no active feature `requires` "
                       "it; add it or cut the feature",
                       unless_needed=True),
              LinkRule("expected-link", ("designed-for",), ("KPI",),
                       "no `designed-for → KPI` link; which metric should it move?",
                       when=("priority", ("P0", "P1")), unless_needed=True))),
    TypeSpec("Persona", "intent", "shape", "PER", SOURCED, (), STATUS,
             (_basis("no `informed-by →` link to the evidence that describes this person"),)),
    TypeSpec("Journey", "intent", "shape", "UJ", SOURCED,
             ("kind", "trigger", "value_moment", "steps"),
             dict(STATUS, kind=("Onboarding", "Core", "Recovery", "Power User")),
             (LinkRule("expected-link", ("designed-for",), ("PER",),
                       "no `designed-for → PER` link; whose journey is it?"),
              LinkRule("expected-link", ("requires",), ("FEA",),
                       "no `requires → FEA` link; which features does it use?"),
              LinkRule("core-journey-kpi", ("designed-for",), ("KPI",),
                       "a Core journey with no `designed-for → KPI` link; which metric shows its value "
                       "arrived?", when=("kind", ("Core",))))),
    # Decide
    _choice("Rule", "BR", RULE_KINDS),
    _choice("Decision", "TECH", DECISION_KINDS,
            LinkRule("decision-serves-nothing", (), ("FEA", "BR"),
                     "links to no feature or rule; name what it serves with `constrains →`, or drop it")),
    # Build
    TypeSpec("Epic", "delivery", "build", "EPIC", ("state",), ("goal", "session_state"),
             {"state": ("Planned", "In Progress", "Testing", "Complete", "Rejected")},
             (LinkRule("epic-without-specs", ("implements",), ("SPEC",),
                       "no `implements →` link; name the specs in scope"),)),
    TypeSpec("Test", "delivery", "build", "TEST", ("status", "kind"), ("result", "scenario"),
             dict(STATUS, kind=("Unit", "Integration", "Contract", "Journey", "Manual"),
                  result=("Not run", "Passing", "Failing")),
             (LinkRule("test-verifies-nothing", ("verifies",), (),
                       "no `verifies →` link; name the spec it checks"),)),
    # Learn
    TypeSpec("Feedback", "evidence", "learn", "CFD", SCORED, ("channel", "disposition"),
             dict(STATUS, channel=("In-app", "Support", "Community", "Survey", "Direct", "Usage"),
                  disposition=STILL_OPEN + ("Watch", "Won't Fix", "Closed")),
             next_target=True),
    TypeSpec("Reading", "evidence", "learn", "CFD", SCORED, ("value", "window", "against_target"),
             dict(STATUS, against_target=("Met", "Short", KILL_HIT, "Too early")),
             (LinkRule("reading-without-metric", ("monitors",), ("KPI",),
                       "no `monitors → KPI` link; which metric did you read?"),),
             next_target=True),
    TypeSpec("Opportunity", "claim", "learn", "CFD", SCORED, (), STATUS,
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
CLAIM_TYPES = {k for k, t in TYPES.items() if t.kind == "claim"}
CHOICES = ("intent", "decision")  # calls somebody made: no score, only the evidence behind them
EXPLORE_TYPES = {k for k, t in TYPES.items() if t.verb == "explore"}
SHAPE_TYPES = {k for k, t in TYPES.items() if t.verb == "shape"}
TYPED_PREFIXES = {t.prefix for t in TYPES.values()}
PATH = ("decide", "shape", "build", "learn")  # the verbs a project that is already live may start at
VERBS = ("explore", "shape", "decide", "build", "learn", "check")

RULES = {
    "duplicate-id": "error", "not-found": "error", "unknown-predicate": "error",
    "wrong-home": "error", "missing-field": "error", "invalid-value": "error",
    "over-claimed": "error", "speculation": "error", "builder-assumes": "error",
    "unsigned-acceptance": "error",
    "orphan-feature": "error", "epic-without-specs": "error", "test-verifies-nothing": "error",
    "reading-without-metric": "error", "complete-untested": "error",
    "unreadable-heading": "warn", "unclosed-block": "warn", "unknown-type": "warn",
    "unread-link": "warn", "unresolved-link": "warn", "template-flag": "warn", "next-target": "warn",
    "other-file": "warn", "missing-tier": "warn", "orphan-evidence": "warn", "interview-goal": "warn",
    "bad-data-inventory": "warn", "competitor-category": "warn", "problem-elements": "warn",
    "landscape-quota": "warn", "unsupported-claim": "warn", "expected-field": "warn",
    "expected-link": "warn", "table-stakes-p0": "warn", "scope-bloat": "warn",
    "feature-coverage": "warn", "core-journey-kpi": "warn", "mega-journey": "warn",
    "one-way-door": "warn", "evidence-turned": "warn", "unsigned-rejection": "warn", "decision-serves-nothing": "warn",
    "unsigned-complete": "warn", "closed-untested": "warn", "unsigned-start": "warn", "early-start": "warn",
    "open-fault": "warn", "failing-test": "warn", "complete-open-boxes": "warn", "undated-result": "warn",
    "dependency-loop": "warn", "rests-on-retired": "warn", "no-target-link": "warn",
    "conflict": "warn", "still-active": "warn", "contested": "warn", "kill-threshold-hit": "warn",
    "choice-scored": "info", "awaiting-review": "info",
}

# What `orient` shows about the health of the graph; the rest waits for `check`.
OPEN_THREADS = (
    "over-claimed", "kill-threshold-hit", "contested", "orphan-evidence", "unsupported-claim", "landscape-quota",
    "unresolved-link", "template-flag", "conflict", "orphan-feature", "unsigned-acceptance",
    "builder-assumes", "one-way-door", "evidence-turned", "scope-bloat", "epic-without-specs", "test-verifies-nothing",
    "reading-without-metric", "unreadable-heading", "unclosed-block", "unknown-type", "unread-link",
    "still-active", "decision-serves-nothing", "open-fault", "failing-test", "complete-untested", "closed-untested",
    "early-start", "unsigned-start",
    "dependency-loop", "rests-on-retired")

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
    """The allowed value a field starts with ("P0 (must ship)" or "`P0`" is P0), or None. A curly
    apostrophe reads like a plain one."""
    norm = lambda v: re.sub(r"[\s_-]+", " ", re.sub(r"[`*]", "", v).replace("’", "'").strip().lower())
    text = norm(raw)
    for value in sorted(allowed, key=len, reverse=True):
        if re.match(re.escape(norm(value)) + r"(?![a-z0-9])", text):
            return value
    return None


LINK_KEYS = ("relationships", "related_ids", "links")  # fields that hold links, not a value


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
    new_form: bool = False  # its Type is written `- **Type:** X`
    prose: List[str] = field(default_factory=list)  # the body without its links, for `delta`
    rests_on: List[str] = field(default_factory=list)  # IDs its own RESTS_ON_LINKS name

    @property
    def prefix(self) -> str:
        return self.id.rsplit("-", 1)[0].split("-")[0]

    @property
    def type(self) -> str:
        """A registered type, or the first word of whatever v1 wrote there. A longer v1 name
        that only starts like a new type ("Value Hypothesis") is kept whole, so it never matches."""
        raw = re.sub(r"[`*]", "", self.fields.get("type", ""))
        full = re.split(r"[(,;|:./–—]|\s-\s", raw)[0].strip().lower()
        full = TYPE_ALIASES.get(full, full)
        first = full.split()[0] if full else ""
        return full if first in TYPES and first not in EXPLORE_TYPES else first

    @property
    def spec(self) -> Optional[TypeSpec]:
        """The type this record is held to: written in this protocol's form, registered, and under
        its own prefix. (A v1 rule with `**Type**: Business Rule` is not a Rule.)"""
        found = TYPES.get(self.type) if self.new_form else None
        return found if found and found.prefix == self.prefix else None

    @property
    def kind(self) -> str:
        return self.spec.kind if self.spec else ""

    @property
    def is_target(self) -> bool:
        """A Rule that says who the product is for."""
        return self.value("kind") == "Target"

    @property
    def is_evidence(self) -> bool:
        """Whether it can hold a claim up: an evidence record, or an older CFD record that does not
        say it is anything else. Tier 5 is speculation and never counts."""
        named = TYPES.get(self.type)
        return self.prefix == "CFD" and self.tier != 5 and (not named or named.kind == "evidence")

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
        known = pick(raw, set(STATUSES) | INACTIVE_STATUSES)
        return (known or (raw.split() or [""])[0].strip("`*.,;:|")).lower()

    @property
    def active(self) -> bool:
        return self.status not in INACTIVE_STATUSES

    @property
    def confidence(self) -> Optional[int]:
        m = CONFIDENCE_RE.search(self.fields.get("confidence", ""))
        return int(m.group(1)) if m else None

    @property
    def tier(self) -> Optional[int]:
        m = TIER_RE.match(self.fields.get("evidence_tier", ""))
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
        return sum(bool(NUMBERED_RE.match(line)) for line in self.lines_under(name))

    def lines_under(self, name: str, outside: bool = False) -> List[str]:
        """The lines of the sub-section of that name, or with `outside` all the others. No headings."""
        out: List[str] = []
        inside = 0  # heading level of that section, 0 outside it
        for line in self.body.splitlines():
            head = HEADING_RE.match(line)
            if head and (not inside or len(head.group(1)) <= inside):
                inside = len(head.group(1)) if heading_is(head.group(2), name) else 0
            elif not head and bool(inside) != outside:
                out.append(line)
        return out

    def dates(self, today: date, keys: Tuple[str, ...] = ("date", "captured", "updated", "verified", "source",
                                                          "decided_by")) -> List[date]:
        """Dates the record carries for itself, or those in the named fields, leaving out future ones."""
        out = []
        for key in keys:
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


class Limit(NamedTuple):
    """What a claim has earned, or the evidence behind a choice or design (see weigh)."""
    most: int                          # 1 to 5 for a claim, 0 to 5 for a choice: 0 is nothing behind it
    why: str
    counted: List[Tuple[Record, int]]  # the support that counts, and the confidence each brings
    ignored: List[str]                 # linked as support, but it does not count


@dataclass
class Graph:
    root: Path
    owners: Dict[str, str] = field(default_factory=dict)  # prefix -> file, from the domain profile
    records: Dict[str, Record] = field(default_factory=dict)
    duplicates: List[Tuple[str, str, int]] = field(default_factory=list)
    edges: List[Edge] = field(default_factory=list)
    unknown_predicates: List[Tuple[str, str]] = field(default_factory=list)  # (ID, predicate)
    unread_links: List[Tuple[str, str]] = field(default_factory=list)        # (ID, the IDs left out)
    odd_headings: List[Tuple[str, str]] = field(default_factory=list)        # (ID it seems to name, file:line)
    unclosed: List[Tuple[str, int, str]] = field(default_factory=list)       # (file, line, what)
    files: List[str] = field(default_factory=list)
    uninitialized_with_records: List[str] = field(default_factory=list)
    mentioned_ids: Set[str] = field(default_factory=set)
    start: str = ""                                         # what PRD.md says after `Starts At`
    limits: Optional[Dict[str, Limit]] = None               # filled by weigh
    touching: Optional[Dict[str, List[Edge]]] = None        # edges by record, filled by edges_of

    @property
    def prefixes(self) -> Set[str]:
        return set(HOMES) | set(self.owners)

    def edges_of(self, rid: str) -> List[Edge]:
        if self.touching is None:
            self.touching = {}
            for e in self.edges:
                for end in {e.source, e.target}:
                    self.touching.setdefault(end, []).append(e)
        return self.touching.get(rid, [])

    def outbound(self, rid: str, typed_only: bool = False) -> List[Edge]:
        return [e for e in self.edges_of(rid) if e.source == rid and (e.typed or not typed_only)]

    def inbound(self, rid: str, typed_only: bool = False) -> List[Edge]:
        edges = self.edges_of(rid)
        out = [e for e in edges if e.target == rid and (e.typed or not typed_only)]
        out += [Edge(e.target, e.predicate, e.source, e.authored_in, e.authored_form, e.typed)
                for e in edges if e.source == rid and e.predicate in SYMMETRIC]
        return out

    def of_type(self, *names: str) -> List[Record]:
        """Active records held to one of these types, in ID order."""
        return sorted((r for r in self.records.values()
                       if r.active and r.spec and r.spec.name.lower() in names), key=lambda r: r.id)

    def linked(self, rid: str, predicates: Tuple[str, ...] = (), prefixes: Tuple[str, ...] = (),
               active: bool = False) -> List[str]:
        """IDs this record points at through one of these typed predicates, each once.
        `supported-by` reads the inbound `supports`. With no predicate, any typed link in either
        direction counts. `active` leaves out records that are missing or no longer in force."""
        out: Dict[str, None] = {}
        for e in self.edges_of(rid):
            if not e.typed or e.source == e.target:
                continue
            if e.source == rid:
                hit, other = not predicates or e.predicate in predicates, e.target
            else:
                hit, other = not predicates or (e.predicate == "supports"
                                                and "supported-by" in predicates), e.source
            if not hit or (active and not (other in self.records and self.records[other].active)):
                continue
            prefix = other.split("-")[0]
            if not prefixes or prefix in prefixes or (prefixes == ("SPEC",) and prefix not in NOT_A_SPEC):
                out[other] = None
        return list(out)


# ----------------------------------------------------------------------------- parsing


def find_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "SoT").is_dir() or (candidate / "PRD.md").is_file():
            return candidate
    return cur


def profile_text(root: Path) -> str:
    path = root / ".claude" / "domain-profile.yaml"
    return path.read_text(encoding="utf-8-sig", errors="replace") if path.is_file() else ""


def prefix_owners(root: Path) -> Dict[str, str]:
    """Which file owns each prefix, from `id_prefixes:` in the domain profile. Reads the inline
    form (`CFD: { file: "SoT/x.md" }`) and the indented one, quoted or not, without PyYAML."""
    owners: Dict[str, str] = {}
    prefix, inside = "", False
    for line in profile_text(root).splitlines():
        if re.match(r"[^\s#]", line):
            inside = line.startswith("id_prefixes:")
        entry = re.match(r"\s+[\"']?([A-Z][A-Z0-9]*)[\"']?\s*:(.*)$", line)
        if entry:
            prefix, line = entry.group(1), entry.group(2)
        if inside and prefix:
            for key, value in re.findall(r"([\w-]+)[\"']?\s*:\s*(\"[^\"]*\"|'[^']*'|[^,}#]+)", line):
                if key == "file" and value.strip("\"' "):
                    owners[prefix] = re.sub(r"^\./", "", value.strip("\"' "))
    return owners


def epic_folders(owners: Dict[str, str]) -> Set[str]:
    return {folder + tail for folder in ("epics", owners.get("EPIC", "epics").rstrip("/"))
            for tail in ("", "/archive")}


def is_graph_path(rel: str, owners: Dict[str, str]) -> bool:
    """The files that hold records, by path from the project root. Folders deeper down
    (examples, templates, another project's SoT) are not part of this graph."""
    folder, _, name = rel.rpartition("/")
    if not name.endswith(".md") or name in {"SoT.README.md", "SoT.UNIQUE_ID_SYSTEM.md"}:
        return False
    if folder in epic_folders(owners):
        return name.startswith("EPIC-")
    return folder in ("SoT", "product/SoT") or rel in ("PRD.md", "README.md") or rel in owners.values()


def reading_order(rel: str, owners: Dict[str, str]) -> Tuple[int, str]:
    """The first definition of an ID wins, so epic files come before the PRD that lists them."""
    folder = rel.rpartition("/")[0]
    if folder in epic_folders(owners):
        return 0, rel
    return {"SoT": 1, "product/SoT": 2}.get(folder, 4 if rel == "README.md" else 3), rel


def graph_files(root: Path, owners: Dict[str, str]) -> List[str]:
    inside = {rel for rel in owners.values() if not Path(rel).is_absolute() and ".." not in Path(rel).parts}
    folders = {"", "SoT", "product/SoT"} | {f for f in epic_folders(owners) if ".." not in f and f[:1] != "/"}
    rels = {p.relative_to(root).as_posix() for folder in folders for p in (root / folder).glob("*.md")}
    return sorted((r for r in rels | inside if is_graph_path(r, owners) and (root / r).is_file()),
                  key=lambda r: reading_order(r, owners))


def readable_lines(graph: Graph, rel: str, text: str, only: Optional[str] = None) -> List[Tuple[int, str]]:
    """The lines of a file that can hold records, with their numbers. Template sections and fenced
    code count for nothing; frontmatter and HTML comments only count as mentions of an ID.
    A fence closes, as in Markdown, on the same character at least as many times."""
    out: List[Tuple[int, str]] = []
    lines = text.splitlines()
    front = FRONTMATTER_RE.match(text)
    front_ends = front.group(0).rstrip("\n").count("\n") + 1 if front else 0
    fence, hidden_by, since = "", "", 0  # hidden_by: the template section or comment being skipped
    for n, line in enumerate(lines, start=1):
        stripped = line.strip()
        opener = FENCE_RE.match(line)
        if n <= front_ends:
            mention(graph, line, only)
        elif fence:
            if len(stripped) >= len(fence) and not stripped.strip(fence[0]):
                fence = ""
        elif opener and hidden_by != "comment":
            fence, since = opener.group(1), since if hidden_by else n
        elif stripped.startswith(TEMPLATE_OPEN):
            hidden_by, since = "template section", n
        elif hidden_by == "template section" or stripped.startswith(TEMPLATE_CLOSE):
            if stripped.startswith(TEMPLATE_CLOSE):
                hidden_by = ""
        elif hidden_by == "comment" or stripped.startswith("<!--"):
            hidden_by, since = "" if "-->" in line else "comment", since if hidden_by else n
            mention(graph, line, only)
        else:
            out.append((n, line))
    if (fence or hidden_by) and (not only or f"{only}-" in "\n".join(lines[since:])):
        graph.unclosed.append((rel, since, "code fence" if fence else hidden_by))
        mention(graph, "\n".join(lines[since:]), only)  # so `next-id` does not hand them out again
    return unwrap_fields(out)


def unwrap_fields(lines: List[Tuple[int, str]]) -> List[Tuple[int, str]]:
    """Join the wrapped lines of a `- **Field:** value` onto its first one, as Markdown shows them."""
    out: List[Tuple[int, str]] = []
    open_at = -1  # the last line of the field being read, or -1 outside one
    for n, line in lines:
        if n - 1 == open_at and not (NEW_BLOCK_RE.match(line) or FIELD_RE.match(line)
                                     or EDGE_RE.match(line.lstrip(" \t`*"))):  # a link keeps its line
            out[-1] = (out[-1][0], f"{out[-1][1].rstrip()} {line.strip()}")
            open_at = n
        else:
            out.append((n, line))
            open_at = n if BULLET_FIELD_RE.match(line) else -1
    return out


def mention(graph: Graph, text: str, only: Optional[str] = None) -> None:
    graph.mentioned_ids.update(i for i in ID_RE.findall(text) if not only or i.split("-")[0] == only)


def normalize_key(raw: str, prefix: str) -> str:
    """A field's name as a key. `Tier` is short for Evidence Tier only where evidence lives (CFD)."""
    key = raw.strip().lower().replace("'", "").replace("’", "")
    key = re.sub(r"[^a-z0-9]+", "_", key).strip("_")
    if key == "tier" and prefix == "CFD":
        return "evidence_tier"
    return "what_is_impossible" if key == "whats_impossible" else key


def read_field(rec: Record, line: str, plain: "re.Pattern[str]") -> None:
    """Keep the first value of each field. `plain` is the unbolded form this record may use."""
    m = FIELD_RE.match(line) or plain.match(line)
    key = normalize_key(m.group(1), rec.prefix) if m else ""
    if key and key not in rec.fields and key not in LINK_KEYS:
        value = re.sub(r"<!--.*?-->", "", m.group(2)).strip()  # a comment is not an answer
        rec.fields[key] = value.strip("` ") if rec.level == 1 else value
        rec.new_form = rec.new_form or bool(TYPE_LINE_RE.match(line))


def record_heading(line: str, known: Set[str], inside: Optional[Record]) -> Optional[Tuple[int, str, str]]:
    """(level, ID, title) when a heading defines a record: a known prefix and one ID. Inside a `##`
    record, a `###` heading needs a separator, so "### CFD-004 said" stays a sub-heading."""
    m = RECORD_HEADING_RE.match(line)
    if not m or m.group(2).split("-")[0] not in known:
        return None
    level, rid, sep, title = len(m.group(1)), m.group(2), m.group(3), m.group(4)
    if (sep not in ("|", ":") and MORE_IDS_RE.match(title)) or (inside and level > inside.level and not sep):
        return None
    return level, rid, title


def note_odd_heading(graph: Graph, rel: str, n: int, text: str, known: Set[str]) -> None:
    """Remember a heading that seems to name a record but was not read as one. `check` reports it
    unless that ID is a record elsewhere. An unknown prefix counts only as `ABC-001:` or `ABC-001 |`,
    so "ISO-8601 dates" and "Q3-2026: goals" stay plain headings, as does "Test-1 results"."""
    m = ODD_ID_RE.match(text)
    if not m:
        return
    prefix, digits, separator = m.groups()
    if (prefix.isupper() or separator) and (prefix.upper().split("-")[0] in known
                                            or (separator and digits.startswith("0"))):
        rid = f"{prefix.upper()}-{digits}"
        graph.odd_headings.append((rid, f"{rel}:{n}"))
        graph.mentioned_ids.add(rid)


def add_file(graph: Graph, rel: str, text: str) -> None:
    """Parse one file into the graph. README.md is a front page, so only its KPI records count."""
    if rel == "README.md":
        before = len(graph.records)
        parse_text(graph, rel, text, only="KPI")
        if len(graph.records) > before:
            graph.files.append(rel)
        return
    graph.files.append(rel)
    if rel == "PRD.md":
        graph.start = start_line(text)
    folder, _, name = rel.rpartition("/")
    if folder not in epic_folders(graph.owners):
        parse_text(graph, rel, text)
    elif not parse_epic(graph, rel, text):
        parse_text(graph, rel, text)
        note_odd_heading(graph, rel, 1, "-".join(name.split("-")[:2]).replace(".md", ""), {"EPIC"})


def start_line(text: str) -> str:
    """What PRD.md says after `**Starts At**:`, with the lines it wraps onto. Not from a comment or an example."""
    said: List[str] = []
    for _, line in readable_lines(Graph(root=Path()), "PRD.md", text):
        found = STARTS_AT_RE.match(line)
        if found and not said:
            said = [found.group(1)]
        elif said and (not line.strip(" >") or "**" in line or HEADING_RE.match(line)):
            break
        elif said:
            said.append(line.strip(" >"))
    return " ".join(said)


def parse_epic(graph: Graph, rel: str, text: str) -> bool:
    """Read an epic file as one record. False when no `# EPIC-NN` heading names it.

    Fields come from `- **State:** x`, `**State**: x`, `> **State**: `x`` and `State: x`."""
    lines = readable_lines(graph, rel, text)
    start = next((i for i, (_, line) in enumerate(lines) if EPIC_HEADING_RE.match(line)), None)
    if start is None:
        graph.unclosed = [u for u in graph.unclosed if u[0] != rel]  # parse_text reads it again
        return False
    m = EPIC_HEADING_RE.match(lines[start][1])
    rec = Record(id=m.group(1), title=m.group(2).strip(), file=rel, line=lines[start][0], level=1)
    mention(graph, "\n".join(line for _, line in lines[:start]))
    for _, line in lines[start + 1:]:
        head = HEADING_RE.match(line)
        if head:
            rec.sections.append(head.group(2))
        else:
            read_field(rec, re.sub(r"^\s*>\s?", "", line), EPIC_PLAIN_FIELD_RE)
    rec.body = "\n".join(line for _, line in lines[start + 1:]).strip()
    if rec.id in graph.records:
        graph.duplicates.append((rec.id, rel, rec.line))
    else:
        finalize(graph, rec)
    return True


def parse_text(graph: Graph, rel: str, text: str, only: Optional[str] = None) -> None:
    """Read every `## ID | Title` record in a file, or just those with the prefix `only`."""
    known = {only} if only else graph.prefixes
    current: Optional[Record] = None
    body: List[str] = []
    found_any = False

    def close() -> None:
        nonlocal current, body
        if current is not None:
            current.body = "\n".join(body).strip()
            finalize(graph, current)
        current, body = None, []

    for n, line in readable_lines(graph, rel, text, only):
        head = HEADING_RE.match(line)
        rec = record_heading(line, known, current) if head else None
        if head and not rec and (not only or only in line):
            note_odd_heading(graph, rel, n, head.group(2), known)
        if rec and graph.records.get(rec[1]) and graph.records[rec[1]].level == 1:
            rec = None  # the epic's own file is the record; a heading elsewhere mentions it
            close()
        if rec:
            close()
            found_any = True
            level, rid, title = rec
            if rid in graph.records:  # keep the first definition, report the duplicate
                graph.duplicates.append((rid, rel, n))
            else:
                current = Record(id=rid, title=title, file=rel, line=n, level=level)
            continue
        if head and current is not None and len(head.group(1)) <= current.level:
            close()
        if current is None:
            mention(graph, line, only)
            continue
        body.append(line)
        if head:
            current.sections.append(head.group(2))
        else:
            read_field(current, line, PLAIN_CONFIDENCE_RE)
    close()
    if found_any and not only and re.search(r"(?m)^template_state:\s*[\"']?uninitialized", text):
        graph.uninitialized_with_records.append(rel)


def finalize(graph: Graph, rec: Record) -> None:
    """Store a record and read its links. A typed link is written in backticks, under Relationships,
    or as a bullet that opens with a known predicate. An arrow anywhere else is prose."""
    graph.records[rec.id] = rec
    linked: Set[str] = {rec.id}
    in_links = False
    for line in WRAPPED_LIST_RE.sub(r"\1 ", rec.body).splitlines():
        head, named = HEADING_RE.match(line), FIELD_RE.match(line)
        if head:
            in_links = heading_is(head.group(2), "relationships")
        links_here = in_links or bool(named and normalize_key(named.group(1), rec.prefix) in LINK_KEYS)
        on_line: Set[str] = set()
        for m in EDGE_RE.finditer(line):
            authored, before = m.group(1).lower(), line[:m.start()]
            known = authored in PREDICATES or authored in INVERSES or ":" in authored
            quoted, opens = before.count("`") % 2 == 1, not before.strip(" \t-*")
            spans = quoted and before.rstrip().endswith("`")  # it opens a code span
            if not (links_here or spans or (known and (quoted or opens))):
                continue
            if not known:
                if not (rec.spec or (in_links and spans)):
                    continue  # an older record; its own notation is not a mistake
                graph.unknown_predicates.append((rec.id, authored))
            predicate = INVERSES.get(authored, authored)
            for target in dict.fromkeys(ID_RE.findall(m.group(2))):
                src, tgt = (target, rec.id) if authored in INVERSES else (rec.id, target)
                graph.edges.append(Edge(src, predicate, tgt, rec.id, authored, True))
                if authored in RESTS_ON_LINKS and target not in rec.rests_on:
                    rec.rests_on.append(target)
                on_line.add(target)
        if in_links and rec.spec and not head:
            left_out = [i for i in dict.fromkeys(ID_RE.findall(line))
                        if i not in on_line and i != rec.id and i.split("-")[0] in graph.prefixes]
            if left_out:
                graph.unread_links.append((rec.id, ", ".join(left_out)))
        if not on_line and not (head and in_links):
            rec.prose.append(line)
        linked |= on_line
    for target in dict.fromkeys(ID_RE.findall(rec.body)):
        graph.mentioned_ids.add(target)
        if target not in linked:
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
    graph = Graph(root=root, owners=prefix_owners(root))
    for rel in graph_files(root, graph.owners):
        add_file(graph, rel, (root / rel).read_text(encoding="utf-8-sig", errors="replace"))
    return dedupe_edges(graph)


class BadUsage(Exception):
    """The command cannot give an answer: exit code 2."""


def git(root: Path, *args: str, what: str = "") -> str:
    """Read from the local repository only: never fetch what a partial clone left out."""
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                             env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
    except FileNotFoundError:
        raise BadUsage("git is not installed; compare with a folder instead (--against)")
    if out.returncode:
        why = out.stderr.decode("utf-8", "replace").strip()
        raise BadUsage(f"cannot read {what or args[-1]!r} from git in {root}: {why}")
    return out.stdout.decode("utf-8-sig", "replace").replace("\r\n", "\n")


def load_graph_at_ref(root: Path, ref: str) -> Graph:
    graph = Graph(root=root, owners=prefix_owners(root))
    if ref == "HEAD" and not git(root, "rev-list", "-n", "1", "--all", what=ref).strip():
        return graph  # no commit yet, so everything is new
    listing = git(root, "ls-tree", "-r", "-z", "--name-only", "--", ref).split("\0")
    for rel in sorted((r for r in listing if is_graph_path(r, graph.owners)),
                      key=lambda r: reading_order(r, graph.owners)):
        add_file(graph, rel, git(root, "show", f"{ref}:./{rel}"))
    return dedupe_edges(graph)


# ----------------------------------------------------------------------------- reasoning


def evidence_ladder(counted: List[Tuple[Record, int]]) -> Tuple[int, str]:
    """What these records, at the confidence each brings, would earn a claim, and why.

    DRAFT rule for Matt to tune (graph-protocol.md, section 5):
      1/5  zero or one supporting record (an assumption or a single data point)
      2/5  two or more supporting records
      3/5  three or more supporting records at 3/5 or better
      4/5  five or more at 3/5 or better, and two of them show money or a workaround (tier 1-2)
      5/5  the above plus at least one supporting record at 5/5 (production behavior)
    """
    strong = [r for r, brings in counted if brings >= 3]
    paid = [r for r in strong if r.is_evidence and r.tier is not None and r.tier <= 2]
    if len(strong) >= 5 and len(paid) >= 2:
        if any(brings == 5 for _, brings in counted):
            return 5, f"{len(strong)} strong records incl. production evidence"
        return 4, f"{len(strong)} strong records, {len(paid)} show money or a workaround"
    if len(strong) >= 3:
        return 3, f"{len(strong)} supporting records at 3/5 or better"
    if len(counted) >= 2:
        return 2, f"{len(counted)} supporting records, {len(strong)} at 3/5 or better"
    return 1, f"{len(counted)} supporting record(s)"


def stances(graph: Graph, claim: str) -> Dict[str, str]:
    """What each linked record says about a claim, `supports` or `contradicts`. Its first link wins."""
    out: Dict[str, str] = {}
    for e in graph.inbound(claim, typed_only=True):
        if e.predicate in ("supports", "contradicts") and e.source != claim:
            out.setdefault(e.source, e.predicate)
    for e in graph.outbound(claim, typed_only=True):
        if e.predicate == "informed-by" and e.target != claim:
            out.setdefault(e.target, "supports")
    return out


def only_about(graph: Graph, rid: str, design: Record) -> bool:
    """A record from after release that names this design, when the design does not name it back. A complaint
    `informs` the feature that failed; it is no reason to trust that feature more."""
    rec = graph.records.get(rid)
    return bool(rec and rec.type in ("feedback", "reading") and rid not in design.rests_on)


def weigh(graph: Graph) -> Dict[str, Limit]:
    """What each claim has earned, and what stands behind each choice (Rule, Decision) and design
    (Feature, Journey, Metric, Persona). Only active records count, each once.

    DRAFT rules for Matt to tune (graph-protocol.md, sections 4 and 5):
      A claim EARNS what evidence_ladder gives for the records that support it or that it is
      `informed-by`: evidence at the confidence it states, and other claims at no more than they
      have earned themselves. A claim counts only when its own support reaches evidence, and never
      for a claim it rests on itself, so claims cannot vouch for each other.
      A choice or design has no score: somebody made that call, and it can be wrong when its evidence
      was. BEHIND IT stands, through SOURCE_LINKS, the higher of
        (a) the strongest claim, at what it states and has itself earned, reached directly or through
            another choice or design
        (b) what the linked evidence would earn a claim, so one 4/5 interview puts 1/5 there, not 4/5
      and nothing with neither. What users said or a metric read after release is `only_about` a design
      until the design itself names it.
    Limits start at nothing and rise until they settle, so a circle of choices has nothing behind it."""
    if graph.limits is not None:
        return graph.limits
    records = graph.records
    evidence = {r.id for r in records.values() if r.active and r.is_evidence}
    linked: Dict[str, List[str]] = {}   # everything each claim, choice or design rests on
    claims, live = set(), set()         # live: active, so it may lend
    for rid, rec in records.items():
        if rec.kind == "claim":
            linked[rid] = [i for i, says in stances(graph, rid).items() if says == "supports"]
            claims.add(rid)
        elif rec.kind in CHOICES:
            linked[rid] = [i for i in graph.linked(rid, SOURCE_LINKS) if not only_about(graph, i, rec)]
        if rid in linked and rec.active:
            live.add(rid)
    live_claims = claims & live

    def rests_on(claim: str, target: str) -> bool:
        seen, todo = {claim}, [claim]
        while todo:
            for i in linked[todo.pop()]:
                if i == target:
                    return True
                if i in live_claims and i not in seen:
                    seen.add(i)
                    todo.append(i)
        return False

    def may_count(i: str, rid: str) -> bool:
        if rid in claims and i in records and hit_the_line(records[i]):
            return False  # it failed the test agreed in advance, whatever its link says
        if i in records and records[i].type == "competitor" and any(
                x in linked[rid] for x in ID_RE.findall(records[i].fields.get("source", ""))):
            return False  # drawn from an interview that counts already: one source, one voice
        if i in evidence or (i in records and answers_hit(records[rid], records[i])):
            return True
        return i in live if rid not in claims else i in live_claims and not rests_on(i, rid)

    sources = {rid: [i for i in ids if may_count(i, rid)] for rid, ids in linked.items()}
    users: Dict[str, List[str]] = {}
    for rid, ids in sources.items():
        for i in ids:
            users.setdefault(i, []).append(rid)

    limits: Dict[str, Limit] = {}
    lends: Dict[str, Dict[str, int]] = {}  # what each claim, choice or design puts behind a choice
    todo = list(sources)
    while todo:
        rid = todo.pop()
        counted, others = [], {}
        for src in (records[i] for i in sources[rid]):
            stated, known = src.confidence or 0, limits.get(src.id)
            if src.id in evidence or src.status == "superseded":  # only answers_hit lets a replaced one in
                counted.append((src, stated))
            elif rid not in claims:  # another choice passes on what is behind it; a claim nothing supports is a guess
                others[src.id] = 0 if not known else known.most if src.id not in claims else \
                    min(stated, known.most) if known.counted else 0
            elif known and known.counted:
                counted.append((src, min(stated, known.most)))
        most, why = evidence_ladder(counted) if counted or rid in claims else (0, "")
        if rid not in claims:
            most, why = max([most, *others.values()]), ""
        used = {src.id for src, _ in counted} | {i for i, n in others.items() if n}
        new = Limit(most, why, counted, [i for i in linked[rid] if i in records and i not in used])
        lends[rid] = others
        if new != limits.get(rid):
            limits[rid] = new
            todo += users.get(rid, [])

    def trail(rid: str) -> str:
        """The nearest claim or evidence as strong as what is behind this choice, and the choice it came through."""
        seen, queue = {rid}, [(rid, "")]
        for at, through in queue:
            most, counted = limits[at].most, limits[at].counted
            if not most:
                return ""
            strongest = [i for i, n in lends[at].items() if n == most]
            roots = [i for i in strongest if i in claims] or (
                [src.id for src, _ in counted] if counted and evidence_ladder(counted)[0] == most else [])
            if roots:
                return ", ".join(roots) + through
            for i in strongest:
                if i not in seen:
                    seen.add(i)
                    queue.append((i, through or f", through {i}"))
        return ""

    for rid in lends:
        if rid not in claims:
            limits[rid] = limits[rid]._replace(why=trail(rid))
    graph.limits = limits
    return limits


def support_sets(graph: Graph, rid: str) -> Tuple[List[Record], List[Record]]:
    """The records that count for a claim, and the active ones that contradict it."""
    limit = weigh(graph).get(rid)
    against = [graph.records[i] for i, says in stances(graph, rid).items()
               if says == "contradicts" and i in graph.records]
    return ([r for r, _ in limit.counted] if limit else [],
            [r for r in against if (stands(graph, r) if hit_the_line(r) else r.active) and r.tier != 5])


def in_doubt(graph: Graph, rid: str, leave_out: Iterable[str] = ()) -> bool:
    """A claim with as many records against it as strong ones for it, or one that failed the test agreed in
    advance, which more support does not outweigh. `leave_out` asks what it would be without those records."""
    limit = weigh(graph).get(rid)
    against = [r for r in support_sets(graph, rid)[1] if r.id not in leave_out]
    strong = sum(1 for _, brings in limit.counted if brings >= 3) if limit else 0
    return bool(against) and (len(against) >= max(1, strong) or any(map(hit_the_line, against)))


def earned(graph: Graph, rec: Record) -> Optional[Tuple[int, str]]:
    """The most a claim may state and why, or None for a record of another kind."""
    limit = weigh(graph).get(rec.id) if rec.kind == "claim" else None
    if limit is None:
        return None
    return limit.most, limit.why + (f"; not counted: {', '.join(limit.ignored)}" if limit.ignored else "")


def evidence_behind(graph: Graph, rec: Record) -> Optional[Tuple[int, str]]:
    """How strong the evidence behind a choice or design is, 0 to 5, and where it comes from. None for a record
    of another kind."""
    limit = weigh(graph).get(rec.id) if rec.kind in CHOICES else None
    return (limit.most, limit.why) if limit else None


def behind_words(graph: Graph, rec: Record) -> str:
    """The same in words, or nothing for evidence, a claim, an epic, a test or a lesson."""
    found = evidence_behind(graph, rec)
    return "" if not found else f"evidence behind it {found[0]}/5 ({found[1]})" if found[0] else "no evidence behind it"


@dataclass
class Finding:
    severity: str  # error | warn | info
    rule: str
    id: str
    message: str


def check_graph(graph: Graph, scope: Optional[Set[str]] = None) -> List[Finding]:
    out: List[Finding] = []
    records = graph.records
    in_scope = (lambda rid: True) if not scope else (lambda rid: rid in scope)
    # With IDs named, a problem with a file counts only when it can hide or hold one of them.
    lost = sorted(i for i in scope or () if i not in records)
    files = {records[i].file for i in scope or () if i in records}
    file_in_scope = lambda rel: not scope or bool(lost) or rel in files

    def add(rule: str, rid: str, message: str, severity: Optional[str] = None) -> None:
        out.append(Finding(severity or RULES[rule], rule, rid, message))

    for rid in lost:
        add("not-found", rid, "no such record; check the ID, its heading and the file it is in")
    for rid, rel, line in graph.duplicates:
        if in_scope(rid):
            add("duplicate-id", rid, f"defined again at {rel}:{line} (first at "
                f"{records[rid].file}:{records[rid].line})")
    for rid, where in graph.odd_headings:
        if rid not in records and in_scope(rid):
            known = rid.split("-")[0] in graph.prefixes
            add("unreadable-heading", rid, f"{where} names it but no record could be read there; " + (
                "write `## CFD-012 | Title` (`# EPIC-01 | Title` in an epic file): nothing around the ID, "
                "2 to 5 digits" if known else "its prefix is not in .claude/domain-profile.yaml"))
    for rel, line, what in graph.unclosed:
        if file_in_scope(rel):
            add("unclosed-block", rel, f"the {what} opened at line {line} never closes, so everything "
                "after it is ignored")
    for rid, pred in graph.unknown_predicates:
        if in_scope(rid):
            add("unknown-predicate", rid, f"`{pred}` is not in the vocabulary; use a core predicate "
                f"or a namespaced one like `explore:{pred}`")
    for rid, left_out in graph.unread_links:
        if in_scope(rid):
            add("unread-link", rid, f"{left_out} is under Relationships but in no typed link; write "
                "`predicate → ID, ID`, and put comments elsewhere")
    for e in graph.edges:
        if e.typed and in_scope(e.authored_in):
            missing = [i for i in (e.target, e.source) if i not in records]
            if len(missing) == 1:
                add("unresolved-link", e.authored_in, f"`{e.authored_form} → {missing[0]}` points at "
                    "a record that does not exist")
        if e.typed and e.predicate == "supersedes" and (in_scope(e.source) or in_scope(e.target)):
            new, old = records.get(e.source), records.get(e.target)
            if new and old and new.status == "accepted" and old.active:
                add("still-active", old.id, f"{new.id} supersedes it and is accepted; set this one to "
                    "Superseded")
    for rid, rec in records.items():
        # A lesson tells what happened, so it may point at a choice that has since been replaced.
        in_force = rec.active and rec.prefix != "LL"
        gone = [i for i in rec.rests_on if i in records and not records[i].active
                and not answers_hit(rec, records[i])] if in_force else []
        if gone and any(map(in_scope, [rid] + gone)):
            add("rests-on-retired", rid, f"rests on {', '.join(retired_name(graph, i, rec) for i in gone)}; "
                f"{REREAD}{' and rescore it' if rec.kind == 'claim' else ''}")
        # A finished epic may have built something since retired. One still open should stop.
        is_open = rec.type == "epic" and rec.spec and rec.active and rec.status != "complete"
        for does, predicate in (("builds", "implements"), ("waits for", "depends-on")) if is_open else ():
            gone = [i for i in graph.linked(rid, (predicate,)) if i in records and not records[i].active]
            if gone and any(map(in_scope, [rid] + gone)):
                add("rests-on-retired", rid, f"{does} {', '.join(retired_name(graph, i, rec) for i in gone)}; {REREAD}")
    if graph.start and not starts_at(graph) and file_in_scope("PRD.md"):
        add("unsigned-start", "PRD.md", "its **Starts At** line does not count: it needs Decide, Shape, Build or Learn, then "
            "who said so, the date and their words")
    for rel in graph.uninitialized_with_records:
        if file_in_scope(rel):
            add("template-flag", rel, "file holds records but still says template_state: uninitialized, "
                "so the readiness scorer skips it; set it to active")

    for rid, rec in records.items():
        if not in_scope(rid):
            continue
        listed = TYPES.get(rec.type)
        if rec.new_form and rec.prefix in TYPED_PREFIXES and not rec.spec:
            if listed:
                add("wrong-home", rid, f"{listed.name} records use {listed.prefix} IDs and live in "
                    f"{HOMES[listed.prefix]}; this one is filed as {rec.prefix}")
            else:
                add("unknown-type", rid, f"`{rec.fields['type']}` is not a type in the protocol, so its "
                    "type checks did not run")
        home = id_home(graph, rec.prefix) if rec.new_form and graph.owners.get(rec.prefix) else None
        if home and rec.type != "epic" and rec.file != home:
            add("other-file", rid, f"written in {rec.file}, but this project keeps its {rec.prefix} records in {home}; "
                "move it there")
        if rec.spec:
            check_type(graph, rec, add)
            if rec.type in EXPLORE_TYPES:
                check_explore(graph, rec, add)
            check_shape(graph, rec, add)
            check_confidence(graph, rec, add)
            if rec.status == "proposed":
                add("awaiting-review", rid, "proposed; the person has not accepted it yet")
    check_scope(graph, in_scope, add)
    check_delivery(graph, in_scope, add)
    for rid, hit in unanswered_hits(graph).items():
        if in_scope(rid):
            add("kill-threshold-hit", rid, f"{hit} and nobody has decided what happens next; take it to Decide, "
                "where the accepted choice links `informed-by →` this one")
    for rid, how in turned(graph).items():
        if any(map(in_scope, [rid] + ID_RE.findall(how))):  # whoever wrote what turned it should hear of it too
            add("evidence-turned", rid, f"{how}; in Decide, ask the person if it still holds, and put their new dated "
                "answer in **Decided By:**")
    for a, b in open_conflicts(graph):
        if in_scope(a) or in_scope(b):
            add("conflict", a, f"`conflicts-with → {b}` and both are active; ask the person which holds")
    order = {"error": 0, "warn": 1, "info": 2}
    return sorted(out, key=lambda f: (order[f.severity], f.id, f.rule))


def pointing_at(graph: Graph, rid: str, predicate: str) -> List[Record]:
    """The other active records with this typed link to a record."""
    found = (graph.records.get(e.source) for e in graph.inbound(rid, typed_only=True)
             if e.predicate == predicate and e.source != rid)
    return [r for r in found if r and r.active]


def hit_the_line(rec: Record) -> bool:
    """A Reading that says its metric reached the stop agreed in advance."""
    return rec.type == "reading" and rec.value("against_target") == KILL_HIT


def answers_hit(rec: Record, reading: Record) -> bool:
    """A choice keeps its link to the Reading that asked for it, also once a later one replaced that."""
    return rec.kind == "decision" and reading.status == "superseded" and hit_the_line(reading)


def repeated(graph: Graph, rec: Record) -> bool:
    """A Reading replaced by one that hit the line too, which asks the same question. A rejected one asks nothing."""
    newer = [graph.records.get(e.source) for e in graph.inbound(rec.id, typed_only=True) if e.predicate == "supersedes"]
    return any(n and n is not rec and n.status != "rejected" and hit_the_line(n)
               and n.id not in graph.linked(rec.id, ("supersedes",)) for n in newer)


def stands(graph: Graph, rec: Record) -> bool:
    """Whether a Reading at its Kill Threshold still counts. A later Reading does not clear it."""
    dropped = rec.status == "rejected" and bool(rec.fields.get("decided_by"))  # a miscount, in the person's words
    return hit_the_line(rec) and not dropped and not repeated(graph, rec)


def came_after(choice: Record, reading: Record) -> bool:
    """Whether the person can have known this Reading when they chose. With no dates, take their word."""
    said, read = signed_on(choice), reading.dates(date.max, ("source",))
    return not said or not read or said >= max(read).isoformat()  # its first date may be when the count began


def unanswered_hits(graph: Graph) -> Dict[str, str]:
    """Readings at their Kill Threshold that nobody has decided on, and what to say about each.

    Only an accepted Rule or Decision that names the Reading answers it. A proposal does not, nor does a
    link written on the Reading, or an agent could clear the warning alone. A later Reading does not
    either, unless it hit the line too and so asks the same question. A miscount is Rejected. A choice made before
    the Reading cannot have answered it, and one that a later accepted choice replaced still did."""
    out: Dict[str, str] = {}
    readings = [r for r in graph.records.values() if r.spec and stands(graph, r)]
    made = lambda c: c.status == "accepted" or (c.status == "superseded" and c.fields.get("decided_by") and any(
        n.kind == "decision" and n.status == "accepted" for n in pointing_at(graph, c.id, "supersedes")))
    choices = [r for r in graph.records.values() if r.kind == "decision" and (r.active or made(r))]
    for r in sorted(readings, key=lambda r: r.id):
        newer = pointing_at(graph, r.id, "supersedes")
        answers = [c for c in choices if r.id in c.rests_on]
        if any(made(c) and came_after(c, r) for c in answers):
            continue
        lines = {i: graph.records[i].fields.get("kill_threshold", "") if i in graph.records else ""
                 for i in graph.linked(r.id, ("monitors",), ("KPI",))}
        named = ", ".join(f"{i} ({line})" if line else i for i, line in lines.items())
        out[r.id] = "hit the Kill Threshold" + (f" of {named}" if named else "")
        out[r.id] += "" if r.status != "rejected" else ", it is Rejected with no **Decided By:** to say it is a miscount"
        out[r.id] += "".join(f", {n.id} only replaced it" for n in newer)
        out[r.id] += "".join(f", {c.id} {'was decided before it' if made(c) else 'is only proposed'}" for c in answers)
    return out


def retired_name(graph: Graph, rid: str, reader: Record) -> str:
    """A retired record as a message names it: ID, status, and any active record that replaced it."""
    new = [r.id for r in pointing_at(graph, rid, "supersedes") if r is not reader]
    return f"{rid} ({graph.records[rid].status}{', see ' if new else ''}{', '.join(new)})"


def reasons(graph: Graph, rid: str, predicates: Tuple[str, ...], prefixes: Tuple[str, ...],
            active: bool = False) -> List[str]:
    """What a feature exists for: `linked`, less what only says who it is for. That is any rule it is
    `designed-for`, and the Target rule whatever the link."""
    why = graph.linked(rid, tuple(p for p in predicates if p != "designed-for"), prefixes, active)
    why += graph.linked(rid, ("designed-for",), tuple(p for p in prefixes if p != "BR"), active)
    return [i for i in dict.fromkeys(why) if i not in graph.records or not (
        graph.records[i].is_target or only_about(graph, i, graph.records[rid]))]


def needed_by(graph: Graph, rec: Record) -> List[Record]:
    """The active features that `requires` this one, which gives it a reason to exist."""
    return [r for r in pointing_at(graph, rec.id, "requires") if r.prefix == "FEA"]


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
    if "confidence" in spec.required and rec.fields.get("confidence") and rec.confidence is None:
        add("invalid-value", rid, "**Confidence:** needs a score from 1/5 to 5/5, then its basis")
    if spec.next_target and rec.confidence is not None and rec.confidence < 5 \
            and not rec.fields.get("next_target"):
        add("next-target", rid, "confidence is below 5/5 but no **Next Target:** says what "
            "evidence would raise it")
    # A field with allowed values must be a field: a `### Result` section would go unread.
    missing = [label(k) for k in spec.expected
               if not (rec.fields.get(k) if k in spec.values else rec.has(k))]
    if missing:
        add("expected-field", rid, f"{spec.name} records usually have: " + ", ".join(missing))
    if rec.active:
        for link in spec.links:  # a finished epic may have built something since retired
            only, values = link.when
            if only and rec.value(only) not in values:
                continue
            # The metric is the other feature's to carry only when that one is at least as urgent.
            if link.unless_needed and any(not only or (o.value(only) or "P9") <= rec.value(only)
                                          for o in needed_by(graph, rec)):
                continue
            reach = reasons if link.rule == "orphan-feature" else Graph.linked
            if not reach(graph, rid, link.predicates, link.targets, active=rec.status != "complete"):
                gone = reach(graph, rid, link.predicates, link.targets)
                if any(i in graph.records and answers_hit(rec, graph.records[i]) for i in gone):
                    continue
                add(link.rule, rid, link.message
                    + (f" (missing or no longer active: {', '.join(gone)})" if gone else ""))
    if spec.kind == "evidence":
        if rec.tier is None:
            add("missing-tier", rid, "evidence record has no **Evidence Tier:** from 1 to 5")
        elif rec.tier == 5 and rec.status == "accepted":
            add("speculation", rid, "tier 5 is speculation; it cannot be accepted as evidence")
        if rec.active and not graph.linked(rid):
            add("orphan-evidence", rid, "links to nothing; say which claim it supports or contradicts")
    if (spec.kind == "decision" or rec.type == "epic") and not rec.fields.get("decided_by"):
        if rec.status == "accepted":
            add("unsigned-acceptance", rid, "accepted with no **Decided By:** (role, date, and their words)")
        elif rec.status == "rejected":
            add("unsigned-rejection", rid, "rejected with no **Decided By:** (role, date, and their words); "
                "without the reason, someone will propose it again")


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
        note = rec.fields.get("coverage_note", "")
        noted = bool(re.search(r"\w", note))
        if short:
            add("landscape-quota", rid, "below the discovery minimum: " + ", ".join(short)
                + (f". Coverage Note: {note}" if noted else
                   " (or say why fewer exist in a **Coverage Note:** field)"), "info" if noted else None)


def check_shape(graph: Graph, rec: Record, add) -> None:
    rid = rec.id
    if rec.type == "value" and rec.status == "accepted" and rec.value("desire_tier") == "5":
        add("builder-assumes", rid, "Desire Tier 5 means the builder assumes people want it; find "
            "someone who does before accepting it")
    if rec.type == "journey" and rec.active:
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
    """A claim states no more than it earned. A choice or design states nothing: the script shows what is behind it."""
    if not rec.active:
        return
    rid, conf = rec.id, rec.confidence
    if rec.kind == "claim":
        (most, why), limit = earned(graph, rec), weigh(graph)[rid]
        contradicting = support_sets(graph, rid)[1]
        if not limit.counted:
            add("unsupported-claim", rid, "no evidence supports this claim yet"
                + (f" (not counted: {', '.join(limit.ignored)})" if limit.ignored else ""))
        if conf is not None and conf > most:
            add("over-claimed", rid, f"states {conf}/5 but its linked evidence earns {most}/5 ({why})")
        if contradicting:
            hits = [r.id for r in contradicting if hit_the_line(r)]  # agreed in advance, so not one vote of many
            add("contested", rid, f"{len(contradicting)} record(s) contradict it "
                f"({', '.join(r.id for r in contradicting)}) vs {len(limit.counted)} supporting"
                + (f"; {', '.join(hits)} hit the Kill Threshold, and more support does not outweigh that" if hits else ""),
                "warn" if in_doubt(graph, rid) else "info")
    elif rec.kind in CHOICES:
        if rec.fields.get("confidence"):
            add("choice-scored", rid, "has a **Confidence:** line, which only evidence and claims carry; take it out. The "
                f"script shows this instead: {behind_words(graph, rec)}")
        if rec.value("reversibility") == "One-way" and evidence_behind(graph, rec)[0] <= 2:
            add("one-way-door", rid, f"cannot be undone, with {behind_words(graph, rec)}; get stronger evidence "
                "or make it reversible first")


def on_their_word(text: str) -> bool:
    """Whether a line holds a person's dated words, as in `Founder, 2026-12-24: "It is for Friday's pitch."`
    An assistant is nobody's yes."""
    if AI_SPEAKER_RE.search(re.sub(r'"[^"]*"|“[^”]*”', "", text)):
        return False
    return bool(ISO_DATE_RE.search(text) and re.search(r'["“][^"“”]*\w[^"“”]*["”]', text))


def starts_at(graph: Graph) -> Optional[Tuple[str, str]]:
    """The verb this project started at, when a person said it was live before its records were, and the whole
    line. `> **Starts At**: Build. Founder, 2026-12-24: "Live since 2024."` in PRD.md. None without their word."""
    verb = next((v for v in PATH if re.match(rf"\W*{v}\b", graph.start, re.I)), "")
    return (verb, graph.start) if verb and on_their_word(graph.start) else None


def signed_on(choice: Record) -> str:
    """The last day in Decided By, or nothing. A date inside their words is not the day they said them."""
    return max(ISO_DATE_RE.findall(re.sub(r'"[^"]*"|“[^”]*”', "", choice.fields.get("decided_by", ""))), default="")


def turned(graph: Graph) -> Dict[str, str]:
    """Accepted rules and decisions resting on a claim that was put in doubt after the person chose, and how.

    A choice is made from evidence, so it can be wrong because the evidence was. It may also still be
    right, so the person is asked: new dated words in Decided By settle it, and so does a new choice."""
    out: Dict[str, str] = {}
    for rec in graph.records.values():
        chosen = signed_on(rec) if rec.kind == "decision" and rec.status == "accepted" else ""
        if not chosen:
            continue
        said = []
        for i in graph.linked(rec.id, SOURCE_LINKS, active=True):
            if graph.records[i].kind != "claim" or not in_doubt(graph, i):
                continue
            told = lambda r: max(r.dates(date.max, ("source",)), default=date.min).isoformat()
            since = [r.id for r in support_sets(graph, i)[1] if told(r) > chosen]
            if since:
                said.append(f"{', '.join(since)} {'have' if since[1:] else 'has'} put {i} in doubt since")
        if said:
            out[rec.id] = f"decided {chosen}, and {' and '.join(said)}"
    return out


def check_scope(graph: Graph, in_scope, add) -> None:
    targets = [r.id for r in graph.of_type("rule") if r.is_target]
    for rec in graph.of_type(*SHAPE_TYPES) if targets else []:
        # A link to a retired Target rule is rests-on-retired: reread first, so no nudge to relink here.
        if in_scope(rec.id) and not any(graph.records[i].is_target for i in rec.rests_on if i in graph.records):
            add("no-target-link", rec.id, f"no `designed-for →` link to a Target rule ({', '.join(targets)}); "
                "read it against that rule, then link the rule, so that a new target flags it")
    features = graph.of_type("feature")
    for f in features:
        if in_scope(f.id) and f.value("class") == "Table Stakes" and f.value("priority") == "P0":
            points_at = reasons(graph, f.id, SOURCE_LINKS, ("KPI", "BR"), active=True)
            if not points_at and not any(o.value("priority") == "P0" and o.value("class") != "Table Stakes"
                                         for o in needed_by(graph, f)):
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


def open_boxes(epic: Record) -> int:
    """Boxes not ticked. What the person cut may keep its box once it is under Out of Scope."""
    found = map(BOX_RE.match, epic.lines_under("out of scope", outside=True))
    return sum(1 for box in found if box and not box.group(1).strip())


def untestable(rec: Optional[Record]) -> bool:
    """No code enforces a build-or-buy choice or a rule about who the product is for. A Policy or a price it may."""
    return bool(rec and (rec.type == "decision" or (rec.type == "rule" and rec.value("kind") not in (None, "Policy", "Pricing"))))


def check_delivery(graph: Graph, in_scope, add) -> None:
    records = graph.records
    epics = [(e, set(graph.linked(e.id, ("implements",)))) for e in graph.of_type("epic")]
    tests = graph.of_type("test")
    for epic, specs in epics:
        waits = [i for i in graph.linked(epic.id, ("depends-on",), ("EPIC",), active=True)
                 if records[i].status and records[i].status != "complete"]
        if waits and epic.status in ("in progress", "testing") and in_scope(epic.id):
            add("early-start", epic.id, f"it has started, but {', '.join(waits)}, which it `depends-on`, is not Complete; "
                "finish that first, or take the link out if it is not true")
        if epic.status != "complete" or not in_scope(epic.id):
            continue
        said = epic.fields.get("untested", "")
        waived = {i for i in ID_RE.findall(said) if i in specs} if on_their_word(said) else set()
        specs = specs - waived
        passed = {i for t in tests if t.value("result") == "Passing" for i in graph.linked(t.id, ("verifies",))}
        if waived - passed:
            add("closed-untested", epic.id, f"it was closed with {', '.join(sorted(waived - passed))} untested, on somebody's "
                "word; test it before people rely on it")
        on_it = {t.id: t for t in tests if specs & set(graph.linked(t.id, ("verifies",)))}
        waiting = [t for t in on_it.values() if t.value("result") not in ("Passing", "Failing")]  # failing-test has the rest
        tested = {i for t in on_it.values() for i in graph.linked(t.id, ("verifies",))}
        bare = sorted(i for i in specs - tested if i in records and records[i].active and not untestable(records[i]))
        if waiting:
            names = ", ".join(t.id for t in waiting)
            unread = any(t.fields.get("result") and not t.value("result") for t in waiting)  # "Passed", say
            add("complete-untested", epic.id, "it is Complete, but "
                + (f"the Result of {names} says neither Passing nor Failing" if unread else f"{names} never ran")
                + (f", and no test checks {', '.join(bare)}" if bare else "")
                + f"; run {'them' if waiting[1:] else 'it'}{', write what is missing' if bare else ''}, or reopen the epic",
                "warn" if any(t.value("result") == "Passing" for t in on_it.values()) else None)
        elif not on_it and (specs or not waived):
            add("complete-untested", epic.id, "it is Complete, and no test checks what it built; write one and run "
                "it, or reopen the epic")
        elif bare:
            add("complete-untested", epic.id, f"it is Complete, but no test checks {', '.join(bare)}; write one and run it, "
                "or reopen the epic", "warn")
        if said and not waived and not (specs <= passed):
            add("closed-untested", epic.id, "its **Untested:** line does not count: name the specs in this epic, then who said so, "
                "the date and their words")
        boxes = open_boxes(epic)
        if boxes:
            add("complete-open-boxes", epic.id, f"it is Complete, with {boxes} of its boxes not ticked; finish them, "
                "or move what was cut to Out of Scope")
        if not epic.fields.get("completed"):
            add("unsigned-complete", epic.id, "it is Complete with no **Completed:** (role, date, and their words); only the "
                "person says it is done")
    for test in tests:
        if in_scope(test.id) and test.value("result") in ("Passing", "Failing") \
                and not ISO_DATE_RE.search(test.fields["result"]):
            add("undated-result", test.id, "its **Result:** has no date like 2027-01-19; add the day it was run")
        if test.value("result") != "Failing":
            continue
        specs = set(graph.linked(test.id, ("verifies",)))
        building = [e for e, scoped in epics if specs & scoped]
        done = [e.id for e in building if e.status == "complete"]
        if any(in_scope(r.id) for r in [test] + building):
            add("failing-test", test.id, "its **Result:** is Failing, but the work is marked done: "
                f"{', '.join(done)} is Complete; fix it or reopen the epic" if done else
                "its **Result:** is Failing; fix what it checks, or the test", "error" if done else None)
    for said, broken in open_faults(graph).items():
        if any(map(in_scope, [said] + broken)):
            add("open-fault", said, f"a user says {', '.join(broken) or 'something we built'} broke, that work is marked done, "
                "and no test shows the fault yet; write that test first, or change the Disposition if it is no fault")
    for loop in dependency_loops(graph):
        if any(map(in_scope, loop)):
            add("dependency-loop", loop[0], f"{' → '.join(loop + loop[:1])} is a loop of `requires` or "
                "`depends-on` links, so nothing in it can come first; move what both need into one that comes first, or take "
                "out a link that is not true")


def shown_by(graph: Graph, *results: str) -> Dict[str, Record]:
    """Each user message or other record that a Test with one of these Results is `informed-by`, and that Test.
    A run from before they told us shows nothing about it."""
    out: Dict[str, Record] = {}
    for test in graph.of_type("test"):
        ran = max(test.dates(date.max, ("result",)), default=date.max)
        for i in graph.linked(test.id, ("informed-by",)) if test.value("result") in results else []:
            if i in graph.records and ran >= min(graph.records[i].dates(date.max, ("source",)), default=ran):
                out[i] = test
    return out


def how_bad(said: Record) -> int:
    """0 for Critical, 3 for Low, 4 with no Severity."""
    word = said.fields.get("severity", "").lower()
    return next((n for n, name in enumerate(("critical", "high", "medium", "low")) if word.startswith(name)), 4)


def open_faults(graph: Graph) -> Dict[str, List[str]]:
    """Feedback handed to Build about something a Complete epic built, until a test shows the fault. Worst
    first. A Critical one that names no feature is here too: harm does not wait for a link."""
    built = {i for e in graph.of_type("epic") if e.status == "complete" for i in graph.linked(e.id, ("implements",))}
    shown = shown_by(graph, "Passing", "Failing")
    out: Dict[str, List[str]] = {}
    for said in sorted(graph.of_type("feedback"), key=how_bad):
        broken = sorted(i for i in built if said.id in graph.linked(i, ("informed-by",)))
        if (broken or built and how_bad(said) == 0) and said.value("disposition") == "Build" and said.id not in shown:
            out[said.id] = broken
    return out


def bullets(lines: Iterable[str]) -> List[str]:
    """List items without their marks, each joined with the indented lines that carry it on."""
    out: List[str] = []
    for line in lines:
        mark = re.match(r"\s*(?:[-*+]|\d+[.)])\s+", line)
        if out and not mark and line[:1].isspace() and line.strip():
            out[-1] += " " + line.strip()
        elif line.strip():
            out.append(line[mark.end() if mark else 0:].strip())
    return out


def limits_on(graph: Graph, rid: str) -> List[str]:
    """Accepted rules that `constrains` this record, less those that say who or what the product is: they limit all."""
    return [f"{r.id} ({r.title})" for r in pointing_at(graph, rid, "constrains")
            if r.status == "accepted" and r.type == "rule" and r.value("kind") not in ("Product Type", "Target")]


def dependency_loops(graph: Graph) -> List[List[str]]:
    """The shortest way back to each active record through `requires` and `depends-on` links,
    leaving out records that an earlier loop already names."""
    needs: Dict[str, List[str]] = {}
    for e in graph.edges:
        if e.typed and e.predicate in ("requires", "depends-on") \
                and all(i in graph.records and graph.records[i].active for i in (e.source, e.target)):
            needs.setdefault(e.source, []).append(e.target)
    loops: List[List[str]] = []
    for start in sorted(needs):
        if any(start in loop for loop in loops):
            continue
        came_from, todo = {start: start}, [start]
        for rid in todo:  # breadth first, so the first way back is the shortest
            if start in needs.get(rid, []):
                loop = [rid]
                while loop[-1] != start:
                    loop.append(came_from[loop[-1]])
                loops.append(loop[::-1])
                break
            for i in needs.get(rid, []):
                if i not in came_from:
                    came_from[i] = rid
                    todo.append(i)
    return loops


def open_conflicts(graph: Graph) -> List[Tuple[str, str]]:
    """Pairs linked `conflicts-with` where both records are still active, each pair once."""
    pairs = {(min(e.source, e.target), max(e.source, e.target)) for e in graph.edges
             if e.typed and e.predicate == "conflicts-with"}
    return sorted(p for p in pairs if all(i in graph.records and graph.records[i].active for i in p))


# ----------------------------------------------------------------------------- commands


def fmt_card(rec: Record, graph: Optional[Graph] = None) -> str:
    bits = [rec.id]
    if rec.type:
        bits.append(rec.type.title())
    if rec.status:
        bits.append(rec.status)
    if rec.confidence is not None and rec.kind not in CHOICES:
        limit = earned(graph, rec) if graph is not None else None
        bits.append(f"{rec.confidence}/5" + (f" (earned {limit[0]})" if limit else ""))
    if graph is not None and rec.active and behind_words(graph, rec):
        bits.append(behind_words(graph, rec))
    if rec.tier is not None:
        bits.append(f"tier {rec.tier}")
    return " · ".join(bits) + f" | {rec.title}"


class Gap(NamedTuple):
    gap: str                 # stable name for --json
    label: str
    ids: List[str]
    notes: Dict[str, str]    # what to read next to an ID


def next_step(epic: Record) -> str:
    """The first thing `Next Steps` in the Session State asks for. The steps may be a list on the lines
    below it, which leaves the field itself empty, or have a heading of their own. Ticked ones are done."""
    said = epic.fields.get("next_steps") or epic.fields.get("next")
    if said:
        return NUMBERED_RE.sub("", said)
    lines, indent = epic.body.splitlines(), lambda line: len(line) - len(line.lstrip())
    for n, line in enumerate(lines):
        head, named = HEADING_RE.match(line), FIELD_RE.match(line)
        name = head.group(2) if head else named.group(1) if named else ""
        if normalize_key(name, epic.prefix) not in ("next_steps", "next"):
            continue
        step = ""
        for below in lines[n + 1:]:
            box = BOX_RE.match(below)
            if HEADING_RE.match(below) or (named and FIELD_RE.match(below) and indent(below) <= indent(line)) \
                    or (step and NEW_BLOCK_RE.match(below)):
                break  # the section or the field ended, or the first step did
            if below.strip() and not (box and box.group(1).strip()):
                step += " " + re.sub(r"^\s*(?:(?:[-*+]|\d+[.)])\s+(?:\[ ?\]\s+)?)?", "", below).strip()
        if step:
            return step.strip()
    return ""


def reading_due(graph: Graph, metric: Record, today: date) -> Optional[date]:
    """The last day a Metric set itself, at the end of its Window or in its Kill Threshold, that has
    passed with no Reading dated on or after it. A date up to its own Source date is history."""
    written = max(metric.dates(today, ("source",)), default=date.min)
    window = metric.dates(date.max, ("window",))
    said = lambda words: re.search(rf"\b(?:{words})\b", metric.fields["window"], re.I)
    if len(window) == 1 and said("from|for|since|starts?|starting|after") and not said("to|until|till|by|ends?|ending"):
        window = []  # "30 days from 2027-01-02" says when it starts
    days = sorted(window)[-1:] + metric.dates(date.max, ("kill_threshold",))
    due = max((d for d in days if written < d < today), default=None)
    for r in pointing_at(graph, metric.id, "monitors") if due else []:
        if r.value("against_target") != "Too early" and any(d >= due for d in r.dates(today, ("source", "date", "captured")) or r.dates(today, ("window",))):
            return None
    return due


def find_gaps(graph: Graph, verb: str, today: date, stale_days: int) -> List[Gap]:
    """Deterministic gaps the given verb usually works on. Like `check`, it looks only at
    typed records; an untyped v1 epic still counts as holding the specs it mentions."""
    gaps: List[Gap] = []

    def gap(name: str, text: str, recs: Iterable, notes: Optional[Dict[str, str]] = None) -> None:
        gaps.append(Gap(name, text, [r if isinstance(r, str) else r.id for r in recs], notes or {}))

    def pointed_at(sources: Iterable[Record], predicates: Tuple[str, ...]) -> Set[str]:
        return {i for r in sources for i in graph.linked(r.id, predicates)}

    fixed = shown_by(graph, "Passing")
    if verb.capitalize() in STILL_OPEN:  # a session sees files, so what Learn handed on must show here
        mine = [r for r in graph.of_type("feedback") if r.value("disposition") == verb.capitalize() and r.id not in fixed]
        mine.sort(key=how_bad)
        gap("feedback-for-you", "What users said, handed to you by Learn; answer it first", mine,
            {r.id: f"{r.title}. " + (f"{r.fields['severity']}. " if r.fields.get("severity") else "")
                   + r.fields["disposition"] for r in mine})
        lessons = [r for r in graph.of_type("lesson") if r.status == "accepted"]
        gap("lessons", "Lessons to work by", lessons, {r.id: r.fields.get("rule") or r.title for r in lessons})
    if verb == "explore":
        # Nobody has asked yet whether these people have the problem.
        untested = {r.id: r.title for r in graph.of_type("rule") if r.is_target and not any(
            graph.records[i].kind == "claim" for i in graph.linked(r.id, SOURCE_LINKS, active=True))}
        gap("target-without-claim", "Target rules that rest on no claim; find out if these people have the problem",
            untested, untested)
        claims = [r for r in graph.of_type(*CLAIM_TYPES)
                  if r.fields.get("next_target") and (r.confidence or 0) < 5]
        claims.sort(key=lambda r: (r.confidence or 0, r.id))
        gap("claims-to-test", "Claims with a Next Target, weakest first", claims,
            {r.id: f"{r.confidence or '?'}/5. {r.fields['next_target']}" for r in claims})
    elif verb == "shape":
        # A Value answers a pain it links to, and any claim that the evidence it links to supports.
        answered = pointed_at(graph.of_type("value"), SOURCE_LINKS)
        answered |= {e.target for e in graph.edges if e.predicate == "supports" and e.source in answered}
        gap("pain-without-value", "Problems, patterns and opportunities no Value answers",
            [r for r in graph.of_type("problem", "pattern", "opportunity") if r.id not in answered])
        limits = {r.id: r.title for r in graph.of_type("rule")
                  if r.status == "accepted" and r.value("kind") not in ("Product Type", "Target")}
        gap("limits", "Accepted rules that limit what you shape; read them first", limits, limits)
        gap("no-metric", "No Metric yet to judge these by",
            graph.of_type("value", "feature") if not graph.of_type("metric") else [])
        parked = {e.id: " / ".join(idea for idea in bullets(e.lines_under("out of scope"))
                                   if re.search(r"\bfor shape\b", idea, re.I)) for e in graph.of_type("epic")}
        parked = {i: said for i, said in parked.items() if said}
        gap("parked-ideas", "Ideas that came up while building, parked for you. Settled? Build takes the line out",
            parked, parked)
        gap("value-without-feature", "Values no Feature serves",
            [r for r in graph.of_type("value")
             if not graph.linked(r.id, prefixes=("FEA",), active=True)])
        used = journey_features(graph)
        gap("feature-without-journey", "Features no Journey uses",
            [r for r in graph.of_type("feature") if r.id not in used])
        gap("metric-without-kill-threshold", "Metrics with no Kill Threshold",
            [r for r in graph.of_type("metric") if not r.fields.get("kill_threshold")])
        kinds = {r.value("kind") for r in graph.of_type("rule")}
        for kind, name in (("Product Type", "no-product-type"), ("Target", "no-target")):
            gap(name, f"No {kind} rule from Decide yet to shape these by",
                graph.of_type("problem", "pattern", "landscape") if kind not in kinds else [])
    elif verb == "decide":
        rules = graph.of_type("rule", "decision")
        kinds = {r.value("kind") for r in rules}
        contested = {r.id: against for r in graph.of_type(*CLAIM_TYPES) for against in [support_sets(graph, r.id)[1]] if against}
        due = {}
        for r in rules:
            decided = max(ISO_DATE_RE.findall(r.fields.get("source", "") + " " + r.fields.get("decided_by", "")),
                          default="")  # a date up to then is history, not a deadline
            trigger = SUGGESTED_ON_RE.sub("", r.fields.get("review_trigger", ""))
            for raw in sorted(d for d in ISO_DATE_RE.findall(trigger) if d > decided)[:1]:
                if raw <= today.isoformat():
                    due[r.id] = f"was due {raw}: {r.fields['review_trigger']}"
        hits = unanswered_hits(graph)
        gap("kill-threshold-hit", "Kill thresholds that were hit, waiting for a choice", hits, hits)
        gap("open-choices", "Proposed rules and decisions waiting for the person",
            [r for r in rules if r.status == "proposed"])
        gap("review-due", "Review triggers that have passed", sorted(due), due)
        moved = turned(graph)
        gap("evidence-turned", "Choices whose evidence has turned since; ask if they still hold", sorted(moved), moved)
        gap("contested-claims", "Contested claims", sorted(contested),
            {i: "contradicted by " + ", ".join(r.id for r in c) for i, c in contested.items()})
        gap("conflicts", "Records that conflict", [f"{a} and {b}" for a, b in open_conflicts(graph)])
        gap("no-product-type", "No Product Type rule yet, though these are written",
            graph.of_type("problem", "landscape") if "Product Type" not in kinds else [])
        gap("no-target", "A Landscape but no Target rule",
            graph.of_type("landscape") if "Target" not in kinds else [])
    elif verb == "build":
        epics = [r for r in graph.records.values() if r.prefix == "EPIC" and r.active]
        scoped = {i for e in epics if e.spec for i in graph.linked(e.id, ("implements",), active=True)}
        mentioned = {e.target for e in graph.edges for o in [graph.records.get(e.source)]
                     if o and o.prefix == "EPIC" and not o.spec}
        tested = pointed_at(graph.of_type("test"), ("verifies",))
        going = [e for e in sorted(epics, key=lambda e: e.id) if (e.spec or e.status) and e.status != "complete"]
        going.sort(key=lambda e: {"in progress": 0, "testing": 1}.get(e.status, 2))
        steps = {e.id: next_step(e) for e in going}
        held = {e.id: ", ".join(dict.fromkeys(said for i in [e.id] + graph.linked(e.id, ("implements",), active=True)
                                              for said in limits_on(graph, i))) for e in going}
        held = {i: said for i, said in held.items() if said}
        gap("held-back", "Epics that an accepted rule limits; read the rule before you start", held, held)
        gap("open-epic", "Epics not Complete, and what comes next", going,
            {e.id: f"{e.value('state') or e.fields.get('state') or 'no State'}. "
                   + (f"Next: {steps[e.id]}" if steps[e.id] else "No Next Steps written") for e in going})
        waiting = [graph.records[i] for i in {i for e in going for i in graph.linked(e.id, ("implements",))}
                   if i in graph.records and graph.records[i].spec and graph.records[i].status == "proposed"]
        gap("no-feature", "No active Feature yet, so nothing to build from",
            [] if any(r.prefix == "FEA" and r.active for r in graph.records.values()) else ["take it to Shape"])
        waiting.sort(key=lambda r: ((evidence_behind(graph, r) or (0, ""))[0], r.id))
        gap("spec-not-accepted", "Specs in an epic that is not Complete, still waiting for the person's yes", waiting,
            {r.id: "Proposed" + (f", {behind_words(graph, r)}" if behind_words(graph, r) else "") for r in waiting})
        gap("feature-without-epic", "Features in no epic (accepted, or P0 or P1)",
            [r for r in graph.of_type("feature") if r.id not in scoped | mentioned
             and (r.status == "accepted" or r.value("priority") in ("P0", "P1"))])
        gap("spec-without-test", "Specs in an epic that no Test verifies",
            sorted(i for i in scoped - tested if not untestable(graph.records.get(i))))
        gap("journey-without-epic", "Accepted journeys in no epic",
            [r for r in graph.of_type("journey") if r.id not in scoped | mentioned and r.status == "accepted"])
    elif verb == "learn":
        hits = unanswered_hits(graph)
        gap("kill-threshold-hit", "Kill thresholds that were hit, waiting for a choice in Decide", hits, hits)
        # An early number is not the last word: the metric still waits for its final one.
        read = pointed_at([r for r in graph.of_type("reading") if r.value("against_target") != "Too early"], ("monitors",))
        gap("no-metric", "No Metric yet, so no number can be called good or bad",
            [] if any(r.prefix == "KPI" and r.active for r in graph.records.values()) else ["take it to Shape"])
        taught = {i for r in graph.records.values() if r.prefix == "LL" and r.active
                  for i in graph.linked(r.id)}
        due = {r.id: d for r in graph.of_type("metric") for d in [reading_due(graph, r, today)] if d}
        gap("reading-due", "Metrics whose date has passed with no Reading since", due, {
            i: f"was due {d}. Kill Threshold: {graph.records[i].fields.get('kill_threshold') or 'none'}" for i, d in due.items()})
        gap("metric-without-reading", "Metrics with no final Reading",
            [r for r in graph.of_type("metric") if r.id not in read])
        gap("feedback-without-disposition", "Feedback with no Disposition",
            [r for r in graph.of_type("feedback") if not r.fields.get("disposition")])
        still_open = sorted((r for r in graph.of_type("feedback") if r.value("disposition") in STILL_OPEN), key=how_bad)

        def news(test: Optional[Record]) -> str:
            """What a passing test on their words means for them. In an open epic it is not out yet."""
            specs = set(graph.linked(test.id, ("verifies",))) if test else set()
            going = [e.id for e in graph.of_type("epic") if e.status != "complete" and specs & set(graph.linked(e.id, ("implements",)))]
            return "" if not test else f". {test.id} is Passing, but {', '.join(going)} is not Complete: not fixed for them yet" \
                if going else f". Fixed, {test.id} is Passing: tell them once they have the new version, then close it"
        gap("feedback-open", "Feedback still open; someone may be waiting for an answer", still_open,
            {r.id: r.fields["disposition"] + news(fixed.get(r.id)) for r in still_open})
        old = {}
        for r in graph.of_type("lesson"):
            held = max(r.dates(today, ("verified",)), default=None)
            if not held or (today - held).days > stale_days:
                new = r.fields.get("verified", "").lower().startswith("not yet")
                old[r.id] = (f"not yet seen to hold, learned {held}" if new else f"last seen to hold {held}") if held \
                    else "Verified has no date"
        gap("stale-lessons", f"Lessons nobody has seen hold in {stale_days} days", old, old)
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
    ready = {}  # every verb sees these, because what is behind a choice is no more than the claim states
    for r in graph.of_type(*CLAIM_TYPES):
        most, why = earned(graph, r)
        contradicting = support_sets(graph, r.id)[1]
        if r.confidence and most > r.confidence and not in_doubt(graph, r.id):
            against = ", ".join(x.id for x in contradicting)
            ready[r.id] = (f"states {r.confidence}/5, earned {most}/5 ({why})"
                           + (f"; contradicted by {against}" if against else ""))
    gap("ready-to-raise", "Claims that earned more than they state, for Explore or Learn to raise", ready, ready)
    return gaps


def cut(rows: List, limit: int, indent: str = "  ") -> None:
    """Say so when a list that was just printed stopped at --limit."""
    if len(rows) > limit:
        print(f"{indent}{limit} of {len(rows)} shown; add `--limit {len(rows)}`")


def cmd_orient(graph: Graph, args) -> int:
    by_prefix: Dict[str, int] = {}
    by_status: Dict[str, int] = {}
    for rec in graph.records.values():
        by_prefix[rec.prefix] = by_prefix.get(rec.prefix, 0) + 1
        by_status[rec.status or "unset"] = by_status.get(rec.status or "unset", 0) + 1
    claims = graph.of_type(*CLAIM_TYPES)
    claims.sort(key=lambda r: (r.confidence or 0, r.id))
    findings = check_graph(graph)
    threads = [f for f in findings if f.rule in OPEN_THREADS]
    proposed = [r.id for r in graph.records.values() if r.status == "proposed"]
    data = {
        "root": str(graph.root), "files": len(graph.files), "records": len(graph.records),
        "by_prefix": by_prefix, "by_status": by_status, "starts_at": (starts_at(graph) or [None])[0],
        "claims": [dict(r.card(), earned=earned(graph, r)[0],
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
        print("  Empty graph. Start with problem-framing: there is nothing to relate to yet."
              + (" If people already use the product, log what they say first." if args.verb == "learn" else ""))
        return 0
    if starts_at(graph):
        print(f"  Already live when its records began. Starts at {starts_at(graph)[1]}")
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
        cut(claims, args.limit)
    if threads:
        print("\nOpen threads:")
        for f in threads[: args.limit]:
            print(f"  [{f.severity}] {f.id}: {f.message}")
        cut(threads, args.limit)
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
            noted = [i for i in gap.ids if i in gap.notes]
            for rid in noted[: args.limit]:
                print(f"      {rid}: {gap.notes[rid]}")
            cut(noted, args.limit, "      ")
        untyped = sum(1 for r in graph.records.values() if r.active and not r.spec)
        if not any(g.ids for g in gaps):
            print("  No gaps this script can see.")
        if untyped:
            print(f"  Not looked at: {untyped} record(s) with no Type from the protocol. Read them yourself.")
    return 0


def search_terms(query: str) -> List[str]:
    words = re.findall(r"[^\W_][\w'-]*", query.lower())
    return [w for w in words if len(w) >= 3 and w not in STOPWORDS] or words


def cmd_related(graph: Graph, args) -> int:
    query = " ".join(args.query).strip()
    if ID_RE.fullmatch(query):
        rec = graph.records.get(query)
        if not rec:
            mentioned = " It is mentioned, though." if query in graph.mentioned_ids else ""
            message = f"{query} is not defined in this graph.{mentioned}"
            print(json.dumps({"error": message}) if args.json else message)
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
    if args.json:  # with no --limit, every match: a bare list has no room to say it was cut
        print(json.dumps([dict(r.card(), matched_terms=h, score=s, links=summarize_links(graph, r))
                          for h, s, r in scored[: args.limit]], indent=2))
        return 0
    if not scored:
        print(f"No records mention: {', '.join(terms)}. This would be new to the graph.")
        return 0
    print(f"Records related to \"{query}\" (terms: {', '.join(terms)}):")
    limit = args.limit or 8
    for hits, score, rec in scored[:limit]:
        print(f"  {fmt_card(rec, graph)}")
        links = summarize_links(graph, rec)
        if links:
            print(f"      links: {links}")
        print(f"      at {rec.file}:{rec.line} · matched {hits}/{len(terms)} terms")
    cut(scored, limit)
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
        for name, found in (("earned_confidence", earned(graph, rec)), ("evidence_behind", evidence_behind(graph, rec))):
            if found:
                data[name] = found[0]
        print(json.dumps(data, indent=2))
        return 0
    print(fmt_card(rec, graph))
    print(f"  at {rec.file}:{rec.line}")
    if rec.fields.get("next_target"):
        print(f"  next: {rec.fields['next_target']}")
    limit = earned(graph, rec)
    if limit:
        print(f"  earned confidence: {limit[0]}/5 ({limit[1]})")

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
                              + (f" | {t2.title}" if t2 else ""))
    show("Points to", out_edges, "target")
    show("Pointed at by", in_edges, "source")
    return 0


def id_home(graph: Graph, prefix: str) -> Optional[str]:
    """The file that owns a prefix: the domain profile, else where its records already are,
    else the PRD-CE default."""
    base = prefix.split("-")[0]
    home = graph.owners.get(base)
    if not home:
        existing = sorted({r.file for r in graph.records.values() if r.prefix == base})
        if existing and base != "EPIC":
            return existing[0]
        home = HOMES.get(base)
    if home and base == "EPIC":
        return home.rstrip("/") + "/"
    if home and home.startswith("SoT/") and (graph.root / "product" / "SoT").is_dir() \
            and not (graph.root / "SoT").is_dir():
        return "product/" + home
    return home


def cmd_next_id(graph: Graph, args) -> int:
    prefix = args.prefix.upper().rstrip("-")
    pat = re.compile(r"^" + re.escape(prefix) + r"-(\d+)$")
    found = [m.group(1) for ids in (graph.records, graph.mentioned_ids)
             for m in map(pat.match, sorted(ids)) if m]
    # Match the width in use (EPIC-01, TEST-001); records are listed first, so they win a tie.
    widths = [len(digits) for digits in found if len(digits) > 1]
    width = max(widths, key=widths.count) if widths else 2 if prefix == "EPIC" else 3
    start = max(map(int, found), default=0) + 1
    ids = [f"{prefix}-{n:0{width}d}" for n in range(start, start + args.count)]
    owner = id_home(graph, prefix)
    exists = bool(owner) and (graph.root / owner).exists()
    base = prefix.split("-")[0]
    # A profile that names the prefix in a form this script cannot read must not pass for silence.
    unread = base not in graph.owners and bool(re.search(rf"\b{re.escape(base)}\b", profile_text(graph.root)))
    if args.json:
        data = {"ids": ids, "file": owner}
        if owner and not exists:
            data["file_missing"] = True
        if unread:
            data["profile_unread"] = True
        print(json.dumps(data, indent=2))
        return 0
    if owner is None:
        where = "no owning file found"
    elif owner.endswith("/"):
        where = f"one new file per ID, such as {owner}{ids[0]}-<slug>.md"
    else:
        where = f"write to {owner}" + ("" if exists else ", which does not exist yet: create it")
    if unread:
        where += f"; .claude/domain-profile.yaml mentions {base} but no file could be read there, so look first"
    print(" ".join(ids) + f"  ({where})")
    return 0


def require_files(graph: Graph, root: Path) -> None:
    """An empty answer must not look like a clean one, for example from the wrong folder."""
    if not graph.files:
        raise BadUsage(f"nothing to read in {root}: no SoT/*.md, PRD.md or epics/EPIC-*.md")


def cmd_check(graph: Graph, args) -> int:
    require_files(graph, graph.root)
    scope = set(args.ids) if args.ids else None
    findings = check_graph(graph, scope)
    errors = sum(1 for f in findings if f.severity == "error")
    warns = sum(1 for f in findings if f.severity == "warn")
    shown = [f for f in findings if args.verbose or f.severity != "info"]
    # A record with no registered Type passes most rules by default; say so.
    untyped = sorted(i for i in scope or graph.records if i in graph.records and not graph.records[i].spec)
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
            which = ", ".join(untyped) if scope or args.verbose else f"{len(untyped)} records"
            print(f"  (no Type from the protocol, so type checks did not run: {which})")
    if errors or (args.strict and warns):
        return 1
    return 0


def tracked_fields(rec: Record) -> Tuple[str, ...]:
    """Fields worth reporting when they change, such as a priority, a target or a kill threshold.
    Explore's records keep the four attributes `delta` has always compared."""
    if not rec.spec or rec.spec.verb == "explore":
        return ()
    seen = {"status", "confidence", "source", "state"}
    return tuple(k for k in rec.spec.required + rec.spec.expected + ("decided_by",) if k not in seen)


def reworded(old: Record, new: Record, compared: Set[str]) -> Optional[Tuple[str, str]]:
    """The first line that differs in the text `delta` does not compare in another way: not a
    link, not one of the `compared` fields."""
    def text(rec: Record) -> List[str]:
        named = [(FIELD_RE.match(line), line) for line in rec.prose]
        return [" ".join(line.split()) for m, line in named
                if line.strip() and not (m and normalize_key(m.group(1), rec.prefix) in compared)]
    a, b = text(old), text(new)
    if a == b:
        return None
    was, now = (next((x for x in mine if x not in other), "") for mine, other in ((a, b), (b, a)))
    same = next((n for n, (x, y) in enumerate(zip(was, now)) if x != y), min(len(was), len(now)))
    at = max(same - 20, 0)  # a long line would be cut before the part that changed
    return was[at:at + 80], now[at:at + 80]


def cmd_delta(graph: Graph, args) -> int:
    if args.against:
        before = load_graph(Path(args.against).resolve())
        label = args.against
        require_files(before, before.root)
    else:
        before = load_graph_at_ref(graph.root, args.since)
        label = args.since
        if not before.files:
            require_files(graph, graph.root)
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
        text = reworded(old, rec, {"status", "confidence", "evidence_tier", "state", *tracked_fields(rec)})
        if text:
            diffs.append(("text", *text))
        if diffs:
            changed.append((rec, diffs))
    keyset = lambda g: {e.key() for e in g.edges if e.typed or args.all_edges}
    new_edges = sorted(keyset(graph) - keyset(before))
    gone_edges = sorted(keyset(before) - keyset(graph))
    moved: Dict[str, list] = {"earned_confidence": [], "evidence_behind": []}
    for rid in graph.records:
        for name, reads in (("earned_confidence", earned), ("evidence_behind", evidence_behind)):
            a, b = (reads(g, g.records[rid]) if rid in g.records else None for g in (before, graph))
            if a and b and a[0] != b[0]:
                moved[name].append((rid, a[0], b[0]))
    if args.json:
        print(json.dumps({
            "against": label,
            "added": [r.card() for r in added], "removed": [r.card() for r in removed],
            "changed": [dict(id=r.id, changes=[dict(field=a, before=x, after=y) for a, x, y in d])
                        for r, d in changed],
            "edges_added": [dict(source=s, predicate=p, target=t) for s, p, t in new_edges],
            "edges_removed": [dict(source=s, predicate=p, target=t) for s, p, t in gone_edges],
            **{f"{name}_changes": [dict(id=i, before=a, after=b) for i, a, b in rows]
               for name, rows in moved.items()},
        }, indent=2))
        return 0
    print(f"Graph delta against {label}: +{len(added)} records, -{len(removed)}, "
          f"{len(changed)} changed, +{len(new_edges)} links, -{len(gone_edges)} links")
    for r in added:
        print(f"  + {fmt_card(r, graph)}")
    for r in removed:
        print(f"  - {r.id} | {r.title}")
    for r, diffs in changed:
        print(f"  ~ {r.id}: " + "; ".join(f"{a} {x} → {y}" for a, x, y in diffs))
    for name, rows in moved.items():
        for rid, a, b in rows:
            against = len(support_sets(graph, rid)[1]) if name == "earned_confidence" and b > a else 0
            print(f"  {'↑' if b > a else '↓'} {rid}: {name.replace('_', ' ')} {'it ' if name == 'evidence_behind' else ''}"
                  f"{a}/5 → {b}/5"
                  + (f", with {against} record(s) against it" if against else ""))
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


def positive(raw: str) -> int:
    if not raw.isdigit() or int(raw) < 1:
        raise argparse.ArgumentTypeError(f"{raw!r} is not a number from 1 up")
    return int(raw)


def main(argv: Optional[List[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # arrows must survive a console that is not UTF-8
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    # Shared by the program and every command, so both flags work on either side of the command.
    # SUPPRESS keeps a command that was not given a flag from resetting one given before it.
    common = argparse.ArgumentParser(add_help=False, argument_default=argparse.SUPPRESS)
    common.add_argument("--repo", help="project root (default: nearest folder with SoT/ or PRD.md)")
    common.add_argument("--json", action="store_true", help="machine-readable output")
    parser = argparse.ArgumentParser(prog="sot_graph.py", description=__doc__.split("\n\n")[0],
                                     parents=[common])
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("orient", parents=[common], help="what the graph already knows")
    p.add_argument("--limit", type=positive, default=8, help="how many to list (default 8; --json has them all)")
    p.add_argument("--for", dest="verb", choices=VERBS, help="add the gaps this verb usually works on")
    p.add_argument("--stale-days", type=int, default=90,
                   help="with --for check or learn: how long a claim may go without news, or a lesson "
                        "without being seen to hold (default 90)")
    p.add_argument("--today", type=iso_date, default=date.today(),
                   help="with --for check, decide or learn: the date to count from, for repeatable runs")
    p = sub.add_parser("related", parents=[common], help="records about an ID or a term, with links")
    p.add_argument("query", nargs="+")
    p.add_argument("--limit", type=positive, help="how many to list (default 8, or all with --json)")
    p.add_argument("--depth", type=int, default=1, choices=(1, 2))
    p = sub.add_parser("next-id", parents=[common], help="next free ID for a prefix")
    p.add_argument("prefix")
    p.add_argument("--count", type=positive, default=1)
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
    handlers = {"orient": cmd_orient, "related": cmd_related, "next-id": cmd_next_id,
                "check": cmd_check, "delta": cmd_delta}
    text = io.StringIO()
    try:
        if not root.is_dir():
            raise BadUsage(f"{root} is not a folder")
        with contextlib.redirect_stdout(text):
            code = handlers[args.command](load_graph(root), args)
    except BadUsage as exc:
        text, code = io.StringIO(json.dumps({"error": str(exc)}) + "\n" if args.json else ""), 2
        print(f"error: {exc}", file=sys.stderr)
    try:
        sys.stdout.write(text.getvalue())
        sys.stdout.flush()
    except BrokenPipeError:  # the reader stopped early (`| head`); the answer and exit code still stand
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    return code


if __name__ == "__main__":
    sys.exit(main())
