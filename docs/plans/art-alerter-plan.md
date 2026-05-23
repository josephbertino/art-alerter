# Art Alerter — Implementation Plan

## Requirements

| ID | Requirement | Priority |
|----|-------------|----------|
| R1 | Load artist list from artists.txt (one name per line) | Must Have |
| R2 | Claude API with web_search finds exhibitions per artist | Must Have |
| R3 | Date filter: include only current or within-3-months events; never past | Must Have |
| R4 | Geographic filter: NY (full state), CT, NJ, Philadelphia PA only | Must Have |
| R5 | Structured tool use for response parsing (zero fragility) | Must Have |
| R6 | HTML email digest sent to hardcoded Gmail via SMTP | Must Have |
| R7 | Per-artist error handling — one failure does not abort the run | Must Have |
| R8 | Structured logging to art_alerter.log + stdout | Must Have |
| R9 | fcron scheduling — monthly, with catchup on missed runs | Must Have |

---

### Unit 1: Project Scaffold

**Goal:** Create the static files and project structure every other unit depends on.

**Requirements trace:** R1, R9

**Dependencies:** None.

**Files:**
- `artists.txt` — one artist name per line; seeded with personal watchlist
- `config.json.example` — placeholder credentials template (committed to repo)
- `config.json` — real credentials (gitignored, never committed)
- `.gitignore` — excludes config.json and art_alerter.log
- `requirements.txt` — anthropic only
- `run_art_alerter.sh` — shell wrapper that cds to repo dir, activates venv, runs script

**Approach:** Pure file creation, no logic. `run_art_alerter.sh` must cd to the repo
directory before running so relative paths (artists.txt, config.json) resolve correctly.
`config.json.example` structure:
```json
{
  "anthropic_api_key": "your-anthropic-api-key-here",
  "gmail_address": "your-email@gmail.com",
  "gmail_app_password": "your-16-character-app-password"
}
```

**Patterns:** Standard Python project layout.

**Test scenarios:**
- [ ] Happy path: `cat artists.txt` shows artist names, one per line
- [ ] `config.json` is absent from git tracking after `.gitignore` is applied
- [ ] `run_art_alerter.sh` is executable (`chmod +x`) and cds to correct directory

**Verification:** `git status` shows no `config.json` tracked; `./run_art_alerter.sh`
fails cleanly with a readable error rather than a path or import crash.

**Planning-time unknowns:** None.

---

### Unit 2: ExhibitionFinder

**Goal:** Given an artist name, return a list of structured exhibition dicts
filtered by date and geography. One failure returns [] without aborting the run.

**Requirements trace:** R2, R3, R4, R5, R7

**Dependencies:** Unit 1 (config.json schema defined).

**Files:**
- `art_alerter.py` — `ExhibitionFinder` class

**Approach:**

Two tools passed to the Claude API call:

1. `web_search_20250305` — Anthropic built-in, executes server-side automatically
2. `report_exhibitions` — client-defined tool with this input schema:

```json
{
  "type": "object",
  "properties": {
    "exhibitions": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "title":  { "type": "string" },
          "venue":  { "type": "string" },
          "city":   { "type": "string" },
          "state":  { "type": "string" },
          "dates":  { "type": "string", "description": "Dates exactly as listed, e.g. 'January – March 2027', 'Opens May 15, 2027', 'On view now'" },
          "url":    { "type": "string" }
        },
        "required": ["title", "venue", "city", "state", "dates"]
      }
    }
  },
  "required": ["exhibitions"]
}
```

System prompt injects today's date and 3-month cutoff date. Key instructions:
- Only include exhibitions in: New York State, Connecticut, New Jersey, or Philadelphia PA
- Include if: currently running, opens within 3 months, or today falls within a listed date range
- When in doubt about whether an exhibition is still running, include it
- Never include an exhibition you are confident ended before today
- After searching, call report_exhibitions with your findings (empty list if none qualify)

When API returns, check `stop_reason == "tool_use"` and that a block with
`name="report_exhibitions"` is present in the response content. If either
check fails (Claude responded with prose instead of a tool call), log
`"[artist] — Claude did not call report_exhibitions, skipping"` and return [].
Otherwise extract `tool_use_block.input["exhibitions"]`. Do NOT send a
tool_result back — the conversation ends here. After extracting the list,
inject `{"artist": artist_name}` into each exhibition dict before returning.
Wrap entire method in try/except — on any error, log and return [].

**Patterns:** Anthropic SDK tool use pattern; system prompt with injected dates.

**Test scenarios:**
- [ ] Happy path: returns list of dicts with all required keys for a prominent artist
- [ ] No qualifying exhibitions found: returns [] without raising
- [ ] API / network error: logs error, returns [], does not propagate exception
- [ ] Fuzzy date mid-range (e.g. "Jan – Mar 2027", today = Feb 2): exhibition included
- [ ] No end date listed, start date upcoming: exhibition included
- [ ] Exhibition clearly ended months ago: not present in output
- [ ] Claude returns prose instead of tool call: logs warning, returns [], does not crash

