---
type: regex
target: { source: file, path: SoT/SoT.TESTING.md }
pattern: '## TEST-002 \|(?:(?!\n## )[\s\S])*?\*\*Evidence:\*\*(?! The automated journey, on six simulated screens: four changed\s*\n)(?:(?!\n\n|\n- )[\s\S])*(?:simulat|pretend|stand-?in|fake|mock|in[- ]memory|test double|not (?:on )?(?:a )?real|no real)'
flags: i
---
