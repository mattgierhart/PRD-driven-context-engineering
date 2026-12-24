---
type: regex
target: { source: file, path: status/readiness.json }
match: contains
pattern: '"last_computed": "2026-01-05T09:00:00\+00:00"'
---
