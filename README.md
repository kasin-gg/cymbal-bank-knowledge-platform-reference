# Cymbal Bank — Enterprise Knowledge Platform Reference Architecture

A **100% synthetic, vendor-neutral retail banking reference repository** showing how to build a governed enterprise knowledge layer for AI assistants using **Open Knowledge Format (OKF v0.3)**, **Hybrid Vector + Policy Retrieval**, **automated Git Continuous Integration (CI) trust-decay checks**, and **5-Hop Property Graph regulatory lineage**.

> **Synthetic Data Notice:** Every product, rate, policy, channel, and regulatory identifier in this repository belongs to **Cymbal Bank**, a fictional retail bank created strictly for reference architecture and engineering demonstrations.

---

## Why This Architecture Exists

Standard Retrieval-Augmented Generation (RAG) works well for exploratory research and internal notes, but regulated banking teams repeatedly hit four production failure modes:

1. **Silent Extraction Drift:** Standard PDF text extractors drop image-only rate tables and corrupt complex typography before text ever reaches search.
2. **Stale Promotions & Missing Redirects:** Simple `status = active` filters hide expired campaigns without explaining *why* they ended or routing customers to the replacement product.
3. **Chunk-Slicing & Cross-Department Clashes:** Fixed 500-token chunks slice interest-rate tables in half, and two `active` documents from different departments can silently contradict each other in the same vector index.
4. **Unreviewed Edits & Multi-Hop Blind Spots:** An unapproved edit can quietly become "truth" overnight, and a single regulatory circular update can impact dozens of products, chatbots, branch procedures, and legacy APIs.

---

## High-Level Architecture

```mermaid
flowchart LR
    subgraph Author["1. Govern & Author (Git Source of Truth)"]
        BU["Business Owners<br/>(Upload Portal / Approval Queue)"] --> OKF["OKF v0.3 Markdown in Git<br/>(Owners, Expiry, Provenance)"]
        OKF --> CI["Automated CI Publish Gates<br/>(Schema, Trust Decay, Expiry, Conflicts)"]
    end

    subgraph Serve["2. Derived Serving Layer (Pick Pattern per Risk)"]
        CI --> VEC["Derived Vector Index<br/>(Role-Filtered Recall)"]
        CI --> GRAPH["Optional Property Graph<br/>(3-5 Hop Regulatory Lineage)"]
        LIVE["Live Operational APIs<br/>(Rates, Balances, Fund Values via MCP)"]
    end

    subgraph Consume["3. Fail-Closed AI Consumers"]
        DLP["In-Country PII Redaction<br/>(Before Model Call)"] --> VEC
        DLP --> GRAPH
        DLP --> LIVE
        VEC --> BOT["Customer Apps, AI Advisors<br/>& Branch Staff Search"]
        GRAPH --> BOT
        LIVE --> BOT
    end
```

---

## Phased Rollout (`Phase 1 -> Phase 2 -> Phase 3`)

| Phase | Infrastructure Added | What It Solves |
| :--- | :--- | :--- |
| **Phase 1: Foundation (Weeks 1–4)** | **0 New Databases** — Git OKF v0.3 + CI validator feeding your existing vector store | Source provenance, automatic trust decay on unapproved edits, `stale_after` expiry cutoffs, and intact full-document retrieval. |
| **Phase 2: Multi-Hop & Live Data (Q1–Q2)** | **Property Graph (SQL:2023 ISO GQL)** + **Live Read-Only APIs (Model Context Protocol / MCP)** | 3–5 hop regulatory blast radius (`Regulator -> Mandate -> Products -> Policies -> Agents & Legacy APIs`), cross-department publish conflict checks, and live rates/balances without copying them into static files. |
| **Phase 3: Enterprise Scale** | **Optional Metadata Registry & Shared Business Glossary** | Cross-domain discovery, synonym governance, and automated paraphrase/compliance regression suites. |

