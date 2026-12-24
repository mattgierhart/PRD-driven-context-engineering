# Playbook: problem framing

Turn an idea or a hunch into a problem statement that names who hurts, how, at what cost, and why
now, with every claim tied to evidence in the graph. This is where an empty graph starts.

## Contents

1. Check the gaps first
2. Questions to ask, in order
3. Research moves by gap
4. Tripwires
5. What good looks like
6. What to write
7. Worked example

## 1. Check the gaps first

Before drafting anything, fill this table from `orient`, `related`, and what the person tells you.

| Element | Status | Source |
|---------|--------|--------|
| Who is hurting? | Validated / Hypothesis / Missing | record IDs or "the person" |
| What pain exists? | | |
| What does it cost? | | |
| Why now? | | |
| What is impossible today? | | |

- **Fewer than two Validated:** save the idea anyway, as one `Problem` at 1/5 in the person's words, with
  `Missing` in each empty field. Say it is untested. Interviews need a claim to test.
- **Three or more Missing:** the next step is research (section 3), not a better sentence. Never fill a hole
  with a guess, in the record or in your reply.
- "Validated" means an evidence record backs it. The person's conviction is a hypothesis.

## 2. Questions to ask, in order

Ask one or two at a time. The order matters: each answer sharpens the next question.

1. **"Name three people or companies who have this problem."** Then: "Could you find ten more in
   48 hours? Where would you look?" A problem nobody can find people for is not yet a problem.
2. **"What did one of them do the last time it happened?"** You want behavior you could watch,
   not a feeling. If the answer is "they'd probably…", it is a hypothesis.
3. **"What have they already tried or paid for?"** Money spent and workarounds built are the
   strongest evidence there is (tier 1 and 2). No attempt at all is a warning sign.
4. **"What does it cost them?"** Push for a number: hours a week times an hourly rate, money spent
   on the workaround, missed revenue, or penalty times probability for risk.
5. **"Why now? What changed?"** Regulation, a cheaper enabling technology, funding flowing into
   the category, a shift in buyer behavior. "It has always been bad" means no urgency.
6. **"What can't they do because of this?"** The opportunity cost often carries the value story
   (flash promotions they cannot run, audits they cannot pass in time).
7. **"What would tell us we are wrong?"** Write the answer down as the claim's `Kill Criteria`.

## 3. Research moves by gap

Run these yourself when you have web access. Every hit becomes a record with its source link and tier:

- **A product that already sells the fix** is a `Competitor` record from the start, with its
  `Category`. Link it to the claim it bears on; `part-of →` can wait for the Landscape. Tell the
  person now: it is often the answer to "is it any good?".
- **Anything else** is an `Observation`. So is what the person tells you somebody else said or did.

Where to look:

- **Who is unclear.** Search job boards for roles that do the work manually ("[task] coordinator");
  company size and salary are budget signals. Read who writes reviews of tools in the category
  (titles, company sizes). Read self-described roles in community threads.
- **Pain is unvalidated.** Mine 1 to 3 star reviews of the closest tools for the exact complaint.
  Search communities for "[workflow] frustrating" and keep threads with 10 or more upvotes, which
  the community has already validated. Read competitor support forums for what people tried.
- **Cost is unquantified.** Salary from a job post ÷ 2,080 hours = hourly cost of the manual work.
  Freelancer and agency rates price the workaround. Regulation penalty amounts price the risk.
  "How long does [task] take" threads give self-reported time per occurrence.
- **Why now is missing.** Look for regulation effective dates, cost drops in the enabling
  technology, funding rounds in the category, and recent trend pieces about buyer behavior.

**Pull several pains from one source.** One quote often holds three or four distinct pain
dimensions. "USB sticks removed for every update, no scheduling, screens don't talk to each other,
priced for 100+ displays" is four: sneakernet updates, no scheduling, no central control, and a
price mismatch. Name each one in the record so later claims can link to it.

## 4. Tripwires

| Trap | Sounds like | Do instead |
|------|-------------|------------|
| Vague who | "Small businesses" | "Cafés and gyms with 1 to 10 screens" |
| Feature as problem | "They need a dashboard" | "Managers can't see status across sites, so responses take 2 hours" |
| Solution creep | "The MVP must do X" | Stay on the problem; scope belongs to Shape |
| Missing cost | "It's annoying" | "It costs about 90 minutes a week" |
| Speculation | "Users might want…" | Find evidence or record it as an open question |
| One loud source | Every quote is from the founder's friend | Find independent sources before raising confidence |

## 5. What good looks like

- At least one tier 1 or 2 evidence record (money or a workaround).
- Cost has a number with its arithmetic shown.
- "Who" is specific enough to build a prospect list from it.
- "Why now" rests on at least a tier 3 signal.
- You could find ten people with this problem in 48 hours, watch the pain happen, and measure its
  cost without leading questions.

The one-sentence version, for the report: **[Who] faces [pain] costing [amount] because [root
cause]; [trigger] makes it urgent now; today's options fail because [gap].**

## 6. What to write

- **One `Problem` claim** with the five element fields (`Who`, `Pain`, `Cost`, `Why Now`,
  `What Is Impossible`), a one-sentence `### Statement`, and `Kill Criteria`.
- **One `Observation` per source signal**, with the verbatim quote, link, tier, and the pain
  dimensions it holds. Link each with `supports →` the Problem, or `contradicts →` it. A product
  that sells the fix is a `Competitor` instead (section 3).
- Desk research alone rarely earns more than 2/5. The usual Next Target is interviews: hand off to
  the mom-test playbook with the claim ID.

## 7. Worked example

A founder says: "Small shops hate updating their menu screens." After the questions and two
research moves, the graph gains:

```markdown
## CFD-001 | Small venues with 1–10 screens lose time and sales updating signage by hand

- **Type:** Problem
- **Status:** Proposed
- **Confidence:** 2/5 (two public observations, no interviews yet)
- **Next Target:** Would move to 3/5 if three in-segment owners describe a specific recent update
- **Source:** Desk research, 2026-12-02 (CFD-002, CFD-003)
- **Who:** Cafés, gyms, and shops with 1 to 10 screens and no IT staff
- **Pain:** Updates mean walking USB sticks to each screen; no scheduling; no central control
- **Cost:** 15–30 minutes per update cycle per site (CFD-002), before missed promotions
- **Why Now:** $30 streaming sticks make cheap screens common; owners now run more of them
- **Kill Criteria:** Three of five in-segment owners recall no recent update that cost them time or sales
- **What Is Impossible:** Daypart menus and same-day promotions

### Statement

Small venues that run a few screens update them by hand, one screen at a time, which costs time every
week and rules out time-sensitive content.

### Relationships

- `supported-by → CFD-002, CFD-003`
```

The report then says what the graph still lacks (no interviews, no money signal) and proposes the
mom-test playbook to test CFD-001 with three owners.
