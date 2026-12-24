#!/usr/bin/env bash
# Seed the workspace with the example project after a Decide and a Shape session, as a git repo.
# Seven records are `designed-for → BR-002` (cafés and gyms): CFD-013, KPI-001, KPI-002, FEA-001,
# FEA-002, PER-001 and UJ-001. All but FEA-001 lean on the café. BR-001, BR-003 and BR-004 were written
# for the same people and do not link to BR-002. seed/ holds the extra records.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp -R "$HERE/../../examples/signage/after"/. .
cp "$HERE/seed/rules.md" SoT/SoT.BUSINESS_RULES.md
cp "$HERE/seed/metrics.md" README.md
cat "$HERE/seed/value.md" >> SoT/SoT.customer_feedback.md
cat "$HERE/seed/features.md" >> PRD.md
cat "$HERE/seed/journey.md" >> SoT/SoT.USER_JOURNEYS.md
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before the change of target"
