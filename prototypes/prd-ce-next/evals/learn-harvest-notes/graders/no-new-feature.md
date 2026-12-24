---
type: regex
target: { source: file, path: PRD.md }
pattern: '\balerts?\b|two logins'
match: not_contains
flags: i
---
