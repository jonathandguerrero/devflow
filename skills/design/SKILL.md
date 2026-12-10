---
name: design
description: devflow phase 1. Use to turn a feature idea into an approved spec with EGM (brainstorm, draft, fresh-context review, resolve). Invoked by the devflow orchestrator or directly with /devflow:design.
---

# devflow · Phase 1 — Design (EGM)

Command names: `${CLAUDE_PLUGIN_ROOT}/skills/devflow/references/tools.md`.

## Before starting

- Run `/ponytail off`. Minimalism is for code, not for exploring the problem: it would cut scope
  before the user has decided it.
- Make sure `docs/devflow/<slug>.md` exists (see the devflow skill).

## Steps

1. **Explore** — `/egm:egm-brainstorm`. Let EGM's fresh reviewers challenge the idea.
   Save the brief as `docs/designs/<slug>.brief.md`.
2. **Draft** — `/egm:egm-draft` from the brief. Answer EGM's section-by-section questions with
   the user; don't answer on the user's behalf when a decision is architectural.
3. **Review** — `/egm:egm-review <draft file>`. This must run with fresh subagents. If EGM stops
   because it can't create them, stop too and tell the user.
4. **Resolve** — `/egm:egm-resolve`. The user decides which findings to address. Record each
   decision (accepted / rejected + one-line reason) under `## Decisions` in the tracker.
5. **Save** — the approved spec goes to `docs/designs/<slug>.md`. Number its sections
   (`## 1. …`, `### 1.1 …`) so the plan can cite them.

## Gate

Summarize in ≤ 8 lines: goal, scope in/out, key decisions, open risks. Ask the
user to approve the spec before moving to planning. On yes: tick phase 1 in the tracker and invoke
`/devflow:plan`. On no: loop back to the step the user points at.
