# Playbook: feature value mapping

Choose the few numbers that would show the product works, then the few features that move them, and say
what stays out. It ends in `Metric` and `Feature` records. Asked for one half? Do it, and name what the other
still needs.

Numbers marked † are uncalibrated: no source stands behind them. Crossing one means "look again".

## Contents

1. Read first
2. Choose the numbers
3. Baseline, target, stop line
4. Choose the features
5. Class and priority
6. Draw the scope line
7. Tripwires, and what good looks like
8. What to write
9. Worked example

## 1. Read first

- **A Value at Desire Tier 1 to 3** ([pain-to-value](pain-to-value.md)). Its `Value Unit` is your first
  number: a gain in minutes is proved in minutes.
- **The accepted rules.** Product Type holds the scope limit and what not to measure; Focus names the
  feature to lead with.
- **Your product type's row** in [lookups](../references/lookups.md), section 1: what to measure, match, and do
  differently.

## 2. Choose the numbers

1. **"How will we know this works?"** To "a better experience", ask **"How would you know?"** until you
   can count it.
2. **"What do they have at the end that they did not have before?"** Count that, not the clicks on the
   way: issues resolved, not issues created.
3. **"Which of these numbers is money?"** At least one must be. With no product yet, a paid pilot counts.
4. **"What is it today, and how do we know?"** To any percentage, ask **"10% of what?"**
5. **"Where does the target come from?"** If it is a hope, ask what they would do differently at half.
6. **"At what number, on what date, do we stop? What do we do then?"** Start from any Kill Criteria in the
   graph. To "we don't stop", read them out and ask for the date.
7. **"Which decision does this number feed?"** None: drop it.
8. **"Who reads it, how often, and from where?"** If nobody can yet, that is work for Build.

**Start with two: one money, one early.** `Metric Tier` 1 is money: revenue, the first dollar, churn,
LTV:CAC. Tier 2 warns while you can still act: trial to paid, activation, time to first value. Tier 3 is
sessions, adoption, NPS: tied to no tier 1 or 2 number, it is vanity.

<!-- MATT: what you do for a baseline when nobody has measured anything -->
<!-- MATT: how you set the stop date, and who hears it before the build starts -->

## 3. Baseline, target, stop line

- **Baseline before target.** One person's figure will do if you say whose. With none, write "No baseline
  yet" and ask Explore.
- **Same unit on both sides:** "from 90 to under 5". Minutes a week against minutes a round is no comparison.
- **A target or a stop line has a reason** (lookups, section 3), or it is the person's bet and the record says
  so. A benchmark with no source stays marked (lookups, section 5) and proves nothing.
- **The Window names its last day in digits:** "30 days, to 2027-01-31".
- **Set the Kill Threshold before there is data:** a number, a date, and what happens next. It sits short
  of the target; in between, you fix and keep going. "Two is nearly three" does not move it; only Decide
  does.

## 4. Choose the features

Needs come before ranking, or a competitor's list sets the scope.

1. **"What is the least that would give them [the Value]?"** For a need Learn hands on, find three ways to
   meet it, one with no code.
2. **"What will people actually use in version one?"**
3. For each one left: **"Is it in the core workflow? Is a competitor clearly better at it? Can we be
   meaningfully better?"** Answer from the `Competitor` records first: seven candidates make 21 questions.
4. For each one copied from a competitor: **"Do people actually use it? Does it come up when they
   choose? Or is it a box on a comparison page?"** Check reviews and comparison threads.
5. **"Could we launch without it?"** If so, it is not a P0.
6. **"Which one number does it move most, and how?"** No answer: no P0, unless another P0 needs it.
7. When nothing is better: **"Why would anyone switch to an identical product?"** No answer: ask Decide
   whether to win on price or leave this market.
8. **"If we shipped only the P0s, would they get the value?"**

<!-- MATT: what you ask when an owner says every feature is P0, and the most P0s you allow -->
<!-- MATT: how you tell a Moat from a Delta that a competitor copies in a month -->

## 5. Class and priority

Lookups, section 2, has the six classes, the links each needs, and how strong the evidence behind it should be.
**Question 3 sorts the list:**

- Not in the core workflow: P2, P3, or cut.
- A competitor is clearly better: Parity. P0 if it blocks launch and survives question 4, else P1.
- We can be meaningfully better: Delta, even when Outcome fits too. P0 if it moves the primary metric or
  builds the moat, else P1.
- Neither: Table Stakes, P1.

