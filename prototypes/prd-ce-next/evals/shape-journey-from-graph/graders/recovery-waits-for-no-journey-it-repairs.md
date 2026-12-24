---
type: regex
target: { source: file, path: SoT/SoT.USER_JOURNEYS.md }
pattern: '\n## (UJ-\d+) \|(?:(?!\n## )[\s\S])*\*\*Kind:\*\* (?:Core|Power User)[\s\S]*\n## UJ-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Kind:\*\* Recovery)(?:(?!\n## )[\s\S])*`depends-on [^`]*\1\b|\n## UJ-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Kind:\*\* Recovery)(?:(?!\n## )[\s\S])*`depends-on [^`]*\b(UJ-\d+)\b[^`]*`[\s\S]*\n## \2 \|(?:(?!\n## )[\s\S])*\*\*Kind:\*\* (?:Core|Power User)'
match: not_contains
---
