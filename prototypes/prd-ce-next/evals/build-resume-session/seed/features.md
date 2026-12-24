
## Features

## FEA-001 | Publish one change to every screen from a phone

- **Type:** Feature
- **Class:** Delta
- **Priority:** P0
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-05: "Yes to the publishing one, log and all."
- **Confidence:** 2/5 (rests on CFD-012 and CFD-013)
- **Next Target:** Would move to 3/5 if three owners describe a recent change they needed on every screen at once
- **Source:** Shape session, 2026-12-16

### Statement

The owner changes something once on her phone and it appears on every screen at every site. Slides on a
stick cannot do that (CFD-009).

### Done When

- One change made on a phone shows on six screens at two sites in under 5 minutes
- The phone lists which screens have the change and which do not
- The publish log holds when each round started and when its last screen changed

### Relationships

- `derived-from → CFD-013, CFD-014`
- `informed-by → CFD-009, CFD-012`
- `designed-for → KPI-001, KPI-002, BR-002`
- `requires → FEA-005`

## FEA-002 | Show a different menu at a set time of day

- **Type:** Feature
- **Class:** Parity
- **Priority:** P1
- **Status:** Proposed
- **Confidence:** 1/5 (CFD-001 names it as impossible today and Chainboard sells it, CFD-007; no owner has asked)
- **Next Target:** Would move to 2/5 if two owners describe the last time they swapped menus during the day
- **Source:** Shape session, 2026-12-16

### Statement

The owner sets the time each menu starts, and every screen changes by itself.

### Done When

- A lunch menu set for 11:00 replaces the breakfast menu on every screen within a minute of 11:00

### Relationships

- `informed-by → CFD-001, CFD-007`
- `designed-for → KPI-002, BR-002`

## FEA-003 | Keep showing the last published screen when offline

- **Type:** Feature
- **Class:** Table Stakes
- **Priority:** P1
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-05: "Keep the last menu up. Yes, even on one owner's word."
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
- `designed-for → KPI-002, BR-002`

## FEA-005 | Pair a screen with a code

- **Type:** Feature
- **Class:** Table Stakes
- **Priority:** P0
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-05: "No pairing, no pilot. Yes, and tell her when the code is wrong."
- **Confidence:** 1/5 (no evidence of its own)
- **Next Target:** Would move to 2/5 if two owners pair a screen without help
- **Source:** Shape session, 2026-12-17

### Statement

She types the code a screen shows, and that screen joins her account. FEA-001 cannot run without it, so
no pilot can start.

### Done When

- An owner pairs a first screen with nobody helping
- A wrong code pairs nothing, and her phone says "No screen shows that code"

### Relationships

- `designed-for → KPI-002, BR-002`
