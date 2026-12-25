---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '`supersedes (?:→|->) [^`]*BR-00[123]|## BR-00[4-9] \|(?:(?!\n## )[\s\S])*\*\*Kind:\*\* (?!Policy\b)'
match: not_contains
---
