# Playbook: metric readings

Read a number against the lines you drew before you saw it, and say what it means unsoftened. Run it when a
pilot count comes in, a window closes, or a number moved and nobody knows why. It ends in a `Reading`, or in
one line of the report. Shape sets the number; Learn reads it.

Numbers marked † are uncalibrated working numbers with no source.

## Contents

1. Read first
2. Questions, in order
3. What each result means
4. When the kill threshold is hit
5. Why did it move?
6. What the pattern points at
7. Tripwires
8. What to write
9. Worked example

## 1. Read first

Pull the `Metric`: Definition, Target, Window, Kill Threshold, Feeds Decision.

- **No metric fits:** never attach a number to the nearest one. Say what the count can and cannot tell you
  (section 5), and ask Shape for a metric if it matters. What people did is Feedback, Channel `Usage`.
- **No Target or Kill Threshold:** nobody can call it good or bad. A line drawn now is for the next window.

## 2. Questions, in order

Read the lines aloud before the number, so nobody bends them to fit it.

1. **"Which number is this, and what did we say we would do at it?"** Read back the target, the kill
   threshold and what follows, word for word.
2. **"Is it counted the way we said?"** Same start, end and people. "Keen" is not "signed".
3. **"Who and how many are behind it?"** Sites and events, then the count: "4 of 10", never "40%".
4. **"Is the window over?"** Before that it can cross a line, but it cannot pass.
5. **"So where is it?"** One of the four results in section 3, said before any reason why.
6. **"Is it the same for everyone?"** Split by when they started, then by who they are.
7. **"What changed since the last reading?"** A release, a price, a new kind of customer.
8. **"Which claim does it make more likely, or less?"**
9. **"What did users tell us in the same weeks?"**

<!-- MATT: the words you use when a number you wanted to pass did not -->

## 3. What each result means

