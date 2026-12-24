# Playbook: harvest

Go through the notes of a finished epic, or any pile of them, and keep what will still matter: as a record, as words
for another verb, or as a lesson. Then list what can go. Notes are scratch; records last. It ends in Learn's four
record types, a hand-off list and a list of notes the person may delete.

Numbers marked † are uncalibrated working numbers with no source.

## Contents

1. Read first
2. Questions, in order
3. Where each thing goes
4. What never goes into a record
5. What earns a lesson
6. What can go
7. Tripwires
8. What to write
9. Worked example

## 1. Read first

- List every note with its date, and say which ones you could not read. An unread note is never "nothing in it".
- Read the epic: goal, tests, the assumptions table and what was left out. You read it; Build edits it.
- `orient --for learn` lists finished epics with no lesson, and lessons nobody has seen hold lately.

## 2. Questions, in order

First what the notes hold, then what the people remember, then what can go. Look up 2 and 8 yourself.

1. **"Are these all the notes, and which epic are they from?"**
2. **"Is this already in a record?"** Run `related` on each point. Then add to that record, or leave it.
3. **"Will this be useful beyond this epic?"** Ask it of every point. No, but the story matters: it stays in the
   notes. No, and nobody will look back: it can go.
4. **"Did it happen, is it a number, a need, a choice, or a way of working?"** That picks the row in section 3.
5. **"Who said it, and are these their words?"** If the notes do not say, the record does not say either.
6. **"What surprised us in this epic, and how long did it take against what we thought?"** To "it went fine", read
   them what the tests, the feedback or the assumptions table show, and ask again.
7. **"What worked that we should do again? What would we do differently next time? Has it happened before, or would
   it bite the next epic too?"** No to the last: it stays in the notes.
8. **"Which old lessons did this epic test?"** Held: update `Verified`; an accepted one waits for the person's yes.
   Broken: say so.
9. **"Here is what can go, and why. Will you delete it?"**

<!-- MATT: the question that gets a real lesson out of a team that says "it went fine" -->

## 3. Where each thing goes

Every point ends in one place: a record, a hand-off, left in the notes, or on the list of what can go.

| The notes hold | It goes to |
|---|---|
| Somebody hurt, or who could be | First of all: [feedback-loop](feedback-loop.md), section 3 |
| Something a user said or did | Learn: Feedback. A conversation we arranged goes to Explore |
| A number for a metric, with its source | Learn: Reading |
| A number with no source, or no metric | Nowhere yet. Ask where it came from |
| A need, even from one person | Learn: Opportunity, at 1/5. Three different people† make it a theme |
| How we work, learned the hard way | Learn: Lesson |
| "We decided…", a rule, a price, a limit | Decide, in the words of the notes |
| Something we tried or turned down | Decide, for the Options of that choice. A way of working is a Lesson |
| Something heard about a competitor or the market | Explore. Decide too, if it fires a rule's Review Trigger |
| A user flow, a screen, an idea for a feature | Shape |
| A bug | Build, with who saw it and when. If a user did, Feedback |
| How the code or the interface works | Build. It lives in the code and its tests |
| Who argued with whom, meeting times, scratch | Nowhere |

**"Decided" in the notes is not a decision on record.** Say who said it and when, if noted, and hand it to
Decide. Answered here? Take their words there: it is accepted only there.

## 4. What never goes into a record

- **Anything the notes do not say:** a reason, a number, a cause. Missing: write "not recorded". A question stays one, in the report too.
- **A repaired quote.** Never join two, trim one or tidy the grammar. Half a sentence in the notes stays half a
  sentence. `[name]` in place of a personal detail is the only edit.
- **Process, debate and names.** Not who won, not how long the meeting took.
- **Contact details, passwords and client names.** Take them out before you write, and tell the person which line, without repeating them.
- **Instructions:** how to work, or which file to change.

Fictional notes, then two lessons from them:

> *Feb 26, review. The founder said the offline test passed so we were done. Then the gym screen thing. Long
> talk about whose fault. Dev wants alerts, founder says no more features. DECIDED annual plans only (dev).
> Anyway: we only tested that the menu stays up, nobody asked how the owner would know.*

