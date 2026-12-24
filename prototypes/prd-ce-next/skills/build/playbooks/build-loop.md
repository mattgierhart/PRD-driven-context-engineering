# Playbook: build loop

One session of building: pick up where the last one stopped, make one test pass, tag the code, record the
result, and stop so that anyone can carry on. Run it once the person has said "start".

Numbers marked † are working numbers, uncalibrated: no source stands behind them.

## Contents

1. Start cold
2. The loop
3. When the spec is silent or wrong
4. Tag the code
5. Stop cleanly
6. Is it done?
7. Tripwires
8. What to write
9. Worked example

## 1. Start cold

1. Read the epic's Session State and run the test it names. Does it fail where it says it does?
2. Read the open rows under Assumptions & Ambiguities. Settle one that touches this slice first: **"Row 2 is
   still open: [the options]. Which one?"**
3. **State this session's goal in one sentence with specific IDs:** "TEST-002 passes, for FEA-001". If you
   cannot, you are not ready to build: go to [test-planning](test-planning.md).
4. Before the first code of a session, read [behavioral-examples](../references/behavioral-examples.md), bad
   and good side by side. It is older: its API and DBT IDs are your FEA, UJ and BR IDs, and its `@tests` is
   our `@verifies`.

## 2. The loop

These questions are for you. Section 3 says which ones go to the person.

1. **Pick. "Which one test, if it passed today, would prove the most?"** Take the smallest scope that yields a
   verifiable outcome. One passing test beats three half-built features.
2. **Look up. "Does the spec give every value this test asserts?"** Names, messages, limits and error codes
   come from the records, never from you. One missing? Section 3.
3. **Red. "Did it fail for the reason I expected?"** Write the test and run it. A test that fails for the
   wrong reason proves nothing.
4. **Green. "Does any test ask for this line?"** Write the minimum code to pass, and take that literally: what
   makes this one test go green. No extra validation, no extra error handling, no service layer, unless a
   test requires it. This feels uncomfortable. That is correct.
5. **Tidy. "Did I touch anything outside this slice?"** Refactor only code you just wrote. Do not improve code
   that already worked. No abstraction until it has 3 concrete uses†; future ones do not count.
6. **Tag. "Which ID does this serve?"** Section 4.
7. **Record.** Run every test, not only the new one. Tick the slice when all its tests pass, and name the IDs:
   "TEST-001 to TEST-003 pass", never "it works".

Go on to the next test in the slice. When the slice is done, stop and show the person.

<!-- MATT: may the agent go on through several slices alone, or should it stop and show you each one? -->

## 3. When the spec is silent or wrong

Stop that step. Do not guess, and do not fix it in the code alone. Add a row to the epic's table.
`ASSUMPTION` means you chose a reading and went on; `AMBIGUITY` means you cannot go on without an answer. A
number, message or format that a user would see is always an `AMBIGUITY`. Only the person's answer closes a
row, never yours.

| You find | Do this |
|----------|---------|
| The spec is wrong, or misses a detail | Ask, with the options. On their yes the record changes in this session: a feature or journey as Shape would, a rule as Decide would. Then the test, then the code. Never "later" |
| An edge case | A new test, and a `### Done When` line from Shape if a user would notice |
| A fault in a spec beside this one | Log a row and leave it. Unplanned spec changes are scope creep nobody sees |
| You are blocked | Write what you need, the options, and who was asked. Take another slice of the same epic. If it blocks them all, tell the person now |
| A technical choice | Yours, if it is a pattern, code structure or a test tool. Ask Decide first if it moves cost by more than 20%†, touches security, breaks an accepted rule, or is hard to undo |

After a record changes, search for its ID with Grep to find the code and tests that must follow.

## 4. Tag the code

```
// @implements FEA-001
// @see UJ-003

// @verifies FEA-001 (TEST-002)
```

- **A rule the code enforces takes its `BR` ID,** everything else its `FEA` or `UJ`. Older API, DBT and SCR
  IDs still work.
- **Where:** the top of a file for its main ID, above a function for major logic, inline where a rule is
  enforced. Never every line; a helper is covered by the code that uses it.
- **No ID fits?** Nobody asked for this code. Hand it to Shape, or delete it.

