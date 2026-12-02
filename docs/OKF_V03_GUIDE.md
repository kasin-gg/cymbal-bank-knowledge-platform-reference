# Open Knowledge Format (OKF v0.3) — Engineering Guide

OKF v0.3 is a plain UTF-8 Markdown format with minimal YAML frontmatter designed to live in your own Git repository. **It is not a database and does not lock you into any vendor.**

## The 4 Governance Pillars

| Pillar | OKF v0.3 Fields | What It Solves |
| :--- | :--- | :--- |
| **1. Source Provenance** | `sources[]` (`id`, `resource`, `author`) | Ties every product claim back to an authoritative bank document and accountable business team. |
| **2. Dynamic Trust Decay** | `generated.at` vs. `verified[].at` | Derived trust is `human-reviewed` **only** when `max(verified[].at) >= generated.at`. Any unapproved edit automatically decays trust to `unverified` in CI and indexing — without anyone manually editing a status flag. *(Advisory signal only; never replaces server-side RBAC.)* |
| **3. Fail-Closed Lifecycle** | `status`, `stale_after`, `superseded_by` | Automatically stops expired campaigns past `stale_after` and deterministically routes agents to the active replacement document. |
| **4. Attested Computation** | `runtime`, `parameters`, `executor`, `attester` | Binds financial formulas or analytical SQL to a sanctioned calculation service or warehouse engine outside the LLM — eliminating floating-point and LLM arithmetic errors. |

## How Automatic Trust Decay Works in Git CI

An OKF file is plain text; it does not run code by itself. Automation comes from a ~30-line CI check (`ci/validate_okf.py`):
1. On every Pull Request, CI validates required core keys, rejects non-core frontmatter bloat, checks `superseded_by` targets, and verifies `max(verified[].at) >= generated.at`.
2. With `--check-git`, CI also compares each file's latest Git commit timestamp against `verified[].at` so editing the Markdown body without owner re-sign automatically fails the build for `status: stable` documents.

## 6 Real-World Production Pitfalls to Avoid
1. **Use Strict YAML 1.2 Parsing:** Disallow YAML anchors/aliases and duplicate keys so two conflicting `stale_after` dates can never silently overwrite each other.
2. **Compare All Timestamps in UTC:** Always convert local timezone offsets to UTC before evaluating `now > stale_after`.
3. **Never Split One PDF Into Per-Page OKF Files:** One business document (for example, a 3-page Sales Sheet) belongs in **one canonical `.md` file** with structured sections (`##`), not `-p1.md`, `-p2.md`.
4. **Keep Frontmatter Minimal:** Store governance metadata (lifecycle, provenance, tags) in YAML and keep detailed product rules, rate tables, and disclosures in clean Markdown body prose.
5. **Strip Internal Footnotes Before LLM Prompts:** Remove raw footnote markers (`[^id]`) before prompt injection to keep context clean.
6. **Separate Banking Math From Markdown Prose:** Never hardcode live interest rates or floating-point math inside Markdown; bind parameters to the bank's sanctioned Pricing/Calculator service using `Decimal` arithmetic.
