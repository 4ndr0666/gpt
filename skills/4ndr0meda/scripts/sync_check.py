#!/usr/bin/env python3
"""Verify lockstep continuity between a 4NDR0MEDA working-memory repo and active project repo(s).

Portable Python 3 stdlib gate (zero external dependencies). Checks:
  1. memory/PROJECT_STATE.md and memory/LATEST-ECHO.txt exist.
  2. LATEST-ECHO.txt timestamp is within max-age (default 7 days per PROTOCOL.md §11).
  3. Every --project <name>=<path> repo's current HEAD SHA (short 7+ or full 40) is recorded
     in memory/PROJECT_STATE.md or memory/LATEST-ECHO.txt (detects SYNC DRIFT).
  4. Reports uncommitted edits inside memory/ when --strict-clean is passed.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ECHO_TS_RE = re.compile(r"===\s*STATE ECHO\s*::\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s*::")


def git_out(repo: Path, args: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout.strip()


def check_sync(
    memory_repo: Path,
    projects: list[tuple[str, Path]],
    max_echo_days: int,
    strict_clean: bool,
) -> tuple[int, dict]:
    result: dict = {
        "memory_repo": str(memory_repo),
        "status": "OK",
        "echo_age_days": None,
        "memory_dirty": False,
        "projects": [],
        "errors": [],
    }

    state_file = memory_repo / "memory" / "PROJECT_STATE.md"
    echo_file = memory_repo / "memory" / "LATEST-ECHO.txt"

    if not state_file.is_file():
        result["errors"].append("MISSING: memory/PROJECT_STATE.md")
    if not echo_file.is_file():
        result["errors"].append("MISSING: memory/LATEST-ECHO.txt")

    state_text = state_file.read_text(encoding="utf-8", errors="replace") if state_file.is_file() else ""
    echo_text = echo_file.read_text(encoding="utf-8", errors="replace") if echo_file.is_file() else ""
    combined = state_text + "\n" + echo_text

    if echo_text:
        m = ECHO_TS_RE.search(echo_text)
        if not m:
            result["errors"].append("ECHO_FORMAT: could not parse ISO-8601 UTC timestamp in memory/LATEST-ECHO.txt")
        else:
            echo_dt = dt.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            now_dt = dt.datetime.now(dt.timezone.utc)
            age_days = (now_dt - echo_dt).total_seconds() / 86400.0
            result["echo_age_days"] = round(age_days, 2)
            if age_days > max_echo_days:
                result["errors"].append(
                    f"STALE_ECHO: LATEST-ECHO.txt is {age_days:.1f}d old (limit {max_echo_days}d; PROTOCOL.md §11)"
                )

    rc, dirty_out = git_out(memory_repo, ["status", "--porcelain=v1", "--", "memory"])
    if rc == 0 and dirty_out:
        result["memory_dirty"] = True
        if strict_clean:
            result["errors"].append("UNCOMMITTED_MEMORY: memory/ has uncommitted working-tree edits")

    for name, proj_path in projects:
        rc_head, head_sha = git_out(proj_path, ["rev-parse", "HEAD"])
        if rc_head != 0 or not head_sha:
            result["projects"].append({"name": name, "path": str(proj_path), "status": "UNREACHABLE", "head": None})
            result["errors"].append(f"PROJECT_UNREACHABLE: {name} ({proj_path})")
            continue
        short7 = head_sha[:7]
        matched = (head_sha in combined) or (short7 in combined)
        proj_status = "OK" if matched else "DRIFT"
        result["projects"].append(
            {"name": name, "path": str(proj_path), "status": proj_status, "head": head_sha}
        )
        if not matched:
            result["errors"].append(
                f"SYNC_DRIFT: {name} HEAD={short7} ({head_sha}) is not recorded in memory/PROJECT_STATE.md or memory/LATEST-ECHO.txt"
            )

    if result["errors"]:
        result["status"] = "FAIL"
        return 1, result
    return 0, result


def parse_project_arg(raw: str) -> tuple[str, Path]:
    if "=" in raw:
        name, path_str = raw.split("=", 1)
        return name.strip(), Path(path_str.strip()).resolve()
    p = Path(raw.strip()).resolve()
    return p.name, p


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify 4NDR0MEDA working-memory lockstep with project repos.")
    ap.add_argument("--memory-repo", required=True, help="Path to 4NDR0MEDA / working-memory repository")
    ap.add_argument(
        "--project",
        action="append",
        default=[],
        help="Active project checkout as <name>=<path> or <path> (repeatable)",
    )
    ap.add_argument("--max-echo-days", type=int, default=7, help="Max echo age in days (default: 7)")
    ap.add_argument("--strict-clean", action="store_true", help="Fail if memory/ has uncommitted changes")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    mem_repo = Path(args.memory_repo).resolve()
    projects = [parse_project_arg(p) for p in args.project]
    code, payload = check_sync(mem_repo, projects, args.max_echo_days, args.strict_clean)

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        if code == 0:
            proj_summary = ", ".join(f"{p['name']}@{p['head'][:7]}" for p in payload["projects"]) or "none"
            print(
                f"SYNC LOCKSTEP: OK — echo age {payload['echo_age_days']}d; projects=[{proj_summary}]"
            )
        else:
            print("SYNC LOCKSTEP: FAIL", file=sys.stderr)
            for err in payload["errors"]:
                print(f"  - {err}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
