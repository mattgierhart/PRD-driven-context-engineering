# Playbook: pain to value

Turn a pain the graph can prove into one sentence that says what someone gains, in the pain's own
unit, with proof that they want it. Run it before any feature is named. It ends in one `Value`
record per gain, or in a plain "nobody has shown they want this yet". The ten seconds† in question 6 is
a working number, uncalibrated.

## Contents

1. Read first
2. Questions to ask, in order
3. From pain to value
4. Prove they want it
5. Tripwires
6. What good looks like
7. What to write
8. Worked example

## 1. Read first

- `orient --for shape` lists the pains no Value answers. Run `related <ID> --depth 2` on the one you
  pick and read the evidence behind it, not only the claim.
- Read the `Target` rule if there is one: the value is for those people.
- **Contested pain?** Write the value for the people whose evidence holds, and say who is left out.
- **No pain with evidence behind it?** Stop, and hand off to Explore (problem-framing).

## 2. Questions to ask, in order

Settle the unit, then the sum, then the wording. Ask for proof once there is a claim to prove. Look up
questions 1 and 5 in the graph before you ask them.

1. **"Which of these pains are we answering, and which are we leaving?"** Read them out from the
   graph. Every pain gets an answer or is named as left out. No filler values.
2. **"Is it time, money, risk, or something they can't do at all?"** One unit per value. If they
   say two, start with the one that has a number in the evidence. If both do, keep the hours as the unit
   and show the money beside them.
3. **"How often does it happen, and what does it add up to in a month?"** Do the sum together, from
   the records.
4. **"What would they do with it back?"** "Save time" is half an answer. If no record says, leave
   the gap open and pass the question to Explore.
5. **"What proof do we have that they want this outcome?"** Go down the ladder in section 4 and stop
   at the first yes.
6. **"Can you say it to a prospect in under ten seconds†? Would it work as a headline?"** Have them
   say it aloud. If a product noun comes out, it is still a feature.
7. **"Who cares most about this? Who pays first?"** If the `Target` rule names someone else, or there
   is none, hand it to Decide with who pays today.

<!-- MATT: the question you ask when the person states the value as a feature ("it lets them update from a phone") -->

## 3. From pain to value

**Match the unit.** Minutes lost are answered in minutes, dollars in dollars. A possible fine is
answered by the exposure removed, not by hours saved.

**Show the sum, then claim the low end.** Add small costs up until the number is one somebody would
act on. If the records said 15 to 30 minutes, 2 to 4 times a week, that would be 30 to 120 minutes a
week, or about 2 to 9 hours a month: claim "2 hours or more". One measurement has no low end: give the
sum and say whose it is.

**Put the money beside the hours** when a record gives a rate: 5 hours a week is about 250 hours a year,
or $12,500 at $50 an hour. Name the record the rate comes from. Never supply one yourself.

<!-- MATT: how much you take off a saving when people report it themselves -->

**Take the framing from the words in the evidence**, not from the tone you like:

| Framing | Use when | Listen for |
|---------|----------|------------|
| Negative Removal | The loss is acute and has a number | "hate", "wasting", "losing" |
| Positive Gain | They can see what they are missing | "I wish I could…" |
| Capability Unlock | It is impossible today, not just hard | "We can't…" |
| Risk Reduction | A regulation or a penalty is cited | Fines, audits |

**Reach for the matching pattern:**

| The pain | The value |
|----------|-----------|
| Costs X hours | Reclaim X hours for [the work they named] |
| Costs $X | Save $X, or put it into growth |
| Risks a $X penalty | Remove $X of exposure |
| "We can't do X" | Now able to X when [trigger] |
| Takes X steps | Done in Y steps |
| Arrives days or weeks late | There at once |
| Manual process | Automatic, **and they can see that it worked** |
| "Too expensive for us" | What they need of it, at [fraction] of the cost |
| "I don't know if…" | See it at once |
| Error-prone | No errors, counted by [measure] |

## 4. Prove they want it

`Desire Tier` measures wanting; the evidence tier measures pain. People can hurt and still not want
your answer, so never copy one scale into the other.

| Tier | Ask | Weight |
|------|-----|--------|
| 1 | "Are they paying for this outcome elsewhere?" | Highest |
| 2 | "Are they building workarounds to get it?" | Strong |
| 3 | "Did they say they want it, unprompted?" | Acceptable |
| 4 | "Did they agree when we asked?" | Weak |
| 5 | "Are we assuming?" | Reject |

