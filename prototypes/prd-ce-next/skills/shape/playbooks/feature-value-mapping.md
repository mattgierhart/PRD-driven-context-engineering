# Playbook: feature value mapping

Work out how you will know the product works, then propose the fewest features that get there.
Metrics come first, in the same session: a P0 with no number to move is a guess. It ends in `Metric`
and `Feature` records, and those records are the scope.

## Contents

1. Read first
2. Questions to ask, in order
3. Metrics and kill thresholds
4. Class and priority
5. Draw the scope line
6. Tripwires
7. What to write
8. Worked example

## 1. Read first

- A Value at Desire Tier 1 to 3. Without one, run [pain-to-value](pain-to-value.md) first.
- The `Product Type`, `Target`, `Avoid` and `Wedge` rules. No product type? Offer Decide first: it
  picks the metrics and the scope.
- The `Competitor` records, and any `Kill Criteria`: often the first kill threshold.

## 2. Questions to ask, in order

Metrics first, so each feature can be tested against one. Use before priority, so a competitor's
feature list never sets the scope.

1. **"How will we know this works?"** To "a better experience", ask "how would you know?"
2. **"Which of these numbers is money?"** At least one must be.
3. **"What is it today, and how do we know?"** To any percentage, ask "10% of what?"
4. **"At what number, on what date, do we stop? What do we do then?"** Ask before anything is built.
5. **"What will people actually use in version one?"** This makes the candidate list.
6. For each candidate: **"Is it in the core workflow? Is a competitor clearly better at it? Can we
   be meaningfully better?"** The answers sort it (section 4).
7. For each one copied from a competitor: **"Do people actually use it? Does it come up when they
   choose?"** Check reviews and comparison threads.
8. **"How does it move the number?"** No answer, no P0.
9. **"Why would anyone switch to an identical product?"** Ask when nothing on the list is better.
10. **"If we shipped only the P0s, would they get the value?"**

<!-- MATT: what you do for a baseline when nobody has measured anything yet -->
<!-- MATT: the question you ask when an owner says every feature is P0, and the most P0s you allow -->

## 3. Metrics and kill thresholds

| Metric Tier | Measures | Use it |
|---|---|---|
| 1 | Revenue, first dollar, churn, LTV:CAC | The proof |
| 2 | Conversion, activation, time to first value | Warns early, while you can still act |
| 3 | Sessions, adoption, NPS | Only if tied to tier 1 or 2; otherwise vanity |

- **Pair them:** a leading number read weekly, a lagging one read monthly. Lagging alone only
  confirms the disaster.
- **Count the outcome reached, not the action taken:** issues resolved, not issues created.
- **A target has a source:** a competitor's number, a ratio, a time bound, a dated first sale.
  Otherwise it is the person's bet: say so.
- **A kill threshold is a number, a date, and what happens next.** Every metric feeds one named
  decision: change course, fix the product, stop scaling, delay launch.

| Product type | Measure | Do not measure | Scope |
|---|---|---|---|
| Clone | Parity, price gap, time to first value against the leader | General engagement | Critical features one to one, plus one compelling improvement |
| Undercut | Price per unit against the leader; conversion and acquisition cost in the niche | Broad market share | Core workflow only: 80% of the value at 30% of the features |
| Unbundle | NPS against the platform, vertical retention, depth of use | Platform-wide numbers | One vertical workflow, 3 to 5 differentiating features |
| Slice | Marketplace rank, install to activation, platform retention lift | Total market size | One integration, done exceptionally well |
| Wrapper | Time saved per workflow, API reliability, integrations adopted | Standalone use | One pair of tools, bulletproof |
| Innovation | Education to activation, behavior change, reference customers; first paid pilots are its money metric | Users who never activate | Moat features 60% or more |

**Sanity ranges** (2023, verify before citing). Small-business churn: under 5% a month is good, over
7% a worry (ChartMogul). No named source: 15% of 14-day trials paying is low, 25% average, over 40%
high; LTV:CAC of 3:1 gates scaling, not launch. To lean on one, ask Explore for the record.

## 4. Class and priority

**Class says why the feature exists**, and so what it must link to.

| Class | Why it exists | Needs |
|---|---|---|
| Moat | Builds or defends an advantage | The BR rule it defends, CFD proof of the difference |
| Outcome | Moves a success metric directly | The KPI |
| Parity | Matches what people compare us with | The Competitor record |
| Delta | Does what the alternatives do not | CFD proof of the gap; a BR rule if defensible |
| Tier | Separates price plans | The BR pricing rule |
| Table Stakes | Expected, and wins nobody | One line on why it is in |

Moat, Outcome and Tier are settled by that link. **Question 6 sorts the rest:**

