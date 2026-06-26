# accom-research

Tools for finding the best accommodation for a trip across Airbnb, Google
Hotels, Booking.com, Expedia/Hotels.com, and aparthotel chains.

## Why

Search widgets on these sites routinely revert to the wrong dates or guest
count once you start clicking around, and comparing a per-night hotel price
against an Airbnb total is the easiest way to misjudge a deal. This repo
fixes the first problem with a script and the second (plus the rest of the
research/ranking) with a Claude Code skill.

## 1. Generate correct search links

```
python3 scripts/search_links.py "Berlin, Germany" 2026-09-02 2026-09-06 --adults 1
```

Prints ready-to-open links for Airbnb (entire homes and private rooms as
separate searches), Google Hotels, Booking.com, Expedia, Hotels.com, and the
main aparthotel chains — all pre-filled with the right dates and guest
count. `--format text` or `--format json` are also available.

## 2. Run the full research + ranking

Inside Claude Code, run:

```
/find-accommodation Berlin 2026-09-02 2026-09-06 1 adult, budget £350
```

This walks the full methodology in
`.claude/skills/find-accommodation/SKILL.md`: builds links via the script
above, searches each source (Airbnb rooms + entire homes separately, Google
Hotels, Booking, Expedia), verifies the finalists (real location, kitchen,
bathroom-sharing, cancellation policy, recent reviews), and produces a
verdict, an area-by-area comparison matrix, and a podium of top picks. It
never books anything — it only surfaces links with dates pre-loaded.

## 3. Past trips

Completed write-ups land in [`research-log/`](research-log/), one file per
trip, e.g. [`berlin-2026-09-02-to-2026-09-06.md`](research-log/berlin-2026-09-02-to-2026-09-06.md).

## Known limitation

Airbnb, Booking.com, and Google Hotels don't have a public search API and
are JS-rendered, so the skill leans on live web search/fetch (and the
researcher's own judgment) rather than a guaranteed-fresh automated feed.
Expedia has a structured tool available in some Claude sessions
(`mcp__Expedia__search_hotels`) and is used when present.
