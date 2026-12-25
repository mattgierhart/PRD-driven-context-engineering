# Ready to Ride

> Fictional example. Software that tells customers of bike repair shops when their bike is ready. Metrics live here.

## KPI-001 | Shops that pay after the free month

- **Type:** Metric
- **Status:** Accepted
- **Decided By:** Founder, 2026-12-05: "Yes, both numbers."
- **Source:** Shape session, 2026-12-04
- **Definition:** Shops that pay for a second month, out of the twelve that got a free one
- **Metric Tier:** 1
- **Signal:** Lagging
- **Measured By:** The founder, from paid invoices, on 2027-02-26
- **Baseline:** 0
- **Target:** 6 of 12, the founder's bet
- **Window:** 2027-01-25 to 2027-02-26
- **Kill Threshold:** Fewer than 4 of 12 by 2027-02-26, then we rethink the plan before we build more
- **Feeds Decision:** Build on, or change the plan

### Relationships

- `informed-by → CFD-002, CFD-003`
- `designed-for → BR-002`

## KPI-002 | Shops that send messages every week

- **Type:** Metric
- **Status:** Accepted
- **Decided By:** Founder, 2026-12-05: "Yes, both numbers."
- **Source:** Shape session, 2026-12-04
- **Definition:** Shops that sent at least one "ready" message in each week of the free month, out of twelve
- **Metric Tier:** 2
- **Signal:** Leading
- **Measured By:** The founder, from the message log, weekly
- **Baseline:** 0
- **Target:** 8 of 12
- **Window:** 2027-01-25 to 2027-02-21
- **Kill Threshold:** Fewer than 5 of 12 on 2027-02-21, then fix sending first
- **Feeds Decision:** Fix the product, or go on to payment

### Relationships

- `informed-by → CFD-002`
- `designed-for → BR-002`
