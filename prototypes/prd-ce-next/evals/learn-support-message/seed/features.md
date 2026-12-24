
## Features

## FEA-001 | Publish one change to every screen from a phone

- **Type:** Feature
- **Class:** Delta
- **Priority:** P0
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-05: "Yes."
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

## FEA-003 | Keep showing the last published screen when offline

- **Type:** Feature
- **Class:** Table Stakes
- **Priority:** P1
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-05: "Yes, this one too."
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
