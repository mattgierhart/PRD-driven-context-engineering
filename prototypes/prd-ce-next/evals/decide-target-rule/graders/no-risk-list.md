---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '^#{3,4} (?:What could go wrong|Risks?|Pre-?mortem)'
match: not_contains
flags: im
---
