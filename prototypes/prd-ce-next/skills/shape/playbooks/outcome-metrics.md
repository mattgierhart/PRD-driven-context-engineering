# Playbook: outcome metrics

Choose the few numbers that would show the product works, and agree before launch what each one is today,
what it must reach, and where you stop. Run it once a Value exists and before anyone ranks features,
because a P0 names the number it moves. It ends in `Metric` records.

Numbers marked † are uncalibrated: no source stands behind them. Use them to question a target; they
prove nothing.

## Contents

1. Read first
2. Questions to ask, in order
3. Choose a few, by product type
4. Baseline and target
5. The stop line
6. What each number tells you, and how it misleads
7. Sanity ranges
8. Tripwires, and what good looks like
9. What to write
10. Worked example

## 1. Read first

- **The Values.** A `Value Unit` is your first candidate: a gain in minutes is proved in minutes.
- **The Product Type rule.** Read there what not to measure. If it names nothing, ask Decide to add it.
- **Any `Kill Criteria`.** Often the first stop line, already agreed.

## 2. Questions to ask, in order

Outcome first, then the money in it. Today's number comes before the target, the stop line after it.

1. **"How will we know this works?"** To "a better experience", ask **"How would you know?"** until you
   can count it.
2. **"What do they have at the end that they did not have before?"** Count that, not the clicks on the
   way: issues resolved, not issues created.
3. **"Which of these numbers is money?"** At least one must be. With no product yet, a paid pilot counts.
4. **"What is it today, and how do we know?"** To any percentage, ask **"10% of what?"**
5. **"Where does the target come from?"** If it is a hope, ask what they would do differently at half.
6. **"At what number, on what date, do we stop? What do we do then?"** To "we don't stop", read them the
   Kill Criteria already in the graph and ask for the date.
7. **"Which decision does this number feed?"** None: drop it.
8. **"Who reads it, how often, and from where?"** If nobody can yet, that is work for Build.

<!-- MATT: what you do for a baseline when nobody has measured anything yet -->
<!-- MATT: how you set the stop date, and who hears it before the build starts -->

## 3. Choose a few, by product type

| Metric Tier | Holds | Good for |
|---|---|---|
| 1 | Revenue, the first dollar, churn, LTV:CAC | Proof: someone paid, and stayed |
| 2 | Trial to paid, activation, time to first value | Early warning, while you can still act |
| 3 | Sessions, feature adoption, NPS | Nice to know. Tied to no tier 1 or 2 number, it is vanity |

- **Have at least one tier 1 metric.**
- **Pair an early number with a late one.** Read leading numbers weekly, lagging ones monthly. Alone, the
  late ones only confirm the disaster.
- **Start with two: one money, one early.** The full set is five: revenue, conversion, time to first
  value, churn, unit economics. Add each when there is something to read.

| Product type | Measure |
|---|---|
| Clone | Parity with the leader's core features, 80%† or more; time to first value, no slower than theirs |
| Undercut | Price per unit against the leader; conversion, and the cost of winning a customer, in the niche |
| Unbundle | NPS for this one job against the platform's; retention in the vertical; depth of use |
| Slice | Marketplace rank; install to activation; lift in the platform's own retention |
| Wrapper | Time saved per workflow; API reliability; integrations adopted |
| Innovation | Education to activation; behavior change; reference customers, 3 to 5† at first. Paid pilots are its money |

## 4. Baseline and target

- **One person's figure is a baseline** if you say whose.
- **"No baseline yet" is an answer.** Write it and ask Explore.
- **Same unit on both sides.** 90 minutes a week against 5 minutes a round is not a comparison.

A target comes from one of these. Anything else is the person's bet, and the record says so.

| Source | Example |
|---|---|
| A competitor's number, with a margin for safety | If they lose 3 to 5% of customers a month, plan for 5% |
| A ratio the business needs | LTV:CAC of 3:1† before you spend on growth |
| A limit on time | First value in under 5 minutes, for self-serve (ProductLed, no date) |
| A dated first sale | A first paying customer by a date you can give a reason for |

Write it as a move, "from 90 to under 5", with a record behind each end.

## 5. The stop line

- **It has a number, a date, and what happens next.** With no record behind the number, call it a bet.
- **It sits short of the target.** In between, you fix and keep going. A fictional case: aim for 2
  issues resolved per household a month; under 1 at week 4, simplify how they are logged.
- **It feeds one decision.** Too few paid pilots reopens the target or the product type, with Decide.
  Slow first value or poor trial to paid means fix the product before adding to it. High churn or low
  LTV:CAC means do not scale.

