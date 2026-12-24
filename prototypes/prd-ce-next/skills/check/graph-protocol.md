<!-- Generated from shared/graph-protocol.md. Edit it there, then run shared/sync.py. -->
# Graph protocol (draft)

How every PRD-CE verb writes what it learns into the Source of Truth so the next session can build
on it. The format follows the V2 blueprint's record contract (sections 6.6 and 6.7). Rules marked
**draft** are working choices the author has not settled yet.

## Contents

1. Records, not documents
2. Record shape
3. Record types and who writes them (draft)
4. Evidence tier and confidence
5. Confidence is earned or borrowed (draft)
6. Relationships
7. Reconcile before you write
8. Proposed, then accepted (draft)
9. Files and IDs
10. Reading older PRD-CE files

## 1. Records, not documents

Write one durable record per observation, claim, or choice. No reports, summaries, or session notes
in the SoT: a finding that is not a record with links does not exist for the next session.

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

- The heading is `## ID | Title`. The title is a finding or a choice, not a topic ("Owners skip
  price changes…", not "Price changes").
- Fields use `- **Field:** value`. Sub-sections (`### Statement`, `### Evidence` for verbatim
  quotes, `### Relationships`) sit under the record, which ends at the next `##` heading.
- Dates are ISO (`2026-12-12`). Numbers keep their units and source.

## 3. Record types and who writes them (draft)

Every type needs `Type`, `Status`, `Confidence`, and `Source`, plus the fields in bold. The rest are
expected: `check` warns when one is missing (Kill Criteria is up to you). Below 5/5, evidence, claims,
features, rules, and decisions also expect a `Next Target`. Epic, Test, and Lesson carry no
confidence; their rows list all they need.

| Type (prefix) | What it holds | Fields | Links |
|---------------|---------------|--------|-------|
| **Explore: evidence** ||||
| `Interview` (CFD) | One conversation about past behavior | Goal, Evidence Tier, `### Bad Data` | `supports →` or `contradicts →` a claim |
| `Observation` (CFD) | One public or secondhand signal | Evidence Tier | same |
| `Competitor` (CFD) | One alternative people use today, software or not | Category, Evidence Tier | `part-of →` a Landscape |
| **Explore: claims** ||||
| `Problem` (CFD) | Who hurts, how, at what cost | Who, Pain, Cost, Why Now, What Is Impossible | `supported-by →` evidence |
| `Pattern` (CFD) | A behavior seen in three or more evidence records | | same |
| `Hypothesis` (CFD) | A testable bet | Kill Criteria | same |
| `Landscape` (CFD) | The alternatives and the gap they leave | | same |
| **Shape** ||||
| `Value` (CFD), a claim | What someone gains when a pain goes away | Framing, Value Unit, Desire Tier | `derived-from →` the pain; `supported-by →` evidence that people want it |
| `Metric` (KPI) | How we would know it works | Baseline, Target, Window, Kill Threshold, Feeds Decision | `informed-by →` the baseline's evidence |
| `Feature` (FEA) | Something we could offer | **Class**, **Priority**, `### Done When` | its reason, a link to CFD, BR or KPI (required); `designed-for → KPI`; `requires → FEA` |
| `Persona` (PER) | Who a journey is for, only as much as it needs | | `informed-by →` evidence |
| `Journey` (UJ) | A person's path to the value moment | Kind, Trigger, Value Moment, `### Steps` | `designed-for → PER`, and `→ KPI` when Core; `requires → FEA` |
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
| `Lesson` (LL) | What to do differently | **Status**, **Source**, **Rule**, **Why**, How To Apply, Verified | a typed link to what taught it |

Allowed values:

- Competitor `Category`: Direct, Adjacent, Workaround, Do-nothing.
- Value `Framing`: Negative Removal, Positive Gain, Capability Unlock, Risk Reduction. `Desire Tier`:
  1 (already paying elsewhere) to 5 (the builder assumes it). It is not the evidence tier.
- Feature `Class`: Moat, Outcome, Parity, Delta, Tier, Table Stakes. `Priority`: P0 to P3.
- Journey `Kind`: Onboarding, Core, Recovery, Power User.
- Rule `Kind`: Product Type, Target, Avoid, Wedge, Focus, Policy. Decision `Kind`: Build, Buy,
  Integrate, Reuse. `Reversibility`: Easy, Costly, One-way.
- Epic `State`: Planned, In Progress, Testing, Complete. Test `Kind`: Unit, Integration, Contract,
  Journey, Manual.

A `Review Trigger` is not the Next Target: it names the event or date that reopens the choice.
`orient --for decide` lists the ISO dates that have passed.

**Shape checks (draft).** `check` fails an accepted Value at Desire Tier 5. It warns about a Core journey
with no KPI, 15 or more numbered steps, and, once a Journey exists, any feature no Journey requires.

**Accepted risks (draft).** A risk the person chooses to live with is a Rule, Kind Policy, with a Review
Trigger: "We accept the risk that…". Decide writes it; there is no risk type.

**Who writes what (draft).** Write only your verb's rows; Check writes nothing, and Build never adds
scope. Work for another verb goes in your report as a hand-off. The one exception is a status the
person sets (section 8).

## 4. Evidence tier and confidence

They run in opposite directions (draft). Always write both with their names.

**Evidence tier** says what kind of signal one observation is. Tier 1 is strongest.

| Tier | Name | Example |
|------|------|---------|
| 1 | Paid | Invoices, subscriptions, a job post with a budget for the manual work |
| 2 | Workaround | Spreadsheets, scripts, hired help, a manual routine they repeat |
| 3 | Costed complaint | "This costs me five hours every Friday" |
| 4 | Complaint | "This is annoying", with no cost attached |
| 5 | Speculation | "Users probably want…". Not evidence. Never accept it. |

**Confidence** says how much to trust a record, on the PRINCIPLES P4 scale. 5/5 is strongest.
Always write the basis in brackets after the score. A `Next Target` names the evidence that would
raise it ("Would move to 4/5 if…").

For an **evidence record**, confidence rates that one observation (Mom Test calibration): 2/5 generic
statement · 3/5 specific past instance · 4/5 specific instance plus money spent, a person hired, or a
script built · 5/5 repeated instances and ongoing investment, or production behavior. Every other
record earns or borrows it.

## 5. Confidence is earned or borrowed (draft)

**Earned confidence (draft): claims.** A claim cannot state more than its active supporting evidence
earns: every record that `supports →` it, plus every record it is `informed-by`. Rejected and
superseded records do not count.

| Ceiling | Needs |
|---------|-------|
| 1/5 | Zero or one supporting record (an assumption or a single data point) |
| 2/5 | Two or more supporting records |
| 3/5 | Three or more supporting records at 3/5 or better |
| 4/5 | Five or more at 3/5 or better, and two of them tier 1 or 2 (money or a workaround) |
| 5/5 | The above, plus at least one supporting record at 5/5 (production behavior) |

`derived-from` alone says where a claim came from. It does not support the claim.

**Borrowed confidence (draft): Persona, Feature, Journey, Metric, Rule, Decision.** Follow the active
records these are `informed-by`, `derived-from` or `supported-by`. The ceiling is the higher of:

- the strongest claim, choice or design among them, at what it has itself earned or borrowed
- what the evidence among them would earn a claim on the ladder above

With neither, 1/5. So one 4/5 interview lends 1/5, two lend 2/5, and a 2/5 claim plus one 4/5
interview still lends 2/5. A 2/5 bet may be accepted; it must say it is 2/5.

**Your own systems (draft).** "We already run this" goes in the decision's `Source` and `### Options`,
with the file or invoice named. It lends no confidence; if it matters, hand Explore an Observation.

`check` computes both ceilings, flags `over-claimed` records, and reports a claim that evidence
contradicts as `contested`. Lower the score or go get evidence; never pad links (PRINCIPLES P7).

## 6. Relationships

Write typed links under `### Relationships` as backticked `predicate → ID` lines. Several targets
can share a line, separated by commas.

| Predicate | Direction | Use |
|-----------|-----------|-----|
| `supports` / `contradicts` | evidence → claim | This makes the claim more, or less, likely |
| `informed-by` | record → evidence | What shaped the record |
| `derived-from` | record → source | Made from another (a value from a pain) |
| `part-of` | record → parent | A competitor in a landscape |
| `requires` / `depends-on` | record → prerequisite | A journey needs a feature; an epic waits for another |
| `constrains` | rule → what it limits | An Avoid rule on a feature |
| `designed-for` | design → persona or metric | Who or what it serves |
| `implements` / `verifies` | epic or code / test → spec | What it builds, or checks |
| `monitors` | reading → metric | What it measured |
| `supersedes` | new → old | Replaces it; keep the old record |
| `conflicts-with` | record ↔ record | Both cannot hold; ask the person |

Also in the vocabulary: `enforces`, `violates`, `deprecates`, `introduced-by`. Inverse forms
(`supported-by`, `informs`, `has-part`, `verified-by`) are fine. A predicate outside the list needs a
namespace (`explore:interviewed-at`) or `check` fails. A bare ID in prose counts as an untyped
`references`; prefer a typed link.

## 7. Reconcile before you write

Before creating any record, run `related` on its key nouns and decide which case it is:

1. **New.** Nothing similar exists. Create the record and link it to what it bears on.
2. **Strengthens** an existing claim. Create the evidence record with `supports →`; raise the claim's
   confidence only if the ceiling allows it.
3. **Contradicts** an existing claim. Create it with `contradicts →` and tell the person. Do not
   quietly lower or delete the claim.
4. **Same fact.** Add the new source to the existing record's evidence, not a duplicate.
5. **Changed meaning.** The old record is wrong or narrower now. Write a new record that
   `supersedes →` the old one, and set the old one to `Superseded`.

## 8. Proposed, then accepted (draft)

`Status` is Proposed, Accepted, Rejected, or Superseded. A withdrawn proposal is `Rejected (withdrawn)`.
Agents write `Proposed`. Ask before editing an accepted record: later verbs build on it.

**Who accepts (draft).** Only the person. Any verb except Check may set `Accepted` or `Rejected`, on any
record, on the person's explicit word in the session. Change only `Status`, and add their role, the
date, and their words. `check` fails an accepted Rule or Decision without that line:

`- **Decided By:** Owner, 2026-12-15: "Small venues only. No chains."`

Open choices are worked through in Decide; hand them there.

**One-way doors (draft).** `check` warns when a `One-way` Rule or Decision rests on 2/5 or less. Get
stronger evidence, or find a version you can undo.

## 9. Files and IDs

Run `scripts/sot_graph.py next-id <PREFIX>` for the next free ID and the file that owns the prefix
(from `.claude/domain-profile.yaml`, else the default). Never reuse an ID. IDs are plain
(`BR-004`); the sub-type goes in `Kind` or `Class`.

Defaults: `SoT/SoT.customer_feedback.md` (CFD), `SoT/SoT.BUSINESS_RULES.md` (BR),
`SoT/SoT.USER_JOURNEYS.md` (UJ, PER), `SoT/SoT.TECHNICAL_DECISIONS.md` (TECH), `SoT/SoT.TESTING.md`
(TEST), `SoT/SoT.LESSONS_LEARNED.md` (LL), `PRD.md` (FEA), `README.md` (KPI; the script reads nothing
else there), `epics/EPIC-NN-slug.md` (EPIC, one file each).

Write records below a file's template section, not inside it. With a file's first record, set
`template_state: active` in its frontmatter.

**An epic is a whole file.** Keep the `readiness_inputs` frontmatter from `epics/EPIC_TEMPLATE.md`, the
`> **State**:` line, and the `## Context & IDs` heading: the readiness scorer reads all three.

```markdown
# EPIC-01 | Phone to every screen

> **State**: Planned

- **Type:** Epic
- **Goal:** One sentence.

## Session State

## Context & IDs

- `implements → FEA-001, FEA-003, FEA-005, UJ-001, UJ-002`
```

## 10. Reading older PRD-CE files

The script also reads v1 records: `**Field**: value` lines, `### Related IDs` sections, v1 epics, and
bare ID mentions. Only a record whose `Type` is in section 3, under that type's prefix, is held to
that type's checks. `Deprecated` and `Withdrawn` records count as inactive. Upgrade an old record only
when you are already changing its content.
