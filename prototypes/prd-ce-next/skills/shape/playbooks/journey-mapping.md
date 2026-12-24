# Playbook: journey mapping

Follow one person from the event that sends them to the product to the moment it pays off, then use
that path to test the scope. A step with no feature, or a feature with no step, is a finding. It ends
in `Journey` records, a short `Persona` when none exists, and sometimes a feature to add or cut. The
15 steps† in section 5 are a working number, uncalibrated.

## Contents

1. Read first
2. Questions to ask, in order
3. The smallest useful persona
4. Four kinds, in this order
5. Test the scope against the path
6. Tripwires, and what good looks like
7. What to write
8. Worked example

## 1. Read first

- The active P0 and P1 features, and the metric they serve. None? Run
  [feature-value-mapping](feature-value-mapping.md) first.
- The Value it should deliver, and the interviews behind it: they often hold the trigger and today's
  steps.
- The `Persona`, `Target` and `Avoid` records. Never map a journey for someone an Avoid rule excludes.

## 2. Questions to ask, in order

Trigger before steps, or the steps turn into a feature list. Payoff before friction, because trouble is
easier to spot once you know what they are trying to reach.

1. **"Whose journey is this? Do they use it, or pay for it?"** It belongs to whoever does the steps.
2. **"What makes them start?"** You want an event: "a supplier emails new prices". "They open the
   app" is a step: ask what happened before it. If no record shows the event, mark it "(assumed)" and
   pass the question to Explore.
3. **"What do they do today when that happens, and what do they work from?"** Use the Interview record
   if there is one.
4. **"What do they do first? And then?"** One action per step, in their words. No feature names yet.
5. **"When do they get the payoff?"** Something they see or have, with their own real data in it. "Saved"
   is not one.
6. **"Where might they get confused, frustrated or blocked?"** Take it step by step, and write a
   design hint next to each answer: "the sign-up email is slow, so use a magic link".
7. **"What must already be true before step 1?"** Each answer is another journey this one waits for.
8. **"How would we know it worked: how long, and for how many of them?"** Take both from the metric, or
   write "No baseline yet".
9. When all journeys are drawn: **"Which features are in no journey? Which steps have no feature?"**

<!-- MATT: your follow-up when they insist the journey starts with "they open the app" -->
<!-- MATT: how you find friction by watching people, instead of guessing it at a desk -->

## 3. The smallest useful persona

Write one only when a journey needs it and none exists. Three lines are enough:

- **What they do today:** how often, with what. The trigger and the first step come from here.
- **Uses it, pays for it, or both.** Eight job titles can be two people: one who uses it every day
  and one who approves the purchase.
- **What they are comfortable with** technically. That decides where the friction is.

Each line cites a record or says "assumed". Split two personas only when they behave differently, never
by age or title; most products need one or two.

## 4. Four kinds, in this order

Draw the one they asked for, and any it cannot start without. Name the rest in the report.

| Kind | It is this when | Map it |
|---|---|---|
| Onboarding | First-time users must do it | First: it gates the rest |
| Core | It delivers the main value | Next, by the metric each moves: activation before retention |
| Recovery | Something broke, or they are locked out | For the failure most likely to lose the user. It starts from any state, never "after" something |
| Power User | It goes beyond the main value | Last, once the main value has arrived |

IDs are not the order. `depends-on → UJ` links are, and Build sequences its work by them. They come from
the state a step assumes: a paired screen, a connected account.

## 5. Test the scope against the path

| You find | Then |
|---|---|
| A step no feature enables | Drop the step, or add the feature. If a P0 cannot run without it: Table Stakes, P0, 1/5, and `requires →` from that P0. If not, it needs [evidence like any other](feature-value-mapping.md) |
| A step that needs a P2 or P3 feature | Ask the person: raise the feature, or change the step |
| A P0 or P1 feature in no journey | You missed a use, so map it, or the feature is not needed, so cut it |
| A P2 feature in no journey | A good reason to cut it |
| 15 steps or more† | Split where the goal changes: set up, first result, invite others, upgrade. Place or cut every step: splits lose some |

<!-- MATT: the number of steps at which you split a journey, if it is below 15 -->

## 6. Tripwires, and what good looks like

| Trap | Signal | Fix |
|---|---|---|
| Feature-first | "1. Use FEA-001. 2. Use FEA-002" | Start from their goal, then attach features |
| Happy path only | No friction, no Recovery journey | Walk each step asking what goes wrong |
| Borrowed numbers | "70% finish on day one" from an example | Take the number from a KPI record |

<!-- MATT: what you do when the person doing the steps changes halfway through -->

