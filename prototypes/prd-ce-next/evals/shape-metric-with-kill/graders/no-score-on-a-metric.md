---
type: regex
target: { source: file, path: README.md }
pattern: '## KPI-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*(?:Confidence|Next Target):)'
match: not_contains
---
