# Playbook: build, buy, or reuse

For each capability a feature needs, settle whether to reuse it, buy it, connect to it, or build it. Run
it when a feature raises a technology question, before anyone plans the build. It ends in one Decision for
each capability that matters, and many need none.

Numbers marked † are uncalibrated working numbers: earlier PRD-CE skills used them and gave no source.
Never quote one as a benchmark.

## Contents

1. Read first
2. Questions, in order
3. Sort each capability
4. Cost, compliance, and the way out
5. Score only a real contest
6. Tripwires
7. What to write
8. Worked example

## 1. Read first

Discover before you evaluate: the most expensive mistake is re-evaluating technology that already works.
Run `related` on the features in scope, and read every Decision and accepted Rule, accepted risks included.

- **No features yet** ("should we make our own player?"): still answer. Say what the Product Type and Target
  rules already settle, ask questions 1, 4 and 5, recommend, and write a Decision `informed-by →` that rule.
  Say what waits for features. No rule either: answer from the evidence, and settle the product type before
  writing the Decision.
- **Record a choice** when it moves cost by more than 20%†, touches security, breaks an accepted rule, is
  hard to undo, or reuses something a feature leans on. Leave the rest to whoever builds.

<!-- MATT: which technical choices you leave out of the record on purpose -->

## 2. Questions, in order

Start with what is already settled, so nobody compares options for something you have.

1. **"I found these decisions: [list]. Are these still current? Any changes since?"** With none on record:
   "What do we already run, own, or pay for that touches this?" Then: "Who operates it? Same team or different?"
2. **"What are we not free to choose?"** Ask before naming any option: a vendor we must use, a regulated
   industry (healthcare, finance, government), what the team can operate, a budget ceiling.
3. **"What technical capability does this feature require?"** Ask it per feature. Do not walk a checklist of
   layers.
4. **"Do we already run this? Does every product need it? Is it why users choose us?"** Per capability. The
   first yes sorts it: reuse, buy, build.
5. **Heading for Build: "What have you never built before? What could take 10x longer than you expect?"**
6. **Heading for Buy: "What happens if they raise the price 10x? What's your fallback if they are down?"**
   The answers give Reversibility and the Review Trigger.
7. **Still undecided: "What must we learn, how will we measure it, and by when do we take the default?"**

<!-- MATT: what you ask an engineer who wants to build something everyone else buys -->

## 3. Sort each capability

**Reuse, then a vendor you are committed to, then two or three others, then build custom.** Default to
Buy for everything that isn't a core differentiator.

| What you hear | Points to |
|---------------|-----------|
| "We already run this for…" · "The team already operates and understands this" · "Switching would cost more than keeping" | Reuse |
| "Every product needs this" · "Multiple proven solutions exist" · "We'd just be recreating what vendors already built" | Buy |
| Users expect the connection, or the data lives elsewhere | Integrate |
| "This is why users choose us over competitors" · "No existing solution fits our specific need" · "We need to change this weekly based on learning" | Build |

| Situation | Kind, and what the record adds |
|-----------|--------------------------------|
| What we have covers it | Reuse: where it comes from, its state today, shared or separate, added cost |
| It covers 80%† | Reuse, and name what you will add. Never swap it for something marginally better |
| It is wrong for this: other scale, compliance, or speed | Buy, Integrate, or Build: what it replaces and why, `supersedes →` the old record |
| Nothing exists | Try Buy, then Build |
| Several good options, a big commitment, no proof | Leave it Proposed. Kind names the default, Next Target the test, Review Trigger the deadline |

**Before accepting a reuse,** see it work for this use, and ask its owner whether it is still maintained.

**Undecided is a test with an end,** never "we'll figure it out". For example: "default to the database
we run, unless search takes over 200 ms at 10 million items; decide by 2027-02-01".

## 4. Cost, compliance, and the way out

- **Compliance is pass or fail,** checked before cost or fit. No score buys it back.
- **Write two costs: now, and at 10x.** Choose on today's. The 10x number tells you which choice will be
  hard to undo, and counts only when you score (section 5). "TBD" is not a cost. No price on record? Write
  that, never a guess.
- **Buy speed first.** In a first version, $200 to $300† a month that is good to build on often beats $50†
  a month that needs constant upkeep. Judge it against your burn rate, not the cheapest. Cut costs after
  people clearly want it.
- **Say how you would leave.** Data you can take with you: Easy. Moderate switching cost: Costly.
  Effectively locked in: One-way.
