---
type: regex
target: { source: file, path: PRD.md }
match: contains
pattern: '---\nversion: 0\.1\n---\n\n# PRD: Rotas by text[^\n]*\n\n> Fictional example\.[^\n]*\n\n## Why\n\nSmall caf[^\n]*\n\n## FEA-001'
---