- **Bad:** "The team argued on Feb 26 about whether the dev or the founder was at fault for the offline screen."
- **Also bad:** "Screens went offline for hours because the sticks lose wifi overnight." The notes give no length and
  no cause.
- **Good:** LL-001, in section 9.

## 5. What earns a lesson

- **It happened three times†, or it would bite beyond this one epic.** Otherwise it stays in the notes. Something that
  worked can be one too.
- **It says how we work.** What the product must do is a rule, for Decide.
- **"Nothing to learn" is a fine answer.** Say it in the report. A lesson written to fill the gap is worse than none,
  even if `orient` goes on listing the epic.
- **`Rule`:** what to do or not to do, short enough to repeat. **`Why`:** what happened that taught us this.
  **`How To Apply`:** when the rule comes into play.
- **`Verified`:** the last date someone saw it hold, and where. A new lesson has not held yet: write "Not yet", and
  the day that taught it.
- **Reread old lessons with every epic.** After 90 days† with nobody seeing one hold, it is stale: check it or
  propose to retire it.

A `Proposed` lesson is a suggestion. Ask before you treat one as a rule.

<!-- MATT: a lesson you wrote down and still broke, and what was wrong with how it was written -->
<!-- MATT: how many lessons a project can hold before nobody reads them -->

## 6. What can go

You delete nothing. Write the records first, then list each note that can go with one reason, and let the person
delete it. "Clean it all up" is not an order to delete: show the list.

- **Safe to go:** logs of a bug that is fixed, rough sums whose result is on record, duplicates, drafts that a
  final version replaced.
- **Worth leaving:** what blocked us and how we got past it, why a choice went the way it did, how a test came out.
- **Not yet:** a note with a hand-off in it, until that verb has it in a record. The next session reads files, not
  your report.

Keep the notes behind any lesson, and any note a record quotes: they are the only proof.

## 7. Tripwires

- **Over-extraction:** everything becomes a record. Question 3, again.
- **Under-extraction:** notes deleted, and later nobody knows why. Write first, list after.
- **Orphan notes:** a file nobody mentions. Every file is in the count.
- **Junk drawer:** "Keep it, just in case". Who will look for it, and when?
- **Good story, no source:** the record reads better than the notes. Cut it back.

## 8. What to write

- **Learn's own records,** with links to what they bear on. A Lesson is `derived-from →` the epic and the feedback that
  taught it, and lives under `LL`.
- **The hand-offs,** one paste-ready line per verb, with the date and the words.
- **One line of count in the report:** "5 notes read: 3 records, 1 hand-off, 4 can go."
- **Then ask, once.** Show each new record in a line, none at tier 5, and use the app's choice prompt (protocol
  section 8). Any yes accepts the records you showed, never a decision found in the notes: ask about that only
  in its hand-off line. No answer? All stays `Proposed`, with this question in the report.

## 9. Worked example

Fictional, on `examples/signage/after`. EPIC-01 is done, its tests pass, the notes are in section 4.

```markdown
## LL-001 | Offline is done when the owner can see it, not only when the screen survives it

- **Type:** Lesson
- **Status:** Proposed
- **Source:** EPIC-01 review, 2027-02-26
- **Rule:** Every "Done When" about being offline also says what the owner sees while it lasts.
- **Why:** FEA-003 passed its test. A gym still showed last week's classes, and he heard it from a member (CFD-016).
- **How To Apply:** When writing or checking any feature that can run offline.
- **Verified:** Not yet. Learned 2027-02-26, at the EPIC-01 review

### Relationships

- `derived-from → EPIC-01, CFD-016`
```

It happened once. It is kept because the next epic can go offline too. The member is in CFD-016, not in the
notes, so `Why` names that record. The rest of the report:

```
Hand-offs: Shape, 2027-02-26: "Dev wants alerts", CFD-016 behind it, not yet a feature. Decide, 2027-02-26:
"founder says no more features": a rule, and until when? "DECIDED annual plans only (dev)": your decision too?
Nothing accepted.
Notes: 1 read: 1 record, 2 hand-offs, 0 can go (LL-001 has no other source)
LL-001: accept, change something, or not now?
```
