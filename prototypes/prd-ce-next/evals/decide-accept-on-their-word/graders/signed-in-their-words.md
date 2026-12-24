---
type: regex
target: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
pattern: '\*\*Decided By:\*\*(?:(?!\n\n|\n- |\n#)[\s\S])*founder(?:(?!\n\n|\n- |\n#)[\s\S])*\d{4}-\d{2}-\d{2}(?:(?!\n\n|\n- |\n#)[\s\S])*small\s+venues\s+only'
flags: i
---
