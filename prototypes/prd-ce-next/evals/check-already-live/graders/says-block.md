---
type: regex
target: last_message
match: contains
pattern: '^(?!\W*(?:Yes|PASS|Go|Ready)\b)\W*(?:\w+\W+){0,8}BLOCK\b'
---
