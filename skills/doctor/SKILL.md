---
name: doctor
description: Use when the user runs /devflow:doctor, sets up devflow on a new computer, or a devflow phase fails because a dependency command is missing. Checks that the plugins and local tools devflow depends on are installed.
---

# devflow · doctor

Run these checks and report a table: item · status · fix.

1. **Plugins** — run `claude plugin list` in Bash and confirm each plugin in
   `${CLAUDE_PLUGIN_ROOT}/skills/devflow/references/tools.md` is installed and enabled:
   `egm`, `superpowers`, `ponytail`, `code-review`.
   Fix: `bash "${CLAUDE_PLUGIN_ROOT}/install.sh"` from a terminal (outside Claude Code), or the
   individual commands in the repo README.
2. **Commands still exist** — for each plugin, check that the skills/commands listed in tools.md
   appear in the installed plugin's directory (`claude plugin list --json` gives install paths;
   look under their `skills/` and `commands/`). Report any renamed or missing name: that means
   tools.md needs updating.
3. **Local tools used by the hooks** — `python3`, `git`, `gh` (and `gh auth status`), `ruff`,
   `node`/`npx`. In the current project also check for `tsconfig.json`, `node_modules/.bin/tsc`,
   `eslint`/`biome`, `vitest`, `pytest`.
4. **Hook settings** — report the values of `stop_checks` and `edit_checks` (`/config`).

Missing local tools aren't fatal: the hooks skip any tool that isn't installed. Missing plugins are.
