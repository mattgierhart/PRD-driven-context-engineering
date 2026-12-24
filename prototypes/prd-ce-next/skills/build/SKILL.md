---
name: build
description: Builds agreed features in small, tested slices and tracks each one to done in the PRD-CE records. Use for let's build this, to break a feature or scope into epics or tasks for the devs, plan or write tests, code an epic, pick up where the last session stopped, fix a bug or a failing test, or ask is this epic done.
argument-hint: "[an EPIC, FEA or TEST ID, or what to build] [epic-scoping|test-planning|build-loop] [quick|standard|deep]"
allowed-tools: Read Grep Glob Edit Write Bash(python3 *)
license: MIT
metadata:
  prd-ce-verb: build
  prd-ce-status: prototype
  version: 0.1.0
---

# Build

Build is the PRD-CE verb for turning agreed features into working, tested code. It never adds scope or
writes a rule.

## Pick a playbook

| The person wants to… | Playbook | Writes |
|----------------------|----------|--------|
| Split agreed work into pieces, and order them | [epic-scoping](playbooks/epic-scoping.md) | Epics |
| Say what done looks like, before any code | [test-planning](playbooks/test-planning.md) | Tests |
| Write the code, carry on, or stop cleanly | [build-loop](playbooks/build-loop.md) | Code, test Results, Session State |

In that order. "Let's build this" runs all three, on one yes, to the end of the first epic.

Often asked:

- **A small change that leaves every record true:** a typo, a label, a one-line fix. Make it, with a test
  first if behavior changes, and say what you ran. No epic, no playbook, no record. Not sure? Run `related` on
  its nouns. If a record says otherwise, its verb changes it first, on their yes, then its test, then the
  code.
- **"Is EPIC-01 done?"** Run its tests. Three answers: yes, with the proof · not yet, with each ID that
  failed, never ran or is still open · done, but nobody has used it yet.
- **A failing test.** Is the code, the test or the spec wrong? Change a test only when its spec says something
  else.
- **Something broke in a Complete epic.** First a test that shows it, `Failing`, linked `informed-by →` the
  Feedback if a user reported it. On their word ("fix it" is one), reopen the epic and fix it.
- **"Break this down for the devs."** Epics, the tests for every slice, then stop.

"What should we build next?" is Shape's. "Where are we?" and "Are we ready to build?" are Check's. Build stops
at `Complete`: no method ships yet for release, monitoring, runbooks or changelogs. Nor for architecture, API
and data design, or environment setup: ask, write the choice down with Decide, and go on.

**Is there enough to build from?**

- **No active Feature for this ask, or one with no `### Done When`:** stop. Shape writes it first.
- **A `Proposed` spec, or one with little evidence behind it:** plan on it.
- **A `Rejected` or `Superseded` spec:** never build it. Say what replaced it.
- **A Kill Threshold hit that nobody has answered:** fixes only.

## The loop

1. **Orient.** Run `python3 ${CLAUDE_SKILL_DIR}/scripts/sot_graph.py orient --for build`. Take its list for
   Build from the top. Read the open epic, Session State first. Say in two lines where things stand. No git,
   or uncommitted records? Copy `SoT/`, `epics/`, `PRD.md` and `README.md` aside for `delta`.
2. **Pick.** Choose the playbook and state the goal in one sentence with specific IDs. Depth: **quick** (one
   slice, never skipped tests), **standard** (the whole epic), **deep** (every epic and its tests planned
   before the first starts).
3. **Work.** Follow the playbook. Ask only what the records cannot answer.
4. **Write, check, then ask.** Read [graph-protocol.md](graph-protocol.md) before the first write of a
   session. Take IDs from `next-id`, run `check`, fix every error. Twice you need the person's yes: any yes,
   best as one tap on the app's choice prompt (protocol section 8):
   - **"Shall I start?"** Until they say so, the epic stays `Planned` and you write no code. Every epic it
     `depends-on` must be `Complete`, and its `Needs` ready. Show every slice in a line: its specs and tests
     by ID, the evidence behind each spec, and any rule that limits it. Each One-way rule, and each guess (no
     evidence behind it, or 1/5) they have not accepted before, gets its own question. Then: Start the whole
     epic · One slice at a time · Change something · Not now. On their yes, set `In Progress`, write
     `Started`, accept what you showed, and go on without asking between slices. Nobody to ask? Plan it all,
     and put the question in the report.
   - **"Is it done?"** Set `Testing` yourself when only test runs and walk-throughs are left. `Complete` is
     theirs: go through the list in build-loop, then ask. A demo may close untested, marked so.
5. **Save and report.** After every slice, save Session State, say one line, and go on; build-loop lists the
   only reasons to stop. Then run `check` and `delta`, and report, without lines that do not apply:

```
Short answer: <what they asked, in one plain sentence>
Built: <what someone can do now>, for <FEA and UJ IDs>
Passing: <TEST IDs, dated> · Failing: <IDs> · Not run: <IDs, and why>
Graph delta: +N records, +M links
EPIC-NN: <State>; left to do: <slices, IDs>
Spec gaps: <ID>: <what it does not say>, for <Shape | Decide>
Awaiting your review: <proposed IDs>
Next: <the first of the Next Steps, or your question>
Hand-offs: <what, for whom, and the record that holds it>
```

## Ground rules

- **Never guess a spec.** A missing number, message or format is a gap to ask about.
- **A Result comes from a run** in this session, or from what a person says they did. A skipped test is
  `Not run`. "It works" proves nothing: name the TEST IDs. Tell no user they have it before
  `Complete`.
- **Build what a test asks for,** nothing beside it.
- **One epic In Progress per person building.**
- **Only the person cuts.** Never tick a box to look done.
- **Never commit credentials.** Commit (`feat(EPIC-01): …`) or push only when they want it.

## Tools

`scripts/sot_graph.py` never writes: `orient --for build`, `related EPIC-01`, `next-id TEST`, `check [IDs]`,
`delta --since HEAD` (`--against <folder>` for a copy). It does not read code, so nobody checks your
`@implements` and `@verifies` tags but you, with Grep.
