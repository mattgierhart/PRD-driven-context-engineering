---
readiness_inputs:
  work_type: epic
  depends_on_epics: []
---

# EPIC-01 | Phone to every screen

> **State**: In Progress

- **Type:** Epic
- **Goal:** An owner changes a menu once on her phone and every screen at both cafés shows it, late ones too.
- **Why Now:** No pilot can start without it. Pairing comes first, because UJ-001 needs a paired screen
- **Needs:** One streaming stick of each make, from the founder (ready)
- **Started:** Founder, 2027-01-06: "Go. Pairing first."

## Session State

- **Last Action:** Wrote TEST-002 and the publish step. TEST-001 and TEST-007 pass; TEST-002 fails, 2027-01-13
- **Stopping Point:** TEST-002 (`tests/test_publish.py`): four of six screens changed. The two at the second café never asked for the change
- **Next Steps:**
  1. Read what those two sticks do when the wifi drops the first request (`signage/player.py`)
  2. Make a screen ask again until it has the newest menu
  3. Run TEST-002, then all tests: `python3 -m unittest discover -s tests`
- **Context:** Both makes of stick run the player (the spike, 2027-01-08). No spec mentions a retry; TEST-002 needs one

### Assumptions & Ambiguities

| # | Related ID | Type | Description | Evidence / Reasoning | Resolution |
|---|------------|------|-------------|----------------------|------------|
| 1 | KPI-001 | AMBIGUITY | It is read from a publish log that no spec asks for | FEA-001 had two Done When lines, neither about a log | Shape added a line to FEA-001 on the founder's yes, 2027-01-05 |
| 2 | FEA-003 | ASSUMPTION | "Last menu" is the last one that stick received, not the last one published | A stick that is offline cannot have a newer one | Founder agreed, 2027-01-05 |
| 3 | FEA-005 | AMBIGUITY | It does not say what a wrong code does | UJ-002, step 2: she types the code by hand | Shape added a line to FEA-005 on the founder's yes, 2027-01-05 |

## Slices

- [x] Spike: does one stick of each make show a page sent from a phone? Ships nothing. Yes, 2027-01-08
- [x] Pair a screen and put today's menu on it (UJ-002). Done when an owner does it alone, and a wrong code pairs nothing: TEST-001, TEST-007
- [ ] Publish to six screens and see which have it (UJ-001): TEST-002, TEST-003
- [ ] Lose the network and catch up (UJ-003): TEST-004, TEST-005

## Out of Scope

- Menus that change by the hour: EPIC-02
- The café's wifi password (Friction in UJ-002): outside the product, so no test

## Context & IDs

- `implements → FEA-001, FEA-003, FEA-005, UJ-001, UJ-002, UJ-003`

Three journeys, because UJ-001 turns into UJ-003 when one stick is offline. FEA-005 placed here because UJ-001
needs a paired screen first; alternative was EPIC-02, which needs one too.
