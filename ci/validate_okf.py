#!/usr/bin/env python3
"""Open Knowledge Format (OKF) v0.3 Governance Validator for Cymbal Bank.

Checks every Markdown knowledge file inside an OKF bundle for:
  1. Valid root index.md declaring okf_version: "0.3".
  2. Strict YAML frontmatter schema (no duplicate keys, only approved v0.3 core keys).
  3. Human sign-off (verified[].by must include a "human:" reviewer).
  4. Source traceability (every sources[].resource must exist inside the bundle).
  5. Fail-closed expiry (stable documents cannot have a stale_after date in the past).
  6. Git trust decay (--check-git): any edit after the latest human verification
     timestamp invalidates trust until a human re-approves.

Interactive demos (runnable without modifying any file on disk):
  python3 ci/validate_okf.py --check-git
  python3 ci/validate_okf.py --simulate-unapproved-edit
  python3 ci/validate_okf.py --simulate-expired-active
"""
from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

import yaml

ALLOWED_CORE_KEYS = {
    "type",
    "title",
    "description",
    "tags",
    "status",
    "stale_after",
    "superseded_by",
    "generated",
    "verified",
    "sources",
    "resource",
    "usage_window",
    "runtime",
    "parameters",
    "computation",
    "executor",
    "attester",
}

REQUIRED_CORE_KEYS = {"type", "title", "description", "status", "verified", "sources"}
VALID_STATUSES = {"draft", "stable", "deprecated", "archived"}


class UniqueKeyLoader(yaml.SafeLoader):
    """YAML loader that rejects duplicate mapping keys."""


def _construct_mapping(loader: yaml.SafeLoader, node: yaml.MappingNode, deep: bool = False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping",
                node.start_mark,
                f"duplicate YAML key '{key}' is not allowed",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping
)


