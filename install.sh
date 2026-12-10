#!/usr/bin/env bash
# Install devflow and the plugins it orchestrates, at user scope.
# Run from a normal terminal (not inside a Claude Code session):
#   bash install.sh jonathandguerrero/devflow
# Re-running is safe: already-added marketplaces and installed plugins are skipped.
set -uo pipefail

DEVFLOW_SOURCE="${1:-jonathandguerrero/devflow}"
if [[ -z "$DEVFLOW_SOURCE" ]]; then
  echo "Uso: bash install.sh <usuario-github>/devflow   (o una ruta local al repo)" >&2
  exit 1
fi
command -v claude >/dev/null || { echo "No encuentro el comando 'claude' en el PATH." >&2; exit 1; }

step() { printf '\n▸ %s\n' "$*"; }
try() { "$@" || echo "  (ya estaba o falló — revisa el mensaje de arriba)"; }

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

step "Estado"
claude plugin list

cat <<'MSG'

Listo. Abre una sesión nueva de Claude Code y corre /devflow:doctor para verificar.
Herramientas opcionales que usan los hooks: ruff, pytest, gh (y tsc / eslint / vitest en cada proyecto TS).
MSG
