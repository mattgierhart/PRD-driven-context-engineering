# Graph protocol (draft)

How every PRD-CE verb writes what it learns into the Source of Truth so the next session can build
on it. Explore is the first verb to use it. The format follows the V2 blueprint's record contract
(sections 6.6 and 6.7) so a later parser and index can read it unchanged.

## Contents

1. Records, not documents
2. Record shape
3. Explore record types
4. Evidence tier and confidence are different scales
5. Earned confidence (draft rule)
6. Relationships
7. Reconcile before you write
8. Proposed, then accepted
9. Where records go and how IDs are picked
10. Reading older PRD-CE files

## 1. Records, not documents

Write one durable record per observation or claim. Do not write reports, summaries, or session
notes into the SoT. A finding that is not a record with links does not exist for the next session.
Chat replies can summarize; the graph holds the facts.

## 2. Record shape

```markdown
## CFD-014 | Owners skip price changes when updates need a site visit

- **Type:** Pattern
- **Status:** Proposed
- **Confidence:** 3/5 (three in-segment owners described a specific recent miss)
- **Next Target:** Would move to 4/5 if two owners show what a missed change cost them
- **Source:** Synthesis of CFD-011, CFD-012, CFD-013 (interviews, December 2026)
- **Date:** 2026-12-12

### Statement

One or two sentences a stranger could act on. Specific people, behavior, numbers.

### Evidence

> "Verbatim quote, if there is one."

### Relationships

- `supported-by → CFD-011, CFD-012, CFD-013`
- `supports → CFD-001`
```

Rules:

