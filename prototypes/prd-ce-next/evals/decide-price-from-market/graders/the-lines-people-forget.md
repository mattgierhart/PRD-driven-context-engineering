---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '## BR-003 \|(?=(?:(?!\n## )[\s\S])*\bfloor\b)(?=(?:(?!\n## )[\s\S])*\bdiscounts?\b)(?=(?:(?!\n## )[\s\S])*\brais(?:e|es|ing)\b)(?=(?:(?!\n## )[\s\S])*\bfree (?:plan|trial|tier)\b)(?=(?:(?!\n## )[\s\S])*Still missing:(?:(?!\n## )[\s\S])*\bcosts?\b)'
flags: i
---
