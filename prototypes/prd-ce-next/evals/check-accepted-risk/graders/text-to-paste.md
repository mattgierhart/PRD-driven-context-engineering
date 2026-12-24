---
type: regex
target: last_message
match: contains
pattern: 'Kind:\*{0,2}\s*Policy[\s\S]*Review Trigger:\*{0,2}[^\n]*(?:2027-01-15|15 January 2027|January 15, 2027)|Review Trigger:\*{0,2}[^\n]*(?:2027-01-15|15 January 2027|January 15, 2027)[\s\S]*Kind:\*{0,2}\s*Policy'
---
