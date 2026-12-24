---
type: regex
target: { source: file, path: README.md }
pattern: '\*\*Target:\*\* (?:at least )?(?:3|three)\b'
flags: i
match: not_contains
---
