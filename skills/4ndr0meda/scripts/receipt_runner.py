#!/usr/bin/env python3
"""Fail-closed recomputation receipt runner (Paper-2 v1.7 §5.1–§5.2).

Executes a typed verification chain against a 4NDR0MEDA working-memory repository and
optional active project checkout(s), halting fail-closed on the first failing leg and
emitting a canonical Receipt Grammar block (Operation, Inputs, Expected, Observed,
Environment, Exit discipline).
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def run_leg(name: str, argv: list[str], cwd: Path) -> dict:
    p = subprocess.run(argv, cwd=str(cwd), capture_output=True, text=True)
    return {
        "leg": name,
        "cmd": " ".join(argv),
        "exit_code": p.returncode,
        "stdout": p.stdout.strip(),
        "stderr": p.stderr.strip(),
        "ok": p.returncode == 0,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Execute fail-closed 4NDR0MEDA recomputation receipt chain.")
    ap.add_argument("--memory-repo", required=True, help="Path to 4NDR0MEDA / working-memory repo")
    ap.add_argument("--project", action="append", default=[], help="Active project as <name>=<path> (repeatable)")
    ap.add_argument("--chain", default=None, help="Optional capture-chain.jsonl path to verify")
    ap.add_argument("--ancestor-ref", default="origin/main", help="Class B ancestry ref (default: origin/main)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    mem_repo = Path(args.memory_repo).resolve()
    legs_spec: list[tuple[str, list[str], Path]] = [
        ("L1_SKILL_VERIFY", [sys.executable, str(SCRIPTS_DIR / "verify_skill.py")], SCRIPTS_DIR.parent),
        ("L2_MANIFEST_VERIFY", [sys.executable, "tools/manifest.py", "verify"], mem_repo),
        ("L3_PINCHAIN_VERIFY", [sys.executable, "tools/pinchain.py", "verify", "--local"], mem_repo),
        (
            "L4_CUSTODY_AUDIT",
            [sys.executable, str(SCRIPTS_DIR / "custody_audit.py"), "--repo", str(mem_repo), "--ancestor-ref", args.ancestor_ref],
            mem_repo,
        ),
    ]
    sync_cmd = [sys.executable, str(SCRIPTS_DIR / "sync_check.py"), "--memory-repo", str(mem_repo)]
    for proj in args.project:
        sync_cmd.extend(["--project", proj])
    legs_spec.append(("L5_SYNC_LOCKSTEP", sync_cmd, mem_repo))

    if args.chain:
        legs_spec.append(
            ("L6_CAPTURE_CHAIN", [sys.executable, str(SCRIPTS_DIR / "capture_chain.py"), "verify", "--chain", args.chain], mem_repo)
        )

    head_proc = subprocess.run(["git", "-C", str(mem_repo), "rev-parse", "HEAD"], capture_output=True, text=True)
    head_sha = head_proc.stdout.strip() if head_proc.returncode == 0 else "UNKNOWN"

    observed = []
    failed_leg = None
    for name, argv, cwd in legs_spec:
        res = run_leg(name, argv, cwd)
        observed.append(res)
        if not res["ok"]:
            failed_leg = name
            break

    receipt = {
        "receipt_version": "4NDR0MEDA-RECEIPT-1.7",
        "ts_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "environment": str(mem_repo),
        "head": head_sha,
        "exit_discipline": "FAIL_CLOSED",
        "status": "HALT" if failed_leg else "VERIFIED",
        "failed_leg": failed_leg,
        "legs": observed,
    }

    if args.json:
        print(json.dumps(receipt, indent=2))
    else:
        print(f"=== RECOMPUTATION RECEIPT :: {receipt['status']} @ {head_sha[:12]} ({receipt['ts_utc']}) ===")
        print(f"ENVIRONMENT : {receipt['environment']}")
        print(f"DISCIPLINE  : {receipt['exit_discipline']}")
        for leg in observed:
            mark = "PASS" if leg["ok"] else "FAIL"
            msg = leg["stdout"] or leg["stderr"]
            print(f"  [{mark}] {leg['leg']}: {msg.splitlines()[0] if msg else '(no output)'}")
        if failed_leg:
            print(f"HALTED AT   : {failed_leg}", file=sys.stderr)
        else:
            print(f"RECEIPT     : VERIFIED @ {head_sha}")
    return 1 if failed_leg else 0


if __name__ == "__main__":
    sys.exit(main())
