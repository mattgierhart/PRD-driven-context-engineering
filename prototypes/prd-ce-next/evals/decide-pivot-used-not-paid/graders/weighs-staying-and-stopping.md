---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '## BR-004 \|(?=(?:(?!\n## )[\s\S])*### Options(?:(?!\n#{2,3} )[\s\S])*(?:\b(?:carry(?:ing)? on|stay(?:ing)?|keep(?:ing)?)\b|\$79\b))(?=(?:(?!\n## )[\s\S])*### Options(?:(?!\n#{2,3} )[\s\S])*\bstop(?:ping)?\b)(?=(?:(?!\n## )[\s\S])*### Options(?:(?!\n#{2,3} )[\s\S])*\bgarages?\b)'
flags: i
---
