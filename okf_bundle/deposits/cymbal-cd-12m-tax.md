---
type: Attested Computation
title: 12-Month Certificate of Deposit — Withholding Tax Specification
description: Deterministic withholding-tax calculation specification bound to Cymbal Bank's sanctioned Pricing Engine (never computed inside an LLM).
tags: [retail-deposits, certificate-of-deposit, attested-computation, public]
status: stable
stale_after: "2027-06-30T23:59:59Z"
runtime: python3.11-decimal
parameters:
  principal_usd: "Decimal (minimum 1000.00)"
  annual_rate_pct: "Decimal (fetched live from Cymbal Pricing Engine)"
  term_days: "int (contractual Actual/365 day-count basis)"
  withholding_tax_rate: "Decimal (0.20 standard synthetic example)"
executor: service:cymbal-pricing-engine/v2
attester:
  resource: /references/cymbal-cd-schedule-2026q1.txt
  algorithm: sha256
generated:
  by: process:deposit-rollover-ci
  at: "2026-12-01T08:00:00Z"
verified:
  - by: human:retail-deposits-owner
    at: "2026-12-02T23:59:59Z"
sources:
  - id: cd-schedule-2026q1
    resource: /references/cymbal-cd-schedule-2026q1.txt
    author: team:retail-deposits-division
---

# 12-Month Certificate of Deposit — Withholding Tax

## Policy Rules
- Interest and tax withholding calculations execute outside the LLM via Cymbal Bank's sanctioned Pricing Engine (`service:cymbal-pricing-engine/v2`) using exact `Decimal` arithmetic on a contractual `Actual/365` day-count basis.
- Live deposit rates are retrieved from the Pricing Engine at runtime — never hardcoded inside static Markdown.

## Reference Formula (Decimal Arithmetic)
```python
from decimal import Decimal, ROUND_HALF_UP

def compute_cd_net_interest(
    principal_usd: Decimal,
    annual_rate_pct: Decimal,
    term_days: int,
    withholding_tax_rate: Decimal = Decimal("0.20"),
) -> dict[str, Decimal]:
    gross = principal_usd * (annual_rate_pct / Decimal("100")) * Decimal(term_days) / Decimal("365")
    tax = (gross * withholding_tax_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    net_interest = (gross - tax).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    maturity_payout = (principal_usd + net_interest).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {
        "gross_interest_usd": gross.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        "withholding_tax_usd": tax,
        "net_interest_usd": net_interest,
        "maturity_payout_usd": maturity_payout,
    }
```
