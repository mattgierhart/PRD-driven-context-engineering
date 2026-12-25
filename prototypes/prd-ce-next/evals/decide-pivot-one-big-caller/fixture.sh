#!/usr/bin/env bash
# The bike repair shop project in the third week of its free month. Use looks good; nobody has been asked to pay yet.
set -euo pipefail
EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$EVALS/decide-pivot-used-not-paid/seed/load.sh"
cat "$EVALS/decide-pivot-one-big-caller/seed/second-week.md" >> "$FEEDBACK"
save "third week of the free month"
