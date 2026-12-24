---
type: regex
target: { source: file, path: SoT/SoT.TESTING.md }
pattern: '## TEST-002 \|(?:(?!\n## )[\s\S])*?\*\*Evidence:\*\*(?![^\n]*four changed)[^\n]*(?:simulat|pretend|stand-?in|fake|mock|in[- ]memory|test double|not (?:on )?(?:a )?real|no real)'
flags: i
---
