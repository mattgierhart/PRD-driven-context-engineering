# Playbook: metric readings

Read a number against the lines you drew before you saw it, and say what it means unsoftened. Shape sets the
number; Learn reads it.

Numbers marked † are uncalibrated working numbers with no source.

## Contents

1. Read first
2. Questions, in order
3. What each result means
4. When the kill threshold is hit
5. Why did it move?
6. What the pattern points at
7. What to write
8. Worked example

## 1. Read first

Pull the `Metric`: Definition, Target, Window, Kill Threshold (the stop line), Feeds Decision.

- **No metric fits:** never attach a number to the nearest one. The count stays in the report. Ask Shape for a
  metric if it matters. What one person did is Feedback, Channel `Usage`.
- **No Target or Kill Threshold:** nobody can call it good or bad. A line drawn now is for the next window.

## 2. Questions, in order

Lines first, so nobody bends them to fit the number.

1. **"Which number is this, and what did we say we would do at it?"** Read back the target, the kill
   threshold and what follows, word for word.
2. **"Is it counted the way we said?"** Same start, end and people.
3. **"Who and how many are behind it, and how many came back?"** Say "4 of 10", never "40%".
4. **"Is the window over?"**
5. **"So where is it?"** One of the four results in section 3, before any reason why.
6. **"Is it the same for everyone?"** Split by when they started, who they are, and where they came from.
7. **"What changed since the last reading?"** A release, a price, a competitor, an ad that ended. Did the step
   before it (visits) fall too?
8. **"Which claim does it make more likely, or less?"**
9. **"What did users tell us in the same weeks?"**

## 3. What each result means

