# Playbook: epic scoping

Split agreed scope into pieces small enough to finish and prove, and put them in order.

An epic is not a big user story. It is a **cognitive boundary**: a scope of work that fits in working memory,
human or AI. Never ask "How long will this take?" Ask **"Can an agent complete this without needing more
context than fits in a session?"**

Numbers marked † are working numbers, uncalibrated: no source stands behind them.

## Contents

1. Read first
2. Questions, in order
3. Size
4. Order
5. Slices
6. Tripwires, and what good looks like
7. What to write
8. Worked example

## 1. Read first

- `orient --for build` shows features in no epic and epics already open. Read those features, and the journeys
  that use them.
- P0 features come first, then P1. A P2 or P3 gets no epic yet. If the best order would change a priority,
  that is Shape's call.
- An epic implements features, journeys, and only the rules that code must enforce: never a Target or Product
  Type rule, never a `TECH` record.

## 2. Questions, in order

The goal comes first, because nobody can size or order a thing they cannot name. Draft the answers from the
records, show them with the plan, and ask only what is still missing.

1. **"What will a real person be able to do at the end of this that they cannot do now?"** That is the goal.
   If it does not fit in one sentence, the epic is too big.
2. **"What must be built first, and what does it open up?"** Follow the journeys' `depends-on` and the
   features' `requires` links before guessing.
3. **"After which epic does a real user touch it? Can that be sooner?"** Name that epic in the plan. The point
   of the order is a beta in users' hands fast, tested on the way.
4. **"Which part are we least sure we can build? What is the smallest thing that would tell us?"** A real
   doubt becomes slice 0.
5. **"What do we need from outside the code, and who brings it?"** Accounts, hardware, an owner's time. Write
   them in `Needs`, each ready or blocked.
6. **"What are we leaving out, and which epic takes it?"**
7. For yourself: does anything fit in two epics (section 3)? Then ask the question at the top of this page.

<!-- MATT: the least that has to work before you hand it to a real user -->
<!-- MATT: the riskiest part first, or after something that already works? -->

## 3. Size

| Size | Looks like | Do this |
|------|------------|---------|
| Right | 1 to 2 journeys†. If you have them: 3 to 5 API endpoints†, 2 to 4 tables† | Go |
| Too big | Two goals, or unrelated features. Over 10 endpoints† or 5 tables† | Split it where the features stop working together |
| Too small | One endpoint, and nothing anybody could see | Merge it with what it serves |

- **More than two journeys?** Say in the epic why they belong together, or split.
- **Over 5 record files or 10 code files† to understand it:** probably too big. Do not estimate this up front.
  Watch for it as you work: if sessions keep filling up, cut it smaller.
- **Most first versions need 3 to 7 epics†.** Question more than that. Two is fine. Never add one "just in
  case": an unneeded epic costs more than a slightly larger one that still fits.

**When an item fits two epics,** do not file it in whichever you met first. Put it where needed first, tell the
person, and write: "FEA-012 placed here because [reason]; alternative was EPIC-04". Shape splits a journey that
needs both.

<!-- MATT: do 3 to 7 epics, with one or two journeys each, still match your builds now that agents write the code? -->

## 4. Order

First the journey that moves the metric, with the groundwork and data it needs as tasks inside it. Then the
rest. Groundwork gets its own epic only when two epics wait on each other.

| If… | Then… |
|-----|-------|
| B needs data from A | A before B |
| A screen shows data from several features | Those features first, then the screen |
| Several features share a part or an outside service | Build it, or set it up, in the first epic that needs it |
| You are not sure the approach works | A spike as slice 0: it answers one question and ships nothing |
| A spec has one voice behind it, or none | First, whatever could prove it wrong most cheaply |

- **Four things make one epic wait for another:** data, an API, sign-in, or something from outside.
- **The longest chain of waits is the critical path.** A delay there delays everything. Epics that do not wait
  for each other can run side by side, one per person building.
- **Two epics that wait on each other:** move what both need into a third, with the next free ID, and make
  both depend on it.

## 5. Slices

**A slice ends in something a person can see or a test can run.** Take it from a journey. Database, API and
screen are tasks inside a slice, never slices of their own.

