"""A small, healthy six-verb graph the tests can bend one record at a time.

`HEALTHY` holds one or more well-formed records of every type. `write_graph` renders records into
the files that own their prefixes, so parsing and homes are exercised too. Verb tests may reuse it.
"""
from __future__ import annotations

import copy
import importlib.util
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

PLUGIN = Path(__file__).resolve().parent.parent
SCRIPT = PLUGIN / "shared" / "scripts" / "sot_graph.py"
AFTER = PLUGIN / "examples" / "signage" / "after"

spec = importlib.util.spec_from_file_location("shared_sot_graph", SCRIPT)
sg = importlib.util.module_from_spec(spec)
sys.modules["shared_sot_graph"] = sg
spec.loader.exec_module(sg)


def _record(rtype: Optional[str], links: List[str], **fields) -> dict:
    base = {"Type": rtype, "Status": "Proposed", "Confidence": "2/5 (basis)", "Source": "test, 2026-12-10"}
    base.update({k.replace("_", " "): v for k, v in fields.items()})
    return {"fields": {k: v for k, v in base.items() if v is not None}, "links": links, "sections": {}}


def _choice(rtype: str, links: List[str], **fields) -> dict:
    """A choice or a design. It has no score: the script shows the evidence behind it."""
    return _record(rtype, links, Confidence=None, **fields)


def _evidence(n: int) -> dict:
    return _record("Observation", ["supports → CFD-001"], Confidence="3/5 (specific)", Evidence_Tier="2",
                   Next_Target="more")


_ROOM = dict(Reversibility="Easy", Review_Trigger="On 2027-03-01")
FOR_WHOM = "designed-for → BR-002"  # the Target rule, which every Shape record names

HEALTHY: Dict[str, dict] = {
    "PER-001": _choice("Persona", ["informed-by → CFD-002, CFD-003", FOR_WHOM]),
    "CFD-001": _record("Problem", [], Next_Target="more", Who="a", Pain="b", Cost="c", Why_Now="d",
                       What_Is_Impossible="e"),
    "CFD-002": _evidence(2),
    "CFD-003": _evidence(3),
    "CFD-013": _record("Value", ["derived-from → CFD-001", "supported-by → CFD-002, CFD-003", FOR_WHOM],
                       Next_Target="more", Framing="Negative Removal", Value_Unit="minutes a week",
                       Desire_Tier="3 (asked for it)"),
    "KPI-001": _choice("Metric", ["informed-by → CFD-002, CFD-003", FOR_WHOM], Baseline="90", Target="5",
                       Window="30 days", Kill_Threshold="above 30", Feeds_Decision="keep building or stop"),
    "FEA-001": _choice("Feature", ["derived-from → CFD-013", "designed-for → KPI-001", FOR_WHOM],
                       Class="Outcome", Priority="P0"),
    "UJ-001": _choice("Journey", ["designed-for → PER-001, KPI-001", "requires → FEA-001",
                                  "derived-from → CFD-013", FOR_WHOM],
                      Kind="Core", Trigger="a price changes", Value_Moment="every screen shows it"),
    "BR-001": _choice("Rule", ["informed-by → CFD-001", "constrains → FEA-001"], Kind="Product Type", **_ROOM),
    "BR-002": _choice("Rule", ["informed-by → CFD-001"], Kind="Target", **_ROOM),
    "TECH-001": _choice("Decision", ["informed-by → CFD-002, CFD-003, BR-001"], Kind="Reuse", **_ROOM),
    "EPIC-01": _record("Epic", ["implements → FEA-001, UJ-001"], Status=None, Confidence=None,
                       Source=None, State="In Progress", Goal="One sentence."),
    "TEST-001": _record("Test", ["verifies → FEA-001"], Confidence=None, Source=None, Kind="Journey",
                        Result="Not run"),
    "TEST-002": _record("Test", ["verifies → UJ-001"], Confidence=None, Source=None, Kind="Manual",
                        Result="Not run"),
    "CFD-015": _record("Reading", ["monitors → KPI-001", "supports → CFD-013"], Evidence_Tier="1",
                       Value="4 minutes", Window="3 weeks", Against_Target="Too early (9 days to run)", Next_Target="more"),
    "CFD-016": _record("Feedback", ["supports → CFD-018"], Evidence_Tier="3", Channel="Support (email)",
                       Disposition="Watch", Next_Target="more"),
    "CFD-018": _record("Opportunity", ["supported-by → CFD-016, CFD-002", "designed-for → KPI-001"],
                       Next_Target="more"),
    "LL-001": _record("Lesson", ["derived-from → EPIC-01"], Confidence=None, Rule="do this", Why="that",
                      How_To_Apply="then", Verified="2027-02-01"),
}
HEALTHY["FEA-001"]["sections"]["Done When"] = "Every screen shows the change."
HEALTHY["UJ-001"]["sections"]["Steps"] = "1. Open.\n2. Publish."
HEALTHY["TEST-001"]["sections"]["Scenario"] = "Given, when, then."
HEALTHY["TEST-002"]["sections"]["Scenario"] = "Given, when, then."
HEALTHY["EPIC-01"]["sections"]["Session State"] = "Next: write TEST-001."
for _rid in ("BR-001", "BR-002", "TECH-001"):
    HEALTHY[_rid]["sections"]["Options"] = "This, or nothing."


def bend(rid: str, links: Optional[List[str]] = None, drop: str = "", **fields) -> Dict[str, dict]:
    """The healthy graph with one record changed: replace its links, drop or set fields."""
    graph = copy.deepcopy(HEALTHY)
    rec = graph.setdefault(rid, {"fields": {}, "links": [], "sections": {}})
    if links is not None:
        rec["links"] = links
    rec["fields"].pop(drop, None)
    rec["sections"].pop(drop, None)
    rec["fields"].update({k.replace("_", " "): v for k, v in fields.items()})
    return graph


def render(rid: str, data: dict) -> str:
    epic = rid.startswith("EPIC-")
    lines = [f"{'#' if epic else '##'} {rid} | Title of {rid}", ""]
    lines += [f"- **{k}:** {v}" for k, v in data["fields"].items()]
    for name, text in data["sections"].items():
        lines += ["", f"{'##' if epic else '###'} {name}", "", text]
    if data["links"]:
        lines += ["", "### Relationships", ""] + [f"- `{link}`" for link in data["links"]]
    return "\n".join(lines) + "\n\n"


def write_graph(root: Path, records: Dict[str, dict]) -> Path:
    files: Dict[str, str] = {}
    for rid, data in records.items():
        home = sg.HOMES[rid.split("-")[0]]
        home = f"{home}{rid}-slug.md" if home.endswith("/") else home
        files[home] = files.get(home, "") + render(rid, data)
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def check(root: Path, *ids: str):
    return sg.check_graph(sg.load_graph(root), set(ids) or None)


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), "-c", "user.email=t@example.com", "-c", "user.name=t", *args],
                          check=True, capture_output=True, text=True).stdout
