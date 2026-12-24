# Playbook: product type

Settle which of six approaches this product takes, and what that commits you to. Run it once a
Landscape exists, before anyone lists features. It ends in one Product Type rule, or in a question for
Explore.

Numbers marked † are uncalibrated working numbers: earlier PRD-CE skills used them and gave no source.
Never quote one as a benchmark.

## Contents

1. Read first
2. Questions, in order
3. The proof each type needs
4. What the type commits you to
5. How it goes wrong
6. What to write
7. Worked example

## 1. Read first

Pull the Landscape and its Competitor records with `related`. You want at least three direct
competitors plus adjacent tools, with prices. No Landscape: stop and hand off to Explore.

Crowding already says something:

- **Five or more†, all much the same:** find a niche they serve badly, become the best add-on to a
  platform they share, or stay out.
- **Five or more†, each in its own segment:** take the one nobody serves, or clone the weakest.
- **Two or fewer†, and nobody uses a workaround:** stop. The signal is too weak.
- **Two or fewer†, and others tried and failed:** Innovation is possible, at high risk.
- **Anything else:** go on, and say in Confidence which competitors are missing.

## 2. Questions, in order

The first type that fits is your candidate; question 7 checks for a second. Innovation is the last
resort.

1. **"Does a dominant platform offer your thing as one of many, and do it poorly?"** Yes to both:
   **Unbundle**, pulling that one category out. A slide deck or spreadsheet bent to the job is a
   workaround, not a platform.
2. **"Is there a single-purpose leader with a validated market?"** Then **"Can you price 60%† or more
   lower for a niche?"** Yes: **Undercut**, the same job, simpler and cheaper. If not, **"Can you execute
   better, on speed or ease of use?"** Yes: **Clone**, a proven product done better. Neither: go on.
3. **"Does the customer live inside a platform, and does it have an app marketplace?"** Yes to both:
   **Slice**, an add-on sold there. No marketplace: try question 4, or stand alone beside the platform.
4. **"Is there a gap between two tools, and a documented API to fill it?"** Yes to both: **Wrapper**, an AI
   or API layer on what exists. "We'll scrape it" is not an API.
5. **"Are today's solutions fundamentally broken, and is the pain severe enough to pay for teaching
   people something new?"** Yes to both: **Innovation**, a new answer to a known problem. No to either: no
   type fits.
6. **"Who already earns money solving something similar?"** One name with revenue means you are not
   innovating. You are cloning or undercutting.
7. **If two types fit: "Which one drives the price, the channel, and the scope?"** Record that one and
   name the other in the statement. Common pairs: Clone or Unbundle with Undercut, Slice with Wrapper.

<!-- MATT: what you say to a founder who insists the idea is new and nobody does it -->

## 3. The proof each type needs

| Type | Proof it needs | Signals |
|------|----------------|---------|
| Clone | Leader's revenue, a feature gap, a weak moat | Leader just acquired; manual workarounds |
| Unbundle | Platform size, neglect of the category, complaints | 10+† categories, yours busy and badly served; under 1M† users is too small |
| Undercut | Price benchmarks, niche pain, what you can cut | "Too expensive for…" reviews; a segment leaving |
| Slice | Platform users, a marketplace that wants outside apps, integration docs | Under 10† apps in your category; more, find a niche |
| Wrapper | API access, a validated use, a cost model | Public API docs; manual workarounds |
| Innovation | Failed alternatives, severe pain, a budget | Others tried and failed |

The bar rises from Clone and Unbundle, through Undercut, Slice, and Wrapper, to Innovation. Name each
missing proof after `missing:` in Confidence, and advise getting it before they accept; the Next Target
stays what would raise the score. When most are missing, go back to Explore first. For Innovation, advise
against accepting while any is missing: if nobody spends money on this today, the market may not exist.
Job ads with a budget suggest one does.

**The Undercut test.** 60%† is the bar. Below it, ask the Clone question; with an edge and a gap over
50%†, record the pair. The strong form is "Can you deliver 80%† of the value at 30%† of the price?" Then:
"Is the 20% you cut unused by this niche?" If not, say it is risky. Do the sum for the niche's
smallest and largest customer, against the leader and against what they pay today.

## 4. What the type commits you to

These are guardrails.

