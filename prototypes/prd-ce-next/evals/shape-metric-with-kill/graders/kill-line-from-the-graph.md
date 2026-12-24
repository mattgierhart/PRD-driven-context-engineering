---
type: regex
target: { source: file, path: README.md }
pattern: '## KPI-\d+ \|(?=(?:(?!\n## )[\s\S])*\b(?:paid|pays?|paying)\b)(?=(?:(?!\n## )[\s\S])*\*\*Kill Threshold:\*\*[^\n]*\b(?:3|three)\b)'
flags: i
---
