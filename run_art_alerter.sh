#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

MARKER="$SCRIPT_DIR/.last_run"
INTERVAL_DAYS=60

# Exit silently if fewer than INTERVAL_DAYS have passed since last run
if [ -f "$MARKER" ]; then
    last_run=$(stat -f "%m" "$MARKER")
    now=$(date +%s)
    days_since=$(( (now - last_run) / 86400 ))
    if [ "$days_since" -lt "$INTERVAL_DAYS" ]; then
        exit 0
    fi
fi

if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
fi

python3 art_alerter.py && touch "$MARKER"
