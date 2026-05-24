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

### 4. Set up your artist watchlist

```bash
cp artists.txt.example artists.txt
```

Edit `artists.txt` with your own list — one artist name per line. Blank lines are ignored. Prefix a line with `#` to comment it out without deleting it:

```
Ed Ruscha
Julie Mehretu
# Donald Judd     ← skipped, won't be searched this run
```

`artists.txt` is gitignored and will never be committed.

### 5. Run manually to verify

```bash
source .venv/bin/activate
python3 art_alerter.py
```

The run takes roughly 1 minute per artist (conservative rate limiting). Results are logged to `art_alerter.log` and stdout. An HTML digest is emailed when exhibitions are found.

---

## Scheduling with launchd

launchd is macOS's built-in scheduler. The setup below fires `run_art_alerter.sh` every morning at 9am. The script self-regulates — it checks a `.last_run` marker file and exits silently if fewer than 60 days have passed. If your Mac was off on the due date, the job runs the next morning when you open it.

### Step 1 — Install the plist

```bash
cp com.artalerter.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.artalerter.plist
```

### Step 2 — Set the start date

Since the first run already happened manually, stamp today's date into the marker file so the script won't run again for 60 days:

```bash
touch /Users/josephbertino/Library/CloudStorage/Dropbox/Coding/Python/art-alerter/.last_run
```

### Verify it's loaded

```bash
launchctl list | grep artalerter
```

### Unload / disable

```bash
launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/com.artalerter.plist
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

**launchd job not running**
```bash
# Check it's loaded
launchctl list | grep artalerter

# Check when .last_run was last modified
stat /Users/josephbertino/Library/CloudStorage/Dropbox/Coding/Python/art-alerter/.last_run

# Force a run now (temporarily rename marker so the script thinks it's due)
mv .last_run .last_run.bak && ./run_art_alerter.sh && mv .last_run.bak .last_run
```
