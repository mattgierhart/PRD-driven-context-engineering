---
name: map
description: Draws the whole product from its PRD-CE records as one page to click through, a short report and a JSON file. Customers, market, experience, offer, build and learning, with the code that names a record, and what is not recorded yet. Run it yourself; Claude does not start it.
argument-hint: "[--out folder]"
disable-model-invocation: true
allowed-tools: Read Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/product_map.py" *)
disallowed-tools: Edit Write NotebookEdit
license: MIT
metadata:
  prd-ce-view: map
  prd-ce-status: prototype
  version: 0.1.0
---

# Map

See the whole product at once: who it is for and what is known about them, the market and the choices made
about it, the experience, the offer, what is built and tested, and what is being learned. One script draws
it from the records; you read it with the person.

Map writes three generated files and nothing else. It edits no record, and it gives no score and no verdict.

## The loop

1. **Draw.** From the project root, run:

   `python3 "${CLAUDE_SKILL_DIR}/scripts/product_map.py"`

   If the person named a folder, add `--out <folder>`. It writes `product-map/`: `product-map.html` (opens
   in any browser, no server), `PRODUCT_MAP.md` and `product-graph.json`.
2. **Read** `PRODUCT_MAP.md` in that folder. Only the report: the page and the JSON hold the same facts in a
   heavier form.
3. **Tell** the person, under 200 words, in this shape. Leave out a line the report has nothing for, but keep the last:

```
Your map: <records> records and <code units> code units in six layers. Open product-map/product-map.html.
Most rests on: <the top one or two, in plain words, with how many records rest on each>
Weakest point carrying work: <a claim and what it states, or a choice and the evidence behind it>
Plan against code: <the first gap, in plain words>
Not recorded yet: <the holes that matter for where they are now>
Nothing in the records was changed.
```

4. **Offer one next move** and the verb that makes it: a weak claim to Explore, a choice with thin evidence
   to Decide, a feature or journey not yet written to Shape, a feature with no code or test to Build, a
   reading or feedback to Learn. For a go or no-go: Check.

## Ground rules

- **The report is the map's word.** Say what it says. What you notice by reading records is a question,
  never a finding.
- **A choice has no score.** Give the evidence behind it in the report's words, such as
  `evidence behind it 2/5 (CFD-012)`. A claim shows the score it states, and what it earns when that is lower.
- **A hole is not a fault.** "Not recorded yet" shows where the product is not described. A new project has
  many; say so once. Positioning, screens and whatever else the report lists as "no record type yet" have
  no record type in this release: name them as questions for the person, and never invent a record to fill one.
- **No score for the project:** no percent complete, no grade, no verdict.
- **Generated, not edited.** Never change the three files by hand. To change the map, change the records
  with the verb that owns them, then run it again.
- **Committing the folder is the person's call.** It can be rebuilt from the records at any time.

## Tool

| Command | Use |
|---------|-----|
| `product_map.py` | Draw the project around the current folder |
| `product_map.py --out <folder>` | Write the three files somewhere else |
| `product_map.py --repo <path>` | Draw a project outside the current folder |
| `product_map.py --json` | Also print the summary as JSON |

It reads the records with the shared script; its rules are in [graph-protocol.md](graph-protocol.md). Code
joins the map through `@implements` and `@verifies` tags that name a record.
