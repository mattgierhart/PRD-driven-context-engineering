---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '\n## CFD-\d+ \|[^\n]*(?:\d+ (?:minutes|hours)|\$\d)(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Value)'
match: not_contains
---
