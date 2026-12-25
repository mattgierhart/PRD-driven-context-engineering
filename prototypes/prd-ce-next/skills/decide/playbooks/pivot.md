# Playbook: pivot

Choose between carrying on, changing one part of the plan, and stopping. Run it when a Kill Threshold was hit, the
evidence under a rule has turned, or they want to change direction. A pivot changes one part and keeps what has held
up.

Numbers marked † are uncalibrated working numbers with no source. Never quote one as a benchmark.

Contents: 1 read first, 2 questions, 3 the wrong part, 4 the market, 5 weigh it, 6 write, 7 example.

## 1. Read first

Run `related` on the Reading, the claim it contradicts, and each rule that rests on that claim.

- **It broke, or hardly anyone tried it:** no verdict on the idea yet. Fix it or get it tried, and carry on with a
  new date.
- **The window is still open:** wait, unless the stop line can no longer be avoided.
- **A number, but no Reading:** Learn writes it first.
- **Only a feeling, one loud customer or a new idea:** do not pivot on it, and write no rule. Say what the numbers
  show; hand Explore the question. Interviews that turned, or a competitor's move on file, do count.
- **The Landscape is over 90 days† old:** section 4 matters most.

## 2. Questions, in order

1. **"What did we say we would do at this number?"** Read it back word for word.
2. **"Who did say yes? What do they share that the others lack?"**
3. **"What did the others do instead, and what do they pay for it?"**
4. **"Which one belief is now wrong: who it is for, what hurts, what we built, the price, what we say, or how we
   reach them?"**
5. **"What held up? What do we keep?"**
6. **"How much time and money is left, and what would the cheapest test of each option take?"** Count the tries that
   buys, less what a clean stop costs.
7. **"What is changing outside that could make every option pointless?"**
8. **"What evidence would prove this new direction wrong?"** That is the next stop line.

The answers to 7 and 8 start the pre-mortem (front door, step 3).

<!-- MATT: how you tell a founder it is time, when they still believe in it -->

## 3. Find the part that is wrong

| What you saw | The part | The move | Rule to write |
|--------------|----------|----------|---------------|
| One kind of customer pays or keeps using it, the rest do not | Who | Go after that group alone | Target |
| Used a lot, hardly anyone pays | The price | Change what we charge, or for what | Pricing |
| Many sign up, few ever start | What we say, or a broken start | Mend the start, then the words | Policy; Shape redoes the Value |
| One feature is used, the rest is ignored | What we built | Make that feature the product | Product Type or Focus |
| They need more around it before it helps | What we built | Make it one part of something bigger | Product Type |
| They like us, but another problem hurts more | What hurts | Same people, that problem | Product Type, once Explore has the claim |
| Costly to reach, and few buy | How we reach them | Another channel | Policy |
| A competitor now does it too | The type | "Can become" in [product-type](product-type.md), section 5 | Product Type |
| A full push and nobody cares, or they try it once | The idea | Stop, or a new problem | Policy |
| They go straight to a competitor | The idea | Stop, unless section 4 finds who it serves badly | Policy or Target |

Two rows fit? What people said and did (they named the price) beats a trait that a few payers share. If one move
answers both, take it. Change only that: with two changes, you will not know which one worked.

## 4. Look at the market again, for each option

Search the web and answer these for the two likeliest options; one line will do for the
rest. Say what each answer changes in that option's line under `### Options`. The prices go under `### Competitors`.

| Ask | Where to look |
|-----|---------------|
| Who serves these people now, by hand and doing nothing included? | "[job] for [group]", "[competitor] alternative", what people list as tried |
| What do they pay, and for what? | [pricing](pricing.md), section 3 |
| What holds them there, and what would leaving cost? | [targeting](targeting.md), sections 3 and 4 |
| Is there a marketplace where they already buy? | Its category page: tools, users, prices, the most repeated complaint, the platform's cut |
| What moved since our Landscape? | Changelogs, pricing pages, launches, shutdowns, platform rules |
| Where did the people who left or said no go? | Explore asks them: "What did you use the next time?" |
| What do we already hold, for and against? | `related "<the group>"` |

**Read it like this:**

- **People who pay a competitor and complain** are the strongest sign there is. An option where nobody pays or works
  around it is the weakest: look for who tried it and closed.
