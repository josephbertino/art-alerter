# Art Alerter

Searches the web for current and upcoming art exhibitions featuring artists on your personal watchlist, then emails you a monthly HTML digest. Covers solo shows, group exhibitions, and thematic surveys within reach of NYC: New York State, Connecticut, New Jersey, and Philadelphia.

---

## Setup

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Get credentials

**Anthropic API key**
1. Go to [console.anthropic.com](https://console.anthropic.com)
2. API Keys → Create Key
3. Copy the key (you won't be able to see it again)

**Gmail app password**
1. Go to your Google Account → Security → 2-Step Verification → App passwords
2. Create a new app password for "Mail"
3. Copy the 16-character password

### 3. Create config.json

```bash
cp config.json.example config.json
```

Edit `config.json` with your real credentials:

```json
{
  "anthropic_api_key": "sk-ant-...",
  "gmail_address": "you@gmail.com",
  "gmail_app_password": "xxxx xxxx xxxx xxxx"
}
```

`config.json` is gitignored and will never be committed.

### 4. Edit your artist watchlist

Edit `artists.txt` — one artist name per line, blank lines are ignored:

```
Ed Ruscha
Julie Mehretu
Donald Judd
```

### 5. Run manually to verify

```bash
source .venv/bin/activate
python3 art_alerter.py
```

The run takes roughly 1 minute per artist (conservative rate limiting). Results are logged to `art_alerter.log` and stdout. An HTML digest is emailed when exhibitions are found.

---

## Scheduling with fcron

fcron runs jobs on a schedule and catches up on missed runs if your Mac was off — ideal for a laptop that isn't always on.

### Install fcron

```bash
# Homebrew
brew install fcron

# or MacPorts
sudo port install fcron
```

### Start the fcron daemon

```bash
# Homebrew
sudo brew services start fcron

# MacPorts
sudo launchctl load -w /Library/LaunchDaemons/org.macports.fcron.plist
```

### Schedule the monthly run

```bash
fcrontab -e
```

Add this line (update the path to match your repo location):

```
@ 60d /path/to/art-alerter/run_art_alerter.sh
```

- `@ 60d` means "run every 60 days; if the machine was off when it was due, run at next opportunity"
- `run_art_alerter.sh` activates the venv and runs the script — no manual activation needed

Save and verify:

```bash
fcrontab -l
```

### Verify fcron is running

```bash
ps aux | grep fcron
```

---

## File structure

```
art_alerter.py        — main script
artists.txt           — your artist watchlist (edit this)
config.json           — credentials (gitignored, you create this)
config.json.example   — credential template
run_art_alerter.sh    — fcron wrapper script
requirements.txt      — anthropic SDK
art_alerter.log       — run log (created automatically, gitignored)
```

---

## Troubleshooting

**No exhibitions found for an artist**
Some artists may have no current shows in the search area, or announcements haven't been indexed yet. This is expected — the agent searches what's publicly available.

**API error 400: credit balance too low**
Top up at [console.anthropic.com](https://console.anthropic.com) → Plans & Billing. The run will continue for other artists; the failed artist logs an error and is skipped.

**Email not arriving**
- Confirm your Gmail app password is correct in `config.json`
- Check that 2-Step Verification is enabled on your Google Account
- Check `art_alerter.log` for SMTP errors

**fcron job not running**
```bash
# Check daemon is running
ps aux | grep fcron

# List scheduled jobs
fcrontab -l

# Check fcron log
tail -f /var/log/fcron.log
```
