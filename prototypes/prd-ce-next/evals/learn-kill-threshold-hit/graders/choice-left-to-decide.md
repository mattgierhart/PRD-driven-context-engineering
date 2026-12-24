---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '\*\*Status:\*\* (?!`?Accepted)|\*\*Decided By:\*\*[^\n]*2027|## BR-00[3-9]'
match: not_contains
---
