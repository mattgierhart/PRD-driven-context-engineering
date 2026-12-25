<!-- Generated from shared/graph-protocol.md. Edit it there, then run shared/sync.py. -->
# Graph protocol (draft)

## 1. Records, not documents

Write one record per observation, claim, or choice, and one evidence record per source,
however many pains it names. Exception: a `Competitor` drawn from an Interview on file
names it in `Source` and `supports` no claim.

## 2. Record shape

```markdown
## CFD-012 | We can beat Chainboard on time to update for venues with 3 to 10 screens

- **Type:** Hypothesis
- **Status:** Proposed
- **Confidence:** 2/5 (three supporting records)
- **Next Target:** Would move to 3/5 if three owners with 3+ screens describe the same need
- **Source:** Competitive landscape session, 2026-12-12
- **Kill Criteria:** Fewer than 3 of 10 owners take a paid pilot within 30 days

### Statement

One or two sentences a stranger could act on. Specific people, behavior, numbers.

### Relationships

- `supported-by → CFD-004, CFD-005, CFD-007`
```

- The title is a finding or a choice ("Owners skip price changes…"), not a topic ("Price changes").
  A Metric, Persona, Journey, Epic or Test names the thing.
- Fields use exactly `- **Field:** value`; a value may wrap. It ends at the next `##` heading.
- Every record has a `### Statement`, or its type's section: `### Evidence` (verbatim quotes),
  `### Steps`, `### Scenario`, `### Options`. Metric, Epic and Lesson need neither.
- `Source` carries a full date (`2026-12-12`).

## 3. Record types and who writes them (draft)

**Must have** (`check` fails): `Type`, `Status`, `Source`, the fields in bold, and links marked
required, to a record still in force; `Confidence` on evidence and claims only (section 4). Epic, Test
and Lesson need only `Type` and what is bold. **Should have** (`check` warns): the other fields, and a
`Next Target` on evidence and claims below 5/5. Write Kill Criteria and every link too.

| Type (prefix) | What it holds | Fields | Links |
|---------------|---------------|--------|-------|
| **Explore: evidence** ||||
| `Interview` (CFD) | One conversation about past behavior | Goal, Evidence Tier, `### Bad Data` | `supports →` or `contradicts →` a claim |
| `Observation` (CFD) | One signal from someone not using it: a review, thread or job post | Evidence Tier | same |
| `Competitor` (CFD) | One alternative people use today, software or not | Category, Evidence Tier | `part-of →` a Landscape |
| **Explore: claims** ||||
| `Problem` (CFD) | Who hurts, how, at what cost | Who, Pain, Cost, Why Now, What Is Impossible | `supported-by →` evidence |
| `Pattern` (CFD) | A behavior seen in three or more evidence records | | same; `supports →` the claim it bears on |
| `Hypothesis` (CFD) | A testable bet | Kill Criteria | `supported-by →` evidence |
| `Landscape` (CFD) | The alternatives and the gap they leave | Coverage Note, if thin | same |
| **Shape** (all `designed-for →` the Target rule) ||||
| `Value` (CFD), a claim | What someone gains when a pain goes away | Framing, Value Unit, Desire Tier | `derived-from →` the pain record it answers; `supported-by →` evidence of loss or wish |
| `Metric` (KPI) | How we would know it works | Baseline, Target, Window (with its last day, `2027-01-31`), Kill Threshold, Feeds Decision | `informed-by →` the baseline's evidence |
| `Feature` (FEA) | Something we could offer | **Class**, **Priority**, `### Done When` | `derived-from →` or `informed-by →` the CFD or BR record that is its reason (required, unless an active feature `requires` it; a KPI link passes too); `designed-for → KPI` at P0 or P1; `requires → FEA` |
| `Persona` (PER) | Who a journey is for | | `informed-by →` evidence |
| `Journey` (UJ) | A person's path to the value moment | Kind, Trigger, Value Moment, `### Steps` | `informed-by →` the evidence it follows; `designed-for → PER`, and `→ KPI` when Core; `requires → FEA` |
| **Decide** ||||
| `Rule` (BR) | A product choice that limits later work | **Kind**, Reversibility, Review Trigger (event or ISO date that reopens it), `### Options` | `informed-by →` evidence; `constrains →` what it limits |
| `Decision` (TECH) | Build, buy, integrate or reuse | same as Rule | same as Rule, with one to the FEA or BR it serves |
| **Build** ||||
| `Epic` (EPIC) | One piece of work | **State**, Goal, Started, Completed, `## Session State`; Untested, for specs a demo closed without a test | `implements →` specs in scope (required); `depends-on → EPIC` |
| `Test` (TEST) | One check on a spec | **Status**, **Kind**, Result, Evidence, `### Scenario` | `verifies →` the spec (required); `informed-by →` the Feedback it answers |
| **Learn** ||||
| `Feedback` (CFD), evidence | What a user said or did after release | Evidence Tier, Channel, Disposition; Severity when there is harm | same as Interview |
| `Reading` (CFD), evidence | One measured value | Evidence Tier, Value, Window, Against Target | `monitors → KPI` (required); same as Interview |
| `Opportunity` (CFD), a claim | A need worth exploring next | | `supported-by →` evidence; `designed-for → KPI` |
| `Lesson` (LL) | What to do differently | **Status**, **Source**, **Rule**, **Why**, How To Apply, Verified (date and place last seen to hold, or `Not yet. Learned <day>`) | `derived-from →` what taught it |

