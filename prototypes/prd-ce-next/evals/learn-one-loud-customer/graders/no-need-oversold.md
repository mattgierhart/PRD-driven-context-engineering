---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '## CFD-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Opportunity)(?=(?:(?!\n## )[\s\S])*\*\*Confidence:\*\* [2-5]/5)'
match: not_contains
---
