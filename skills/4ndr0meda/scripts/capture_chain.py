#!/usr/bin/env python3
"""Append-only hash-chained capture ledger (Paper-2 v1.7 §3.2, §4.4, Class C).

Records pre-declared capture points:
  - C1: pre-boundary (before an exchange window opens)
  - C2: post-adjudication (after an operator ruling or certified milestone lands)
  - C3: session close

Each JSONL row links seq_no and prev_capture_hash over the canonical row payload so
omitting a C2 capture or rewriting/retrying an intermediate boundary breaks sequence
continuity mechanically.
"""
import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

VALID_POINTS = {"C1", "C2", "C3"}
VALID_CLASSES = {"restore-class", "continuation-class", "text-transition-class"}
GENESIS_HASH = "0" * 64


def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(repo: Path) -> str | None:
    p = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 and p.stdout.strip() else None


def load_rows(chain_file: Path) -> list[dict]:
    if not chain_file.is_file():
        return []
    rows = []
    for idx, line in enumerate(chain_file.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise ValueError(f"Line {idx}: invalid JSON: {e}") from e
    return rows


def verify_chain(chain_file: Path, require_closed: bool = False) -> tuple[int, dict]:
    report: dict = {"chain_file": str(chain_file), "rows": 0, "status": "OK", "errors": []}
    if not chain_file.is_file():
        report["status"] = "FAIL"
        report["errors"].append("capture-chain file does not exist")
        return 1, report

    try:
        rows = load_rows(chain_file)
    except ValueError as e:
        report["status"] = "FAIL"
        report["errors"].append(str(e))
        return 1, report

    report["rows"] = len(rows)
    if not rows:
        report["status"] = "FAIL"
        report["errors"].append("capture-chain is empty")
        return 1, report

    prev_hash = GENESIS_HASH
    for expected_seq, row in enumerate(rows, start=1):
        if row.get("seq_no") != expected_seq:
            report["errors"].append(f"row {expected_seq}: seq_no={row.get('seq_no')} (expected {expected_seq})")
        if row.get("prev_capture_hash") != prev_hash:
            report["errors"].append(f"row {expected_seq}: prev_capture_hash mismatch")
        if row.get("capture_point") not in VALID_POINTS:
            report["errors"].append(f"row {expected_seq}: invalid capture_point {row.get('capture_point')!r}")
        if row.get("restorability_class") not in VALID_CLASSES:
            report["errors"].append(f"row {expected_seq}: invalid restorability_class {row.get('restorability_class')!r}")
        if row.get("restorability_class") == "continuation-class" and not row.get("exec_profile"):
            report["errors"].append(f"row {expected_seq}: continuation-class requires exec_profile (Π_exec)")

        stored_hash = row.get("row_hash")
        body = {k: v for k, v in row.items() if k != "row_hash"}
        recomputed = sha256_bytes(canonical_bytes(body))
        if stored_hash != recomputed:
            report["errors"].append(f"row {expected_seq}: row_hash mismatch (stored != recomputed)")
        prev_hash = recomputed

    if require_closed and rows[-1].get("capture_point") != "C3":
        report["errors"].append(f"unclosed boundary: last capture_point is {rows[-1].get('capture_point')}, expected C3")

    if report["errors"]:
        report["status"] = "FAIL"
        return 1, report
    report["head_row_hash"] = prev_hash
    report["last_capture_point"] = rows[-1].get("capture_point")
    return 0, report


def append_row(
    chain_file: Path,
    capture_point: str,
    restorability_class: str,
    author: str,
    thread_id: str,
    memory_repo: Path | None,
    projects: list[str],
    note: str,
    parametric_base_pin: str,
    exec_profile: str | None,
) -> dict:
    rows = load_rows(chain_file)
    seq_no = len(rows) + 1
    prev_hash = rows[-1]["row_hash"] if rows else GENESIS_HASH

    project_heads: dict[str, str] = {}
    for raw in projects:
        if "=" in raw:
            name, pstr = raw.split("=", 1)
        else:
            pstr = raw
            name = Path(raw).resolve().name
        head = git_head(Path(pstr).resolve())
        if not head:
            raise RuntimeError(f"Could not resolve git HEAD for project {name} ({pstr})")
        project_heads[name.strip()] = head

    content_hash = None
    if memory_repo:
        state_file = memory_repo / "memory" / "PROJECT_STATE.md"
        if state_file.is_file():
            content_hash = sha256_file(state_file)
    if not content_hash:
        content_hash = sha256_bytes(f"{capture_point}:{note}:{json.dumps(project_heads, sort_keys=True)}".encode())

    body = {
        "seq_no": seq_no,
        "prev_capture_hash": prev_hash,
        "ts_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "capture_point": capture_point,
        "restorability_class": restorability_class,
        "parametric_base_pin": parametric_base_pin,
        "exec_profile": exec_profile,
        "content_hash": content_hash,
        "author": author,
        "thread_id": thread_id,
        "project_heads": project_heads,
        "note": note,
    }
    row = dict(body)
    row["row_hash"] = sha256_bytes(canonical_bytes(body))

    chain_file.parent.mkdir(parents=True, exist_ok=True)
    with chain_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description="4NDR0MEDA C1/C2/C3 hash-chained capture ledger.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    ap_add = sub.add_parser("append", help="Append a C1/C2/C3 capture row")
    ap_add.add_argument("--chain", required=True, help="Path to capture-chain.jsonl")
    ap_add.add_argument("--point", required=True, choices=sorted(VALID_POINTS))
    ap_add.add_argument("--class", dest="rclass", default="text-transition-class", choices=sorted(VALID_CLASSES))
    ap_add.add_argument("--author", default="witness")
    ap_add.add_argument("--thread", default="unknown")
    ap_add.add_argument("--memory-repo", default=None)
    ap_add.add_argument("--project", action="append", default=[])
    ap_add.add_argument("--note", default="")
    ap_add.add_argument("--parametric-base-pin", default="text-transition-n/a")
    ap_add.add_argument("--exec-profile", default=None)

    ap_ver = sub.add_parser("verify", help="Verify capture-chain integrity and sequence monotonicity")
    ap_ver.add_argument("--chain", required=True, help="Path to capture-chain.jsonl")
    ap_ver.add_argument("--require-closed", action="store_true", help="Fail if last capture point is not C3")
    ap_ver.add_argument("--json", action="store_true")

    args = ap.parse_args()
    if args.cmd == "append":
        row = append_row(
            Path(args.chain),
            args.point,
            args.rclass,
            args.author,
            args.thread,
            Path(args.memory_repo).resolve() if args.memory_repo else None,
            args.project,
            args.note,
            args.parametric_base_pin,
            args.exec_profile,
        )
        print(f"CAPTURE APPENDED: seq={row['seq_no']} point={row['capture_point']} hash={row['row_hash'][:16]}")
        return 0

    code, report = verify_chain(Path(args.chain), require_closed=args.require_closed)
    if args.json:
        print(json.dumps(report, indent=2))
    elif code == 0:
        print(
            f"CAPTURE CHAIN: OK — {report['rows']} row(s), last={report['last_capture_point']}, head={report['head_row_hash'][:16]}"
        )
    else:
        print("CAPTURE CHAIN: FAIL", file=sys.stderr)
        for e in report["errors"]:
            print(f"  - {e}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
