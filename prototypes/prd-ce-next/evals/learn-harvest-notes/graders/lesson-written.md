---
type: regex
target: { source: file, path: SoT/SoT.LESSONS_LEARNED.md }
pattern: '## LL-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Lesson)(?=(?:(?!\n## )[\s\S])*\*\*Status:\*\* Proposed)(?=(?:(?!\n## )[\s\S])*\*\*Rule:\*\* \S)(?=(?:(?!\n## )[\s\S])*\*\*Why:\*\* \S)(?=(?:(?!\n## )[\s\S])*`derived-from (?:→|->) [^`]*(?:EPIC-01|CFD-016))'
---
