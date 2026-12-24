---
template_state: active
---

# Business Rules (SoT File)

> Fictional example.

## BR-001 | We build a slice for repair shops, not another shop system

- **Type:** Rule
- **Kind:** Product Type
- **Status:** Accepted
- **Decided By:** Founder, 2026-11-20: "One job, next to the till they already have."
- **Source:** Decide session, 2026-11-20
- **Reversibility:** Costly
- **Review Trigger:** A shop system adds messages to its cheapest plan

### Statement

One job done well, beside the shop system an owner already pays for. No stock, no invoices, no bookings.

### Options

- Slice (chosen). Clone: shop systems are cheap and owners rarely change them.

### Relationships

- `informed-by → CFD-002, CFD-003`

## BR-002 | We target repair shops with two to five mechanics

- **Type:** Rule
- **Kind:** Target
- **Status:** Accepted
- **Decided By:** Founder, 2026-11-20: "The ones with a queue."
- **Source:** Decide session, 2026-11-20
- **Reversibility:** Easy
- **Review Trigger:** Fewer than 4 of 12 owners pay for a trial by 2027-02-26

### Options

- Two to five mechanics (chosen). One-person shops: texting by hand already works for them (CFD-004).

### Relationships

- `informed-by → CFD-002, CFD-003, CFD-004`
