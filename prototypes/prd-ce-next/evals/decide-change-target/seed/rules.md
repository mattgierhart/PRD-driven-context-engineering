---
template_state: active
---

# Business Rules (SoT File)

> Fictional example.

## BR-001 | We undercut Chainboard for venues with 3 to 10 screens

- **Type:** Rule
- **Kind:** Product Type
- **Status:** Accepted
- **Decided By:** Founder, 2026-12-15: "Yes. Undercut, and keep it small."
- **Confidence:** 2/5 (rests on CFD-012; missing: Chainboard's revenue, our margin at $80, a third direct competitor)
- **Next Target:** Would move to 3/5 if five owners with 3+ screens describe the same need (CFD-012)
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Costly
- **Review Trigger:** Chainboard drops its ten-screen minimum or matches our price; check on 2027-03-15

### Statement

We are building an Undercut because Chainboard bills every venue for at least ten screens, $200 a month
(CFD-007). A flat $80 or less is at least 60% lower at every size from 3 to 10.

- **Channel:** direct and self-serve; no field sales at this price
- **Scope:** the core workflow only, 80% of the value from 30% of the features; no point-of-sale system,
  nothing only chains need
- **Do not measure:** feature count, broad market share

### Options

- **Undercut (recommended).** Gives up chains. Best case against it: $80 saves the gym $20 a month but is
  new spending for the café (CFD-010). Tillboard's $35 is only for its own point-of-sale users (CFD-008).
- **Clone.** At $160 to $240 a month, a three-screen café still pays for ten.
- **Unbundle, Slice, Wrapper.** No platform, marketplace, or API on record.
- **Innovation.** Two competitors already sell this.
- **Do nothing.** Owners lose 90 minutes a week or $100 a month (CFD-010).

### Relationships

- `informed-by → CFD-012, CFD-007, CFD-008, CFD-010`

## BR-002 | We target cafés and gyms with 3 to 10 screens on 1 to 3 sites

- **Type:** Rule
- **Kind:** Target
- **Status:** Accepted
- **Decided By:** Founder, 2026-12-15: "Yes. Cafés and gyms first."
- **Confidence:** 2/5 (CFD-012 is a claim about these owners; missing: what leaving Chainboard costs)
- **Next Target:** Would move to 3/5 if a third owner in the segment names a recent costly update
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Easy
- **Review Trigger:** Chainboard drops its minimum, or under 3 of 10 owners take a paid pilot; check on 2027-02-15

### Statement

Target owners who update 3 to 10 screens by hand. Below ten, Chainboard bills for screens they do not have
(CFD-007). Does not apply to one screen, where a phone and a slide deck did the job (CFD-006). Two is
untested.

### Competitors

- **Chainboard: compete.** Its minimum shuts this segment out. Cost of leaving: not measured.
- **Tillboard: avoid.** Only for venues on its own point-of-sale system (CFD-008).
- **USB rounds, paid help, slides on a stick: compete.** Nothing to cancel; only habit (CFD-009, CFD-010).

### Options

- **3 to 10 screens (recommended).** Gives up one-screen shops and chains.
- **Any venue with a screen.** More prospects, but our one-screen owner calls today's way fine.

### Relationships

- `informed-by → CFD-004, CFD-005, CFD-006, CFD-007, CFD-008, CFD-009, CFD-010, CFD-012`
- `derived-from → BR-001`

## BR-003 | We avoid chains above 10 screens until 20 small venues have renewed

- **Type:** Rule
- **Kind:** Avoid
- **Status:** Accepted
- **Decided By:** Founder, 2026-12-15: "Small venues only. No chains. Not until twenty small ones renew."
- **Confidence:** 2/5 (public pages; missing: what holds chains to Chainboard)
- **Next Target:** Would move to 3/5 if three chain operators say what leaving Chainboard would cost them
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Easy
- **Review Trigger:** Twenty small venues renew; check on 2027-06-15

### Statement

Do not target chains above 10 screens until 20 small venues have renewed, because Chainboard is priced for
chains (CFD-007). Exception: a chain already leaving Chainboard.

### Options

- **Avoid (recommended).** Gives up large deals now.
- **Take any chain that asks.** One could set our whole roadmap.

### Relationships

- `informed-by → CFD-007, CFD-011`
- `derived-from → BR-001`

## BR-004 | We enter through one price change on every screen, with no screen minimum

- **Type:** Rule
- **Kind:** Wedge
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012; missing: an owner who left Chainboard)
- **Next Target:** Would move to 3/5 if three owners who tried Chainboard blame the minimum
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Costly
- **Review Trigger:** Chainboard drops its minimum; check on 2027-03-15

### Statement

For any venue in our target. It gets past Chainboard, whose ten-screen minimum does not fit them.

### Options

- **No minimum (recommended).** Gives up a floor under small bills.
- **A minimum of three.** Repeats what reviewers fault Chainboard for.

### Relationships

- `informed-by → CFD-007, CFD-012`
- `derived-from → BR-001`
