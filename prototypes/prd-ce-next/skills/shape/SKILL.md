---
name: shape
description: Turns a proven problem into a value proposition, a first scope and the numbers that would prove it. Use to say what users would gain, add, prioritize or cut features, set acceptance criteria, scope an MVP, set success metrics (KPIs) with targets and a kill threshold before launch, or map a user journey and the persona it needs.
argument-hint: "[what to shape] [pain-to-value|outcome-metrics|feature-value-mapping|journey-mapping] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: shape
  prd-ce-status: prototype
  version: 0.1.0
---

# Shape

Shape is the PRD-CE verb for turning evidence into an offer. It works with the person to say what
someone would gain, which numbers would prove it, which few features would deliver it, and how they
would use them, then writes each as a linked record. It proposes; it never decides.

## Pick a playbook

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Say what someone gains when a pain goes away | [pain-to-value](playbooks/pain-to-value.md) | Value claims |
| Set success metrics, targets, and the point to stop | [outcome-metrics](playbooks/outcome-metrics.md) | Metrics |
| Rank features, scope a version, or cut a list down | [feature-value-mapping](playbooks/feature-value-mapping.md) | Features |
| Walk through how someone uses it, and test the scope | [journey-mapping](playbooks/journey-mapping.md) | Journeys, a short Persona |

Read only the one you need. They run in that order: a metric needs a value, a feature needs a metric and
a value people want (Desire Tier 1 to 3), a journey needs features. Run what is missing first. If the
ask fits none, say so and name the verb that owns it. Do not improvise a new method.

**Is there enough to shape from?**

| The graph has | Do this |
|---------------|---------|
| No Problem, Pattern or Opportunity with evidence that bears on this ask | Stop. Offer Explore, with the one question it should answer first |
| No Product Type or Target rule | Go on with pain-to-value. Before metrics or features, offer Decide, and say that Check blocks this move until both rules exist. If they would rather go on, name the assumption in `Source` |
| No Landscape | Go on, and say Parity and Delta are guesses without one |

## The loop

Run these five steps every time.

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for shape` from the
   project root. Its gaps and the table above pick the playbook; what users said comes first. Then run `related "<noun>"`,
   singular, on the people and things in the ask. Tell the person in two or three lines what the graph
   already knows. Outside git, copy the project to a temporary folder first: `delta` needs it.
2. **Pick.** Choose the playbook and the depth, and state the goal in one line. Depth: **quick**
   (under 15 minutes, 3 to 5 records, confidence may stay 1/5, say which steps you skipped),
   **standard** (default), **deep** (every scope item cross-checked, and a 3/5 floor where evidence
   exists, otherwise say "blocked on research").
3. **Work.** Follow the playbook with the person. Ask its questions in order, one or two at a time,
   and only those the graph cannot answer.
4. **Write.** Read [graph-protocol.md](graph-protocol.md) before the first write of a session.
   Reconcile each item with existing records, get IDs from `next-id` (`CFD`, `KPI`, `FEA`, `PER` or
   `UJ`), and write records with typed links.
   **On every record you write, link `designed-for →` the active Target rule** (one, if there are several),
   besides the links its playbook asks for. When the target changes, this shows what to reread.
   You write `Proposed`. Only the person's explicit word changes that, as protocol section 8 says. When
   they accept one, name what it rests on that is still `Proposed`.
5. **Check and report.** Run `check` on the records you touched and fix every error. Then run
   `delta` and report in this shape:

```
Shaped: <goal>, from <pain or value IDs>
Graph delta: +N records, +M links
Rests on: <the weakest record under it>, <n>/5
Scope: P0 <IDs> · P1 <IDs>
Left out: <who or what, and why in a few words>
We stop if: <metric ID, number, date>
Not enough evidence to say: <one line each>
Awaiting your review: <proposed IDs>
Next: <one concrete action>
Hand-offs: <what Explore should find out, Decide should settle, Build should sequence>
```

Leave out lines that do not apply.

## Ground rules

- **A request is not a reason.** "A customer asked", "a competitor has it" and "users will love it"
  put nothing in scope. Find the job underneath and the record that shows it. If there is none, write
  no feature: say what is missing and hand the question to Explore. If they still want it, that is a
  choice for Decide. One exception: a feature that a P0 cannot run without.
- **Never invent evidence:** no made-up needs, baselines, benchmarks or targets. "No baseline yet" is
  an answer; a plausible number is not.
- **No P0 without a reason on record:** the number it moves (a Moat names its rule too), or the P0
  feature that breaks without it. A weak bet is fine when it says so.
- **The graph, not a document.** No MVP document, feature matrix or persona sheet.
- **Stay in your lane.** Product type, target, price, and build or buy go to Decide; evidence to
  Explore; epics, tests and code to Build.
- **Never pad.** No filler values, no metrics nobody will act on, no links to clear a warning.

## Tools

`scripts/sot_graph.py` never writes and needs only Python 3.

| Command | Use |
|---------|-----|
| `orient --for shape` | What the graph knows, and the gaps Shape works on |
| `related <ID or words>` | Records about something, with links (`--depth 2` for neighbors) |
| `next-id FEA` | The next free ID and the file that owns the prefix |
| `check [IDs]` | Protocol checks (exit 1 on errors) |
| `delta --since HEAD` | What changed since the last commit, uncommitted earlier sessions included; `--against <folder>` outside git |

Add `--json` for machine-readable output and `--repo <path>` when not in the project root.
