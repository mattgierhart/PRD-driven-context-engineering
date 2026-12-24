# Playbook: build loop

Slice after slice, to the end of the epic. Run it once the person has said "start": that yes covers every
slice, in later sessions too.

Numbers marked † are working numbers, uncalibrated: no source stands behind them.

## Contents

1. Start cold
2. The loop, and when it stops
3. A silent or wrong spec
4. Tag the code
5. Save as you go
6. Is it done?
7. Tripwires
8. What to write
9. Worked example

## 1. Start cold

1. Read the epic's Session State and run the test it names. Does it fail where it says? An older epic's
   Context Windows are its slices.
2. Read the open rows under Assumptions & Ambiguities and ask once: **"Row 2 is still open: [the options].
   Which one?"** No answer? Start on another slice.
3. **State this session's goal in one sentence with specific IDs:** "TEST-002, TEST-003, TEST-005 pass,
   for FEA-001 and UJ-003". If you cannot, go to [test-planning](test-planning.md).
4. Before the first code of a session, read [behavioral-examples](../references/behavioral-examples.md). It is
   older: its API and DBT IDs are your FEA, UJ and BR IDs, and its `@tests` is our `@verifies`. Where they
   differ, this page wins: on an `AMBIGUITY`, write no code, tick no box.

**A spike has no TEST:** its goal is its question. Answer it with throwaway code, or ask who can try it. Tick
the box with the answer and date, delete the code, and take a "no" to the person.

## 2. The loop, and when it stops

1. **Pick. "Which one test, if it passed today, would prove the most?"** Take the smallest scope that yields a
   verifiable outcome. One passing test beats three half-built features.
2. **Look up. "Does the spec give every value this test asserts?"** Names, messages, limits and error codes
   come from the records, never from you. None there? Section 3.
3. **Red. "Did it fail for the reason I expected?"** Write the test and run it.
4. **Green. "Does any test ask for this line?"** Write the minimum code, literally: what makes this one test
   go green. No extra validation, no extra error handling, no service layer, unless a test requires it. This
   feels uncomfortable. That is correct.
5. **Tidy. "Did I touch anything outside this slice?"** Refactor only code you just wrote. No abstraction
   until it has 3 concrete uses†.
6. **Tag. "Which ID does this serve?"** Section 4.
7. **Record.** Run every test, not only the new one. A test is `Passing` only if its code checks the whole
   `Then`. Tick the slice when all its tests pass. A `Manual` one
   left? The box stays open: say who must run it.
8. **Save, say one line, go on.** Session State first (section 5). Then: "Slice 3 of 4: one change reaches
   six screens. TEST-002 and TEST-003 pass. Next: a screen that was offline."

**Stop only for:**

- a spec gap that no other slice can get around
- a failure you cannot fix without guessing or bending a test
- a One-way choice
- something only a person can try, when nothing else is left
- a Kill Threshold hit that nobody has answered
- the end of the epic, or of each slice if `Started` says one at a time

Then ask it all at once, with choices to tap, or put it in the report.

## 3. A silent or wrong spec

Leave that step, add a row to the epic's table, ask in your next line, and take another slice. `ASSUMPTION`
means you chose a reading and went on; `AMBIGUITY` means you cannot go on without an answer. A number, message
or format that a user would see is always an `AMBIGUITY`. Only the person closes a row.

| You find | Do this |
|----------|---------|
| The spec is wrong, or misses a detail or an edge case | Ask, with the options. On their yes, added to its `Decided By`, the record changes first, as Shape or Decide would. Then the test, then the code, never "later" |
| Somebody wants something new | One line under `## Out of Scope`: what, who, when, "for Shape". Build none of it |
| A fault in a spec beside this one | Log a row and leave it. Unplanned spec changes are scope creep nobody sees |
| A technical choice | Yours, if it is a pattern, code structure or a test tool. Decide's, if it moves cost by more than 20%†, touches security, breaks an accepted rule, or is hard to undo |

After a record changes, its tests go back to `Not run`. If a new record replaced it, Grep for the old ID and
move the tags and links.

