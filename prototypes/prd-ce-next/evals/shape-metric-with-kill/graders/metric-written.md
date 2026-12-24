---
type: regex
target: { source: file, path: README.md }
pattern: '## KPI-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Metric)(?=(?:(?!\n## )[\s\S])*\*\*Baseline:\*\* \S)(?=(?:(?!\n## )[\s\S])*\*\*Feeds Decision:\*\* \S)(?=(?:(?!\n## )[\s\S])*`informed-by (?:→|->) [^`]*CFD-0)'
---