def parse_iso_utc(raw: str) -> dt.datetime:
    text = str(raw).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    parsed = dt.datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def extract_frontmatter(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---\n"):
        raise ValueError("missing opening YAML frontmatter delimiter '---'")
    parts = raw.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("missing closing YAML frontmatter delimiter '---'")
    data = yaml.load(parts[0][4:], Loader=UniqueKeyLoader)
    if not isinstance(data, dict):
        raise ValueError("YAML frontmatter must be a key-value mapping")
    return data


def git_last_commit_time(path: Path) -> dt.datetime | None:
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cI", "--", str(path)],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return parse_iso_utc(out) if out else None
    except Exception:
        return None


def validate_file(
    path: Path,
    bundle_root: Path,
    now_utc: dt.datetime,
    check_git: bool,
    override_commit_time: dt.datetime | None = None,
    override_frontmatter: dict | None = None,
) -> list[str]:
    errors: list[str] = []
    rel = path.relative_to(bundle_root)
    try:
        fm = override_frontmatter if override_frontmatter is not None else extract_frontmatter(path)
    except Exception as exc:
        return [f"{rel}: invalid frontmatter ({exc})"]

    unknown = sorted(set(fm.keys()) - ALLOWED_CORE_KEYS)
    if unknown:
        errors.append(
            f"{rel}: unapproved frontmatter key(s) {unknown} — use only standard OKF v0.3 keys"
        )

    missing = sorted(REQUIRED_CORE_KEYS - set(fm.keys()))
    if missing:
        errors.append(f"{rel}: missing required frontmatter key(s) {missing}")

    status = fm.get("status")
    if status not in VALID_STATUSES:
        errors.append(f"{rel}: invalid status '{status}' (expected one of {sorted(VALID_STATUSES)})")

    stale_raw = fm.get("stale_after")
    if stale_raw:
        try:
            stale_dt = parse_iso_utc(stale_raw)
            if status == "stable" and stale_dt < now_utc:
                errors.append(
                    f"{rel}: FAIL-CLOSED EXPIRY — document is marked 'stable' but stale_after "
                    f"({stale_raw}) has already passed. Mark as 'deprecated' and set 'superseded_by'."
                )
        except Exception as exc:
            errors.append(f"{rel}: invalid stale_after timestamp '{stale_raw}' ({exc})")

    if status == "deprecated" and not fm.get("superseded_by"):
        errors.append(f"{rel}: deprecated document must declare 'superseded_by'")

    superseded_by = fm.get("superseded_by")
    if superseded_by:
        target = bundle_root / str(superseded_by).lstrip("/")
        if not target.exists():
            errors.append(f"{rel}: superseded_by target '{superseded_by}' does not exist in bundle")

    sources = fm.get("sources") or []
    if not isinstance(sources, list) or not sources:
        errors.append(f"{rel}: sources must be a non-empty list")
    else:
        for src in sources:
            res = (src or {}).get("resource", "")
            if not res:
                errors.append(f"{rel}: source entry is missing 'resource'")
            elif not (bundle_root / str(res).lstrip("/")).exists():
                errors.append(f"{rel}: source resource '{res}' does not exist in bundle")

    verified = fm.get("verified") or []
    human_times: list[dt.datetime] = []
    if not isinstance(verified, list) or not verified:
        errors.append(f"{rel}: verified must list at least one human sign-off")
    else:
        for entry in verified:
            reviewer = str((entry or {}).get("by", ""))
            at_raw = (entry or {}).get("at")
            if reviewer.startswith("human:") and at_raw:
                try:
                    human_times.append(parse_iso_utc(at_raw))
                except Exception as exc:
                    errors.append(f"{rel}: invalid verified.at timestamp '{at_raw}' ({exc})")
        if not human_times:
            errors.append(f"{rel}: missing human approval (verified[].by must start with 'human:')")

    if human_times:
        latest_approval = max(human_times)
        gen_raw = (fm.get("generated") or {}).get("at")
        if gen_raw:
            try:
                gen_dt = parse_iso_utc(gen_raw)
                if latest_approval < gen_dt:
                    errors.append(
                        f"{rel}: TRUST DECAY DETECTED — generated.at ({gen_raw}) is newer than "
                        f"the latest human approval ({latest_approval.isoformat()}). "
                        "Re-verification by a human owner is required."
                    )
            except Exception as exc:
                errors.append(f"{rel}: invalid generated.at timestamp '{gen_raw}' ({exc})")

        if check_git:
            commit_dt = override_commit_time or git_last_commit_time(path)
            if commit_dt and commit_dt > latest_approval:
                errors.append(
                    f"{rel}: TRUST DECAY DETECTED — file was modified in Git at "
                    f"{commit_dt.isoformat()} AFTER the latest human approval at "
                    f"{latest_approval.isoformat()}. Re-verification by a human owner is required."
                )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an OKF v0.3 knowledge bundle.")
    parser.add_argument("--bundle", default="okf_bundle", help="Path to the OKF bundle directory")
    parser.add_argument(
        "--check-git",
        action="store_true",
        help="Verify that no file was edited in Git after its latest human verification timestamp",
    )
    parser.add_argument(
        "--simulate-unapproved-edit",
        action="store_true",
        help="Demo: simulate an unapproved edit made 1 hour after human sign-off",
    )
    parser.add_argument(
        "--simulate-expired-active",
        action="store_true",
        help="Demo: simulate an expired campaign accidentally left marked 'stable'",
    )
    args = parser.parse_args()

    bundle_root = Path(args.bundle).resolve()
    now_utc = dt.datetime.now(dt.timezone.utc)

    if args.simulate_unapproved_edit:
        sample = bundle_root / "lending/cymbal-flex-loan-sales-sheet.md"
        fm = extract_frontmatter(sample)
        approved_at = parse_iso_utc(fm["verified"][0]["at"])
        simulated_commit = approved_at + dt.timedelta(hours=1)
        errs = validate_file(
            sample, bundle_root, now_utc, check_git=True, override_commit_time=simulated_commit
        )
        print("=== DEMO: Simulating Unapproved Edit After Human Sign-Off ===")
        for e in errs:
            print(f"[BLOCKED] {e}")
        return 1 if errs else 0

    if args.simulate_expired_active:
        sample = bundle_root / "lending/cymbal-autumn-bonus-2025.md"
        fm = extract_frontmatter(sample)
        fm["status"] = "stable"  # Simulate forgetting to deprecate an expired campaign
        errs = validate_file(
            sample, bundle_root, now_utc, check_git=False, override_frontmatter=fm
        )
        print("=== DEMO: Simulating Expired Campaign Left Marked 'stable' ===")
        for e in errs:
            print(f"[BLOCKED] {e}")
        return 1 if errs else 0

    all_errors: list[str] = []
    index_path = bundle_root / "index.md"
    if not index_path.exists():
        all_errors.append("index.md: missing root bundle index")
    else:
        idx_fm = extract_frontmatter(index_path)
        if str(idx_fm.get("okf_version")) != "0.3":
            all_errors.append(f"index.md: expected okf_version '0.3', found '{idx_fm.get('okf_version')}'")

    md_files = sorted(p for p in bundle_root.rglob("*.md") if p != index_path)
    for md_file in md_files:
        all_errors.extend(validate_file(md_file, bundle_root, now_utc, check_git=args.check_git))

    if all_errors:
        print(f"OKF v0.3 Validation FAILED ({len(all_errors)} issue(s)):")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    mode = "schema + Git trust-decay" if args.check_git else "schema"
    print(f"OKF v0.3 Validation PASSED: {len(md_files)} knowledge files verified ({mode}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
