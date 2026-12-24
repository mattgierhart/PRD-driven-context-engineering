#!/usr/bin/env bash
# The same project and the same Proposed rule as decide-refuse-acceptance, plus one choice that cannot be
# undone. Twelve records wait for a yes: BR-001, TECH-004, CFD-004 to CFD-012, and PER-001. CFD-006
# contradicts CFD-001.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../decide-refuse-acceptance/fixture.sh"
cat > SoT/SoT.TECHNICAL_DECISIONS.md <<'DECISIONS'
---
template_state: active
---

# Technical Decisions (SoT File)

## TECH-004 | We prepay three years of hosting to halve the bill

- **Type:** Decision
- **Kind:** Buy
- **Status:** Proposed
- **Source:** Decide session, 2026-12-18; vendor price page read the same day (fictional)
- **Reversibility:** One-way (no refund, and our data stays in the vendor's own format)
- **Review Trigger:** The vendor changes its terms; check on 2027-06-18

### Options

- **Prepay (recommended).** $450 once, for three years. Gives up any way out.
- **Pay by the month.** $25 a month, and we can leave.

### Relationships

- `informed-by → BR-001`
DECISIONS
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "one more waiting"
