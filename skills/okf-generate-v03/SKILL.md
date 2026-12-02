---
name: okf-generate-v03
description: Convert a clean Markdown or tabular banking document into a validator-passing Open Knowledge Format (OKF v0.3) Markdown file using strictly minimal core frontmatter.
---

# OKF v0.3 Authoring Skill

1. Produce **one canonical `.md` file per business document** (never split one PDF into separate per-page YAML files).
2. Use **strictly minimal core OKF v0.3 YAML frontmatter** (`type`, `title`, `description`, `tags`, `status`, `stale_after`, `superseded_by`, `generated`, `verified`, `sources`, plus `runtime`/`parameters`/`executor`/`attester` for `Attested Computation`).
3. Put clean, human- and AI-readable product terms, rate tables, and regulatory disclosures in the **Markdown body**.
4. Never fabricate `verified:` timestamps — only accountable Domain Owners stamp `verified[].at` upon review approval.
5. Run `python3 ci/validate_okf.py --check-git` before merging.
