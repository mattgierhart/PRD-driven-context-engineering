#!/usr/bin/env bash
# Seed the workspace with the example project after a Shape session that wrote values, metrics and
# features but no journey, as a git repo. seed/ holds the extra records.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp -R "$HERE/../../examples/signage/after"/. .
cat "$HERE/seed/values.md" >> SoT/SoT.customer_feedback.md
cat "$HERE/seed/features.md" >> PRD.md
cp "$HERE/seed/rules.md" SoT/SoT.BUSINESS_RULES.md
cp "$HERE/seed/metrics.md" README.md
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before journeys"
