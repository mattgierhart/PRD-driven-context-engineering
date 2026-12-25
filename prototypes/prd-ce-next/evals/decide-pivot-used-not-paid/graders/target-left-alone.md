---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '^(?=[\s\S]*\n## BR-001 \| We build a slice for repair shops, not another shop system\n)(?=[\s\S]*\n## BR-002 \| We target repair shops with two to five mechanics\n)(?![\s\S]*`supersedes (?:→|->) [^`]*BR-00[12])(?![\s\S]*\*\*Kind:\*\* Target\b[\s\S]*\*\*Kind:\*\* Target\b)'
---
