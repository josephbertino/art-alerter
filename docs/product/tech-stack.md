# Tech Stack

## Decision Principles
Boring by default. Use what's already working in the ecosystem.
Optimize for a single maintainer who runs this monthly on a Mac laptop.
No new accounts, no new services, no cloud dependencies.

## Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Language | Python 3 | Already used in v1; Anthropic SDK is first-class Python |
| AI / Search | Anthropic Claude API (claude-sonnet-4-6) with web_search tool | Proven in v1; web_search handles structured exhibition discovery |
| Email delivery | Gmail SMTP via smtplib | No extra service; works with a Gmail app password |
| Scheduling | fcron | Catchup behavior for missed runs on a laptop; already familiar |
| Config | config.json (gitignored) + config.json.example | Simple, no secrets manager needed for a personal tool |
| Artist list | artists.txt (one name per line) | Human-editable, no database needed |
| Logging | Python logging module → art_alerter.log | Sufficient for a single-user tool |
| Dependencies | anthropic SDK only (+ stdlib) | Minimal surface area |

## Alternatives Rejected

| Alternative | Why Rejected |
|-------------|-------------|
| GitHub Actions (cloud cron) | Adds cloud dependency; fcron already handles missed runs |
| SQLite for artist/exhibition storage | No deduplication needed; stateless design is simpler |
| SendGrid / Mailgun | Extra account and API key for something Gmail SMTP handles fine |
| claude-opus-4-7 | Higher cost per run; Sonnet is accurate enough for this task |
| GPT-4 / other LLMs | Anthropic web_search tool is already proven for this use case |
