<!-- Generated from shared/graph-protocol.md. Edit it there, then run shared/sync.py. -->
# Graph protocol (draft)

**Draft** rules are not settled.

## 1. Records, not documents

Write one record per observation, claim, or choice, and one evidence record per source,
however many pains it names (draft). Exception: a `Competitor` drawn from an Interview on file
names it in `Source` and `supports` no claim.

## 2. Record shape

```markdown
## CFD-012 | We can beat Chainboard on time to update for venues with 3 to 10 screens

- **Type:** Hypothesis
- **Status:** Proposed
- **Confidence:** 2/5 (three supporting records)
- **Next Target:** Would move to 3/5 if five owners with 3+ screens describe the same need
- **Source:** Competitive landscape session, 2026-12-12
- **Kill Criteria:** Fewer than 3 of 10 owners take a paid pilot within 30 days

### Statement

One or two sentences a stranger could act on. Specific people, behavior, numbers.

### Relationships

- `supported-by → CFD-004, CFD-005, CFD-007`
```

- The title is a finding or a choice ("Owners skip price changes…"), not a topic ("Price changes").
  A Metric, Persona, Journey, Epic or Test names the thing.
- Fields use exactly `- **Field:** value`; a value may wrap. A record ends at the next `##` heading.
- Every record has a `### Statement`, or its type's section: `### Evidence` (verbatim quotes),
  `### Steps`, `### Scenario`, `### Options`. Metric, Epic and Lesson need neither.
- `Source` carries a full date (`2026-12-12`).

## 3. Record types and who writes them (draft)

**Must have** (`check` fails): `Type`, `Status`, `Confidence`, `Source`, the fields in bold, and links
marked required, to a record still in force. Epic, Test and Lesson need only `Type` and what is bold.
**Should have** (`check` warns): the other fields, and below 5/5 a `Next Target` on evidence, claims,
features, rules and decisions. Write Kill Criteria and every link too.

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
| `Value` (CFD), a claim | What someone gains when a pain goes away | Framing, Value Unit, Desire Tier | `derived-from →` the pain record it answers; `supported-by →` evidence that people want it |
| `Metric` (KPI) | How we would know it works | Baseline, Target, Window (with its last day, `2027-01-31`), Kill Threshold, Feeds Decision | `informed-by →` the baseline's evidence |
| `Feature` (FEA) | Something we could offer | **Class**, **Priority**, `### Done When` | `derived-from →` or `informed-by →` the CFD or BR record that is its reason (required, unless an active feature `requires` it; a KPI link passes too); `designed-for → KPI` at P0 or P1; `requires → FEA` |
| `Persona` (PER) | Who a journey is for | | `informed-by →` evidence |
| `Journey` (UJ) | A person's path to the value moment | Kind, Trigger, Value Moment, `### Steps` | `informed-by →` the evidence it follows; `designed-for → PER`, and `→ KPI` when Core; `requires → FEA` |
| **Decide** ||||
| `Rule` (BR) | A product choice that limits later work | **Kind**, Reversibility, Review Trigger (event or ISO date that reopens it), `### Options` | `informed-by →` evidence; `constrains →` what it limits |
| `Decision` (TECH) | Build, buy, integrate or reuse | same as Rule | same as Rule, with one to the FEA or BR it serves |
| **Build** ||||
| `Epic` (EPIC) | One slice of work | **State**, Goal, Started, Completed, `## Session State` | `implements →` specs in scope (required); `depends-on → EPIC` |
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
- Rule `Kind`: Product Type, Target, Avoid, Wedge, Focus, Policy. Decision `Kind`: Build, Buy,
  Integrate, Reuse. `Reversibility`: Easy, Costly, One-way.
- Epic `State`: Planned, In Progress, Testing, Complete, Rejected. Test `Kind`: Unit, Integration, Contract,
  Journey, Manual. `Result`: Not run, Passing, Failing. Write only `Passing, 2027-01-19`;
  `Evidence` says what ran or who saw it.
- Feedback `Channel`: In-app, Support, Community, Survey, Direct, Usage. `Disposition`: Explore,
  Shape, Decide, Build, Watch, Won't Fix, Closed. Won't Fix needs the person's word and a reason;
  Closed means settled and the user told. Brackets may add a few words.
- Reading `Against Target`: Met, Short, Kill threshold hit, Too early.

**More checks.** `check` fails an accepted Value at Desire Tier 5, and a Complete epic whose specs
have a `Failing` test or no `Passing` one. It warns about any other `Failing` test; a Complete
epic's untested specs, unrun tests, open boxes or missing `Completed`; an epic started before one it
`depends-on` is Complete; a user's fault no test shows; a feature no
Journey requires (once one exists); a One-way choice at 2/5 or less; and an active record that rests on, `requires`, is `designed-for` or (open epics)
`implements` a rejected or superseded one (lessons may). Reread it against what replaced the old
record, change what no longer holds, then link the new one; if nothing replaced it, take the link
out and rescore it.

**A Kill Threshold hit** warns until an accepted Rule or Decision, made since, is `informed-by` that
Reading. No later Reading or support clears it: a claim it
contradicts stays contested, never raised. A miscount is `Rejected`, with `Decided By`. Only the
person moves the line, in Decide.

**The Target link** says who a record is for, so a new target flags it. Once a Target rule is in
force, `check` warns without one. It is never a feature's reason.

**Enabling features.** A feature a P0 `requires` may be P0 with no metric or evidence of its own,
at 1/5.

**Accepted risks.** A Rule, Kind Policy: "We accept the risk that…". It holds
only when the risk is very unlikely, a fix costs more than it is worth today, and it has a Review
Trigger and the person's words in `Decided By`.

