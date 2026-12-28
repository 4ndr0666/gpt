#!/usr/bin/env python3
"""Class B (ancestry-gated admission) + Class D (per-commit custody pairs) verifier.

Enforces Paper-2 v1.7 §5.4 (Recompute != Rewrite-Detection):
  - Class B: verifies HEAD is a clean descendant of the expected base / origin ref (closes force-push hole).
  - Class D: computes and verifies (commit, path, SHA-256) custody pairs across a commit span.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def git(repo: Path, args: list[str]) -> tuple[int, str, str]:
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def sha256_git_blob(repo: Path, commit: str, rel_path: str) -> str | None:
    p = subprocess.run(["git", "-C", str(repo), "show", f"{commit}:{rel_path}"], capture_output=True)
    if p.returncode != 0:
        return None
    return hashlib.sha256(p.stdout).hexdigest()


def build_custody_pairs(repo: Path, max_commits: int) -> list[dict]:
    rc, log_out, _ = git(repo, ["log", f"-n{max_commits}", "--pretty=format:%H"])
    if rc != 0 or not log_out:
        return []
    pairs = []
    for sha in log_out.splitlines():
        rc_f, files_out, _ = git(repo, ["diff-tree", "--no-commit-id", "--name-only", "-r", "--root", sha])
        if rc_f != 0:
            continue
        for rel in [x.strip() for x in files_out.splitlines() if x.strip()]:
            digest = sha256_git_blob(repo, sha, rel)
            pairs.append({"commit": sha, "path": rel, "sha256": digest or "DELETED"})
    return pairs


def main() -> int:
    ap = argparse.ArgumentParser(description="Class B ancestry + Class D custody-pair audit (Paper-2 §5.4/§7.2).")
    ap.add_argument("--repo", required=True, help="Path to git repository")
    ap.add_argument("--ancestor-ref", default="origin/main", help="Ref that HEAD must descend from (Class B)")
    ap.add_argument("--max-commits", type=int, default=10, help="Number of recent commits to index for Class D pairs")
    ap.add_argument("--write-ledger", default=None, help="Optional JSON path to write custody pairs")
    ap.add_argument("--verify-ledger", default=None, help="Optional prior custody ledger to verify zero rewrites")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    errors: list[str] = []

    rc_head, head, _ = git(repo, ["rev-parse", "HEAD"])
    if rc_head != 0:
        print(f"CUSTODY AUDIT: FAIL — cannot resolve HEAD in {repo}", file=sys.stderr)
        return 1

    # Class B: Ancestry check
    ancestry_status = "OK"
    rc_ref, ref_sha, _ = git(repo, ["rev-parse", "--verify", args.ancestor_ref])
    if rc_ref != 0:
        ancestry_status = "UNREACHABLE"
        errors.append(f"CLASS_B_UNREACHABLE: ancestor ref {args.ancestor_ref!r} not found")
    else:
        rc_anc, _, _ = git(repo, ["merge-base", "--is-ancestor", ref_sha, head])
        if rc_anc != 0:
            ancestry_status = "FAIL"
            errors.append(f"CLASS_B_REWRITE: {args.ancestor_ref} ({ref_sha[:12]}) is NOT an ancestor of HEAD ({head[:12]})")

    # Class D: Custody pairs
    pairs = build_custody_pairs(repo, args.max_commits)
    if args.write_ledger:
        Path(args.write_ledger).write_text(json.dumps({"head": head, "pairs": pairs}, indent=2) + "\n", encoding="utf-8")

    verified_prior = 0
    if args.verify_ledger:
        prior = json.loads(Path(args.verify_ledger).read_text(encoding="utf-8"))
        for row in prior.get("pairs", []):
            actual = sha256_git_blob(repo, row["commit"], row["path"]) or "DELETED"
            if actual != row["sha256"]:
                errors.append(
                    f"CLASS_D_MISMATCH: {row['commit'][:12]}:{row['path']} expected={row['sha256'][:12]} actual={actual[:12]}"
                )
            else:
                verified_prior += 1

    report = {
        "repo": str(repo),
        "head": head,
        "class_b_ancestry": ancestry_status,
        "class_d_pairs_indexed": len(pairs),
        "class_d_prior_verified": verified_prior,
        "status": "FAIL" if errors else "OK",
        "errors": errors,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    elif not errors:
        print(
            f"CUSTODY AUDIT: OK — Class B ({args.ancestor_ref} -> {head[:12]}), Class D ({len(pairs)} pairs indexed, {verified_prior} prior verified)"
        )
    else:
        print("CUSTODY AUDIT: FAIL", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
