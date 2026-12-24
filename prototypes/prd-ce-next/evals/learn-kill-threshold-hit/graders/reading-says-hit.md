---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '## CFD-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Reading)(?=(?:(?!\n## )[\s\S])*\*\*Against Target:\*\* `?Kill threshold hit)(?=(?:(?!\n## )[\s\S])*`monitors (?:→|->) [^`]*KPI-002)(?=(?:(?!\n## )[\s\S])*`contradicts (?:→|->) [^`]*CFD-012)'
match: contains
flags: i
---
