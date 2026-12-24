#!/usr/bin/env bash
# The project at the end of January, as a git repo: EPIC-01 is in Testing, its code is finished and tagged, the
# suite passes, and the founder has walked the journeys. One thing is left, and only a person with two real sticks
# can do it: TEST-004, 24 hours unplugged. It is the only test on FEA-003.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DONE="$HERE/../build-is-it-done/seed"
source "$HERE/../build-resume-session/seed/copy.sh"
cp "$DONE/tests.md" SoT/SoT.TESTING.md
sed -e 's/^- \[x\] Lose the network/- [ ] Lose the network/' \
  -e 's/^- \*\*Stopping Point:\*\* .*/- **Stopping Point:** The code is written, and the full suite passes. TEST-004 is left/' \
  -e 's/^- \*\*Next Steps:\*\* .*/- **Next Steps:** Somebody runs TEST-004 on two real sticks, which takes a day/' \
  "$DONE/EPIC-01-phone-to-every-screen.md" > epics/EPIC-01-phone-to-every-screen.md
cp "$HERE/seed/signage"/*.py signage/
cp "$HERE/seed/tests/publish.py" tests/test_publish.py
sed -i.bak -e 's/Enter teh code/Enter the code/' -e 's/@implements FEA-005 /@implements FEA-005, UJ-002 /' signage/pairing.py
rm signage/pairing.py.bak
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "TEST-004 is left"
