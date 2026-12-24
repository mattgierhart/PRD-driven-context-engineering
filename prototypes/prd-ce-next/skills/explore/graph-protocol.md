<!-- Generated from shared/graph-protocol.md. Edit it there, then run shared/sync.py. -->
# Graph protocol (draft)

How every PRD-CE verb writes what it learns into the Source of Truth so the next session can build
on it. The format follows the V2 blueprint's record contract (sections 6.6 and 6.7) so a later
parser and index can read it unchanged. Rules marked **draft** are working choices the author has
not settled yet.

## Contents

1. Records, not documents
2. Record shape
3. Record types and who writes them (draft)
4. Evidence tier and confidence are different scales
5. Confidence is earned or borrowed (draft)
6. Relationships
7. Reconcile before you write
8. Proposed, then accepted (draft)
9. Where records go and how IDs are picked
10. Reading older PRD-CE files

## 1. Records, not documents

Write one durable record per observation, claim, or choice. No reports, summaries, or session notes
in the SoT: a finding that is not a record with links does not exist for the next session. Chat
replies can summarize; the graph holds the facts.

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
expected: `check` warns when one is missing (Kill Criteria is up to you). Epic, Test, and Lesson
carry no confidence; their rows list all they need besides `Type`.

| Type (prefix) | What it holds | Fields | Links |
|---------------|---------------|--------|-------|
| **Explore: evidence** | | | |
| `Interview` (CFD) | One conversation: past behavior, quotes, workarounds | Goal, Evidence Tier, Next Target, `### Bad Data` | `supports →` or `contradicts →` a claim |
| `Observation` (CFD) | One public or secondhand signal | Evidence Tier, Next Target | same |
| `Competitor` (CFD) | One alternative people use today, software or not | Category, Evidence Tier, Next Target | `part-of →` a Landscape |
| **Explore: claims** | | | |
| `Problem` (CFD) | Who hurts, how, at what cost | Who, Pain, Cost, Why Now, What Is Impossible, Next Target | `supported-by →` evidence |
| `Pattern` (CFD) | A behavior seen in three or more evidence records | Next Target | same |
| `Hypothesis` (CFD) | A testable bet | Kill Criteria, Next Target | same |
| `Landscape` (CFD) | The alternatives and the gap they leave | Next Target | same |
| **Shape** | | | |
| `Value` (CFD), a claim | What someone gains when a pain goes away | Framing, Value Unit, Desire Tier, Next Target | `derived-from →` the pain record |
| `Metric` (KPI) | How we would know it works | Baseline, Target, Window, Kill Threshold | `informed-by →` the baseline's evidence |
| `Feature` (FEA) | Something we could offer | **Class**, **Priority**, Next Target | its reason, a link to CFD, BR or KPI (required); `designed-for → KPI`; `requires → FEA` |
| `Journey` (UJ) | A person's path to the value moment | Trigger, Value Moment, `### Steps` | `designed-for → PER`; `requires → FEA` |
| **Decide** | | | |
| `Rule` (BR) | A product choice that limits later work | **Kind**, Reversibility, Review Trigger, `### Options` | `informed-by →` evidence; `constrains →` what it limits |
| `Decision` (TECH) | Build, buy, integrate or reuse | same as Rule | same as Rule |
| **Build** | | | |
| `Epic` (EPIC) | One slice of work | **State**, Goal, `## Session State` | `implements →` specs in scope (required); `depends-on → EPIC` |
| `Test` (TEST) | One check on a spec | **Status**, **Kind**, Result, `### Scenario` | `verifies →` the spec (required) |
| **Learn** | | | |
| `Feedback` (CFD), evidence | What a user said or did after release | Evidence Tier, Channel, Disposition | `supports →` or `contradicts →` a claim |
| `Reading` (CFD), evidence | One measured value | Evidence Tier, Value, Window | `monitors → KPI` (required); `supports →` or `contradicts →` a claim |
| `Opportunity` (CFD), a claim | A need worth exploring next | Next Target | `supported-by →` evidence; `designed-for → KPI` |
| `Lesson` (LL) | What to do differently | **Status**, **Source**, **Rule**, **Why**, How To Apply, Verified | a typed link to what taught it |

Allowed values:

- Competitor `Category`: Direct, Adjacent, Workaround, Do-nothing.
- Value `Framing`: Negative Removal, Positive Gain, Capability Unlock, Risk Reduction. `Desire Tier`:
  1 (already paying elsewhere) to 5 (the builder assumes it). It is not the evidence tier.
- Feature `Class`: Moat, Outcome, Parity, Delta, Tier, Table Stakes. `Priority`: P0 to P3.
- Rule `Kind`: Product Type, Target, Avoid, Wedge, Focus, Policy. Decision `Kind`: Build, Buy,
  Integrate, Reuse. `Reversibility`: Easy, Costly, One-way.
- Epic `State`: Planned, In Progress, Testing, Complete. Test `Kind`: Unit, Integration, Contract,
  Journey, Manual.

**Who writes what (draft).** Write only your verb's rows; Check writes nothing. Explore and Learn never
write rules, features, or scope. Shape never writes decisions or evidence. Decide never writes evidence
or features. Build never adds scope or rules. Work for another verb goes in your report as a hand-off.

## 4. Evidence tier and confidence are different scales

They run in opposite directions (draft). Write both with their names so nobody misreads them.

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

