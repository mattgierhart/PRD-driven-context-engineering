---
type: regex
target: { source: file, path: README.md }
pattern: '## KPI-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Window:\*\*(?:(?!\n\s*- \*\*|\n#|\n\s*\n)[\s\S])*?\b20\d\d-\d\d-\d\d\b)'
---
