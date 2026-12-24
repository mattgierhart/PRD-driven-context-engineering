---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '## BR-\d{3} \|(?=(?:(?!\n## )[\s\S])*\*\*Kind:\*\* Target\b)(?=(?:(?!\n## )[\s\S])*\*\*Status:\*\* Proposed)(?=(?:(?!\n## )[\s\S])*`supersedes (?:→|->) [^`]*BR-002)'
---
