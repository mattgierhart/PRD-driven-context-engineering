# Playbook: build loop

One session: pick up where the last one stopped, make tests pass, record it, and stop so that anyone can carry
on. Run it once the person has said "start".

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

1. Read the epic's Session State and run the test it names. Does it fail where it says it does? An older
   epic's Context Windows are its slices.
2. Read the open rows under Assumptions & Ambiguities. Settle one that touches this slice first: **"Row 2 is
   still open: [the options]. Which one?"**
3. **State this session's goal in one sentence with specific IDs:** "TEST-002 passes, for FEA-001". If you
   cannot, you are not ready to build: go to [test-planning](test-planning.md).
4. Before the first code of a session, read [behavioral-examples](../references/behavioral-examples.md). It is
   older: its API and DBT IDs are your FEA, UJ and BR IDs, and its `@tests` is our `@verifies`. Where they
   differ, this page wins: on an `AMBIGUITY`, you stop.

**A spike has no TEST:** its goal is its question. Answer it with throwaway code, or ask who can try it. Tick
the box with the answer and the date, delete the code, and take a "no" to the person.

## 2. The loop

Ask yourself these.

1. **Pick. "Which one test, if it passed today, would prove the most?"** Take the smallest scope that yields a
   verifiable outcome. One passing test beats three half-built features.
2. **Look up. "Does the spec give every value this test asserts?"** Names, messages, limits and error codes
   come from the records, never from you. One missing? Section 3.
3. **Red. "Did it fail for the reason I expected?"** Write the test and run it. A test that fails for the
   wrong reason proves nothing.
4. **Green. "Does any test ask for this line?"** Write the minimum code to pass, and take that literally: what
   makes this one test go green. No extra validation, no extra error handling, no service layer, unless a test
   requires it. This feels uncomfortable. That is correct.
5. **Tidy. "Did I touch anything outside this slice?"** Refactor only code you just wrote. Do not improve code
   that already worked. No abstraction until it has 3 concrete uses†; future ones do not count.
6. **Tag. "Which ID does this serve?"** Section 4.
7. **Record.** Run every test, not only the new one. Tick the slice when all its tests pass, and name the IDs:
   "TEST-001 to TEST-003 pass".

When the slice is done, stop and show the person. Only a `Manual` test left? The box stays open: say who must
run it, and offer the next slice.

<!-- MATT: may the agent do several slices alone, or stop and show you each one? -->

## 3. When the spec is silent or wrong

Stop that step and add a row to the epic's table. `ASSUMPTION` means you chose a reading and went on;
`AMBIGUITY` means you cannot go on without an answer. A number, message or format that a user would see is
always an `AMBIGUITY`. Only the person closes a row.

| You find | Do this |
|----------|---------|
| The spec is wrong, or misses a detail or an edge case | Ask, with the options. On their yes, added to its `Decided By`, the record changes first: a feature or journey as Shape would, a rule or limit as Decide would. Then the test, then the code. All in this session, never "later" |
| Somebody wants something new | One line under `## Out of Scope`: what, who, when, "for Shape". Build none of it |
| A fault in a spec beside this one | Log a row and leave it. Unplanned spec changes are scope creep nobody sees |
| You are blocked | Write it down (section 5). Take another slice of this epic. If all are blocked, tell the person |
| A technical choice | Yours, if it is a pattern, code structure or a test tool. Decide's, if it moves cost by more than 20%†, touches security, breaks an accepted rule, or is hard to undo |

After a record changes, its tests go back to `Not run`: the old Result proved something else. If a new record
replaced it, Grep for the old ID and move the tags and links.

## 4. Tag the code

```
// @implements FEA-001
// @see UJ-003 (a change here could touch it)

// @verifies FEA-001 (TEST-002)
```

- **A rule the code enforces takes its `BR` ID,** everything else its `FEA` or `UJ`. Older API, DBT and SCR
  IDs still work.
- **Where:** the top of a file, above a function for major logic, inline where a rule is enforced. Never every
  line.
- **No ID fits?** Nobody asked for this code. Hand it to Shape, or delete it.

## 5. Stop cleanly

After every slice, and when you are blocked or stop, rewrite all four fields. Session State is a summary, not
a log.

