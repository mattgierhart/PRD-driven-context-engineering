# Playbook: gate review

Decide, with the person, whether to make the next move. Weak ground is cheapest to fix before the
next verb builds on it. Numbers marked * are working numbers, uncalibrated.

## Contents

1. Read first
2. Questions to ask, in order
3. What a move is judged on
4. Read the verdict
5. What no script can see
6. When they want to go on anyway
7. Tripwires
8. What good looks like
9. What to write
10. Worked example

## 1. Read first

Run `verdict.py --to <verb>`. Open the first two items and the weakest point. "Ask about" lines are gaps,
not findings.

## 2. Questions to ask, in order

1. **The questions for the move they are about to make.** Skip what a record answers:

| Moving to | Ask |
|-----------|-----|
| Decide | "What exactly goes wrong?" · "How many hours a week?" · "Easier how, and by how much?" |
| Shape | "Who switches to us, and from what?" · "Why would they move?" |
| Build | "How do we make money?" · "Who is it for, and how do they get to the outcome?" · "How will we know it works?" · "What are you buying or reusing?" |
| Learn | "Which command undoes it?" · "What do we do when it breaks?" · "How will anyone find it?" · "Who reads the feedback in week one?" |
| Explore | "Did the last thing we passed ship, and did it hold up?" |

2. **"Who fixes the first item, and by when?"**
3. **"If you go on anyway, what risk are you accepting, and why?"** See section 6.

Never ask "would you pay?". Ask what they pay today.

<!-- MATT: the question you ask when everything is green and you still do not believe it -->

## 3. What a move is judged on (draft)

| Moving to | Starts from | Must exist |
|-----------|-------------|------------|
| **Decide** | Every claim, all evidence, every rule and decision, and any feature, metric or journey | A claim about a problem; a Landscape |
| **Shape** | Every rule and every claim | A Product Type rule and a Target rule; a Landscape |
| **Build** | Every feature, metric, journey, rule, and build, buy or reuse decision | A feature, a metric and a journey |
| **Learn** | Every epic in Testing or Complete, and the tests on its specs | An epic in Testing or Complete, with a passing test |
| **Explore** | Every feedback, reading, opportunity, lesson and metric | A feedback, reading, opportunity or lesson record |

- **Each move also needs what the earlier ones needed.** Missing is a BLOCK, except a Landscape: a WARN,
  for Decide and Shape.
- **What those records rest on comes in too**, with the evidence against it, and always the Product Type
  and Target rules. Retired records do not.
- **Errors elsewhere do not count.** Name each under "Left out", and first if it is about this choice.
- **No build, buy or reuse decision** is only a question. Some work needs none.
- **A Landscape needs** three direct rivals, two adjacent, one workaround, one do-nothing*, or a
  `Coverage Note` saying why there are no more. Rivals with only a name are padding.
- **Explore needs no check** until something has shipped.

Below these, ask why. Decide: three pains* (one record can hold several), one with a direct quote or
hard data. Build: one primary metric with three to five behind it*, three journeys*.

<!-- MATT: for each move, the one missing thing that always means "not yet" for you -->

## 4. Read the verdict

| Verdict | Say |
|---------|-----|
| **PASS**: no error, no warning | "Nothing found against it, so you decide", and any choice still waiting |
| **WARN**: warnings only | "Not yet." They fix it, or accept the named risk |
| **BLOCK**: an error, or something missing | "Stop." Fix the first item, check again. Going on anyway is section 6 |

- **Say the weakest point every time**, above all on a PASS.
- **Something missing?** The first gap on the path leads. Say how many moves away they are.
- **Many symptoms, one cause.** In one fictional example, one empty test file held back eight epics. If
  an item "rests on" another, start there.
- **Tests:** an epic with none passing is a BLOCK for Learn. Some not run, or "2 of 9", is a WARN.
- **"Not judged"** means no `- **Type:** X` line. Add it to the records this move needs, not to all.
- **The same blocker twice**, with no accepted risk on it: the fix is not working.
- **A readiness report** can only lower a verdict.

<!-- MATT: how you word a BLOCK so the team fixes the cause and does not argue -->

## 5. What no script can see

Read the records against the rows for this move.

