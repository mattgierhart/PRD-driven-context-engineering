---
name: learn
description: Records what happened after release, set against what we said would happen. Use to log or sort user feedback, support tickets or NPS, ask are we on track or why a number dropped, report a pilot result or an investor update, pick what to ask customers next, say what we learned, or turn a finished epic's notes into lessons.
argument-hint: "[what happened] [feedback-loop|metric-readings|continuous-discovery|harvest] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: learn
  prd-ce-status: prototype
  version: 0.1.0
---

# Learn

Learn is the PRD-CE verb for holding what happened up against what we said would happen. It starts once
real people use the release; a pilot of four counts. It reports; it never changes the plan.

## Pick a playbook

Read only the one you need.

| The person has… | Playbook | Writes |
|-----------------|----------|--------|
| A message, ticket, request or rating from a user | [feedback-loop](playbooks/feedback-loop.md) | Feedback |
| A number: a pilot count, a sudden drop, an investor update | [metric-readings](playbooks/metric-readings.md) | Readings |
| A week to plan: which need, who to talk to | [continuous-discovery](playbooks/continuous-discovery.md) | Opportunities |
| A finished epic, or notes to clear | [harvest](playbooks/harvest.md) | Lessons, and the three above |

"What did we learn?" takes the numbers first, then the feedback, then the lessons. If the ask fits none, say
so and name the verb that owns it.

**Look at these before anything else:**

| You see | Do this |
|---------|---------|
| Somebody hurt, or who could be | [feedback-loop](playbooks/feedback-loop.md) section 3, now. All else waits |
| A Reading at `Kill threshold hit` that nobody has decided on | Say so first, whatever they asked |
| A metric whose date has passed with no Reading, or only `Too early` | Ask for that number, then do what they asked |
| No Metric | Go on with feedback and lessons. A number goes to Shape first, for a target |
| No finished epic | Ask if real people use it. Yes: offer `Starts At` (protocol section 10), go on. No: stop, this is still Explore's |

## The loop

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for learn` from the project
   root, then `related "<noun>"`, singular, on the people and things in the ask. Tell the person in two
   lines what we said would happen. Outside git, copy the project first.
2. **Pick.** Choose playbook and depth; state the goal in one line. **Quick:** one message or one
   number, two questions; say what you skipped. **Standard** (default): a week's feedback, or one metric with
   its split. **Deep:** the whole pilot or epic.
3. **Work.** Ask the playbook's questions in order, two at a time, five in a sitting, and only those the
   graph and the message cannot answer. Nobody there, or no answer? Log what you have, list the questions.
4. **Write.** Read [graph-protocol.md](graph-protocol.md) before the first write of a session. Reconcile
   with existing records, get IDs from `next-id` (`CFD` or `LL`), and write `Proposed` records with typed
   links. Only the person's yes changes that status.
5. **Check and report.** Run `check` on the records you touched and fix every error. Then run `delta --since
   HEAD` (`--against <the copy>` outside git) and report in this shape:

```
Learned: <the answer to what they asked, one to three plain sentences, bad news first, no IDs>
Against target: <metric ID>: <count>, <Met | Short | Kill threshold hit | Too early>
Graph delta: +N records, +M links
Held: <claims' titles> · Did not hold: <broken claims' titles>
Needs: <need>, <how many different people>, <IDs>
Waiting for an answer: <how many users, since when>
Not enough evidence to say: <one line each>
Awaiting your review: <proposed IDs>
Next: <one concrete action, with a date>
Hand-offs: <what Explore should find out, Shape change, Decide settle, Build fix>
```

Leave out empty lines, never the first. It opens with harm to a person, then a kill threshold that was
hit. Harm steps and warnings precede the target; other drafts below. If records await review, end with the app's choice
prompt (protocol section 8); any yes counts. If they cannot answer now, leave the question in the report.

## Ground rules

- **Bad news first, unsoftened.** Give the count, the kill threshold (the stop line), and what they said
  they would do. No good number before it, no "but" after it, no "nearly". An investor or
  a happy update gets it first too, never left out; what went well may follow, counted.
- **Nobody moves the line afterwards,** with a longer window or a looser count. Only the person can, in Decide.
- **One voice is one voice,** however many messages it sends. A request is not a need, and never a feature:
  log it and find what it would let them do. One message changes plans only when the harm is severe, and
  then it is a fix.
- **Never invent evidence.** Nothing goes in a record that is not in the message, the count or the notes:
  no tidied quote, no guessed number, no reason they did not give.
- **A cause is a guess** until someone tests it. Give it to Explore as a question.
- **Earned is a limit, not an instruction.** Raise a claim only when the evidence shows what it says. Never
  lower one quietly: write what contradicts it, tell the person, and name each accepted rule or decision
  that rests on it (`related` lists them). Does it still hold? Decide asks that; you reopen nothing.
- **Stay in your lane.** Moving a target, price or stop line goes to Decide; a new target, a feature or a
  metric's definition to Shape; a defect to Build; an interview to Explore.
- **No personal details.** Write role, kind of business, ticket number. No name, phone number, email or
  account ID. In a quote `[name]` replaces them, the only edit allowed.
- **The graph, not a document.** No monthly report or retrospective file.
- **Never pad.** No link, record or score to clear a warning.

## Tools

`scripts/sot_graph.py` only reads: `orient --for learn`, `related <ID or words>` (`--depth 2`, `--limit N`),
`next-id`, `check [IDs]` and `delta`.
