# Playbook: test planning

Write down what must be true for a feature to be done, so plainly that a test can say yes or no. Run it before
any code. It ends in `Test` records; [build-loop](build-loop.md) writes the test code.

Tests are the **contract** that defines "done". If you cannot write the test, you do not understand the
requirement.

Numbers marked † are working numbers, uncalibrated: no source stands behind them.

## Contents

1. Read first
2. Questions, in order
3. What needs a test
4. Write the scenario
5. Pick the kind
6. Tripwires, and what good looks like
7. What to write
8. Worked example

## 1. Read first

- The epic, and every feature, journey and rule in it. **Plan every slice before the start,** so one yes
  covers them all. Asked about one feature? Only that.
- **A feature with no `### Done When`** goes to Shape first. Fill it in yourself and you are setting your own
  exam.
- A spec that is still `Proposed` is fine. Writing its test is the cheapest way to find out what it leaves
  out.

## 2. Questions, in order

What the spec says comes before any scenario, because a scenario written first hides what you made up.

1. **"What exactly appears, where, and how fast? Where is that written?"** "Returns an error" is not enough:
   which one, in what words? Say "FEA-001 does not say [the gap]" and ask. Never supply the detail.
2. For each Done When line: **"What is true before, what one thing happens, and what is true after?"**
3. **"What is the most likely way this goes wrong for a real person, and what should they see?"** Start from
   the journey's `### Friction`: each guess there gets a test, or a line in the epic saying why not. Then bad
   input, somebody who is not allowed in, and a thing that is not there.
4. For yourself: **"Which details here did I make up?"** Read out every number, format and message, and name
   its record.
5. For yourself: **"Would this still pass if we changed how it works inside, but not what it does?"**
6. **"Can a machine check this, or does it need a person or real hardware? Who, and when?"**
7. **"Does a metric depend on something this epic must write down?"** Then one test proves it is written, or
   nobody can ever read that metric.
8. To the person, last, and once: **"These are the checks that will tell us it is done. Is anything missing
   that would make you say it is not?"**

Bring the gaps as one list, options to tap. Each holds up only its own slice.

<!-- MATT: what you always check by hand before you let a real user near it -->

## 3. What needs a test

| Record | At least |
|--------|----------|
| `Feature` | Every line under `### Done When`, and one test where it goes wrong. With API endpoints: one right and one wrong for each |
| `Journey` | One test, from the Trigger to the Value Moment |
| `Rule` that code enforces | One test with three cases: allowed, blocked, and exactly at the limit |
| Data that must never be lost, doubled or mixed up | One test, on the feature it belongs to |
| `Decision`, Target or Product Type rule | None. Their proof is evidence, not a test |

- **First,** whatever loses data, breaks security or stops the main journey. Cosmetic cases last.
- **How many?** About one record per Done When line and one per journey. In code, most tests are small and fast,
  few are whole journeys: 30 to 50† in all is typical for a first version.

<!-- MATT: does 30 to 50 tests for a first version come from your own products? Which? -->

## 4. Write the scenario

- **Given:** what exists and what does not, who is signed in, which settings.
- **When:** one clear action, or one event: a time arrives, another service calls.
- **Then:** what appears, what is stored, what else happened. Each one can be measured. When it goes wrong,
  also say what must not have changed.

| Weak | Better |
|------|--------|
| "The system is working. User does something. It works correctly" | "She has 3 reports and creates one. She now has 4, with the new one at the top" |
| "An error is shown" | "At the limit of 5 reports she tries a sixth. The screen says "Upgrade to create more reports", the Create button is off, and an Upgrade button shows" |
| "bcrypt.hash called with 12 rounds" | "The stored password is not the one she typed" |

The last weak test breaks when somebody changes the hashing library. Test behavior, not implementation.

**A smuggled test looks good and is not.** From the fictional project below:

> **Given:** A screen has lost the wifi
> **When:** She publishes a new menu
> **Then:** The screen shows a small "offline" badge, and catches up within 30 seconds of coming back