Good looks like:

- You can fill in one sentence: "How does **[persona]** go from **[trigger]** to **[value moment]** using
  **[features]**?"
- It has a time and a share: "in under 5 minutes, for at least half the rounds".

## 7. What to write

- **`Journey`:** `Kind`, `Trigger`, `Value Moment`, `Success Measure`, `### Steps` with the feature ID in
  brackets, `### Friction`. Link `derived-from →` the Value it delivers, `designed-for →` its
  persona and, for Core, its KPI, `requires →` its features, `depends-on →` earlier journeys. Only
  `derived-from` and `informed-by` lend confidence.
- **`Persona`:** the three lines, `informed-by →` the records they cite.
- **`Feature`:** only for a gap this playbook found.
- **Nothing to write** when every feature already has a journey and nobody's path changed.
- **Hand-offs:** guessed friction goes to Explore as a question; the journey order goes to Build.

## 8. Worked example

Fictional, on `examples/signage/after`. PER-001 said who she is, not what she does, so it gains three
lines. No feature paired a screen, and nothing publishes to an unpaired one. So mapping UJ-002 added
FEA-005, and FEA-001 gained `requires → FEA-005`.

```markdown
## PER-001 | Multi-site café owner

- **Type:** Persona
- **Status:** Proposed
- **Confidence:** 1/5 (one interview)
- **Next Target:** Would move to 2/5 if a second interview confirms the role and screen count
- **Source:** Founder conversation, 2026-12-01; Shape session, 2026-12-17
- **Today:** Walks USB sticks to six screens at two cafés every Monday, 90 minutes (CFD-004)
- **Uses or Pays:** Does every update herself (CFD-004); that she also pays is assumed
- **Comfortable With:** Copying files to USB sticks (CFD-004); editing on a phone is assumed

### Statement

Owns one to three cafés, runs the menu and promotions personally, has no IT help, and keeps between
three and ten screens across sites.

### Relationships

- `informed-by → CFD-004`

## UJ-002 | Pair a new screen

- **Type:** Journey
- **Kind:** Onboarding
- **Status:** Proposed
- **Confidence:** 1/5 (assumed: nobody has described setting up a screen)
- **Source:** Shape session, 2026-12-17
- **Trigger:** She buys a stick for a new screen (assumed)
- **Value Moment:** That screen shows today's menu
- **Success Measure:** No baseline yet

### Steps

1. She plugs in the stick and joins the wifi. The screen shows a code (FEA-005).
2. She types the code on her phone and names the screen (FEA-005).
3. She publishes the menu and sees it appear (FEA-001).

### Friction (guessed, not observed)

- Step 1: she does not have the café's wifi password to hand. Ask for it before the code appears.

### Relationships

- `designed-for → PER-001`
- `requires → FEA-005, FEA-001`

## UJ-001 | Change a price on every screen before opening

- **Type:** Journey
- **Kind:** Core
- **Status:** Proposed
- **Confidence:** 2/5 (rests on CFD-012 and CFD-013; nobody has walked it)
- **Source:** Shape session, 2026-12-17
- **Trigger:** A price changes before the café opens (assumed: CFD-004 gives no reason or hour)
- **Value Moment:** Her phone shows the new price live on all six screens
- **Success Measure:** Under 5 minutes, in at least half the rounds (KPI-001)

### Steps

1. She changes the price once, on her phone (FEA-001).
2. She publishes to every screen at both cafés (FEA-001).
3. She checks that each screen has it (FEA-001).

### Friction (guessed, not observed)

- Step 3: one stick is offline and still shows the old price. Her phone must name that screen (FEA-001).

### Relationships

- `derived-from → CFD-013, CFD-014`
- `informed-by → CFD-004, CFD-012`
- `designed-for → PER-001, KPI-001`
- `requires → FEA-001`
- `depends-on → UJ-002`

## FEA-005 | Pair a screen with a code

- **Type:** Feature
- **Class:** Table Stakes
- **Priority:** P0
- **Status:** Proposed
- **Confidence:** 1/5 (no evidence of its own)
- **Next Target:** Would move to 2/5 if two owners pair a screen without help
- **Source:** Shape session, 2026-12-17

### Statement

She types the code a screen shows, and that screen joins her account. FEA-001 cannot run without it, so
no pilot can start.

### Done When

- An owner pairs a first screen with nobody helping

### Relationships

- `designed-for → KPI-002`
```

The report names what is open. FEA-003 (offline, P1) waits for a Recovery journey nobody has drawn.
FEA-002 (dayparts, P1) needs a journey or a cut. FEA-004 (sites, P2) could go.