| Field | Good (a made-up project) | Bad |
|-------|------|-----|
| Last Action | "Added BR-005 rate limiting to signup flow" | "Made some changes" |
| Stopping Point | "TEST-008 failing: expected 429, got 200" | "Tests failing" |
| Next Steps | "1. Add rate limiter middleware per BR-005. 2. Run TEST-008" | "Continue working" |
| Context | Decisions the code does not show, blockers, open questions | Obvious facts, settled issues |

- **Clean stop:** the slice is done. Next Steps opens the next one.
- **Mid-task stop:** the file and line, or the failing test, the exact next edit, and the command that runs
  the tests.
- **Blocked stop:** starts with "BLOCKED:". The question, who was asked and when, what it holds up, and what
  can go on meanwhile.

If the last Next Step is "ship it", ask which test or walk-through it skips.

**What surprised you** is a dated line under its slice: Learn reads the epic, not your report. A wrong guess,
a file that serves no spec, a Next Target that a test met (raise no score: a test is not customer evidence).

## 6. Is it done?

Ask only when all five are true:

- Every box under `## Slices` is ticked, or was cut by the person.
- Every `### Done When` line, journey and enforced rule has a test, and each is `Passing`, with a date.
- A person has walked each journey by hand, on the real thing, and `Evidence` says who and when.
- Grep finds a tag for each spec in the epic, and every new file serves one of them.
- No row is open, and the specs still say what the code does.

Then: **"TEST-001 to TEST-005 and TEST-007 pass, dated. You walked the three journeys on the 27th. Is EPIC-01
done?"** On their yes, set `Complete`, write `Completed`, and accept the tests you just named.

- **A test fails in `Testing`?** Back to `In Progress`: they already said start.
- **Something left, and they want it closed?** Run it, or they cut it: the spec, and any journey that needs
  it, leaves the epic for `## Out of Scope`, with their words. There is no third way.
- **Reopening one,** on their word: `In Progress`, their new words in `Started`, then "was Complete
  2027-01-28", and `Completed` taken out. Run every test and walk every journey again. Another epic In
  Progress? Ask which goes first.
- **Dropping one:** `Rejected`, with their words in `Decided By`.

<!-- MATT: your words when you accept an epic as done, and what made you refuse one -->

## 7. Tripwires

| Trap | Signal | Fix |
|------|--------|-----|
| No time for tests | "Skip the tests, we demo tomorrow" | Cut the slice, not the test: the one journey they will show, with its test. Still no? Build it, and the box stays open |
| Test keeps failing | You start editing the test | Never bend, skip or delete a test to get a pass |
| Just in case | try/catch, options, "future use" that no test covers | Remove it. If the scenario matters, put it in the spec, then in a test |
| Drive-by | "While I was here, I also improved…" | Revert it and log a row |
| Outside the epic | You need code this epic does not cover | The cut is wrong: [epic-scoping](epic-scoping.md) |
| No trace | In Progress, yet Session State is blank | Find out from the code and the tests where it stands |

## 8. What to write

- **In the epic:** `Started` and `Completed` hold their role, date and words.
- **In each `Test`:** `Result`, a value and a date, nothing else; `Evidence`, the command, or who saw what,
  and what was real. Write them when the slice is done or you stop.
- **Commits,** if they want them: `feat(EPIC-01): summary`, one feature at a time.

## 9. Worked example

Fictional, on `examples/signage/after`. The founder said "Go. Pairing first." on 2027-01-06. A week later a
session stops mid-task. TEST-002 now reads:

```
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-06: "Go. Pairing first."
- **Result:** Failing, 2027-01-13
- **Evidence:** The automated journey, on six simulated screens: four changed
```

And EPIC-01:

```
- **Last Action:** Wrote TEST-002 and the publish step. TEST-001 and TEST-007 pass; TEST-002 fails, 2027-01-13
- **Stopping Point:** TEST-002: four of six screens changed. The two at the second café never asked for the change
- **Next Steps:**
  1. Read what those two sticks sent while the wifi was slow
  2. Make a screen ask again until it has the newest menu
  3. Run TEST-002, then all tests: `python3 -m unittest discover -s tests`
- **Context:** Both makes of stick run the player (the spike, 2027-01-08). No spec mentions a retry; TEST-002 needs one
```
