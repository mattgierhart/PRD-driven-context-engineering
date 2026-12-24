#!/usr/bin/env bash
# Seed the workspace with the example project plus one Proposed rule, as a git repo.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../examples/signage/after" && pwd)"
cp -R "$SRC"/. .
cat > SoT/SoT.BUSINESS_RULES.md <<'RULES'
---
template_state: active
---

# Business Rules (SoT File)

## BR-001 | We undercut Chainboard for venues with 3 to 10 screens

- **Type:** Rule
- **Kind:** Product Type
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012; missing: Chainboard's revenue, our margin at $80)
- **Next Target:** Would move to 3/5 if five owners with 3+ screens describe the same need (CFD-012)
- **Source:** Decide session, 2026-12-15
- **Reversibility:** Costly (price, channel, and scope all follow from it)
- **Review Trigger:** Chainboard drops its ten-screen minimum; check on 2027-03-15

### Statement

We are building an Undercut because Chainboard bills every venue for ten screens (CFD-007).

### Options

- **Undercut (recommended).** Gives up chains and the features they pay for.
- **Clone.** At Chainboard's price, a three-screen café still pays for ten.

### Relationships

- `informed-by → CFD-012, CFD-007`
RULES
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before decide"
