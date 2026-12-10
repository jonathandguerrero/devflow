# devflow

My development workflow for Claude Code. It doesn't reimplement anything: it orchestrates four
community plugins, decides which one owns each phase, and adds quality hooks for Python and TypeScript.

```
1. DESIGN      EGM: brainstorm → draft → review (fresh context) → resolve → approved spec
               Ponytail off
2. PLAN        Superpowers writing-plans on the spec (every task cites its spec section)
               + plan review with EGM review-loop
3. BUILD       Superpowers: worktree + TDD + one subagent per task, Ponytail on
               Per-task review: spec compliance → code quality → over-engineering (/ponytail-review)
4. CLOSE       verification → /egm:egm-drift-report → /ponytail:ponytail-debt → PR ready (not draft)
5. PR REVIEW   /code-review → fixes → merge on approval
```

## Install (on each computer)

Requirements: Claude Code, `git`, `python3` (the hooks are dependency-free Python).

```bash
git clone https://github.com/jonathandguerrero/devflow.git
cd devflow
bash install.sh
```

Or manually, inside Claude Code:

```
/plugin marketplace add google/elephant-goldfish-model
/plugin marketplace add DietrichGebert/ponytail
/plugin marketplace add jonathandguerrero/devflow
/plugin install superpowers@claude-plugins-official
/plugin install code-review@claude-plugins-official
/plugin install egm@egm
/plugin install ponytail@ponytail
/plugin install devflow@jonathan-devflow
```

Then start a new session and run `/devflow:doctor`.

## Usage

| Command | What it does |
|---|---|
| `/devflow:devflow` | Entry point. Picks the route (trivial / small / feature) and resumes work in progress. Also triggers on its own when you ask to build something |
| `/devflow:design` | Phase 1 with EGM |
| `/devflow:plan` | Phase 2 with Superpowers |
| `/devflow:build` | Phase 3 with Superpowers + Ponytail |
| `/devflow:ship` | Phases 4 and 5: drift, debt, PR and /code-review |
| `/devflow:doctor` | Checks dependencies and local tools |

Each feature leaves these files in the project:

```
docs/designs/<slug>.md        approved spec (EGM)
docs/plans/<slug>.plan.md     implementation plan (Superpowers)
docs/devflow/<slug>.md        phase tracker, decisions and shortcut ledger
```

The tracker is what lets you resume work in another session or on another computer: the
session-start hook finds trackers with `status: in-progress` and reminds Claude about them.

## Hooks

| Event | What runs | On failure |
|---|---|---|
| SessionStart | Injects the phase-ownership rules and lists work in progress | — |
| PostToolUse (Write/Edit) | `ruff check` on `.py`; the project's biome or eslint on `.ts/.tsx/.js` | Claude sees the error and fixes it |
| Stop | On uncommitted files: `ruff` + `pytest -x`; `tsc --noEmit` + `vitest related` | Blocks the end of the turn once, with the output |

Tools that aren't installed are skipped without error. Both checks can be turned off in
`/config` (the plugin's `stop_checks` and `edit_checks` options).

## Maintenance

- **Other plugins' command names live only in** `skills/devflow/references/tools.md`.
  If a plugin renames something, fix it there.
- **Versions:** bump `version` in `.claude-plugin/plugin.json`, note the change in `CHANGELOG.md`,
  and create the tag `devflow--v<version>` (`claude plugin tag --push` from the repo root).
  On another computer: `claude plugin marketplace update jonathan-devflow`, then `/reload-plugins`.
- **Local development:** `claude --plugin-dir .` loads this copy without installing it;
  `claude plugin validate .` validates the manifests.

## Why dependencies aren't declared in `plugin.json`

Claude Code supports cross-marketplace `dependencies`, but if one can't be resolved the whole
plugin stops loading. So `install.sh` installs the dependencies and `/devflow:doctor` checks
them, without blocking devflow.