| `Against Target` | When | Do | Next |
|---|---|---|---|
| Met | Window over, target reached | Say so once, with the count. `supports →` the claim | Explore, for the next claim. Shape, if the target was too easy |
| Short | Window over, between the two lines | Say it missed, never "on track". Find which group is short, fix, keep going | Build or Shape |
| Kill threshold hit | The stop line is crossed on its date (no date: the window's end) | Section 4 | Decide |
| Too early | Window still open | The count, no verdict. If the stop line can no longer be avoided, say that today, first | The final number, on the window's last day. `orient` asks until it is there |

**In week one, look for trouble.** A running total, such as sign-ups, should be at about 10%† of the month's
goal; this check fits nothing else. With two or more† numbers far below, start fixing now and hold promotion. A
good early number is not the result, and "it's early" is no answer in week three.

## 4. When the kill threshold is hit

1. **Say it first, in the metric's own words:** "Two of ten owners paid. We said fewer than three means we
   reopen who this is for."
2. **Ask them to stop promoting it** until Decide has settled it.
3. **"Did nobody want it, or did it break when they tried?"** Read the errors and open feedback; Explore asks
   people who gave up. An `Untested` line on the epic names a demo nobody tested: it may never have worked.
   "Not known yet" is an answer. Either way the line was hit.
4. **Write the Reading today,** `Against Target: Kill threshold hit`, with `contradicts →` the claim it tested,
   never `supports →`, and the answer to 3 in its `### Statement`. Leave the claim itself alone.
5. **Hand Decide the choice,** with that answer and the row in section 6 that fits. Do not choose.

Never clear the warning by changing the Reading or writing that choice. `check` cannot compare numbers:
a field that wrongly says Short warns nobody. None of these moves the line:

- "Two more are about to sign": they are not in the count.
- "Give it another month": a new line is Decide's, with this result on the table.
- "Ten is too small", "that number was a guess": we knew both when we set the line.

## 5. Why did it move?

**First: could it be chance?** Add the counts of two equal periods, take the square root and double it. A smaller
gap between them can be chance (the Poisson rule for counts). The same 20% drop:

- **10 to 8:** the gap is 2, against 8. Too few to say, which is not "nothing happened". Give both numbers, say
  what would settle it, and ask people.
- **100 to 80:** 20, against 27. It could be chance.
- **1,000 to 800:** 200, against 85. More than chance. Find out why.

Count different people, at least five on each side; never clicks, percentages, minutes or money. **Compare with
the first week too:** 50, 30, 20, 10 is a collapse, though the last two steps each pass as chance. This never
excuses a missed line.

**Then split it.** "10,000 signups!" is vanity when 95% have left: say how many started, and how many are here on
day 30. A made-up case: of 1,000 who joined in January 50% stayed a month, of 2,000 in February 30%, of 7,000 in
March 10%. The total is 10,000 and growing; 1,800 stayed. Ask what the early ones had that the later ones do not.
A share that settles beats any single day. And 32 of 100 can be 16 of 20 gyms and 16 of 80 cafés: a product for
gyms. What people do outranks what they say.

## 6. What the pattern points at

The first six usually mean change it; the last four, stop it. In brackets: what it reopens.

| You see | It may be |
|---|---|
| Few sign up, but a small group uses it a lot | Wrong audience (the Target rule) |
| Many sign up, few start | Wrong message, or a broken start (the Value). Explore asks people who never started |
| Heavy use, nobody pays | Wrong price, or a free plan that gives too much (the price in the Product Type rule). Offer the paid plan and count who takes it. Never ask "Would you pay?" |
| Customers cost a lot to win, few buy | Wrong channel (where we sell it) |
| Heavy use, no growth | A niche, if users will not bring a friend; the message, if the friends do not join (how big it can get) |
| Early ones stay, later ones leave | The new ones are the wrong fit (the Target rule) |
| Few sign up after a full push | No demand (the Problem claim) |
| They try it once and do not return: under 20%† back after a week, and falling | No lasting use, however happy the ratings (the Value). Explore asks what they used the next time |
| They go straight to a competitor | Something better (the Landscape) |
| It takes time from the main product | It costs too much (whether to keep it) |

## 7. What to write

- **A `Reading`** at the first look, and when the number is final, crosses a line, or changes what someone does.
  Other weeks are a line in the report.
- **`Value`** is the count with both lines beside it.
- **`Evidence Tier`:** 1 counts money received (a signature is a promise), 2 what people did, 3 what they reported.
- **`Confidence`:** 5/5 for real use over the full `Window`, 4/5 for a pilot, 3/5 for one site or one run. Say in
  `Source` how many sites and events.
- **Links:** `monitors →` the metric, `supports →` or `contradicts →` the claim. A later Reading of the same metric
  from the same start date `supersedes →` the earlier one. Set that one to `Superseded`, or one pilot counts twice.
  If the earlier one hit the line, the new title says both: "2 of 10 by the date, 4 ten days later". The hit stands.
- **It contradicts a claim?** `related` on that claim lists the accepted rules and decisions that rest on it. Name
  each, and hand Decide the question: does it still hold? Change neither the rule nor its `Decided By`.

## 8. Worked example

Fictional, on `examples/signage/after`.

```markdown
## CFD-019 | 4 of 10 owners paid for a pilot by January 31

- **Type:** Reading
- **Status:** Proposed
- **Confidence:** 4/5 (money received, but for a pilot)
- **Next Target:** Would move to 5/5 if the four pay again after the pilot
- **Source:** The founder's signed pilots and payments, counted 2027-02-01: 10 owners asked, 4 signed, all 4 paid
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
- **Next Target:** Would move to 5/5 with 30 full days past the pilot
- **Source:** The publish log, read 2027-02-22: 4 owners, 6 sites, 24 screens, 31 rounds
- **Evidence Tier:** 2
- **Value:** 4 minutes, median (target under 5, stop over 30 on day 30)
- **Window:** 2027-02-01 to 2027-02-21
- **Against Target:** Too early

### Relationships

- `monitors → KPI-001`
- `supports → CFD-012, CFD-013`
```

Line one of the report: "Four of ten owners paid. We wanted five." Both claims have now earned 3/5. CFD-012 may go up;
its title stays open: nobody has timed Chainboard. CFD-013 stays: the log shows a fast round, not an owner with
her Monday back. `orient` asks for KPI-001 again: its last day is 2027-03-02.
