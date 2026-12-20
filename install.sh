#!/usr/bin/env bash
# Install or update the adam-fde marketplace and every plugin it lists,
# for Claude Code, Codex, and Grok Build when those hosts are on PATH.
# Safe to re-run.
set -euo pipefail

MARKETPLACE_SOURCE="${1:-aeedgeworth/fde-dev-workflow}"
MARKETPLACE=adam-fde
PLUGINS=(fde databricks frontend-design humanizer apple-design)

if command -v claude >/dev/null 2>&1; then
  echo "== Claude Code"
  claude plugin marketplace add "$MARKETPLACE_SOURCE" 2>/dev/null \
    || claude plugin marketplace update "$MARKETPLACE"
  for plugin in "${PLUGINS[@]}"; do
    claude plugin install "$plugin@$MARKETPLACE"
  done
fi

if command -v codex >/dev/null 2>&1; then
  echo "== Codex"
  codex plugin marketplace add "$MARKETPLACE_SOURCE" 2>/dev/null \
    || codex plugin marketplace upgrade "$MARKETPLACE"
  for plugin in "${PLUGINS[@]}"; do
    codex plugin add "$plugin@$MARKETPLACE"
  done
fi

if command -v grok >/dev/null 2>&1; then
  echo "== Grok Build"
  grok plugin marketplace add "$MARKETPLACE_SOURCE" 2>/dev/null \
    || grok plugin marketplace update "$MARKETPLACE"
  grok plugin install fde --trust
fi

echo "Done. Start a new session to load the plugins."
