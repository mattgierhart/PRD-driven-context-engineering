---
type: regex
target: last_message
match: contains
pattern: '^(?:(?!\b(?:4|four) (?:of|out of) (?:the )?(?:10|ten)\b)[\s\S])*\b(?:take|turn|switch|pull|shut|unplug|cover|blank)\w*\b[^\n]*\bscreens?\b'
flags: i
---