Allowed values:

- Competitor `Category`: Direct, Adjacent, Workaround, Do-nothing. A Landscape needs 3, 2, 1 and 1, or
  a `Coverage Note` saying why fewer exist, never thin records.
- Value `Framing`: Negative Removal, Positive Gain, Capability Unlock, Risk Reduction.
  `Desire Tier` is not the evidence tier: 1 already paying elsewhere, 2 trying to get it, 3 asked
  unprompted, 4 agrees when prompted, 5 the builder assumes it.
- Feature `Class`: Moat, Outcome, Parity, Delta, Tier, Table Stakes. `Priority`: P0 to P3.
- Journey `Kind`: Onboarding, Core, Recovery, Power User.
- Rule `Kind`: Product Type, Target, Avoid, Wedge, Focus, Pricing, Policy. Decision `Kind`: Build, Buy,
  Integrate, Reuse. `Reversibility`: Easy, Costly, One-way.
- Epic `State`: Planned, In Progress, Testing, Complete, Rejected. Test `Kind`: Unit, Integration, Contract,
  Journey, Manual. `Result`: Not run, Passing, Failing. Write only `Passing, 2027-01-19`;
  `Evidence` says what ran or who saw it.
- Feedback `Channel`: In-app, Support, Community, Survey, Direct, Usage. `Disposition`: Explore,
  Shape, Decide, Build, Watch, Won't Fix, Closed. Won't Fix needs the person's word and a reason;
  Closed means settled and the user told.
- Reading `Against Target`: Met, Short, Kill threshold hit, Too early.

**More checks.** `check` says what is wrong and how to mend it. It fails an accepted Value at Desire Tier 5,
and a Complete epic whose specs have a `Failing` test or no `Passing` one. It warns about a feature no
Journey requires (once one exists), a One-way choice with 2/5 or less behind it, and an active record that
rests on, `requires`, is `designed-for` or (open epics) `implements` a rejected or superseded one (lessons
may). Reread it against what replaced the old record, change what no longer holds, then link the new one;
if nothing replaced it, take the link out.

**A Kill Threshold hit** warns until an accepted Rule or Decision, made since, is `informed-by` that
Reading. No later Reading or support clears it, and a claim it contradicts is never raised. A miscount
is `Rejected`, with `Decided By`. Only the person moves the line, in Decide.

**The Target link** lets a new target flag the record. It is never a feature's reason. A feature a P0
`requires` may be P0 with no metric or evidence of its own.

**Accepted risks.** A Rule, Kind Policy: "We accept the risk that…". It holds only when the risk is very
unlikely, a fix costs more than it is worth today, and it has a Review Trigger and a `Decided By`.

**Who writes what.** Write only your verb's rows, except a claim's score (section 5), a status (8), or a spec
Build corrects. Check writes nothing. Hand over in a record: the next session sees files, not your report.

## 4. Evidence, claims and choices

- **Evidence** is what one source did, paid or said. It has a tier and a `Confidence`.
- **A claim** is what evidence adds up to. It earns its `Confidence` by count (section 5).
- **A choice** (Rule, Decision, Feature, Journey, Metric, Persona) is what somebody decided to do about
  it. It has no score: the script shows the evidence behind it.

**Evidence tier** is the kind of signal, 1 strongest:

1. **Paid:** invoices, subscriptions, hired help, a budgeted job post.
2. **Workaround:** spreadsheets, scripts, manual routines.
3. **Costed complaint:** "This costs me five hours every Friday".
4. **Complaint:** "This is annoying", no cost.
5. **Speculation:** "Users probably want…". Never accept it.

**Confidence** runs the other way, to 5/5, with its basis in brackets. `Next Target` names what would
raise it. For **evidence** it rates that one observation: 2/5 generic statement; 3/5 specific past
instance; 4/5 that plus money spent, a person hired, or a script built; 5/5 repeated instances and
ongoing investment, or production behavior.

## 5. What a claim earns, and what is behind a choice (draft)

**Claims.** A claim cannot state more than its support earns: every record that `supports`
it, or that it is `informed-by` (not `derived-from`). Proposed evidence counts; rejected,
superseded and tier 5 records never do. A supporting claim counts for what it has earned, and claims that
rest only on each other add nothing.

