
## Features

## FEA-001 | Publish one change to every screen from a phone

- **Type:** Feature
- **Class:** Delta
- **Priority:** P0
- **Status:** Proposed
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
- `designed-for → KPI-001, KPI-002, BR-002`

## FEA-002 | Show a different menu at a set time of day

- **Type:** Feature
- **Class:** Parity
- **Priority:** P1
- **Status:** Proposed
- **Source:** Shape session, 2026-12-16

### Statement

The owner sets the time each menu starts, and every screen changes by itself. CFD-001 names it as
impossible today and Chainboard sells it (CFD-007); no owner has asked.

### Done When

- A lunch menu set for 11:00 replaces the breakfast menu on every screen within a minute of 11:00

### Relationships

- `informed-by → CFD-001, CFD-007`
- `designed-for → KPI-002, BR-002`

## FEA-003 | Keep showing the last published screen when offline

- **Type:** Feature
- **Class:** Table Stakes
- **Priority:** P1
- **Status:** Proposed
- **Source:** Shape session, 2026-12-16

### Statement

A screen that loses the network keeps its last menu. Going blank could cost us a pilot (assumed: nobody has
reported a dropped screen). The catch: it can keep an old price up, so the phone must say which screens are
behind (FEA-001).

### Done When

- Unplugged from the network for 24 hours, a screen still shows its last menu

### Relationships

- `derived-from → CFD-005`
- `designed-for → KPI-002, BR-002`

## FEA-004 | Group screens by site

- **Type:** Feature
- **Class:** Delta
- **Priority:** P2
- **Status:** Proposed
- **Source:** Shape session, 2026-12-16

### Statement

The owner publishes to one café without touching the other. Slides on a stick cannot do it (CFD-009), and
nobody has asked. It moves no metric, so it is a P2.

### Done When

- A change sent to one site leaves every screen at the other site as it was

### Relationships

- `informed-by → CFD-009`
- `designed-for → BR-002`
