"""Every worked example in a playbook must pass `check` when added to the signage graph.

For each `skills/*/playbooks/*.md` (and the protocol itself), the records in fenced ```markdown
blocks are written into a copy of examples/signage/after, in the file that owns their prefix. A
record with an ID that is already there replaces it. An ID that only another verb's playbook writes
gets an empty stand-in, which counts for nothing. Any error on an added record fails the test, and so
does a Confidence line on a choice.

@verifies P6-015 (prototype: worked examples obey the protocol they teach)
"""
from __future__ import annotations

import re
import shutil
import textwrap
from pathlib import Path
from typing import List, Tuple

import pytest

from graph_helpers import AFTER, PLUGIN, sg

SOURCES = sorted((PLUGIN / "skills").glob("*/playbooks/*.md")) + [PLUGIN / "shared" / "graph-protocol.md"]
FENCE = re.compile(r"^[ \t]*(`{3,})markdown[^\n]*\n(.*?)^[ \t]*\1`*[ \t]*$", re.M | re.S)


def cut(lines: List[str]) -> Tuple[List[str], List[Tuple[str, str]]]:
    """Split lines into (everything else, [(ID, record text)])."""
    rest: List[str] = []
    records: List[Tuple[str, List[str]]] = []
    level = 0
    for line in lines:
        rec, head = sg.RECORD_HEADING_RE.match(line), sg.HEADING_RE.match(line)
        if rec:
            level = len(rec.group(1))
            records.append((rec.group(2), [line]))
        elif level and not (head and len(head.group(1)) <= level):
            records[-1][1].append(line)
        else:
            level = 0
            rest.append(line)
    return rest, [(rid, "\n".join(body).strip()) for rid, body in records]


def records_in(markdown: str) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for match in FENCE.finditer(markdown):
        lines = textwrap.dedent(match.group(2)).splitlines()
        epic = next((m for m in map(sg.EPIC_HEADING_RE.match, lines) if m), None)
        out += [(epic.group(1), "\n".join(lines))] if epic else cut(lines)[1]
    return out


def add_record(project: Path, rid: str, text: str) -> None:
    home = sg.id_home(sg.load_graph(project), rid.rsplit("-", 1)[0])
    assert home, f"{rid}: no home for this prefix"
    path = project / home
    if home.endswith("/"):
        path.mkdir(parents=True, exist_ok=True)
        for old in path.glob(f"{rid}*.md"):
            old.unlink()
        (path / f"{rid}-example.md").write_text(text + "\n", encoding="utf-8")
        return
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("---\ntemplate_state: active\n---\n\n# Example\n", encoding="utf-8")
    rest, records = cut(path.read_text(encoding="utf-8").splitlines())
    kept = [body for old, body in records if old != rid] + [text]
    path.write_text("\n".join(rest).rstrip() + "\n\n" + "\n\n".join(kept) + "\n", encoding="utf-8")


def add_stand_ins(project: Path, ids: List[str]) -> None:
    graph = sg.load_graph(project)
    for rid in sorted({i for e in graph.edges if e.typed and e.authored_in in ids
                       for i in (e.source, e.target)} - set(graph.records)):
        add_record(project, rid, f"{'#' if rid.startswith('EPIC-') else '##'} {rid} | Stand-in\n\n"
                                 "- **Evidence Tier:** 5")


def problems(project: Path, ids: List[str]) -> List[str]:
    add_stand_ins(project, ids)
    graph = sg.load_graph(project)
    out = [f"{f.id} {f.rule}: {f.message}" for f in sg.check_graph(graph, set(ids)) if f.severity == "error" or f.rule == "choice-scored"]
    # Without a registered Type the checks above do not run, so an example must have one.
    return out + [f"{i}: `Type` is not one the protocol lists for {graph.records[i].prefix}" for i in ids
                  if i in graph.records and graph.records[i].prefix in sg.TYPED_PREFIXES
                  and not graph.records[i].spec]


def example_problems(markdown: str, project: Path) -> List[str]:
    shutil.copytree(AFTER, project)
    out: List[str] = []
    added: List[str] = []
    for rid, text in records_in(markdown):
        if rid in added:  # a later version of the same record: judge the earlier one first
            out += problems(project, added)
        else:
            added.append(rid)
        add_record(project, rid, text)
    return out + (problems(project, added) if added else [])


@pytest.mark.parametrize("path", SOURCES, ids=lambda p: "/".join(p.relative_to(PLUGIN).parts[-3:]))
def test_worked_examples_pass_check(path, tmp_path):
    assert example_problems(path.read_text(encoding="utf-8"), tmp_path / "signage") == []


GOOD = """Story.

```markdown
## BR-001 | We undercut chain-priced tools for small venues

- **Type:** Rule
- **Kind:** Product Type
- **Status:** Proposed
- **Source:** Decide session, 2026-12-15

### Relationships

- `informed-by → CFD-012`

## KPI-001 | Minutes to update every screen

- **Type:** Metric
- **Status:** Proposed
- **Source:** Shape session, 2026-12-16
- `informed-by → CFD-004`
```
"""


def test_the_harness_reads_every_home_and_catches_errors(tmp_path):
    assert [rid for rid, _ in records_in(GOOD)] == ["BR-001", "KPI-001"]
    assert example_problems(GOOD, tmp_path / "good") == []
    assert (tmp_path / "good" / "README.md").is_file()
    claim = GOOD + ("\n```markdown\n## CFD-030 | Nobody checks the screens\n\n- **Type:** Problem\n- **Status:** Proposed\n"
                    "- **Confidence:** 4/5 (one interview)\n- **Source:** Explore session, 2026-12-16\n"
                    "- **Next Target:** 5/5: watch five venues\n- `supported-by → CFD-004`\n```\n")
    over = example_problems(claim, tmp_path / "over")
    assert len(over) == 1 and over[0].startswith("CFD-030 over-claimed")
    typo = example_problems(GOOD.replace("** Metric", "** Metrik"), tmp_path / "typo")
    assert typo == ["KPI-001: `Type` is not one the protocol lists for KPI"]


def test_a_stand_in_satisfies_a_link_but_counts_for_nothing(tmp_path):
    reading = GOOD.replace("`informed-by → CFD-004`", "`informed-by → CFD-901, CFD-902`")
    assert example_problems(reading, tmp_path / "links") == []
    graph = sg.load_graph(tmp_path / "links")
    assert sg.behind_words(graph, graph.records["KPI-001"]) == "no evidence behind it"


def test_a_choice_with_a_score_is_a_problem(tmp_path):
    scored = GOOD.replace("- **Kind:**", "- **Confidence:** 2/5 (two records)\n- **Kind:**", 1)
    assert [p.split(":")[0] for p in example_problems(scored, tmp_path / "x")] == ["BR-001 choice-scored"]


def test_the_harness_replaces_a_record_and_judges_every_version(tmp_path):
    accepted = GOOD.replace("Proposed", "Accepted", 1)
    out = example_problems(accepted + GOOD, tmp_path / "twice")
    assert out and all("unsigned-acceptance" in p for p in out)
    add_record(tmp_path / "twice", "CFD-006", "## CFD-006 | Replaced\n\n- **Type:** Interview")
    graph = sg.load_graph(tmp_path / "twice")
    assert graph.records["CFD-006"].title == "Replaced" and not graph.duplicates
    assert "CFD-007" in graph.records and len(graph.records) == 15
