---
template_state: active
---

# Testing (SoT File)

> Fictional example: the seven tests as they stand when the session of 2027-01-13 ended.

## TEST-001 | An owner pairs a first screen with nobody helping

- **Type:** Test
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-06: "Go. Pairing first."
- **Kind:** Manual
- **Result:** Passing, 2027-01-12
- **Evidence:** The founder watched one café owner do it. Nobody spoke

### Scenario

- **Given:** A new account, a new stick plugged into a screen, and the wifi password to hand
- **When:** She types the code from the screen into her phone
- **Then:** The screen shows today's menu, and nobody has helped her

### Relationships

- `verifies → FEA-005, UJ-002`

## TEST-002 | One change on a phone shows on six screens at two sites in under 5 minutes

- **Type:** Test
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-06: "Go. Pairing first."
- **Kind:** Journey
- **Result:** Failing, 2027-01-13
- **Evidence:** The automated journey, on six simulated screens: four changed

### Scenario

- **Given:** Six paired screens at two cafés, all showing the old price
- **When:** She changes the price once on her phone and publishes
- **Then:** Her phone shows the new price live on all six screens in under 5 minutes, and the publish log holds the start and
  the time the last screen changed

### Relationships

- `verifies → FEA-001, UJ-001`

## TEST-003 | The phone lists which screens have the change and which do not

- **Type:** Test
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-06: "Go. Pairing first."
- **Kind:** Integration
- **Result:** Not run

### Scenario

- **Given:** Six paired screens, one of them unplugged
- **When:** She publishes a change
- **Then:** Her phone lists five screens with the change and names the one without it

### Relationships

- `verifies → FEA-001`

## TEST-004 | Unplugged for 24 hours, a screen still shows its last menu

- **Type:** Test
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-06: "Go. Pairing first."
- **Kind:** Manual
- **Result:** Not run

### Scenario

- **Given:** Two sticks of different makes, each showing a published menu
- **When:** The network is unplugged for 24 hours
- **Then:** Both screens still show that menu

### Relationships

- `verifies → FEA-003`

## TEST-005 | A screen that was offline catches up when she publishes again

- **Type:** Test
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-06: "Go. Pairing first."
- **Kind:** Journey
- **Result:** Not run

### Scenario

- **Given:** One of six screens was offline at the last publish, and her phone names it as behind
- **When:** The stick is back on the wifi and she publishes again
- **Then:** That screen shows the current menu, and her phone shows no screen behind

### Relationships

- `verifies → UJ-003`

## TEST-006 | A lunch menu set for 11:00 replaces breakfast on every screen within a minute

- **Type:** Test
- **Status:** Proposed
- **Kind:** Journey
- **Result:** Not run

### Scenario

- **Given:** Every screen shows breakfast, and a lunch menu is set for 11:00
- **When:** It is 11:00
- **Then:** Every screen shows lunch by 11:01, and nobody has touched one

### Relationships

- `verifies → FEA-002, UJ-004`

## TEST-007 | A wrong code pairs nothing, and the phone says so

- **Type:** Test
- **Status:** Accepted
- **Decided By:** Founder, 2027-01-06: "Go. Pairing first."
- **Kind:** Integration
- **Result:** Passing, 2027-01-12
- **Evidence:** The test suite: `python3 -m unittest discover -s tests`

### Scenario

- **Given:** A screen that shows the code 4821, and an account with no screens
- **When:** She types 4812 into her phone
- **Then:** Her phone says "No screen shows that code", and her account still has no screens

### Relationships

- `verifies → FEA-005`
