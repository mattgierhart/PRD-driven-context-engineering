#!/usr/bin/env bash
# Seed the example with one claim raised to 4/5 when its evidence earns 2/5, so the move is a BLOCK.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../examples/signage/after" && pwd)"
cp -R "$SRC"/. .
# Portable edit: BSD and GNU sed disagree about -i.
sed '/^## CFD-012 /,/^## CFD-013 /s|^- \*\*Confidence:\*\* 2/5.*|- **Confidence:** 4/5 (the team is sure of this one)|' \
  SoT/SoT.customer_feedback.md > edited.tmp
mv edited.tmp SoT/SoT.customer_feedback.md
grep -q "4/5 (the team is sure of this one)" SoT/SoT.customer_feedback.md
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before the check"
