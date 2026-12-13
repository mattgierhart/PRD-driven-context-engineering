#!/usr/bin/env python3
"""sot_graph.py: a read-only lens on a PRD-CE Source-of-Truth graph.

Standard library only (Python 3.8+). It never writes files and never calls a model,
so every result is cheap to recompute and the same for everyone (PRINCIPLES P7).

Commands
  orient              What the graph already knows: counts, weakest claims, open threads.
  related QUERY       Records about an ID or a term, with their inbound and outbound links.
  next-id PREFIX      The next free ID for a prefix, and the file that owns the prefix.
  check [ID ...]      Validate records against the graph protocol, including earned confidence.
  delta               What changed against a git ref (--since) or another folder (--against).

Every command takes --repo PATH (default: nearest folder above the current one that has
SoT/ or PRD.md) and --json for machine-readable output.

Record format: see ../graph-protocol.md. The parser also reads PRD-CE v1 records
(`**Field**: value` lines and bare ID mentions), treating untyped mentions as `references`.

Exit codes: 0 ok (warnings allowed), 1 errors found (or warnings with --strict), 2 bad usage.

@implements P2-004 (prototype: query and trace over Markdown SoT without a generated index)
@implements P6-004 (prototype: output-contract checks for Explore records)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

# ----------------------------------------------------------------------------- vocabulary

ID_PATTERN = r"[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)?-\d{2,4}"
ID_RE = re.compile(r"(?<![A-Za-z0-9-])(" + ID_PATTERN + r")(?![A-Za-z0-9-])")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
RECORD_HEADING_RE = re.compile(
    r"^(#{2,3})\s+(" + ID_PATTERN + r")(?![A-Za-z0-9-])\s*(?:[|:—–-]\s*)?(.*?)\s*$"
)
FIELD_RE = re.compile(r"^\s*(?:[-*]\s+)?\*\*([^*\n]+?)(?::\*\*|\*\*\s*:)\s*(.*?)\s*$")
EDGE_RE = re.compile(
    r"`?\s*([a-z][a-z0-9]*(?:[:-][a-z0-9]+)*)\s*(?:→|->)\s*((?:" + ID_PATTERN
    + r")(?:\s*,\s*" + ID_PATTERN + r")*)\s*`?"
)
CONFIDENCE_RE = re.compile(r"([1-5])\s*/\s*5")
TIER_RE = re.compile(r"([1-5])")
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

# Explore record types (graph-protocol.md). Evidence records observe; claims synthesize.
EVIDENCE_TYPES = {"interview", "observation", "competitor"}
CLAIM_TYPES = {"problem", "pattern", "hypothesis", "landscape"}
EXPLORE_TYPES = EVIDENCE_TYPES | CLAIM_TYPES
INACTIVE_STATUSES = {"rejected", "superseded", "declined", "retired"}
COMPETITOR_CATEGORIES = ("direct", "adjacent", "workaround", "do-nothing")
LANDSCAPE_QUOTAS = {"direct": 3, "adjacent": 2, "workaround": 1, "do-nothing": 1}
PROBLEM_ELEMENTS = ("who", "pain", "cost", "why_now", "what_is_impossible")

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "they", "them", "their",
    "what", "when", "how", "why", "who", "are", "was", "were", "has", "have", "had", "not",
    "but", "you", "your", "our", "about", "than", "then", "its", "can", "per", "via",
}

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
        return self.fields.get("type", "").strip().split()[0].lower() if self.fields.get("type") else ""

    @property
    def status(self) -> str:
        raw = self.fields.get("status", "").strip()
        return raw.split()[0].strip(".,;|").lower() if raw else ""

    @property
    def active(self) -> bool:
        return self.status not in INACTIVE_STATUSES

    @property
    def confidence(self) -> Optional[int]:
        raw = self.fields.get("confidence")
        m = CONFIDENCE_RE.search(raw) if raw else CONFIDENCE_RE.search(self.body)
        return int(m.group(1)) if m else None

    @property
    def tier(self) -> Optional[int]:
        raw = self.fields.get("evidence_tier") or self.fields.get("tier")
        m = TIER_RE.search(raw) if raw else None
        return int(m.group(1)) if m else None

    def has_section(self, name: str) -> bool:
        name = name.lower()
        return any(s.lower().startswith(name) for s in self.sections) or name.replace(" ", "_") in self.fields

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

    def outbound(self, rid: str, typed_only: bool = False) -> List[Edge]:
        return [e for e in self.edges if e.source == rid and (e.typed or not typed_only)]

    def inbound(self, rid: str, typed_only: bool = False) -> List[Edge]:
        out = [e for e in self.edges if e.target == rid and (e.typed or not typed_only)]
        out += [Edge(e.target, e.predicate, e.source, e.authored_in, e.authored_form, e.typed)
                for e in self.edges if e.source == rid and e.predicate in SYMMETRIC]
        return out


# ----------------------------------------------------------------------------- parsing


def find_root(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "SoT").is_dir() or (candidate / "PRD.md").is_file():
            return candidate
    return cur


def graph_files(root: Path) -> List[Path]:
    files: List[Path] = []
    for sot in (root / "SoT", root / "product" / "SoT"):
        if sot.is_dir():
            files += [p for p in sorted(sot.glob("*.md"))
                      if p.name not in {"SoT.README.md", "SoT.UNIQUE_ID_SYSTEM.md"}]
    if (root / "PRD.md").is_file():
        files.append(root / "PRD.md")
    epics = root / "epics"
    if epics.is_dir():
        files += sorted(p for p in epics.glob("EPIC-*.md"))
    return files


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


def parse_text(graph: Graph, rel: str, text: str) -> None:
    current: Optional[Record] = None
    body: List[str] = []
    in_relationships = False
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
            found_any = True
            rid = rec.group(2)
            title = rec.group(3).strip()
            current = Record(id=rid, title=title, file=rel, line=n, level=len(rec.group(1)))
            in_relationships = False
            if rid in graph.records:
                graph.duplicates.append((rid, rel, n))
                current = None  # keep the first definition, report the duplicate
            continue
        if head and current is not None:
            level = len(head.group(1))
            if level <= current.level:
                close()
                in_relationships = False
                continue
            name = head.group(2).strip()
            current.sections.append(name)
            in_relationships = name.lower().startswith(("relationships", "related ids", "links"))
            body.append(line)
            continue
        if current is None:
            for m in ID_RE.finditer(line):
                graph.mentioned_ids.add(m.group(1))
            continue
        body.append(line)
        fm = FIELD_RE.match(line)
        if fm:
            key = normalize_key(fm.group(1))
            if key in ("relationships", "related_ids", "links"):
                in_relationships = True
            elif key not in current.fields:
                current.fields[key] = fm.group(2)
    close()
    if found_any and re.search(r"(?m)^template_state:\s*[\"']?uninitialized", text):
        graph.uninitialized_with_records.append(rel)


def finalize(graph: Graph, rec: Record) -> None:
    graph.records[rec.id] = rec
    typed_pairs: Set[Tuple[str, str]] = set()
    for line in rec.body.splitlines():
        for m in EDGE_RE.finditer(line):
            authored = m.group(1)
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
    for path in graph_files(root):
        rel = str(path.relative_to(root))
        graph.files.append(rel)
        parse_text(graph, rel, path.read_text(encoding="utf-8", errors="replace"))
    return dedupe_edges(graph)


def load_graph_at_ref(root: Path, ref: str) -> Graph:
    graph = Graph(root=root)
    try:
        listing = subprocess.run(
            ["git", "-C", str(root), "ls-tree", "-r", "--name-only", ref, "--", "."],
            check=True, capture_output=True, text=True).stdout.splitlines()
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        raise SystemExit(f"error: cannot read git ref {ref!r} in {root}: {exc}")
    wanted = []
    for rel in listing:
        p = Path(rel)
        in_sot = len(p.parts) >= 2 and p.parts[-2] == "SoT" and p.suffix == ".md" and \
            p.name not in {"SoT.README.md", "SoT.UNIQUE_ID_SYSTEM.md"}
        if in_sot or rel == "PRD.md" or (p.parent.name == "epics" and p.name.startswith("EPIC-")):
            wanted.append(rel)
    for rel in sorted(wanted):
        text = subprocess.run(["git", "-C", str(root), "show", f"{ref}:./{rel}"],
                              capture_output=True, text=True).stdout
        graph.files.append(rel)
        parse_text(graph, rel, text)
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
    """Ceiling a claim's confidence can reach from its linked evidence.

    DRAFT rule for Matt to tune (graph-protocol.md, "Earned confidence"):
      1/5  zero or one supporting record (an assumption or a single data point)
      2/5  two or more supporting records
      3/5  three or more supporting records at 3/5 or better
      4/5  five or more at 3/5 or better, and two of them show money or a workaround (tier 1-2)
      5/5  the above plus at least one supporting record at 5/5 (production behavior)
    """
    supporting, _ = support_sets(graph, rid)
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


@dataclass
class Finding:
    severity: str  # error | warn | info
    rule: str
    id: str
    message: str


def check_graph(graph: Graph, scope: Optional[Set[str]] = None) -> List[Finding]:
    out: List[Finding] = []
    in_scope = (lambda rid: True) if not scope else (lambda rid: rid in scope)

    for rid, rel, line in graph.duplicates:
        if in_scope(rid):
            out.append(Finding("error", "duplicate-id", rid,
                               f"defined again at {rel}:{line} (first at "
                               f"{graph.records[rid].file}:{graph.records[rid].line})"))
    for rid, pred, rel in graph.unknown_predicates:
        if in_scope(rid):
            out.append(Finding("error", "unknown-predicate", rid,
                               f"`{pred}` is not in the vocabulary; use a core predicate or "
                               f"a namespaced one like `explore:{pred}`"))
    for e in graph.edges:
        if e.typed and in_scope(e.authored_in) and e.target not in graph.records \
                and e.source not in graph.records:
            continue
        if e.typed and in_scope(e.authored_in):
            missing = e.target if e.target not in graph.records else (
                e.source if e.source not in graph.records else None)
            if missing:
                out.append(Finding("warn", "unresolved-link", e.authored_in,
                                   f"`{e.authored_form} → {missing}` points at a record "
                                   f"that does not exist"))
    for rel in graph.uninitialized_with_records:
        out.append(Finding("warn", "template-flag", rel,
                           "file holds records but still says template_state: uninitialized, "
                           "so the readiness scorer skips it; set it to active"))

    for rid, rec in graph.records.items():
        if not in_scope(rid) or rec.type not in EXPLORE_TYPES:
            continue
        for key in ("status", "confidence", "source"):
            if not rec.fields.get(key):
                out.append(Finding("error", "missing-field", rid, f"no **{key.title()}:** field"))
        conf = rec.confidence
        if conf is not None and conf < 5 and not rec.fields.get("next_target"):
            out.append(Finding("warn", "next-target", rid,
                               "confidence is below 5/5 but no **Next Target:** says what "
                               "evidence would raise it"))
        if rec.type in EVIDENCE_TYPES:
            if rec.tier is None:
                out.append(Finding("warn", "missing-tier", rid, "evidence record has no **Evidence Tier:**"))
            elif rec.tier == 5 and rec.status == "accepted":
                out.append(Finding("error", "speculation", rid,
                                   "tier 5 is speculation; it cannot be accepted as evidence"))
            touching = [e for e in graph.edges if e.typed and rid in (e.source, e.target)]
            if not touching and rec.active:
                out.append(Finding("warn", "orphan-evidence", rid,
                                   "links to nothing; say which claim it supports or contradicts"))
        if rec.type == "interview":
            if not rec.fields.get("goal"):
                out.append(Finding("warn", "interview-goal", rid,
                                   "no **Goal:** (one opportunity or assumption per interview)"))
            if not rec.has_section("bad data"):
                out.append(Finding("warn", "bad-data-inventory", rid,
                                   "no Bad Data section (compliments, fluff, ideas), even if empty"))
        if rec.type == "competitor":
            cat = rec.fields.get("category", "").strip().lower()
            if not any(cat.startswith(c) for c in COMPETITOR_CATEGORIES):
                out.append(Finding("warn", "competitor-category", rid,
                                   "**Category:** should be Direct, Adjacent, Workaround or Do-nothing"))
        if rec.type == "problem":
            missing = [k for k in PROBLEM_ELEMENTS if not rec.fields.get(k)]
            if missing:
                out.append(Finding("warn", "problem-elements", rid,
                                   "missing problem elements: " + ", ".join(missing)))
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
                out.append(Finding("warn", "landscape-quota", rid,
                                   "below the discovery minimum: " + ", ".join(short)
                                   + " (or note why fewer exist)"))
        if rec.type in CLAIM_TYPES and rec.active:
            ceiling, why = earned_confidence(graph, rid)
            supporting, contradicting = support_sets(graph, rid)
            if not supporting:
                out.append(Finding("warn", "unsupported-claim", rid,
                                   "no evidence supports this claim yet"))
            if conf is not None and conf > ceiling:
                out.append(Finding("error", "over-claimed", rid,
                                   f"states {conf}/5 but its linked evidence earns {ceiling}/5 ({why})"))
            if contradicting:
                strong = [r for r in supporting if (r.confidence or 0) >= 3]
                sev = "warn" if len(contradicting) >= max(1, len(strong)) else "info"
                out.append(Finding(sev, "contested", rid,
                                   f"{len(contradicting)} record(s) contradict it "
                                   f"({', '.join(r.id for r in contradicting)}) vs "
                                   f"{len(supporting)} supporting"))
        if rec.status == "proposed":
            out.append(Finding("info", "awaiting-review", rid, "proposed; the person has not accepted it yet"))
    order = {"error": 0, "warn": 1, "info": 2}
    return sorted(out, key=lambda f: (order[f.severity], f.id, f.rule))


# ----------------------------------------------------------------------------- commands


def fmt_card(rec: Record, graph: Optional[Graph] = None) -> str:
    bits = [rec.id]
    if rec.type:
        bits.append(rec.type.title())
    if rec.status:
        bits.append(rec.status)
    if rec.confidence is not None:
        c = f"{rec.confidence}/5"
        if graph is not None and rec.type in CLAIM_TYPES:
            c += f" (earned {earned_confidence(graph, rec.id)[0]})"
        bits.append(c)
    if rec.tier is not None:
        bits.append(f"tier {rec.tier}")
    return " · ".join(bits) + f" — {rec.title}"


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
        "unresolved-link", "template-flag")]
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
        if rec.type in CLAIM_TYPES:
            data["earned_confidence"] = earned_confidence(graph, rec.id)[0]
        print(json.dumps(data, indent=2))
        return 0
    print(fmt_card(rec, graph))
    print(f"  at {rec.file}:{rec.line}")
    if rec.fields.get("next_target"):
        print(f"  next: {rec.fields['next_target']}")
    if rec.type in CLAIM_TYPES:
        ceiling, why = earned_confidence(graph, rec.id)
        print(f"  earned confidence: {ceiling}/5 ({why})")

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


def cmd_next_id(graph: Graph, args) -> int:
    prefix = args.prefix.upper().rstrip("-")
    pat = re.compile(r"^" + re.escape(prefix) + r"-(\d{2,4})$")
    nums = [int(m.group(1)) for i in graph.mentioned_ids | set(graph.records) for m in [pat.match(i)] if m]
    width = 3
    start = (max(nums) if nums else 0) + 1
    ids = [f"{prefix}-{n:0{width}d}" for n in range(start, start + args.count)]
    owner = prefix_owners(graph.root).get(prefix)
    if owner is None:
        existing = sorted({r.file for r in graph.records.values() if r.prefix == prefix})
        owner = existing[0] if existing else None
    if args.json:
        print(json.dumps({"ids": ids, "file": owner}, indent=2))
    else:
        print(" ".join(ids) + (f"  (write to {owner})" if owner else "  (no owning file found)"))
    return 0


def cmd_check(graph: Graph, args) -> int:
    scope = set(args.ids) if args.ids else None
    findings = check_graph(graph, scope)
    errors = sum(1 for f in findings if f.severity == "error")
    warns = sum(1 for f in findings if f.severity == "warn")
    shown = [f for f in findings if args.verbose or f.severity != "info"]
    if args.json:
        print(json.dumps({"errors": errors, "warnings": warns,
                          "findings": [f.__dict__ for f in findings]}, indent=2))
    else:
        label = f"{len(scope)} record(s)" if scope else f"{len(graph.records)} records"
        print(f"Check: {label} · {errors} error(s) · {warns} warning(s)")
        for f in shown:
            print(f"  [{f.severity}] {f.id} {f.rule}: {f.message}")
        hidden = len(findings) - len(shown)
        if hidden:
            print(f"  ({hidden} info finding(s) hidden; add --verbose)")
    if errors or (args.strict and warns):
        return 1
    return 0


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
        if diffs:
            changed.append((rec, diffs))
    keyset = lambda g: {e.key() for e in g.edges if e.typed or args.all_edges}
    new_edges = sorted(keyset(graph) - keyset(before))
    gone_edges = sorted(keyset(before) - keyset(graph))
    ceilings = []
    for rid, rec in graph.records.items():
        if rec.type in CLAIM_TYPES and rid in before.records:
            a, b = earned_confidence(before, rid)[0], earned_confidence(graph, rid)[0]
            if a != b:
                ceilings.append((rid, a, b))
    if args.json:
        print(json.dumps({
            "against": label,
            "added": [r.card() for r in added], "removed": [r.card() for r in removed],
            "changed": [dict(id=r.id, changes=[dict(field=a, before=x, after=y) for a, x, y in d])
                        for r, d in changed],
            "edges_added": [dict(source=s, predicate=p, target=t) for s, p, t in new_edges],
            "edges_removed": [dict(source=s, predicate=p, target=t) for s, p, t in gone_edges],
            "earned_confidence_changes": [dict(id=i, before=a, after=b) for i, a, b in ceilings],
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
    for rid, a, b in ceilings:
        print(f"  ↑ {rid}: earned confidence {a}/5 → {b}/5" if b > a else
              f"  ↓ {rid}: earned confidence {a}/5 → {b}/5")
    if new_edges:
        print("  Links added:")
        for s, p, t in new_edges:
            print(f"    {s} {p} → {t}")
    if gone_edges:
        print("  Links removed:")
        for s, p, t in gone_edges:
            print(f"    {s} {p} → {t}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="sot_graph.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("--repo", help="project root (default: nearest folder with SoT/ or PRD.md)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("orient", help="what the graph already knows")
    p.add_argument("--limit", type=int, default=8)
    p = sub.add_parser("related", help="records about an ID or a term, with links")
    p.add_argument("query", nargs="+")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--depth", type=int, default=1, choices=(1, 2))
    p = sub.add_parser("next-id", help="next free ID for a prefix")
    p.add_argument("prefix")
    p.add_argument("--count", type=int, default=1)
    p = sub.add_parser("check", help="validate records against the graph protocol")
    p.add_argument("ids", nargs="*")
    p.add_argument("--strict", action="store_true", help="warnings also fail")
    p.add_argument("--verbose", action="store_true", help="show info findings")
    p = sub.add_parser("delta", help="what changed in the graph")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--since", default="HEAD", help="git ref to compare with (default HEAD)")
    group.add_argument("--against", help="another project folder to compare with")
    p.add_argument("--all-edges", action="store_true", help="include untyped references")

    args = parser.parse_args(argv)
    for name in ("json",):
        if not hasattr(args, name):
            setattr(args, name, False)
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
