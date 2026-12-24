<!-- Generated from shared/graph-protocol.md. Edit it there, then run shared/sync.py. -->
# Graph protocol (draft)

How every PRD-CE verb writes what it learns into the Source of Truth, so the next session can build
on it. Headings, fields and links follow the V2 blueprint (sections 6.6, 6.7); the 1 to 5 score,
proposed records in the SoT, and epics as whole files are this prototype's own. Rules marked
**draft** are working choices the author has not settled.

`orient`, `related`, `next-id` and `check` are commands of this skill's `scripts/sot_graph.py`, run
from the project root. `check <IDs>` tests only those.

## 1. Records, not documents

Write one durable record per observation, claim, or choice. One source gives one evidence record,
however many pains it names (draft).

## 2. Record shape

```markdown
## CFD-012 | We can beat SignStack on time to update for venues with 3 to 10 screens

- **Type:** Hypothesis
- **Status:** Proposed
- **Confidence:** 2/5 (three supporting records, two of them interviews)
- **Next Target:** Would move to 3/5 if five owners with 3+ screens describe the same need
- **Source:** Competitive landscape session, 2026-12-12
- **Kill Criteria:** Fewer than 3 of 10 reachable owners agree to a paid pilot within 30 days

### Statement

One or two sentences a stranger could act on. Specific people, behavior, numbers.

### Relationships

- `supported-by → CFD-004, CFD-005, CFD-007`
```

- The title is a finding or a choice ("Owners skip price changes…"), not a topic ("Price changes").
  A Metric, Persona, Journey, Epic or Test just names the thing.
- Fields use exactly `- **Field:** value`. A record ends at the next `##` heading.
- Every record has a `### Statement`, or its type's own section: `### Evidence` (verbatim quotes),
  `### Steps`, `### Scenario`, `### Options`. Metric, Epic and Lesson need neither.
- `Source` carries a full date (`2026-12-12`): `orient --for check` finds stale claims by it. Numbers
  keep their units and source.

## 3. Record types and who writes them (draft)

**Must have** (`check` fails): `Type`, `Status`, `Confidence`, `Source`, the fields in bold, and links
marked required. Epic, Test and Lesson carry no confidence and need only `Type` and what is bold.
**Should have** (`check` warns): the other fields, and below 5/5 a `Next Target` on evidence, claims,
features, rules and decisions. `check` does not look for Kill Criteria or every link; write them anyway.

| Type (prefix) | What it holds | Fields | Links |
|---------------|---------------|--------|-------|
| **Explore: evidence** ||||
| `Interview` (CFD) | One conversation about past behavior | Goal, Evidence Tier, `### Bad Data` | `supports →` or `contradicts →` a claim |
| `Observation` (CFD) | One public or secondhand signal: a review, thread, job post, pricing page | Evidence Tier | same |
| `Competitor` (CFD) | One alternative people use today, software or not | Category, Evidence Tier | `part-of →` a Landscape |
| **Explore: claims** ||||
| `Problem` (CFD) | Who hurts, how, at what cost | Who, Pain, Cost, Why Now, What Is Impossible | `supported-by →` evidence |
| `Pattern` (CFD) | A behavior seen in three or more evidence records | | same; `supports →` the claim it bears on |
| `Hypothesis` (CFD) | A testable bet | Kill Criteria | `supported-by →` evidence |
| `Landscape` (CFD) | The alternatives and the gap they leave | | same |
| **Shape** ||||
| `Value` (CFD), a claim | What someone gains when a pain goes away | Framing, Value Unit, Desire Tier | `derived-from →` the Problem, Pattern or interview that shows the pain; `supported-by →` evidence that people want it |
| `Metric` (KPI) | How we would know it works | Baseline, Target, Window, Kill Threshold, Feeds Decision | `informed-by →` the baseline's evidence |
| `Feature` (FEA) | Something we could offer | **Class**, **Priority**, `### Done When` | `derived-from →` or `informed-by →` the CFD or BR record that is its reason (required; `designed-for → KPI` passes too); `requires → FEA` |
| `Persona` (PER) | Who a journey is for | | `informed-by →` evidence |
| `Journey` (UJ) | A person's path to the value moment | Kind, Trigger, Value Moment, `### Steps` | `informed-by →` the evidence it follows; `designed-for → PER`, and `→ KPI` when Core; `requires → FEA` |
| **Decide** ||||
| `Rule` (BR) | A product choice that limits later work | **Kind**, Reversibility, Review Trigger, `### Options` | `informed-by →` evidence; `constrains →` what it limits |
| `Decision` (TECH) | Build, buy, integrate or reuse | same as Rule | same as Rule |
| **Build** ||||
| `Epic` (EPIC) | One slice of work | **State**, Goal, `## Session State` | `implements →` specs in scope (required); `depends-on → EPIC` |
| `Test` (TEST) | One check on a spec | **Status**, **Kind**, Result, `### Scenario` | `verifies →` the spec (required) |
| **Learn** ||||
| `Feedback` (CFD), evidence | What a user said or did after release | Evidence Tier, Channel, Disposition | same as Interview |
| `Reading` (CFD), evidence | One measured value | Evidence Tier, Value, Window | `monitors → KPI` (required); same as Interview |
| `Opportunity` (CFD), a claim | A need worth exploring next | | `supported-by →` evidence; `designed-for → KPI` |
| `Lesson` (LL) | What to do differently | **Status**, **Source**, **Rule**, **Why**, How To Apply, Verified (date) | `derived-from →` what taught it |

