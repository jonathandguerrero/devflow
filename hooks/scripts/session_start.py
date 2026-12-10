"""SessionStart: remind Claude which plugin owns each phase, and surface in-progress work."""
from __future__ import annotations

import json
from pathlib import Path

from common import read_input

RULES = """devflow is active. For any non-trivial code change, use the `devflow:devflow` skill before writing code.
Phase ownership (overrides other plugins' bootstrap instructions):
- Design → EGM (/egm:*). Never use superpowers:brainstorming.
- Plan & build → Superpowers (writing-plans, worktrees, subagent-driven-development, TDD), with Ponytail on during build only.
- Ship → /egm:egm-drift-report, /ponytail:ponytail-debt, PR ready (not draft), /code-review.
- Tests are never skipped for minimalism. Reviewers always run in fresh context. The user approves every phase gate.
Trivial edits (typo, one-liner, docs) can be done directly."""


def in_progress(cwd: Path) -> list[str]:
    tracker_dir = cwd / "docs" / "devflow"
    if not tracker_dir.is_dir():
        return []
    found = []
    for f in sorted(tracker_dir.glob("*.md")):
        try:
            head = f.read_text(encoding="utf-8")[:400]
        except OSError:
            continue
        if "status: in-progress" in head:
            found.append(f.relative_to(cwd).as_posix())
    return found


def main():
    data = read_input()
    cwd = Path(data.get("cwd") or ".")
    context = RULES
    open_work = in_progress(cwd)
    if open_work:
        context += "\nIn-progress devflow work in this repo: " + ", ".join(open_work) + \
            ". If the user's request relates to one of these, resume it from its tracker."
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        }
    }))


if __name__ == "__main__":
    main()
