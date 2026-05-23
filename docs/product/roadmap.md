# Roadmap

## Phase 1: Prove It Works
**Hypothesis:** We believe Claude's web_search tool can reliably surface
current and upcoming exhibitions for a personal artist watchlist, filtered
by geography and date, with enough accuracy to be useful.
**We'll know it's true when:** The first monthly digest contains at least
one real, attending-worthy exhibition with correct venue, dates, and link —
and zero past or out-of-region results.
**Goal:** Validate that the core pipeline (search → filter → email) works
end-to-end without manual cleanup.
**Deliverables:**
- artists.txt — static artist watchlist
- art_alerter.py — main script (Claude API + web_search + Gmail SMTP)
- config.json.example — credential template
- run_art_alerter.sh — wrapper script for fcron
- fcron setup instructions in README
**Exit criteria:** One successful unattended monthly run with a useful digest.

## Phase 2: Make It Reliable
**Hypothesis:** We believe the pipeline will encounter edge cases (malformed
Claude responses, rate limits, SMTP failures) often enough to warrant
structured error handling and logging.
**We'll know it's true when:** The tool survives 3 consecutive monthly runs
without requiring manual intervention to recover from an error.
**Goal:** Harden the script against the failure modes identified in planning:
date blindness, geographic drift, malformed API responses, and SMTP failures.
**Deliverables:**
- Retry logic for Claude API failures
- Graceful per-artist error handling (one bad artist doesn't abort the run)
- Structured log file with per-run summary
- Email fallback: if no exhibitions found, send a "nothing this month" note
**Exit criteria:** 3 clean consecutive runs logged, no silent failures.

## Phase 3: Make It Yours
**Hypothesis:** We believe small quality-of-life improvements to the email
format and artist list management will make the tool feel polished enough
to use indefinitely.
**We'll know it's true when:** The digest email is something you'd forward
to a friend without embarrassment.
**Goal:** Polish output quality and make the artist list easy to maintain.
**Deliverables:**
- Improved HTML email template (grouping by artist, cleaner layout)
- Support for artist list comments/annotations in the CSV
- Optional: per-artist search tuning (e.g., "focus on solo shows only")
**Exit criteria:** User-confirmed satisfaction with digest quality over
2 consecutive runs.

## Deferred (Backlog)
- Deduplication / memory across runs — deferred; redundancy is acceptable
- Multi-user support — explicitly out of scope (personal tool)
- Web UI — not needed; email is the interface
- Ticket/reservation links — nice to have, not worth the complexity
