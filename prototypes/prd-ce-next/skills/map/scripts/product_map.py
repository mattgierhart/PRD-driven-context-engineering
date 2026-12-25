#!/usr/bin/env python3
"""product_map.py: draw the whole product from its records. One page, one report, one JSON file.

Read-only on the records. Python 3.8+ standard library, no model, no network. It reads the graph with the
sibling sot_graph.py, adds the code that names a record in an `@implements` or `@verifies` tag, and sorts
everything into six layers: customers, market, experience, offer, build, and learning. It writes three
generated files into one folder, `product-map/` at the project root unless told otherwise:

  product-map.html     one self-contained page: click a record to see what it rests on, filter, search
  PRODUCT_MAP.md       what the map says: what the most rests on, the weakest points carrying work, plan
                       against code, and what is not recorded yet
  product-graph.json   the nodes and links, for any other tool

  product_map.py                    the project around the current folder
  product_map.py --out docs/map     write somewhere else
  product_map.py --json             also print the summary as JSON

The Markdown records stay the source of truth: edit those, then run this again. The map gives no score
and no verdict. A claim shows the confidence it states; a choice shows the evidence behind it, never a
score of its own. For a go or no-go, run Check.

@implements P6-017 (prototype: the product map, "see your whole product")
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # or Python leaves a __pycache__ beside the script
sys.path.insert(0, str(HERE))
import sot_graph as sg  # noqa: E402  (the copy beside this script)

TEMPLATE = HERE / "map_template.html"
FILES = ("product-map.html", "PRODUCT_MAP.md", "product-graph.json")

LAYERS = (  # key, name, colour on the page
    ("customers", "Customers and evidence", "#b5542a"),
    ("market", "Market and commercial", "#a8842c"),
    ("experience", "Experience", "#7a4f9a"),
    ("offer", "Offer", "#2f6f8f"),
    ("build", "Build", "#3d6b35"),
    ("learning", "Learning and support", "#8a3b5c"),
)
TYPE_LAYER = {
    "interview": "customers", "observation": "customers", "problem": "customers", "pattern": "customers",
    "hypothesis": "customers",
    "competitor": "market", "landscape": "market", "rule": "market",
    "persona": "experience", "journey": "experience",
    "value": "offer", "feature": "offer",
    "decision": "build", "epic": "build", "test": "build",
    "metric": "learning", "feedback": "learning", "reading": "learning", "opportunity": "learning",
    "lesson": "learning",
}
# Records an older project wrote before it had a Type, placed by the file their prefix belongs to.
PREFIX_LAYER = {
    "CFD": "customers", "BR": "market", "GTM": "market", "RISK": "market", "PER": "experience",
    "UJ": "experience", "SCR": "experience", "DES": "experience", "FEA": "offer", "EPIC": "build",
    "TEST": "build", "TECH": "build", "ARC": "build", "API": "build", "DBT": "build", "ENV": "build",
    "DEP": "build", "SEC": "build", "KPI": "learning", "RUN": "learning", "MON": "learning", "LL": "learning",
}


def pricing_verb() -> Optional[str]:
    """Decide writes a price once its rules know the Pricing kind (the pricing playbook); before that, nobody."""
    return "decide" if "Pricing" in getattr(sg, "RULE_KINDS", ()) else None


# What a whole product records in each layer, and the verb that writes it. None: this release has no
# record type for it, so the map shows the hole and nothing but a note can fill it yet.
EXPECTED: Tuple[Tuple[str, str, Optional[str]], ...] = (
    ("customers", "interview", "explore"), ("customers", "problem", "explore"),
    ("market", "competitor", "explore"), ("market", "landscape", "explore"),
    ("market", "product type", "decide"), ("market", "target", "decide"),
    ("market", "pricing", pricing_verb()), ("market", "positioning", None),
    ("experience", "persona", "shape"), ("experience", "journey", "shape"), ("experience", "screen", None),
    ("offer", "value", "shape"), ("offer", "feature", "shape"),
    ("build", "epic", "build"), ("build", "test", "build"), ("build", "code", "build"),
    ("learning", "metric", "shape"), ("learning", "reading", "learn"), ("learning", "feedback", "learn"),
    ("learning", "support", "learn"),
)
# The direction of "rests on", as Check's findings read it: with these the source rests on the target...
RESTS_ON_TARGET = {"informed-by", "derived-from", "designed-for", "requires", "depends-on",
                   "implements", "enforces", "verifies", "monitors"}
# ...and with these the target rests on the source: the claim, the whole, the limited record.
RESTS_ON_SOURCE = {"supports", "part-of", "constrains"}

CODE_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".go", ".rb", ".java", ".kt", ".rs",
                 ".swift", ".cs", ".php", ".c", ".cc", ".cpp", ".h", ".hpp", ".scala", ".sh", ".sql",
                 ".vue", ".svelte", ".dart", ".ex", ".exs"}
SKIP_DIRS = {"node_modules", "vendor", "dist", "target", "coverage", "__pycache__", "venv", "env",
             "site-packages", "SoT", "epics", "temp"}
MAX_CODE_FILES, MAX_CODE_BYTES = 20000, 1_000_000
ID = r"[A-Z][A-Z0-9]*-\d+"
TAG = re.compile(rf"@(implements|verifies)\s+({ID}(?:\s*(?:,|and)\s*{ID})*)")
UNIT = re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:(?:public|private|protected|static|final|abstract|"
                  r"pub|async|override)\s+)*(?:def|class|function|func|fn|interface|struct|enum|trait|module)"
                  r"\s+([A-Za-z_$][\w$]*)")


# ----------------------------------------------------------------------------- reading


def type_key(rec: sg.Record) -> str:
    return rec.spec.name.lower() if rec.spec else rec.type


def layer_of(rec: sg.Record) -> str:
    return TYPE_LAYER.get(type_key(rec)) or PREFIX_LAYER.get(rec.prefix, "build")


def project_title(root: Path) -> str:
    prd = root / "PRD.md"
    if prd.is_file():
        for line in prd.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            if line.startswith("# "):
                title = re.sub(r"^\s*PRD\s*[:\-]\s*", "", line[2:].strip())
                title = re.sub(r"\s*[:\-]\s*(?:product requirements|PRD)\s*$", "", title, flags=re.I)
                if title:
                    return title
    return root.name or "Product"


def code_files(root: Path, skip: Iterable[Path]) -> Tuple[List[Path], bool]:
    """Source files under the root, leaving out hidden, vendored and generated folders. True if cut short."""
    skip = {p.resolve() for p in skip}
    found: List[Path] = []
    for here, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS
                         and (Path(here) / d).resolve() not in skip)
        for name in sorted(names):
            path = Path(here) / name
            if path.suffix in CODE_SUFFIXES and not path.is_symlink():
                found.append(path)
                if len(found) >= MAX_CODE_FILES:
                    return found, True
    return found, False


def unit_name(lines: List[str], at: int) -> Optional[str]:
    """The unit a tag sits on: the next definition within three lines (past decorators and comments), or
    the definition just above it (a tag inside a docstring). None: the tag speaks for the whole file."""
    for line in lines[at + 1:at + 4]:
        found = UNIT.match(line)
        if found:
            return found.group(1)
    for line in reversed(lines[max(0, at - 2):at]):
        found = UNIT.match(line)
        if found:
            return found.group(1)
    return None


def code_units(root: Path, skip: Iterable[Path]) -> Tuple[List[dict], bool]:
    """One unit per tagged function, class or file, with the IDs it implements or verifies."""
    files, cut = code_files(root, skip)
    units: Dict[str, dict] = {}
    for path in files:
        try:
            if path.stat().st_size > MAX_CODE_BYTES:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if "@implements" not in text and "@verifies" not in text:
            continue
        rel = path.relative_to(root).as_posix()
        lines = text.splitlines()
        for n, line in enumerate(lines):
            for tag in TAG.finditer(line):
                name = unit_name(lines, n)
                key = f"code:{rel}#{name}" if name else f"code:{rel}"
                unit = units.setdefault(key, {"id": key, "name": name or rel, "file": rel, "line": n + 1,
                                              "tags": []})
                for target in re.findall(ID, tag.group(2)):
                    if (tag.group(1), target) not in unit["tags"]:
                        unit["tags"].append((tag.group(1), target))
    return [units[k] for k in sorted(units)], cut


# ----------------------------------------------------------------------------- the map


def rest_edges(links: Iterable[dict]) -> Iterable[Tuple[str, str]]:
    """(record that rests, record it rests on) for every typed link that says so."""
    for link in links:
        if not link["typed"]:
            continue
        if link["predicate"] in RESTS_ON_TARGET:
            yield link["source"], link["target"]
        elif link["predicate"] in RESTS_ON_SOURCE:
            yield link["target"], link["source"]


def dependents(live: Set[str], links: List[dict]) -> Dict[str, Set[str]]:
    """Every live record or code unit that rests on each one, directly or through others."""
    resting_on: Dict[str, Set[str]] = defaultdict(set)
    for leaner, base in rest_edges(links):
        if leaner in live and base in live and leaner != base:
            resting_on[base].add(leaner)
    out: Dict[str, Set[str]] = {}
    for rid in live:
        seen: Set[str] = set()
        todo = list(resting_on.get(rid, ()))
        while todo:
            nxt = todo.pop()
            if nxt not in seen and nxt != rid:
                seen.add(nxt)
                todo.extend(resting_on.get(nxt, ()))
        out[rid] = seen
    return out


def present(label: str, graph: sg.Graph, live: List[sg.Record], has_code: bool) -> bool:
    if label == "code":
        return has_code
    if label in ("product type", "target", "pricing"):
        return any(type_key(r) == "rule" and (r.value("kind") or "").lower() == label for r in live)
    if label == "support":
        return any(type_key(r) == "feedback" and r.value("channel") == "Support" for r in live)
    if label == "screen":
        return any(r.prefix == "SCR" or r.type == "screen" for r in live)
    if label == "positioning":
        return any(r.prefix == "GTM" or r.type == "positioning" for r in live)
    return any(type_key(r) == label for r in live)


def build_map(root: Path, out_dir: Optional[Path] = None, title: Optional[str] = None) -> dict:
    graph = sg.load_graph(root)
    records = graph.records
    live = [r for r in records.values() if r.active]
    nodes: Dict[str, dict] = {}
    for rec in records.values():
        node = {"id": rec.id, "title": rec.title, "type": type_key(rec) or rec.prefix.lower(),
                "layer": layer_of(rec), "status": rec.status or "", "kind": rec.kind or "",
                "active": rec.active, "file": rec.file, "line": rec.line,
                "next": rec.fields.get("next_target", "")}
        if rec.kind in ("evidence", "claim") and rec.confidence is not None:
            node["confidence"] = rec.confidence  # only evidence and claims carry a score
            earned = sg.earned(graph, rec)
            if earned and earned[0] < rec.confidence:
                node["earned"] = earned[0]
        elif rec.kind in sg.CHOICES:
            node["behind"] = sg.behind_words(graph, rec)  # a choice shows what stands behind it
        nodes[rec.id] = node

    links: Dict[Tuple[str, str], dict] = {}
    for e in graph.edges:
        if e.source in nodes and e.target in nodes and e.source != e.target:
            key = (e.source, e.target)
            if key not in links or (e.typed and not links[key]["typed"]):
                links[key] = {"source": e.source, "target": e.target, "predicate": e.predicate, "typed": e.typed}

    units, cut = code_units(root, [out_dir] if out_dir else [])
    unknown: List[dict] = []
    for unit in units:
        nodes[unit["id"]] = {"id": unit["id"], "title": unit["name"], "type": "code", "layer": "build",
                             "status": "code", "kind": "code", "active": True, "file": unit["file"],
                             "line": unit["line"], "next": ""}
        for predicate, target in unit["tags"]:
            if target in records:
                links[(unit["id"], target)] = {"source": unit["id"], "target": target, "predicate": predicate,
                                               "typed": True}
            else:
                unknown.append({"file": unit["file"], "line": unit["line"], "id": target})

    link_list = sorted(links.values(), key=lambda l: (l["source"], l["target"]))
    live_ids = {r.id for r in live} | {u["id"] for u in units}
    resting = dependents(live_ids, link_list)
    degree: Dict[str, int] = defaultdict(int)  # typed links only: a mention is not a relationship
    for link in link_list:
        if link["typed"]:
            degree[link["source"]] += 1
            degree[link["target"]] += 1
    for node in nodes.values():
        node["links"] = degree[node["id"]]
        node["rests"] = len(resting.get(node["id"], ()))

    order = {key: i for i, (key, _, _) in enumerate(LAYERS)}
    node_list = sorted(nodes.values(), key=lambda n: (order[n["layer"]], n["type"] == "code", n["id"]))
    summary = summarize(graph, live, node_list, link_list, units, unknown, cut)
    return {"title": title or project_title(root),
            "layers": [{"key": k, "name": n, "color": c} for k, n, c in LAYERS],
            "nodes": node_list, "links": link_list, "summary": summary}


def summarize(graph: sg.Graph, live: List[sg.Record], nodes: List[dict], links: List[dict],
              units: List[dict], unknown: List[dict], cut: bool) -> dict:
    by_id = {n["id"]: n for n in nodes}
    records = [n for n in nodes if n["active"] and n["type"] != "code"]
    ranked = sorted(records, key=lambda n: (-n["links"], n["id"]))
    hubs = [n["id"] for n in ranked if n["links"]][:5]
    claims = sorted((n for n in records if "confidence" in n and n["rests"]),
                    key=lambda n: (n.get("earned", n["confidence"]), -n["rests"], n["id"]))
    choices = []
    for n in records:
        if "behind" in n and n["rests"]:
            found = sg.evidence_behind(graph, graph.records[n["id"]])
            choices.append(((found[0] if found else 0), -n["rests"], n["id"]))
    implemented = {l["target"] for l in links if l["predicate"] == "implements" and by_id[l["source"]]["type"] == "code"}
    verified = {l["target"] for l in links if l["predicate"] == "verifies"}
    tests = any(n["type"] == "test" for n in records) or any(l["predicate"] == "verifies" for l in links)
    features = [n["id"] for n in records if n["type"] == "feature"]
    journeys = [n["id"] for n in records if n["type"] == "journey"]
    findings = [f for f in sg.check_graph(graph) if f.severity in ("error", "warn")]
    findings.sort(key=lambda f: (f.severity != "error", f.id, f.rule))
    missing = [{"layer": layer, "label": label, "verb": verb} for layer, label, verb in EXPECTED
               if not present(label, graph, live, bool(units))]
    counts = {key: sum(1 for n in nodes if n["layer"] == key and n["active"]) for key, _, _ in LAYERS}
    return {
        "records": len(records), "links": len(links), "code_units": len(units),
        "code_scan_cut_short": cut,
        "proposed": sorted(n["id"] for n in records if n["status"] == "proposed"),
        "layers": counts,
        "hubs": hubs,
        "weak_claims": [n["id"] for n in claims[:5]],
        "thin_choices": [rid for _, _, rid in sorted(choices)[:3]],
        "features_without_code": [i for i in features if i not in implemented] if units else [],
        "untested": [i for i in features + journeys if i not in verified] if tests else [],
        "no_code_yet": not units, "no_tests_yet": not tests,
        "plan_started": bool(features or journeys or units),  # until then, plan against code says nothing
        "code_names_unknown": unknown,
        "errors": sum(1 for f in findings if f.severity == "error"),
        "warnings": sum(1 for f in findings if f.severity == "warn"),
        "findings": [{"severity": f.severity, "id": f.id, "rule": f.rule, "message": f.message}
                     for f in findings[:8]],
        "missing": missing,
    }


# ----------------------------------------------------------------------------- writing


def count(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def resting(n: int) -> str:
    return "1 record rests on it" if n == 1 else f"{n} records rest on it"


def describe(node: dict) -> str:
    if "confidence" in node:
        earned = f", earns {node['earned']}/5" if "earned" in node else ""
        return f"states {node['confidence']}/5{earned}"
    return node.get("behind") or node["type"]


def and_list(words: List[str]) -> str:
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def report(data: dict) -> str:
    s, by_id = data["summary"], {n["id"]: n for n in data["nodes"]}
    name = lambda rid: f"**{rid}** {by_id[rid]['title']}"  # noqa: E731
    out = [f"# {data['title']}: product map", "",
           f"{count(s['records'], 'record')}, {count(s['links'], 'link')} and {count(s['code_units'], 'tagged code unit')} "
           f"in six layers. {count(len(s['proposed']), 'record')} still Proposed, waiting for a person's yes.", "",
           "Generated from the Markdown records by `product_map.py`. Edit the records, not this file, then run it "
           "again. It gives no score and no verdict: for a go or no-go, run Check.", ""]
    if not s["records"]:
        out += ["No records yet, so the map shows only what is not recorded. Explore writes the first ones.", ""]
    out += ["## By layer", "", "| Layer | Records |", "|---|---|"]
    out += [f"| {layer} | {s['layers'][key]} |" for key, layer, _ in LAYERS]
    if s["hubs"]:
        out += ["", "## The centre of the map", "", "The records with the most typed links.", ""]
        out += [f"- {name(i)}: {count(by_id[i]['links'], 'link')}"
                + (f", and {resting(by_id[i]['rests'])}" if by_id[i]["rests"] else "") for i in s["hubs"]]
    if s["weak_claims"] or s["thin_choices"]:
        out += ["", "## Weakest points carrying work", ""]
        out += ["Low scores carrying the most, counting everything that rests on them through other records.", ""]
        out += [f"- {name(i)}: {describe(by_id[i])}, and {resting(by_id[i]['rests'])}" for i in s["weak_claims"]]
        out += [f"- {name(i)}: a choice, {describe(by_id[i])}; {resting(by_id[i]['rests'])}" for i in s["thin_choices"]]
    planned = s["plan_started"]
    if planned:
        out += ["", "## Plan against code", ""]
    if planned and s["no_code_yet"]:
        out.append("- No code names a record yet. A unit tagged `@implements <ID>` joins the map.")
    out += [f"- Feature no code implements yet: {name(i)}" for i in s["features_without_code"]]
    if planned and s["no_tests_yet"]:
        out.append("- No test verifies a feature or journey yet.")
    out += [f"- No test verifies {name(i)}" for i in s["untested"]]
    out += [f"- `{u['file']}` line {u['line']} names {u['id']}, which no record holds"
            for u in s["code_names_unknown"]]
    if s["code_scan_cut_short"]:
        out.append(f"- The code scan stopped at {MAX_CODE_FILES} files; the rest is not on the map.")
    if s["errors"] or s["warnings"]:
        out += ["", "## What the graph check found", "",
                f"{count(s['errors'], 'error')} and {count(s['warnings'], 'warning')}. Check says what they mean "
                "for the next move. The first few:", ""]
        out += [f"- [{f['severity']}] {f['id']} {f['rule']}: {f['message']}" for f in s["findings"]]
    if s["missing"]:
        out += ["", "## Not recorded yet", ""]
        for key, layer, _ in LAYERS:
            groups: Dict[str, List[str]] = defaultdict(list)
            for m in s["missing"]:
                if m["layer"] == key:
                    groups[m["verb"].capitalize() + " writes it" if m["verb"] else "no record type yet"].append(m["label"])
            if groups:
                out.append(f"- {layer}: " + "; ".join(f"{and_list(labels)} ({who})" for who, labels in groups.items()))
    nexts = [i for i in s["weak_claims"] if by_id[i]["next"]][:3]
    if nexts:
        out += ["", "## Next targets on the weakest claims", ""]
        out += [f"- {i}: {by_id[i]['next']}" for i in nexts]
    return "\n".join(out) + "\n"


def page(data: dict) -> str:
    """The template with the data in it. Every `<` is escaped, so no record title can close the script."""
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    template = TEMPLATE.read_text(encoding="utf-8")
    if "/*DATA*/null" not in template:
        raise RuntimeError(f"{TEMPLATE.name} has lost its /*DATA*/null placeholder")
    return template.replace("/*DATA*/null", payload, 1)


def write(data: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "product-map.html").write_text(page(data), encoding="utf-8")
    (out_dir / "PRODUCT_MAP.md").write_text(report(data), encoding="utf-8")
    (out_dir / "product-graph.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                                                encoding="utf-8")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="product_map.py", description=__doc__.split("\n\n")[0])
    parser.add_argument("--repo", help="project root (default: nearest folder with SoT/ or PRD.md)")
    parser.add_argument("--out", help="folder for the three files (default: product-map/ in the project root)")
    parser.add_argument("--title", help="name on the map (default: the first heading of PRD.md)")
    parser.add_argument("--json", action="store_true", help="also print the summary as JSON")
    args = parser.parse_args(argv)
    root = Path(args.repo).resolve() if args.repo else sg.find_root(Path.cwd())
    if not root.is_dir():
        print(f"error: no folder at {root}", file=sys.stderr)
        return 2
    out_dir = (Path(args.out) if args.out else root / "product-map").resolve()
    if out_dir == root or root / "SoT" in (out_dir, *out_dir.parents):
        print(f"error: {out_dir} would put generated files among the records; pick another --out", file=sys.stderr)
        return 2
    if out_dir.exists() and not out_dir.is_dir():
        print(f"error: {out_dir} is a file, not a folder", file=sys.stderr)
        return 2
    data = build_map(root, out_dir, args.title)
    write(data, out_dir)
    s = data["summary"]
    shown = out_dir.relative_to(root).as_posix() if root in out_dir.parents else str(out_dir)
    print(f"Product map: {s['records']} records, {s['links']} links, {s['code_units']} tagged code units")
    print(f"  {shown}/product-map.html    open it in a browser; it needs no server")
    print(f"  {shown}/PRODUCT_MAP.md      what the map says")
    print(f"  {shown}/product-graph.json  the nodes and links")
    if not s["records"]:
        print("No records yet: the map shows only what is not recorded.")
    print("Nothing in the records was changed.")
    if args.json:
        print(json.dumps(s, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
