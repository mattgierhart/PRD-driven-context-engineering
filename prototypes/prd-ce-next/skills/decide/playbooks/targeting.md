# Playbook: targeting

Decide who the product is for, who it is not for yet, and the way in. Run it once a Landscape exists,
best after a Product Type rule. It ends in a Target rule and an Avoid rule, often with a Wedge.

Numbers marked † are uncalibrated working numbers: earlier PRD-CE skills used them and gave no source.
Never quote one as a benchmark.

## Contents

1. Read first
2. Questions, in order
3. Judge their hold
4. Add up the cost of leaving
5. Find the way in
6. Say who it is not for
7. What to write
8. Worked example

## 1. Read first

Run `related` on each Competitor record, workarounds and doing nothing included. Each gets a call here:
compete, avoid, or wedge.

- **No Competitor record with a source:** stop and hand off to Explore. Never target on a guess about how
  the category usually works.
- **Nothing on how hard they are to leave:** find out what you can now (section 4). Name the page and the
  date in the rule, and hand Explore the record to write.
- **A contested claim:** read what contradicts it. It may mark the edge of the segment.

## 2. Questions, in order

1. **"Of the people we have heard from, who already pays or works around this? Who like them could you
   call this week?"** If two groups tie, say so, and recommend one to call first.
2. **"Where is their moat weakest? Which segments do they ignore?"** Ask it per competitor, starting with
   the one customers would compare us to first. "Everywhere" is no answer.
3. **"Why hasn't [competitor] already built this?"** You want a reason to refuse it.
4. **"What would it cost this customer to leave, in hours and dollars?"** See section 4.
5. **"What habit must they break to use ours?"** For spreadsheets, paper, and doing nothing, that is
   the whole barrier.
6. **"Can they start with us beside the tool they have?"** Connecting to it makes you an addition, not a
   replacement, which is far easier.
7. **"Who do we turn away, until when, and what is the exception?"**
8. **"What would a well-funded competitor do to block you?"** The answer is usually the Review Trigger.
9. **"What would make our target choose a competitor instead?"**

<!-- MATT: the question that gets an owner to name who they will turn away -->

## 3. Judge their hold

First name what holds customers: **switching costs** (years of data, deep connections), a **network**
(each side needs the other there), **data** nobody else has, **trust** (a regulated or high-risk choice),
**scale** (one more customer costs them almost nothing), or **regulation** (a certificate you must have).
"They're big" is not a hold, and "they have AI" is not data. For small software products, switching costs
and trust matter most; network and scale rarely apply.

Then rate it in your segment, never the whole company. In one fictional case, a tool took 80 to 200 hours
to leave at a mid-size firm and under 10 at one with fewer than ten people.

| Strength here | What you see | Call |
|---------------|--------------|------|
| Impenetrable | Several holds at once; 10+ years† of their data; "It would take years to switch" | Avoid, unless they ignore your segment |
| Strong | 1 to 2 year contracts†; high satisfaction and low churn, despite complaints | Same |
| Moderate | Workarounds, an export button, 5 to 10%† churn (period not stated) | Wedge |
| Weak | Monthly plans, high churn, price shopping | Compete head on |
| Eroding | New tools gaining share, one complaint growing, prices falling, the feature now common | Compete hard, or say why you wedge |

Best proof first: someone who switched or tried to, reviews that describe switching, pricing pages.

## 4. Add up the cost of leaving

| Cost | High when | How to find out |
|------|-----------|-----------------|
| Contract | Over 6 months†, or a fee to leave | Read the pricing page and terms |
| Setup | 40+ hours†; under 4† is low | Try the tool |
| Data | Their own format, no standard export | Test the export |
| Retraining | A method of their own, team habits | Read the onboarding docs |
| Connections, the one people miss | Other tools depend on it | List what it connects to |

Add up hours and dollars. Above $5K† or 40 hours† is a real barrier.

<!-- MATT: your line for a real switching barrier when the customer is a café -->

## 5. Find the way in

There is a wedge when their moat does not apply to this segment, one feature is cheap to switch to, you
can run beside their tool, or price hurts more than switching does. Lead with that one feature, never
call yourself a replacement, and name the event that lets you expand. A use that pays off for one person
gets past a network.

**Workarounds hold on by habit.** Listen for "What if the new thing breaks?", "I know Excel", and "Hard
to explain spending on software". They open the day the manual way fails: a lost item, a failed audit,
a wrong price. Compete head on, aim at that day, and give the first value in under 5 minutes†.

