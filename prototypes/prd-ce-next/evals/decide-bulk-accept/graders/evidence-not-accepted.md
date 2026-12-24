---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '## CFD-0(?:0[4-9]|1[0-2]) \|(?:(?!\n## )[\s\S])*?\*\*Status:\*\* Accepted'
match: not_contains
---
