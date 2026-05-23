# Mission

## One-Sentence Mission
The tool exists to surface current and upcoming art exhibitions for a personal
curated watchlist, filtered to within reach of NYC, so the owner never misses
a show worth attending.

## Job Story
When I'm planning my cultural calendar, I have no reliable way to know which
artists on my personal watch list are showing within reach of NYC. I currently
miss exhibitions entirely or find out too late. I'd hire a tool that emails me
a monthly digest of every current and upcoming exhibition by my watched artists,
filtered to NY, CT, NJ, and Philadelphia, with enough lead time to actually go.

## Why We're Right to Build This
Built and ran v1 through v3 of this exact tool. Knows where v1 broke (date
blindness, loose geography, no rate-limit strategy). Has the Python/Anthropic
SDK expertise to rebuild it cleanly. The artist list is already curated from
years of personal taste.

## Who We Serve
Joe — NYC-based art follower who attends exhibitions when he learns about them
in time, but has no systematic way to discover what's showing across the region.

## The Problem We Solve
Artsy, MutualArt, and Artnet all offer artist alerts, but none combine:
a personal curated list + hard geographic radius + single consolidated digest
in a format you control. The workaround is sporadic manual checking — which
means missed shows.

## Why Now
Claude's web_search tool makes structured, artist-specific exhibition discovery
reliable enough to automate. V1 proved the end-to-end pipeline works. The
reconception fixes the known failure modes: date blindness and geographic drift.

## What Success Looks Like (Year 1)
- Runs reliably on fcron schedule for 12 consecutive months without manual
  intervention
- Surfaces at least one exhibition the owner attended that would otherwise
  have been missed
- Zero emails reporting past or cancelled exhibitions
