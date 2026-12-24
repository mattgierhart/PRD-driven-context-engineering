# Example session: Explore on a fictional signage project

How Explore behaves on a small project. `before/` is the graph after an earlier problem-framing
session (one Problem claim, two observations, one draft persona). `after/` is the graph after two
Explore runs: writing up three customer interviews, then a quick competitive landscape.

Honesty note: this walkthrough was produced by following the skill files step by step, not
recorded from a live plugin session. The command outputs below are real runs of
`scripts/sot_graph.py` on these folders. Every person, company, and number is invented.

## Run 1: "Write up my three owner interviews"

The person pastes notes from three 20 to 30 minute calls.

**Orient.** Explore runs `orient` and `related "owners update screens weekly"`:

```
Claims, weakest first:
  CFD-001 · Problem · accepted · 2/5 (earned 2) | Small venues with 1–10 screens lose time and
      sales updating signage by hand
      evidence: 2 supporting, 0 contradicting
      next: Would move to 3/5 if three in-segment owners describe a specific recent update
```

It tells the person: the graph has one accepted problem claim at 2/5 from desk research, and its
Next Target is exactly what these interviews can test.

**Pick.** Playbook: mom-test. Depth: standard. Goal: test CFD-001 with three in-segment owners.

**Work and write.** One Interview record per call, each with a goal, verbatim quotes, the bad data
inventory, a tier and a calibrated confidence:

| Record | What happened | Tier | Confidence | Link |
|--------|---------------|------|------------|------|
| CFD-004 | Two-site café owner walks USB sticks to six screens every Monday (90 minutes) and missed two price changes last month | 2, workaround | 3/5, specific past instance | `supports → CFD-001` |
| CFD-005 | Gym owner pays $25 a visit for someone to update three screens | 1, paid | 4/5, instance plus money | `supports → CFD-001` |
| CFD-006 | Single-screen boutique updates from her phone in five minutes: "Honestly it's fine." | 2, workaround that works | 3/5 | `contradicts → CFD-001` |

**Check caught an over-claim.** A first draft raised CFD-001 to 3/5 ("three interviews"). The
check refused it:

```
Check: 1 record(s) · 1 error(s) · 0 warning(s)
  [error] CFD-001 over-claimed: states 3/5 but its linked evidence earns 2/5
          (4 supporting records, 2 at 3/5 or better)
```

Two of the three interviews support the claim and one contradicts it, so the claim stays at 2/5.
No pattern record either: only two interviews share the site-visit behavior, and the threshold is
three.

**Report.**

```
Short answer: mixed. Two owners lose time or money to screen updates; the one-screen shop is fine as it is.
Explored: test CFD-001 with three in-segment owners (mom-test, standard)
Graph delta: +3 records, +4 links; CFD-001 earned confidence 2/5 → 2/5
Strengthened: CFD-001 (CFD-004, CFD-005) · Contradicted: CFD-001 (CFD-006)
New questions: is the pain real for single-screen shops, or only from about three screens up?
Awaiting your review: CFD-004, CFD-005, CFD-006
Out of date: CFD-001 still says "no interviews yet". May I write "two public observations and two interviews;
a third owner disagrees"?
Next: one more interview with an owner who runs 3+ screens, asking about their last missed update
Hand-offs: none yet. If you agree, I will write a narrower claim ("venues with 3 to 10 screens")
that supersedes CFD-001; changing an accepted claim's meaning needs your OK.
Accept all · Accept some · Change something · Not now
```

## Run 2: "Who do we compete with?" (quick)

**Orient** shows CFD-001 contested and the three new interviews. **Pick:** competitive-landscape,
quick depth (adjacent tools skipped and said so).

**Current behavior first.** Pulled from CFD-004 to CFD-006 before any competitor search: weekly USB
rounds, paid help, or slides on a streaming stick.

**Write.** Four Competitor records and two claims:

- CFD-007 Chainboard (direct): ten-screen minimum; seven of eleven low-star reviews cite it or the setup time.
- CFD-008 Tillboard (direct): only works with its own point-of-sale system.
- CFD-009 Slides on a streaming stick (workaround): `derived-from → CFD-006`.
- CFD-010 Doing nothing (do-nothing): 90 minutes a week or $100 a month, from CFD-004 and CFD-005.
- CFD-011 Landscape: multi-screen small venues fall between free DIY and chain-priced tools.
- CFD-012 Hypothesis: beat Chainboard on time to update for venues with 3 to 10 screens; kill if
  fewer than 3 of 10 owners take a paid pilot within 30 days.

**Check** flags the landscape as incomplete, which quick depth accepted on purpose:

```
Check: 13 records · 0 error(s) · 1 warning(s)
  [warn] CFD-011 landscape-quota: below the discovery minimum: direct 2/3, adjacent 0/2
         (or say why fewer exist in a **Coverage Note:** field)
```

**Delta for both runs** (`delta --against before`):

```
Graph delta against examples/signage/before: +9 records, -0, 0 changed, +19 links, -0 links
```

**Report hand-off for Decide:** consider a positioning rule "never require a screen minimum"
(from CFD-007). Explore does not write rules.

## What to look at

- `related CFD-001 --depth 2` on `after/` shows the claim with its two supporting interviews, the
  contradicting one, and what each of those links to next.
- `orient` on `after/` lists the weakest claims with their Next Targets, which is where the next
  Explore run should start.
