# Playbook: product type

Settle which of six approaches this product takes, and what that commits you to. Run it once a Landscape
exists, before anyone lists features.

Numbers marked † are uncalibrated working numbers with no source. Never quote one as a benchmark.

Contents: 1 read first, 2 questions, 3 proof, 4 guardrails, 5 failures, 6 records to write, 7 example.

## 1. Read first

Read the Landscape and its Competitor records, prices included. No Landscape: stop and hand off to Explore.

Crowding already says something:

- **Five or more†, all much the same:** find a niche they serve badly, become the best add-on to a platform
  they share, or stay out.
- **Five or more†, each in its own segment:** take the one nobody serves, or clone the weakest.
- **Two or fewer†, and nobody uses a workaround:** stop. The signal is too weak.
- **Two or fewer†, and others tried and failed:** Innovation is possible, at high risk.
- **Anything else:** go on, and name the missing competitors after `Still missing:`.

## 2. Questions, in order

The first type that fits is your candidate. Innovation is the last resort.

1. **"Does a dominant platform offer your thing as one of many, and do it poorly?"** Yes to both:
   **Unbundle**, pulling that one category out. A slide deck or spreadsheet bent to the job is a workaround,
   not a platform.
2. **"Is there a single-purpose leader with a validated market?"** If a cheaper competitor already serves your
   niche, that one is the price leader: compare with its price. Then **"Can you price 60%† or more lower for a
   niche?"** Yes: **Undercut** (at 50 to 60%, see section 3), the same job, simpler and cheaper. If not, **"Can
   you execute better, on speed or ease of use?"** Yes, and you can name the edge: **Clone**, a proven product
   done better. "We'll just do it better" is a no: go on.
3. **"Does the customer live inside a platform, and does it have an app marketplace?"** Yes to both:
   **Slice**, an add-on sold there. No marketplace: try question 4, or stand alone beside the platform.
4. **"Is there a gap between two tools, and a documented API to fill it?"** Yes to both: **Wrapper**, an AI or
   API layer on what exists. "We'll scrape it" is not an API.
5. **"Are today's solutions fundamentally broken, and is the pain severe enough to pay for teaching people
   something new?"** Yes to both: **Innovation**, a new answer to a known problem. No to either: no type fits.
6. **"Who already earns money solving something similar?"** One name with revenue means you are cloning or
   undercutting, not innovating. Say "like [leader], for [niche], at [x]% less", not "revolutionary".
7. **If two types fit: "Which one drives the price, the channel, and the scope?"** Record that one and name
   the other in the statement. Common pairs: Clone or Unbundle with Undercut, Slice with Wrapper.

<!-- MATT: what you say to a founder who insists nobody does this -->

## 3. The proof each type needs

| Type | Proof it needs | Signals |
|------|----------------|---------|
| Clone | Leader's revenue, a feature gap, a weak moat | Leader just acquired; manual workarounds |
| Unbundle | Platform size, neglect of the category, complaints | 10+† categories, yours busy and badly served; under 1M† users is too small |
| Undercut | Price benchmarks, niche pain, what you can cut | "Too expensive for…" reviews; a segment leaving |
| Slice | Platform users, a marketplace that wants outside apps, integration docs | Under 10† apps in your category; more, find a niche |
| Wrapper | API access, a validated use, a cost model | Public API docs; manual workarounds |
| Innovation | Failed alternatives, severe pain, a budget | Others tried and failed |

The bar rises from Clone and Unbundle, through Undercut, Slice, and Wrapper, to Innovation. Name each missing
proof after `Still missing:` in the Statement, and advise getting it before they accept. When most are missing, go back
to Explore. For Innovation, advise against accepting while any is missing: if nobody spends money on this
today, the market may not exist. Job ads with a budget suggest one does.

**The Undercut test.** Do the sums first: the gap and your margin, for the niche's smallest and largest
customer, against the leader and what that customer pays now. A gap of 50 to 60%† with an edge is a Clone
and Undercut pair. The strong form is "Can you deliver 80%† of the value at 30%† of the price?" Then: "Is the
20% you cut unused by this niche?" If not, call it risky.

## 4. The guardrails each type sets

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

In the pre-mortem (front door, step 3), offer the main risk of their type if they name none.
Good looks like: a reason specific enough to argue with, and one per type turned down.

## 6. What to write

- **One Rule, Kind Product Type.** Statement: "We are building a [type] because [specific evidence]", then the
  limits from section 4. Always give the Scope percentages and `Do not measure`: Shape reads both here. Add what the
  product must not have and channels to avoid, then `Still missing:`. `informed-by →` the claims and
  competitors behind it.
- **Review Trigger:** the likeliest reason from the pre-mortem, or the early warning in section 5.
- **No type fits:** write nothing. Hand Explore the question that stopped you.

## 7. Worked example

Fictional. Charging Chainboard's $20 a screen without its minimum would undercut it by 70% for 3 screens, 50% for 5,
and nothing for 10. So our price is flat.

```markdown
## BR-001 | We undercut Chainboard for venues with 3 to 10 screens

- **Type:** Rule
- **Kind:** Product Type
- **Status:** Proposed
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Costly
- **Review Trigger:** Chainboard drops its ten-screen minimum or matches our price; check on 2027-03-15 (suggested)

### Statement

We are building an Undercut because Chainboard bills every venue for at least ten screens, $200 a month
(CFD-007). A flat $80 or less is at least 60% lower at every size from 3 to 10.

- **Channel:** direct and self-serve; no field sales at this price
- **Scope:** the core workflow only, 80% of the value from 30% of the features; no point-of-sale system,
  nothing only chains need
- **Do not measure:** feature count, broad market share

Still missing: Chainboard's revenue, our margin at $80 a month, three more competitors.

### Options

- **Undercut (recommended).** Gives up chains. Best case against it: $80 saves the gym $20 a month but is
  new spending for the café (CFD-010). Tillboard's $35 is only for its own point-of-sale users (CFD-008).
- **Clone.** At $160 to $240 a month, a three-screen café still pays for ten.
- **Unbundle, Slice, Wrapper.** No platform, marketplace, or API on record.
- **Innovation.** Two competitors already sell this.
- **Do nothing.** Owners lose 90 minutes a week or $100 a month (CFD-010).

### Relationships

- `informed-by → CFD-012, CFD-007, CFD-008, CFD-010`
```

Pre-mortem: Chainboard drops its minimum (now the Review Trigger), and $80 leaves no margin (now under
`Still missing:`). The ask:

> BR-001: undercut Chainboard for venues with 3 to 10 screens, flat $80 or less. Evidence behind it 2/5
> (CFD-012), still Proposed. Missing: Chainboard's revenue, our margin, more rivals. Gives up chains; costly
> to undo. We look again on 2027-03-15, or if it drops its minimum or matches us.
> **Undercut (recommended)** · **Clone** · **Not now**