- Not in the core workflow: P2, P3, or cut.
- In it, and a competitor is clearly better: Parity. P0 only if it blocks launch and question 7
  holds up, else P1.
- In it, and we can be meaningfully better: Delta. P0 if it builds the moat.
- In it, and neither: Table Stakes, P1.

| Priority | Means | Evidence it needs |
|---|---|---|
| P0 | Blocks launch, and serves the primary metric or a moat rule | A CFD record, plus a KPI or BR link |
| P1 | Improves the outcome, or separates a plan | A user signal in CFD |
| P2 | Nicer; moves no metric | A reasonable assumption |
| P3 | Can wait until after launch | None: cut it |

**Table Stakes alone never makes a P0.** Name the metric, the rule, or the P0 feature that breaks
without it. A P0 may still be a 1/5 bet, as long as it says 1/5.

## 5. Draw the scope line

- The MVP is the active P0 and P1 records. Say it in one sentence with their IDs, then name what is
  out. No scope document. The person freezes it by accepting them.
- **Over 40% at P2 or P3: the scope is bloated.** Mark cuts `Rejected`, with the reason.
- **Over 70% marked Parity and P0: you are copying** ("they have it, so we need it"). Repeat question
  7, find the 20% of features that carry most of the value, and reserve 20% of the scope for Delta.
- **Parity before Delta** is a Clone's build order, because users compare it with the leader first.
  An Undercut cuts instead.
- **"We do not have the evidence to say if X belongs"** is a valid answer. Report it with the
  question for Explore.

## 6. Tripwires

| Trap | Signal | Fix |
|---|---|---|
| Implementation as feature | "Use Redis for sessions" | Name what the user gets: "pages load in under 100 ms" |
| Priority by opinion | "Users will love this" | Find the CFD record or lower the priority |
| Delta anyone can copy | No rule behind it | Tie it to a rule, or stop calling it an advantage |
| Vanity count | "50,000 users", 500 paying; 10,000 visits, 0.97% engaged | Paying customers, trial to paid, or visits over 30 seconds |

## 7. What to write

- **`Metric`:** add `Definition` (the exact formula), `Metric Tier`, and `Signal` (Leading, Lagging).
  Never name a field `Tier`: the script reads it as evidence tier.
- **`Feature`:** the title is something a user can do. `### Done When` holds lines somebody else can
  test: "done in 3 clicks or fewer", not "works well". Link `derived-from →` its Value,
  `designed-for →` its KPI, and what its Class needs.
- **Nothing to write** when no Value has passed its gate.
- **Hand-offs to Decide:** a standing rule (parity first), a price, build or buy. Next here:
  [journey-mapping](journey-mapping.md).

## 8. Worked example

BR-001 makes this an Undercut: core workflow only.

```markdown
## KPI-001 | Minutes for one full update round

- **Type:** Metric
- **Status:** Proposed
- **Confidence:** 2/5 (target from CFD-012; the baseline is one owner)
- **Source:** Shape session, 2026-12-16
- **Metric Tier:** 2
- **Baseline:** 90, six screens at two sites (CFD-004)
- **Target:** Under 5
- **Window:** First 30 days of the pilot, median
- **Kill Threshold:** Over 30: free slides take 5 minutes a screen (CFD-006), so six take 30
- **Feeds Decision:** Fix publishing before adding dayparts

### Relationships

- `informed-by → CFD-004, CFD-006, CFD-012`

## KPI-002 | Paid pilots from ten reachable owners

- **Type:** Metric
- **Status:** Proposed
- **Confidence:** 1/5 (nobody has been asked to pay)
- **Source:** Shape session, 2026-12-16
- **Metric Tier:** 1
- **Baseline:** 0
- **Target:** 5, the owner's bet
- **Window:** 30 days
- **Kill Threshold:** Fewer than 3 (CFD-012)
- **Feeds Decision:** Build on, or reopen the target

### Relationships

- `informed-by → CFD-012`

## FEA-003 | Keep showing the last published screen when offline

- **Type:** Feature
- **Class:** Table Stakes
- **Priority:** P0
- **Status:** Proposed
- **Confidence:** 1/5 (rests on CFD-014; nobody has reported a dropped screen)
- **Next Target:** Would move to 2/5 if two owners describe a screen that went dark
- **Source:** Shape session, 2026-12-16

### Done When

- Unplugged from the network for 24 hours, a screen still shows its last menu

### Relationships

- `derived-from → CFD-014`
- `designed-for → KPI-001`
```

A dark screen means a walk to it, which puts the minutes back into KPI-001; that is why FEA-003 is a
P0. Scope line: FEA-001 (publish one change to every screen from a phone) and FEA-003 at P0, FEA-002
(dayparts) at P1. FEA-004 (group screens by site), at P2, is out.