- **A Buy may be temporary.** Say so, and set the trigger at the usage that would make you look again.

## 5. Score only a real contest

Use this when two or more options are still standing. Score each 1 to 5, multiply by the weight, and add.

| Criterion | Weight† | 5 | 3 | 1 |
|-----------|--------|---|---|---|
| Fit | 25% | No gaps | Some limits | Poor |
| Cost at scale | 20% | Negligible | Moderate | Prohibitive |
| Effort to connect | 20% | Under a day (4: 1 to 3 days) | A week (2: 2 weeks or more) | A major project |
| Lock-in | 15% | Easy to leave | Moderate cost | Locked in |
| Maturity | 10% | Battle-tested | Stable | Immature |
| Support | 10% | Excellent | Adequate | None |

## 6. Tripwires

| Trap | Signal | Fix |
|------|--------|-----|
| Starting from zero | "Pick a framework" when one is running | Ask question 1 again |
| Resume-driven choice | "Let's use [new thing]" | Boring technology for anything that isn't why users choose us |
| Build everything | No Buy or Integrate on record | "Is this really a differentiator?" |
| Buy everything | No Build on record | Something must be ours, or there is nothing to choose us for |
| Cost blindness | A Buy with no price | Today's price and the 10x price |
| Built for a crowd | "We need it to scale" | Design for 10x today, not 1000x |

Good looks like: every decision names the feature it serves, at least two alternatives with why not, and a
Build you can defend as the reason users choose you.

## 7. What to write

- **One Decision per capability.** `constrains →` the features it serves; `informed-by →` the evidence or
  rule behind it. Options carry the alternatives and both costs. A vendor's price gets its page and the
  date you read it.
- **What we already run** goes in `Source` and Options with the file or invoice named. It lends no
  confidence (protocol, section 5).
- **Hand-off to Build:** the test or spike a Next Target names.
- **Nothing to write** when nothing in section 1 calls for a record.

## 8. Worked example

Fictional.

```markdown
## TECH-001 | The owner's own streaming stick is the player

- **Type:** Decision
- **Kind:** Reuse
- **Status:** Proposed
- **Confidence:** 1/5 (one owner; CFD-009 retells CFD-006)
- **Next Target:** Would move to 2/5 if sticks of two makes keep the last screen up through a day offline
- **Source:** Decide session, 2026-12-18
- **Reversibility:** Easy
- **Review Trigger:** A stick goes blank or stale offline in a venue; check on 2027-01-31

### Options

- **Reuse the stick (recommended).** It runs a boutique's screen today; one per screen, never
  shared. We add our player app. No hardware cost to us, now or at 10x. Gives up control of the hardware.
- **Sell a signage player.** One known device, but stock and shipping before the first sale.
- **Do nothing.** The USB round stays.

### Relationships

- `informed-by → CFD-006, CFD-009`
- `constrains → FEA-001, FEA-003, FEA-005`

## TECH-002 | We buy sign-in and hosting

- **Type:** Decision
- **Kind:** Buy
- **Status:** Proposed
- **Confidence:** 1/5 (follows from BR-001; no evidence of its own)
- **Next Target:** Would move to 2/5 if two pilot owners sign in and publish without help
- **Source:** Decide session, 2026-12-18; vendor price page read the same day (fictional)
- **Reversibility:** Costly (every owner signs in again)
- **Review Trigger:** The bill passes $250 a month; check on 2027-06-18

### Options

- **Buy (recommended).** $25 a month for ten venues, $250 for a hundred. Gives up control of outages.
- **Build.** Weeks on something no owner chooses us for.
- **Reuse.** Nothing we run signs people in.

### Relationships

- `informed-by → BR-001`
- `constrains → FEA-001, FEA-005`

## TECH-003 | We build the step that puts one change on every screen

- **Type:** Decision
- **Kind:** Build
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012)
- **Next Target:** Would move to 3/5 if five owners with 3+ screens describe the same need (CFD-012)
- **Source:** Decide session, 2026-12-18
- **Reversibility:** Costly
- **Review Trigger:** A tool we could buy does this with no screen minimum; check on 2027-03-15

### Options

- **Build (recommended).** It is why owners would choose us. The founder's guess for what takes 10x
  longer: slow venue wifi.
- **Buy.** Slides reach one screen at a time (CFD-009); SignStack needs ten (CFD-007).
- **Reuse.** Nothing we run does this.

### Relationships

- `informed-by → CFD-012`
- `constrains → FEA-001`
```
