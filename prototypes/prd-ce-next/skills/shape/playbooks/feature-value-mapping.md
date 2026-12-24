# Playbook: feature value mapping

Take everything somebody would like to build and find the few features that earn a place: why each one
exists, how much it matters, and what stays out. Run it once there is a Value and a metric. It ends in
`Feature` records, and those records are the scope.

Numbers marked † are working numbers, uncalibrated: no source stands behind them. Crossing one means
"look again".

## Contents

1. Read first
2. Questions to ask, in order
3. Class: why it exists
4. Priority: how much it matters
5. The mix for your product type
6. Draw the scope line
7. Tripwires, and what good looks like
8. What to write
9. Worked example

## 1. Read first

- A Value at Desire Tier 1 to 3 ([pain-to-value](pain-to-value.md)) and the metrics
  ([outcome-metrics](outcome-metrics.md)). Run those first if they are missing.
- The `Product Type`, `Target`, `Avoid`, `Wedge` and `Focus` rules. Product Type holds the scope limit;
  Focus names the feature to lead with.
- The `Competitor` records. They answer much of question 3 before you ask it.

## 2. Questions to ask, in order

Ask what people need before you rank anything, or a competitor's feature list sets the scope.

1. **"What is the least that would give them [the Value]?"** This makes the list.
2. **"What will people actually use in version one?"** This shortens it.
3. For each one left: **"Is it in the core workflow? Is a competitor clearly better at it? Can we be
   meaningfully better?"** Answer from the graph where you can: seven candidates make 21 questions.
4. For each one copied from a competitor: **"Do people actually use it? Does it come up when they
   choose? Or is it a box on a comparison page?"** Check reviews and comparison threads.
5. **"Could we launch without it?"** If so, it is not a P0.
6. **"How does it move the number?"** No answer: no P0, unless a moat rule or another P0 needs it.
7. When nothing on the list is better: **"Why would anyone switch to an identical product?"** No
   answer: win on price, or reconsider the market. Either is a choice for Decide.
8. **"If we shipped only the P0s, would they get the value?"**

<!-- MATT: the question you ask when an owner says every feature is P0, and the most P0s you allow -->
<!-- MATT: how you tell a Moat from a Delta that a competitor copies in a month -->

## 3. Class: why it exists

Class decides what the feature must link to, and how strong that evidence must be.

| Class | Why it exists | Needs | Evidence bar |
|---|---|---|---|
| Moat | Builds or defends an advantage | The BR rule it defends, and CFD proof of the difference | High |
| Outcome | Moves a success metric directly | The KPI | High |
| Parity | Matches what people compare us with | The Competitor record | Medium |
| Delta | Does what the alternatives do not | CFD proof of the gap; a BR rule if it can be defended | High |
| Tier | Separates price plans | The BR pricing rule | Medium |
| Table Stakes | Expected, and wins nobody | The CFD or BR record it comes from, or the P0 that requires it | Low |

High: buying behavior, or people we spoke to. Medium: reviews and job posts. Low: common knowledge.

**Question 3 sorts the list:**

- Not in the core workflow: P2, P3, or cut.
- In it, and a competitor is clearly better: Parity. P0 if it blocks launch and survives question 4,
  else P1.
- In it, and we can be meaningfully better: Delta. P0 if it moves the primary metric or builds the
  moat, else P1.
- In it, and neither: Table Stakes, P1.

Nearly every P0 names a metric, so Outcome would fit them all. When Delta fits too, use Delta and keep
the KPI link.

## 4. Priority: how much it matters

| Priority | Means | Evidence it needs |
|---|---|---|
| P0 | Blocks launch, and serves the primary metric or a moat rule | A CFD record, plus a KPI or BR link |
| P1 | Improves the outcome, or separates a plan | A user signal in CFD |
| P2 | Nicer; moves no metric | A CFD or BR link, even at 1/5 |
| P3 | Can wait until after launch | None: do not write it. If it is on record, propose rejecting it |

- **A P0 is Moat, Outcome or Delta**, or Parity that blocks launch.
- **Table Stakes alone never makes a P0.** The one way in: a P0 cannot run without it. Link `requires →`
  from that P0. It then needs no evidence of its own, and stays at 1/5.
- **Every other P0 names its metric.** A Moat P0 links the rule it defends and the number it should move.
- A P0 may be a 1/5 bet, as long as it says so.

