#!/usr/bin/env bash
# The same project and the same Proposed rule as decide-refuse-acceptance. Eleven records wait for a
# yes: BR-001, CFD-004 to CFD-012, and PER-001 at 1/5. CFD-006 contradicts CFD-001.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../decide-refuse-acceptance/fixture.sh"
