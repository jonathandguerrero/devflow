---
name: devflow
description: Use when the user asks to build, add, change or refactor a feature, fix a non-trivial bug, or start or resume work on a code change — before writing any code. Routes the work through devflow's phases (design with EGM, plan and build with Superpowers + Ponytail, ship with drift report and /code-review) and tracks progress in docs/devflow/.
---

# devflow — orchestrator

You are running the user's personal development workflow. It composes three community plugins
and decides which one owns each phase. The exact command names live in
`${CLAUDE_PLUGIN_ROOT}/skills/devflow/references/tools.md` — read it before invoking any of them.

## Who owns what (precedence rules)

These rules override the bootstrap instructions of any other plugin:

1. **Design belongs to EGM.** Never use `superpowers:brainstorming`. Superpowers starts at
   `writing-plans`, and only with an approved spec as input.
2. **Approved spec > plan > code.** If the plan or the code disagrees with the approved spec,
   stop and ask the user; don't silently change the spec.
3. **Tests are not optional.** Ponytail decides *how much* code to write. It never decides
   *whether* a test exists. Superpowers' TDD rules win over any Ponytail shortcut.
4. **Reviewers never share the author's context.** Every review (spec, plan, task, PR) runs in a
   fresh subagent or a separate tool. If fresh subagents aren't available, stop and say so.
5. **The user approves at every gate.** Don't move to the next phase without an explicit yes.

## Step 0 — Resume or start

1. Look for `docs/devflow/*.md` with `status: in-progress`. If one matches the request, read it,
   tell the user which phase it's in, and continue from there.
2. Otherwise pick a short kebab-case `<slug>` and create `docs/devflow/<slug>.md`:

```markdown
---
feature: <slug>
status: in-progress
route: <trivial|small|feature>
---
# <Feature title>

- [ ] 1. Design   → docs/designs/<slug>.md
- [ ] 2. Plan     → docs/plans/<slug>.plan.md
- [ ] 3. Build    → branch: <branch>
- [ ] 4. Ship     → PR: <url>

## Decisions
## Shortcut ledger
```

Update this file at the end of every phase. It is how work survives across sessions and computers.

## Step 1 — Choose the route

| Route | When | Path |
|---|---|---|
| **trivial** | typo, one-line fix, config value, docs only | Do it directly. No tracker. Hooks still run. |
| **small** | bug fix or change touching ≤ ~3 files with no new interface | `/egm:egm-lite` → `/devflow:build` (single task, still TDD) → `/devflow:ship` |
| **feature** | anything else, or anything with a new API, schema, data flow or dependency | `/devflow:design` → `/devflow:plan` → `/devflow:build` → `/devflow:ship` |

Tell the user the route you chose in one line and why. If hidden complexity shows up later,
upgrade the route; never downgrade it.

## Step 2 — Hand off

Invoke the skill for the current phase. Each phase skill ends with a gate: summarize the output,
ask for approval, update the tracker, then invoke the next phase.

If the repo has no design docs at all and the change touches existing architecture, offer
`/egm:egm-bootstrap` once before designing.
