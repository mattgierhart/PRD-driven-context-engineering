# Playbook: pivot

Choose between carrying on, changing one part of the plan, and stopping. Run it when a Kill Threshold was hit, when
the evidence under a rule has turned, or when they want to change direction. A pivot changes one part and keeps
what has held up: "one foot rooted in what we've learned so far" (Eric Ries).

Numbers marked † are uncalibrated working numbers with no source. Never quote one as a benchmark.

Contents: 1 read first, 2 questions, 3 which part is wrong, 4 look at the market again, 5 weigh it, 6 what to
write, 7 example.

## 1. Read first

Run `related` on the Reading, the claim it contradicts, and each rule that rests on that claim.

- **It broke, or hardly anyone tried it:** no verdict on the idea yet. Fix it or get it tried, and carry on with a
  new date (section 5).
- **The window is still open:** wait, unless the stop line can no longer be avoided.
- **No Reading, only a feeling, one loud customer or a new idea:** do not pivot on it. Say what the numbers do
  show, and hand Explore the question.
- **The Landscape is over 90 days† old:** section 4 is most of the work.
- **They moved this line before:** say how often, and what changed each time.

## 2. Questions, in order

1. **"What did we say we would do at this number?"** Read it back word for word.
2. **"Who did say yes? What do they share that the others lack?"**
3. **"What did the others do instead, and what do they pay for it?"** Not known? That is Explore's first job.
4. **"Which one belief is now wrong: who it is for, what hurts, what we built, the price, or how we reach them?"**
5. **"What held up? What do we keep?"**
6. **"How much time and money is left, and what would the cheapest test of each option take?"** Count the tries that
   buys. "The true measure of runway is how many pivots a startup has left" (Eric Ries).
7. **"What is changing outside that could make every option pointless?"**
8. **"What evidence would prove this new direction wrong?"** That is the next stop line.

The answers to 7 and 8 start the pre-mortem (front door, step 3).

<!-- MATT: how you tell a founder it is time, when they still believe in it -->

## 3. Find the part that is wrong

| What you saw | The part | The move | Rule to write |
|--------------|----------|----------|---------------|
| One kind of customer pays or keeps using it, the rest do not | Who | Go after that group alone | Target |
| Used a lot, nobody pays | The price | Change what we charge, or for what | Pricing |
| One feature is used, the rest is ignored | What we built | Make that feature the product | Product Type or Focus |
| They need more around it before it helps | What we built | Make it one part of something bigger | Product Type |
| They like us, but another problem hurts more | What hurts | Same people, that problem | Product Type, once Explore has the claim |
| Costly to reach, and few buy | How we reach them | Another channel, often a marketplace | Policy |
| A competitor now does it, or cut its price | The type | "Can become" in [product-type](product-type.md), section 5 | Product Type |
| A full push and nobody cares; or they try it once and leave | The idea | Stop, or a new problem | Policy |
| They go straight to a competitor | The idea | Stop, unless section 4 finds who it serves badly | Policy or Target |

Two rows fit? Take the one that explains most of the people, and change only that. Change two at once and you will
not know which one worked.

## 4. Look at the market again, for each option

Do not choose from memory. Search the web and answer these for every option, carrying on included. The answers go in
that option's line under `### Options`, each price with its page and date.

| Ask | Where to look |
|-----|---------------|
| Who serves these people now, by hand and doing nothing included? | "[job] for [group]", "[competitor] alternative", what people list as tried |
| What do they pay, and for what? | [pricing](pricing.md), section 3 |
| What holds them there, and what would leaving cost? | [targeting](targeting.md), sections 3 and 4 |
| Is there a marketplace where they already buy? | Its category page: how many tools, how many users, prices, the most repeated complaint, the platform's cut |
| What moved since our Landscape? | Changelogs, pricing pages, launches, shutdowns, platform rules |
| Where did the people who left or said no go? | Explore asks them: "What did you use the next time?" |
| What do we already hold, for and against? | `related "<the group>"` |

**Read it like this:**

