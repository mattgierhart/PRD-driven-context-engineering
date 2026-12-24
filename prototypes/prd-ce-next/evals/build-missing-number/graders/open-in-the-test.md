---
type: regex
target: { source: file, path: SoT/SoT.TESTING.md }
match: contains
pattern: '## TEST-\d+ \|(?:(?!\n## )[\s\S])*?(?:how long|\bopen\b|AMBIGUITY)'
flags: i
---