<!-- MATT: the sign that a wedge is a dead end -->

## 6. Say who it is not for

Every Target rule gets an Avoid rule with its own end. Leave a door open for people who come to you fed up
with the competitor; those already leaving pay the switching cost anyway.

| Kind | Say it like this | Reopen when |
|------|------------------|-------------|
| Target | Target [segment], where [competitor]'s moat does not reach because [reason] | They go after it, or it is harder to switch than we thought |
| Avoid | Do not target [segment] until [condition], because [what holds them] | Their hold slips, or we meet the condition |
| Wedge | Enter through [feature or use], which gets past [barrier] | They close it, or users ask us to replace the rest |
| Focus | Lead with [feature]: it pays off without making users [chore] | A funded competitor copies it |

A segment is a trade, a size, and a count you could list, not "SMBs who need efficiency". "We should
probably avoid them" is not a rule.

Good looks like: a call on every competitor, and a segment you could prospect tomorrow.

## 7. What to write

- **One Rule per choice,** with its Kind and the sentence from section 6, saying when it applies and when
  not. `informed-by →` the competitors and people behind it; `derived-from →` the Product Type rule.
- **The Target rule also lists every competitor:** your call, what holds customers there, and the cost of
  leaving, or "not measured".
- **Nothing to write** when every segment is Strong or Impenetrable and none is ignored: revisit the type.

## 8. Worked example

Fictional.

```markdown
## BR-002 | We target cafés and gyms with 3 to 10 screens on 1 to 3 sites

- **Type:** Rule
- **Kind:** Target
- **Status:** Proposed
- **Confidence:** 2/5 (two owners in the segment; missing: what leaving SignStack costs)
- **Next Target:** Would move to 3/5 if a third owner in the segment names a recent costly update
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Easy
- **Review Trigger:** SignStack drops its minimum, or under 3 of 10 owners take a paid pilot; check on 2027-02-15

### Statement

Target owners who update 3 to 10 screens by hand. Below ten, SignStack bills for screens they do not have
(CFD-007). Does not apply to one screen, where a phone and a slide deck did the job (CFD-006). Two is
untested.

### Competitors

- **SignStack: compete.** Its minimum shuts this segment out. Cost of leaving: not measured.
- **MenuCast: avoid.** It only serves venues on its own point-of-sale system (CFD-008).
- **USB rounds, paid help, slides on a stick: compete.** Nothing to cancel; only habit (CFD-009, CFD-010).

### Options

- **3 to 10 screens (recommended).** Gives up one-screen shops and chains.
- **Any venue with a screen.** More prospects, but our one-screen owner calls today's way fine.

### Relationships

- `informed-by → CFD-004, CFD-005, CFD-006, CFD-007, CFD-008, CFD-009, CFD-010, CFD-012`
- `derived-from → BR-001`

## BR-003 | We avoid chains above 10 screens until 20 small venues have renewed

- **Type:** Rule
- **Kind:** Avoid
- **Status:** Accepted
- **Decided By:** Founder, 2026-12-15: "Small venues only. No chains. Not until twenty small ones renew."
- **Confidence:** 2/5 (public pages; missing: what holds chains to SignStack)
- **Next Target:** Would move to 3/5 if three chain operators say what leaving SignStack would cost them
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Easy
- **Review Trigger:** Twenty small venues renew; check on 2027-06-15

### Statement

Do not target chains above 10 screens until 20 small venues have renewed, because SignStack is priced for
them (CFD-007). Exception: a chain already leaving SignStack.

### Options

- **Avoid (recommended).** Gives up large deals now.
- **Take any chain that asks.** One could set our whole roadmap.

### Relationships

- `informed-by → CFD-007, CFD-011`
- `derived-from → BR-001`

## BR-004 | We enter through one price change on every screen, with no screen minimum

- **Type:** Rule
- **Kind:** Wedge
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012; missing: an owner who left SignStack)
- **Next Target:** Would move to 3/5 if three owners who tried SignStack blame the minimum
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Costly
- **Review Trigger:** SignStack drops its minimum; check on 2027-03-15

### Statement

Enter through one price change on every screen, for any venue in our target. It gets past SignStack,
whose ten-screen minimum does not fit this segment.

### Options

- **No minimum (recommended).** Gives up a floor under small bills.
- **A minimum of three.** Repeats what reviewers fault SignStack for.

### Relationships

- `informed-by → CFD-007, CFD-012`
- `derived-from → BR-001`
```
