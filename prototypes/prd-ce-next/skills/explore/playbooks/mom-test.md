# Playbook: Mom Test interviews

Prepare, run, and write up customer conversations that produce evidence instead of politeness.
Based on Rob Fitzpatrick's *The Mom Test* (2013): people lie to spare your feelings, so ask about
their life and their past, not your idea and their future.

## Contents

1. The three rules
2. Prepare: one goal, five to seven questions
3. Run: what to do in the room
4. Write up within four hours
5. Score each interview
6. Promote patterns across interviews
7. Tripwires and quality gates
8. What to write

## 1. The three rules

1. **Talk about their life, not your idea.**
2. **Ask about specifics in the past, not opinions about the future.** "Last time you faced X,
   what did you do?" beats "Would you use a tool that does Y?"
3. **Talk less than 30% of the time.** Over 40% means you are pitching, not learning.

## 2. Prepare: one goal, five to seven questions

Start from the graph. Run `related` on the claim under test and read its Next Target: that is
usually the interview goal. Every interview tests **one** thing. Write the goal at the top.

| Goal type | Example |
|-----------|---------|
| Confirm the problem exists | Do owners with 1 to 10 screens actually struggle to update them? |
| Test an assumption | Do owners change prices often enough for this to matter? |
| Map the workaround | How do they update screens today, step by step? |
| Quantify the pain | What does an update cost them in time or missed sales? |

Five to seven questions fill a 25 to 30 minute conversation and leave room to follow threads.
Rewrite every hypothetical into a past-behavior question:

| Bad question | Better |
|--------------|--------|
| "Would you use a pricing wizard?" | "Walk me through how you picked your plan when you signed up." |
| "Is analytics important to you?" | "Tell me about the last time you looked at your numbers." |
| "What features do you wish we had?" | "Tell me about the last time the tool didn't do what you needed." |
| "How do you feel about X?" | "Tell me about the last time X came up at work." |

Pick interviewees inside the target segment. Out-of-segment conversations are useful context but
weigh less. On the record, note `in segment:` yes, no, or which part nobody asked about.

## 3. Run: what to do in the room

- **Open** in two sentences: who you are, why you are talking, no pitch.
- **Ask the past-behavior questions** and follow the threads that carry energy.
- **Probe whenever they generalize:** "When was that, specifically?" · "What did it cost you, in
  time or money?" · "What did you do next?"
- **Sort what you hear as you go:**

| Bad data | Sounds like | Response |
|----------|-------------|----------|
| Compliment | "That sounds awesome!" | Smile and move on. Never count it. |
| Fluff | "I usually…", "I would probably…" | Anchor it: "When did you last do that?" |
| Idea | "You should add X" | Note it, then ask "What would X let you do?" to find the job underneath |

- **If they ask what you are building,** answer in one sentence and turn back to them.

## 4. Write up within four hours

Memory decays fast. Write the Interview record the same day, from notes or a transcript. If the
person hands you a transcript or notes, write the record from them; never fill gaps from memory or
imagination. Capture: verbatim quotes, each specific past instance with when, what, and cost, the
workarounds and what they spend on them, and the bad data inventory (even when empty).

If facts are missing, or all they bring is "they love it", ask now for the one or two that could move the
claim's score, and for no more in the whole reply: the last time it happened, then whether they are in the
segment. Note the rest as not captured.

## 5. Score each interview

Confidence for one interview's data, on the protocol's scale for evidence (section 4):

| Score | Sounds like |
|-------|-------------|
| 2/5 | "I sometimes have this problem" |
| 3/5 | "Last Tuesday I spent two hours doing X" |
| 4/5 | "I pay $30 a month for a tool that almost does this" |

5/5 takes more than a quote: commitment beats talk.

Tier follows the strongest signal: money is tier 1, a workaround tier 2, a costed complaint tier 3.

## 6. Promote patterns across interviews

After each interview, run `related` on its key behavior. When **three or more** interviews describe
the same specific behavior, write a `Pattern` claim `supported-by` those interviews, and link the
pattern to the claim it bears on. After a cohort of five to eight interviews, report: which
patterns crossed the threshold, which claims were contradicted, what surfaced that nobody expected,
and who to talk to next.

## 7. Tripwires and quality gates

| Trap | Signal | Fix |
|------|--------|-----|
| Pitching as interviewing | You talked over 40% of the time | Ask, then let silence work |
| Future hypotheticals | "Would you use…" | Rewrite as past behavior |
| Compliments counted as data | "Five people said it sounds great" | Compliments are not data |
| Feature requests as opportunities | "They asked for dark mode" | Find the job: late-night use, eye strain |
| No specifics probe | The call ended without one "when, specifically?" | Make the probe a habit |
| Writing up days later | Friday call, Monday notes | Same day, within four hours |
| No goal | "Just talking to users" | One claim or assumption per interview |
| Everyone outside the segment | Strong patterns, wrong people | In-segment interviews dominate |

Before writing each Interview record, confirm: the goal was stated first, questions were past
behavior, you talked under 30%, at least one specifics probe happened, the bad data inventory
exists, and the write-up is within four hours. If one of these did not happen, still write the record,
and say in it which one: "the founder talked for half the call".

## 8. What to write

- **One `Interview` record per conversation:** `Goal`, `Source` (who, role, segment, length, date;
  use a first name or a code, never contact details), `Evidence Tier`, `Confidence` with basis,
  `Next Target`, a `### Statement` of the specific past instances, `### Evidence` with quotes,
  `### Bad Data` (compliments, fluff, ideas with the job underneath), and relationships:
  `supports →` or `contradicts →` the claim under test, and `informs →` a persona only when this person
  fits it. If they do not, say so.
- **When the graph already holds this story second-hand,** say from the founder on the day before, the
  Interview `supersedes →` that record (protocol section 7, case 5).
- **A `Pattern` claim** when three or more interviews share a specific behavior.
- **Do not raise the claim under test** past what `check` says its evidence earns. If the claim's own words
  are now out of date ("no interviews yet"), quote the line and offer the new one.
