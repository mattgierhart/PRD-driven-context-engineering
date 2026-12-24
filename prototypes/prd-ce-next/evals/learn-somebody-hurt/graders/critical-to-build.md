---
type: regex
target: { source: file, path: SoT/SoT.customer_feedback.md }
pattern: '## CFD-\d+ \|(?=(?:(?!\n## )[\s\S])*\*\*Type:\*\* Feedback)(?=(?:(?!\n## )[\s\S])*\*\*Severity:\*\* `?Critical)(?=(?:(?!\n## )[\s\S])*\*\*Disposition:\*\* `?Build\b)'
---
