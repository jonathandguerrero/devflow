# External tools devflow orchestrates

This is the ONLY place that names the commands of the plugins devflow depends on.
If an upstream plugin renames a skill or command, fix it here and bump devflow's version.
`/devflow:doctor` checks that each of these is installed.

Last verified against upstream READMEs: 2026-12-10.

| Role | Plugin (install id) | Commands / skills used |
|---|---|---|
| Design | `egm@egm` (marketplace `google/elephant-goldfish-model`) | `/egm:egm-brainstorm`, `/egm:egm-draft`, `/egm:egm-review <file>`, `/egm:egm-resolve`, `/egm:egm-review-loop`, `/egm:egm-lite`, `/egm:egm-bootstrap`, `/egm:egm-drift-report <dir>` |
| Plan + build | `superpowers@claude-plugins-official` | skills `superpowers:writing-plans`, `superpowers:using-git-worktrees`, `superpowers:subagent-driven-development`, `superpowers:test-driven-development`, `superpowers:requesting-code-review`, `superpowers:receiving-code-review`, `superpowers:verification-before-completion`, `superpowers:systematic-debugging`, `superpowers:finishing-a-development-branch` |
| Minimalism | `ponytail@ponytail` (marketplace `DietrichGebert/ponytail`) | `/ponytail` (on), `/ponytail off`, `/ponytail:ponytail-review`, `/ponytail:ponytail-debt` |
| PR review | `code-review@claude-plugins-official` | `/code-review` (on a PR branch, PR must not be a draft) |

## Superpowers skills devflow does NOT use

- `superpowers:brainstorming` — design belongs to EGM. Never invoke it inside devflow.
- `superpowers:executing-plans` — devflow always uses subagent-driven-development so every task gets a fresh-context review.

## Artifact locations (inside the user's project)

| Artifact | Path |
|---|---|
| Concept brief (EGM) | wherever EGM writes `concepts_brief.md` — move it to `docs/designs/<slug>.brief.md` |
| Approved spec (EGM) | `docs/designs/<slug>.md` |
| Implementation plan | `docs/plans/<slug>.plan.md` |
| Phase tracker | `docs/devflow/<slug>.md` |
| Shortcut ledger | output of `/ponytail:ponytail-debt`, appended to `docs/devflow/<slug>.md` |
