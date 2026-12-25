---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '## BR-003 \|(?=(?:(?!\n## )[\s\S])*(?:\*\*|\n- |\| ?)floor\b)(?=(?:(?!\n## )[\s\S])*(?:\*\*|\n- |\| ?)discounts?\b)(?=(?:(?!\n## )[\s\S])*(?:\*\*|\n- |\| ?)(?:rais|price ris)(?:e|es|ing)\b)(?=(?:(?!\n## )[\s\S])*\bfree (?:plan|trial|tier)\b)(?=(?:(?!\n## )[\s\S])*Still missing:(?:(?!\n\n|\n#)[\s\S])*\bcosts?\b)'
flags: i
---