- **A complaint that repeats about one competitor,** from people we can call, beats a bigger market we cannot.
- **People switch when what annoys them today and what draws them to the new outweigh worry and habit** (the
  four forces). Name what stopped ours. For worry, show proof. For habit, wait for the day the old way
  fails. If nothing annoys or draws them, it is the wrong product.
- **Nothing found is a finding.** Write "looked, found none" with the date, never a guess.

## 5. Weigh carrying on, changing, and stopping

- **Carry on** when it broke, too few tried it, or one named thing has changed since. Same number, new date. Their
  call, but say which time this is.
- **Change one part** when some people did say yes, or something held. Prefer the option that keeps the most, has
  proof on file, and can be tested soonest. If they passed it over before, say so. A new price? Say what those who
  already pay would pay now.
- **Stop** when a full push found nobody, when they go back to what they had, when it takes more from the main
  product than it brings, or when no option has proof or money to get it. Stop while there is still
  money to do it well: give notice, hand people their data, pay what is owed. Say what it taught.

Recommend one. Then set a fixed day to ask again, every few weeks
to every few months (Eric Ries).

## 6. What to write

- **One Rule of the kind in section 3,** `informed-by →` the Reading and the people who said yes, `supersedes →` the
  rule it replaces. Statement: what changes, what stays, and why. A Target needs its sentence from targeting,
  section 6; a price, its sums from pricing, section 5.
- **`### Competitors`:** who serves the new people, each price with its page and date. Hand Explore the records.
- **`### Built on <old ID>`:** every record on the old rule, with a call: still holds, redo, or drop (targeting,
  section 7).
- **Carry on:** Kind Policy, naming the Reading. Move the metric's Window and Kill Threshold date too.
- **Stop:** Kind Policy, naming the Reading. Link `constrains →` each open epic, or Build carries on. List them, and who
  must be told.
- **Review Trigger:** the new stop line, with its count and date, from question 8. Ask each no why: a missed
  count alone cannot say what is wrong.
- **Leave the Reading as it is.** The line was hit, whatever you choose. `check` stops warning about it once a rule
  that names it is accepted. Other rules on the same claim warn until they are signed again.
- **When you ask,** the script's number covers the linked records. Say how many have paid beside it.
- **Hand over:** the claim about the new people to Explore, the new metric to Shape. Build waits for both.

## 7. Worked example

Fictional. Another ending: two of ten owners paid (Learn's Reading CFD-019, Kill threshold hit). Nothing
broke. Both were gyms that already pay someone; each café owner said her own time is free.

```markdown
## BR-006 | We target gyms that already pay someone to update 3 to 10 screens

- **Type:** Rule
- **Kind:** Target
- **Status:** Proposed
- **Source:** Decide session, 2027-02-02
- **Reversibility:** Easy
- **Review Trigger:** Under 3 of 10 such gyms pay $80; check on 2027-03-15 (suggested)

### Statement

Target gyms that pay for a weekly visit, where $80 replaces a $100 bill (CFD-005). Two of five gyms paid, and none of
five cafés. We stop calling cafés. The product and the price stay. Still missing: a claim about these gyms, and a
third one that pays.

### Competitors

- **Paid visits, $100 a month: compete.** Nothing to cancel (CFD-005).
- **Chainboard, $200 a month: compete.** Same minimum, read again 2027-02-02 (CFD-007).
- **Gym booking tools that also run screens:** looked at three on 2027-02-02, found none.

### Options

- **Gyms that pay someone (recommended).** Both who paid are here, and pay $100 a month for visits. Keeps the most.
  Test: ten such gyms by March 15, and why each no. Gives up cafés.
- **Cafés, at Tillboard's $35 a month per site.** Five said no, and none named the price: doing it by hand costs them no
  cash. Test: offer it to those five.
- **Carry on to the end of March.** Nothing broke: expect the same.
- **Stop.** Two owners paid real money.

### Built on BR-002

- **Still holds:** BR-001, BR-003, BR-005, FEA-001
- **Redo, written around a café:** CFD-013, CFD-014, KPI-001, KPI-002, PER-001, UJ-001, UJ-003

### Relationships

- `supersedes → BR-002`
- `informed-by → CFD-019, CFD-005, CFD-007`
- `derived-from → BR-001`
```
