---
name: shape
description: Turns a proven problem into a value proposition, a first scope and the numbers that would prove it. Use to say what users would gain, add, prioritize or cut features, set acceptance criteria, scope an MVP, set success metrics (KPIs) with targets and a kill threshold before launch, or map a user journey and the persona it needs.
argument-hint: "[what to shape] [pain-to-value|feature-value-mapping|journey-mapping] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: shape
  prd-ce-status: prototype
  version: 0.1.0
---

# Shape

Shape turns evidence into an offer: what someone would gain, which numbers would
prove it, which few features would deliver it, and how they would use them. It works this out with the
person and writes linked records. It proposes; it never decides.

## Pick a playbook

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Say what someone gains when a pain goes away | [pain-to-value](playbooks/pain-to-value.md) | Value claims |
| Set success metrics and the point to stop; rank features, scope a version, cut a list down | [feature-value-mapping](playbooks/feature-value-mapping.md) | Metrics, Features |
| Walk through how someone uses it, and test the scope | [journey-mapping](playbooks/journey-mapping.md) | Journeys, a short Persona |

Read only the one you need. They run in that order: a metric needs a value people want (Desire Tier 1 to
3), a feature needs a metric, a journey needs features. Run what is missing first. If the ask fits none,
name the verb that owns it.

**Is there enough to shape from?**

| The graph has | Do this |
|---------------|---------|
| No Problem, Pattern or Opportunity with evidence that bears on this ask | Stop. Rank nothing, even as a guess. Offer Explore, with the one question it should answer first |
| No Product Type or Target rule | Go on with pain-to-value. Before metrics or features, offer Decide: Check blocks this move until both exist. If they go on anyway, name the assumption in `Source` |
| No Landscape | The same, but offer Explore. Until then, Parity and Delta are guesses |
| A live product with no early records | On their word, add the `Starts At` line (protocol section 10). It lifts the two rows above, not a feature's need for a reason |

## The loop

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for shape` from the
   project root. Its gaps and the table above pick the playbook; what users said comes first. Run
   `related "rule"` and note what each accepted rule limits, then `related "<noun>"`, singular, on the
   people and things in the ask. Say in two or three lines what the graph knows. Outside git, copy
   the project to a temporary folder first, for `delta`.
2. **Pick.** Choose the playbook and the depth, and state the goal in one line. Depth: **quick**
   (under 15 minutes, 3 to 5 records, say which steps you skipped), **standard** (default), **deep** (every
   scope item cross-checked, 3/5 or better behind each P0, or say "blocked on research").
3. **Work.** Follow the playbook. Ask its questions in order, one or two at a time, and only those the
   graph cannot answer. For a short set of answers, use the app's choice prompt (`AskUserQuestion` in Claude
   Code), or one line of options. If they cannot answer now, never wait: go on, mark what you assumed, and
   put one question in the report.
4. **Write.** Read [graph-protocol.md](graph-protocol.md) before the first write of a session.
   Reconcile each item with existing records, get IDs from `next-id` (`CFD`, `KPI`, `FEA`, `PER` or
   `UJ`), and write `Proposed` records with typed links. **On every record you write, link
   `designed-for →` the active Target rule** (one, if there are several). Only a Value has `Confidence` and
   `Next Target`. The rest are choices: `related <ID>` prints the evidence behind each. Say it; never write it
   down.
5. **Check, report, ask.** Run `check` on the records you touched and fix every error. Then run
   `delta --since HEAD` (outside git, `--against <folder>`) and report, without lines that do not apply:

```
Shaped: <goal>, from <pain or value IDs>
Graph delta: +N records, +M links
Rests on: <the weakest claim under it>, <n>/5
Scope: P0 <IDs> · P1 <IDs>
Left out: <who or what, and why>
We stop if: <metric ID, number, date>
Not enough evidence to say: <one line each>
Awaiting your review: <ID, title, evidence behind it, what it assumes>
Next: <one concrete action>
Hand-offs: <questions for Explore, choices for Decide>
```

If records await review, end with one choice prompt: Accept all · Accept some · Change something · Not now.
One with nothing or a single voice behind it gets its own question. Any yes counts, for the records just
shown (protocol section 8). Name what an accepted one rests on that is still `Proposed`.

## Ground rules

- **A request is not a reason.** "A customer asked", "a competitor has it" and "users will love it"
  put nothing in scope. Find the job underneath and the record that shows it. If there is none, write
  no feature: say what is missing and hand the question to Explore. If they still want it, that is
  Decide's. One exception: what a P0 cannot run without.
- **Never invent evidence:** no made-up needs, baselines, benchmarks or targets. "No baseline yet" is
  an answer; a plausible number is not.
- **No P0 without a reason on record:** the number it moves (a Moat names its rule too), or the P0
  feature that breaks without it. Thin evidence is fine when you say so.
- **A limit from Decide holds.** Put it in the feature's `### Done When`, link `constrained-by →` the rule,
  and leave out what it forbids. Only Decide lifts it.
- **The graph, not a document.** No MVP document, feature matrix or persona sheet.
- **Stay in your lane.** Product type, target, price, and build or buy go to Decide; evidence to
  Explore; epics, tests and code to Build.
- **Never pad.** No filler values, and no links to clear a warning.

## Tools

`scripts/sot_graph.py` never writes. `related <ID> --depth 2` shows neighbors, and `--limit N` a longer list.
`delta` also counts earlier sessions nobody committed.
