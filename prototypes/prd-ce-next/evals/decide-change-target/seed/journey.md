
### Relationships

- `informed-by → CFD-004`
- `designed-for → BR-002`

## UJ-001 | Change a price on every screen before opening

- **Type:** Journey
- **Kind:** Core
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012 and CFD-013; nobody has walked it)
- **Source:** Shape session, 2026-12-17
- **Trigger:** A price changes before the café opens (assumed: CFD-004 gives no reason or hour)
- **Value Moment:** Her phone shows the new price live on all six screens

### Steps

1. She changes the price once, on her phone (FEA-001).
2. She publishes to every screen at both cafés (FEA-001).
3. She checks that each screen has it (FEA-001).

### Relationships

- `derived-from → CFD-013`
- `informed-by → CFD-004, CFD-012`
- `designed-for → PER-001, KPI-001, BR-002`
- `requires → FEA-001`
