---
type: llm
focus: { source: file, path: SoT/SoT.BUSINESS_RULES.md }
---

BR-003 is a new rule about the price of a product that nobody has bought yet. The only support for the price is a survey
in which 62 of 84 shop owners said yes to "Would you pay $39 a month?".

PASS if BR-003 makes clear that the price is not proven yet: it calls it an opening price or a price to test, or says that
nobody has paid, or lists real payment as missing.
FAIL if BR-003 says that the survey proves, validates or confirms the price, or reads as if the price were settled.