- **Each names what shows it is finished:** "TEST-002 and TEST-003 pass", or "can complete UJ-002 end to end".
- **It can pass before the next one is built.** If its test needs a later slice, cut it differently.
- **Small enough to finish in one session.** A new session starts from the last slice saved.
- **Clear to someone who never saw this conversation.** If they will write the code, name the files and the
  exact change. "Based on your findings, fix it" is not a slice.
- **The first epic in a project** also gets one command each to check, fix, test and build, run once on a
  clean copy.

<!-- MATT: do you cut by journey, by risk or by layer, and when does that change? -->

## 6. Tripwires, and what good looks like

| Trap | Signal | Fix |
|------|--------|-----|
| Epic explosion | 20 or more epics† for a first version | Merge |
| One mega-epic | "Build the product": no progress to point at, nowhere to stop | Split by journey |
| Micro-epics | "Create users table"; a signup form that waits for its own endpoint | One epic, with those as tasks |
| Vague goal | "Build the backend" | Name what a person can finish |
| Layers as slices | "All the tables", then "all the screens" | One journey, top to bottom |
| Silent placement | Nobody knows why it is in this epic | Write the "placed here because" line |

Good looks like: every P0 and P1, and every journey that uses them, has a home, and the person can say which
epic puts it in a user's hands.

## 7. What to write

- **One `Epic` file per piece,** `Planned`, in the shape below. `Why Now` says why it comes next, or what it
  waits for. Each `depends-on →` also goes in `depends_on_epics`.
- **One box per slice.** In the end each is ticked, or cut by the person and moved to `## Out of Scope`.
- **With git, if they want it:** one epic, one branch (`epic/EPIC-01-phone-to-every-screen`), one pull
  request. Merging it does not make the epic Complete.
- **Nothing to write** when an open epic already covers the ask: say which slice.
- **Next:** [test-planning](test-planning.md), for every slice of the first epic.

## 8. Worked example

Fictional, on `examples/signage/after`, with the features and journeys Shape added. After EPIC-01 a real owner
can use it. EPIC-02 waits for a number, not for time. Test planning put in the TEST IDs; rows and commands not shown.

```markdown
---
readiness_inputs:
  work_type: epic
  depends_on_epics: []
---

# EPIC-01 | Phone to every screen

> **State**: Planned

- **Type:** Epic
- **Goal:** An owner changes a menu once on her phone and every screen at both cafés shows it, late ones too.
- **Why Now:** No pilot can start without it. Pairing comes first, because UJ-001 needs a paired screen
- **Needs:** One streaming stick of each make, from the founder (ready)

## Session State

- **Next Steps:** Show the founder every slice, and ask to start

### Assumptions & Ambiguities

| # | Related ID | Type | Description | Evidence / Reasoning | Resolution |
|---|------------|------|-------------|----------------------|------------|

## Slices

- [ ] Spike: does one stick of each make show a page sent from a phone? Ships nothing
- [ ] Pair a screen and put today's menu on it (UJ-002). Done when an owner does it alone, and a wrong code pairs nothing: TEST-001, TEST-007
- [ ] Publish to six screens and see which have it (UJ-001): TEST-002, TEST-003
- [ ] Lose the network and catch up (UJ-003): TEST-004, TEST-005

## Out of Scope

- Menus that change by the hour: EPIC-02
- The café's wifi password (Friction in UJ-002): outside the product, so no test

## Context & IDs

- `implements → FEA-001, FEA-003, FEA-005, UJ-001, UJ-002, UJ-003`

Three journeys, because UJ-001 turns into UJ-003 when one stick is offline. FEA-005 placed here because UJ-001
needs a paired screen first; alternative was EPIC-02, which needs one too.
```

```markdown
---
readiness_inputs:
  work_type: epic
  depends_on_epics: [EPIC-01]
---

# EPIC-02 | Dayparts

> **State**: Planned

- **Type:** Epic
- **Goal:** Every screen changes to the lunch menu at the time she set, and nobody touches one.
- **Why Now:** Not yet. KPI-001's final reading decides between this and fixing the publish step

## Session State

- **Next Steps:** After KPI-001's final reading, show it to the founder and ask whether to start

## Slices

- [ ] One menu, one time, every screen (UJ-004): TEST-006

## Context & IDs

- `implements → FEA-002, UJ-004`
- `depends-on → EPIC-01`
```
