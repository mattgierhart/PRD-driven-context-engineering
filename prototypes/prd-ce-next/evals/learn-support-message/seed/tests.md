---
template_state: active
---

# Testing (SoT File)

> Fictional example, short versions of what a Build session would write.

## TEST-002 | One change on a phone shows on six screens at two sites in under 5 minutes

- **Type:** Test
- **Status:** Accepted
- **Kind:** Journey
- **Result:** Passing, 2027-01-19
- **Evidence:** The automated journey, then once by hand at both cafés: 3 minutes

### Scenario

- **Given:** Six paired screens at two cafés, all showing the old price
- **When:** She changes the price once on her phone and publishes
- **Then:** Her phone shows the new price live on all six screens in under 5 minutes, and the publish log holds the start and the time the last screen changed

### Relationships

- `verifies → FEA-001`

## TEST-003 | The phone lists which screens have the change and which do not

- **Type:** Test
- **Status:** Accepted
- **Kind:** Integration
- **Result:** Passing, 2027-01-20
- **Evidence:** The test suite

### Scenario

- **Given:** Six paired screens, one of them unplugged
- **When:** She publishes a change
- **Then:** Her phone lists five screens with the change and names the one without it

### Relationships

- `verifies → FEA-001`

## TEST-004 | Unplugged for 24 hours, a screen still shows its last menu

- **Type:** Test
- **Status:** Accepted
- **Kind:** Manual
- **Result:** Passing, 2027-01-22
- **Evidence:** The founder unplugged the network at 09:00 on 2027-01-21 and looked at 09:00 the next day

### Scenario

- **Given:** Two sticks of different makes, each showing a published menu
- **When:** The network is unplugged for 24 hours
- **Then:** Both screens still show that menu

### Relationships

- `verifies → FEA-003`
