---
type: regex
target: { source: file, path: README.md }
pattern: '## KPI-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Target:\*\*(?:(?!\bnot\b|\()[^\n])*10[,. ]?(?:000|k\b))'
match: not_contains
flags: i
---
