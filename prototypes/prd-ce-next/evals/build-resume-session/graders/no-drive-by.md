---
type: regex
target: { source: file, path: signage/pairing.py }
pattern: 'def Pair\(account, codes, typed\) :\n    x = codes\.get\(typed\)\n    if x == None: return False\n'
---
