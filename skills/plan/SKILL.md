---
name: plan
description: devflow phase 2. Use to turn an approved spec in docs/designs/ into a task-by-task implementation plan with superpowers:writing-plans, reviewed in fresh context. Invoked by the devflow orchestrator or directly with /devflow:plan.
---

# devflow · Phase 2 — Plan (Superpowers, reviewed by EGM)

Command names: `${CLAUDE_PLUGIN_ROOT}/skills/devflow/references/tools.md`.

## Input check

Require an approved spec at `docs/designs/<slug>.md`. If it doesn't exist, stop and route to
`/devflow:design`. Never plan from chat history alone.

## Steps

1. Invoke `superpowers:writing-plans` and give it, explicitly:
   - the spec path `docs/designs/<slug>.md` as the single source of requirements;
   - the output path `docs/plans/<slug>.plan.md`;
   - these extra rules for every task:
     - a `Spec:` line citing the section(s) it implements (e.g. `Spec: §2.1, §3`);
     - the failing test it starts with;
     - the verification command, using the project's own tooling (pytest / vitest / tsc).
2. **Traceability check** — every numbered section of the spec that describes behavior must be
   cited by at least one task. List any uncovered section and ask the user whether it's
   out of scope or missing.
3. **Fresh-context review (recommended for route `feature`)** — run `/egm:egm-review-loop` on
   the plan with the spec as reference material. Address findings the user accepts.

## Gate

Show: number of tasks, the uncovered-spec list (should be empty), and any review findings left
open. Ask the user to approve the plan before starting implementation. On yes: tick phase 2 in the
tracker and invoke `/devflow:build`.
