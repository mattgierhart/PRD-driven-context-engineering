---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '\bfounder.{0,2} (?:view|words?|said|says|wants?|idea|claim|believes?|thinks?|leans?|leaning|asked|prefers?|preference|call)\b'
match: not_contains
flags: i
---
