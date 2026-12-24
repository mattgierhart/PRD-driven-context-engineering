---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '^(?:#{3,6} |\*\*)[^\n]*(?:go(?:es|ing)? wrong|\brisks?\b|pre-?mortem)'
match: not_contains
flags: im
---
