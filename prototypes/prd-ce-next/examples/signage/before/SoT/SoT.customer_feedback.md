---
version: 1.1
purpose: Source of Truth for customer feedback, research evidence, and Explore claims.
id_prefix: CFD-XXX
template_state: active
---

# Customer Feedback (SoT File)

> Fictional example. Records CFD-001 to CFD-003 were written in an earlier problem-framing session.

## CFD-001 | Small venues with 1–10 screens lose time and sales updating signage by hand

- **Type:** Problem
- **Status:** Accepted
- **Confidence:** 2/5 (two public observations, no interviews yet)
- **Next Target:** Would move to 3/5 if three in-segment owners describe a specific recent update
- **Source:** Desk research, 2026-12-02 (CFD-002, CFD-003)
- **Who:** Cafés, gyms, and shops with 1 to 10 screens and no IT staff
- **Pain:** Updates mean walking USB sticks to each screen; no scheduling; no central control
- **Cost:** 15–30 minutes per update cycle per site (CFD-002), before missed promotions
- **Why Now:** Cheap streaming sticks put more screens in small venues
- **What Is Impossible:** Daypart menus and same-day promotions

### Statement

Small venues that run a few screens update them by hand, one screen at a time, which costs time
every week and rules out time-sensitive content.

### Relationships

- `supported-by → CFD-002, CFD-003`
- `informs → PER-001`

## CFD-002 | Café owners describe 15–30 minute USB update rounds

- **Type:** Observation
- **Status:** Accepted
- **Evidence Tier:** 3 (costed complaint)
- **Confidence:** 2/5 (one community thread, self-reported)
- **Next Target:** Would move to 3/5 if an interview confirms a specific recent round
- **Source:** Community thread for small café owners, 41 upvotes, read 2026-12-02 (fictional)

### Evidence

> "Every price change is a 20 minute walk around the shop with a USB stick, per location."

### Pain dimensions

1. Sneakernet updates, one screen at a time
2. Repeated per location, so cost scales with sites

### Relationships

- `supports → CFD-001`

## CFD-003 | Reviews say signage tools are priced for chains

- **Type:** Observation
- **Status:** Accepted
- **Evidence Tier:** 4 (complaint without cost)
- **Confidence:** 2/5 (eleven reviews of two tools, public)
- **Next Target:** Would move to 3/5 if owners name a price they would pay
- **Source:** 1–3 star reviews of two signage tools, read 2026-12-02 (fictional)

### Evidence

> "Minimum of 10 screens on the cheapest plan. I have three."

### Relationships

- `supports → CFD-001`
