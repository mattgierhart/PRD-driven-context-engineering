<!-- Authoring template for skills/<verb>/playbooks/<name>.md. Copy everything below the author notes,
replace each [bracket], and delete what does not apply. -->

> **How this is evaluated**: This skill's output is scored by `scripts/readiness.py` (a deterministic, $0, no-LLM proxy). Clearing the readiness floor makes the evidence eligible for owner gate review; only an approved PRD transition authorizes advancement. Padding inputs to move the score without moving the evidence is a *frozen-replay defect*. See [`PRINCIPLES.md` P7](../../../../.claude/skills/PRINCIPLES.md).

Author notes (do not copy these or the note above, which is v1's wording, kept word for word):

- One method, carried out with the person. Aim for 1,300 words; 1,700 is the limit.
- Keep the source's numbers exact, and say what they were calibrated on when the source says so.
  Every rule traces to a source skill, a ledger, or a named public framework.
- Do not repeat the protocol or the front door. Link to them.
- No v1 skill names or stage numbers, no em dashes, no emoji. Name a source framework once.
- Mark places for the author's own practice with at most four comments, each specific:
  `<!-- MATT: the question you ask when an owner says every feature is P0 -->`.
- Records in a fenced markdown block are tested: `tests/test_playbook_examples.py` adds them to
  `examples/signage/after` and fails on any `check` error. A record there may state more than 1/5
  only if it links to records that exist in that example or in the same playbook and that earn or lend
  that much: two evidence records or a 2/5 claim for 2/5, never one strong interview. Show a wrong
  record in a plain fence, so the test skips it.

---

# Playbook: [method name]

[One paragraph: what this does for the person, when to run it, and the graph change it leads to.
Name the source framework here, once.]

## Contents

1. Read first
2. Questions to ask, in order
3. [The moves]
4. Tripwires
5. What good looks like
6. What to write
7. Worked example

## 1. Read first

[Which records to pull with `related` or `orient --for`, and what has to be true before starting.
Say what to do when it is not: go to another playbook, or stop.]

## 2. Questions to ask, in order

Ask one or two at a time. [Why this order.]

1. **"[The question, in words a person would say.]"** [What a good answer sounds like, and what a
   weak answer tells you.]

## 3. [The moves]

[The steps, decision tables, and numbers.]

| [Situation] | [What to do] | [Number or limit] |
|-------------|--------------|-------------------|
| | | |

## 4. Tripwires

| Trap | Signal | Fix |
|------|--------|-----|
| [Named failure] | [What you would see or hear] | [What to do instead] |

## 5. What good looks like

- [A test someone else could apply.]

## 6. What to write

- **[Record type]:** [fields that matter here, and its links]. [When there is nothing to write, say so
  in the report and stop.]
- **Hand-off, not a write:** [what belongs to another verb].

## 7. Worked example

[One or two lines of story from the signage example, then only the records this playbook writes.]

```markdown
## [ID] | [A finding or a choice, not a topic]

- **Type:** [Type]
- **Status:** Proposed
- **Confidence:** [n]/5 ([basis])
- **Next Target:** [The evidence that would raise it]
- **Source:** [Session or source, date]

### Relationships

- `[predicate] → [ID]`
```
