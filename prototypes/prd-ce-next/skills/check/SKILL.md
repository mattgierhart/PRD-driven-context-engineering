---
name: check
description: Gives a PASS, WARN or BLOCK verdict on whether the PRD-CE records can carry the next move, and what to fix first. Use for a gate check, where are we, are we ready to move on, build or launch, what is blocking us, or which evidence or records are weak, orphaned, stale, duplicated or in conflict. Not for whether an epic is done.
argument-hint: "[the move, or record IDs] [gate-review|graph-health] [quick|standard|deep]"
allowed-tools: Read Grep Glob Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/verdict.py" *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/sot_graph.py" *)
disallowed-tools: Edit Write NotebookEdit
license: MIT
metadata:
  prd-ce-verb: check
  prd-ce-status: prototype
  version: 0.2.0
---

# Check

Stop at a hand-off and ask: can these records carry the next move? Give one verdict, what to fix first,
and who fixes it. Check writes nothing: no record, no yes, no report file. A script finds the problems; the person judges them.

## Pick a playbook

| The person wants to… | Playbook |
|----------------------|----------|
| Know whether to go on, or not yet | [gate-review](playbooks/gate-review.md) |
| Know what is broken or weak in the records | [graph-health](playbooks/graph-health.md) |

Cannot tell? Ask: "Do you want a go or no-go, or a health check of the records?" Not for Check:
"is this epic done" to Build, "is this claim true" to Explore, "which option do we take" to Decide.

## The loop

1. **Orient.** Work out which move they are about to make. The order is Explore → Decide (product type,
   target, price) → Shape → Decide (build, buy or reuse, when a feature needs it) → Build → Learn →
   Explore. From the project root, run:

   `python3 "${CLAUDE_SKILL_DIR}/scripts/verdict.py" --to <verb>`

   Add record IDs to judge one slice (`--to learn EPIC-01`).
2. **Pick** the playbook and the depth. **Quick**, when they are short of time: the first four lines
   and one question, under 220 words; say you skipped the rest. **Standard** (default): also the questions no script can answer.
   **Deep**: also graph-health.
3. **Work.** Tell them the first four lines at once. If the script asks whether the product is already
   live, ask that first. Run `related <ID>` on the top items and open each record at the line it prints.
   Ask one or two questions; if a record already answers one, read that back instead.
4. **Give the words, not the edit.** For each fix, name the record, the action and the verb. When it is
   one line, or a risk they accept, write it out for the person to take to that verb.
5. **Report** in this shape (Quick: four lines, one question):

```
<PASS | WARN | BLOCK>: <the move>. <Nothing found against it, so you decide | Not yet | Stop>
Why: <the record, and what is wrong with it in plain words>
Fix first: <the script's fix> → <verb>
Weakest point: <the script's line: a claim and its score, or a choice and the evidence behind it>

Then: <at most two more, each with its cause and its verb>
For you to judge: <one or two things no script can see>
Waiting for your yes or no: <choices first, then the rest>
Left out: <errors outside the move, by record; an old readiness report>
Nothing was changed.
```

Leave out empty lines, but keep the last. Line 1 keeps what the script says about
features not yet accepted.

With the report, offer at most one choice prompt (`AskUserQuestion` in Claude Code), or its choices as the
last line: Open Decide now · See the full list · Stop here. Never when they are short of time. A tap opens a
verb; it accepts no record.

## Ground rules

- **The script gives the verdict.** Open with its word for the real records, never with "Yes" or a
  scratch copy's PASS. There is no conditional pass.
- **No printed verdict, no verdict.** If the script fails, report the error and stop. An earlier verdict
  is no substitute. `NO VERDICT NEEDED` means go ahead.
- **PASS is not permission.** They decide. New records start `Proposed`. They become `Accepted` or
  `Rejected` on the person's word, and another verb writes that.
- **A choice has no score.** Say what is behind it, in the script's words: `evidence behind it 2/5 (CFD-012)`.
- **Already live?** A project may start in the middle, but it stays BLOCK until the script's line is in
  `PRD.md`. Give that line in a code block, their words in it, for the next verb.
- **A demo closed untested** stays a WARN. Ask: "Does it touch money, safety, personal data or a login?" If
  so, the test comes first.
- **WARN means not yet.** They fix it, or accept the risk in their words. The WARN and `Fix first` stay.
- **Each fix goes to the verb the script names.** A conflict, a Kill Threshold that was hit, a choice whose
  evidence turned or an accepted risk goes to Decide.
- **Never edit a record to clear a finding.** Name only a fix you would make with no check: a true link,
  the score a claim's evidence earns. Never a made-up link, a copy, or vaguer wording.
- **No score for the project,** and none borrowed from the readiness report.
- **A floor, not a target.** PASS says the records hold together, not that the product is good.
- **What you notice by reading is a question,** never a finding.
- **Never run `readiness.py run`.** It deletes the last report first.
- **Advise, do not police.** A new project blocks: nothing is there yet. Say so once.

## Tools

Both only read. Their rules are in [graph-protocol.md](graph-protocol.md).

| Command | Use |
|---------|-----|
| `verdict.py --to decide\|shape\|build\|learn\|explore [IDs]` | A move, or one slice of it |
| `verdict.py <IDs>` | These records and what they rest on, not what a move needs |
| `verdict.py --all` | The whole graph, ranked, and the weakest research |
| `sot_graph.py related <ID or words>` | A record with its links, or look-alikes |
| `sot_graph.py check <IDs> --verbose` | Every finding on these records |
| `sot_graph.py orient --for check` | Stale claims and what waits for review |

Trust the printed word, not the exit code. For a longer list add `--limit N`. Both take `--json`, and
`--repo <path>` outside the project root.
