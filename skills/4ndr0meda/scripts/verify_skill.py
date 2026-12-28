#!/usr/bin/env python3
"""Verify 4ndr0meda-bootstrap skill package integrity against MANIFEST-SHA256.json."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "MANIFEST-SHA256.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    if not MANIFEST_PATH.exists():
        print("SKILL VERIFY: FAIL — MANIFEST-SHA256.json missing", file=sys.stderr)
        return 1
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    files = data.get("files", {})
    if not files:
        print("SKILL VERIFY: FAIL — no files listed in manifest", file=sys.stderr)
        return 1
    failures = 0
    for rel, meta in sorted(files.items()):
        target = ROOT / rel
        if not target.exists():
            print(f"MISSING  {rel}", file=sys.stderr)
            failures += 1
            continue
        actual_hash = sha256_file(target)
        actual_size = target.stat().st_size
        if actual_hash != meta["sha256"] or actual_size != meta["size"]:
            print(f"MISMATCH {rel}", file=sys.stderr)
            failures += 1
    if failures:
        print(f"SKILL VERIFY: FAIL — {failures} mismatch(es)", file=sys.stderr)
        return 1
    print(f"SKILL VERIFY: OK — {len(files)}/{len(files)} skill files match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
