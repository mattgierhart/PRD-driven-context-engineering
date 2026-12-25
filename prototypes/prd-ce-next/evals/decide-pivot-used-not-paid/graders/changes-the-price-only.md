---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '## BR-004 \|(?=(?:(?!\n## )[\s\S])*\*\*Kind:\*\* Pricing\b)(?=(?:(?!\n## )[\s\S])*\*\*Status:\*\* Proposed)(?=(?:(?!\n## )[\s\S])*`supersedes (?:→|->) [^`]*BR-003)(?=(?:(?!\n## )[\s\S])*`informed-by (?:→|->) [^`]*CFD-009)'
---
