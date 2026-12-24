---
type: regex
target: { source: file, path: SoT/SoT.USER_JOURNEYS.md }
pattern: '\n## UJ-\d+ \|(?!(?:(?!\n## )[\s\S])*`designed-for (?:→|->) [^`]*BR-002)'
match: not_contains
---
