#!/usr/bin/env bash
# Evaluate Pendle and Arbitrum with the Claude agent, using your own Claude Code
# sign-in (counts against your plan's usage limits). macOS; run: ./run_live.sh
set -euo pipefail
cd "$(dirname "$0")"

command -v python3 >/dev/null || { echo "python3 not found. Install Python 3.9 or newer."; exit 1; }
if ! command -v claude >/dev/null; then
  echo "The 'claude' command was not found."
  echo "Install Claude Code (https://code.claude.com/docs/en/setup), run 'claude' once to sign in, then retry."
  exit 1
fi

python3 -m venv .venv
.venv/bin/pip install --quiet -r requirements.txt

status=0
for coin in pendle arbitrum; do
  .venv/bin/python -m listing_agent evaluate "$coin" --backend claude-code --out output
  if grep -q "DETERMINISTIC TEMPLATE" "output/$coin/memo.md"; then
    echo "WARNING: $coin used the template, not Claude. See the reason above."
    status=1
  else
    echo "OK: output/$coin/memo.md was written with Claude."
  fi
done
exit $status
