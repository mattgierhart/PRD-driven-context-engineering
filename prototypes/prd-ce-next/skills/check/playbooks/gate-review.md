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

Open the first two items of `verdict.py --to <verb>`, and the weakest point. "Ask about" is not a finding.

## 2. Questions to ask, in order

1. **The questions for the move they are about to make.** Skip what a record answers:

| Moving to | Ask |
|-----------|-----|
| Decide | "What exactly goes wrong?" · "How many hours a week?" · "Easier how, and by how much?" |
| Shape | "Who switches to us, and from what?" · "Why would they move?" |
| Build | "How do we make money?" · "Who is it for, and how do they get to the outcome?" · "How will we know it works?" · "What are you buying or reusing?" |
| Learn | "Which command undoes it?" · "What do we do when it breaks?" · "How will anyone find it?" · "Who reads the feedback in week one?" · "Who could be hurt if it is wrong, and how would they know?" |
| Explore | "Did the last thing we passed ship, and did it hold up?" |

2. **"Who fixes the first item, and by when?"**
3. **"If you go on anyway, what risk are you accepting, and why?"** See section 6.

Never ask "would you pay?". Ask what they pay today.

<!-- MATT: the question you ask when everything is green and you still do not believe it -->

## 3. What a move is judged on (draft)

| Moving to | Starts from | Must exist |
|-----------|-------------|------------|
| **Decide** | Every claim, all evidence, every rule and decision, and any feature, metric or journey | A claim about a problem; a Landscape |
| **Shape** | Every rule and every claim | A Product Type rule and a Target rule |
| **Build** | Every feature, metric, journey, rule, and build, buy or reuse decision | A feature, a metric and a journey |
| **Learn** | Every epic in Testing or Complete, and the tests on its specs | An epic in Testing or Complete, with a passing test |
| **Explore** | Every feedback, reading, opportunity, lesson and metric | Once an epic is Complete: a feedback, reading, opportunity or lesson record |

- **Each move also needs what the earlier ones needed.** A missing record is a BLOCK, a Landscape too. A
  thin one is a WARN, or a note when its Coverage Note says why.
- **A product that was live first** may start in the middle, with a `Starts At` line in `PRD.md`. What belongs
  before that verb becomes one question. This move's own needs still block, and what is on file is judged.
  The script prints the line; the next verb writes it, in their words.
- **What those records rest on comes in too**, with the evidence against it, and the Product Type and Target
  rules.
- **What the move is there to settle is a question, not a finding.** On the way to Decide: a Kill Threshold
  that was hit, the claim it contradicts, a choice whose evidence turned. On the way to Explore: a contested
  claim (to Shape, if Shape wrote it). In every other move they count.
- **A demo they closed untested** (`Untested` in the epic) is a WARN, by spec, until a test passes. Never for
  money, safety, personal data or a login. No script can tell, so ask.
- **A user's fault no test shows** counts on the way to Build and to Learn.
- **Errors elsewhere do not count.** Name each under "Left out". If one is about this choice, say it first.

**Other counts are questions.** Ask why when there are fewer. Decide: three pains* (one record can hold
several), one with a direct quote or hard data. Build: one primary metric with three to five behind it*, and
three journeys*.

<!-- MATT: besides a Landscape, the one missing thing that always means "not yet" for you -->

## 4. Read the verdict

- **PASS:** say the weakest point, and what still waits for their yes.
- **BLOCK:** fix the first item, then check again.
- **Something missing?** The first gap on the path comes first. Say how many moves away they are.
- **Many symptoms, one cause.** If an item "rests on" another, start with the other. A new target flags
  every record written for the old one. Reread each: linking the new rule and stopping there gives a PASS for
  the wrong customer.
- **A Kill Threshold was hit:** say so first, in the record's words.
- **The same blocker twice**, with no accepted risk on it: the fix is not working.

<!-- MATT: how you word a BLOCK so the team fixes the cause and does not argue -->

## 5. What no script can see

Read the records against the rows for this move.

| Named failure, by move | Sounds like | Ask for |
|---|---|---|
| **Decide.** Solution disguised as problem | "Users need a better calendar app" | "Users miss 20% of meetings: calendars do not sync" |
| Rare edge case | "One user complained" | "30% asked, 500 tickets a year" |
| No willingness to pay | "They want it but won't pay" | What they pay for something worse |
| **Shape.** Competitor blindness | "No one does this" | "X serves enterprises; we target small business" |
| Feature parity trap | "All they have, and more" | The one job we take from them |
| Wrong product type | A clone called an innovation | Patience or speed: which can we fund? |
| No moat | "First mover", "we'll out-execute them", "integrations" | What gets harder to copy with every customer |
| **Build.** Pricing without validation | "$50 a month" | Rivals' prices, and buyers who confirmed ours |
| Vanity KPI | Total signups | Activated users, which predicts retention |
| Demographic persona | "Sarah, 35, likes coffee" | "Sarah has to justify spend to her CFO every quarter" |
| Journeys don't match features | A step needs export; nothing exports | A feature behind every step |
| Vague risk, no risk mitigation | "Technical challenges might arise" | "Moving 10M records may mean 4 hours down", a plan, an owner |
| Build everything | "Our own payment processor" | Why buying loses |
| No alternatives considered | "We'll use microservices" | The option turned down, and why |
| Epic too large | "Build the product" | "Sign-in", one week |
| **Learn.** No test coverage | "We'll test by hand" | Automated tests (over 80%* unit coverage), critical paths too |
| No traceability | Nobody knows what implements BR-045 | `@implements BR-045` |
| No rollback, theoretical runbook | "We'll roll forward", "just restart it" | The exact command, tried once |
| No monitoring | "Users will tell us" | An alert that fires first |
| No feedback loop | "Launch and hope" | Who reads tickets in week one |

## 6. When they want to go on anyway

They can, and the verdict does not change. After an error, say what later work will
rest on.

It is an accepted risk only if it is very unlikely, the fix costs more than it is worth today, a date, number
or event says when to look again, and a person chose it on purpose, in their own words. Otherwise it is a
gap. Ask for any part they did not say, and name what you filled in. Decide writes it as a Rule, Kind Policy. The script then lists it last until that date: say "you
accepted this on <date>" and move on.

<!-- MATT: a risk you were glad you wrote down -->

## 7. Tripwires

- **Arranging a pass**, "add three quick rivals": name the real fix, or the risk.

## 8. What good looks like

- They can say whether to go on, and why.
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
Waiting for your yes or no: 9 of 12.
Nothing was changed.
```

Founder: "Go. I'd rather lose a week than wait. Another rival is very unlikely: nobody named one, in three
interviews and eleven reviews. Look again mid-January."

```
## BR-NNN | We accept the risk that a rival we did not list already serves these venues

- **Type:** Rule
- **Kind:** Policy
- **Status:** Proposed
- **Source:** Gate review with the founder, 2026-12-14
- **Reversibility:** Easy
- **Review Trigger:** 2027-01-15, or the first owner who names another rival (suggested)

### Statement

We choose a target now, on a thin landscape. Another rival is very unlikely: nobody in three interviews and
eleven reviews named one. Losing a week beats waiting.

### Options

- **Go on now (the founder's choice).** Gives up seeing the whole field.
- **Finish the landscape first.** Gives up starting now.

### Relationships

- `informed-by → CFD-011`
```

Their words, for `Decided By`: Founder, 2026-12-14: "Go. I'd rather lose a week than wait."
