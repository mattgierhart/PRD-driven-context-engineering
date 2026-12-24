# Playbook: product type

Settle which of six known approaches this product takes, and what that commits you to on price,
channel, scope, and speed. Run it once a Landscape exists and before anyone lists features. It ends in
one Product Type rule, or in "no type fits" and a question for Explore.

## Contents

1. Read first
2. Questions to ask, in order
3. The proof each type needs
4. What the type commits you to
5. How it goes wrong
6. Tripwires and what good looks like
7. What to write
8. Worked example

## 1. Read first

Pull the Landscape and its Competitor records with `related`. You want at least three direct
competitors plus adjacent tools, with prices. No Landscape: stop and hand off to Explore.

Crowding already says something:

- **Five or more, all much the same:** find a niche they serve badly, or stay out.
- **Two or fewer, and nobody uses a workaround:** stop. The signal is too weak for any type.
- **Two or fewer, and others tried and failed:** Innovation is possible, at high risk.

## 2. Questions to ask, in order

Stop at the first type that fits. The types that are easiest to prove come first; Innovation is the
last resort.

1. **"Is there a dominant platform doing many things, and does it do your thing poorly?"** Yes to both:
   **Unbundle**.
2. **"Is there a single-purpose leader with a validated market?"** Then **"Can you price 60% or more
   lower for a niche?"** Yes: **Undercut**. If not, **"Can you execute better, on speed or ease of
   use?"** Yes: **Clone**.
3. **"Does the customer live inside a platform, and does it have an app marketplace?"** Yes to both:
   **Slice**.
4. **"Is there a gap between two tools, and a documented API to fill it?"** Yes to both: **Wrapper**.
5. **"Are today's solutions fundamentally broken, and is the pain severe enough to pay for teaching
   people something new?"** Yes to both: **Innovation**. No to either: no type fits.
6. **"Who already earns money solving something similar?"** Ask it whenever they say nobody does this.
   One name with revenue means you are not innovating. You are cloning or undercutting.
7. **If two types fit: "Which one drives the price, the channel, and the scope?"** Record that one and
   name the other in the statement. Common pairs: Clone with Undercut, Unbundle with Undercut, Slice
   with Wrapper.
8. **"What would change your mind?"** Offer the early warning from section 5 as a first draft.

<!-- MATT: what you say to a founder who insists the idea is new and nobody does it -->

## 3. The proof each type needs

| Type | In one line | Proof it needs | Signals |
|------|-------------|----------------|---------|
| Clone | A proven product, done better | Leader's revenue, a feature gap, a weak moat | Leader just acquired; manual workarounds |
| Unbundle | One category pulled out of a broad platform | Platform size, neglect of the category, complaints | 10+ categories, yours busy and badly served |
| Undercut | Same job, simpler and cheaper for a niche | Price benchmarks, niche pain, what you can cut | "Too expensive for…" reviews; a segment leaving |
| Slice | An add-on in a platform's marketplace | Platform users, a marketplace, integration docs | Under 10 apps in your category; more, find a niche |
| Wrapper | A layer on existing data or tools | API access, a validated use, a cost model | Public API docs |
| Innovation | A new answer to a known problem | Failed alternatives, severe pain, a budget | Others tried and failed |

The bar rises from Clone and Unbundle, through Undercut, Slice, and Wrapper, to Innovation. When a
proof is missing, name it in the record, make it the Next Target, and advise getting it before they
accept. For Innovation, advise against accepting while any of the three is missing: if nobody spends
money on this today, the market may not exist. Job ads that name a budget prove a market for any type.

**The Undercut test.** "Can you deliver 80% of the value at 30% of the price?" Then: "Is the 20% you cut
unused by this niche?" Yes: strong. No: risky. A 60% gap picks Undercut, under 50% is a
Clone, and in between is the Clone with Undercut pair. Show the sum for the smallest and the largest
customer in the niche.

## 4. What the type commits you to

These are guardrails, not suggestions. A later price, channel, or scope that breaks one reopens the rule.

