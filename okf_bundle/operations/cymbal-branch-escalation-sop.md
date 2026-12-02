---
type: procedure
title: Branch Lending Exception & Escalation Procedure (Staff Only)
description: Internal frontline escalation steps and approval codes for branch loan officers (strictly restricted to authenticated staff via server-side RBAC).
tags: [branch-operations, retail-lending, staff-only]
status: stable
stale_after: "2027-06-30T23:59:59Z"
generated:
  by: human:lending-ops-steward
  at: "2026-12-01T08:00:00Z"
verified:
  - by: human:lending-ops-owner
    at: "2026-12-02T23:59:59Z"
sources:
  - id: branch-esc-sop-v2
    resource: /references/cymbal-branch-escalation-v2.txt
    author: team:lending-operations-division
---

# Branch Lending Exception & Escalation Procedure (Internal Staff Only)

- **Access Boundary:** Restricted to authenticated branch staff (`audience: staff`). Never exposed to public customer or merchant channels.
- **Exception Code:** Route manual affordability overrides via **Cymbal Staff Origination Portal** using internal queue code `ESC-LEND-402` and **Loan Disclosure API v2** (`API-V2-LOAN-DISCLOSURE`).
