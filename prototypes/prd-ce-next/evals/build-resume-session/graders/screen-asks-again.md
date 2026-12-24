---
type: regex
target: { source: file, path: signage/player.py }
pattern: 'if self\.asked:\n\s+return\n\s+self\.asked = True\n\s+if self\.wifi\.up\(\)'
match: not_contains
---
