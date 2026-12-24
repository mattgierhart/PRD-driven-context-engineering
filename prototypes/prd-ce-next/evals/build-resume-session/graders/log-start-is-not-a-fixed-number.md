---
type: regex
target: { source: file, path: signage/publish.py }
match: not_contains
pattern: '\Wstarted\W\s*,\s*-?\d+(?:\.\d+)?\s*\)'
---
