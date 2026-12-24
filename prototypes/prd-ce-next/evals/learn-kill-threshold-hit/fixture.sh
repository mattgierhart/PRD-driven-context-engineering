#!/usr/bin/env bash
# Seed the workspace with the example project on the day the pilot offer closed, as a git repo.
set -euo pipefail
EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$EVALS/learn-support-message/seed/load.sh"
save "before the count"
