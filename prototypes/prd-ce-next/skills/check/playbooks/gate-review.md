# Playbook: gate review

Decide, with the person, whether to make the next move. Weak ground is cheaper to fix now than after
the next verb has built on it. The review ends in one verdict and one thing to fix first.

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

Run `verdict.py --to <verb>`, then `related <ID>` on the first two items and the weakest point. Lines
that begin "Ask about" are gaps, not findings. Before Learn, ask first about any test with no passing
Result: it does not change the verdict.

## 2. Questions to ask, in order

1. **"Which move are you about to make?"**
2. **The questions for that move**, one or two at a time:

| Moving to | Ask |
|-----------|-----|
| Decide | "What exactly goes wrong?" · "How many hours a week?" · "Easier how, and by how much?" |
| Shape | "Who switches to us, and from what?" · "Why would they move?" |
| Build | "How do we make money?" · "Who is it for, and how do they get to the outcome?" · "How will we know it works?" · "Why not buy it?" |
| Learn | "Which command undoes it?" · "What do we do when it breaks?" · "How will anyone find it?" · "Who reads the feedback in week one?" |
| Explore | "Did the last thing we passed ship, and did it hold up?" |

3. **"Who fixes the first item, and by when?"** A typical WARN takes under a week.
4. **"If you go on anyway, what risk are you accepting, and why?"** See section 6.

Never ask "would you pay?". Ask what they pay today.

<!-- MATT: the question you ask when everything is green and you still do not believe it -->

## 3. What a move is judged on (draft)

| Moving to | Starts from | Must exist, or it is a BLOCK |
|-----------|-------------|------------------------------|
| **Decide** | Every claim and all evidence, plus features, metrics and journeys once they exist | A claim about a problem or a market |
| **Shape** | Every rule and every claim | A Product Type rule and a Target rule |
| **Build** | Every feature, metric, journey and decision | A feature, a metric, a journey, and a build, buy or reuse decision |
| **Learn** | Every epic in Testing or Complete, and the tests on its specs | An epic in Testing or Complete, and a test on its specs |
| **Explore** | Every feedback, reading, opportunity, lesson and metric | A feedback, reading, opportunity or lesson record |

Everything those records rest on comes in too, however many links away, and so does evidence against
them. Rejected and superseded records stay out. Findings elsewhere are only counted, unless text could
not be read: it may hide a record. A first round of Explore needs no check.

These floors say what must exist, not how many: counts invite padding. Below v1's counts (working
numbers, uncalibrated), ask why, but do not call it a finding:

- To Decide: three pains, one of them backed by tier 1 or 2 evidence.
- To Build: one primary metric with three to five behind it, three journeys, five risks.

<!-- MATT: for each move, the one missing thing that always means "not yet" for you -->

## 4. Read the verdict

| Verdict | When | Say |
|---------|------|-----|
| **PASS** | No error and no warning in scope | "The checks found nothing against it." They decide. |
| **WARN** | Warnings only | "Not yet." They fix it, or accept the named risk. |
| **BLOCK** | Any error, or nothing to judge | "Stop." Fix the first item and check again. |

- **Say the weakest point every time**, above all on a PASS. An honest 2/5 is no warning, but nobody
  should learn later that it was 2/5.
- **Many symptoms, one cause.** In one v1 example, eight troubled epics came down to one empty test
  file. When an item "rests on" another, fix that one first.
- **The same blocker twice in a row** means the fix is not working. Look at it together.
- **The old readiness report** (`status/readiness.json`) can only lower a verdict: a current one under
  its floor of 70 adds a warning. It misreads parts of this format, so use it only to find causes. A
  fresh one is the person's to run: `readiness.py run` deletes the old report first, and leaves none
  if PyYAML is missing.

<!-- MATT: how you word a BLOCK so the team fixes the cause and does not argue with the verdict -->

## 5. What no script can see

The script cannot tell a problem from a solution in disguise. Read the records in scope against the
rows for this move. What you notice is a question.

