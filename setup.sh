#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

BOLD='\033[1m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

step() { echo -e "\n${BLUE}${BOLD}→ $1${NC}"; }
ok()   { echo -e "${GREEN}✓ $1${NC}"; }
fail() { echo -e "${RED}✗ $1${NC}"; exit 1; }

echo -e "\n${BOLD}🎨 Art Alerter Setup${NC}"
echo "================================"

# ── Python 3 ──────────────────────────────────────────────────────────────────
step "Checking Python 3..."
command -v python3 &>/dev/null || fail "Python 3 not found. Install it from https://python.org and re-run."
ok "$(python3 --version)"

# ── Virtual environment ────────────────────────────────────────────────────────
step "Setting up virtual environment..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    ok "Virtual environment created"
else
    ok "Virtual environment already exists"
fi

# ── Dependencies ───────────────────────────────────────────────────────────────
step "Installing dependencies..."
.venv/bin/pip install -r requirements.txt -q
ok "Dependencies installed"

# ── config.json ───────────────────────────────────────────────────────────────
step "Setting up config.json..."
if [ ! -f "config.json" ]; then
    echo ""
    echo "  You'll need:"
    echo "    • Anthropic API key  →  https://console.anthropic.com (API Keys)"
    echo "    • Gmail app password →  Google Account → Security → 2-Step Verification → App passwords"
    echo ""
    read -rp "  Anthropic API key:           " api_key
    read -rp "  Gmail address:               " gmail_address
    read -rsp "  Gmail app password (hidden): " gmail_password
    echo ""

    python3 - <<PYEOF
import json
config = {
    "anthropic_api_key": """$api_key""",
    "gmail_address": """$gmail_address""",
    "gmail_app_password": """$gmail_password"""
}
with open("config.json", "w") as f:
    json.dump(config, f, indent=2)
PYEOF
    ok "config.json created"
else
    ok "config.json already exists — skipping"
fi

# ── artists.txt ────────────────────────────────────────────────────────────────
step "Setting up artists.txt..."
if [ ! -f "artists.txt" ]; then
    cp artists.txt.example artists.txt
    ok "artists.txt created from example"
    echo "     Edit artists.txt with your own watchlist before running."
else
    ok "artists.txt already exists — skipping"
fi

# ── Permissions ────────────────────────────────────────────────────────────────
chmod +x run_art_alerter.sh

# ── Launcher ───────────────────────────────────────────────────────────────────
# launchd runs this instead of /bin/bash, which macOS blocks from reading ~/Desktop.
# Built only if missing, because a rebuilt launcher may lose its folder access.
# Delete it to force a rebuild after changing launcher.c.
step "Building launcher..."

LAUNCHER_DIR="$HOME/Library/Application Support/art-alerter"
LAUNCHER="$LAUNCHER_DIR/art-alerter-launcher"

if [ -x "$LAUNCHER" ]; then
    ok "Launcher already built"
else
    mkdir -p "$LAUNCHER_DIR"
    clang -O2 -o "$LAUNCHER" launcher.c
    ok "Launcher built at $LAUNCHER"
fi

# ── launchd ────────────────────────────────────────────────────────────────────
step "Installing launchd scheduler..."

PLIST_LABEL="com.artalerter"
PLIST_DEST="$HOME/Library/LaunchAgents/$PLIST_LABEL.plist"

# launchd can't open a log file on the Desktop that it didn't create itself.
LAUNCHD_LOG="$HOME/Library/Logs/art-alerter.log"

mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"

cat > "$PLIST_DEST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>$PLIST_LABEL</string>
    <key>ProgramArguments</key>
    <array>
        <string>$LAUNCHER</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>$LAUNCHD_LOG</string>
    <key>StandardErrorPath</key>
    <string>$LAUNCHD_LOG</string>
</dict>
</plist>
PLIST

launchctl bootout "gui/$(id -u)" "$PLIST_DEST" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST_DEST"
ok "launchd job registered (fires daily at 9am, runs every 60 days)"

# ── First run ──────────────────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}Setup complete! 🎉${NC}"
echo ""
read -rp "Run Art Alerter now to test? (y/n): " run_now

if [[ "$run_now" =~ ^[Yy]$ ]]; then
    echo ""
    step "Running Art Alerter..."
    source .venv/bin/activate
    python3 art_alerter.py
    touch .last_run
    echo ""
    ok "Done! Check your inbox. Next automated run in 60 days."
else
    touch .last_run
    echo ""
    ok "All set. Next automated run in 60 days."
fi