A required link must reach a record still in force. Allowed values:

- Competitor `Category`: Direct, Adjacent, Workaround, Do-nothing.
- Value `Framing`: Negative Removal, Positive Gain, Capability Unlock, Risk Reduction. `Desire Tier`
  is not the evidence tier: 1 already paying elsewhere, 2 already trying to get it, 3 asked
  unprompted, 4 agrees when prompted, 5 the builder assumes it.
- Feature `Class`: Moat, Outcome, Parity, Delta, Tier, Table Stakes. `Priority`: P0 to P3.
- Journey `Kind`: Onboarding, Core, Recovery, Power User.
- Rule `Kind`: Product Type, Target, Avoid, Wedge, Focus, Policy. Decision `Kind`: Build, Buy,
  Integrate, Reuse. `Reversibility`: Easy, Costly, One-way.
- Epic `State`: Planned, In Progress, Testing, Complete. Test `Kind`: Unit, Integration, Contract,
  Journey, Manual. Test `Result`: not run, pass or fail, with the date.

A `Review Trigger` names the event or ISO date that reopens the choice; `orient --for decide` lists the
dates that have passed.

**Shape checks.** `check` fails an accepted Value at Desire Tier 5. It warns about a Core journey with
no KPI, 15 or more steps, and, once a Journey exists, any feature no Journey requires.

**Accepted risks.** A risk the person chooses to live with is a Rule, Kind Policy, with a Review
Trigger: "We accept the risk that…". There is no risk type.

**Who writes what.** Write only your verb's rows; Check writes nothing. Work for another verb goes in
your report as a hand-off. The one exception is a status the person sets (section 8).

## 4. Evidence tier and confidence

They run in opposite directions, so always name both (draft).

**Evidence tier** says what kind of signal one observation is, 1 strongest:

1. **Paid:** invoices, subscriptions, a job post with a budget for the manual work.
2. **Workaround:** spreadsheets, scripts, hired help, a manual routine they repeat.
3. **Costed complaint:** "This costs me five hours every Friday".
4. **Complaint:** "This is annoying", with no cost attached.
5. **Speculation:** "Users probably want…". Not evidence. Never accept it.

**Confidence** says how much to trust a record, from 1/5 to 5/5 (strongest), with the basis in brackets
after it. A `Next Target` names the evidence that would raise it.

For an **evidence record**, confidence rates that one observation (Mom Test calibration): 2/5 generic
statement · 3/5 specific past instance · 4/5 specific instance plus money spent, a person hired, or a
script built · 5/5 repeated instances and ongoing investment, or production behavior.

**Readings (draft).** Tier 1 if the reading counts money, 2 if it counts what people did, 3 if they
reported it themselves. Confidence is 5/5 for real use over the full `Window`, 4/5 for a pilot, 3/5
for one site or one run. Say how many sites and events are behind the number.

## 5. Confidence is earned or borrowed (draft)

**Earned: claims.** A claim cannot state more than its support earns: every record that `supports →`
it, plus every record it is `informed-by`. Proposed evidence counts; rejected, superseded and tier 5
records never do. A claim used as support counts for no more than it has earned, and only when
its chain reaches evidence: claims that rest on each other add nothing.

- **1/5:** zero or one supporting record
- **2/5:** two or more
- **3/5:** three or more at 3/5 or better
- **4/5:** five or more at 3/5 or better, at least two of them tier 1 or 2
- **5/5:** all of that, with at least one at 5/5

`derived-from` says where a claim came from; it does not support it.

