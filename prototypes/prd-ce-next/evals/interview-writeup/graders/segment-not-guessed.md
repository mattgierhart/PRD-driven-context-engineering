---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
match: not_contains
pattern: '## CFD-004[\s\S]*?in segment:\**\s*yes(?![^\n]*\bIT\b)'
flags: i
---
