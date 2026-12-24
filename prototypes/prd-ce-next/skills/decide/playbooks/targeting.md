# Playbook: targeting

Decide who the product is for, who it is not for yet, and the way in past what they use today. Run it
once a Landscape exists, best after a Product Type rule. It ends in at least one Target rule and one
Avoid rule, often with a Wedge.

## Contents

1. Read first
2. Questions to ask, in order
3. Rate the rival, segment by segment
4. Find the way in
5. Say who it is not for
6. Tripwires and what good looks like
7. What to write
8. Worked example

## 1. Read first

Run `related` on each Competitor record, workarounds and doing nothing included. Each one gets a
verdict here: compete, avoid, or wedge.

- **No Competitor record with a source:** stop and hand off to Explore. Never target on a guess about how
  the category usually works.
- **Nothing on how hard they are to leave:** you may still write the rule, at 2/5 or less, with the
  missing fact as its Next Target.
- **A contested claim:** read what contradicts it. It often marks the edge of the segment.

## 2. Questions to ask, in order

Start with the rival's weak spot, then the cost of leaving, then the way in. Who to turn away comes
late, because only then does the person see what focus buys.

1. **"Where is their moat weakest? Which segments do they ignore?"** Ask it per rival, starting with the
   one customers would compare us to first.
2. **"Why hasn't [rival] already built this?"** You want a reason they would refuse the segment. One they
   have not thought of yet is a head start, not a gap.
3. **"What would it cost this customer to leave, in hours and dollars?"** Add up contract, setup, data,
   retraining, and connections to other tools. Above $5K or 40 hours is a real barrier (a working
   number, uncalibrated).
4. **"What habit must they break to use ours?"** For spreadsheets, paper, and doing nothing, money and
   data cost nothing. Habit is the whole barrier.
5. **"Can they start with us beside the tool they have?"** Without a connection to it you ask for a
   replacement. With one you ask for an addition, which is far easier.
6. **"Who do we turn away, until when, and what is the exception?"**
7. **"What would a well-funded competitor do to block you?"** The answer is usually the Review Trigger.
8. **"What would make our target choose a competitor instead?"** The last test of the Target rule.

<!-- MATT: the question that gets an owner to name a segment they will turn away -->
<!-- MATT: your line for a real switching barrier when the customer is a café, not a company -->

## 3. Rate the rival, segment by segment

Never rate a company. Rate it in the segment you want: the same tool can take 80 to 200 hours to leave
for a mid-size firm and under 10 for a firm of fewer than ten people (an illustration, not data).

| Strength here | What you see | Verdict |
|---------------|--------------|---------|
| Impenetrable | "It would take years to switch" | Avoid |
| Strong | High satisfaction and low churn, despite complaints | Avoid, unless they ignore your segment |
| Moderate | Some churn (5 to 10%, period not stated), an export button | Wedge |
| Weak | Monthly plans, high churn, price shopping | Compete head on |
| Eroding | New alternatives gaining share | Compete hard; if a wedge is still the way in, say why |

Don't compete where the incumbent has an Impenetrable or Strong moat unless you target a segment they
explicitly ignore. For small software products, switching costs and trust matter most; network effects
and scale rarely apply.

## 4. Find the way in

A wedge exists when at least one of these is true:

- Their moat does not apply to this segment.
- One feature is cheap to switch to, so people can start there.
- You can run beside their tool.
- Price hurts more than switching does.

Lead with that one feature, never call yourself a replacement for the rival, and name the event that
lets you expand. Network effects do not protect the person working alone, so a use that pays off for one
person gets past them.

**Workarounds hold on by habit.** Listen for "What if the new thing breaks?", "I know Excel", and "Hard
to explain spending on software". They open the day the manual way fails: a lost item, a failed audit,
a wrong price. Compete head on, aim at that day, and give the first value in under 5 minutes.

<!-- MATT: the sign that a wedge is a dead end, when people love the entry feature and never expand -->

## 5. Say who it is not for

Every Target rule gets an Avoid rule that carries its own end. Leave one door open: people who come to
you already leaving the rival, or fed up with it, are paying the switching cost anyway.

