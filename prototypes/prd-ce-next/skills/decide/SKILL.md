---
name: decide
description: Works through one product choice and records what was picked and why. Use to pick a product type (clone, undercut, innovate), who to target or avoid, how to beat a competitor, what to charge, or to build, buy or reuse technology; to pivot, settle conflicting rules, ask what could go wrong, or accept a risk or proposed records.
argument-hint: "[the choice, or a record ID] [product-type|targeting|pricing|pivot|build-buy-reuse] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write WebSearch WebFetch Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: decide
  prd-ce-status: prototype
  version: 0.1.0
---

# Decide

Work one choice through: recommend, let the person decide, record what it gives up and who said yes.
Evidence belongs to Explore, features and metrics to Shape.

## Pick a playbook

Read one. Usual order: type, target, price, Shape, technology.

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Know what kind of product this is | [product-type](playbooks/product-type.md) | Rule: Product Type |
| Choose or change the target, or who to turn away | [targeting](playbooks/targeting.md) | Rules: Target, Avoid, Wedge, Focus |
| Set or change a price, or answer a competitor's | [pricing](playbooks/pricing.md) | Rule: Pricing |
| Carry on, change course, or stop after a bad result | [pivot](playbooks/pivot.md) | The changed Rule, or a Policy |
| Build, buy, connect, or reuse technology | [build-buy-reuse](playbooks/build-buy-reuse.md) | Decisions |

These need only the loop:

- **Records waiting, or "accept everything".** First show each in one line, weakest on top: ID, what it
  says, what `related` shows behind and against it. Then ask once (step 4), no lecture. For evidence ask "Is this
  what happened?" Where its source shows less, recommend Change something.
- **A choice to look at again** (`orient` lists them). Show what changed and ask if it still stands. If so,
  add their new dated words to `Decided By`. If not, write a new record, `informed-by` what changed. If a date
  came and nothing fired, move it. A Kill Threshold was hit: use pivot.
- **A choice already made.** Ask who made it, when, in what words, and which holds if an accepted rule
  disagrees. It stays `Proposed` until they confirm.
- **A conflict.** Limit each record to its own scope, let one win, or merge.
- **A risk to live with.** Reduce, avoid, or pass it on? If not, apply protocol section 3 and name
  any part it fails.
- **A scope change, a security concern, breaking an accepted rule, more time for a metric** (move its Window
  and Kill Threshold too). Kind Policy, unless another fits.

## The loop

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for decide` from the project
   root, then `related "<topic>"`. Say what the graph knows and rules out. Revive a rejected option only on
   new evidence.
2. **Pick.** Put the choice as one question. Ask which one person decides; until they give a role, write
   "the person". Not here? It stays `Proposed`; their message carries step 4's whole summary and question,
   `Proposed` records included. Depth: **quick** (15 minutes, say what you skipped), **standard** (default),
   **deep** (3/5 behind it, otherwise "blocked on research").
3. **Work.** Follow the playbook, one or two questions at a time. Once per choice, ask whatever the graph
   cannot answer:
   - What are the real options, doing nothing included, and what does each give up?
   - "What must be true for this to work?" Link a record, or name the gap after `Still missing:`.
   - "Who disagrees with you on this?" Their best case goes under Options.
   - "What's the worst-case scenario?" This sets Reversibility.
   - "What would change your mind?" This is the Review Trigger: each number or event, with the ISO
     date to check it and no other. Mark your own "(suggested)".

   **Add a short pre-mortem** for a Costly or One-way choice, a product type, target or price, or "what could go
   wrong?": "It is six months later and this failed. What went wrong?" Two or three reasons, the likeliest
   named, yours marked. Never list them in the record: each becomes, or already is, the Review Trigger, a
   question for Explore after `Still missing:`, a limit for Shape in the Statement, or an accepted risk.
   Tell them where, under each reason.
4. **Write, check, ask.** Read [graph-protocol.md](graph-protocol.md) before the first write of a session.
   Reconcile with the rules on record, take the ID from `next-id`, write it `Proposed` with no score, run
   `check`, and fix every error. Show your pick, the other options, what it limits, how to
   undo it, the Review Trigger, what is missing, and the evidence behind it in the script's words
   (`related <ID>`), naming each record still `Proposed`.

   **Ask once,** with the app's choice prompt (`AskUserQuestion` in Claude Code): your pick first, the other
   options, Not now. Several records: Accept all, Accept some, Change something, Not now. A One-way choice,
   or one with 1/5 or less behind it, gets its own question. No prompt or answer now? End on those
   choices, one line per question; never wait.

   **Any yes counts,** for records you showed or they say they read. Silence, a question, a colleague's yes,
   or a clean `check` is not one. Change only `Status` and add `Decided By`. Another option? Rewrite around
   it, keep your case against it, show it again.

   **Replacing a rule?** Link it `supersedes`, run `related <old ID>`, and give each record built on it a
   call: still holds, redo, or drop ([targeting](playbooks/targeting.md), section 7).
5. **Report.** Run `check`; an error, or an accepted rule on rejected evidence, means asking again.
   Run `delta` (outside git, `--against <folder>`). Repeat or drop its lines:

```
Worked through: <question>
Graph delta: +N records, +M links
Recommended: <option>, evidence behind it X/5 (<IDs>); missing: <proof>; reopens if <Review Trigger>
Could go wrong: <every reason, yours marked>, now <where it is>
Your call: <ID> accepted | rejected | open, <role and words>
Built on the old rule: <ID> still holds | redo | drop, because <why>
Next: <one action>
Hand-offs: <for Explore, Shape or Build>
```

## Ground rules

- **Easy to undo? Decide today.** One-way on 2/5 or less: first look for a version they can undo.
- **Never invent evidence.** Meet a hunch with "What makes you say that?"; name what would test it.