**The gate: at least one Value at Desire Tier 1 to 3 before any feature is mapped to it.** The line
runs between "said unprompted" and "agreed when asked". Write one number, never a range, with its
record. Below the gate, name the tier you need and hand Explore the search:

| To reach | Look for |
|----------|----------|
| 1 | "[outcome] software" or "tool" with pricing; "[outcome] service" or "consultant" with rates; job posts for people who deliver it, with salaries |
| 2 | "[task] spreadsheet" or "template"; "how I [outcome] manually", counting the steps; "[task] workflow" or "stack", for tools taped together |
| 3 | "I wish I could [outcome]"; reviews that say "I wish it would"; feature-request threads, by upvotes. Drop answers to a survey |
| A firm number | "[task] time study" or "benchmark"; case studies that show their method; "saves me [n] hours" |

## 5. Tripwires

| Trap | Signal | Fix |
|------|--------|-----|
| Feature as value | "Dashboard", "tool", "app" in the sentence | Say what they gain by having it |
| Solution creep | It says how: "from your phone" | Keep the what: "without going to each screen" |
| Unmeasurable | "Better", "easier", no number | Add the number: "right the same day, not a week later" |
| Round inflation | "Save 10 hours", no sum | Show the calculation or drop the number |
| Pain passed off as desire | Strong pain record, nobody wants the outcome yet | Lower the Desire Tier and say so |

## 6. What good looks like

- One sentence with no product noun in it, that you could test as a headline on strangers.
- The pain's own unit, with the sum in view.
- One Desire Tier, with a record ID next to it.

<!-- MATT: how you tell a time saving people will pay for from one they only nod at -->

## 7. What to write

- **One `Value` record per gain.** `Value Unit` holds the unit and the amount. Link `derived-from →`
  the pain and `supported-by →` the records that show they want it. `derived-from` alone earns 1/5.
- **Nothing to write** at Desire Tier 5. Put the question in the report for Explore.
- **Next:** a Value at Desire Tier 1 to 3 is ready for
  [outcome-metrics](outcome-metrics.md).

## 8. Worked example

Fictional, on `examples/signage/after`. The café owner said "Make it work from my phone" (CFD-004). That
is a how. The job under it is changing prices without being on site, and her record holds two gains in
two units.

```markdown
## CFD-013 | Owners get their Monday round back

- **Type:** Value
- **Status:** Proposed
- **Confidence:** 2/5 (two interviews: one shows the time, one pays to avoid it)
- **Next Target:** Would move to 3/5 if a third owner with 3 or more screens times their last round
- **Source:** Shape session, 2026-12-16
- **Framing:** Negative Removal
- **Value Unit:** Time, 90 minutes a week for six screens
- **Desire Tier:** 1 (CFD-005 pays $25 a visit to have it done)

### Statement

An owner with two cafés and six screens stops walking 90 minutes every Monday. That is 6 hours a month
(90 minutes × 4 rounds), one owner's figure. A gym owner pays $25 a visit to skip the same job
(CFD-005). What she would do with the hours is not recorded.

### Relationships

- `derived-from → CFD-004`
- `supported-by → CFD-004, CFD-005`

## CFD-014 | Prices are right on every screen as soon as they change

- **Type:** Value
- **Status:** Proposed
- **Confidence:** 2/5 (two interviews: two wrong prices, and one owner who pays to avoid it)
- **Next Target:** Would move to 3/5 if a third owner describes a wrong screen and what it cost
- **Source:** Shape session, 2026-12-16
- **Framing:** Negative Removal
- **Value Unit:** Risk, days a wrong price stays up: 7 today, none after
- **Desire Tier:** 1 (CFD-005 pays about $100 a month "so the screens don't lie")

### Statement

A price changed once is right on every screen, the same day. In November two changes stayed wrong for a
week (CFD-004); what that cost is not recorded.

### Relationships

- `derived-from → CFD-004`
- `supported-by → CFD-004, CFD-005`
```

The gym owner's record supports both: he pays to have the round done, and his words say why. The report
also names who is left out: the single-screen owner whose update takes five minutes (CFD-006).
