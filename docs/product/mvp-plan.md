# MVP Plan

## Core Value Proposition
A single monthly email that reliably tells Joe which artists on his watchlist
are showing within reach of NYC — with zero past events, zero out-of-region
venues, and no manual effort.

## MVP Scope

### Must Have (MVP gates on these)
- Artist list loaded from a static text/CSV file in the repo
- Claude API with web_search tool queries each artist for exhibitions
- Agent is given today's date; only returns events current or within 3 months
- Geographic filter: NY (full state), CT, NJ, Philadelphia
- HTML email digest sent to hardcoded Gmail address via SMTP
- fcron schedule: runs once per month with catchup on missed runs

### Explicitly Out of MVP
- Web UI or dashboard
- Multi-user support
- Deduplication / memory of prior runs
- Push notifications or SMS
- Ticket purchasing links
- Artist metadata (bio, images)
- Filtering by medium, institution type, or prestige

## Go-to-Market Approach
Personal tool — no distribution needed. First run IS the launch.

## What We'll Do Manually (Pre-Scale)
- Artist list is maintained manually (edit the CSV)
- If Claude returns a malformed response for an artist, re-run manually
- Gmail SMTP credentials stored in a local config file (not automated secrets rotation)

## Success Metrics
| Metric | Target | Timeframe |
|--------|--------|-----------|
| Successful scheduled runs | 12 of 12 months | Year 1 |
| Past exhibitions in digest | 0 | Every run |
| Out-of-region venues in digest | 0 | Every run |
| Manual interventions needed | ≤ 2 | Year 1 |

## Biggest Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Claude returns past exhibitions | M | H | Inject today's date; require agent to filter by date |
| Web search misses exhibitions for mid-tier artists | M | M | Acceptable known gap; user curates list accordingly |
| Gmail SMTP blocked / app password expires | L | H | Document re-auth steps in README |
| fcron not running when Mac next powers on | L | M | Verify daemon is configured at startup |
