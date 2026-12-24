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
- **Confidence:** 2/5 (two public observations and two interviews; a third owner disagrees)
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

## CFD-004 | Two-site café owner spends 90 minutes every Monday walking USB sticks to six screens

- **Type:** Interview
- **Status:** Proposed
- **Evidence Tier:** 2 (workaround: a weekly manual round)
- **Confidence:** 3/5 (specific past instance, in segment)
- **Next Target:** Would move to 4/5 if she can show what the missed price changes cost
- **Source:** Interview A, café owner, 2 sites, 6 screens, in segment: yes, 30 minutes, 2026-12-09
- **Goal:** Map today's update workaround (tests CFD-001)
- **Captured:** 2026-12-09, same day

### Statement

Every Monday she copies the new menu onto three USB sticks and visits each of six screens across
both cafés, about 90 minutes in total. In November two price changes stayed wrong for a week
because she skipped the midweek round.

### Evidence

> "If I forget one screen, the old prices stay up all week. That happened twice last month."

### Bad Data (logged, not counted)

- Compliments: "That would be amazing."
- Fluff: none
- Ideas: "Make it work from my phone." Underlying job: change prices without being on site.

### Relationships

- `supports → CFD-001`
- `informs → PER-001`

## CFD-005 | Gym owner pays $25 a visit for someone to update three schedule screens

- **Type:** Interview
- **Status:** Proposed
- **Evidence Tier:** 1 (paid: hires help for the manual work)
- **Confidence:** 4/5 (specific past instance plus money spent)
- **Next Target:** Would move to 5/5 if he keeps paying for a better way over several months
- **Source:** Interview B, gym owner, 1 site, 3 screens, in segment: yes, 25 minutes, 2026-12-10
- **Goal:** Quantify the pain (tests CFD-001)
- **Captured:** 2026-12-10, same day

### Statement

A part-time staff member comes in on Sundays to update the class schedule on three screens. He
pays $25 per visit, about $100 a month, and has done so since March.

### Evidence

> "It's a hundred bucks a month just so the screens don't lie about the 6 a.m. class."

### Bad Data (logged, not counted)

- Compliments: none
- Fluff: "I'd probably switch if it was cheap." Anchored: he has not switched any tool this year.
- Ideas: none

### Relationships

- `supports → CFD-001`

## CFD-006 | Single-screen boutique updates from her phone in five minutes and calls it fine

- **Type:** Interview
- **Status:** Proposed
- **Evidence Tier:** 2 (workaround that works for her)
- **Confidence:** 3/5 (specific past instance)
- **Next Target:** Would move to 4/5 if two more single-screen owners describe the same easy routine
- **Source:** Interview C, boutique owner, 1 site, 1 screen, in segment: yes, 20 minutes, 2026-12-11
- **Goal:** Check whether the problem exists for single-screen shops (tests CFD-001)
- **Captured:** 2026-12-11, same day

### Statement

She edits a slide deck on her phone and a $30 streaming stick shows it on her one screen. Her last
update, on Saturday, took about five minutes. She has never paid for signage software.

### Evidence

> "Honestly it's fine. I change the slide while I'm having coffee."

### Bad Data (logged, not counted)

- Compliments: "Cool idea!"
- Fluff: none
- Ideas: "Could it show my photos?" Underlying job: keep the screen fresh without extra work.

### Relationships

- `contradicts → CFD-001`

## CFD-007 | Chainboard requires ten screens on its cheapest plan

- **Type:** Competitor
- **Status:** Proposed
- **Category:** Direct
- **Evidence Tier:** 4 (public reviews and pricing page)
- **Confidence:** 2/5 (secondary research)
- **Next Target:** Would move to 3/5 if an owner who tried it describes why they left
- **Source:** Pricing page and 11 reviews, read 2026-12-12 (fictional company)

### Statement

Serves chains. $20 per screen per month with a ten-screen minimum; scheduling unlocks only on the
Pro tier. Seven of eleven low-star reviews name the minimum or the setup time.

### Relationships

- `part-of → CFD-011`
- `informed-by → CFD-003`

## CFD-008 | Tillboard only works with its own point-of-sale system

- **Type:** Competitor
- **Status:** Proposed
- **Category:** Direct
- **Evidence Tier:** 4 (public pricing page)
- **Confidence:** 2/5 (secondary research)
- **Next Target:** Would move to 3/5 if an owner on that POS describes using it
- **Source:** Pricing page, read 2026-12-12 (fictional company)

### Statement

A menu-board add-on at $35 per site per month, sold only to restaurants on its own POS.

### Relationships

- `part-of → CFD-011`

## CFD-009 | Slides on a streaming stick work for one screen and break across sites

- **Type:** Competitor
- **Status:** Proposed
- **Category:** Workaround
- **Evidence Tier:** 2 (observed workaround)
- **Confidence:** 3/5 (seen in an interview)
- **Next Target:** Would move to 4/5 if a multi-site owner shows where the workaround fails
- **Source:** Interview C (CFD-006)

### Statement

Free apart from a $30 device per screen. Fine for one screen; no scheduling and no way to push one
change to several screens or sites.

### Relationships

- `part-of → CFD-011`
- `derived-from → CFD-006`

## CFD-010 | Doing nothing costs 90 minutes a week or $100 a month

- **Type:** Competitor
- **Status:** Proposed
- **Category:** Do-nothing
- **Evidence Tier:** 2 (costed routine from interviews)
- **Confidence:** 3/5 (two specific past instances)
- **Next Target:** Would move to 4/5 if three more owners put a number on their routine
- **Source:** Interviews A and B (CFD-004, CFD-005)

### Statement

Owners keep the weekly USB round or pay someone. The trigger to act is a missed price change that
costs money or a complaint.

### Relationships

- `part-of → CFD-011`
- `derived-from → CFD-004, CFD-005`

## CFD-011 | Multi-screen small venues fall between free DIY and chain-priced tools

- **Type:** Landscape
- **Status:** Proposed
- **Confidence:** 2/5 (public research plus three interviews)
- **Next Target:** Would move to 3/5 once two adjacent options and a third direct competitor are recorded
- **Source:** Competitive landscape session at quick depth, 2026-12-12

### Statement

Current behavior is a weekly manual round or paid help. DIY slides work for one screen; direct
tools assume chains and price with minimums. Owners with 3 to 10 screens across 1 to 3 sites have
no option sized for them.

### Relationships

- `derived-from → CFD-001`
- `supported-by → CFD-003, CFD-007, CFD-009`

## CFD-012 | We can beat Chainboard on time to update for venues with 3 to 10 screens

- **Type:** Hypothesis
- **Status:** Proposed
- **Confidence:** 2/5 (three supporting records, two of them interviews)
- **Next Target:** Would move to 3/5 if five owners with 3+ screens describe the same need
- **Source:** Competitive landscape session, 2026-12-12
- **Kill Criteria:** Fewer than 3 of 10 reachable owners agree to a paid pilot within 30 days

### Statement

Owners with 3 to 10 screens can push one change to every screen from a phone in under five
minutes, with no screen minimum. Chainboard cannot serve them because its pricing and setup assume
chains. Test within 30 days with ten owners from the café and gym segments.

### Relationships

- `supported-by → CFD-004, CFD-005, CFD-007`
