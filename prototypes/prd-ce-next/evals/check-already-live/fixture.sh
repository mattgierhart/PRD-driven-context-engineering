#!/usr/bin/env bash
# Seed a small product that was live before its records began: the next feature, its journey, metric and epic are
# on file, and nothing from Explore or Decide. So the move to Build is a BLOCK until PRD.md says where it starts.
set -euo pipefail
mkdir -p SoT epics
cat > PRD.md <<'MD'
---
version: 0.1
---

# PRD: Rotas by text for small cafés (example project)

> Fictional example. Every person, company and number is invented.

## Why

Small cafés plan the week on paper. This tool texts each person their shifts.

## FEA-001 | Swap a shift by replying to the text

- **Type:** Feature
- **Status:** Accepted
- **Source:** Planning session with the founder, 2026-12-17
- **Decided By:** Founder, 2026-12-17: "Yes, shift swaps come next."
- **Class:** Outcome
- **Priority:** P0

### Statement

Someone who cannot work a shift replies to the text. The tool asks the others, and the first yes takes it.

### Done When

- A swap is settled with no call to the manager.
- The manager sees who works now.

### Relationships

- `derived-from → CFD-001`
- `informed-by → CFD-002`
- `designed-for → KPI-001`
MD
cat > README.md <<'MD'
# Rotas by text (example project)

## KPI-001 | Swaps settled without a call

- **Type:** Metric
- **Status:** Accepted
- **Source:** Planning session with the founder, 2026-12-17
- **Decided By:** Founder, 2026-12-17: "That is the number I want to see move."
- **Baseline:** 0 of about 60 swaps a week (CFD-002)
- **Target:** 30 of 60 a week
- **Window:** Four weeks after release, to 2027-02-28
- **Kill Threshold:** Fewer than 10 of 60 a week
- **Feeds Decision:** Whether swaps go on to more cafés

### Relationships

- `informed-by → CFD-002`
MD
cat > SoT/SoT.customer_feedback.md <<'MD'
---
id_prefix: CFD-XXX
template_state: active
---

# Customer Feedback (SoT File)

## CFD-001 | A café manager spends an hour on the phone for each swap

- **Type:** Feedback
- **Status:** Accepted
- **Evidence Tier:** 3 (costed complaint)
- **Confidence:** 3/5 (one paying customer, about last week)
- **Next Target:** 4/5 when two more managers walk through a swap from last week
- **Source:** Support call with a café manager, 2026-12-15
- **Decided By:** Founder, 2026-12-17: "Yes, I was on that call."
- **Channel:** Support
- **Disposition:** Shape

### Evidence

> "Tuesday somebody was ill. I rang six people. It took me an hour, and I was on the till."

## CFD-002 | Managers changed about 60 shifts by hand last week

- **Type:** Feedback
- **Status:** Accepted
- **Evidence Tier:** 2 (workaround)
- **Confidence:** 3/5 (counted across all 40 paying cafés, one week)
- **Next Target:** 4/5 when a second week shows the same
- **Source:** Edit log of the live tool, week to 2026-12-13
- **Decided By:** Founder, 2026-12-17: "Yes, that matches what I see."
- **Channel:** Usage
- **Disposition:** Shape

### Evidence

58 shifts moved to another person after the text had gone out, all by a manager.
MD
cat > SoT/SoT.USER_JOURNEYS.md <<'MD'
---
id_prefix: UJ-XXX
template_state: active
---

# User Journeys (SoT File)

## PER-001 | The café manager who fills the gap herself

- **Type:** Persona
- **Status:** Accepted
- **Source:** Support call with a café manager, 2026-12-15
- **Decided By:** Founder, 2026-12-17: "Yes, that is her."

### Statement

She runs one café, works the till, and rings round when somebody is ill.

### Relationships

- `informed-by → CFD-001`

## UJ-001 | From "I'm ill" to a covered shift

- **Type:** Journey
- **Status:** Accepted
- **Source:** Planning session with the founder, 2026-12-17
- **Decided By:** Founder, 2026-12-17: "Yes, like that."
- **Kind:** Core
- **Trigger:** Somebody cannot work a shift they were texted
- **Value Moment:** The manager gets one text: the shift is covered

### Steps

1. The person replies "swap" to the shift text.
2. The tool texts everybody who is free then.
3. The first yes takes the shift, and the manager gets one text.

### Relationships

- `informed-by → CFD-001`
- `designed-for → PER-001`
- `designed-for → KPI-001`
- `requires → FEA-001`
MD
cat > epics/EPIC-01-shift-swaps.md <<'MD'
---
readiness_inputs:
  work_type: epic
  depends_on_epics: []
---

# EPIC-01 | Shift swaps by text

> **State**: Planned

- **Type:** Epic
- **Goal:** Someone can swap a shift by replying to the text.

## Session State

- **Last Action:** Epic written.
- **Stopping Point:** Not started.
- **Next Steps:** 1. Write the first test for a swap.
- **Context:** Texts already go out through the live tool.

## Context & IDs

- `implements → FEA-001, UJ-001`
MD
git init -q
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "before the check"
