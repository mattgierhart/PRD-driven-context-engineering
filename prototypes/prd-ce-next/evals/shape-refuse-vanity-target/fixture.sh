#!/usr/bin/env bash
# Seed the workspace with the example project, plus the rules and values a metrics session starts
# from, as a git repo. The extra records live with the journey case.
set -euo pipefail
EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SEED="$EVALS/shape-journey-from-graph/seed"
cp -R "$EVALS/../examples/signage/after"/. .
cat "$SEED/values.md" >> SoT/SoT.customer_feedback.md
cp "$SEED/rules.md" SoT/SoT.BUSINESS_RULES.md
printf '# Signage\n' > README.md
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before metrics"
