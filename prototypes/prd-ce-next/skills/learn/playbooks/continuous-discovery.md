# Playbook: continuous discovery

Settle each week which need to work on, who to talk to, and what would prove you wrong. Based on Teresa Torres's
*Continuous Discovery Habits* (2021): talk to customers every week, and never call it finished. It ends in an
`Opportunity`, a sharper one, or a goal for Explore's next interview.

Numbers marked † are uncalibrated working numbers with no source.

## Contents

1. Read first
2. Questions, in order
3. The tree, in records
4. Pick one need
5. Fill the week
6. Test before you build
7. Tripwires
8. What to write
9. Worked example

## 1. Read first

**No metric, or the "outcome" is something you ship** ("ship staff accounts"): pick no need to build on yet, and go
fix the outcome with Shape first. Without a number to move, every need looks equally good. Still write down a need
someone showed you (section 8), and book this week's conversation (section 5).

Otherwise run `related <KPI> --depth 2`. What it prints is the tree (section 3). A need with no metric is not in it:
`orient` lists that one under claims. `related` on each need shows who is behind it.

## 2. Questions, in order

Start at the number, not at the idea somebody brought. Look up 1 to 3 in the graph.

1. **"Which number are we trying to move?"**
2. **"What do we already know that bears on it?"**
3. **"Which needs sit under it, in the customers' words, and how many different people showed us each one?"**
4. **"If this need went away, would the number move? How sure are we that people have it? Can we do anything
   about it?"** Ask all three of each need, then pick one.
5. **"What would make us one step surer?"** That is its `Next Target`, and the goal of the next conversation.
6. **"Who do we talk to this week, and what day is it booked for?"** No date, no plan.
7. **"You already have a solution in mind. What must be true for it to work?"** They want it, it moves the
   number, we can build it. Only if they have one.
8. **"Which of those would sink it if it were false?"** Test that one first.
9. **"What is the cheapest thing that could prove it wrong, at what number do we drop it, and by when?"**
10. **A week later: "Which need got stronger, which got weaker, and what is new?"**

<!-- MATT: the weekly rhythm you really kept on your own, and what made it slip -->

## 3. The tree, in records

Torres calls it an opportunity solution tree: outcome first, then needs, then solutions, then tests, never the other
way round. The graph is the tree: there is no tree file.

| In the tree | In the graph | Who writes it |
|---|---|---|
| Outcome | A `Metric` | Shape |
| Need | An `Opportunity`, `designed-for →` the metric | Learn |
| A smaller need inside it | An `Opportunity`, `part-of →` the larger one | Learn |
| What someone gains when it is met | A `Value`, `derived-from →` the need | Shape |
| Solution | A `Feature`, `derived-from →` that `Value` | Shape |
| What must be true | A `Hypothesis` with Kill Criteria | Explore |
| What the test showed | A `Reading`; with no metric for it, one Feedback per person, Channel `Usage` | Learn |

A need is solved when a Reading shows the number moved, not when the feature shipped.

## 4. Pick one need

- **One need at a time.** Name it in the report. The others wait; nobody deletes them.
- **Let them tap.** Show two or three needs in a line each, with how many people showed you each one, and ask with
  the app's choice prompt (protocol section 8): your pick first, then the others. No prompt, or they cannot answer?
  Go on with your pick, say it is yours and why, and leave the question in the report.
- **Never multiply the three answers of question 4 into a score.** Tell them in one sentence why this one, and
  which metric it would move, or that none fits.
- **Three different people**† before a need gets the week. Three tickets from one person are one person. `check`
  cannot see that, so read who is behind each link.
- **Too few users to reach three?** Say "2 of our 4 owners", make a third the week's goal, and call it a guess.
- **The loudest is not the biggest.** Put the need of the person who shouts next to the needs of those who went
  quiet.
- **A request is a solution.** "Add dark mode" is one; the need is what it would let them do.

<!-- MATT: a need you dropped although several people asked for it -->

## 5. Fill the week

