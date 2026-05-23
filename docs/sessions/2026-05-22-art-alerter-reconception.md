# Session Q&A Log: Art Alerter Reconception

**Date:** 2026-05-22
**Mode:** New Product
**Scope:** Standard
**Phases completed:** 0, 1, 2, 3, 4, 5, 7
**Outcome:** Full product planning suite produced (4 product docs + 1 implementation plan). Phase 5 review resolved 3 P1 findings. Implementation begins next.

---

## Questions & Answers by Phase

### Phase 0: Intake & Route

**Q:** What do you want to plan today?
**User:** Reconceive the Art-Alerter tool from scratch — share vision, iterate on design.
**AI position:** Routed to New Product mode (clean slate, prior code deleted). Scope classified as Standard.
**Resolved:** New Product mode confirmed.

---

### Phase 2: Challenge & Explore

**Q:** If an exhibition runs for 3 months, should it appear in every monthly digest while it's running — or only the first time the agent discovers it?
**User:** Every digest while it's current.
**AI position:** Agreed — stateless design is simpler and a complete monthly snapshot is more useful than a filtered one.
**Resolved:** No deduplication. Stateless design.

---

**Q:** When the agent searches for "upcoming" exhibitions, how far into the future should it look?
**User:** 3 months ahead.
**AI position:** Agreed — 3 months gives enough lead time to plan a visit without surfacing speculative or easily-cancelled future announcements.
**Resolved:** 3-month lookahead window.

---

**Q:** How should the agent define the geographic search radius?
**User:** NY (whole state), CT, NJ, Philadelphia.
**AI position:** Explicit hardcoded region list is better than instructing the AI to reason about travel times — more predictable, no drift.
**Resolved:** Geographic scope: NY, CT, NJ, Philadelphia PA.

---

**Q:** How do you want to handle scheduling? (cron misses runs if laptop is off)
**User:** fcron (same as v1) — catchup behavior.
**AI position:** Agreed for a personal tool that runs monthly. GitHub Actions would be more reliable but adds cloud dependency the user doesn't want.
**Resolved:** fcron scheduling.

---

### Phase 4: Structure

**Q:** How should the agent return exhibition data to the script?
**User:** Structured tool use (after clarification of what it means).
**AI position:** Strongly recommended structured tool use — eliminates the exact JSON parsing fragility that broke v1.
**Resolved:** `report_exhibitions` client-defined tool with explicit schema.

---

**Q:** How much delay between per-artist API calls?
**User:** "Run as slow as possible — I don't care if it takes 5 minutes, it's a background job."
**AI position:** Conservative delay is correct for a background monthly job. Set to 60 seconds.
**Resolved:** 60-second delay between per-artist API calls.

---

**Q:** What should happen if Claude finds no exhibitions for an artist?
**User:** Skip silently.
**AI position:** Agreed — no noise in the digest for artists with no current shows.
**Resolved:** Skip silently, artist does not appear in email.

---

**Q (mid-phase clarification):** User raised that exhibitions with fuzzy dates ("Jan – Mar 2027") or no end date should be included if the show is current or upcoming.
**AI position:** This changes the schema design. Switched from YYYY-MM-DD start/end fields to a free-form `dates` string. Claude makes the inclusion judgment based on the system prompt. Better handles real gallery date formats.
**Resolved:** `dates` field is a free-form string exactly as listed. Claude filters by date, not the script.

---

### Phase 5: Validate

**Finding CEO-1:** Claude response without `report_exhibitions` tool call not handled — would crash or silently fail.
**Resolution:** Added explicit check for `stop_reason == "tool_use"` and `report_exhibitions` in response content. Log warning and return `[]` if not present.

**Finding Eng-1:** `artist` key missing from exhibition schema — Unit 3 grouping by artist would break.
**Resolution:** After extracting exhibitions from tool call, inject `artist_name` into each dict before returning.

**Finding Eng-2:** Blank lines in `artists.txt` not skipped — would pass empty string to Claude.
**Resolution:** Strip each line and skip blank/whitespace-only entries when loading.

---

## Key Decisions

| Decision | Chosen | Phase | Rationale |
|----------|--------|-------|-----------|
| Deduplication | None (stateless) | 2 | Simpler; complete monthly snapshots preferred |
| Lookahead window | 3 months | 2 | Enough planning time without speculative results |
| Geographic scope | NY, CT, NJ, Philadelphia | 2 | Explicit list; no AI drift on travel time reasoning |
| Scheduling | fcron | 2 | Catchup behavior; no cloud dependency |
| Response format | Structured tool use | 4 | Eliminates JSON parsing fragility from v1 |
| Request delay | 60 seconds | 4 | Conservative; accuracy over speed |
| Empty artist results | Skip silently | 4 | Clean digest, no noise |
| Date format in schema | Free-form string | 4 | Handles fuzzy gallery dates ("Jan – Mar 2027") |

---

## Positions Where AI Pushed Back

| Topic | AI Position | User Response | Final Resolution |
|-------|------------|---------------|------------------|
| Scheduling mechanism | Recommended GitHub Actions as more reliable for monthly job | User preferred fcron (familiar, already set up) | fcron accepted; reliability tradeoff acknowledged |
| Rate limiting | Proposed 5-second delay | User said "as slow as possible, it's a background job" | 60 seconds adopted |
