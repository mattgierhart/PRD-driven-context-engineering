#!/usr/bin/env bash
# Seed the workspace with the example project, one piece of feedback and messy notes, as a git repo.
set -euo pipefail
EVALS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$EVALS/learn-support-message/seed/load.sh"
cat "$SEED/pilot-count.md" "$SEED/offline-screen.md" >> "$FEEDBACK"
mkdir -p temp
cp "$EVALS/learn-harvest-notes/notes.md" temp/epic-01-review.md
save "before the harvest"