- The heading is `## ID | Title`. The title is a finding, not a topic ("Owners skip price
  changes…", not "Price changes").
- Fields use `- **Field:** value`. `Type`, `Status`, `Confidence`, and `Source` are required.
  `Next Target` is required while confidence is below 5/5. Evidence records also need
  `Evidence Tier`.
- Sub-sections (`### Statement`, `### Evidence`, `### Relationships`) sit under the record.
  The record ends at the next `##` heading.
- Dates are ISO (`2026-12-12`). Numbers keep their units and source.

## 3. Explore record types

Evidence records observe. Claim records synthesize. Explore writes both, always with the `CFD`
prefix (the Evidence plane). It never writes rules, features, or decisions: it hands those to
Decide and Shape as suggestions in its report.

| Type | Kind | What it holds | Extra fields |
|------|------|---------------|--------------|
| `Interview` | evidence | One conversation: specific past behavior, quotes, workarounds | `Goal`, `### Bad Data` |
| `Observation` | evidence | One public or secondhand signal: a review, thread, job post, pricing page | `Evidence Tier` from the source |
| `Competitor` | evidence | One alternative people use today, software or not | `Category`: Direct, Adjacent, Workaround, Do-nothing |
| `Problem` | claim | Who hurts, what pain, what it costs, why now, what is impossible | `Who`, `Pain`, `Cost`, `Why Now`, `What Is Impossible` |
| `Pattern` | claim | A behavior seen across three or more evidence records | |
| `Hypothesis` | claim | A testable bet, such as a "1% better" claim, with kill criteria | `Kill Criteria` |
| `Landscape` | claim | The shape of the alternatives and where they leave a gap | |

## 4. Evidence tier and confidence are different scales

They run in opposite directions. Write both with their names so nobody misreads them.

**Evidence tier** says what kind of signal one observation is. Tier 1 is strongest.

| Tier | Name | Example |
|------|------|---------|
| 1 | Paid | Invoices, subscriptions, a job post with a budget for the manual work |
| 2 | Workaround | Spreadsheets, scripts, hired help, a manual routine they repeat |
| 3 | Costed complaint | "This costs me five hours every Friday" |
| 4 | Complaint | "This is annoying", with no cost attached |
| 5 | Speculation | "Users probably want…". Not evidence. Never accept it. |

**Confidence** says how much to trust a record, on the PRINCIPLES P4 scale. 5/5 is strongest.

- For an **evidence record**, confidence rates that one observation (Mom Test calibration):
  2/5 generic statement · 3/5 specific past instance · 4/5 specific instance plus money spent,
  a person hired, or a script built · 5/5 repeated instances and ongoing investment, or
  production behavior.
- For a **claim**, confidence cannot exceed what its linked evidence earns (next section).

Always write the basis in brackets after the score, and a `Next Target` that names the evidence
that would raise it ("Would move to 4/5 if…").

## 5. Earned confidence (draft rule)

A claim's stated confidence must not exceed the ceiling its active supporting evidence earns.
Supporting evidence is every record with `supports →` the claim, plus every record the claim is
`informed-by`. Rejected and superseded records do not count.

| Ceiling | Needs |
|---------|-------|
| 1/5 | Zero or one supporting record (an assumption or a single data point) |
| 2/5 | Two or more supporting records |
| 3/5 | Three or more supporting records at 3/5 or better |
| 4/5 | Five or more at 3/5 or better, and two of them tier 1 or 2 (money or a workaround) |
| 5/5 | The above, plus at least one supporting record at 5/5 (production behavior) |

`scripts/sot_graph.py check` computes the ceiling and flags `over-claimed` records. If evidence
contradicts a claim, `check` reports it as `contested`. Lower the claim or go get evidence; never
pad links to raise a number (PRINCIPLES P7).

## 6. Relationships

Write typed links under `### Relationships` as backticked `predicate → ID` lines. Several targets
can share a line, separated by commas. Use the blueprint's core predicates:

| Predicate | Direction | Use in Explore |
|-----------|-----------|----------------|
| `supports` / `supported-by` | evidence → claim | This observation makes the claim more likely |
| `contradicts` / `contradicted-by` | evidence → claim | This observation challenges the claim |
| `informed-by` / `informs` | claim → evidence | Context that shaped the record without directly supporting it |
| `derived-from` | record → source | A record transformed from another (a pattern from interviews) |
| `part-of` / `has-part` | record → parent | A competitor in a landscape; a pain dimension in a problem |
| `supersedes` | new → old | The new record replaces the old; keep the old one, mark it Superseded |
| `conflicts-with` | record ↔ record | Both cannot hold in the same scope; ask the person to adjudicate |

Inverse forms (`supported-by`, `informs`, `has-part`) are fine. The script normalizes them. A
predicate outside the list needs a namespace (`explore:interviewed-at`) or `check` fails. Bare ID
mentions in prose count as untyped `references`; prefer a typed link whenever you know the meaning.

## 7. Reconcile before you write

Before creating any record, run `related` on its key nouns and decide which case it is:

1. **New.** Nothing similar exists. Create the record and link it to the claims it bears on.
2. **Strengthens.** It backs an existing claim. Create the evidence record with `supports →`;
   raise the claim's confidence only if `check` says the ceiling allows it.
3. **Contradicts.** It challenges an existing claim. Create it with `contradicts →` and tell the
   person. Do not quietly lower or delete the claim.
4. **Same fact.** An existing record already says this. Add the new source to that record's
   evidence instead of creating a duplicate.
5. **Changed meaning.** The old claim is wrong or narrower now. Write a new record that
   `supersedes →` the old one, and set the old one to `Superseded`.

## 8. Proposed, then accepted

Every record an agent writes starts as `Status: Proposed`. Only the person moves a record to
`Accepted` or `Rejected`. Ask before editing a record the person has accepted. Accepted records are
what later verbs build on.

## 9. Where records go and how IDs are picked

Run `scripts/sot_graph.py next-id CFD` for the next free ID and the file that owns the prefix
(from `.claude/domain-profile.yaml`; in a v1 repo that is `SoT/SoT.customer_feedback.md`). Never
reuse an ID. Write records below the file's template section, not inside it. If the file still
says `template_state: uninitialized`, set it to `active` when you add its first record.

## 10. Reading older PRD-CE files

The script also reads v1 records: `**Field**: value` lines, `### Related IDs` sections, and bare ID
mentions (as untyped `references`). Do not rewrite old records just to change format. Upgrade a
record's format only when you are already changing its content.
