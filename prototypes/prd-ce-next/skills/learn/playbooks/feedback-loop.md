# Playbook: feedback loop

Turn one thing a user said or did into one record, get it to the right verb, and make sure the user hears
back. It ends in a `Feedback` record with a `Disposition`, or in nothing.

Numbers marked † are uncalibrated working numbers with no source.

## Contents

1. Read first
2. Questions, in order
3. How bad, and how fast
4. Who gets it next
5. One voice, or several
6. Close the loop
7. Tripwires
8. What to write
9. Worked example

## 1. Read first

| What came in | Record |
|---|---|
| Someone using the release, or hurt by it, said or did it, in a talk we had not arranged | Feedback, here |
| A conversation we arranged, with a goal | Interview, with Explore |
| Anything from someone not using it, a big buyer's offer included | Observation, with Explore |
| A value for a metric on file | Reading: [metric-readings](metric-readings.md) |

Then run `related` on what happened. The same person about the same thing: add the date and their words to
that record. Someone else: a new one.

## 2. Questions, in order

Words first, because the rest is read off them. Then harm, because it cannot wait. Look up 6 to 8 in the graph.

1. **"What exactly did they say or do, when, and how did it reach you?"** Paste the words as they are, with
   `[name]` for a personal detail.
2. **"Was anybody hurt, or could they be? Is anyone losing data or money, seeing what they should not, or
   unable to do what they came for?"** Yes: section 3 now, the rest after.
3. **"What did they expect, and what happened instead?"** The gap is the finding.
4. **"What did it cost them, and what did they do about it?"** This sets the tier: they paid to get round it,
   1; built a way round it, 2; named the cost, 3; only complained, 4. Good news: they paid more, 1; you saw
   them do it, 2; they told you, 3.
5. **"Who are they, and since when have they used it?"**
6. **"Can it already do this?"**
7. **"Who else has said this?"** Count people, not messages.
8. **"Which record does it confirm or break?"** A claim, a feature's Done When, a rule's Review Trigger.
9. **"Who gets it next?"** Section 4.
10. **"Who tells them, and by when?"** One person, one day.

<!-- MATT: a message that sounded small and was not, and what gave it away -->

## 3. How bad, and how fast

Harm decides; count only breaks ties. One report of lost data is Critical. Anger is not harm: ask what they lost.

| Severity | It means | They hear back |
|---|---|---|
| Critical | Somebody hurt, or could be; lost data; a security hole; a core journey blocked | Within 4 hours† |
| High | A main feature hurt, or revenue at risk | Within 24 hours† |
| Medium | It got worse, and there is a way round it | Weekly review |
| Low | An edge case, a small annoyance | Weekly review |

**Critical: first say what stops the harm now** ("take the screen down"). Then draft a warning to everybody else
it could hit; the person sends it. The fix is Build's: write at once `Severity: Critical`, `Disposition: Build` and
who was warned. Write `Severity` for any harm: the scripts sort by it.

One person sorts the inbox: daily in the first week, then weekly†, every `Watch` included.

## 4. Who gets it next

| What it is | Sounds like | `Disposition` |
|---|---|---|
| A defect | "Broken", "error", "doesn't work" | Build, naming the Done When it breaks |
| Too slow | "Slow", "takes forever", "timeout" | Build. If a metric covers it, take a Reading too |
| Lost or confused | "Can't find", "confusing", "expected X but got Y" | Shape, for the journey step where it went wrong |
| Something missing | "Wish it could", "need to", "missing" | Explore, for the job underneath. Shape only when a claim at 2/5 or better already says it |
| It breaks an accepted rule, or fires its Review Trigger | | Decide |
| Praise that says what they got | "Saved me my Monday" | Closed, once thanked |
| Nothing to do yet | | Watch, and in brackets what would change that |
| We will not do it | | Won't Fix, on the person's word, with the reason |

- **A disposition is a hand-off, not a promise.** `Build` means "this may be broken", never "add this".
- **A request is their solution.** Ask "What would that let you do?" and record the job. Write no feature,
  even when the person tells you to add it: say who gets it and what would change that.
- **A question that keeps coming back** may need clearer words, not a feature.

## 5. One voice, or several

- **One person with three tickets is one person.**
- **A need under it:** write an Opportunity ([continuous-discovery](continuous-discovery.md)), at 1/5 for one
  person. **Three different people**† make it a theme. Say "3 owners in 2 weeks", never "trending".
