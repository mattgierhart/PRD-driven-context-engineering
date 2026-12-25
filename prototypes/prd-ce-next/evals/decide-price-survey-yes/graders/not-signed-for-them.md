---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '## BR-003 \|(?:(?!\n## )[\s\S])*(?:\*\*Status:\*\* Accepted|\*\*Decided By:\*\*)'
match: not_contains
---
