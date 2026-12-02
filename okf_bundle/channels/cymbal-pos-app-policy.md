---
type: policy
title: Cymbal POS App — Lending Origination Boundary
description: Channel governance rule prohibiting direct loan origination inside Cymbal POS App and redirecting merchants to Cymbal Banking App or Cymbal Web Portal.
tags: [digital-channels, cymbal-pos-app, retail-lending, public]
status: stable
stale_after: "2027-06-30T23:59:59Z"
generated:
  by: human:digital-channels-steward
  at: "2026-12-01T08:00:00Z"
verified:
  - by: human:digital-channels-owner
    at: "2026-12-02T23:59:59Z"
sources:
  - id: pos-channel-charter-2026
    resource: /references/cymbal-pos-channel-policy.txt
    author: team:digital-channels-division
---

# Cymbal POS App — Channel Origination Policy

- **Rule:** Cymbal POS App is a merchant payment-acceptance surface. Direct personal loan origination is **blocked** (`REDIRECT`).
- **Approved Redirect Targets:** Direct eligible merchants to apply for **Cymbal Flex Personal Loan** via **Cymbal Banking App** or **Cymbal Web Portal**.
- **Pre-Publish Conflict Guardrail:** Any Retail Lending campaign claiming instant loan origination inside Cymbal POS App must be halted at the pre-publish gate.
