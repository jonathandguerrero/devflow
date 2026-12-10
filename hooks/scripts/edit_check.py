"""PostToolUse (Write|Edit|MultiEdit): lint the file Claude just changed.

Python → ruff check. JS/TS → the project's own biome or eslint (from node_modules).
On problems, exit 2 so Claude sees them (the edit itself already happened).
Tools that aren't installed are skipped silently.
"""
from __future__ import annotations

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


def check_python(path: Path):
    ruff = which("ruff")
    if not ruff:
        return True, ""
    root = find_up(path, ["pyproject.toml", "ruff.toml", ".ruff.toml", "setup.cfg", ".git"]) or path.parent
    return run([ruff, "check", "--quiet", str(path)], cwd=root, timeout=50)


def check_js(path: Path):
    root = find_up(path, ["package.json"])
    if not root:
        return True, ""
    biome = local_bin(root, "biome")
    if biome and find_up(path, ["biome.json", "biome.jsonc"]):
        return run([biome, "lint", str(path)], cwd=root, timeout=50)
    eslint = local_bin(root, "eslint")
    if eslint:
        return run([eslint, "--no-warn-ignored", str(path)], cwd=root, timeout=50)
    return True, ""


def main():
    if not option_enabled("edit_checks"):
        return 0
    data = read_input()
    file_path = (data.get("tool_input") or {}).get("file_path")
    if not file_path:
        return 0
    path = Path(file_path)
    if not path.is_absolute():
        path = Path(data.get("cwd") or ".") / path
    if not path.exists() or "node_modules" in path.parts:
        return 0

    ext = path.suffix.lower()
    if ext in PY_EXT:
        ok, out = check_python(path)
    elif ext in TS_EXT:
        ok, out = check_js(path)
    else:
        return 0

    if ok:
        return 0
    print(f"devflow lint found problems in {path.name}. Fix them before continuing:\n{tail(out)}",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
