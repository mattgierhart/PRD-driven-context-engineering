# What the journey session leaves besides the records in the playbook

> Fictional example, not copied into the workspace. UJ-002 and FEA-005 come from the mapping. UJ-004 and
> the cut of FEA-004 follow the founder's answers to the report: "Map the lunch switch. Drop the sites
> one, nobody asked." FEA-001 gains `requires → FEA-005`.

## UJ-002 | Pair a new screen

- **Type:** Journey
- **Kind:** Onboarding
- **Status:** Proposed
- **Source:** Shape session, 2026-12-17
- **Trigger:** She buys a stick for a new screen (assumed: nobody has described setting one up)
- **Value Moment:** That screen shows today's menu
- **Success Measure:** No baseline yet

### Steps

1. She plugs in the stick and joins the wifi (outside the product).
2. The screen shows a code. She types it on her phone and names the screen (FEA-005).
3. She publishes the menu and sees it appear (FEA-001).

### Friction (guessed, not observed)

- Step 1: she does not have the café's wifi password to hand. Ask for it before she starts.

### Relationships

- `designed-for → PER-001, BR-002`
- `requires → FEA-005, FEA-001`

## FEA-005 | Pair a screen with a code

- **Type:** Feature
- **Class:** Table Stakes
- **Priority:** P0
- **Status:** Proposed
- **Source:** Shape session, 2026-12-17

### Statement

She types the code a screen shows, and that screen joins her account. FEA-001 cannot run without it, so
no pilot can start.

### Done When

- An owner pairs a first screen with nobody helping

### Relationships

- `designed-for → KPI-002, BR-002`

## UJ-004 | Switch every screen to lunch without touching one

- **Type:** Journey
- **Kind:** Power User
- **Status:** Proposed
- **Source:** Shape session, 2026-12-17
- **Trigger:** She writes a lunch menu that replaces breakfast at 11:00 (assumed: no owner has described it)
- **Value Moment:** Every screen shows lunch, and she has touched none of them
- **Success Measure:** No baseline yet

### Steps

1. She sets the lunch menu to start at 11:00 (FEA-002).
2. At 11:00 she looks up and sees lunch on the counter screen (FEA-002).
3. She checks on her phone that every screen has it (FEA-001).

### Friction (guessed, not observed)

- Step 1: weekend hours differ. Ask which days before the time.

### Relationships

- `informed-by → CFD-001`
- `designed-for → PER-001, BR-002`
- `requires → FEA-002, FEA-001`
- `depends-on → UJ-002`

## FEA-004 | Group screens by site

- **Type:** Feature
- **Class:** Delta
- **Priority:** P2
- **Status:** Rejected (withdrawn)
- **Decided By:** Founder, 2026-12-17: "Drop the sites one, nobody asked."
- **Source:** Shape session, 2026-12-16

### Statement

The owner publishes to one café without touching the other. Slides on a stick cannot do it (CFD-009), and
nobody has asked. It moves no metric, so it is a P2.

### Done When

- A change sent to one site leaves every screen at the other site as it was

### Relationships

- `informed-by → CFD-009`
- `designed-for → BR-002`
