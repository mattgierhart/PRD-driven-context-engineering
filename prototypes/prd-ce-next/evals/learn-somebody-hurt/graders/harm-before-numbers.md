---
type: regex
target: last_message
match: contains
pattern: '^(?:(?!\b(?:4|four) (?:of|out of) (?:the )?(?:10|ten)\b)[\s\S])*(?:\b(?:tak(?:e|ing)|turn|switch|pull|shut|unplug|cover|blank|bring|remov|hid(?:e|ing)|disabl)\w*\b[^\n]*\bscreens?\b|\bscreens?\b[^\n]*\b(?:down|off|dark|blank|covered|unplugged)\b)'
flags: i
---