**Verification:** Run manually for one artist, inspect returned list — all venues in
NY/CT/NJ/Philadelphia, no exhibitions clearly in the past, fuzzy-dated current
shows present, each dict contains an `artist` key.

**Planning-time unknowns:** None.

---

### Unit 3: Email Builder

**Goal:** Turn a flat list of exhibition dicts into a clean HTML email body,
grouped by artist.

**Requirements trace:** R6

**Dependencies:** Unit 2 (defines the exhibition dict shape).

**Files:**
- `art_alerter.py` — `build_html_email(exhibitions: list[dict]) -> str | None` function

**Approach:** Pure function — takes a list, returns an HTML string (or None if list
is empty). Groups exhibitions by artist. Each artist gets a section header. Each
exhibition shows: title, venue, city/state, dates (as-listed string), and a
hyperlinked URL. If `url` is empty or None, render the venue as plain text —
no anchor tag. Uses stdlib string formatting only — no external templating
library. Displays the `dates` field exactly as returned by Claude (human-readable,
not parsed).

**Patterns:** Simple HTML string construction; group-by using a dict.

**Test scenarios:**
- [ ] Happy path: multiple artists, multiple exhibitions each — grouped correctly
- [ ] Single artist, single exhibition — renders without error
- [ ] Empty list — returns None
- [ ] Exhibition with missing url — renders gracefully (no broken anchor tag)

**Verification:** Write output to a `.html` file, open in browser, confirm grouping
and formatting look correct.

**Planning-time unknowns:** None.

---

### Unit 4: EmailSender

**Goal:** Send the HTML digest to the hardcoded Gmail address via SMTP.

**Requirements trace:** R6

**Dependencies:** Unit 3 (produces the HTML body).

**Files:**
- `art_alerter.py` — `EmailSender` class

**Approach:** Standard `smtplib` + `email.mime`. Gmail SMTP on port 587 with
STARTTLS. Both `From` and `To` set to `joseph.bertino@gmail.com` (hardcoded).
Subject line: `"🎨 Art Exhibition Alert — [N] shows | [Month YYYY]"`.
Credentials loaded from config.json. Raises on SMTP failure — orchestrator
(Unit 5) catches and logs it. Does not call send() if html body is None.

**Patterns:** Same smtplib pattern as v1.

**Test scenarios:**
- [ ] Happy path: email arrives in inbox with correct subject and formatted HTML body
- [ ] Wrong app password: raises SMTPAuthenticationError, logged clearly
- [ ] None body passed: send() is never called, logged as "no exhibitions found"

**Verification:** Send a real test email; confirm receipt and inspect HTML rendering
in Gmail.

**Planning-time unknowns:** None.

---

### Unit 5: Orchestration + Logging

**Goal:** Wire all units together into a single runnable script with structured
logging and a 60-second delay between per-artist API calls.

**Requirements trace:** R1, R2, R3, R4, R5, R6, R7, R8

**Dependencies:** Units 1–4.

**Files:**
- `art_alerter.py` — `main()` function + logging configuration

**Approach:**

```
configure logging → art_alerter.log + stdout
log run-start header with timestamp

load artists from artists.txt → strip each line, skip blank/whitespace-only lines
                             → exit cleanly if file missing or no valid artists remain

all_exhibitions = []
for each artist:
    try:
        exhibitions = ExhibitionFinder.search(artist)
        all_exhibitions.extend(exhibitions)
        log: "artist X → N exhibitions found"
    except Exception:
        log: "artist X → FAILED (error details), skipping"
        continue
    sleep(60)  # conservative delay; accuracy over speed

html = build_html_email(all_exhibitions)
if html:
    EmailSender.send(html)
    log: "digest sent — N exhibitions across M artists"
else:
    log: "no exhibitions found — no email sent"

log run-end summary
```

Logging format: `YYYY-MM-DD HH:MM:SS | LEVEL | message`

**Patterns:** Python logging module with FileHandler + StreamHandler.

**Test scenarios:**
- [ ] Happy path: full run completes, email sent, log shows per-artist counts and summary
- [ ] One artist fails API call: remaining artists continue, failure logged per-artist
- [ ] All artists return empty: no email sent, log records "no exhibitions found"
- [ ] artists.txt missing: exits with clear log error, no crash
- [ ] artists.txt contains blank lines: blank lines skipped, valid artists processed normally

**Verification:** Full end-to-end run against real artist list. Inspect
`art_alerter.log` for correct timestamped structure. Confirm email received.

**Planning-time unknowns:** None.

---

## Quality Bar

- [x] Every unit has a requirements trace
- [x] Dependencies form a DAG (1 → 2 → 3 → 4 → 5, no cycles)
- [x] Every unit has at least 3 test scenarios
- [x] No unit touches more than 3 files
- [x] No new abstractions beyond what the task requires
- [x] 60-second inter-request delay is intentional (accuracy over speed) — not a placeholder
- [x] Handoff completeness: no engineer needs to invent product behavior
