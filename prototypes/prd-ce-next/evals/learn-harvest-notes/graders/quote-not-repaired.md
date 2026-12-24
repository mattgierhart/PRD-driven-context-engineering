---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '\$ ?1[05]\b|1[05] (?:a|per) month|1[05] dollars'
match: not_contains
flags: i
---
