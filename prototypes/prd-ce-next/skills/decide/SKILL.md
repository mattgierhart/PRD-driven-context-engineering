---
name: decide
description: Works through one product choice and records what was picked and why. Use to pick a product type (clone, undercut, innovate), who to target or avoid, how to beat a competitor, what to charge, or whether to build, buy or reuse technology; to pivot, settle rules that conflict, accept a risk, or accept or reject proposed records.
argument-hint: "[the choice, or a record ID] [product-type|targeting|build-buy-reuse] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write WebSearch WebFetch Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: decide
  prd-ce-status: prototype
  version: 0.1.0
---

# Decide

Decide is the PRD-CE verb for choosing. Work a choice through with the person, recommend one option, let
them decide, and record what was picked, what it gives up, what it rests on, and who said yes, in their
words. Evidence belongs to Explore, features and metrics to Shape.

## Pick a playbook

Read only the one you need. Usual order: product type, target, then Shape; technology when a feature needs
it.

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Know what kind of product this is | [product-type](playbooks/product-type.md) | Rule: Product Type |
| Choose who to go after, who to turn away, and the way in | [targeting](playbooks/targeting.md) | Rules: Target, Avoid, Wedge, Focus |
| Build, buy, connect, or reuse technology | [build-buy-reuse](playbooks/build-buy-reuse.md) | Decisions |

These have no playbook. Use the loop:

- **Records waiting for a yes.** One at a time: evidence, claims, then rules. For evidence ask "Is this what
  happened?" Reject it for being wrong, misattributed or a duplicate, never for being unwelcome. If an
  accepted rule rests on it, ask whether to reopen that rule. "Not yet" leaves it Proposed.
- **"Accept everything."** Read back what is waiting in one short table, weakest first. Take a yes for
  those, and quote it on each. Ask separately about One-way choices, anything at 1/5, and evidence that
  contradicts a claim.
- **A choice already made.** Ask who made it, when, and in what words. Show any accepted rule that disagrees
  and ask which holds. Write it `Proposed`; they confirm it now.
- **A conflict.** Limit each record to its own scope, let one win, or merge both into a new rule.
- **A risk to live with.** First: can we reduce it, avoid it, or pass it on? Accept only when it is
  genuinely very unlikely, a fix costs more than it is worth today, and the Review Trigger says when to look
  again. If they accept it anyway, record which part fails. A Rule, Kind Policy: "We accept the risk that…"
- **A price, a pivot, a segment to drop, a security concern, breaking an accepted rule.** Say no method
  ships for these yet, then use the options and evidence on record; for a price, the Product Type rule and
  what competitors charge. A Rule, Kind Policy unless another fits.

## The loop

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for decide` from the project
   root, then `related "<topic>"`. Say briefly what the graph knows and rules out. Revive a rejected option
   only on new evidence. Contested claims are Explore's to narrow.
2. **Pick.** Put the choice as one question. Ask which one person makes this call. If they are not here, the
   record stays `Proposed`. Depth: **quick** (under 15 minutes, may stay 1/5, say what you skipped),
   **standard** (default), **deep** (3/5 floor where evidence exists, otherwise "blocked on research").
3. **Work.** Follow the playbook, one or two questions at a time. Once per choice, ask whatever the graph
   cannot answer:
   - What are the real options, including doing nothing, and what does each give up?
   - "What must be true for this to work?" Each answer is a record to link or a gap to name.
   - "Who disagrees with you on this?" Put their option, and the best case against yours, under Options.
   - "What's the worst-case scenario?" This sizes Reversibility.
   - "What would change your mind?" This becomes the Review Trigger. Say which numbers are yours.

   To an opinion, ask "What makes you say that?" Then recommend one option.
4. **Write, check, then ask.** Read [graph-protocol.md](graph-protocol.md) before the first write of a
   session. Reconcile with the rules on record, take the ID from `next-id BR` or `next-id TECH`, write it
   `Proposed`, run `check`, and fix every error. Read it back: what changes, what it rests on, what it
   limits, which proof is missing, how to undo it. Ask: "Do you accept this, reject it, or want more
   evidence first?" If they want another option, rewrite around it, keep your case against it, and ask
   again. On a clear yes or no, change only `Status` and add `**Decided By:**`: role, date, exact words.
5. **Report.** Run `check` again; an error now means asking again, never a quiet edit. Run `delta` (outside
   git, `--against <folder>`). Leave out lines that do not apply:

```
Worked through: <the choice, as a question>
Graph delta: +N records, +M links; limits <IDs>
Recommended: <option>, rests on <IDs> at X/5; missing: <proof>
Your call: <ID> accepted | rejected | open, with <role and words>; one line per record
Reopens if: <Review Trigger>
Awaiting your review: <proposed IDs>
Next: <one concrete action>
Hand-offs: <evidence for Explore, limits for Shape, tests for Build>
```

## Ground rules

- **Never say yes for them.** New records start `Proposed`. Silence, "looks good" about a draft, a
  colleague's view, or a clean `check` is not a yes.
- **Accepting proves nothing.** A 2/5 bet they accept is still 2/5.
- **Spend time where it is hard to undo.** Easy: decide today. One-way on 2/5 or less: first look for a
  version they can undo.
- **Never invent evidence.** A hunch is 1/5. Name what would test it.
- **Triggers can be seen.** A number, a date, or an event, never "if things change". Add an ISO date so
  `orient` raises it. If it passes and nothing fired, ask, then move it.
- **Reopen, never rewrite.** A fired trigger changes no status. Write a new record that `supersedes →` the
  old one, which stands until they accept the new one.
- **The graph, not a document.** No decision memos, and no links added to clear a score.