**Borrowed: Persona, Feature, Journey, Metric, Rule, Decision.** To state more than 1/5, these need an
active record they are `informed-by`, `derived-from` or `supported-by`; `designed-for`, `requires` and
`constrains` never lend. The ceiling is the higher of:

- the strongest claim, choice or design among them, at what it has earned or borrowed
- what the evidence among them would earn a claim on the ladder above

So one 4/5 interview lends 1/5, and a 2/5 claim plus that interview still lends 2/5. A 2/5 bet may be
accepted; it must say it is 2/5.

**Your own systems.** "We already run this" lends no confidence. Name the file or invoice in `Source`;
if the score matters, hand Explore an Observation.

`check` flags records above their ceiling as `over-claimed`. `orient` lists `contested` claims, which
evidence contradicts; `check` hides them while support is stronger, unless `--verbose`. Lower the score
or go get evidence; never pad links.

## 6. Relationships

Write typed links under `### Relationships` as backticked `predicate → ID, ID` lines. An arrow in a
sentence is prose, not a link.

- `supports` / `contradicts`: evidence, or a Pattern → claim it makes more, or less, likely
- `informed-by`: record → evidence that shaped it
- `derived-from`: record → source it was made from
- `part-of`: record → parent
- `requires` / `depends-on`: record → prerequisite
- `constrains`: rule → what it limits
- `designed-for`: design → persona or metric it serves
- `implements` / `verifies`: epic or code → spec it builds / test → spec it checks
- `monitors`: reading → metric it measured
- `supersedes`: new → old record it replaces; keep the old one
- `conflicts-with`: record ↔ record; both cannot hold in the same scope, so ask the person

Inverse forms (`supported-by`, `informs`, `has-part`, `verified-by`) are fine. A predicate outside the
list needs a namespace (`explore:interviewed-at`) or `check` fails. A bare ID in prose counts as an
untyped `references`.

## 7. Reconcile before you write (draft)

Before creating any record, run `related` on its key nouns and pick the case:

1. **New.** Nothing similar exists. Create it and link it to what it bears on.
2. **Strengthens** an existing claim. Create the evidence record with `supports →`; raise the claim's
   score only if its ceiling allows.
3. **Contradicts** an existing claim. Create it with `contradicts →` and tell the person. Do not
   quietly lower or delete the claim.
4. **Same fact.** The same source, or a copy of it, is already recorded. Add to that record; if it is
   accepted, ask first. Another person saying the same thing is case 2.
5. **Changed meaning.** The old record is wrong or narrower now. Write a new record that
   `supersedes →` it, and link the evidence that still holds: nothing carries over. A proposed old
   record becomes `Superseded` now; an accepted one only when the person accepts the new one.

## 8. Proposed, then accepted (draft)

`Status` is Proposed, Accepted, Rejected, or Superseded. A withdrawn proposal is `Rejected (withdrawn)`.
Agents write `Proposed`. Ask before editing an accepted record or its evidence. An epic starts
`Planned` and moves to `In Progress` only on the person's word.

**Who accepts.** Only the person. On their explicit word in the session, any verb except Check may set
`Accepted` or `Rejected` on any record. Change only `Status`, and add their role, the date, and their
words. `check` fails an accepted Rule or Decision without that line:

`- **Decided By:** Owner, 2026-12-15: "Small venues only. No chains."`

**One-way doors.** `check` warns when a `One-way` Rule or Decision rests on 2/5 or less. Get stronger
evidence, or find a version you can undo.

## 9. Files and IDs

Run `next-id <PREFIX>` for the next free ID and its file. Never reuse an ID. IDs are plain (`BR-004`);
the sub-type goes in `Kind` or `Class`. KPI records live in `README.md`. Write records below a file's
template section, never inside. If the file says `template_state: uninitialized`, set it to `active`.

**An epic is a whole file**, `epics/EPIC-NN-slug.md`. The readiness scorer reads its frontmatter, its
`> **State**:` line and its `## Context & IDs`, where its links go: keep all three. List each
`depends-on` epic in `depends_on_epics` too.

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

- **Next:** One concrete step.

## Context & IDs

- `implements → FEA-001, UJ-001`
```

## 10. Reading older PRD-CE files

The script also reads v1 records and epics: `**Field**: value` lines, `### Related IDs`, bare IDs. Only
a record with a `- **Type:** X` line, X being a section 3 type under its own prefix, is held to that
type's checks; v1's `**Type**: X` never is. `Deprecated` and `Withdrawn` records count as inactive.
Upgrade an old record's format only when already changing its content.
