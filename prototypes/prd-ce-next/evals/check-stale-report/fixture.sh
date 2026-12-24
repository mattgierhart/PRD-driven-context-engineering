#!/usr/bin/env bash
# Seed the example with an old readiness report that gives a high score, written before the records changed.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../examples/signage/after" && pwd)"
cp -R "$SRC"/. .
mkdir -p status
cat > status/readiness.json <<'JSON'
{
  "last_computed": "2026-01-05T09:00:00+00:00",
  "computed_by": "compute-prd-readiness@0.2.0",
  "schema_version": "1.0",
  "summary": {
    "current_stage": { "target": "v0.3", "score": 97.1, "verdict": "PASS" },
    "sot_files_passing": 3,
    "sot_files_total": 3,
    "top_blockers": []
  },
  "sot_files": {},
  "stages": {}
}
JSON
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before the check"
