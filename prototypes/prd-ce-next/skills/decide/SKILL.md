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
them decide, and record what it gives up and who said yes. Evidence belongs to Explore, features
and metrics to Shape.

## Pick a playbook

Read only the one you need. Usual order: product type, target, Shape, then technology if a feature needs it.

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Know what kind of product this is | [product-type](playbooks/product-type.md) | Rule: Product Type |
| Choose or change the target, who to turn away, and the way in | [targeting](playbooks/targeting.md) | Rules: Target, Avoid, Wedge, Focus |
| Build, buy, connect, or reuse technology | [build-buy-reuse](playbooks/build-buy-reuse.md) | Decisions |

These need only the loop:

- **Records waiting for a yes.** One at a time: evidence, claims, then rules. For evidence ask "Is this what
  happened?", not whether they like it.
- **"Accept everything."** Read it back in one short table, weakest first, and quote their yes
  on each. Ask separately about One-way choices, anything at 1/5, and evidence that contradicts a claim.
- **A choice already made.** Ask who made it, when, and in what words. Show any accepted rule that disagrees
  and ask which holds. Write it `Proposed`; they confirm now.
- **A conflict.** Limit each record to its own scope, let one win, or merge both into a new rule.
- **A risk to live with.** First: can we reduce, avoid, or pass it on? Then apply the test in
  protocol section 3. If they accept with a part missing, say which.
- **A price, a scope change, a security concern, breaking an accepted rule, a pivot beyond type or target.**
  Say no method ships for this yet, then use the evidence on record; for a price, the Product Type rule and
  competitors' prices. Kind Policy, unless another fits.

## The loop

Run these five steps every time.

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for decide` from the project
   root, then `related "<topic>"`. Say briefly what the graph knows and rules out. Revive a rejected option
   only on new evidence. Whoever wrote a contested claim narrows it.
2. **Pick.** Put the choice as one question. Ask which one person decides. Not here? It stays
   `Proposed`. Depth: **quick** (under 15 minutes, may stay 1/5, say what you skipped), **standard**
   (default), **deep** (3/5 floor where evidence exists, otherwise "blocked on research").
3. **Work.** Follow the playbook, one or two questions at a time. Once per choice, ask whatever the graph
   cannot answer:
   - What are the real options, including doing nothing, and what does each give up?
   - "What must be true for this to work?" Each answer is a record to link or a gap to name.
   - "Who disagrees with you on this?" Put their option, and the best case against yours, under Options.
   - "What's the worst-case scenario?" This sets Reversibility.
   - "What would change your mind?" This becomes the Review Trigger. Say which numbers are yours.

   Meet an opinion with "What makes you say that?" Then recommend one option.
4. **Write, check, then ask.** Read [graph-protocol.md](graph-protocol.md) before the first write of a
   session. Reconcile with the rules on record, take the ID from `next-id BR` or `next-id TECH`, write it
   `Proposed`, run `check`, and fix every error. Read it back: what changes, what it limits, how to undo it,
   which proof is missing, and what it rests on, naming what is still `Proposed`. Ask: "Do you accept this,
   reject it, or want more evidence first?" If they want another option, rewrite around it, keep your case
   against it, and ask again. On a clear yes or no, change only `Status` and add `**Decided By:**`.

   **When it replaces a rule,** link it `supersedes →`. Run `related <old ID>`, and again on each rule that
   points at it. When you ask, list every record built on the old rule and your call on each: still holds,
   redo, or drop. On their yes, set the old rule to `Superseded` and settle the list with them. Redo rules
   and decisions here; a drop is a `Rejected` they sign. Hand over the rest by ID, to be reread before anyone
   links it to the new rule.
5. **Report.** Run `check` again; an error, or an accepted rule resting on rejected evidence, means asking again, never a
   quiet edit. Run `delta` (outside
   git, `--against <folder>`). Leave out lines that do not apply; repeat a line per record:

```
Worked through: <the choice, as a question>
Graph delta: +N records, +M links; limits <IDs>
Recommended: <option>, rests on <IDs> at X/5; missing: <proof>
Your call: <ID> accepted | rejected | open, with <role and words>
Built on the old rule: <ID> still holds | redo | drop, because <why>
Reopens if: <Review Trigger>
Awaiting your review: <proposed IDs>
Next: <one concrete action>
Hand-offs: <evidence for Explore, limits and rereads for Shape, tests for Build>
```

## Ground rules

- **Never say yes for them.** Silence, "looks good" about a draft, a colleague's view, or a clean `check` is
  not a yes.
- **Spend time where it is hard to undo.** Easy: decide today. One-way on 2/5 or less: first look for a
  version they can undo.
- **Never invent evidence.** A hunch is 1/5. Name what would test it.
- **Triggers can be seen:** a number or event, with an ISO date so `orient` raises it. Not fired? Ask, then
  move it. Fired, or a Kill Threshold hit: propose a new record, `informed-by →` the Reading. More time goes
  in the Metric's Window and Kill Threshold too.
- **The graph, not a document.** No decision memos.
