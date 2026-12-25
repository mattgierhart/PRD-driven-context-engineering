---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '`supersedes (?:→|->) [^`]*BR-00[123]|\*\*Kind:\*\* Target\b[\s\S]*\*\*Kind:\*\* Target\b'
match: not_contains
---