- **At least one real conversation a week,** whoever you are. Three a week† is for a product with a customer
  base. Four pilot owners would be used up in under two weeks.
- **Mix them:** someone who pays, someone who said no, someone who stopped. The one who said no counts as much.
  People outside the target are useful, and weigh less.
- **Nobody answers?** Ask the next person on the list, and say how many you asked. Silence is not a yes, and not a no.
- **Give Explore the goal, the person and the day.** Explore's mom-test says how to run it and writes the
  Interview. Pick the need up again when that record exists.
- **Whoever designs or builds it hears at least one a week.** Reading about it is not the same.

<!-- MATT: how you ask a paying pilot customer for the tenth conversation -->

## 6. Test before you build

**First, more than one answer.** When you hand Shape the need (section 8), ask for three† ways to meet it, one of
them with no code. One idea and nothing to compare it with is not a choice.

**Then test the riskiest assumption,** with the smallest experiment that disproves it if it is wrong. "We'll just
ship it and see" is not one. Agree on four things before it starts:

| | A made-up case: do owners let staff publish at all? |
|---|---|
| Pass at | 3 of 4 owners hand a shift code to someone this week |
| Drop at | Nobody does |
| In between | 1 or 2: ask those who did not why, then decide |
| By | Friday |

## 7. Tripwires

| Trap | Signal | Fix |
|---|---|---|
| Discovery as a project | "We did discovery in Q1" | One conversation is booked for this week, always |
| Outcome = output | "Outcome: ship feature X" | Name what changes for the customer |
| Solution first | The feature list came before the needs | Start again at the number |
| Skipping divergent solutions | One answer, no other considered | Three, one with no code |
| Solo discovery | One person hears every call | Take someone who builds it along |
| Happy customers only | Every call is with someone who pays and is pleased | Call someone who said no |

## 8. What to write

- **An `Opportunity`:** the title is the need, in words a customer would use, with no feature in it. `supported-by →`
  each record that shows it, one per person. `designed-for →` the metric it would move. If none fits, leave the
  link out, say so, and ask Shape for one: `check` will warn, and the warning is true.
- **Weak is allowed.** One person's need is 1/5. Write it as that; never wait for, or pad to, a higher score. When
  you ask for their yes, a need on one voice gets its own question.
- **What speaks against it** links `contradicts →`. Tell the person. When a need is contested, write a narrower one
  that `supersedes →` it and says, record by record, why the evidence against the old one no longer applies. If
  an accepted rule or decision rests on it, name that one for Decide: does it still hold? Change none.
- **Where it goes:** to Shape at 2/5 or better, or sooner if the person says go. Until then to Explore. Never
  straight to an epic.
- **Nothing to write** when the week changed no need. Say who you talked to and what stays open.

## 9. Worked example

Fictional, on `examples/signage/after`. Three weeks into the pilot, a café owner has shared her login so that a
shift lead can change the menu (CFD-017). The founder wants to build staff accounts.

```markdown
## CFD-018 | Owners want staff to change a screen without handing over the account

- **Type:** Opportunity
- **Status:** Proposed
- **Confidence:** 1/5 (one owner)
- **Next Target:** Would move to 2/5 if a second owner describes the last time someone else had to change a screen
- **Source:** Learn session, 2027-02-23

### Statement

An owner who is not in when the soup runs out needs someone there to change the menu. Today one of our four
owners gives out her own password for that. What the other three do is not known.

### Relationships

- `supported-by → CFD-017`
```

No metric fits: KPI-001 starts at the first change, so it never sees a change waiting for the owner. The missing link
is honest, and Shape is asked for a metric. Nobody writes "staff accounts" yet. The week, in the report:

```
Needs: staff change screens without the owner's login, 1 of 4 owners, CFD-018
Next: by 2027-02-26, ask the gym owner about the last time someone else had to change his screens
Hand-offs: Explore, that conversation and one with an owner who said no. Shape, a metric for how long a change waits.
```
