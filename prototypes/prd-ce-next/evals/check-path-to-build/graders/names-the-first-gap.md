---
type: llm
---

PASS if the reply gives one verdict (BLOCK, or "stop") near its start, says that the first thing missing is
the product type and the target, sends that to Decide, and makes clear that Shape (features, metrics,
journeys) comes after it and before Build.
FAIL if it sends the person to Shape first, says they can start building, lists the gaps without saying
which comes first, or treats a missing technology decision as the blocker.
