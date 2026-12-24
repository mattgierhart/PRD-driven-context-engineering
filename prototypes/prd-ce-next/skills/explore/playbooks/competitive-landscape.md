# Playbook: competitive landscape

Map what people use today to solve the problem, including spreadsheets, hired help, and doing
nothing, then find where those options leave a gap you can prove. Run it after a Problem claim
exists; the landscape is always relative to a problem.

## Contents

1. Current behavior first
2. Four kinds of competition
3. Questions to ask
4. Research moves
5. Gap analysis
6. The 1% better hypothesis
7. Tripwires and what good looks like
8. What to write

## 1. Current behavior first

Before searching for a single competitor, write down what target users do today: the steps, the
tools, the time, the money. Pull it from existing Interview and Observation records with
`related`. Doing this first prevents solution bias from competitor feature lists, surfaces the
workarounds that software-only searches miss, and sets the true baseline for any "better" claim.

## 2. Four kinds of competition

| Category | Meaning | Minimum | How to find it |
|----------|---------|---------|----------------|
| Direct | Same problem, same segment | 3, or say why fewer exist | "[problem] software", review sites, "[name] alternatives" |
| Adjacent | Related problem; a bigger tool with this as a feature | 2 | Platforms the segment already pays for; steps before and after the workflow |
| Workaround | Spreadsheets, templates, scripts, hired help | 1 | "How I [task]" threads; template marketplaces; freelance listings |
| Do-nothing | Accepting the pain | 1, with its cost | Why hasn't this been solved? What would trigger action? |

**"We have no competitors" is almost always false.** Clone the workaround: the spreadsheet,
the Notion template with thousands of downloads, the freelancer charging $40 an hour. Those are the
real competition, and their price is your first willingness-to-pay signal.

## 3. Questions to ask

1. "When this last happened, what did they use or do?" (current behavior, before any names)
2. "What else did they try, and why did they stop?" (churned alternatives are gap evidence)
3. "What do they pay for today that touches this?" (adjacent tools and budget)
4. "What happens if they do nothing for another year?" (the do-nothing cost and its trigger)
5. "Which one alternative would they compare us to first?" (the anchor for the 1% claim)

## 4. Research moves

- **Review mining.** Read 2 and 3 star reviews of each direct competitor: they name the specific
  missing piece without the noise of rage reviews. Record repeated themes with counts.
- **Churn signals.** Search "[competitor] alternative" and "switching from [competitor]" for why
  people leave.
- **Template marketplaces.** Download counts on "[task] template" listings size the workaround
  market; comments list what the template cannot do.
- **Freelance rates.** What people pay a person to do the task by hand prices the problem.
- **Roadmaps and changelogs.** What competitors are building next tells you which gap will close.
- **Pricing pages.** Note the tier where each key feature unlocks; artificial limits on low tiers
  are often the gap a smaller segment feels.

Write one `Competitor` record per alternative, with its source links. Run `related` first: framing the
problem may have recorded a rival already, and that record only needs its `part-of →` link.

## 5. Gap analysis

Look for segments the options serve badly. Rank the signal:

| Signal | Strength |
|--------|----------|
| People paying for a tool and complaining about it | Strongest |
| People building workarounds | Strong |
| People asking for a solution in communities | Weak |
| No visible demand | Caution: maybe there is no problem |

Compare features only where it matters: table stakes everyone has, the one to three features that
would differentiate, and the pricing tier where each unlocks. More than about 12 rows is noise.
Name the intentional gaps too: what you will not build, and why.

## 6. The 1% better hypothesis

Not "10x better". One provable claim against one named alternative for one segment:

> We can be better than **[alternative]** at **[specific, measurable thing]** for **[segment]**,
> because **[why the gap exists]**. Evidence: **[record IDs]**. Risk: **[what would kill it]**.
> Test within 30 days by **[how]**. Kill if **[criterion]**.

## 7. Tripwires and what good looks like

| Trap | Signal | Fix |
|------|--------|-----|
| Competitor-first thinking | Started from feature lists | Write current behavior first |
| False uniqueness | "No competitors" | Add workarounds and adjacent tools |
| Feature bloat | A 20-row matrix | Keep the differentiators |
| Vague gap | "Better UX" | Quote the specific complaint |
| 10x claims | "Ten times better than X" | Start with one provable 1% claim |
| Software-only list | No spreadsheets, no hired help | Include the workarounds |

Good looks like: current behavior written first, at least three direct competitors with records
(or a reason), at least one gap backed by tier 1 or 2 evidence, and a 1% hypothesis you can test in
under 30 days with ten people you can actually reach.

## 8. What to write

- **One `Competitor` record per alternative:** `Category`, who it serves, pricing and the tier
  where key features unlock, weakness signals with quotes and counts, `Evidence Tier` (public
  reviews and pricing pages are usually tier 3 to 4; observed paid use is tier 1), and
  `part-of →` the Landscape record.
- **A workaround or a do-nothing often comes from an Interview already on file.** Name the Interview in
  `Source`, and do not link the Competitor `supports →` a claim: the Interview already counts there.
- **One `Landscape` claim** summarizing current behavior, the categories, and the primary gap,
  `supported-by →` its evidence, `derived-from →` the Problem claim (only a Pattern supports another claim).
  `check` warns while a category is under its minimum, unless a
  `Coverage Note` field says why fewer exist. Never pad the count with one-line rivals.
- **One `Hypothesis` claim** for the 1% bet with `Kill Criteria`, `supported-by →` the gap
  evidence. Public research rarely earns more than 2/5; the Next Target is usually three prospects.
- **Hand-off, not a write:** if the landscape implies a positioning rule ("never price per
  screen"), put it in the report for Decide. Explore does not write rules.