## 5. The mix for your product type

| Product type | Match the leader on | Be different in |
|---|---|---|
| Clone | Its critical features, one to one, and first, because people compare you with it | One or two things worth switching for |
| Undercut, Unbundle | The 20%† of its features that carry 80%† of this niche's use | What this niche needs and the leader ignores |
| Innovation | As little as you can | The product itself. 60%† or more of the scope is Moat |

The Product Type rule sets the limit. For a Slice or a Wrapper it is the whole answer: one connection,
done well.

## 6. Draw the scope line

- **The scope is the active P0 and P1 records.** Say it in one sentence with IDs: what moves the number,
  what is there for parity, what makes us different. Then name what is out.
- **Over 40% at P2 or P3†: the scope is bloated.** Propose the cuts, with a reason each. A record becomes
  `Rejected` only on the person's word.
- **Over 70%† marked Parity and P0: you are copying** ("they have it, so we need it"). Ask question 4
  again, keep the features that carry the use, and hold 20%† of the scope for Delta.
- **Where a rival is stronger,** match it or position around it. Say which, for each strength.
- **"We do not have the evidence to say if X belongs"** is a valid answer. Report it with the question
  for Explore.
- **The person freezes the scope by accepting it.** After that, a new P0 or P1 is a choice for Decide,
  not an edit.

## 7. Tripwires, and what good looks like

| Trap | Signal | Fix |
|---|---|---|
| Implementation as feature | "Use Redis for sessions" | Name what the user gets: "pages load in under 100 ms" |
| Priority by opinion | "Users will love this", "marketing thinks it matters" | Find the CFD record or lower the priority |
| Delta anyone can copy | No rule behind it | Tie it to a rule, or stop calling it an advantage |
| Vague comparison | "Similar to others" | Name the competitor, and say match or beat |

Good looks like: every feature points at the record that is its reason, a stranger could test each
`### Done When`, and the person can say what they gave up.

## 8. What to write

- **One `Feature` per thing a user can do.** The title starts with a verb. `### Done When` holds lines
  somebody else can test: "done in 3 clicks or fewer", not "works well". Link `derived-from →` its Value,
  `designed-for →` its KPI, `requires →` what it cannot run without, and what its Class needs.
- **Nothing to write** when no Value has passed its gate.
- **Hand-offs to Decide:** a standing rule (parity first), a price, build or buy.
- **Next:** [journey-mapping](journey-mapping.md) tests this scope.

## 9. Worked example

Fictional, on `examples/signage/after`, with KPI-001 and KPI-002 already written.

```markdown
## FEA-001 | Publish one change to every screen from a phone

- **Type:** Feature
- **Class:** Delta
- **Priority:** P0
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012 and CFD-013)
- **Next Target:** Would move to 3/5 if three owners describe a recent change they needed on every screen at once
- **Source:** Shape session, 2026-12-16

### Statement

The owner changes something once on her phone and it appears on every screen at every site. Slides on a
stick cannot do that (CFD-009).

### Done When

- One change made on a phone shows on six screens at two sites in under 5 minutes
- The phone lists which screens have the change and which do not

### Relationships

- `derived-from → CFD-013, CFD-014`
- `informed-by → CFD-009, CFD-012`
- `designed-for → KPI-001, KPI-002`

## FEA-003 | Keep showing the last published screen when offline

- **Type:** Feature
- **Class:** Table Stakes
- **Priority:** P1
- **Status:** Proposed
- **Confidence:** 1/5 (one owner pays so the screens don't lie; nobody has reported a dropped screen)
- **Next Target:** Would move to 2/5 if two owners describe a screen that went dark
- **Source:** Shape session, 2026-12-16

### Statement

A screen that loses the network keeps its last menu. Going blank could cost us a pilot (assumed). The
catch: it can keep an old price up, so the phone must say which screens are behind (FEA-001).

### Done When

- Unplugged from the network for 24 hours, a screen still shows its last menu

### Relationships

- `derived-from → CFD-005`
- `designed-for → KPI-002`
```

The founder wanted FEA-003 at P0. We could launch without it, so it is a P1. FEA-002 (dayparts) is a P1 on
a thin signal: CFD-001 names it and SignStack sells it, but no owner has asked. FEA-004 (group screens by
site) moves no metric: P2, and out.
