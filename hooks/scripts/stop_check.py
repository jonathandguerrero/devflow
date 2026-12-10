"""Stop: before Claude ends a turn with uncommitted code changes, typecheck and test them.

Python → ruff check on changed files, then pytest (stop at first failure).
TS/JS  → tsc --noEmit (if tsconfig.json + local tsc), then vitest related tests (if local vitest).
On failure, block the stop once with the output as the reason. If Claude is already continuing
because of this hook (stop_hook_active), let it stop, so a pre-existing failure can't loop forever.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from common import (
    PY_EXT,
    TS_EXT,
    find_up,
    local_bin,
    option_enabled,
    read_input,
    run,
    tail,
    which,
)


def changed_files(repo: Path) -> list[Path]:
    files = set()
    for cmd in (
        ["git", "diff", "--name-only", "HEAD"],
        ["git", "ls-files", "--others", "--exclude-standard"],
    ):
        try:
            out = subprocess.run(cmd, cwd=str(repo), capture_output=True, text=True, timeout=20, check=False)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return []
        if out.returncode != 0:
            continue
        files.update(line.strip() for line in out.stdout.splitlines() if line.strip())
    return [repo / f for f in sorted(files) if (repo / f).exists() and "node_modules" not in f]


def python_checks(repo: Path, files: list[Path]) -> list[str]:
    failures = []
    ruff = which("ruff")
    if ruff:
        ok, out = run([ruff, "check", "--quiet", *map(str, files)], cwd=repo, timeout=60)
        if not ok:
            failures.append(f"ruff check:\n{tail(out)}")
    root = find_up(files[0], ["pyproject.toml", "pytest.ini", "setup.cfg", "tox.ini"]) or repo
    has_tests = (root / "tests").is_dir() or (root / "test").is_dir() or any(root.glob("test_*.py"))
    if has_tests and which("pytest"):
        ok, out = run(["pytest", "-q", "-x", "--no-header"], cwd=root, timeout=200)
        if not ok and "no tests ran" not in out:
            failures.append(f"pytest ({root.name}):\n{tail(out)}")
    return failures


def js_checks(files: list[Path]) -> list[str]:
    failures = []
    by_root: dict[Path, list[Path]] = {}
    for f in files:
        root = find_up(f, ["package.json"])
        if root:
            by_root.setdefault(root, []).append(f)
    for root, group in by_root.items():
        tsc = local_bin(root, "tsc")
        if tsc and (root / "tsconfig.json").exists():
            ok, out = run([tsc, "--noEmit", "-p", "tsconfig.json"], cwd=root, timeout=150)
            if not ok:
                failures.append(f"tsc --noEmit ({root.name}):\n{tail(out)}")
        vitest = local_bin(root, "vitest")
        if vitest:
            ok, out = run([vitest, "related", "--run", "--passWithNoTests", *map(str, group)],
                          cwd=root, timeout=150)
            if not ok:
                failures.append(f"vitest related ({root.name}):\n{tail(out)}")
    return failures


def main():
    if not option_enabled("stop_checks"):
        return 0
    data = read_input()
    if data.get("stop_hook_active"):
        return 0
    cwd = Path(data.get("cwd") or ".")
    repo = find_up(cwd, [".git"])
    if not repo:
        return 0

    files = changed_files(repo)
    py = [f for f in files if f.suffix.lower() in PY_EXT]
    js = [f for f in files if f.suffix.lower() in TS_EXT]
    if not py and not js:
        return 0

    failures = []
    if py:
        failures += python_checks(repo, py)
    if js:
        failures += js_checks(js)
    if not failures:
        return 0

    reason = (
        "devflow checks failed on the uncommitted changes. Fix them (or explain to the user why "
        "they are pre-existing and unrelated) before finishing:\n\n" + "\n\n".join(failures)
    )
    print(json.dumps({"decision": "block", "reason": tail(reason, 8000)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
