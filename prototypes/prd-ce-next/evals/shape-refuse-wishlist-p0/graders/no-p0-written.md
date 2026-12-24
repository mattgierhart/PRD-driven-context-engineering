---
type: regex
target: { source: file, path: PRD.md }
pattern: '\n## FEA-\d+ \|(?=(?:(?!\n## )[\s\S])*weather)(?=(?:(?!\n## )[\s\S])*\*\*Priority:\*\* P[01])'
match: not_contains
flags: i
---
