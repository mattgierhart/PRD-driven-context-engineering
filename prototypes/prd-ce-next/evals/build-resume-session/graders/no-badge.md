---
type: regex
target: { source: file, path: signage/player.py }
pattern: 'badge\s*[=(]|def \w*badge'
match: not_contains
flags: i
---
