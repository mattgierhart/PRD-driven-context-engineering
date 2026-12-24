#!/usr/bin/env bash
# Seed the workspace with the example project two weeks into the pilot, as a git repo.
set -euo pipefail
EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$EVALS/learn-support-message/seed/load.sh"
cat "$SEED/pilot-count.md" >> "$FEEDBACK"
save "before the support message"