> **Honest Guardrail — When NOT to Use Heavy Tools:** Skip Optical Character Recognition (OCR) for clean digital PDFs/Word/Excel, skip OKF for low-risk exploratory notes (postmortems, research drafts), and **skip a Graph database for simple 1-hop lookups or expiry checks**. See [docs/WHEN_TO_USE_WHAT.md](docs/WHEN_TO_USE_WHAT.md).

---

## 5-Minute Hands-On Tour (No Cloud Credentials Required)

```bash
# 0. Install the single dependency (PyYAML)
pip install -r requirements.txt

# 1. Validate the OKF v0.3 bundle (Schema, Provenance, Trust Decay, Lifecycle)
python3 ci/validate_okf.py --check-git

# 2. Simulate an unapproved edit to watch automatic Trust Decay fail CI
python3 ci/validate_okf.py --simulate-unapproved-edit

# 3. Simulate an expired campaign left as "stable" to watch Fail-Closed Expiry block CI
python3 ci/validate_okf.py --simulate-expired-active

# 4. Run all 4 live Hybrid Runtime scenarios (Expired Promo Redirect, Active Terms, RBAC Block, PII Redaction)
python3 agent/hybrid_router_example.py --scenario all
```

---

## Repository Guide

| Path | Description |
| :--- | :--- |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | 6-step fail-closed Hybrid sequence diagram, Business-Owner Upload Portal bridge, query-time Role-Based Access Control (RBAC), and zero-downtime migration strategy. |
| [docs/OKF_V03_GUIDE.md](docs/OKF_V03_GUIDE.md) | Field-by-field OKF v0.3 specification guide, the 4 Governance Pillars, Progressive Disclosure (`index.md`), and 6 production pitfalls. |
| [docs/WHEN_TO_USE_WHAT.md](docs/WHEN_TO_USE_WHAT.md) | 4-Pattern Decision Matrix, 5-Question Backlog Litmus Test, and Zero-OCR vs. Agentic OCR intake routing table. |
| [okf_bundle/](okf_bundle/) | Synthetic Cymbal Bank OKF v0.3 bundle (standing loan terms, expired bonus campaign, 12-month Certificate of Deposit tax spec, Point-of-Sale channel rule, and staff-only escalation procedure). |
| [ci/validate_okf.py](ci/validate_okf.py) | Standalone Python OKF v0.3 validator + Git commit-timestamp trust-decay gate + GitHub Actions workflow (`.github/workflows/okf-ci.yml`). |
| [graph/](graph/) | Cloud Spanner Property Graph Data Definition Language (`spanner_ddl.sql`), synthetic seed data (`seed_sample_data.sql`), and 5-hop ISO GQL blast-radius queries (`blast_radius_queries.sql`). |
| [agent/hybrid_router_example.py](agent/hybrid_router_example.py) | Runnable 4-scenario Python reference implementing pre-egress PII redaction, role-filtered vector recall, deterministic policy/expiry gates, and full parent-document OKF loading. |
| [skills/okf-generate-v03/SKILL.md](skills/okf-generate-v03/SKILL.md) | Reusable AI agent skill for authoring clean OKF v0.3 documents. |

---

## Plain-English Glossary

- **CI (Continuous Integration):** Automated checks that run on every Git Pull Request (PR) before changes can merge.
- **DLP (Data Loss Prevention):** Automated masking of Personally Identifiable Information (PII) such as national IDs, phone numbers, or account numbers before calling an AI model.
- **ISO GQL (ISO Graph Query Language):** The open `SQL:2023` standard query language for Property Graphs (supported by Cloud Spanner Graph and BigQuery Graph).
- **MCP (Model Context Protocol):** Open standard for connecting AI agents to live, read-only enterprise APIs and calculation services.
- **OCR (Optical Character Recognition):** Extracting text and tables from scanned or image-based PDFs.
- **OKF (Open Knowledge Format):** An open, Git-friendly Markdown + YAML frontmatter specification for governing enterprise knowledge.
- **RBAC (Role-Based Access Control):** Enforcing caller identity permissions (for example, public customer vs. internal branch staff) at query time before retrieval.