**Who writes what.** Write only your verb's rows; Check writes nothing. Hand over in a record: the next
session sees files, not your report. Exceptions: a claim's score (section 5), a status (8), a spec Build corrects.

## 4. Evidence tier and confidence

They run opposite ways: name both (draft).

**Evidence tier** is the kind of signal, 1 strongest:

1. **Paid:** invoices, subscriptions, a budgeted job post.
2. **Workaround:** spreadsheets, scripts, hired help, a manual routine they repeat.
3. **Costed complaint:** "This costs me five hours every Friday".
4. **Complaint:** "This is annoying", no cost.
5. **Speculation:** "Users probably want…". Never accept it.

**Confidence** says how far to trust a record, 1/5 to 5/5 (strongest), with its basis in brackets. A
`Next Target` names the evidence that would raise it.

For an **evidence record**, confidence rates that one observation: 2/5
generic statement; 3/5 specific past instance; 4/5 that plus money spent, a person hired, or a
script built; 5/5 repeated instances and ongoing investment, or production behavior.

**Readings (draft).** Tier 1 counts money, 2 what people did, 3 what they reported. Confidence is
5/5 for real use over the full `Window`, 4/5 for a pilot, 3/5 for one site or run. Say how many
sites and events. A later Reading, same metric and start date, `supersedes` the earlier one.

## 5. Confidence is earned or borrowed (draft)

**Earned: claims.** A claim cannot state more than its support earns: every record that `supports`
it, or that it is `informed-by` (not `derived-from`). Proposed evidence counts; rejected,
superseded and tier 5 records never do. A supporting claim counts for no more than it has earned,
and only when its chain reaches evidence: claims that rest on each other add nothing.

- **1/5:** zero or one supporting record
- **2/5:** two or more
- **3/5:** three or more at 3/5 or better
- **4/5:** five or more such, two at tier 1 or 2
- **5/5:** all of that, and one at 5/5

**Borrowed: Persona, Feature, Journey, Metric, Rule, Decision.** To state more than 1/5, these need an
active record they are `informed-by`, `derived-from` or `supported-by`; `designed-for`, `requires` and
`constrains` never lend. The ceiling is the higher of:

- the strongest claim, choice or design among them, at its stated score, capped at its own ceiling
- what the evidence among them would earn a claim

Feedback and Readings lend only to a record that names them. A 2/5 bet
may be accepted, if it says so.

**Your own systems.** "We already run this" lends no confidence. Name the file or invoice in `Source` and
Options; if the score matters, hand Explore an Observation.

**Changing a score.** `check` fails a record above its ceiling (`over-claimed`): lower it or get
evidence; never pad links. Only Explore and Learn may raise a claim.

## 6. Relationships

Write typed links under `### Relationships` as backticked `predicate → ID, ID` lines.

- `supports`, `contradicts`: evidence, or a Pattern → claim it makes more, or less, likely
- `informed-by`: record → evidence that shaped it
- `derived-from`: record → source it was made from
- `part-of`: record → parent
- `requires`, `depends-on`: record → prerequisite
- `constrains`: rule or decision → what it limits
- `designed-for`: design → persona, metric or Target rule it serves
- `implements`: epic or code → spec it builds; `verifies`: test → spec it checks
- `monitors`: reading → metric it measured
- `supersedes`: new → old record
- `conflicts-with`: records that cannot both hold in the same scope; ask the person

Inverse forms (`supported-by`, `informs`, `has-part`, `verified-by`) are fine. Any other
needs a namespace (`explore:interviewed-at`).

## 7. Reconcile before you write (draft)

Run `related` on the key nouns, then pick the case:

1. **New.** Create it, linked to what it bears on.
2. **Strengthens** a claim. Create the evidence record with `supports`.
3. **Contradicts** a claim. Create it with `contradicts` and tell the person; never quietly lower
   or delete the claim.
4. **Same fact, same source**, or a copy of it. Add to that record. Two people reporting the same thing
   are two records.
5. **Changed meaning.** The old record is wrong or narrower now, or second-hand when you have the
   first-hand account. Write a new record that `supersedes` it, and link the evidence that still
   holds: nothing carries over. A proposed old record becomes `Superseded` now; an accepted one
   waits for the person's yes.

## 8. Proposed, then accepted (draft)

`Status` is Proposed, Accepted, Rejected, or Superseded. New records start `Proposed`. Ask before
editing an accepted record or its evidence. An epic starts `Planned`; `In Progress`, `Complete`
(their words go in `Completed`) and `Rejected` need the person's word. Build sets `Testing` once only test runs and walk-throughs are left, and `In Progress` again when one fails.

**Who accepts.** Only the person. On their explicit word in the session, any verb but Check may set
any record `Accepted` or `Rejected`. Change only `Status`, and add their role, date and words. The
quote must cover that record: "accept everything" covers only what you read back. `check` fails an
accepted Rule or Decision without that line, and warns on a rejected one or a rejected epic:

`- **Decided By:** Founder, 2026-12-15: "Small venues only. No chains."`

**Rejecting.** A withdrawn proposal is `Rejected (withdrawn)`. Evidence is rejected for a fault in
it (wrong, miscounted, duplicate), not for being unwelcome.

## 9. Files and IDs

Run `next-id <PREFIX>` for the next free ID and its file; never reuse an ID. IDs are plain
(`BR-004`); the sub-type goes in `Kind` or `Class`. Write records below a file's template section.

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

Only a `- **Type:** X` line, X a section 3 type under its own prefix, brings type checks. `Deprecated`
and `Withdrawn` count as inactive. Upgrade an old record's format only when changing its content.