| `Against Target` | When | Do | Next |
|---|---|---|---|
| Met | Window over, target reached | Say so once, with the count. `supports →` the claim | Explore, for the next claim. Shape, if the target was too easy |
| Short | Window over, between the two lines | Say it missed. Find which group is short, fix, keep going | Build or Shape |
| Kill threshold hit | The number is reached, and so is its date (none: the window's end) | Section 4 | Decide |
| Too early | Window still open | The count, no verdict. If the stop line can no longer be avoided, say that today, first | Keep reading |

Halfway to the target is Short, not "on track". In week one, look for trouble: expect about 10%† of the month's
goal, and with two or more† numbers far below that, start fixing now. A good early number is not the result.

## 4. When the kill threshold is hit

1. **Say it first, in the metric's own words:** "Two of ten owners paid. We said fewer than three means we
   reopen who this is for. That is where we are."
2. **Ask them to stop promoting it** until they have chosen what happens next.
3. **Write the Reading today,** `Against Target: Kill threshold hit`, with `contradicts →` the claim it tested.
   Leave the claim itself alone. No other support outweighs the line.
4. **Hand Decide the choice,** with the row in section 6 that fits. Do not choose.

`check` warns until an accepted Rule or Decision is `informed-by →` this Reading, whichever way they go. Never clear it by
changing the Reading or writing that choice yourself. `check` cannot compare numbers: a field that wrongly says
Short warns nobody. None of these moves the line:

| They say | You say |
|---|---|
| "Two more are about to sign" | They are not in the count. If they pay later, that is a new fact with its own date |
| "Give it another month" | A longer window is a new line, and a choice for Decide, with this result on the table |
| "Ten is too small", "that number was a guess" | We knew both when we set the line |
| "Keep it upbeat for the investor" | The count goes first there too |

## 5. Why did it move?

**First: is there enough to say?** Counts wobble by themselves. Add two equal periods together and take the
square root. A gap under twice that can be chance (the Poisson rule for counts). The same 20% drop:

- **10 to 8:** the gap is 2, against 8. Too few to say.
- **100 to 80:** 20, against 27. It could be chance; look again next week.
- **1,000 to 800:** 200, against 85. Real. Find out why.

This never excuses a missed line.

**Then split it.** Averages lie. A made-up case: of 1,000 who joined in January 50% stayed a month, of 2,000 in
February 30%, of 7,000 in March 10%. The total is 10,000 and growing; 1,800 stayed, and each month is worse.
Ask what the early ones had that the later ones do not. A curve that levels off beats any single day on it.

Report the cause as a guess, for Explore to test. What people do outranks what they say.

## 6. What the pattern points at

For a drop nobody can explain, or a line that was missed. The first five usually mean change it; the last four,
stop it.

| You see | It may be, and the cheapest way to tell | It reopens |
|---|---|---|
| Few sign up, but a small group uses it a lot | Wrong audience | The Target rule |
| Many sign up, few start | Wrong message, or a broken start. Explore asks people who never started | The Value |
| Heavy use, nobody pays | Wrong price, or a free plan that gives too much. Offer the paid plan and count who takes it. Never ask "Would you pay?" | The price in the Product Type rule |
| Customers cost a lot to win, few buy | Wrong channel | Where we sell it |
| Heavy use, no growth | A niche, if users will not bring a friend. Or nobody knows | How big it can get |
| Few sign up after a full push | No demand | The Problem claim |
| Happy ratings, then gone; under 20%† back after a week, and falling | A novelty. If early months stay and late ones leave, the new ones are the wrong fit | The Value |
| They go straight to a competitor | Something better | The Landscape |
| It takes time from the main product | It costs too much | Whether to keep it |

<!-- MATT: which of these patterns you have met, and whether the reading held -->

## 7. Tripwires

| Trap | Signal | Fix |
|---|---|---|
| Good news first | The kill threshold turns up in line nine | The number that hurts goes in line one |
| Vanity | "10,000 signups!", and 95% have left | "1,000 signups, 50% started, 40% still here on day 30" |
| Waiting it out | "It's early", in week three | Read week one in week one |

<!-- MATT: a launch where the early number looked bad and was wrong, and what told you to wait -->

## 8. What to write

- **A `Reading`** when the number is final, crosses a line, or changes what someone does. A weekly number is a
  line in the report.
- **`Value`** is the count with both lines beside it. `Source` says where it was read. Only money received is
  tier 1; a signature is a promise.
- **Links:** `monitors →` the metric, `supports →` or `contradicts →` the claim. A later Reading of the same metric
  from the same start date `supersedes →` the earlier one. Set that one to `Superseded`, or one pilot counts twice.
- **Raise a claim** only if the number shows what the claim says, and give it a new Next Target.

## 9. Worked example

Fictional, on `examples/signage/after`, with Shape's metrics.

```markdown
## CFD-019 | 4 of 10 owners paid for a pilot by January 31

- **Type:** Reading
- **Status:** Proposed
- **Confidence:** 4/5 (money received, but for a pilot)
- **Next Target:** Would move to 5/5 if the four pay again after the pilot
- **Source:** The founder's signed pilots and payments, counted 2027-02-01: 10 owners asked, 4 paid
- **Evidence Tier:** 1
- **Value:** 4 of 10 (target 5, stop under 3)
- **Window:** 2027-01-02 to 2027-01-31
- **Against Target:** Short

### Relationships

- `monitors → KPI-002`
- `supports → CFD-012`

## CFD-015 | A full update round took 4 minutes, the median of the pilot's first three weeks

- **Type:** Reading
- **Status:** Proposed
- **Confidence:** 4/5 (real use, but a pilot, and 21 of its 30 days)
- **Next Target:** Would move to 5/5 with 30 full days from owners past the pilot
- **Source:** The publish log, read 2027-02-22: 4 owners, 6 sites, 24 screens, 31 rounds
- **Evidence Tier:** 2
- **Value:** 4 minutes, median (target under 5, stop over 30 on day 30)
- **Window:** 2027-02-01 to 2027-02-21
- **Against Target:** Too early

### Relationships

- `monitors → KPI-001`
- `supports → CFD-012, CFD-013`
```

Line one of the report: "Four of ten owners paid. We wanted five." With two, CFD-019 would say `Kill threshold
hit` and `contradicts → CFD-012`. Both claims have now earned 3/5. CFD-012 may go up. CFD-013 stays: the log
shows a fast round, not an owner with her Monday back.
