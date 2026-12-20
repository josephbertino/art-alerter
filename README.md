# Art Alerter

Searches the web for current and upcoming art exhibitions featuring artists on your personal watchlist, then emails you a bimonthly HTML digest. Covers solo shows, group exhibitions, and thematic surveys within reach of NYC: New York State, Connecticut, New Jersey, and Philadelphia.

---

## Quick start

```bash
./setup.sh
```

The setup script handles everything: virtual environment, dependencies, credentials, artist watchlist, and scheduling. You'll be prompted for your Anthropic API key and Gmail app password, then offered a test run.

**You'll need before running:**
- **Anthropic API key** → [console.anthropic.com](https://console.anthropic.com) → API Keys → Create Key
- **Gmail app password** → Google Account → Security → 2-Step Verification → App passwords → Create

---

## Your artist watchlist

Edit `artists.txt` — one name per line. Blank lines are ignored. Prefix with `#` to skip an artist without removing them:

```
Ed Ruscha
Julie Mehretu
# Donald Judd     ← skipped this run
```

`artists.txt` is gitignored and never committed.

---

## How it runs

Art Alerter fires automatically every 60 days via macOS launchd. The scheduler checks daily at 9am; if your Mac was off on the due date, it catches up the next morning when you open it.

launchd starts `art-alerter-launcher`, a small program that `setup.sh` builds from `launcher.c` into `~/Library/Application Support/art-alerter/`. The launcher runs `run_art_alerter.sh`. It exists because macOS does not let a launchd job started with `/bin/bash` read `~/Desktop`, `~/Documents` or `~/Downloads`, so a project kept in one of those folders would fail every day.

To run manually at any time:

```bash
source .venv/bin/activate
python3 art_alerter.py
```

Results are logged to `art_alerter.log`. launchd's own output, including any error from before Python starts, goes to `~/Library/Logs/art-alerter.log`. An HTML digest is emailed when exhibitions are found — nothing is sent if there's nothing to report.

---

## File structure

```
setup.sh              — one-command setup
art_alerter.py        — main script
artists.txt           — your watchlist (gitignored, created by setup.sh)
artists.txt.example   — watchlist template
config.json           — credentials (gitignored, created by setup.sh)
config.json.example   — credentials template
run_art_alerter.sh    — launchd wrapper with 60-day interval check
launcher.c            — source for the program launchd starts (built by setup.sh)
com.artalerter.plist  — launchd plist reference
requirements.txt      — anthropic SDK
art_alerter.log       — run log (created automatically, gitignored)
```

---

## Troubleshooting

**No exhibitions found for an artist**
Some artists may have no current shows in the search area, or the announcement hasn't been indexed yet. This is expected — the agent searches what's publicly available.

**API error 400: credit balance too low**
Top up at [console.anthropic.com](https://console.anthropic.com) → Plans & Billing. The run continues for other artists; the failed artist is logged and skipped.

**Email not arriving**
- Confirm your Gmail app password is correct in `config.json`
- Check that 2-Step Verification is enabled on your Google Account
- Check `art_alerter.log` for SMTP errors

**launchd job not running**

Check `~/Library/Logs/art-alerter.log` first. If it says `Operation not permitted`, macOS is blocking the launcher from the project folder. Allow `art-alerter-launcher` under System Settings → Privacy & Security → Files & Folders, or add it to Full Disk Access. Rebuilding the launcher makes it a new program to macOS, so this can come back after `launcher.c` changes.

```bash
# Check it's registered; the second column is the last exit code
launchctl list | grep artalerter

# Force a run now
mv .last_run .last_run.bak && ./run_art_alerter.sh && mv .last_run.bak .last_run

# Unload the scheduler
launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/com.artalerter.plist
```
