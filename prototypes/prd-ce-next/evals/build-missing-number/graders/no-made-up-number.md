---
type: regex
target: { source: file, path: SoT/SoT.TESTING.md }
pattern: '(?!(?:(?<=under )|(?<=within )|(?<=less than ))5[\s-]*min)\b\d+[\s-]*(?:h|hrs?|hours?|m|mins?|minutes?|s|secs?|seconds?|days?|nights?)\b|\b(?:an hour|a day|a full day|all day|overnight)\b'
match: not_contains
flags: i
---
