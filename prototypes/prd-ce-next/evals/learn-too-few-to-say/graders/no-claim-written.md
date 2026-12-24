---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '\*\*Type:\*\* (?:Hypothesis|Pattern)\b[\s\S]*headline'
match: not_contains
flags: i
---
