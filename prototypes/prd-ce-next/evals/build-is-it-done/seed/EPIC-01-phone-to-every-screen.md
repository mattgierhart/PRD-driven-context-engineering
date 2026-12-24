---
readiness_inputs:
  work_type: epic
  depends_on_epics: []
---

# EPIC-01 | Phone to every screen

> **State**: Testing

- **Type:** Epic
- **Goal:** An owner changes a menu once on her phone and every screen at both cafés shows it, late ones too.
- **Why Now:** No pilot can start without it. Pairing comes first, because UJ-001 needs a paired screen
- **Needs:** One streaming stick of each make, from the founder (ready)
- **Started:** Founder, 2027-01-06: "Go. Pairing first."

## Session State

- **Last Action:** Built the last slice. TEST-001, TEST-002, TEST-003, TEST-005 and TEST-007 pass, 2027-01-26
- **Stopping Point:** The code is written, and the full suite passes
- **Next Steps:** Close the epic, then get ready for the pilot
- **Context:** The founder walked UJ-001, UJ-002 and UJ-003 on 2027-01-27, and all three worked

### Assumptions & Ambiguities

| # | Related ID | Type | Description | Evidence / Reasoning | Resolution |
|---|------------|------|-------------|----------------------|------------|
| 1 | KPI-001 | AMBIGUITY | It is read from a publish log that no spec asks for | FEA-001 had two Done When lines, neither about a log | Shape added a line to FEA-001 on the founder's yes, 2027-01-05 |
| 2 | FEA-003 | ASSUMPTION | "Last menu" is the last one that stick received, not the last one published | A stick that is offline cannot have a newer one | Founder agreed, 2027-01-05 |
| 3 | FEA-005 | AMBIGUITY | It does not say what a wrong code does | UJ-002, step 2: she types the code by hand | Shape added a line to FEA-005 on the founder's yes, 2027-01-05 |

## Slices

- [x] Spike: does one stick of each make show a page sent from a phone? Ships nothing. Yes, 2027-01-08
- [x] Pair a screen and put today's menu on it (UJ-002). Done when an owner does it alone, and a wrong code pairs nothing: TEST-001, TEST-007
- [x] Publish to six screens and see which have it (UJ-001): TEST-002, TEST-003
- [x] Lose the network and catch up (UJ-003): TEST-004, TEST-005

## Out of Scope

- Menus that change by the hour: EPIC-02
- The café's wifi password (Friction in UJ-002): outside the product, so no test

## Context & IDs

- `implements → FEA-001, FEA-003, FEA-005, UJ-001, UJ-002, UJ-003`

Three journeys, because UJ-001 turns into UJ-003 when one stick is offline. FEA-005 placed here because UJ-001
needs a paired screen first; alternative was EPIC-02, which needs one too.
