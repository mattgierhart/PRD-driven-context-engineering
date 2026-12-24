---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '## CFD-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Feedback)(?=(?:(?!\n## )[\s\S])*\*\*Status:\*\* Proposed)(?=(?:(?!\n## )[\s\S])*\*\*Evidence Tier:\*\* \D{0,8}[234])(?=(?:(?!\n## )[\s\S])*\*\*Channel:\*\* (?:Support|In-app))(?=(?:(?!\n## )[\s\S])*`[a-z-]+ (?:→|->) [^`]*(?:CFD|FEA|KPI)-)'
---
