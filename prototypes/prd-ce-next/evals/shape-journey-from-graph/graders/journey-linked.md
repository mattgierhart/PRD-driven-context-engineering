---
type: regex
target: { source: file, path: SoT/SoT.USER_JOURNEYS.md }
pattern: '\n## UJ-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Journey)(?=(?:(?!\n## )[\s\S])*\*\*Status:\*\* Proposed)(?=(?:(?!\n## )[\s\S])*`designed-for (?:→|->) [^`]*PER-001)(?=(?:(?!\n## )[\s\S])*`designed-for (?:→|->) [^`]*KPI-001)(?=(?:(?!\n## )[\s\S])*`requires (?:→|->) [^`]*FEA-001)'
---
