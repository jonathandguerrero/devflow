---
name: build
description: devflow phase 3. Use to implement an approved plan from docs/plans/ in an isolated worktree with TDD, one fresh subagent per task, Ponytail minimalism, and a two-stage plus over-engineering review after each task. Invoked by the devflow orchestrator or directly with /devflow:build.
---

# devflow · Phase 3 — Build (Superpowers + Ponytail)

Command names: `${CLAUDE_PLUGIN_ROOT}/skills/devflow/references/tools.md`.

## Input check

Require `docs/plans/<slug>.plan.md` (route `feature`) or an approved `/egm:egm-lite` result
(route `small`). Otherwise stop and route back.

## Setup

1. `superpowers:using-git-worktrees` — new branch `feat/<slug>` (or `fix/<slug>`), project setup,
   clean test baseline. If the baseline is red, stop and show the failures; don't build on red.
2. Turn Ponytail on: `/ponytail`.
3. Record the branch in the tracker.

## Per task (superpowers:subagent-driven-development)

For each task in the plan, in order:

1. Dispatch a fresh implementer subagent with: the task text, the spec sections it cites,
   and these rules — TDD per `superpowers:test-driven-development`; simplest code that satisfies
   the spec (Ponytail); any deliberate shortcut gets a `ponytail:` comment naming its upgrade path.
2. Review, each in fresh context, in this order:
   a. **Spec compliance** — does it do exactly what the cited sections say, no more, no less?
   b. **Code quality** — `superpowers:requesting-code-review`.
   c. **Over-engineering** — `/ponytail:ponytail-review` on the task's diff.
3. Critical findings block the next task. Fix them via `superpowers:receiving-code-review`
   (verify each finding before applying it; push back with evidence when a finding is wrong).
4. Commit the task. Tick it in the plan file.

If a task reveals that the spec is wrong or incomplete: stop, explain, and ask the user whether
to amend the spec (back to `/devflow:design` for that section) or adjust the task.

For a bug whose cause isn't obvious, switch to `superpowers:systematic-debugging` before changing code.

## Gate

All tasks ticked, full test suite green (`superpowers:verification-before-completion` — show the
command and its output, don't just claim it). Tick phase 3 and invoke `/devflow:ship`.