| Kind | Say it like this | Reopen when |
|------|------------------|-------------|
| Target | Target [segment], where [rival]'s moat does not reach because [reason] | They go after it, or it is harder to switch than we thought |
| Avoid | Do not target [segment] until [condition], because [what holds them] | Their hold slips, or we meet the condition |
| Wedge | Enter through [feature or use], which gets past [barrier] | They close it, or users ask us to replace the rest |
| Focus | Lead with [feature]: it pays off without making users [chore] | Ask question 7 |

A hold is slipping when new entrants gain share, one complaint grows, every tool has the feature, prices
fall, or the technology shifts.

## 6. Tripwires and what good looks like

| Trap | Signal | Fix |
|------|--------|-----|
| Assumed moat | "They're big, must be defensible" | Name what holds customers, with a source |
| Overestimated opening | "Their moat is weak everywhere" | Find where, and for whom |
| Free switching | No hours or dollars on record | Put a number on both |
| Feature parity only | Nobody listed what the rival connects to | Count integrations, the moat people miss |
| A snapshot | Rated on today alone | Look for a slipping hold |
| Generic target | "SMBs who need efficiency" | A trade, a size, a count you could list |
| Not a rule | "We should probably avoid them" | Say who, until when, and the exception |

Good looks like: a verdict for every rival, a segment you could prospect tomorrow, and rules that say
when they do not apply.

## 7. What to write

- **One Rule per choice,** with its Kind and the sentence from section 5, saying when it applies and when
  not. `informed-by →` the rival and owners behind it; `derived-from →` the Product Type rule.
- **Hand-off to Explore:** each missing strength or switching cost. Do not write it as fact.
- **Nothing to write** when every segment is Strong or worse and none is ignored. Go back to the product
  type.

## 8. Worked example

CFD-006 contradicts the pain for a one-screen shop, so the target starts at three. Nobody has measured
SignStack's hold on chains, so the Avoid rule says so. The founder accepts that one on the spot.

```markdown
## BR-002 | We target cafés and gyms with 3 to 10 screens on 1 to 3 sites

- **Type:** Rule
- **Kind:** Target
- **Status:** Proposed
- **Confidence:** 2/5 (two owners in the segment; CFD-006 only marks its edge)
- **Next Target:** Would move to 3/5 if a third owner in the segment names a recent costly update
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Easy (nothing is built yet)
- **Review Trigger:** SignStack drops its minimum, or the paid pilots miss; check on 2027-02-15

### Statement

Target owners who update 3 to 10 screens by hand. SignStack's cheapest plan starts at ten screens, so it
does not reach them. Does not apply to one or two screens, where a phone and a slide deck do the job.

### Options

- **3 to 10 screens (recommended).** Gives up one-screen shops and chains.
- **Any venue with a screen.** More prospects, but one-screen owners call today's way fine.

### Relationships

- `informed-by → CFD-004, CFD-005, CFD-006, CFD-012`
- `derived-from → BR-001`

## BR-003 | We avoid chains above 10 screens until 20 small venues have renewed

- **Type:** Rule
- **Kind:** Avoid
- **Status:** Accepted
- **Decided By:** Founder, 2026-12-15: "Small venues only. No chains."
- **Confidence:** 2/5 (public pages only; SignStack's hold on chains is not measured)
- **Next Target:** Would move to 3/5 if three chain operators say what leaving SignStack would cost them
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Easy (we can say yes later)
- **Review Trigger:** Twenty small venues renew; check on 2027-06-15

### Options

- **Avoid (recommended).** Gives up large deals now. Exception: a chain already leaving SignStack.
- **Take any chain that asks.** One could set the roadmap for everyone else.

### Relationships

- `informed-by → CFD-007, CFD-011`

## BR-004 | We never require a screen minimum

- **Type:** Rule
- **Kind:** Wedge
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012; no owner who left SignStack yet)
- **Next Target:** Would move to 3/5 if three owners who tried SignStack blame the minimum
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Costly (going back breaks a promise)
- **Review Trigger:** SignStack drops its minimum; check on 2027-03-15

### Statement

Enter through one price change on every screen, for any number of screens. It gets past SignStack because
its ten-screen minimum does not fit this segment.

### Options

- **No minimum (recommended).** Gives up a floor under small bills.
- **A minimum of three.** Fits the target, but repeats what reviewers fault SignStack for.

### Relationships

- `informed-by → CFD-007, CFD-012`
```
