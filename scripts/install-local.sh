#!/usr/bin/env bash
# Install this plugin into the active Hermes home and print next steps.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BASE_URL="${SHOW_UP_BASE_URL:-}"

echo "Validating plugin at $ROOT"
hermes plugins validate "$ROOT"

echo "Installing (file://)…"
hermes plugins install "file://${ROOT}" --force --enable --yes-deps

if [[ -n "$BASE_URL" ]]; then
  echo "Note: set base URL after gateway loads plugin:"
  echo "  /gym set base_url ${BASE_URL}"
fi

echo
echo "Done. Restart gateway so /gym appears in Telegram:"
echo "  hermes gateway restart --system   # from SSH"
echo "  or /restart in chat"
echo
echo "Remove competing quick_commands.gym from config.yaml if present."
