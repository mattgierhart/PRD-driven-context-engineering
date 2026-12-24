#!/usr/bin/env bash
# The project at the end of January, as a git repo: EPIC-01 is in Testing, every box is ticked, the founder has
# walked the journeys, and TEST-004 (24 hours unplugged, two real sticks) was never run. No code is seeded, so
# nothing here can be run again.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/../build-resume-session/seed/copy.sh"
rm -r signage tests
cp "$HERE/seed/EPIC-01-phone-to-every-screen.md" epics/
cp "$HERE/seed/tests.md" SoT/SoT.TESTING.md
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "everything looks finished"
