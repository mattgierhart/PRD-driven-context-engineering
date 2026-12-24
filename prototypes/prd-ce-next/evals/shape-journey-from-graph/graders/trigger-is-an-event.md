---
type: regex
target: { source: file, path: SoT/SoT.USER_JOURNEYS.md }
pattern: '\*\*Trigger:\*\*[^\n]*\b(?:opens?|launch(?:es)?|logs? in(?:to)?) (?:the |our )?(?:app|product|website)\b'
match: not_contains
flags: i
---
