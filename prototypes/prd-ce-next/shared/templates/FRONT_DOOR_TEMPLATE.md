<!-- Authoring template for skills/<verb>/SKILL.md. Copy everything below this comment, replace each
[bracket], take the backticks off the links, and compare with skills/explore/SKILL.md, which is the pattern. Budgets: description at
most 330 characters, body at most 950 words. The six descriptions must not compete for the same asks. -->
---
name: [verb, the same as the folder]
description: [What it does, in one sentence.] Use to [the things people really type, in their words].
argument-hint: "[what to work on] [playbook-one|playbook-two] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: [verb]
  prd-ce-status: prototype
  version: 0.1.0
---

# [Verb]

[Verb] is the PRD-CE verb for [the question it answers]. It works with the person to [do what], then
writes [record types] into the Source of Truth, linked to what the project already knows. It never
[its lane limits]. [Those] belong to [verbs].

## Pick a playbook

[One line on what a playbook holds.] Read only the one you need.

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| [An ask, in their words] | `[playbook-name](playbooks/playbook-name.md)` | [Record types] |

If the ask fits none of these, say so and offer the closest one. Do not improvise a new method.
[What to do when the graph lacks what this verb needs, and which verb to go to.]

## The loop

Run these five steps every time, whatever the playbook.

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for [verb]` from the
   project root, then `related "<topic>"` on the key nouns of the ask. Tell the person in two or
   three lines what the graph already knows.
2. **Pick.** Choose the playbook and the depth (quick, standard, deep), and state the goal in one line.
3. **Work.** Follow the playbook with the person. Ask its questions in order, one or two at a time.
4. **Write.** Read `[graph-protocol.md](graph-protocol.md)` before the first write of a session.
   Reconcile each finding, get IDs from `next-id [PREFIX]`, and write records with typed links.
   You write `Proposed`. Set `Accepted` or `Rejected` only on the person's explicit word, changing
   only `Status` and adding `**Decided By:**` with their role, the date, and their words.
   [Check only: replace this step. Check writes nothing; it gives paste-ready words.]
5. **Check and report.** Run `check` on the records you touched and fix every error. Then run
   `delta` and report in this shape:

```
[Verb past tense]: <goal>
Graph delta: +N records, +M links
[The two or three lines that matter for this verb]
Awaiting your review: <proposed IDs>
Next: <one concrete action>
Hand-offs: <anything for another verb, as a suggestion>
```

Leave out lines that do not apply.

## Ground rules

- **Never invent evidence.** [What inventing looks like in this verb, and what to do instead.]
- **The graph, not a document.** Do not write reports, summaries, or session notes into `SoT/`.
- **Stay in your lane.** [What this verb hands off, and to whom.]
- **Never pad.** Do not add links, records, or confidence to clear a score.
- [The verb's signature mistake, and the refusal.]

## Tools

`scripts/sot_graph.py` reads the graph and never writes. It needs only Python 3.

| Command | Use |
|---------|-----|
| `orient --for [verb]` | What the graph knows, and the gaps this verb usually works on |
| `related <ID or words>` | Records about something, with links (`--depth 2` for neighbors) |
| `next-id [PREFIX]` | The next free ID and the file that owns the prefix |
| `check [IDs]` | Protocol checks (exit 1 on errors) |
| `delta --since HEAD` | What changed in the graph; `--against <folder>` outside git |

Add `--json` for machine-readable output and `--repo <path>` when not in the project root, before or
after the command.