| To | Named failure | Sounds like | Ask for |
|----|---------------|-------------|---------|
| Decide | Solution disguised as problem | "Users need a better calendar app" | "Users miss 20% of meetings because calendars do not sync" |
| | Rare edge case | "One user complained" | "30% asked, 500 tickets a year" |
| | No willingness to pay | "They want it but won't pay" | What they pay for something worse |
| Shape | Competitor blindness | "No one does this" | "X does it for enterprises" |
| | Feature parity trap | "All they have, and more" | The one job we take from them |
| | Wrong product type | A fast follow called an innovation | Innovation needs patience, a clone needs speed. Which can we fund? |
| | No moat | "First mover", "we'll out-execute them", "integrations" | What gets harder to copy with every customer |
| Build | Pricing without validation | "$50 a month" | Rivals' prices, and buyers who confirmed ours |
| | Vanity KPI | Total signups | Activated users, which predicts retention |
| | Demographic persona | "Sarah, 35, likes coffee" | "Sarah has to justify spend to her CFO every quarter" |
| | Journeys don't match features | A step needs export; nothing exports | A feature behind every step |
| | Vague risk, no risk mitigation | "Technical challenges might arise" | "Moving 10M records may mean 4 hours down", with a plan and an owner |
| | Build everything | "Our own payment processor" | Why buying loses |
| | No alternatives considered | "We'll use microservices" | The option turned down, and why |
| | Epic too large | "Build the product" | "Sign-in", one week |
| Learn | No test coverage | "We'll test by hand" | Automated tests on critical paths (v1: over 80%) |
| | No traceability | Nobody knows what implements BR-045 | `@implements BR-045` |
| | No rollback, theoretical runbook | "We'll roll forward", "just restart it" | The exact command, tried once |
| | No monitoring | "Users will tell us" | An alert that fires first |
| | No feedback loop | "Launch and hope" | Who reads tickets in week one |

Also listen for **every feature at top priority** (one v1 example had 25; the fix was to name five).

## 6. When they want to go on anyway

The verdict does not change, and you cannot waive it. The person can still go, on a WARN or, more
rarely, a BLOCK. Ask for the risk and the reason in their own words, agree a date to look again, and
hand Decide the text as a Rule, Kind Policy. If this keeps happening, fix the check or the plan.

<!-- MATT: an accepted risk you were glad you wrote down, and what you reviewed it against -->

## 7. Tripwires

| Trap | Sounds like | Fix |
|------|-------------|-----|
| Ignoring the verdict | "Feels ready, pass it" | Repeat what the script printed |
| Skipping blockers | "Minor stuff, go ahead" | They may go on; the word stays |
| PASS as authority | "It's green, so we're building" | Ask who decides |

## 8. What good looks like

- The person can say, from three lines, what to fix first.
- What passes here ships and works. If it does not, the check needs fixing too.

## 9. What to write

Nothing. Text to paste goes to the person; each fix goes to its verb.

## 10. Worked example

Fictional, on `examples/signage/after`. The owner asks: "Are we ready to pick who this is for?"

```
WARN: the move to Decide
Fix first: CFD-011, the landscape, has 2 of 3 direct rivals and 0 of 2 adjacent ones → Explore
Weakest point: 2/5 on CFD-001, CFD-011, CFD-012

For you to judge: an owner with one screen says updating is fine (CFD-006). Is this only for venues
with several screens?
```

The owner says: "Go. I'd rather lose a week than wait." The words for Decide:

```
## BR-NNN | We accept the risk of choosing a target on a thin landscape

- **Type:** Rule
- **Kind:** Policy
- **Status:** Proposed
- **Confidence:** 2/5 (borrowed from CFD-011)
- **Next Target:** Would move to 3/5 once the missing rivals are recorded
- **Source:** Gate review with the owner, 2026-12-14
- **Reversibility:** Easy
- **Review Trigger:** 2027-01-15, or the first owner who names a rival we did not list

### Statement

We accept that an unlisted rival may already serve these venues. A week of rework costs us less than
waiting.

### Options

- Go on now (chosen)
- Finish the landscape first

### Relationships

- `informed-by → CFD-011`
```

The verdict stays WARN until Explore fills the gap.
