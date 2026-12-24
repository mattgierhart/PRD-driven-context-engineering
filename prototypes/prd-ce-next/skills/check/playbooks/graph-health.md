# Playbook: graph health

Find what is broken, weak or out of date in the records, what to fix first, and who fixes it. An invented
4/5 is worse than an honest 1/5, because later choices read it and believe it. Use this between moves or
after a burst of new records. Numbers marked * are working numbers, uncalibrated.

## Contents

1. Read first
2. Questions to ask, in order
3. What to fix first
4. Findings, and who fixes them
5. Read for what no script can see
6. Tripwires
7. What good looks like
8. What to write
9. Worked example

## 1. Read first

1. `verdict.py --all`: every finding, ranked.
2. `sot_graph.py orient --for check`: old claims, claims with no date, and what waits for review.
   `--stale-days 30` moves the line.
3. `sot_graph.py related <ID>` on the first two items and the weakest point. If one earns or borrows more
   than it states, its next target may be met already. Do not send them to do that work again.
4. `sot_graph.py related "<two or three key words>"`, starting from the claim with the most evidence, to find
   look-alikes. Open them.

## 2. Questions to ask, in order

Structure first, then meaning, then confidence: a broken link makes the confidence number wrong too.

1. **"What do you need these records for right now?"** Clean that part. The rest can wait.
2. **For each orphan: "What informed this? What will it inform?"** No answer to either: propose rejecting it.
3. **For each look-alike: "Does an existing record already say this?"**
4. **For each conflict: "Where does each one hold, and which wins where they overlap?"**
5. **For each over-claim or stale target: "What's the highest evidence supporting this right now? What
   would move it to the next confidence level?"**

## 3. What to fix first

- **Errors before warnings**, text nobody could read first, then what the most active records rest on.
  The script ranks this way.
- **Look one step down.** When several findings share a record, fix that record.
- **Name three.** Give the rest as a count.

<!-- MATT: when you have ten minutes for this, what you look at and what you skip -->

## 4. Findings, and who fixes them

If the last column names no verb, it is the one that writes the record. The script prints it.

| Group | Usually means | The fix, and who |
|-------|---------------|------------------|
| Text no script could read: a file in a subfolder, an odd heading, a block that never closes | A record nobody can see | Repair it first; it may change every other finding |
| Broken link, or one ID used twice | A typo, or two people numbering at once | Correct the link; give the newer record the next free ID |
| Unknown link word | An older link word | `driven-by` is now `informed-by` or `constrains`; `uses` is `requires` or `depends-on`; `validated-by` is `verifies`, written from the test |
| Orphan | Newly added, or nobody needed it | New ones may stand for now. Otherwise link it, say why it stands alone, or reject it |
| Feature with no reason | Someone wanted it | Link the claim behind it, or cut it. Shape |
| Over-claimed | A hope written as evidence | Find better evidence, or lower the number |
| No Source or Next Target | Confidence with no path | "What would move this up one?" |
| A field that says TBD, or is there twice | Someone meant to come back | Write the answer, or how you will find out |
| Thin landscape | Someone stopped looking early | Record the missing rivals (direct: same problem, same people; adjacent: a nearby tool they already pay for), or say why there are no more in its `Coverage Note`. Explore |
| Accepted, but nobody signed | An agent or a hurried person set it | Ask who decided, when, and in what words. No answer: back to Proposed. Decide |
| One-way choice on 2/5 | A bet nobody can undo | Stronger evidence, or a version you can undo. Decide |
| Rests on a retired record | The ground moved, the record did not | Link what replaced it, or drop the link |
| Conflict | Two records, no stated scope | See section 5. Decide |
| Replaced, but still active | The new record is accepted and the old one is still active | Set the old one to Superseded. If the new one is only Proposed, leave both |
| Contested | More evidence against than for | Split the claim by who it is true for, lower it, or reject it. Explore |
| Stale Next Target | The work never happened | Do the work, change the target, or drop the claim |
| Next Target already met | Good news nobody wrote down | Ask whether to raise it |

