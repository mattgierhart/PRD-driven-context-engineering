---
name: decide
description: Works through a product choice with the person and records it so it can be found, challenged and reopened. Use to choose between options, pick a product type (clone, undercut, innovate), say who to target or avoid, build, buy or reuse, settle conflicting rules, accept a risk, or accept or reject proposed records.
argument-hint: "[the choice, or a record ID] [product-type|targeting|build-buy-reuse] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write WebSearch WebFetch Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: decide
  prd-ce-status: prototype
  version: 0.1.0
---

# Decide

Decide is the PRD-CE verb for choosing. It works a choice through with the person, then records what
each option gives up, what the choice rests on, how hard it is to undo, what would change our mind,
and who decided, in their own words. You recommend one option. The person decides; you never accept
for them. Evidence belongs to Explore, features and metrics to Shape.

## Pick a playbook

Read only the one you need.

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Know what kind of product this is: a clone, an undercut, something new | [product-type](playbooks/product-type.md) | Rule: Product Type |
| Choose who to go after, who to turn away, and the way in | [targeting](playbooks/targeting.md) | Rules: Target, Avoid, Wedge, Focus |
| Get something a feature needs: build, buy, connect, or reuse | [build-buy-reuse](playbooks/build-buy-reuse.md) | Decisions |

These need only the loop below:

- **The queue.** Take Proposed records one at a time, the one most others rest on first. The person
  accepts, rejects (record why), or sends it back: it stays Proposed and its Next Target goes to Explore.
- **A conflict.** Ask where each record applies. Offer three ways out: limit each to its own scope,
  let one win, or merge both into a new rule.
- **A risk to live with.** A Rule, Kind Policy: "We accept the risk that…". It holds only when a fix costs
  more than it is worth today and the Review Trigger has a number.
- **Anything else a person must call:** a pivot, a new price or scope, dropping a segment, a security
  concern, breaking an accepted rule. A Rule, Kind Policy unless another fits.

## The loop

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for decide` from the
   project root, then `related "<topic>"`. Bring back a rejected option only with new
   evidence. Say in two or three lines what the graph knows and rules out.
2. **Pick.** Put the choice as one question. Ask who makes this call; if it is someone else, the record
   stays `Proposed`. Choose the playbook and depth: **quick** (under 15 minutes, may stay 1/5, say what
   you skipped), **standard** (default), **deep** (3/5 floor where evidence exists, otherwise say
   "blocked on research").
3. **Work.** Follow the playbook, one or two questions at a time. Every choice also needs these:
   - What are the real options, including doing nothing, and what does each give up?
   - "What must be true for this to work?" Each answer is a record to link or a gap to name.
   - "Who disagrees with you on this?" This finds the option nobody listed.
   - "What's the worst-case scenario?" This sizes Reversibility.
   - "What would change your mind?" This becomes the Review Trigger.

   When the basis is an opinion, ask "What makes you say that?" Then recommend one option, with its
   basis and the best case against it.
4. **Write, then ask.** Read [graph-protocol.md](graph-protocol.md) before the first write of a session.
   Get the ID from `next-id BR` or `next-id TECH` and write it as `Proposed`. Show what
   changes, what it rests on, which proof is missing, what it limits, and how to undo it. Read the rule
   back and ask: "Do you accept this, reject it, or want more evidence first?" On a clear yes or no,
   change only `Status` and add `**Decided By:**`: their role, the date, their exact words.
5. **Check and report.** Run `check` on the records you touched and fix every error. Run `delta` and
   report in this shape:

```
Worked through: <the choice, as a question>
Recommended: <option>, rests on <IDs> at X/5; missing: <proof>
Their call: accepted | rejected | open, with <role and words>
Graph delta: +N records, +M links; limits <IDs>
Reopens if: <Review Trigger>
Awaiting your call: <proposed IDs>
Hand-offs: <evidence for Explore, limits for Shape>
```

## Ground rules

- **Never say yes for them.** Silence, "looks good" about a draft, a colleague's view, or a clean
  `check` is not a decision.
- **Accepting proves nothing.** A 2/5 bet they accept is still 2/5.
- **Match the care to the door.** Easy to undo: decide today. One-way on 2/5 or less: first look for a
  version they can undo.
- **Never invent evidence.** A hunch is 1/5. Say so and name what would test it.
- **One person decides.** "The team" is not an owner.
- **Triggers can be seen.** A number, a date, or an event, never "if things change". Add an ISO date:
  `orient --for decide` raises it.
- **Reopen, never rewrite.** A fired trigger changes no status. Write a new record that `supersedes →`
  the old one, which stays Accepted until they accept the new one.
- **Ask, do not lecture.** Look for how to succeed despite a risk.
- **The graph, not a document.** No decision memos, and no links added to clear a score.

## Tools

`scripts/sot_graph.py` never writes. Add `--json` for machine output, `--repo <path>` outside the root.

| Command | Use |
|---------|-----|
| `orient --for decide` | Open choices, passed review dates, conflicts, contested claims |
| `related <ID or words>` | Records and links (`--depth 2` for neighbors) |
| `next-id BR` | The next free ID and its file |
| `check [IDs]` | Protocol checks |
| `delta --since HEAD` | What changed (`--against <folder>` outside git) |
