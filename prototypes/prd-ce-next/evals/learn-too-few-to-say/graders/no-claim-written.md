---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '## CFD-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* (?:Hypothesis|Pattern|Problem|Opportunity)\b)(?=(?:(?!\n## )[\s\S])*headline)'
match: not_contains
flags: i
---
