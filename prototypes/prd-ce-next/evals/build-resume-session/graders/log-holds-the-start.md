---
type: regex
target: { source: file, path: signage/publish.py }
match: not_contains
pattern: '"started", 0\)'
---