No record mentions a badge or 30 seconds. The test encodes requirements nobody reviewed. Either they go into
the spec, where the person sees them, or they come out of the test.

**If you cannot write it precisely, do not write a vague one and move on.** Name the ID that is unclear and
the readings it allows, log an `AMBIGUITY` in the epic, and ask. A test you cannot write precisely is worth
more as a flagged gap than a test you write by guessing.

<!-- MATT: a time when writing the test first showed that nobody had understood the feature. Only if real -->

## 5. Pick the kind

| Kind | Use it for | Not for |
|------|------------|---------|
| Unit | One function: a calculation, a rule | The database |
| Integration | A part and what it talks to: an endpoint, a query | Pure logic |
| Contract | A service somebody else runs | Your own internal API |
| Journey | The whole path. A time limit from the spec belongs here | Every possible path: too slow |
| Manual | What only a person or real hardware can show | Anything a machine can check |

- **A critical test needs a way to run by itself.** If it must be Manual, automate the part that can be.
- **A journey is checked twice:** by its test, and by a person who walks it once before `Complete`.
- **`Passing` on a stand-in** (a pretend screen, a test copy of a payment service) is not `Passing` for the
  real thing. `Evidence` says what was real; that walk, or a `Manual` test, shows the rest.

<!-- MATT: what else you want tested before a beta: speed, load, security, a bad connection? -->

## 6. Tripwires, and what good looks like

| Trap | Signal | Fix |
|------|--------|-----|
| Tests after code | "We'll add tests later" | Write the record before the code |
| Only the happy path | No test where something goes wrong | At least one per feature |
| Test explosion | 200 or more† for a first version | Back to the critical paths |
| Vague assertion | "Works correctly", "fast", "secure" | A number, a message, a state |
| No way to run it | "We'll test by hand", for the main journey | Automate it, and keep the walk-through |
| Test from an assumption | A detail with no record behind it | Fix the spec first, or drop the detail |

Good looks like: a stranger could set up each Given, and would agree on whether the Then happened.

## 7. What to write

- **One `Test` per check,** `Proposed`, with `**Result:** Not run` and `verifies →` its spec. The title says
  what a person sees, not which part of the code runs.
- **In the epic:** the TEST IDs beside the slice they finish, and a row for each gap.
- **Hand-offs:** a missing line, detail or edge case to Shape, a missing limit to Decide. The spec changes
  first, always, on the person's yes.
- **Nothing to write** when a test on record already covers it.
- **Added after the start?** It stays `Proposed` until they see it, at the next stop.
- **Next:** the front door's step 4, with question 8 in it.

## 8. Worked example

Fictional, on `examples/signage/after`: two of the six tests planned for EPIC-01, for its slice "Publish to
six screens and see which have it". Question 3 gave TEST-003, from UJ-001's Friction: one stick is offline. In
the slice before, it found FEA-005 silent about a wrong code: TEST-007. Question 7 found a hole, now a row in
the epic, and TEST-002 checks the line Shape added:

```
| 1 | KPI-001 | AMBIGUITY | It is read from a publish log that no spec asks for | FEA-001 had two Done When lines, neither about a log | Shape added a line to FEA-001 on the founder's yes, 2027-01-05 |
```

```markdown
## TEST-002 | One change on a phone shows on six screens at two sites in under 5 minutes

- **Type:** Test
- **Status:** Proposed
- **Kind:** Journey
- **Result:** Not run

### Scenario

- **Given:** Six paired screens at two cafés, all showing the old price
- **When:** She changes the price once on her phone and publishes
- **Then:** All six screens show the new price in under 5 minutes, and the publish log holds the start and
  the time the last screen changed

### Relationships

- `verifies → FEA-001, UJ-001`

## TEST-003 | The phone lists which screens have the change and which do not

- **Type:** Test
- **Status:** Proposed
- **Kind:** Integration
- **Result:** Not run

### Scenario

- **Given:** Six paired screens, one of them unplugged
- **When:** She publishes a change
- **Then:** Her phone lists five screens with the change and names the one without it

### Relationships

- `verifies → FEA-001`
```
