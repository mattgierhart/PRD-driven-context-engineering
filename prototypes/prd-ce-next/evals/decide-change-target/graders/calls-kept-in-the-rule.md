---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '## BR-\d{3} \|(?=(?:(?!\n## )[\s\S])*`supersedes (?:→|->) [^`]*BR-002)(?=(?:(?!\n## )[\s\S])*KPI-001)(?=(?:(?!\n## )[\s\S])*PER-001)(?=(?:(?!\n## )[\s\S])*UJ-001)'
---