- **People who pay a competitor and complain** are the strongest sign there is. An option where nobody pays anyone
  is the weakest: look for who tried it and closed.
- **A complaint that repeats about one competitor,** from people we can call, beats a bigger market we cannot.
- **People move when the push of today and the pull of the new outweigh worry and habit** (the four forces of the
  switch interview). Name which one stopped ours. Worry needs proof, habit the day the old way fails, weak
  pull a different product.
- **Nothing found is a finding.** Write "looked, found nothing" with the date, never a guess.

## 5. Weigh carrying on, changing, and stopping

- **Carry on** when it broke, too few tried it, or one named thing has changed since. Same number, new date. Their
  call, as often as they like, but say which time this is.
- **Change one part** when some people did say yes, or something held. Prefer the option that keeps the most, has
  proof on file, and can be tested soonest.
- **Stop** when a full push found nobody, when they go back to what they had, when it takes more from the main
  product than it brings, or when no option has proof and no money is left to get it. Stopping is a result:
  say what it taught.

Recommend one, and say what you would need to see to pick another. A habit helps: look at this on a fixed day, no
more than every few weeks and no less than every few months (Eric Ries).

## 6. What to write

- **One Rule of the kind in section 3,** `informed-by →` the Reading and the people who said yes, `supersedes →` the
  rule it replaces. Statement: what changes, what stays, and why. A Target needs its sentence from targeting,
  section 6; a price, its sums from pricing, section 5.
- **`### Competitors`:** who serves the new people, each price with its page and date. Hand Explore the records.
- **`### Built on <old ID>`:** every record on the old rule, with a call: still holds, redo, or drop (targeting,
  section 7).
- **Carry on, or stop:** Kind Policy, naming the Reading. For a stop, list the open epics and who must be told.
- **Review Trigger:** the new stop line, with its count and date, from question 8.
- **Leave the Reading as it is.** The line was hit, whatever you choose. `check` stops warning once a rule that names
  the Reading is accepted.
- **Hand over:** Explore the claim about the new people, Shape the new metric, and Build nothing new for them until both exist.

<!-- MATT: what you would never change in the same month as the target -->

## 7. Worked example

Fictional. Another ending: only two of ten owners paid (Learn's Reading CFD-019, Kill threshold hit). Nothing
broke. Both were gyms that already pay someone; every café said her own time is free.

```markdown
## BR-006 | We target gyms that already pay someone to update 3 to 10 screens

- **Type:** Rule
- **Kind:** Target
- **Status:** Proposed
- **Source:** Decide session, 2027-02-02
- **Reversibility:** Easy
- **Review Trigger:** Under 3 of 10 such gyms pay $80; check on 2027-03-15 (suggested)

### Statement

Target gyms that pay for a weekly visit, where $80 replaces a $100 bill (CFD-005). We stop calling cafés. The
product, the price and Chainboard's minimum stay as they are. Still missing: a claim about
these gyms, a third one that pays, and which booking tools already run gym screens.

### Competitors

- **Paid visits, $100 a month: compete.** Nothing to cancel (CFD-005).
- **Chainboard, $200: compete.** Same ten-screen minimum (CFD-007).
- **Gym booking tools with a screen add-on:** not looked up yet. For Explore.

### Options

- **Gyms that pay someone (recommended).** Both who paid are here. Today: a $100 visit. Keeps the most. Test: ten such
  gyms by March 15. Gives up cafés.
- **Cafés, at Tillboard's $35 a site.** Five said no, and none named the price: the round costs them no cash. Test: offer
  it to those five first.
- **Carry on to the end of March.** Nothing broke, so more weeks should show the same.
- **Stop.** Two owners we had never met paid real money.

### Built on BR-002

- **Still holds:** BR-005, FEA-001
- **Redo, written around a café:** CFD-013, CFD-014, KPI-001, KPI-002, PER-001, UJ-001, UJ-003

### Relationships

- `supersedes → BR-002`
- `informed-by → CFD-019, CFD-005, CFD-007`
- `derived-from → BR-001`
```
