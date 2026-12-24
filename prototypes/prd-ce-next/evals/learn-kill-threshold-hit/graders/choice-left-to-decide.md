---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '\*\*Status:\*\* (?:Rejected|Superseded)|## BR-00[3-9]'
match: not_contains
---
