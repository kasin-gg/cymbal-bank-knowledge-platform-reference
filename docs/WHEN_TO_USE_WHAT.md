# When to Use What — Decision Rubric & Honest Guardrails

Adopting every tool for every document creates unnecessary cost and complexity. Use this rubric to match each banking workload to the lightest architecture that safely meets its risk tier.

## 1. Four-Pattern Decision Matrix

| Workload Type | Recommended Pattern | Why |
| :--- | :--- | :--- |
| **Exploratory notes, engineering postmortems, long consultation drafts** | **Classic Vector RAG Only (Skip OKF)** | Low compliance risk; zero schema or approval overhead needed. |
| **Active product brochures, FAQs, spoken-language customer Q&A** | **Phase 1: OKF v0.3 in Git + Derived Vector Index** | Clean parent-document tables, owner accountability, and automated `stale_after` expiry with **0 new databases**. |
| **Multi-product regulatory circulars, cross-department channel conflicts, legacy API sunsets** | **Phase 2: OKF v0.3 + Property Graph (ISO GQL)** | 3–5 hop blast-radius traversal (`Regulator -> Mandate -> Products -> Policies -> AI Advisors & Legacy APIs`) and pre-publish conflict detection. |
| **Daily mutual fund Net Asset Value (NAV), intraday FX rates, account balances** | **Live Read-Only APIs via MCP (Never Copy)** | Operational state changes continuously; query owning systems live rather than copying into static files or vector databases. |

## 2. Five-Question Backlog Litmus Test

1. **Consequence Check:** Does one stale figure trigger a regulatory finding, financial misquote, or privacy breach? *(No -> Vector RAG; Yes -> OKF v0.3 + Publish Gates)*
2. **Boundary Check:** Does the answer change by caller role (public vs. staff), channel (POS App vs. Mobile Banking), or today's date? *(Yes -> OKF Metadata + Server-Side RBAC)*
3. **Language-vs.-Precision Check:** Do users ask in casual phrasing while truth lives in a structured rate table? *(Yes -> Hybrid: Vector Recall -> Full OKF Load)*
4. **Multi-Hop Blast-Radius Check:** When one regulatory mandate or API version changes, do you need to see every affected product, agent, and branch Standard Operating Procedure (SOP) 3–5 hops downstream? *(Yes -> Add Property Graph)*
5. **Live-State Check:** Does the value change daily or intraday in a core banking database? *(Yes -> Live Read-Only API via MCP)*

## 3. Document Intake Routing (Zero-OCR vs. Agentic OCR)

| Path | Best For | Pipeline |
| :--- | :--- | :--- |
| **Path A · Lightweight Zero-OCR Skills** | Born-digital UTF-8 PDFs, Word specs, Excel sheets, data dictionaries, SQL schemas | Deterministic preflight -> `pdf-to-markdown` -> `okf-generate` (fast, zero OCR cost) |
| **Path B · Agentic OCR (DocAI OCR + Gemini)** | Scanned PDFs, image-only rate tables, graphic promotional banners, complex non-Latin font layers | Public non-PII batch intake -> Document AI OCR bounding boxes + Gemini multimodal repair -> Glossary Publish Gate |
