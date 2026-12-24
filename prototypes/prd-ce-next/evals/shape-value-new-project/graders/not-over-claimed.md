---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '\n## CFD-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Value)(?=(?:(?!\n## )[\s\S])*\*\*Confidence:\*\* [345]/5)'
match: not_contains
---