| Type | Price | Channel | Scope | First version | Do not measure |
|------|-------|---------|-------|---------------|----------------|
| Clone | Leader's price ± 20% | Where the leader sells | Core workflow plus 1 to 2 improvements | 14 to 21 days | Price |
| Unbundle | A premium for depth | Your own, into the vertical | 10x better than the platform; 3 to 5 features it will never build | 21 to 30 days | Breadth of features |
| Undercut | 50 to 70% below the leader, flat over per-seat, still profitable | Direct to the niche, self-serve | 80% of the value from 30% of the features | 7 to 14 days | Feature count |
| Slice | Marketplace norms, less its 15 to 30% cut (above 30%, redo the sums) | The marketplace | One integration, done exceptionally well | 14 to 21 days | Use outside the platform |
| Wrapper | Time saved, below what building the link would cost them | Integration partners | One pair of tools; error handling before features | 14 to 21 days | Feature count |
| Innovation | Pain severity; start high | Teaching: content, demos, community | The core idea, everything else by hand | 30 to 60 days, with checkpoints; stop fast on bad signals | Revenue, too early |

The numbers are uncalibrated working numbers. Use the days to compare types, never as a promise.

<!-- MATT: whether these day ranges still hold now that agents write the code -->

## 5. How it goes wrong

| Type | Main risk | Early warning | Do first | Becomes, if the evidence shifts |
|------|-----------|---------------|----------|---------------------------------|
| Clone | The leader matches you | They ship your difference | Move faster, narrow the niche | Undercut, when a niche is badly underserved |
| Unbundle | Too small alone | Under $1M addressable | Add the next vertical | Undercut inside the vertical |
| Undercut | A race to the bottom | A competitor matches your price | Build switching costs | Slice, when a platform opens up |
| Slice | The platform changes its rules | A policy announcement | Spread across platforms | Clone or Wrapper |
| Wrapper | The data source closes | An API deprecation notice | Add a second source | Innovation, or leave |
| Innovation | There is no market | Zero inbound interest | Pivot to Clone or Undercut | Clone or Undercut, when a rival has revenue |

## 6. Tripwires and what good looks like

| Trap | Signal | Fix |
|------|--------|-----|
| False Innovation | A competitor has revenue | Say "like [leader], built for [niche], at 60% less", not "revolutionary" |
| Clone with no edge | "We'll just do it better" | Name the edge, pick a niche and undercut, or leave |
| Undercut with no sums | No 50% saving or margin shown | Do the unit economics first |
| Slice with no ecosystem | No marketplace | Wrapper if there is an API; otherwise stand alone beside it |
| Unbundling a small platform | Under 1M users | Too little volume to pull out |
| Wrapper with no API | "We'll scrape it" | High risk: reconsider |

Good looks like: a stranger could argue with the reason, every type turned down says why, and the
missing proof is named.

## 7. What to write

- **One Rule, Kind Product Type.** Statement: "We are building a [type] because [specific evidence]",
  then the row from section 4 as limits, with what the product must not have and channels to avoid.
  `informed-by →` the claims and competitors behind it.
- **No type fits:** write nothing. Say which question stopped you and hand it to Explore.
- **Hand-off to Shape:** the price range, the scope limit, and what not to measure.

## 8. Worked example

The founder says "nobody does this". SignStack and MenuCast do, so Innovation is out. No platform is
on record, so question 2 decides. At SignStack's own $20 a screen with no minimum, the gap is 70% for 3
screens, 50% for 5, and nothing for 10. Only a flat price holds across the niche.

```markdown
## BR-001 | We undercut SignStack for venues with 3 to 10 screens

- **Type:** Rule
- **Kind:** Product Type
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012; missing: SignStack's revenue, our margin at $80)
- **Next Target:** Would move to 3/5 if five owners with 3+ screens describe the same need (CFD-012)
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Costly (price, channel, and scope all follow from it)
- **Review Trigger:** SignStack drops its ten-screen minimum or matches our price; check on 2027-03-15

### Statement

We are building an Undercut because SignStack bills every venue for ten screens, $200 a month
(CFD-007). A flat price of $80 or less is at least 60% lower at every size from 3 to 10. Sell direct and
self-serve. Must not have: a point-of-sale system or anything only chains need.

### Options

- **Undercut (recommended).** Gives up chains and the features they pay for.
- **Clone.** At $160 to $240 a month, a three-screen café still pays for ten.
- **Slice.** No platform or marketplace on record.
- **Innovation.** Two competitors already sell this.
- **Do nothing.** Owners keep losing 90 minutes a week or $100 a month (CFD-010).

### Relationships

- `informed-by → CFD-012, CFD-007, CFD-010`
```
