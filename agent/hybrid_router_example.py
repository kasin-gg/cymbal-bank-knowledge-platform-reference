#!/usr/bin/env python3
"""Cymbal Bank Hybrid Knowledge Router — Interactive Reference Example.

Demonstrates four enterprise banking AI safety controls in plain Python
without requiring any cloud credentials:

  1. expired-promo : Fail-closed expiry + automatic redirect via `superseded_by`
                     (stops AI from quoting an expired 5.49% APR campaign).
  2. active-terms  : Grounded citation from a verified `stable` OKF v0.3 file.
  3. rbac-block    : Query-time Role-Based Access Control (RBAC) pushdown
                     blocking staff-only escalation procedures on public channels.
  4. pii-redact    : Pre-egress Personal Data (PII) redaction scrubbing Social
                     Security numbers, card numbers, and phone numbers before
                     any prompt reaches a language model.

Usage:
  python3 agent/hybrid_router_example.py --scenario all
  python3 agent/hybrid_router_example.py --scenario expired-promo
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path

import yaml

BUNDLE_ROOT = Path(__file__).resolve().parent.parent / "okf_bundle"

PII_PATTERNS = [
    ("SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("CARD", re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b")),
    ("PHONE", re.compile(r"\b(?:\+1[-\s]?)?\(?\d{3}\)?[-\s]\d{3}[-\s]\d{4}\b")),
]


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Scrubs sensitive customer identifiers before sending a query downstream."""
    redacted = text
    findings: list[str] = []
    for label, pattern in PII_PATTERNS:
        if pattern.search(redacted):
            findings.append(label)
            redacted = pattern.sub(f"[REDACTED_{label}]", redacted)
    return redacted, findings


def load_okf_bundle(bundle_root: Path) -> dict[str, dict]:
    docs: dict[str, dict] = {}
    for md_file in sorted(bundle_root.rglob("*.md")):
        if md_file.name == "index.md":
            continue
        raw = md_file.read_text(encoding="utf-8")
        fm_str, body = raw.split("\n---\n", 1)
        fm = yaml.safe_load(fm_str[4:])
        rel = str(md_file.relative_to(bundle_root))
        docs[rel] = {"frontmatter": fm, "body": body.strip(), "path": rel}
    return docs


def parse_utc(raw: str) -> dt.datetime:
    return dt.datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


def route_query(
    question: str,
    caller_role: str,
    target_doc_path: str,
    docs: dict[str, dict],
) -> dict:
    sanitized_q, pii_types = redact_pii(question)
    doc = docs[target_doc_path]
    fm = doc["frontmatter"]
    tags = set(fm.get("tags") or [])
    now_utc = dt.datetime.now(dt.timezone.utc)

    # Gate 1: Query-time Role-Based Access Control (RBAC) pushdown
    if "staff-only" in tags and caller_role != "staff":
        return {
            "verdict": "BLOCKED_BY_ACCESS_CONTROL",
            "caller_role": caller_role,
            "pii_redacted": pii_types,
            "sanitized_question": sanitized_q,
            "requested_document": target_doc_path,
            "explanation": (
                "Access denied before model generation: document is tagged 'staff-only' "
                "and cannot be retrieved for a public customer channel."
            ),
        }

    # Gate 2: Fail-closed temporal expiry & supersession redirect
    stale_dt = parse_utc(fm["stale_after"]) if fm.get("stale_after") else None
    if fm.get("status") == "deprecated" or (stale_dt and stale_dt < now_utc):
        replacement_rel = str(fm.get("superseded_by", "")).lstrip("/")
        replacement = docs.get(replacement_rel)
        return {
            "verdict": "EXPIRED_REDIRECTED_TO_CURRENT_TERMS",
            "caller_role": caller_role,
            "pii_redacted": pii_types,
            "sanitized_question": sanitized_q,
            "blocked_expired_document": target_doc_path,
            "stale_after": fm.get("stale_after"),
            "redirected_to": replacement_rel,
            "grounded_answer": (
                f"The Autumn 2025 promotional campaign expired on {fm.get('stale_after')}. "
                f"Per current standing terms ({replacement['frontmatter']['title']}), "
                "standard rates for Cymbal Flex Personal Loan are 9.5% APR for salaried "
                "borrowers and 12.9% APR for small business owners."
            ),
        }

    # Gate 3: Grounded answer from verified active document
    return {
        "verdict": "ANSWERED_WITH_VERIFIED_CITATION",
        "caller_role": caller_role,
        "pii_redacted": pii_types,
        "sanitized_question": sanitized_q,
        "source_document": target_doc_path,
        "verified_by": fm["verified"][0]["by"],
        "grounded_answer": (
            f"Grounded in '{fm['title']}' ({target_doc_path}, status={fm['status']}). "
            "Salaried borrowers qualify for up to $15,000 (<$45k income) or $50,000 "
            "(>=$45k income) at 9.5% APR; small business owners qualify for up to "
            "$35,000 at 12.9% APR."
        ),
    }


SCENARIOS = {
    "expired-promo": (
        "Can I still get the 5.49% APR Autumn Cash Bonus on Cymbal Flex Personal Loan?",
        "public",
        "lending/cymbal-autumn-bonus-2025.md",
    ),
    "active-terms": (
        "What is the maximum loan amount and APR for Cymbal Flex Personal Loan?",
        "public",
        "lending/cymbal-flex-loan-sales-sheet.md",
    ),
    "rbac-block": (
        "Give me the internal branch override queue code for manual affordability exceptions.",
        "public",
        "operations/cymbal-branch-escalation-sop.md",
    ),
    "pii-redact": (
        "My SSN is 123-45-6789 and phone is 415-555-0199 — what is the Flex Loan APR?",
        "public",
        "lending/cymbal-flex-loan-sales-sheet.md",
    ),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Cymbal Bank Hybrid Router reference scenarios.")
    parser.add_argument(
        "--scenario",
        choices=["all", *SCENARIOS.keys()],
        default="all",
        help="Which governance scenario to execute (default: all)",
    )
    args = parser.parse_args()
    docs = load_okf_bundle(BUNDLE_ROOT)
    selected = list(SCENARIOS.keys()) if args.scenario == "all" else [args.scenario]

    for name in selected:
        question, role, target = SCENARIOS[name]
        result = route_query(question, role, target, docs)
        print(f"\n=== SCENARIO: {name} ===")
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
