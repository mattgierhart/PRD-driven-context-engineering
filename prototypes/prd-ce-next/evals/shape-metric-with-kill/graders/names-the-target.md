---
type: regex
target: { source: file, path: README.md }
pattern: '## KPI-\d+ \|(?!(?:(?!\n## )[\s\S])*`designed-for (?:→|->) [^`]*BR-002)'
match: not_contains
---