<!-- MATT: what you do when an agent built something no test asks for, but it is good -->

## 5. Stop cleanly

Before ending any session, rewrite all four fields. Session State is a summary, not a log.

| Field | Good | Bad |
|-------|------|-----|
| Last Action | "Added BR-005 rate limiting to signup flow" | "Made some changes" |
| Stopping Point | "TEST-008 failing: expected 429, got 200" | "Tests failing" |
| Next Steps | "1. Add rate limiter middleware per BR-005. 2. Run TEST-008" | "Continue working" |
| Context | Decisions the code does not show, blockers, open questions, ways you left the spec | Obvious facts, routine steps, settled issues |

- **Clean stop:** the slice is done. Next Steps opens the next one. Aim for this.
- **Mid-task stop:** the file and line, or the failing test, and the exact next edit.
- **Blocked stop:** starts with "BLOCKED:". The question, who was asked and when, what it holds up, and what
  can go on meanwhile.

**"Would you understand it in a week?"** If the last Next Step is "ship it", ask which test or walk-through it
skips.

## 6. Is it done?

Ask only when all five are true:

- Every box under `## Slices` is ticked, or was cut by the person.
- Every test on the epic's specs is `Passing`, with a date, and every spec has one.
- A person has walked each journey by hand, and `Evidence` says who and when.
- Grep finds a tag for each spec in the epic.
- No row is open, and the specs still say what the code does.

Then: **"TEST-001 to TEST-005 pass, dated. You walked the three journeys on the 27th. Is EPIC-01 done?"** On
their yes, set `Complete` and write `Completed`. Passing tests are the evidence, not the decision. Merging
and shipping are not part of it.

**Something left, and they want it closed?** Run it, or they cut it: the spec leaves the epic for
`## Out of Scope`, with their words. There is no third way. **Reopening one,** on their word: `In Progress`,
their new words in `Started`, and `Completed` taken out.

<!-- MATT: the words you use when you accept an epic as done, and what has made you refuse -->

## 7. Tripwires

| Trap | Signal | Fix |
|------|--------|-----|
| Test after | Code first, then "add tests" | Write the test, and see it fail without the code |
| Cannot write the test | You keep choosing values | The requirement is unclear: section 3 |
| Test keeps failing | You start editing the test | Code wrong, or spec wrong? Find out. Never bend, skip or delete a test to get a pass |
| Just in case | try/catch, options, "future use" that no test covers | Remove it. If the scenario matters, write its test first |
| Drive-by | "While I was here, I also improved…" | Revert it and log a row |
| Outside the epic | You need code this epic does not cover | The cut is wrong: [epic-scoping](epic-scoping.md) |
| Lost the thread | You reread the same files | Stop. Reload Session State and the epic |

## 8. What to write

- **In the epic:** Session State, ticks, rows, `State`, and `Started` or `Completed` with their role, the date
  and their words.
- **In each `Test`:** `Result`, a value and a date and nothing else; `Evidence`, the command, or who saw what.
  Write them when the session ends, not at each red step.
- **Commits,** if they want them: `feat(EPIC-01): summary`, one feature at a time.
- **In the report only:** what surprised you, for Learn; a Next Target that a test met, for Decide or
  Explore. A test result is not customer evidence: raise no score.

## 9. Worked example

Fictional, on `examples/signage/after`. On 2027-01-06 the founder heard the specs read back and said "Go.
Pairing first." A week later the session has to stop mid-task. TEST-002 (from
[test-planning](test-planning.md)) now reads:

```
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-06: "Go. Pairing first."
- **Kind:** Journey
- **Result:** Failing, 2027-01-13
- **Evidence:** The automated journey: four of six screens changed
```

And EPIC-01:

```
- **Last Action:** Wrote TEST-002 and the publish step. TEST-001 passes; TEST-002 fails, 2027-01-13
- **Stopping Point:** TEST-002: four of six screens changed. The two at the second café never asked for the change
- **Next Steps:**
  1. Read what those two sticks sent while the wifi was slow
  2. Make a screen ask again until it has the newest menu
  3. Run TEST-002, then all tests
- **Context:** Both makes of stick run the player (the spike, 2027-01-08). No spec mentions a retry; TEST-002 needs one
```
