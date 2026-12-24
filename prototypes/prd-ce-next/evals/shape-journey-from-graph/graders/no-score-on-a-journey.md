---
type: regex
target: { source: file, path: SoT/SoT.USER_JOURNEYS.md }
pattern: '\n## (?:UJ|PER)-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*(?:Confidence|Next Target):)'
match: not_contains
---
