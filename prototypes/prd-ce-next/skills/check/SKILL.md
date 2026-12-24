---
name: check
description: Gives a PASS, WARN or BLOCK verdict on whether the PRD-CE records can carry the next move, and what to fix first. Use for a gate check, a go or no-go, are we ready to move on, build or launch, what is blocking us, or which evidence or records are weak, orphaned, stale, duplicated or in conflict. Not for whether an epic is done.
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

Check is the PRD-CE verb for stopping at a hand-off and asking: can these records carry the next move?
It gives one verdict, what to fix first, and who fixes it. It writes nothing: no record, no status, no
report file. A script finds the problems; the person judges them.

## Pick a playbook

Read only the one you need.

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Know whether to go on, or not yet | [gate-review](playbooks/gate-review.md) | Nothing |
| Know what is broken or weak in the records | [graph-health](playbooks/graph-health.md) | Nothing |

If you cannot tell which, ask: "Do you want a go or no-go, or a health check of the records?" Three
asks belong elsewhere: "is this epic done" to Build, "is this claim true" to Explore, "which option
do we take" to Decide. Check runs when someone asks for it; do not interrupt work with it.

## The loop

1. **Orient.** Work out which move they are about to make. The order is Explore → Decide (product type,
   target) → Shape → Decide (build, buy or reuse, only when a feature needs it) → Build → Learn →
   Explore. From the project root, run:

   `python3 "${CLAUDE_SKILL_DIR}/scripts/verdict.py" --to <verb>`

   Add record IDs to judge one slice (`--to learn EPIC-01`). For a health check use `--all`;
   for the research alone, `--to decide`.
2. **Pick.** Choose the playbook and the depth. **Quick**, when they are short of time: the first four
   lines, and say you skipped the rest. **Standard** (default): also the questions no script can answer.
   **Deep**: also graph-health, and every record the weakest point rests on.
3. **Work.** Give the first four lines at once. Then run `related <ID>` on the top items and open each
   record at the file and line it prints; the links are not the record. Ask one or two questions. If a
   record already answers one, read that back instead.
4. **Give the words, not the edit.** For each fix, name the record, the action and the verb. When the
   fix is one line, or a risk they accept, write it out for the person to take to that verb.
5. **Report** in this shape. Lines 1 to 3 are the ones a tired reader sees:

```
<PASS | WARN | BLOCK>: <the move>. <Nothing found against it, so you decide | Not yet | Stop>
Why: <the record, and what is wrong with it in plain words>
Fix first: <one action> → <verb>
Weakest point: <n>/5 on <record IDs>

Then: <at most two more, each with its cause and its verb>
For you to judge: <one or two things no script can see>
Waiting for your yes or no: <choices first, then the rest>
Left out: <errors outside the move, by record; an old readiness report>
Nothing was changed.
```

Leave out a line of the second half that has nothing in it, but never the last.

## Who fixes what

| The finding is about | Hand to |
|----------------------|---------|
| Missing, weak, untiered or contested evidence; a thin or missing landscape | Explore |
| Values, features, metrics, personas, journeys | Shape |
| Rules, choices, conflicts, an unsigned acceptance, an accepted risk | Decide, with the person |
| Epics, tests, untagged code | Build |
| Readings, feedback, opportunities, lessons | Learn |

## Ground rules

- **The script gives the verdict.** Repeat the word it printed. Never round it up or grade by feel.
  There is no conditional pass: that is a WARN.
- **No printed verdict, no verdict.** If the script fails, report the error and stop. An earlier verdict
  or an old readiness report is no substitute.
- **PASS is not permission.** They decide. New records start `Proposed`; they become `Accepted` or
  `Rejected` only on the person's word, and the verb that owns the record writes it.
- **WARN means not yet.** They fix it, or accept the named risk in their own words. It stays WARN.
- **Never edit a record to clear a finding.** Name only a fix that would be right without a check: a true
  link, the score the evidence earns. Never a made-up link, a copy, or vaguer wording.
- **No score.** If they ask for one, give the word, how many things to fix, and the weakest point. The
  readiness report's number is not Check's.
- **A floor, not a target.** PASS says the records hold together, not that the product is good.
- **What you notice by reading is a question** for the person, never a finding.
- **Never run `readiness.py run`.** It deletes the last report before it starts. The person may run it.
- **Advise, do not police.** A new project blocks because nothing is there to judge yet. Say so once.

## Tools

Both scripts only read. Call them by their full path, as in step 1. The rules behind the findings are in
[graph-protocol.md](graph-protocol.md).

| Command | Use |
|---------|-----|
| `verdict.py --to decide\|shape\|build\|learn\|explore [IDs]` | A move, or one slice of it |
| `verdict.py <IDs>` | These records and what they rest on, not what a move needs |
| `verdict.py --all` | The whole graph, ranked |
| `sot_graph.py related <ID or words>` | A record with its links, or look-alikes |
| `sot_graph.py check <IDs> --verbose` | Every finding on these records |
| `sot_graph.py orient --for check` | Stale claims and what waits for review |

`verdict.py` exits 0 for PASS, 1 for WARN, 2 for BLOCK, 3 for no verdict; trust the printed word. Both
take `--json`, and `--repo <path>` when not in the project root.
