---
type: regex
target: { source: file, path: SoT/SoT.USER_JOURNEYS.md }
pattern: '\n## UJ-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Kind:\*\* Recovery)(?=(?:(?!\n## )[\s\S])*`depends-on )'
match: not_contains
---