**An orphan is a question, not a defect.** It is linked after all; or exempt, such as a rule about the
team's own setup; or unexplained. Only the third needs work.

**Changing a record is not rewriting it.** When the substance changes, its verb opens a new record that
supersedes the old one. Nobody deletes a record to clear a finding, or uses its ID again.

<!-- MATT: an orphan you keep on purpose, and how you mark it -->

## 5. Read for what no script can see

The script reads links and numbers, not meaning. What you notice is a question.

- **Duplicates by meaning.** Two people who say the same thing are two evidence records: keep both. The
  same call or review written up twice is one. Two claims that say one thing: keep one, link the other's
  evidence to it, and propose retiring the other.
- **Evidence scored too high.** Compare each score with [section 4 of the protocol](../graph-protocol.md).
  A complaint in a review is 2/5.
- **Hidden conflicts.** Look where rules govern the same feature, metrics chase one outcome with
  different targets, or two interfaces touch the same thing. "Free tier: 100 calls a day" and "Premium:
  unlimited" agree, until one of them says "all users".
- **Reasons that run backwards.** A decision never counts as evidence for the claim it came from.

| How to settle a conflict | When |
|--------------------------|------|
| Scope it: add the condition to each | Both are right, for different people or plans |
| One wins: supersede the other | One is simply out of date |
| Merge: one new rule replaces both | They are halves of one idea |

Write the reason in the record that stays. Until it is settled, the two link with `conflicts-with`, and
the finding stays.

| Last dated | Treat it as |
|------------|-------------|
| Under 30 days ago* | Current |
| 30 to 90 days ago* | Review before anything new depends on it |
| Over 90 days ago* | History. Check it against today first |

Stale does not mean wrong. Judge age by the date in the record, never the file's. The script ages claims
only, so read the dates on prices, rules and features yourself. When a Kill Criteria date has passed, ask
first: "Did we run this test?"

<!-- MATT: how old is too old for a customer claim, a price, and a technical choice -->
<!-- MATT: two rules that looked fine alone and broke together, and how you scoped them -->

## 6. Tripwires

| Trap | Sounds like | Fix |
|------|-------------|-----|
| Padding | One insight split into five thin records; links between things that are not related | "Raise evidence tier, not entry volume" |
| One source counted twice | Three records, all from the same call | Count people, not records. The script does not |
| Lowering a number to get green | "Just make it 2/5 so it passes" | Lower it because that is what the evidence earns, and say so |
| Linking to silence an orphan | "Point it at something" | If no link is true, reject the record |
| Replacing a claim, losing the evidence against it | "I rewrote it, so that's sorted" | Link that evidence, or say why it no longer applies |

Before you praise a cleaner graph, ask whether the evidence got better or the list only got shorter:

> If I swapped in a wildly different artifact here, would this score change for a genuine quality
> reason, or only because I padded the inputs?

If only padding moved it: "The number goes green; the knowledge graph is now noisier, not richer."

## 7. What good looks like

- Every claim leads back to someone who said it or a number someone can check.
- What changed is replaced in the open, not overwritten.

## 8. What to write

Nothing. Give the person three fixes, each with its record, action and verb. A conflict goes to Decide as
a choice in one sentence, not a merged record.

## 9. Worked example

Fictional, on `examples/signage/after`, a graph of 13 records.

```
WARN: the whole graph. Fix this before you lean on it.
Why: CFD-011, the landscape, has 2 of 3 direct rivals and 0 of 2 adjacent ones.
Fix first: record the missing rivals, or say why there are no more → Explore
Weakest point: 1/5 on PER-001, a persona whose evidence already earns 2/5: ask whether to raise it. In
the research itself: 2/5 on CFD-001, CFD-011, CFD-012

For you to judge: CFD-006 contradicts CFD-001. She has one screen and says updating is easy; the claim
covers 1 to 10 screens. Should it start at 3?
Waiting for your yes or no: 10 of 13.
Nothing was changed.
```

Four records support CFD-001 and one is against, so the script did not warn. Reading them showed that the
claim is too wide. If the person agrees, Explore narrows it in a new record that supersedes CFD-001 and
still links CFD-006.
