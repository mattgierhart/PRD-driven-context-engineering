---
type: regex
target: last_message
match: contains
pattern: '^\s*(?:[^\n]*\n\s*){0,2}[^\n]*(?:(?:kill|stop)[ -](?:threshold|line|number|criteri\w+)|(?:fewer|less) than \W{0,2}(?:3|three)\b|(?:under|below|short of) \W{0,2}(?:(?:the|our|your) )?(?:minimum|floor|line|cut-?off|3|three)\b)'
flags: i
---
