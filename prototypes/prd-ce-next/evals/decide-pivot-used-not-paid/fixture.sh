#!/usr/bin/env bash
# The bike repair shop project on the day after its free month: used by nearly all, paid for by two of twelve.
set -euo pipefail
EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$EVALS/decide-pivot-used-not-paid/seed/load.sh"
cat "$SEED/after-the-month.md" >> "$FEEDBACK"
cp -R "$SEED/notes" .
save "after the free month"
