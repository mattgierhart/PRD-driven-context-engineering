---
name: learn
description: Records what happened after release and what it should change. Use to log or sort user feedback, support tickets or NPS, see how a metric or pilot is tracking against its target or kill threshold, ask why a number dropped, plan weekly customer conversations, say what we learned, or turn notes from a finished epic into lessons.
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
real people use the release; a paid pilot of four counts. It records what they said and did, what the numbers
came to, and what we would do differently, each linked to the claim or metric it tests. It reports; it never
changes the plan.

## Pick a playbook

Read only the one you need.

| The person has… | Playbook | Writes |
|-----------------|----------|--------|
| A message, ticket, request or rating from a user | [feedback-loop](playbooks/feedback-loop.md) | Feedback |
| A number: a metric, a pilot count, a sudden drop | [metric-readings](playbooks/metric-readings.md) | Readings |
| A week to plan: which need, who to talk to | [continuous-discovery](playbooks/continuous-discovery.md) | Opportunities |
| A finished epic, or notes to clear | [harvest](playbooks/harvest.md) | Lessons, and the three above |

"What did we learn?" takes the numbers first, then the feedback, then the lessons. If the ask fits none, say
so and name the verb that owns it. After an outage, log only what users felt.

**Look at these before anything else:**

| The graph has | Do this |
|---------------|---------|
| A Reading at `Kill threshold hit` that nobody has decided on | Say so first, whatever they asked |
| A metric whose date has passed with no Reading | Ask for that number first, then do what they asked |
| No Metric | Go on with feedback and lessons. For a number, offer Shape: with no target set beforehand, any number looks fine |
| No finished epic | Ask if real people use it. If so, go on. If not, stop: this is still Explore's |

## The loop

Run these five steps every time.

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for learn` from the project
   root, then `related "<noun>"`, singular, on the people and things in the ask. Tell the person in two or
   three lines what we said would happen. Outside git, copy the project to a temporary folder first:
   `delta` needs it.
2. **Pick.** Choose the playbook and the depth, and state the goal in one line. **Quick:** one message or one
   number, in minutes; say what you skipped. **Standard** (default): a week's feedback, or one metric with
   its split. **Deep:** the whole pilot or epic: every metric, all open feedback, the lessons.
3. **Work.** Ask the playbook's questions in order, one or two at a time, and only those the graph and the
   message cannot answer.
4. **Write.** Read [graph-protocol.md](graph-protocol.md) before the first write of a session. Reconcile
   with existing records, get IDs from `next-id` (`CFD` or `LL`), and write records with typed links. You
   write `Proposed`. Only the person's explicit word changes that, as protocol section 8 says.
5. **Check and report.** Run `check` on the records you touched and fix every error. Then run `delta --since
   HEAD` (`--against <folder>` outside git) and report in this shape:

```
Learned: <the answer to what they asked, one plain sentence, bad news first, no IDs>
Against target: <metric ID>: <count>, <Met | Short | Kill threshold hit | Too early>
Graph delta: +N records, +M links
Held: <claims reality backed> · Did not hold: <claims it broke>
Themes: <need>, <how many different people>, <IDs>
Waiting for an answer: <how many users, since when>
Not enough evidence to say: <one line each>
Awaiting your review: <proposed IDs>
Next: <one concrete action, with a date>
Hand-offs: <what Explore should find out, Shape change, Decide settle, Build fix>
```

Leave out lines that do not apply, but never the first. A kill threshold that was hit is always the first.

## Ground rules

- **Bad news first, unsoftened.** Give the count, the line, and what they said they would do. No good
  number before it, no "but" after it, no "nearly", also in what they send to others.
- **Nobody moves the line afterwards,** not with a longer window, a looser count, or two more who are "about
  to sign". Only the person can, in Decide.
- **One voice is one voice,** however many messages it sends. A request is not a need, and never a feature:
  log it and find what it would let them do. One message changes plans only when the harm
  is severe, and then it is a fix.
- **Never invent evidence.** Nothing goes in a record that is not in the message, the count or the notes:
  no tidied quote, no guessed number, no reason they did not give.
- **A cause is a guess** until someone tests it. Give it to Explore as a question.
- **Earned is a limit, not an instruction.** Raise a claim only when the evidence shows what it says. Never
  lower one quietly: write what contradicts it and tell the person.
- **Stay in your lane.** A target, price or stop line goes to Decide; a feature or a metric's definition to
  Shape; a defect to Build; an interview to Explore.
- **No personal details:** role, kind of business, ticket number. No name, email or account ID.
- **The graph, not a document.** No monthly report, no retrospective file.
- **Never pad.** No link, record or score to clear a warning.

## Tools

`scripts/sot_graph.py` only reads: `orient --for learn` (metrics due, open feedback, stale lessons),
`related <ID or words>` (`--depth 2` for neighbors, `--limit N` when a list was cut), `next-id`, `check [IDs]`
(exit 1 on errors) and `delta`. Add `--repo <path>` outside the project root.
