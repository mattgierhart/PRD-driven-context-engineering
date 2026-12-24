"""What the script does with careless, older and hostile input: nothing is dropped, raised or passed
without a word. Each test is a way a reviewer once got a wrong answer out of sot_graph.py.

@verifies P6-015 (prototype: the shared script reads real files safely)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

import pytest

from graph_helpers import HEALTHY, SCRIPT, bend, check, git, run, sg, write_graph

FEEDBACK, RULES, STORIES = "SoT/SoT.customer_feedback.md", "SoT/SoT.BUSINESS_RULES.md", "SoT/SoT.USER_JOURNEYS.md"


def rec(rid, rtype="Observation", conf="3/5", status="Proposed", tier=2, links=(), extra=""):
    """One record; `links` are written as given, so a test can misspell them."""
    fields = "- **Who:** a\n- **Pain:** b\n- **Cost:** c\n- **Why Now:** d\n- **What Is Impossible:** e\n"
    return (f"## {rid} | Title\n\n- **Type:** {rtype}\n- **Status:** {status}\n- **Confidence:** {conf}\n"
            f"- **Source:** x\n- **Next Target:** y\n- **Evidence Tier:** {tier}\n"
            + (fields if rtype == "Problem" else "") + extra
            + ("\n### Relationships\n\n" + "".join(f"- {link}\n" for link in links) if links else "") + "\n")


def project(root, **files):
    """Write files given as FEEDBACK=text and so on; other paths go in `more`."""
    for rel, text in {**{globals()[k]: v for k, v in files.items() if k != "more"}, **files.get("more", {})}.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def rules(root, *ids):
    """{(ID, rule)} for every finding worth more than an info line."""
    return {(f.id, f.rule) for f in check(root, *ids) if f.severity != "info"}


def next_id(root, prefix):
    return json.loads(run("--repo", str(root), "--json", "next-id", prefix).stdout)


# ----------------------------------------------------------------------------- earned confidence


def ceiling(root, rid):
    graph = sg.load_graph(root)
    return sg.earned(graph, graph.records[rid])


SUPPORT_1 = ["`supports → CFD-001`"]


def test_claims_cannot_raise_each_other(tmp_path):
    everyone = "`supports → " + ", ".join(f"CFD-00{i}" for i in range(1, 7)) + "`"
    ring = "".join(rec(f"CFD-00{i}", "Hypothesis", "5/5", links=[everyone]) for i in range(1, 7))
    found = rules(project(tmp_path / "ring", FEEDBACK=ring))
    assert {(f"CFD-00{i}", "over-claimed") for i in range(1, 7)} <= found
    fed = ring + rec("CFD-010", links=SUPPORT_1)  # one real record must not echo round the ring
    root = project(tmp_path / "fed", FEEDBACK=fed)
    assert [ceiling(root, f"CFD-00{i}")[0] for i in range(1, 7)] == [1] * 6


def test_only_evidence_and_grounded_claims_support_a_claim(tmp_path):
    body = rec("CFD-001", "Problem", "1/5") + "".join(rec(f"CFD-00{i}", links=["`supports → CFD-005`"]) for i in (2, 3, 4))
    body += rec("CFD-005", "Pattern", "5/5", links=SUPPORT_1)      # earned 3/5, whatever it states
    body += rec("CFD-006", "Hypothesis", "5/5", links=SUPPORT_1)   # rests on nothing
    features = "".join(rec(f"FEA-00{i}", "Feature", "5/5", links=SUPPORT_1) for i in (1, 2, 3))
    graph = sg.load_graph(project(tmp_path, FEEDBACK=body, more={"PRD.md": features}))
    counted = sg.weigh(graph)["CFD-001"].counted
    assert [(r.id, brings) for r, brings in counted] == [("CFD-005", 3)]
    assert "not counted: CFD-006, FEA-001, FEA-002, FEA-003" in sg.earned(graph, graph.records["CFD-001"])[1]


def test_a_claim_does_not_support_itself(tmp_path):
    body = rec("CFD-001", "Problem", "2/5", links=SUPPORT_1) + rec("CFD-002", links=SUPPORT_1)
    assert ("CFD-001", "over-claimed") in rules(project(tmp_path, FEEDBACK=body))


def test_speculation_counts_for_nothing(tmp_path):
    guesses = "".join(rec(f"CFD-00{i}", conf="5/5", tier=5, links=SUPPORT_1) for i in (2, 3, 4))
    root = project(tmp_path / "claim", FEEDBACK=rec("CFD-001", "Problem", "3/5") + guesses)
    assert {("CFD-001", "over-claimed"), ("CFD-001", "unsupported-claim")} <= rules(root)
    graph = bend("BR-001", links=["informed-by → CFD-030, CFD-031"])
    for rid in ("CFD-030", "CFD-031"):
        graph[rid] = bend("CFD-002", Evidence_Tier="5")["CFD-002"]
    loaded = sg.load_graph(write_graph(tmp_path / "rule", graph))
    assert sg.behind_words(loaded, loaded.records["BR-001"]) == "no evidence behind it"


@pytest.mark.parametrize("tiers,earned", [((4, 4, 4, 4, 4), 3), ((2, 4, 4, 4, 4), 3), ((2, 1, 4, 4, 4), 5)])
def test_five_of_five_needs_two_records_of_money_or_a_workaround(tmp_path, tiers, earned):
    body = rec("CFD-001", "Problem", "1/5")
    body += "".join(rec(f"CFD-01{n}", conf="5/5" if n == 4 else "3/5", tier=t, links=SUPPORT_1)
                    for n, t in enumerate(tiers))
    assert ceiling(project(tmp_path, FEEDBACK=body), "CFD-001")[0] == earned


@pytest.mark.parametrize("raw", ["9/5", "High", "2.5/5", "4", "4/50", "14/5"])
def test_an_unreadable_score_is_an_error_not_a_silence(tmp_path, raw):
    assert ("CFD-001", "invalid-value") in rules(project(tmp_path, FEEDBACK=rec("CFD-001", conf=raw)))


def test_prose_is_not_a_score(tmp_path):
    body = "## CFD-101: note\n\nRated 4/50 on onboarding, 4/5 on speed.\n\n## CFD-102: note\n\nConfidence: 2/5 (one call)\n"
    records = sg.load_graph(project(tmp_path, FEEDBACK=body)).records
    assert (records["CFD-101"].confidence, records["CFD-102"].confidence) == (None, 2)


# ----------------------------------------------------------------------------- field values


def landscape(tmp_path, line):
    body = rec("CFD-001", "Landscape", "1/5", extra=line + "\n- **Captured:** 2026-12-09\n")
    hits = [f for f in check(project(tmp_path, FEEDBACK=body)) if f.rule == "landscape-quota"]
    return [(f.severity, f.message.partition("Coverage Note: ")[2]) for f in hits]


@pytest.mark.parametrize("line", [
    "- **Coverage Note:** Only two sell to small venues.",
    "- **Coverage Note:** Only two sell\n  to small venues.",
    "- **Coverage Note:** Only two\n  sell to small\nvenues.",
    "- **Coverage Note:**\n  Only two sell to small venues."], ids=["one-line", "wrapped", "lazy", "below"])
def test_a_coverage_note_explains_a_thin_landscape(tmp_path, line):
    assert landscape(tmp_path, line) == [("info", "Only two sell to small venues.")]


@pytest.mark.parametrize("line", [
    "", "- **Coverage Note:**", "- **Coverage Note:**   ", "- **Coverage Note:** -",
    "- **Coverage Note:** <!-- say why fewer exist -->", "- **Coverage Note:**\n\nOnly two, says a paragraph."])
def test_a_blank_coverage_note_does_not_count(tmp_path, line):
    assert landscape(tmp_path, line) == [("warn", "")]


def test_a_wrapped_field_is_read_whole_and_stops_where_the_next_thing_starts(tmp_path):
    body = ("## BR-001 | x\n\n- **Type:** Rule\n- **Decided By:** Founder, 2026-12-15:\n  \"Small venues only,\n"
            "  no chains.\"\n- **Source:** Session of\n  2026-12-15\n  - a note under it\n- **Kind:**\n**Owner**: me\n"
            "- **Basis:** two calls\nConfidence: 2/5 (x)\n- **Review Trigger:** soon\n---\n"
            "- **Next Target:** more\n  informed-by → CFD-001\n- **Reversibility:** Easy\n### Options\n\nThis, or nothing.\n")
    record = sg.load_graph(project(tmp_path, RULES=body)).records["BR-001"]
    assert record.fields == {
        "type": "Rule", "decided_by": 'Founder, 2026-12-15: "Small venues only, no chains."',
        "source": "Session of 2026-12-15", "kind": "", "owner": "me", "basis": "two calls",
        "confidence": "2/5 (x)", "review_trigger": "soon", "next_target": "more", "reversibility": "Easy"}
    assert record.sections == ["Options"] and record.rests_on == ["CFD-001"]


# ----------------------------------------------------------------------------- older records


V1_RULE = ("## BR-095: Free Tier API Rate Limit\n\n**ID**: BR-095\n**Type**: Business Rule (Monetization)\n"
           "**Owner**: Product Team\n**Created**: 2026-01-11\n\n**Decision**: 1,000 requests per day\n")


def test_v1_records_are_never_held_to_the_new_types(tmp_path):
    assert check(project(tmp_path / "rule", RULES=V1_RULE)) == []
    homes = {"CFD": ("Interview", "Feedback", "Value", "Opportunity", "Feature"), "TECH": ("Decision",),
             "TEST": ("Test",), "LL": ("Lesson",), "BR": ("Decision",), "RISK": ("Hypothesis",)}
    body = "".join(f"## {p}-10{n}: x\n\n**Type**: {t}\n\n" for p, types in homes.items() for n, t in enumerate(types))
    body += "## CFD-120: x\n\n**Type:** Value\n\n## RISK-120 | x\n\n- **Type:** Hypothesis\n"
    assert check(project(tmp_path / "all", FEEDBACK=body)) == []
    new = V1_RULE.replace("**Type**: Business Rule (Monetization)", "- **Type:** Business Rule")
    assert ("BR-095", "missing-field") in rules(project(tmp_path / "new", RULES=new))


def test_the_epic_file_wins_over_a_heading_that_lists_it(tmp_path):
    root = project(tmp_path, more={
        "PRD.md": "# PRD\n\n## v0.7 Build Execution\n\n### EPIC-01: Foundations\n\nBuilds the base.\n\n### EPIC-02: Next\n",
        "epics/EPIC-01-foundations.md": "# EPIC-01 Foundations\n\n> **State**: `In Progress`\n\n- BR-001\n"})
    graph = sg.load_graph(root)
    assert sg.check_graph(graph) == []
    assert graph.records["EPIC-01"].status == "in progress" and graph.records["EPIC-01"].file.startswith("epics/")
    assert graph.records["EPIC-02"].file == "PRD.md"  # no file defines it yet


def test_archived_epics_and_epic_frontmatter(tmp_path):
    root = project(tmp_path, more={
        "epics/archive/EPIC-01-old.md": "# EPIC-01 | Old\n\n**State**: Complete\n",
        "epics/EPIC-02-new.md": "---\n# EPIC-01 must finish first\nwork_type: epic\n---\n\n# EPIC-02 | New\n",
        "epics/EPIC-03-lost.md": "# Phone to every screen\n\n**State**: Planned\n"})
    assert set(sg.load_graph(root).records) == {"EPIC-01", "EPIC-02"}
    assert rules(root) == {("EPIC-03", "unreadable-heading")}
    assert next_id(root, "EPIC")["ids"] == ["EPIC-04"]


# ----------------------------------------------------------------------------- links


STEPS = ('Steps:\n  1. Click "Create Report" → FEA-003\n  2. Select data source → FEA-001 (auto-sync)\n'
         "  3. The owner taps Publish → FEA-001\n- Settings -> FEA-002\n")


def test_an_arrow_in_a_sentence_is_prose(tmp_path):
    root = project(tmp_path / "v1", STORIES="## UJ-001: First report\n\n" + STEPS)
    assert check(root) == []
    graph = bend("UJ-001")
    graph["UJ-001"]["sections"]["Steps"] = STEPS + "1. Nothing here supports -> CFD-001 yet."
    loaded = sg.load_graph(write_graph(tmp_path / "new", graph))
    assert loaded.unknown_predicates == []
    assert ("UJ-001", "supports", "CFD-001") not in [e.key() for e in loaded.edges]


@pytest.mark.parametrize("link", ["`rivals → CFD-001`", "rivals → CFD-001", "See `rivals → CFD-001`"])
def test_an_unknown_predicate_where_links_belong_is_an_error(tmp_path, link):
    body = rec("CFD-001", "Problem", "1/5") + rec("CFD-002", links=[link])
    assert ("CFD-002", "unknown-predicate") in rules(project(tmp_path, FEEDBACK=body))


@pytest.mark.parametrize("line", [
    "`supports => CFD-001, CFD-002`", "`supports --> CFD-001`, `supports ⟶ CFD-002`", "supports ➜ CFD-001 and CFD-002",
    "`supports ⇒ CFD-001; CFD-002`", "supports → [CFD-001](x.md#cfd-001), [CFD-002](x.md)", "supports → `CFD-001`, `CFD-002`",
    "Supports → CFD-001 & CFD-002", "`supports → CFD-001,\n  CFD-002`", "**supports →** [CFD-001](x.md), CFD-002"])
def test_near_miss_notation_is_read(tmp_path, line):
    body = rec("CFD-001", "Problem", "1/5") + rec("CFD-002", "Problem", "1/5") + rec("CFD-003", links=[line])
    root = project(tmp_path, FEEDBACK=body)
    assert {e.key() for e in sg.load_graph(root).edges} == {("CFD-003", "supports", f"CFD-00{n}") for n in (1, 2)}
    assert ("CFD-003", "unread-link") not in rules(root)


@pytest.mark.parametrize("line", ["supports CFD-001", "`supports → CFD-002`, but see CFD-001"])
def test_an_id_left_out_of_a_link_is_reported(tmp_path, line):
    body = rec("CFD-001", "Problem", "1/5") + rec("CFD-002", "Problem", "1/5") + rec("CFD-003", links=[line])
    assert ("CFD-003", "unread-link") in rules(project(tmp_path, FEEDBACK=body))


def test_an_epic_link_needs_no_backticks(tmp_path):
    epic = ("# EPIC-01 | X\n\n- **Type:** Epic\n- **State:** Planned\n- **Goal:** g\n\n## Session State\n\nx\n\n"
            "## Context & IDs\n\n- implements → BR-095\n")
    root = project(tmp_path, RULES=V1_RULE, more={"epics/EPIC-01-x.md": epic})
    assert rules(root) == set()


@pytest.mark.parametrize("rid,links,rule", [
    ("FEA-001", ["derived-from → {}"], "orphan-feature"), ("TEST-001", ["verifies → {}"], "test-verifies-nothing"),
    ("EPIC-01", ["implements → {}"], "epic-without-specs")])
def test_a_required_link_must_reach_a_live_record(tmp_path, rid, links, rule):
    graph = bend(rid, links=[link.format("BR-999") for link in links])
    assert (rid, rule) in rules(write_graph(tmp_path / "missing", graph))
    graph = bend(rid, links=[link.format("BR-001") for link in links])
    assert (rid, rule) not in rules(write_graph(tmp_path / "live", graph))
    graph["BR-001"]["fields"]["Status"] = "Rejected"
    assert (rid, rule) in rules(write_graph(tmp_path / "rejected", graph))


def test_a_finished_epic_keeps_specs_retired_since(tmp_path):
    graph = bend("EPIC-01", links=["implements → BR-002"], State="Complete")
    graph["BR-002"]["fields"]["Status"] = "Superseded"
    assert ("EPIC-01", "epic-without-specs") not in rules(write_graph(tmp_path, graph))


def test_a_replaced_record_stays_until_the_new_one_is_accepted(tmp_path):
    graph = bend("BR-002")
    graph["BR-003"] = bend("BR-002", links=["informed-by → CFD-001", "supersedes → BR-002"])["BR-002"]
    assert ("BR-002", "still-active") not in rules(write_graph(tmp_path / "proposed", graph))
    graph["BR-003"]["fields"].update({"Status": "Accepted", "Decided By": 'Owner, 2026-12-15: "Yes."'})
    assert ("BR-002", "still-active") in rules(write_graph(tmp_path / "accepted", graph))


# ----------------------------------------------------------------------------- fields


@pytest.mark.parametrize("status", ["Accepted: owner said yes", "`Accepted`", "Accepted(2026-12-15)",
                                    "Accepted—2026-12-15", "Accepted/Final", "**Accepted**"])
def test_an_acceptance_is_seen_however_it_is_spelled(tmp_path, status):
    assert ("BR-001", "unsigned-acceptance") in rules(write_graph(tmp_path / "rule", bend("BR-001", Status=status)))
    guess = bend("CFD-016", Status=status, Evidence_Tier="5")
    assert ("CFD-016", "speculation") in rules(write_graph(tmp_path / "guess", guess))


@pytest.mark.parametrize("status", ["`Superseded`", "Superseded: by CFD-020", "Rejected—weak"])
def test_withdrawn_evidence_stops_counting_however_it_is_spelled(tmp_path, status):
    root = write_graph(tmp_path, bend("CFD-002", Status=status))
    assert ("CFD-001", "over-claimed") in rules(root)


@pytest.mark.parametrize("written", ["Feature: outcome", "Feature.", "Feature - Outcome", "Feature/Outcome",
                                     "**Feature**", "`Feature`"])
def test_a_decorated_type_is_still_checked(tmp_path, written):
    assert ("FEA-001", "invalid-value") in rules(write_graph(tmp_path, bend("FEA-001", Type=written, Priority="P9")))


def test_an_unknown_type_and_unchecked_records_are_reported(tmp_path):
    root = write_graph(tmp_path, bend("FEA-001", Type="Feture", Priority="P9"))
    assert ("FEA-001", "unknown-type") in rules(root)
    assert "type checks did not run: 1 records" in run("--repo", str(root), "check").stdout
    assert json.loads(run("--repo", str(root), "--json", "check").stdout)["not_type_checked"] == ["FEA-001"]


def test_tier_means_evidence_tier_only_where_evidence_lives(tmp_path):
    graph = bend("KPI-001", Tier="1 (north star)")
    graph["CFD-002"]["fields"]["Tier"] = graph["CFD-002"]["fields"].pop("Evidence Tier")
    root = write_graph(tmp_path / "now", graph)
    records = sg.load_graph(root).records
    assert (records["KPI-001"].tier, records["CFD-002"].tier) == (None, 2) and rules(root) == set()
    assert "tier" not in run("--repo", str(root), "related", "KPI-001").stdout.splitlines()[0]
    graph["KPI-001"]["fields"]["Tier"] = "2"
    out = run("--repo", str(write_graph(tmp_path / "later", graph)), "delta", "--against", str(root)).stdout
    assert "~ KPI-001: text - **Tier:** 1 (north star) → - **Tier:** 2" in out


def test_a_review_date_must_come_after_the_decision(tmp_path):
    trigger = "On 2027-06-01, or if churn passes the 3% we saw on 2026-11-02"
    root = write_graph(tmp_path, bend("BR-001", Review_Trigger=trigger))

    def due(today):
        out = run("--repo", str(root), "--json", "orient", "--for", "decide", "--today", today).stdout
        return "BR-001" in next(g["ids"] for g in json.loads(out)["for"]["gaps"] if g["gap"] == "review-due")
    assert (due("2027-04-01"), due("2027-06-02")) == (False, True)
    signed = dict(Source="session, 2026-12-15", Decided_By="2026-12-15, owner: yes", Review_Trigger="Not before 2026-12-10")
    write_graph(tmp_path, bend("BR-001", **signed))
    assert not due("2027-04-01")  # two dates side by side are still two dates
    late = dict(signed, Review_Trigger="They match our price (suggested 2026-12-24); check on 2027-03-15")
    write_graph(tmp_path, bend("BR-001", **late))
    assert (due("2026-12-30"), due("2027-03-16")) == (False, True)  # the day it was suggested is no day to look again


# ----------------------------------------------------------------------------- hidden records and headings


OVER = rec("CFD-002", "Problem", "5/5")


@pytest.mark.parametrize("between", [
    "```npm test```\n", "```\n~~~\n```\n", "````\n```\n## CFD-009 | An example\n```\n````\n",
    "~~~\n<!-- SECTION: template-structure -->\n~~~\n", "<!-- a note -->\n",
    "<!-- draft\n## CFD-008 | Commented out\n- **Type:** Problem\n-->\n"])
def test_blocks_close_where_markdown_closes_them(tmp_path, between):
    root = project(tmp_path, FEEDBACK=rec("CFD-001", "Problem", "1/5") + between + "\n" + OVER)
    assert set(sg.load_graph(root).records) == {"CFD-001", "CFD-002"}
    assert ("CFD-002", "over-claimed") in rules(root)
    assert not [f for f in check(root) if f.rule == "unclosed-block"]


@pytest.mark.parametrize("opener", ["```", "~~~~", "<!-- SECTION: template-structure -->", "<!-- not closed"])
def test_a_block_that_never_closes_is_reported(tmp_path, opener):
    root = project(tmp_path, FEEDBACK=rec("CFD-001", "Problem", "1/5") + opener + "\n\n" + OVER)
    assert (FEEDBACK, "unclosed-block") in rules(root)
    assert next_id(root, "CFD")["ids"] == ["CFD-003"]  # hidden, but taken


@pytest.mark.parametrize("heading,rid", [
    ("## **CFD-002** | T", "CFD-002"), ("## [CFD-002] T", "CFD-002"), ("## `CFD-002` T", "CFD-002"), ("# CFD-002 | T", "CFD-002"),
    ("#### CFD-002 | T", "CFD-002"), ("## cfd-002 | T", "CFD-002"), ("## CFD-2 | T", "CFD-2"), ("## CFD\u2011002 | T", "CFD-002"),
    ("## CFD-123456 | T", "CFD-123456"), ("## OKR-001 | T", "OKR-001"), ("## CFD-002 to CFD-004: scope", "CFD-002")])
def test_a_heading_that_fails_to_define_a_record_is_reported(tmp_path, heading, rid):
    body = rec("CFD-001", "Problem", "1/5") + OVER.replace("## CFD-002 | Title", heading)
    assert (rid, "unreadable-heading") in rules(project(tmp_path, FEEDBACK=body))


def test_headings_a_reader_would_accept_are_records(tmp_path):
    root = project(tmp_path, FEEDBACK="\ufeff" + rec("CFD-001", "Problem", "1/5") + " " + OVER + rec("CFD-10000", "Problem", "1/5"))
    assert set(sg.load_graph(root).records) == {"CFD-001", "CFD-002", "CFD-10000"}
    assert next_id(root, "CFD")["ids"] == ["CFD-10001"]


def test_words_that_only_look_like_ids_define_nothing(tmp_path):
    api = "".join(f"## API-00{n}: Create\n\n### ISO-8601 dates\n\nAll dates.\n\n### BR-001 applies\n\n### Related IDs\n\n- BR-002\n\n"
                  for n in (1, 2))
    root = project(tmp_path, RULES=rec("BR-001").replace("- **Type:** Observation\n", ""), more={
        "SoT/SoT.API_CONTRACTS.md": api, "PRD.md": "# PRD\n\n## Q3-2026 goals\n\n### BR-001 to BR-005: scope\n"})
    graph = sg.load_graph(root)
    assert set(graph.records) == {"API-001", "API-002", "BR-001"} and rules(root) == set()
    assert {"BR-001", "BR-002"} <= {e.target for e in graph.outbound("API-001")}


def test_next_id_sees_ids_in_every_heading(tmp_path):
    body = rec("CFD-001", "Problem", "1/5") + "## Deprecated: CFD-045\n\nold\n"
    assert next_id(project(tmp_path, FEEDBACK=body), "CFD")["ids"] == ["CFD-046"]


def test_file_warnings_follow_the_records_named(tmp_path):
    files = {FEEDBACK: rec("CFD-001", "Problem", "1/5"), RULES: "---\ntemplate_state: uninitialized\n---\n" + V1_RULE + "\n```\n"}
    root = project(tmp_path, more=files)
    named = {rule for _, rule in rules(root, "CFD-001")}
    assert not named & {"template-flag", "unclosed-block"}
    assert {"template-flag", "unclosed-block"} <= {rule for _, rule in rules(root, "BR-095")}


# ----------------------------------------------------------------------------- the domain profile


@pytest.mark.parametrize("profile", [
    "  CFD: { file: 'docs/feedback.md' }", "  CFD: {file: docs/feedback.md, description: x}", '  "CFD": { "file": "docs/feedback.md" }',
    '  CFD: { description: "a } b", file: "./docs/feedback.md" }', "  CFD:\n    description: x\n    file: docs/feedback.md  # here"])
def test_the_profile_is_read_in_any_form_and_its_files_too(tmp_path, profile):
    root = project(tmp_path, more={".claude/domain-profile.yaml": f"id_prefixes:\n{profile}\n\nother:\n  file: no.md\n",
                                   "docs/feedback.md": rec("CFD-001", "Problem", "1/5")})
    assert next_id(root, "CFD") == {"ids": ["CFD-002"], "file": "docs/feedback.md"}


def test_the_profile_may_add_prefixes_and_an_epic_folder(tmp_path):
    root = project(tmp_path, more={
        ".claude/domain-profile.yaml": 'id_prefixes:\n  OKR: { file: "SoT/okr.md" }\n  EPIC: { file: "work/epics" }\n',
        "SoT/okr.md": "## OKR-001: Revenue\n", "work/epics/EPIC-01-x.md": "# EPIC-01 | X\n"})
    assert set(sg.load_graph(root).records) == {"OKR-001", "EPIC-01"}
    assert next_id(root, "EPIC") == {"ids": ["EPIC-02"], "file": "work/epics/"}


def test_a_profile_that_cannot_be_read_is_not_taken_for_silence(tmp_path):
    root = project(tmp_path, FEEDBACK=rec("CFD-001"), more={".claude/domain-profile.yaml": "prefixes: [CFD in docs/feedback.md]\n"})
    assert next_id(root, "CFD")["profile_unread"] is True
    assert "domain-profile.yaml mentions CFD" in run("--repo", str(root), "next-id", "CFD").stdout


def test_a_profile_cannot_point_outside_the_project(tmp_path):
    project(tmp_path, more={"secret.md": "## CFD-001: x\n"})
    root = project(tmp_path / "app", more={"PRD.md": "# PRD\n", ".claude/domain-profile.yaml":
                                           f"id_prefixes:\n  CFD: {{ file: ../secret.md }}\n  BR: {{ file: {tmp_path}/secret.md }}\n"})
    assert sg.load_graph(root).records == {}


def test_a_standard_profile_does_not_start_a_second_sot(tmp_path):
    root = project(tmp_path, more={"product/SoT/SoT.LESSONS_LEARNED.md": "x", ".claude/domain-profile.yaml":
                                   'id_prefixes:\n  BR: { file: "SoT/SoT.BUSINESS_RULES.md" }\n'})
    assert next_id(root, "BR")["file"] == "product/SoT/SoT.BUSINESS_RULES.md"


# ----------------------------------------------------------------------------- commands


def test_a_wrong_folder_never_looks_clean(tmp_path):
    root = project(tmp_path / "app", FEEDBACK=rec("CFD-001", "Problem", "1/5"))
    (tmp_path / "empty").mkdir()
    for args in (["--repo", str(tmp_path / "empty"), "check"], ["--repo", str(root), "delta", "--against", str(tmp_path / "nope")],
                 ["--repo", str(root), "delta", "--against", str(tmp_path / "empty")]):
        out = run(*args)
        assert (out.returncode, out.stdout) == (2, "") and "nothing to read" in out.stderr
        assert "nothing to read" in json.loads(run("--json", *args).stdout)["error"]


def test_bad_usage_has_its_own_exit_code(tmp_path):
    root = project(tmp_path, FEEDBACK=rec("CFD-001", "Problem", "1/5"))
    out = run("--repo", str(root), "delta", "--since", "nope")
    assert out.returncode == 2 and "not a git repository" in out.stderr
    git(root, "init", "-q")
    out = run("--repo", str(root), "delta", "--since", "nope")
    assert out.returncode == 2 and "nope" in out.stderr and "returned non-zero" not in out.stderr
    for count in ("0", "-1", "two"):
        out = run("--repo", str(root), "next-id", "EPIC", "--count", count)
        assert out.returncode == 2 and "Traceback" not in out.stderr
    out = run("--repo", str(root), "--json", "related", "CFD-404")
    assert out.returncode == 1 and "not defined" in json.loads(out.stdout)["error"]


@pytest.mark.skipif(not shutil.which("git"), reason="git not installed")
def test_delta_stops_when_git_cannot_show_a_file(tmp_path):
    root = project(tmp_path / "work", FEEDBACK=rec("CFD-001", "Problem", "1/5"))
    git(root, "init", "-q")
    git(root, "add", ".")
    git(root, "commit", "-qm", "one")
    assert run("--repo", str(root), "delta").returncode == 0
    blob = git(root, "rev-parse", f"HEAD:{FEEDBACK}").strip()
    (root / ".git" / "objects" / blob[:2] / blob[2:]).unlink()  # as in a partial clone
    out = run("--repo", str(root), "delta")
    assert out.returncode == 2 and "+1 records" not in out.stdout and "cannot read" in out.stderr


@pytest.mark.skipif(not shutil.which("git"), reason="git not installed")
def test_delta_in_a_subfolder_with_windows_line_ends(tmp_path):
    root = project(tmp_path / "apps" / "café", FEEDBACK=rec("CFD-001", "Problem", "1/5"))
    path = root / FEEDBACK
    path.write_bytes(b"\xef\xbb\xbf---\r\na: b\r\n---\r\n" + path.read_bytes().replace(b"\n", b"\r\n"))
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "one")
    data = json.loads(run("--repo", str(root), "--json", "delta").stdout)
    assert not any(data[k] for k in ("added", "removed", "changed", "edges_added", "edges_removed"))


def test_delta_reports_a_rewritten_decision(tmp_path):
    rule = ("## BR-001 | Target\n\n- **Type:** Rule\n- **Status:** Accepted\n- **Decided By:** Owner, 2026-12-15\n\n"
            "### Statement\n\nSmall venues only.\n")
    before = project(tmp_path / "before", RULES=rule)

    def changes(name, text):
        out = run("--repo", str(project(tmp_path / name, RULES=text)), "--json", "delta", "--against", str(before))
        return {c["field"]: (c["before"], c["after"]) for r in json.loads(out.stdout)["changed"] for c in r["changes"]}
    assert changes("reworded", rule.replace("Small venues", "Chains")) == {"text": ("Small venues only.", "Chains only.")}
    assert changes("signed", rule.replace("Owner", "Nobody")) == {"decided_by": ("Owner, 2026-12-15", "Nobody, 2026-12-15")}
    assert changes("linked", rule + "\n### Relationships\n\n- `informed-by → CFD-001`\n") == {}  # shown as a link
    assert changes("respaced", rule.replace("\n\n###", "\n\n\n###").replace("venues only", "venues  only")) == {}


def test_output_survives_a_console_that_is_not_utf8(tmp_path):
    root = project(tmp_path, FEEDBACK=rec("CFD-001", "Problem", "1/5", links=["`derived-from → CFD-009`"]))
    for command in ("check", "orient"):
        out = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(root), command], capture_output=True,
                             env=dict(os.environ, PYTHONIOENCODING="cp1252"))
        assert out.returncode == 0 and "→" in out.stdout.decode("utf-8")


# ----------------------------------------------------------------------------- nothing is cut silently


def many_claims(root, count):
    """`count` claims at 1/5 that each earned 2/5, so every list `orient` prints is as long."""
    ids = [f"CFD-{n:03d}" for n in range(1, count + 1)]
    links = [f"`supports → {', '.join(ids)}`"]
    body = "".join(rec(i, "Problem", "1/5", links=["`requires → CFD-777`"]) for i in ids)
    return project(root, FEEDBACK=body + rec("CFD-100", links=links) + rec("CFD-101", links=links))


def test_a_cut_list_says_so(tmp_path):
    root = str(many_claims(tmp_path / "long", 9))
    text = run("--repo", root, "orient", "--for", "explore").stdout
    # Claims, open threads, and the notes under the two gaps; the IDs themselves are all there.
    assert text.count("8 of 9 shown; add `--limit 9`") == 4 and "CFD-008, CFD-009\n" in text
    text = run("--repo", root, "related", "title").stdout
    assert text.count("matched 1/1") == 8 and text.endswith("  8 of 11 shown; add `--limit 11`\n")
    assert "3 of 11 shown" in run("--repo", root, "related", "title", "--limit", "3").stdout
    for command in (["orient", "--for", "explore", "--limit", "9"], ["related", "title", "--limit", "11"]):
        assert "shown; add" not in run("--repo", root, *command).stdout
    short = str(many_claims(tmp_path / "short", 8))
    assert "shown; add" not in run("--repo", short, "orient", "--for", "explore").stdout


def test_json_holds_every_match_unless_a_limit_is_asked_for(tmp_path):
    root = str(many_claims(tmp_path, 9))
    size = lambda *extra: len(json.loads(run("--repo", root, "--json", "related", "title", *extra).stdout))
    assert (size(), size("--limit", "3")) == (11, 3)
    assert len(json.loads(run("--repo", root, "--json", "orient", "--limit", "3").stdout)["claims"]) == 9
    for command in (["orient"], ["related", "title"]):
        assert run("--repo", root, *command, "--limit", "0").returncode == 2


@pytest.mark.parametrize("command,code", [
    (["related", "title"], 0), (["orient"], 0), (["check"], 1), (["delta", "--against", "."], 0),
    (["--json", "related", "CFD-404"], 1), (["--json", "delta", "--since", "nope"], 2)])
def test_a_reader_that_stops_early_is_no_error(tmp_path, command, code):
    """`related yard | head` once printed a traceback. The exit code is still the command's own."""
    root = project(tmp_path, FEEDBACK=rec("CFD-001", "Problem", "5/5"))
    reader, writer = os.pipe()
    os.close(reader)
    try:
        out = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(root), *command], cwd=root,
                             stdout=writer, stderr=subprocess.PIPE, text=True)
    finally:
        os.close(writer)
    assert out.returncode == code and "Traceback" not in out.stderr and "BrokenPipe" not in out.stderr