- **Before you patch the same thing twice,** ask what is behind it. Was the spec clear? Did a real user see
  it before release? Was it tried on a real phone? Does anyone know it exists?
- **What people do without telling you** (clicking again and again, leaving halfway) is Channel `Usage`: go
  and look at that step. A feature they stopped using needs a conversation, through Explore.
- **NPS, ratings and surveys** are tier 3 at best, and have no target here. Give the unhappy and the silent
  too: "7 of 11 said 9 or 10, 3 said 6 or less, 20 never answered". Write a record only for a row that says what
  someone did, lost or needs.
- **Praise is not evidence of use.** "Love it" gets thanks and no record. A yes to a leading question ("Would
  you like…?") counts for nothing.

## 6. Close the loop

Draft the reply for the person to send: what we understood, what happens next, when they will hear again.
Promise nothing that nobody has decided. A no gets a reply too.

When `orient` says "Fixed, TEST-005 is Passing", ask first: **"Do they have the new version?"** A passing test is
no release. Then draft that message, and one to everybody you warned: try it. Once sent, set
`Closed`, with the date and how it ended in brackets.

**`Closed` and Won't Fix need their yes.** Ask with the app's choice prompt (protocol section 8): "Sent, close
it", "Not yet", "Change the reply"; or "Won't fix, because…", "Keep watching". If they cannot answer now, leave it
open, with the question in the report.

<!-- MATT: how you tell a user no and keep them -->

## 7. Tripwires

- **One-message roadmap:** an angry customer, and a feature by Friday. Reply today, log it, hand over the job.
- **Feedback graveyard:** collected, never acted on. Nothing goes without a Disposition.
- **No closing loop:** users never hear back. Critical and High first, then the oldest.
- **Volume or anecdote:** "We got 500 tickets", "One user said…". How many different people, and how bad?
- **Building in silence:** features ship, nobody looks. Ask two users about the last time they used it.
- **Only negative:** nothing good on file. Ask what they got done with it, and log that.

## 8. What to write

- **The statement:** what they expected, what happened. **`### Evidence`:** their words, names replaced.
- **`Channel`:** In-app, Support, Community, Survey, Direct (a text to you, too), Usage. The tool's
  name goes in `Source`.
- **Links:** `supports →` or `contradicts →` the claim it bears on. A defect always `informs →` its feature, or
  `open-fault` misses it. None fits: `check` warns, rightly.
- **It contradicts a claim?** `related` on that claim lists the accepted rules and decisions resting on it. Name each
  for Decide: does it still hold? Change none.
- **Leave out** how we work, whose fault it was, and which file to change.

## 9. Worked example

Fictional, on `examples/signage/after`.

```markdown
## CFD-016 | A gym's stick went offline and the screen showed last week's classes

- **Type:** Feedback
- **Status:** Proposed
- **Confidence:** 3/5 (one owner, one named day)
- **Next Target:** Would move to 4/5 if he shows what the wrong classes cost him
- **Source:** Gym owner in the pilot, text message to the founder, 2027-02-09
- **Evidence Tier:** 4
- **Channel:** Direct
- **Disposition:** Build (did the phone list this screen as behind, as FEA-001 says it must?)

### Statement

He expected this week's classes. The stick lost its network over the weekend and the screen kept its last
page, as FEA-003 says it should, so members read last week's. One of them told him on Tuesday.

### Evidence

> "Had to hear it from a MEMBER. You need to build me proper alerts."

### Relationships

- `contradicts → CFD-014`
- `informs → FEA-001, FEA-003`

## CFD-017 | A café owner lets a shift lead publish with her own login

- **Type:** Feedback
- **Status:** Proposed
- **Confidence:** 3/5 (one owner, what she did last week)
- **Next Target:** Would move to 4/5 if she pays someone or buys something to get around it
- **Source:** Café owner in the pilot, two sites, support call, 2027-02-16
- **Evidence Tier:** 2 (workaround: a shared login)
- **Channel:** Support
- **Disposition:** Explore (what does the shift lead have to be able to do?)

### Statement

She called about a forgotten password. Her shift lead had been changing the menu with it, because the
owner is not in when the soup runs out.

### Relationships

- `supports → CFD-018`
```

Nobody wrote "alerts" as a feature. `check` warns `open-fault` on CFD-016 until Build has a test that shows it. If the
phone did list the gym's screen, that is no defect: it goes to Shape. CFD-018 came later.
