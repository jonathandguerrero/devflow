#!/usr/bin/env bash
# Install devflow and the plugins it orchestrates, at user scope.
# Run from a normal terminal (not inside a Claude Code session):
#   bash install.sh jonathandguerrero/devflow
# Re-running is safe: already-added marketplaces and installed plugins are skipped.
set -uo pipefail

DEVFLOW_SOURCE="${1:-jonathandguerrero/devflow}"
if [[ -z "$DEVFLOW_SOURCE" ]]; then
  echo "Usage: bash install.sh [<github-user>/devflow | local path to the repo]" >&2
  exit 1
fi
command -v claude >/dev/null || { echo "'claude' command not found on PATH." >&2; exit 1; }

step() { printf '\n▸ %s\n' "$*"; }
try() { "$@" || echo "  (already present or failed — check the message above)"; }

step "Marketplaces"
try claude plugin marketplace add anthropics/claude-plugins-official
try claude plugin marketplace add google/elephant-goldfish-model
try claude plugin marketplace add DietrichGebert/ponytail
try claude plugin marketplace add "$DEVFLOW_SOURCE"

step "Plugins"
try claude plugin install superpowers@claude-plugins-official
try claude plugin install code-review@claude-plugins-official
try claude plugin install egm@egm
try claude plugin install ponytail@ponytail
try claude plugin install devflow@jonathan-devflow

step "Status"
claude plugin list

cat <<'MSG'

Done. Start a new Claude Code session and run /devflow:doctor to verify.
Optional tools used by the hooks: ruff, pytest, gh (and tsc / eslint / vitest in each TS project).
MSG
