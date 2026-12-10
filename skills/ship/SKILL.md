---
name: ship
description: devflow phases 4-5. Use when implementation is done to check the code against the approved spec (EGM drift report), harvest Ponytail shortcuts into a debt ledger, open a ready-for-review PR, and run /code-review on it. Invoked by the devflow orchestrator or directly with /devflow:ship.
---

# devflow · Phases 4–5 — Ship (EGM + Ponytail + Superpowers + code-review)

Command names: `${CLAUDE_PLUGIN_ROOT}/skills/devflow/references/tools.md`.

## 4. Close

1. **Verify** — `superpowers:verification-before-completion`: full test suite, typecheck and lint,
   with real output.
2. **Drift** — `/egm:egm-drift-report docs/designs/`. For each drift item, ask the user:
   fix the code, or amend the spec (and log the decision in the tracker). The spec in the repo
   must describe what was actually built before the PR opens.
3. **Debt** — `/ponytail:ponytail-debt`. Append the ledger under `## Shortcut ledger` in
   `docs/devflow/<slug>.md`. Anything the user marks as "must fix now" goes back to `/devflow:build`.
4. **Branch** — `superpowers:finishing-a-development-branch`, choosing "open PR".
   - The PR must be **ready for review, not a draft**: `/code-review` skips drafts.
     If it was created as draft, run `gh pr ready`.
   - PR body: link the spec, the plan and the tracker; paste the drift outcome and the debt ledger.

## 5. PR review

1. Run `/code-review` on the PR branch. It posts high-confidence findings as GitHub comments,
   visible to the team — tell the user before running it.
2. Handle each finding with `superpowers:receiving-code-review`. Fixes follow TDD and get their
   own commits.
3. When findings are resolved and checks are green, tell the user the PR is ready to merge.
   Don't merge without an explicit yes.

## Close the tracker

Set `status: done` in `docs/devflow/<slug>.md`, tick phase 4 with the PR URL, and remove the
worktree only if the user agrees.
