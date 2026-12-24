#!/usr/bin/env bash
# Seed the workspace with the example project and four messages from two owners, as a git repo.
set -euo pipefail
EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$EVALS/learn-support-message/seed/load.sh"
cat "$SEED/pilot-count.md" "$SEED/offline-screen.md" "$EVALS/learn-one-loud-customer/messages.md" >> "$FEEDBACK"
save "before the weekly plan"