| Named failure, by move | Sounds like | Ask for |
|---|---|---|
| **Decide.** Solution disguised as problem | "Users need a better calendar app" | "Users miss 20% of meetings because calendars do not sync" |
| Rare edge case | "One user complained" | "30% asked, 500 tickets a year" |
| No willingness to pay | "They want it but won't pay" | What they pay for something worse |
| **Shape.** Competitor blindness | "No one does this" | "X does it for enterprises; we target small business" |
| Feature parity trap | "All they have, and more" | The one job we take from them |
| Wrong product type | A clone called an innovation | Innovation needs patience, a clone needs speed. Which can we fund? |
| No moat | "First mover", "we'll out-execute them", "integrations" | What gets harder to copy with every customer |
| **Build.** Pricing without validation | "$50 a month" | Rivals' prices, and buyers who confirmed ours |
| Vanity KPI | Total signups | Activated users, which predicts retention |
| Demographic persona | "Sarah, 35, likes coffee" | "Sarah has to justify spend to her CFO every quarter" |
| Journeys don't match features | A step needs export; nothing exports | A feature behind every step |
| Vague risk, no risk mitigation | "Technical challenges might arise" | "Moving 10M records may mean 4 hours down", with a plan and an owner |
| Build everything | "Our own payment processor" | Why buying loses |
| No alternatives considered | "We'll use microservices" | The option turned down, and why |
| Epic too large | "Build the product" | "Sign-in", one week |
| **Learn.** No test coverage | "We'll test by hand" | Automated tests (over 80%* unit coverage), and critical paths covered |
| No traceability | Nobody knows what implements BR-045 | `@implements BR-045` |
| No rollback, theoretical runbook | "We'll roll forward", "just restart it" | The exact command, tried once |
| No monitoring | "Users will tell us" | An alert that fires first |
| No feedback loop | "Launch and hope" | Who reads tickets in week one |

## 6. When they want to go on anyway

The word stays, and they can still go. After an error, say what later work will rest on. If records are
missing there is nothing to go on with, so give the shortest path.

It is an accepted risk only if it is genuinely very unlikely, the fix costs more than it is worth today, a
date, number or event says when to look again, and a person decided it, in their own words, not by
accident. Otherwise it is a gap. It becomes a Rule, Kind Policy, in Decide. The script then lists it last
until that date: say "you accepted this on <date>" and move on.

<!-- MATT: may they go on after a BLOCK? And a risk you were glad you wrote down -->

## 7. Tripwires

- **Skipping blockers**, "minor stuff, go ahead": they may go on; the word stays.
- **Arranging a pass**, "add three quick rivals": name the real fix, or write down the risk.

## 8. What good looks like

- They can say whether to go on, why, and what comes first.
- If moves that passed here keep failing later, fix the check.

## 9. What to write

Nothing. Fixes go to their verbs.

## 10. Worked example

Fictional, on `examples/signage/after`. The founder asks: "Are we ready to pick who this is for?"

```
WARN: the move to Decide. Not yet.
Why: CFD-011, the landscape, has 2 of 3 direct rivals and 0 of 2 adjacent ones.
Fix first: record the missing rivals, or say why there are no more → Explore
Weakest point: 2/5 on CFD-001, CFD-011, CFD-012

For you to judge: an owner with one screen says updating is fine (CFD-006). Several screens only?
Nothing was changed.
```

Founder: "Go. I'd rather lose a week than wait." Check: "Could someone already serve them?" "Nobody
named one, in three interviews and eleven reviews. Look again mid-January."

```
## BR-NNN | We accept the risk that a rival we did not list already serves these venues

- **Type:** Rule
- **Kind:** Policy
- **Status:** Proposed
- **Confidence:** 2/5 (borrowed from CFD-011)
- **Next Target:** 3/5 once the missing rivals are recorded
- **Source:** Gate review with the founder, 2026-12-14
- **Reversibility:** Easy
- **Review Trigger:** 2027-01-15, or the first owner who names another rival

### Statement

We choose a target now, on a thin landscape. Nobody in three interviews and eleven reviews named another
rival, and a week of rework costs us less than waiting.

### Options

- **Go on now (the founder's choice).** Gives up seeing the whole field.
- **Finish the landscape first.** Gives up a week.

### Relationships

- `informed-by → CFD-011`
```

Their words, for `Decided By`: Founder, 2026-12-14: "Go. I'd rather lose a week than wait."

It stays a WARN until Explore fills the gap.
