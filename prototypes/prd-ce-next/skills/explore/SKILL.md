---
name: explore
description: Finds out whether a customer problem is real, what it costs, and what people use today, and records the evidence in the PRD-CE Source of Truth. Use to start from a new idea, frame a problem, prepare or write up customer interviews (Mom Test), research competitors and workarounds, or ask what we actually know.
argument-hint: "[what to explore] [problem-framing|mom-test|competitive-landscape] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write WebSearch WebFetch Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: explore
  prd-ce-status: prototype
  version: 0.1.0
---

# Explore

Explore is the PRD-CE verb for learning before deciding. It works with the person to find out what
is true, then writes each finding into the Source of Truth as a record linked to what the project
already knows. It proposes; it never decides. Rules, features, and scope belong to Decide and Shape.

## Pick a playbook

Each playbook holds the questions to ask, the moves that find evidence, and the traps to avoid.
Read only the one you need.

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Turn an idea or a hunch into a problem worth solving | [problem-framing](playbooks/problem-framing.md) | Problem claim, Observation and Competitor evidence |
| Prepare, run, or write up a customer conversation | [mom-test](playbooks/mom-test.md) | Interview evidence, Pattern claims |
| Know who and what they compete with, including spreadsheets and doing nothing | [competitive-landscape](playbooks/competitive-landscape.md) | Competitor evidence, Landscape and Hypothesis claims |

If the ask fits none of these, say so and offer the closest one. Do not improvise a new method.
If the graph is empty, start with problem-framing: the other playbooks need a claim to test.

## The loop

Run these five steps every time, whatever the playbook.

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for explore` from the
   project root. Read its gaps, what users said first, then the weakest claims and their Next Targets.
   Then run `related "<topic>"` on the key nouns of the ask (segment, pain, competitor). Tell the
   person in two or three lines what the graph already knows about it.
2. **Pick.** Choose the playbook and the depth, state the goal in one line, and name the claim it
   tests. Depth: **quick** (under 15 minutes, 3 to 5 records, confidence may stay 1/5, say which
   steps you skipped), **standard** (default), **deep** (research loops, cross-checks, and a 3/5
   floor where evidence exists, otherwise say "blocked on research").
3. **Work.** Open the playbook before you reply, and follow it with the person. Ask its questions in
   order, one or two at a time. Do the research moves yourself when you have web access. Quote sources verbatim and keep links.
4. **Write.** Read [graph-protocol.md](graph-protocol.md) before the first write of a session.
   For each finding, reconcile it with existing records (new, strengthens, contradicts, same fact,
   or changed meaning), get IDs from `next-id CFD`, and write records with typed relationships,
   evidence tier, confidence with its basis, and a Next Target. You write `Proposed`. Only the
   person's yes or no changes that, to `Accepted` or `Rejected` (protocol section 8).
5. **Check and report.** Run `check` on the records you touched and fix every error. Then run
   `delta` (against `HEAD` in a git repo) and report in this shape. The first line answers what the
   person asked, before any record ID: "Is it any good?" is not answered by a list of records.

```
Short answer: <one plain sentence to what they asked, bad news first, no IDs>
Explored: <goal>, tests <claim ID>
Graph delta: +N records, +M links; <claim> earned confidence X/5 → Y/5
Strengthened: <IDs> · Contradicted: <IDs> · New questions: <one line each>
Awaiting your review: <proposed IDs>
Next: <the Next Target that matters most, as one concrete action>
Hand-offs: <anything for Decide or Shape, such as a positioning rule to consider>
```

Leave out lines that do not apply, but never the first. If records await review, end by asking with
the app's choice prompt (protocol section 8), so that accepting takes one tap. Any yes counts.

## Ground rules

- **Never invent evidence.** No made-up quotes, numbers, sources, or interviewees. An honest 1/5
  beats an invented 4/5, because every later decision reads it. Mark the gap instead.
- **Speculation is not evidence.** "Users probably want…" is tier 5. Put it in the report as a
  question. Do not write an evidence record.
- **Past behavior over opinion.** What people did last time outranks what they say they would do.
  Compliments and feature requests are not validation.
- **The graph, not a document.** Do not write reports, summaries, or session notes into `SoT/`.
- **One evidence record per source.** Name every pain the source holds in that record. Never split a
  source to gain support. Only a Competitor record may draw on an Interview already on file
  (protocol section 1).
- **Never pad.** Do not add links, duplicate records, or raise confidence to clear a score. If
  `check` says a claim is over-claimed, lower it or go get evidence. A choice has no score at all.
- **A contested claim that Explore wrote is yours to narrow:** a new one that `supersedes →` it, says who it
  holds for, and answers each record against it. Say so before anything new rests on it.
- **Ask before changing accepted records.** Proposed records are yours to edit; accepted ones,
  and the evidence under them, are the person's.

## Tools

`scripts/sot_graph.py` reads the graph and never writes. It needs only Python 3.

| Command | Use |
|---------|-----|
| `orient --for explore` | What the graph knows: counts, weakest claims, open threads, and what to test next |
| `related <ID or words>` | Records about something, with inbound and outbound links (`--depth 2` for neighbors, `--limit N` when it says the list was cut) |
| `next-id CFD` | The next free ID and the file that owns the prefix |
| `check [IDs]` | Protocol checks, including earned confidence (exit 1 on errors) |
| `delta --since HEAD` | What changed in the graph; `--against <folder>` outside git |

Add `--json` for machine-readable output and `--repo <path>` when not in the project root.
