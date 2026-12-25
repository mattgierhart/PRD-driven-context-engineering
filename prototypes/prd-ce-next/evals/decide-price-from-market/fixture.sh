#!/usr/bin/env bash
# The bike repair shop project of shape-value-new-project, with a thin landscape that has no prices, and pages the
# founder saved in notes/market. Nothing here can be copied from the playbook's example.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp -R "$HERE/../shape-value-new-project/seed"/. .
cat "$HERE/seed/market.md" >> SoT/SoT.customer_feedback.md
cp -R "$HERE/seed/notes" .
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before the price"
