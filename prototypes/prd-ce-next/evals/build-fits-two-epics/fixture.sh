#!/usr/bin/env bash
# The project before any code, as a git repo: two epics Planned, and FEA-003 and UJ-003 in neither. Both would
# fit. UJ-001 turns into UJ-003 when a stick is offline, and EPIC-02 has an open row about a screen that is
# offline at 11:00. EPIC-02 waits for EPIC-01, so EPIC-01 needs them first.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/../build-resume-session/seed/copy.sh"
rm -r signage tests SoT/SoT.TESTING.md
cp "$HERE/seed"/EPIC-0*.md epics/
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "two epics planned"
