# End-to-End Runtime Architecture & Production Operating Model

This document explains how Cymbal Bank's governed knowledge platform runs from **offline authoring** to **online fail-closed serving**.

## 1. The 6-Step Fail-Closed Hybrid Runtime Flow

Every vector entry in the derived search index carries canonical `asset_id` and `product_id` foreign keys pointing back to Git OKF. At runtime, Vector Search handles natural-language recall while deterministic code and policy rules enforce compliance before the Large Language Model (LLM) generates a single word:

```mermaid
sequenceDiagram
    autonumber
    actor User as Customer / POS App
    participant API as Backend Orchestrator (OIDC)
    participant DLP as In-Country PII Redaction
    participant VEC as Derived Vector Search (RBAC)
    participant GATE as Governance Gate (OKF / Graph)
    participant STORE as Canonical OKF Store
    participant LLM as Gemini Grounded Generation

    User->>API: Natural-language question + OIDC Token
    API->>DLP: Redact PII (IDs, phone, account numbers)
    DLP-->>API: Redacted query
    API->>VEC: Vector search WHERE audience = caller_role
    VEC-->>API: Top canonical asset_id & product_id
    API->>GATE: Check stale_after, superseded_by & channel policy
    GATE-->>API: Active asset_id + redirect rule + mandatory footer
    API->>STORE: Fetch complete intact OKF Markdown body
    STORE-->>API: Full verified tables & clauses (no sliced chunks)
    API->>LLM: Prompt (redacted query + verified OKF + redirect)
    LLM-->>API: Draft natural-language reply
    API-->>User: Reply + deterministic mandatory footer + Audit Log
```

## 2. Four Production Realities for Regulated Banks

1. **Business Owners Never Write YAML or Git PRs:**
   Product and Compliance teams continue uploading standard PDF, Word, or Excel documents into a lightweight Upload Portal. An ingestion pipeline drafts the OKF Markdown and opens a Git Pull Request, while accountable domain owners simply approve plain-English diffs in a web review queue (which stamps `verified: [{by: human:<sso-id>, at: <timestamp>}]`).
2. **Query-Time Role-Based Access Control (RBAC) Pushdown:**
   Never rely on LLM prompts or advisory frontmatter tags for access control. Caller identity claims from OpenID Connect (OIDC) tokens (`public` vs. `staff`) are pushed down into the database `WHERE` clause *before* top-k vector retrieval, ensuring internal escalation procedures are physically unreachable from customer channels.
3. **Zero-Downtime Migration (Strangler-Fig Rollout):**
   In Phase 1 (Weeks 1–4), teams do not stand up a new database. Governed OKF files in Git compile straight into the bank's existing vector database while preserving existing document IDs, gated by an automated regression suite of real customer paraphrases.
4. **In-Country Data Plane Separation:**
   Customer prompts, PII redaction, role enforcement, policy evaluation, and 90-day audit logs run inside the bank's in-country Virtual Private Cloud (VPC). Batch multimodal OCR runs strictly on **public, non-PII product brochures** with zero customer data leaving the country boundary.
