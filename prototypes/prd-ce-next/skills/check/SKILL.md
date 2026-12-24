---
name: check
description: Gives one verdict, PASS, WARN or BLOCK, on whether the PRD-CE records are sound enough to go on, and names what to fix first. Changes nothing. Use to ask are we ready to move on, run a gate check, get a go or no-go before deciding, building or launching, or find what is weak, orphaned, stale, duplicated or in conflict.
argument-hint: "[the move, or record IDs] [gate-review|graph-health] [quick|standard|deep]"
allowed-tools: Read Grep Glob Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: check
  prd-ce-status: prototype
  version: 0.1.0
---

# Check

Check is the PRD-CE verb for stopping at a hand-off and asking: is this sound enough to go on? It gives
one verdict, the few things that matter most, and who fixes each. It writes nothing: no record, no
status, no report file. A script finds the problems; the person judges what they mean.

## Pick a playbook

Read only the one you need.

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Know whether to go on, or not yet | [gate-review](playbooks/gate-review.md) | Nothing |
| Know what is broken in the records, and what to fix first | [graph-health](playbooks/graph-health.md) | Nothing |

If you cannot tell which, ask: "Do you want a go or no-go, or a health check of the records?" Three
asks belong elsewhere: "is this epic done" to Build, "is this claim true" to Explore, "which option
do we take" to Decide. Check runs when someone asks for it, at a hand-off. Do not interrupt work with it.

## The loop

1. **Orient.** Ask which move they are about to make, unless they said. From the project root, run
   `python3 ${CLAUDE_SKILL_DIR}/scripts/verdict.py --to <verb>`. For one slice of work, name its
   records instead of the verb. For a health check, use `--all`.
2. **Pick.** Choose the playbook and the depth. **Quick**: the verdict and what to fix first; say that
   you skipped the judgment questions. **Standard** (default): also the questions no script can
   answer. **Deep**: also graph-health, and read every record the weakest point rests on.
3. **Work.** Read the top blockers with `sot_graph.py related <ID>` before you talk about them.
   [graph-protocol.md](graph-protocol.md) explains the rules behind the findings. Ask the person one
   or two questions at a time.
4. **Give the words, not the edit.** For each fix, name the record, the action, and the verb that does
   it. When the person accepts a risk, write out the text to paste and hand it to Decide.
5. **Report** in this shape. The first three lines are the ones a tired reader sees:

```
<PASS | WARN | BLOCK>: <the move>
Fix first: <record ID, what is wrong, what it holds up> → <verb>
Weakest point: <n>/5 on <record IDs>

Then: <at most two more, each with its cause and its verb>
For you to judge: <one or two things no script can see>
Still Proposed: <choices first, then the rest>
Left out: <the readiness report and why; findings outside the move>
Nothing was changed.
```

## Who fixes what

| The finding is about | Hand to |
|----------------------|---------|
| Missing, weak, untiered or contested evidence; a thin landscape | Explore |
| Values, features, metrics, personas, journeys | Shape |
| Rules, choices, conflicts, an unsigned acceptance, an accepted risk | Decide, with the person |
| Epics, tests, untagged code | Build |
| Readings, feedback, opportunities, lessons | Learn |

## Ground rules

- **The script gives the verdict.** Repeat the word it printed. Never round it up, never grade by
  feel, never add a score. There is no conditional pass: that is a WARN.
- **No printed verdict, no verdict.** If the script fails, report the error and stop. An earlier
  verdict or an old readiness report does not stand in for it.
- **PASS is not permission.** It supports the person's decision. They decide.
- **WARN means not yet.** They fix it, or accept the named risk in their own words. It stays a WARN.
- **Never edit a record to clear a finding**, and never suggest a link, a duplicate or a softer word
  that would. If they ask you to make it pass, name the real fix and its verb.
- **A floor, not a target.** A clean check says the records hold together. It does not say the product
  is good, so do not celebrate one.
- **What you notice by reading is a question** for the person, never a finding.
- **Never run `readiness.py run`.** It deletes the last report before it starts. The person may run it.
- **Advise, do not police.** A new project blocks because there is nothing to judge yet. Say so once.

## Tools

Both scripts only read, and need only Python 3.

| Command | Use |
|---------|-----|
| `verdict.py --to decide\|shape\|build\|learn\|explore` | The verdict on a move |
| `verdict.py <IDs>` | The verdict on these records and what they rest on |
| `verdict.py --all` | The whole graph, ranked by what to fix first |
| `sot_graph.py related <ID or words>` | A record with its links, or look-alikes |
| `sot_graph.py check <IDs> --verbose` | Every finding on these records |
| `sot_graph.py orient --for <verb>` | What that verb has left open: questions, not findings |

`verdict.py` exits 0 for PASS, 1 for WARN, 2 for BLOCK, 3 for no verdict; trust the printed word over
the code. Both take `--json`, and `--repo <path>` when not in the project root.