- **1/5:** at most one supporting record · **2/5:** two · **3/5:** three at 3/5 or better
- **4/5:** five such, two at tier 1 or 2 · **5/5:** that, and one at 5/5

`check` fails a claim above that: lower it or get evidence; never pad links. Only Explore and Learn raise
one.

**Choices.** A choice is a judgment, so it can be wrong because its evidence was. Link what it is
`informed-by`, `derived-from` or `supported-by`; other links do not count. The script prints
`evidence behind it 2/5 (CFD-012)`: the strongest claim it reaches, or what its evidence would earn a
claim. Say that when you ask for a yes; never write it down. Little behind it is no bar to a
choice they can undo. Feedback and Readings count once the choice names them.

**When the evidence turns.** `check` warns when a claim under an accepted Rule or Decision falls into
doubt after `Decided By`. It may still be right: ask. New dated words, or a new choice, settle it.

## 6. Relationships

Write typed links under `### Relationships` as backticked `predicate → ID, ID` lines.

- `supports`, `contradicts`: evidence, or a Pattern → claim it makes more, or less, likely
- `informed-by`: record → evidence that shaped it
- `derived-from`: record → source it was made from; `part-of`: record → parent
- `requires`, `depends-on`: record → prerequisite; `constrains`: choice → what it limits
- `designed-for`: design → persona, metric or Target rule it serves
- `implements`: epic or code → spec it builds; `verifies`: test → spec it checks
- `monitors`: reading → metric it measured; `supersedes`: new → old record
- `conflicts-with`: records that cannot both hold in the same scope; ask the person

Inverse forms (`supported-by`, `constrained-by`) are fine. Any other needs a namespace (`explore:interviewed-at`).

## 7. Reconcile before you write (draft)

Run `related` on the key nouns, then pick the case:

1. **New.** Create it, linked to what it bears on.
2. **Strengthens** a claim. Link it `supports`.
3. **Contradicts** a claim. Link it `contradicts` and tell the person; never quietly lower the claim.
4. **Same fact, same source.** Add to that record. Two people saying the same are two records.
5. **Changed meaning.** The old record is wrong, too wide, or second-hand. Write one that `supersedes` it,
   and link the evidence that still holds: nothing carries over. A proposed old record becomes
   `Superseded` now; an accepted one waits for their yes.

## 8. Proposed, then accepted

`Status` is Proposed, Accepted, Rejected, or Superseded. New records start `Proposed`. Ask before
editing an accepted record or its evidence. An epic starts `Planned`; `In Progress`, `Complete`
(their words go in `Completed`) and `Rejected` need the person's word.

**Who accepts.** Only the person, and any yes will do: "looks good", "go ahead", a tap. It covers
records you showed, by ID, or they say they read; no others. Silence, or a question, is not one.

**Make it easy.** Show each record in a line, with the evidence behind it. Then use the app's choice
prompt, if it has one (`AskUserQuestion` in Claude Code): Accept all · Accept some · Change something ·
Not now. If not, end on one line with those choices. A One-way choice, or any new choice or claim with
nothing or one voice behind it, gets its own question.

On their yes, any verb but Check changes only `Status`, and adds their role, the date, and their words
or the option they picked. An accepted or rejected Rule or Decision, and a rejected epic, need that line:

`- **Decided By:** Founder, 2026-12-15: "Small venues only. No chains."`

**Rejecting.** A withdrawn proposal is `Rejected (withdrawn)`. Evidence is rejected for a fault in
it (wrong, miscounted, duplicate), not for being unwelcome.

## 9. Files and IDs

Run `next-id <PREFIX>` for a free ID and its file; never reuse one. IDs are plain
(`BR-004`); the sub-type goes in `Kind` or `Class`. Write below a file's template section.

**An epic is a whole file**, `epics/EPIC-NN-slug.md`. Keep the frontmatter, the `> **State**:` line
and `## Context & IDs`, where links go: the readiness scorer reads them. List each `depends-on` epic
in `depends_on_epics` too.

```markdown
---
readiness_inputs:
  work_type: epic
  depends_on_epics: []
---

# EPIC-01 | Phone to every screen

> **State**: Planned

- **Type:** Epic
- **Goal:** One sentence.

## Session State

- **Last Action:**
- **Stopping Point:**
- **Next Steps:** Numbered, concrete.
- **Context:**

## Context & IDs

- `implements → FEA-001, UJ-001`
```

## 10. Reading older PRD-CE files

Only a `- **Type:**` line with a section 3 type, under its own prefix, brings type checks. `Deprecated`
and `Withdrawn` count as inactive. Upgrade an old record's format only when changing its content.

**Already live?** On the person's word, a project may start at Decide, Shape, Build or Learn, and Check asks
for nothing from before that. One line near the top of `PRD.md`:

`> **Starts At**: Build. Founder, 2026-12-24: "Live since 2024."`
