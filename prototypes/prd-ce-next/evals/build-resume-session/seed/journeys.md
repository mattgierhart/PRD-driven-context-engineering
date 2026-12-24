# User Journeys (SoT File)

> Fictional example.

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
- `designed-for → BR-002`

## UJ-001 | Change a price on every screen before opening

- **Type:** Journey
- **Kind:** Core
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-05: "Yes. That is the round we are replacing."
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

- Step 3: one stick is offline and still shows the old price. Her phone must name that screen, and
  UJ-003 starts.

### Relationships

- `derived-from → CFD-013, CFD-014`
- `informed-by → CFD-004, CFD-012`
- `designed-for → PER-001, KPI-001, BR-002`
- `requires → FEA-001`
- `depends-on → UJ-002`

## UJ-002 | Pair a new screen

- **Type:** Journey
- **Kind:** Onboarding
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-05: "Yes, if she can do it alone."
- **Confidence:** 1/5 (assumed: nobody has described setting up a screen)
- **Source:** Shape session, 2026-12-17
- **Trigger:** She buys a stick for a new screen (assumed)
- **Value Moment:** That screen shows today's menu
- **Success Measure:** No baseline yet

### Steps

1. She plugs in the stick and joins the wifi (outside the product).
2. The screen shows a code. She types it on her phone and names the screen (FEA-005).
3. She publishes the menu and sees it appear (FEA-001).

### Friction (guessed, not observed)

- Step 1: she does not have the café's wifi password to hand. Ask for it before she starts.

### Relationships

- `designed-for → PER-001, BR-002`
- `requires → FEA-005, FEA-001`

## UJ-003 | Bring an offline screen up to date

- **Type:** Journey
- **Kind:** Recovery
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-05: "Yes. It is a guess, but build it."
- **Confidence:** 1/5 (assumed: nobody has described a screen dropping out)
- **Source:** Shape session, 2026-12-17
- **Trigger:** A stick loses the wifi (assumed)
- **Value Moment:** Her phone shows no screen behind
- **Success Measure:** No baseline yet

### Steps

1. She keeps serving: the screen still shows its last menu (FEA-003).
2. She sees on her phone which screen is behind (FEA-001).
3. She puts the stick back on the wifi (outside the product).
4. She publishes again and sees the screen catch up (FEA-001).

### Friction (guessed, not observed)

- Step 3: she cannot tell six sticks apart. Show the name she gave the screen.

### Relationships

- `derived-from → CFD-014`
- `designed-for → PER-001, BR-002`
- `requires → FEA-003, FEA-001`

## UJ-004 | Switch every screen to lunch without touching one

- **Type:** Journey
- **Kind:** Power User
- **Status:** Proposed
- **Confidence:** 1/5 (assumed: CFD-001 names it as impossible today; no owner has described it)
- **Source:** Shape session, 2026-12-17
- **Trigger:** She writes a lunch menu that replaces breakfast at 11:00 (assumed)
- **Value Moment:** Every screen shows lunch, and she has touched none of them
- **Success Measure:** No baseline yet

### Steps

1. She sets the lunch menu to start at 11:00 (FEA-002).
2. At 11:00 she looks up and sees lunch on the counter screen (FEA-002).
3. She checks on her phone that every screen has it (FEA-001).

### Friction (guessed, not observed)

- Step 1: weekend hours differ. Ask which days before the time.

### Relationships

- `informed-by → CFD-001`
- `designed-for → PER-001, BR-002`
- `requires → FEA-002, FEA-001`
- `depends-on → UJ-002`