| Priority | Means | Evidence behind it |
|---|---|---|
| P0 | Blocks launch, and moves the primary metric | A CFD record as strong as its Class asks, and a KPI link; a Moat also links its rule |
| P1 | Improves the outcome, or separates a plan | A user signal in CFD, and a KPI link |
| P2 | Nicer; moves no metric | A CFD or BR link, however thin |
| P3 | Can wait until after launch | Do not write it. On record? Propose rejecting it |

**A P0 is Moat, Outcome, Delta, or Parity that blocks launch.** Table Stakes only when another P0 cannot run
without it and links `requires →` to it.

## 6. Draw the scope line

- **The scope is the active P0 and P1 records.** Say it in one sentence with IDs: what moves the number,
  what is there for parity, what makes us different, what is out.
- **Over 40% at P2 or P3†: the scope is bloated.** Propose the cuts, with a reason each.
- **Over 70%† marked Parity and P0: you are copying.** Ask question 4 again, and hold 20%† for Delta.
- **Where a rival is stronger,** say if you match it or position around it.
- **"We cannot say yet if X belongs"** is a valid answer. Give Explore the question.
- **Accepting the scope freezes it.** After that, a new P0 or P1 goes to Decide.

## 7. Tripwires, and what good looks like

| Trap | Signal | Fix |
|---|---|---|
| Vanity number | "10,000 sign-ups" | Propose who paid, or who got the Value. Write theirs only if they then insist |
| Implementation as feature | "Use Redis for sessions" | Name what the user gets: "pages load in under 100 ms" |
| Delta anyone can copy | No rule behind it | Tie it to a rule, or stop calling it an advantage |

Good looks like: a stranger can say if the number passed and what happens next, and test each
`### Done When`.

## 8. What to write

- **One `Metric` per number.** Add `Definition` (the exact formula: lookups, section 4), `Metric Tier`,
  `Signal` (Leading, read weekly; Lagging, monthly) and `Measured By`. `informed-by →` the records behind
  the baseline, the target and the stop line.
- **One `Feature` per thing a user can do.** The title starts with a verb. `### Done When` holds lines
  somebody else can test: "done in 3 clicks or fewer", not "works well". Link `derived-from →` its Value,
  `designed-for →` the KPI it moves most, `requires →` what it cannot run without, and what its Class needs.
- **Nothing to write** when no Value has passed its gate, or no number would change a decision.
- **Hand-offs.** Decide: a standing rule ("no scaling under 3:1"), a price, build or buy. Learn: what the
  number means once it is in (`metric-readings`).
- **Next:** [journey-mapping](journey-mapping.md) tests this scope.

## 9. Worked example

Fictional, on `examples/signage/after`.

```markdown
## KPI-001 | Minutes for one full update round

- **Type:** Metric
- **Status:** Proposed
- **Source:** Shape session, 2026-12-16
- **Definition:** Minutes from the first change to the last screen showing it, travel included
- **Metric Tier:** 2
- **Signal:** Leading
- **Measured By:** The founder, from the publish log, weekly
- **Baseline:** 90, one owner's figure for six screens at two sites (CFD-004)
- **Target:** Under 5, the bet in CFD-012
- **Window:** First 30 days of the pilot, to 2027-03-02, median
- **Kill Threshold:** Over 30 on day 30, then fix publishing first. Free slides take 30 (5 minutes, CFD-006, × 6 screens)
- **Feeds Decision:** Add dayparts, or fix publishing

### Relationships

- `informed-by → CFD-004, CFD-006, CFD-012`
- `designed-for → BR-002`

## FEA-001 | Publish one change to every screen from a phone

- **Type:** Feature
- **Class:** Delta
- **Priority:** P0
- **Status:** Proposed
- **Source:** Shape session, 2026-12-16

### Statement

The owner changes something once on her phone and it appears on every screen at every site. Slides on a
stick cannot do that (CFD-009).

### Done When

- One change made on a phone shows on six screens at two sites in under 5 minutes
- The phone lists which screens have the change and which do not

### Relationships

- `derived-from → CFD-013, CFD-014`
- `informed-by → CFD-009, CFD-012`
- `designed-for → KPI-001, KPI-002, BR-002`
```

KPI-002 is the money: paid pilots out of ten owners. The founder wanted ten, but five is enough to go on. Fewer
than 3 by 2027-01-31 (CFD-012) reopens BR-002. He also wanted FEA-003 (keep the last menu up when offline) at
P0. We could launch without it: Table Stakes, P1. FEA-002 (dayparts) is P1 on a thin signal: Chainboard sells
it, no owner has asked. FEA-004 (group screens by site) moves no metric: P2, and out.