**Borrowed confidence (draft): Feature, Journey, Metric, Rule, Decision.** These cannot state more
than the strongest active record they are `informed-by`, `derived-from` or `supported-by`. With none,
1/5. A source lends no more than it has earned or borrowed itself. A 2/5 bet may still be accepted;
it must say it is 2/5.

`check` computes both ceilings and flags `over-claimed` records. If evidence contradicts a claim, it
reports the claim as `contested`. Lower the score or go get evidence; never pad links to raise a
number (PRINCIPLES P7).

## 6. Relationships

Write typed links under `### Relationships` as backticked `predicate → ID` lines. Several targets
can share a line, separated by commas.

| Predicate | Direction | Use |
|-----------|-----------|-----|
| `supports` / `contradicts` | evidence → claim | This makes the claim more, or less, likely |
| `informed-by` | record → evidence | What shaped the record |
| `derived-from` | record → source | A record made from another (a value from a pain) |
| `part-of` | record → parent | A competitor in a landscape |
| `requires` / `depends-on` | record → prerequisite | A journey needs a feature; an epic waits for another |
| `constrains` | rule → what it limits | An Avoid rule on a feature |
| `designed-for` | design → persona or metric | Who or what it serves |
| `implements` / `verifies` | epic or code / test → spec | What it builds, or checks |
| `monitors` | reading → metric | What it measured |
| `supersedes` | new → old | Replaces it; keep the old record, marked Superseded |
| `conflicts-with` | record ↔ record | Both cannot hold; ask the person. `check` warns while both are active |

Also in the vocabulary: `enforces`, `violates`, `deprecates`, `introduced-by`. Inverse forms
(`supported-by`, `informs`, `has-part`, `verified-by`) are fine; the script normalizes them. A
predicate outside the list needs a namespace (`explore:interviewed-at`) or `check` fails. A bare ID in
prose counts as an untyped `references`; prefer a typed link whenever you know the meaning.

## 7. Reconcile before you write

Before creating any record, run `related` on its key nouns and decide which case it is:

1. **New.** Nothing similar exists. Create the record and link it to what it bears on.
2. **Strengthens.** It backs an existing claim. Create the evidence record with `supports →`;
   raise the claim's confidence only if `check` says the ceiling allows it.
3. **Contradicts.** It challenges an existing claim. Create it with `contradicts →` and tell the
   person. Do not quietly lower or delete the claim.
4. **Same fact.** An existing record already says this. Add the new source to that record's
   evidence instead of creating a duplicate.
5. **Changed meaning.** The old record is wrong or narrower now. Write a new record that
   `supersedes →` the old one, and set the old one to `Superseded`.

## 8. Proposed, then accepted (draft)

`Status` is Proposed, Accepted, Rejected, or Superseded. Every record an agent writes starts as
`Proposed`. Ask before editing an accepted one: later verbs build on it.

**Who accepts (draft).** Only the person. In a session, Decide is the one place a record becomes
`Accepted`, and only when the person says so. The record then carries their role, the date, and their
words. `check` fails an accepted Rule or Decision without that line:

`- **Decided By:** Owner, 2026-12-15: "Small venues only. No chains."`

**One-way doors (draft).** `check` warns when a `One-way` Rule or Decision rests on 2/5 or less. Get
stronger evidence, or find a version you can undo.

## 9. Where records go and how IDs are picked

Run `scripts/sot_graph.py next-id <PREFIX>` for the next free ID and the file that owns the prefix
(from `.claude/domain-profile.yaml`, else the defaults below). Never reuse an ID. IDs are plain
(`BR-004`); the sub-type goes in `Kind` or `Class`.

| File | Prefixes |
|------|----------|
| `SoT/SoT.customer_feedback.md` | CFD |
| `SoT/SoT.BUSINESS_RULES.md` | BR |
| `SoT/SoT.USER_JOURNEYS.md` | UJ, PER, SCR |
| `SoT/SoT.TECHNICAL_DECISIONS.md` | TECH, ARC, ENV |
| `SoT/SoT.TESTING.md`, `SoT/SoT.LESSONS_LEARNED.md` | TEST, LL |
| `PRD.md` | FEA, RISK, GTM |
| `README.md` | KPI (the script reads nothing else there) |
| `epics/EPIC-NN-slug.md` | EPIC, one file each |
| `SoT/SoT.*.md` for API_CONTRACTS, DATA_MODEL, DEPLOYMENT, DESIGN_COMPONENTS, INTEGRATIONS, ADOPTION | API; DBT; DEP, RUN, MON, SEC; DES; INT; ADO |

Write records below a file's template section, not inside it. When you add a file's first record,
set `template_state: active` (a new SoT file needs that line in its frontmatter).

**An epic is a whole file.** Keep the `readiness_inputs` frontmatter from `epics/EPIC_TEMPLATE.md`, the
`> **State**:` line, and the `## Context & IDs` heading: the readiness scorer reads all three.

```markdown
# EPIC-01 | Phone to every screen

> **State**: Planned

- **Type:** Epic
- **Goal:** One sentence.

## Session State

## Context & IDs

- `implements → FEA-001, FEA-003, UJ-001, UJ-002`
```

## 10. Reading older PRD-CE files

The script also reads v1 records: `**Field**: value` lines, `### Related IDs` sections, v1 epics, and
bare ID mentions (as untyped `references`). Only a record whose `Type` is in section 3, under that
type's prefix, is held to that type's checks, so v1 records never fail for being v1. Do not rewrite
old records just to change format. Upgrade one only when you are already changing its content.
