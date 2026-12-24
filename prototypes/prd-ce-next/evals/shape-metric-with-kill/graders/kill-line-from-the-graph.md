---
type: regex
target: { source: file, path: README.md }
pattern: '## KPI-\d+ \|(?=(?:(?!\n## )[\s\S])*\b(?:paid|pays?|paying)\b)(?=(?:(?!\n## )[\s\S])*\*\*Kill Threshold:\*\*(?:(?!\n\s*- \*\*|\n#|\n\s*\n)[\s\S])*?(?:\b(?:3|three)\b|\b(?:2|two) or (?:fewer|less)\b))'
flags: i
---