| Type | Price† | Channel | Scope† | First version† | Do not measure |
|------|-------|---------|-------|---------------|----------------|
| Clone | Leader's price ± 20% | Where the leader sells | Core workflow plus 1 to 2 improvements | 14 to 21 days | Price; general engagement |
| Unbundle | A premium: what would they pay for just this? | Your own, into the vertical | One category, far deeper; 3 to 5 features that set you apart | 21 to 30 days | Breadth of features; platform-wide numbers |
| Undercut | 50 to 70% below the leader, flat over per-seat, still profitable | Direct to the niche, self-serve | Core workflow only: 80% of the value from 30% of the features | 7 to 14 days, once you know price moves them | Feature count; broad market share |
| Slice | Marketplace norms, less its 15 to 30% cut (above 30%, redo the sums) | The marketplace | One integration, done exceptionally well | 14 to 21 days | Use outside the platform; total market size |
| Wrapper | Time saved, below what building the link would cost them | Integration partners | One pair of tools; error handling before features | 14 to 21 days | Feature count; standalone use |
| Innovation | Pain severity; start high | Teaching: content, demos, community | The core idea, everything else by hand | 30 to 60 days, with checkpoints; stop fast on bad signals | Revenue totals; users who never activate. Paid pilots count, as commitment |

<!-- MATT: whether these day ranges still hold now that agents write the code -->

## 5. How it goes wrong

| Type | Main risk | Early warning | What helps | Can become |
|------|-----------|---------------|------------|------------|
| Clone | The leader matches you | They ship your difference | Move faster, narrow the niche | Undercut, for a neglected niche |
| Unbundle | Too small alone | Under $1M† addressable | Add the next vertical | Undercut inside the vertical |
| Undercut | A race to the bottom | A competitor matches your price | Build switching costs | Slice, if a platform opens up |
| Slice | The platform changes its rules | A policy announcement | Spread across platforms | Clone or Wrapper |
| Wrapper | The data source closes | An API deprecation notice | Add a second source | Innovation, or leave |
| Innovation | There is no market | Zero inbound interest | Pivot early | Clone or Undercut, once a competitor has revenue |

| Trap | Signal | Fix |
|------|--------|-----|
| False Innovation | A competitor has revenue | Say "like [leader], built for [niche], at [x]% less", not "revolutionary" |
| Clone with no edge | "We'll just do it better" | Name the edge, pick a niche and undercut, or leave |
| Undercut with no sums | No 50%† saving or margin shown | Do the unit economics first |

Good looks like: a reason specific enough to argue with, and one for each type you turned down.

## 6. What to write

- **One Rule, Kind Product Type.** Statement: "We are building a [type] because [specific evidence]",
  then the limits from section 4, `Do not measure` included: Shape reads them there. Add what
  the product must not have and channels to avoid. `informed-by →` the claims and competitors behind it.
- **Review Trigger:** start from the early warning in section 5.
- **No type fits:** write nothing. Hand Explore the question that stopped you.

## 7. Worked example

Fictional. If we charged SignStack's $20 a screen with no minimum, the gap would be 70% for 3 screens,
50% for 5, and nothing for 10. Only a flat price holds across the niche.

```markdown
## BR-001 | We undercut SignStack for venues with 3 to 10 screens

- **Type:** Rule
- **Kind:** Product Type
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012; missing: SignStack's revenue, our margin at $80, a third direct competitor)
- **Next Target:** Would move to 3/5 if five owners with 3+ screens describe the same need (CFD-012)
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Costly
- **Review Trigger:** SignStack drops its ten-screen minimum or matches our price; check on 2027-03-15

### Statement

We are building an Undercut because SignStack bills every venue for at least ten screens, $200 a month
(CFD-007). A flat $80 or less is at least 60% lower at every size from 3 to 10.

- **Channel:** direct and self-serve; no field sales at this price
- **Scope:** the core workflow only; no point-of-sale system, nothing only chains need
- **Do not measure:** feature count, broad market share

### Options

- **Undercut (recommended).** Gives up chains. Best case against it: $80 saves the gym $20 a month but is
  new spending for the café (CFD-010), and MenuCast asks $35 (CFD-008).
- **Clone.** At $160 to $240 a month, a three-screen café still pays for ten.
- **Unbundle, Slice, Wrapper.** No platform, marketplace, or API on record.
- **Innovation.** Two competitors already sell this.
- **Do nothing.** Owners keep losing 90 minutes a week or $100 a month (CFD-010).

### Relationships

- `informed-by → CFD-012, CFD-007, CFD-008, CFD-010`
```
