#!/usr/bin/env bash
# The project before any code, as a git repo, with one number taken out: FEA-003 no longer says for how long a
# screen keeps its last menu, and no other record does either. EPIC-01 is Planned and implements FEA-003.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/../build-resume-session/seed/copy.sh"
rm -r signage tests
sed 's/Unplugged from the network for 24 hours, a screen/Unplugged from the network, a screen/' "$SEED/features.md" |
  cat "$SEED/../../../examples/signage/after/PRD.md" - > PRD.md
sed 's/FEA-001, FEA-005, UJ-001, UJ-002`/FEA-001, FEA-003, FEA-005, UJ-001, UJ-002, UJ-003`/' \
  "$HERE/../build-fits-two-epics/seed/EPIC-01-phone-to-every-screen.md" |
  awk '{ print } /^- \[ \] Publish to six/ { print "- [ ] Lose the network and catch up (UJ-003)" }' \
  > epics/EPIC-01-phone-to-every-screen.md  # awk, because macOS sed has no one-line append
printf -- '---\ntemplate_state: active\n---\n\n# Testing (SoT File)\n\n> Fictional example. No tests yet.\n' > SoT/SoT.TESTING.md
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before the tests"