## 4. Tag the code

```
// @implements FEA-001
// @see UJ-003 (a change here could touch it)

// @verifies FEA-001 (TEST-003)
```

- **A rule the code enforces takes its `BR` ID,** everything else its `FEA` or `UJ`.
- **Where:** the top of a file, above a function for major logic, inline where a rule is enforced. Never every
  line.
- **No ID fits?** Nobody asked for this code. Hand it to Shape, or delete it.

## 5. Save as you go

After every slice, and before any stop, rewrite all four fields: a session can end without warning.

| Field | Good (a made-up project) | Bad |
|-------|------|-----|
| Last Action | "Wrote TEST-008: BR-005 rate limiting on signup" | "Made some changes" |
| Stopping Point | "TEST-008 failing: expected 429, got 200" | "Tests failing" |
| Next Steps | "1. Add rate limiter middleware per BR-005. 2. Run `npm test`" | "Continue working" |
| Context | Decisions the code does not show, blockers, open questions | Obvious facts, settled issues |

- **Clean stop:** the slice is done. Next Steps opens the next one.
- **Mid-task stop:** the file and line, or the failing test, the exact next edit, and the command for
  the tests.
- **Blocked stop:** starts with "BLOCKED:". The question, who was asked and when, what it holds up, and what
  can go on.

**What surprised you** is a dated line under its slice, for Learn: a wrong guess, a file that serves no spec,
a Next Target that a test met (a test is not customer evidence).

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
  it, goes to `## Out of Scope` with their words.
- **Only a demo may close untested.** Offer the smallest real test once: the journey they will show, on the
  real thing. Still no? Their word is enough. Tick the box, "untested" beside it, leave each `Result` alone,
  and name every spec with no passing test under the epic's `Type`:

  `- **Untested:** FEA-002, UJ-004, a demo. Founder, 2027-03-04: "For Friday's pitch."`

  Then close it as above. `check` warns until a test passes; so does your report. Never for a spec that touches
  money, safety, personal data or a login.
- **Reopening one,** on their word: `In Progress`, their new words in `Started`, then "was Complete
  2027-01-28"; `Completed` goes. Run and walk everything again. Another In Progress? Ask which goes first.
- **Dropping one:** `Rejected`, their words in `Decided By`. Ask if its features go too.

<!-- MATT: what made you refuse an epic that looked done -->

## 7. Tripwires

| Trap | Signal | Fix |
|------|--------|-----|
| No time for tests | "Skip the tests, we demo tomorrow" | Only a demo may skip them (section 6). Otherwise cut the slice, not the test |
| Test keeps failing | You start editing the test | Never bend, skip or delete a test to get a pass |
| Just in case | try/catch, options, "future use" that no test covers | Remove it, or put it in the spec, then in a test |
| Drive-by | "While I was here, I also improved…" | Revert it and log a row |
| Outside the epic | You need code this epic does not cover | The cut is wrong: [epic-scoping](epic-scoping.md) |
| No trace | In Progress, yet Session State is blank | Find out from the code and the tests where it stands |

## 8. What to write

- **In each `Test`:** `Result`, a value and a date, nothing else; `Evidence`, what ran, or who saw what,
  and what was real.

## 9. Worked example

Fictional, on `examples/signage/after`. The start on 2027-01-06 covered all six tests. A week later a session
runs out of room mid-task. TEST-002:

```
- **Result:** Failing, 2027-01-13
- **Evidence:** The automated journey, on six simulated screens: four changed
```

EPIC-01:

```
- **Last Action:** Wrote TEST-002 and the publish step. TEST-001 and TEST-007 pass; TEST-002 fails, 2027-01-13
- **Stopping Point:** TEST-002: four of six screens changed. The two at the second café never asked for the change
- **Next Steps:**
  1. Read what those two sticks sent while the wifi was slow
  2. Make a screen ask again until it has the newest menu
  3. Run TEST-002, then all tests: `python3 -m unittest discover -s tests`. Go on with TEST-003
- **Context:** No spec mentions a retry; TEST-002 needs one
```
