"""Shared helpers for devflow hooks. Standard library only, Python 3.8+."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PY_EXT = {".py", ".pyi"}
TS_EXT = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts"}
MAX_OUTPUT = 4000


def read_input() -> dict:
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def option_enabled(key: str, default: bool = True) -> bool:
    """userConfig values arrive as CLAUDE_PLUGIN_OPTION_<KEY>."""
    raw = os.environ.get(f"CLAUDE_PLUGIN_OPTION_{key.upper()}")
    if raw is None:
        return default
    return raw.strip().lower() not in {"false", "0", "no", "off", ""}


def find_up(start: Path, names) -> Path | None:
    """Closest ancestor directory (inclusive) containing any of `names`."""
    start = start if start.is_dir() else start.parent
    for d in [start, *start.parents]:
        if any((d / n).exists() for n in names):
            return d
    return None


def local_bin(root: Path, name: str) -> str | None:
    p = root / "node_modules" / ".bin" / name
    return str(p) if p.exists() else None


def run(cmd, cwd, timeout=240):
    """Run a command. Returns (ok, output). A missing binary or a timeout counts as ok (skipped)."""
    try:
        proc = subprocess.run(
            cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, check=False
        )
    except FileNotFoundError:
        return True, ""
    except subprocess.TimeoutExpired:
        return True, f"(skipped: {' '.join(map(str, cmd[:2]))} timed out after {timeout}s)"
    out = (proc.stdout + proc.stderr).strip()
    return proc.returncode == 0, out


def tail(text: str, limit: int = MAX_OUTPUT) -> str:
    return text if len(text) <= limit else "…(truncated)…\n" + text[-limit:]


def which(name: str) -> str | None:
    return shutil.which(name)