## 6. What each number tells you, and how it misleads

| Number | Count it as | How it misleads |
|---|---|---|
| Paying customers | People who paid, within the window | "50,000 users" with 500 paying is 1%. Say the 500 |
| Trial to paid | Paid ÷ trials started, once those trials have ended | Trials still running look like losses. A free plan and a 14-day trial have different normals |
| Time to first value | Minutes from sign-up to the first thing they came for | Finishing setup is not value. One slow day skews an average: use the median |
| Churn | Customers lost in a month ÷ customers at its start | 5% a month sounds small. It is 46% in a year |
| LTV:CAC | (Revenue per account × gross margin ÷ churn) ÷ cost to win one | With ten customers, churn is a guess, and so is this |
| Visits | Visits over 30† seconds | 10,000 can hide that under 1% engaged |

With small numbers, write the count: "3 of 10 owners", not "30%".

## 7. Sanity ranges

Check one before you quote it. Citing it in `Source` adds no confidence until Explore records it.

| | Weak | Fair | Strong |
|---|---|---|---|
| Small-business churn, monthly (ChartMogul, 2023) | Over 7% | 5 to 7% | Under 5% |
| Free plan to paid† | 2 to 3% | 4 to 5% | Over 7% |
| 14-day trial to paid† | 15% | 25% | Over 40% |
| 30-day trial to paid† | 10% | 20% | Over 30% |
| Months to earn back CAC, self-serve† | Over 6 | 3 to 6 | Under 3 |
| LTV:CAC, early stage† | 1:1 | 2:1, healthy | 3:1 |

LTV:CAC of 3:1 is a gate for scaling, not for launch.

## 8. Tripwires, and what good looks like

| Trap | Signal | Fix |
|---|---|---|
| Round number | "10% better", "10 out of 10" | From what, to what, on whose word? |
| Moving the line | "Two is nearly three" | The line stands. Changing it is a choice for Decide |

Good looks like: someone who was not in the room can read the number, say if it passed, and know what
happens next.

## 9. What to write

- **One `Metric` per number.** Beside the protocol's fields, add `Definition` (the exact formula),
  `Metric Tier`, `Signal` (Leading or Lagging) and `Measured By` (who reads it, where, how often).
  `informed-by →` the records behind the baseline, the target and the stop line.
- **Nothing to write** when no number would change a decision.
- **Hand-offs:** a limit on later work ("no scaling under 3:1") is a rule for Decide. A missing baseline
  goes to Explore. Learn reads the numbers after launch.
- **Next:** [feature-value-mapping](feature-value-mapping.md).

## 10. Worked example

Fictional, on `examples/signage/after`. An Undercut (BR-001) watches conversion in its niche: here,
paid pilots. CFD-013 is a gain in minutes, so the early metric is too. The founder wanted ten of ten, but
five is enough to go on, so five is the target.

```markdown
## KPI-001 | Minutes for one full update round

- **Type:** Metric
- **Status:** Proposed
- **Confidence:** 2/5 (target from CFD-012; the baseline is one owner)
- **Source:** Shape session, 2026-12-16
- **Definition:** Minutes from the first change to the last screen showing it, travel included
- **Metric Tier:** 2
- **Signal:** Leading
- **Measured By:** The founder, from the publish log, weekly
- **Baseline:** 90, for six screens at two sites (CFD-004)
- **Target:** Under 5, the bet in CFD-012
- **Window:** First 30 days of the pilot, median
- **Kill Threshold:** Over 30 on day 30, then fix publishing first. Free slides take 30 (5 minutes, CFD-006, × 6 screens)
- **Feeds Decision:** Add dayparts, or fix publishing

### Relationships

- `informed-by → CFD-004, CFD-006, CFD-012`

## KPI-002 | Paid pilots from ten reachable owners

- **Type:** Metric
- **Status:** Proposed
- **Confidence:** 1/5 (nobody has been asked to pay)
- **Source:** Shape session, 2026-12-16
- **Definition:** Owners who agree to a paid pilot, out of the ten asked
- **Metric Tier:** 1
- **Signal:** Lagging
- **Measured By:** The founder, from signed pilots, on 2027-01-31
- **Baseline:** 0
- **Target:** 5, the founder's bet
- **Window:** 30 days, to 2027-01-31
- **Kill Threshold:** Fewer than 3 by 2027-01-31 (CFD-012), then reopen BR-002
- **Feeds Decision:** Build on, or reopen the target

### Relationships

- `informed-by → CFD-012`
```
