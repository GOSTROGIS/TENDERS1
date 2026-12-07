# SlipCurve integration — the TENDERS1 mirror funnel

Status: **APPLIED 2026-12-06.** Both sides are landed and verified; this
document is now the maintenance contract for the integration. Keep it
current: when either side changes the funnel format, the reader, the
classifier or the taxonomy, update this file in the same commit series
and re-run the compatibility check below.

Applied on GOSTROGIS/SLIPCURVE (each commit pushed and read back from
origin individually; the tender suite re-run green at each head):

- `0c8335d61` — classifier port (server): `server/mcserver/tenderclassify.py`,
  generated from this repo's `taxonomy/taxonomy.json` v1.0.
- `6a050bb74` — ingestion scope gates removed (see below), every relay
  row tagged; bids&tenders family name gains the Government of Yukon.
- `1f17970fa` — Yukon tenant: `catalog.BIDSTENDERS_TENANTS_YT`.
- `7b2040e0b` — funnel reader (engine): `loadTenders1`, `sha256Hex`,
  JS `classify`/`classifyAll`, `samInScope` now tagging-only.
- `249624149` — tender suite re-pinned to unfiltered behaviour
  (259 tests OK): scope assertions inverted with the change enumerated,
  plus ClassifierParity, Tenders1Funnel and YukonTenant test classes.
- `1280ad857` — board filter bar + funnel-first reads on the board and
  the GIS Tender Map, docs/ mirrors byte-identical (260 tests OK).

On this repo: `2638bad` regenerated `pipeline/classify.js`'s TAXONOMY
block from `taxonomy/taxonomy.json` (it had drifted: consulting was
missing "consultation", forestry "bois d'oeuvre"). The block is
generated, never hand-edited.

Filter-streamlining follow-up, 2026-12-07 (Gabriel's directive:
cascading filters, nothing hard-coded), on GOSTROGIS/SLIPCURVE, each
commit pushed and read back from origin, suite 266 tests OK:

- `b08e3c77` — engine: the JS taxonomy mirror regained its labels
  (verbatim from `taxonomy/taxonomy.json`, incl. the `other` entry);
  `jobTypeOptions` / `regionOptions(rows, country)` / `placesOf`
  added on the Source/Province option-model pattern.
- `b21b246b` — board: the Country control cascades into Region and
  Province (see Board §2); the Job type options are built from the
  taxonomy, no longer hard-coded in the page; Force refresh's cache
  bust covers the funnel read (index + parts) as well as the legacy
  snapshot; the zero-results state offers Clear all filters.
- `b81faaa4` — tests: BrowserCascadeFilters pins the cascade and the
  taxonomy-driven options; two wiring re-pins and one expired-fixture
  repair, all enumerated in the commit.

## Compatibility check (run after every republication or format change)

`tests/test_funnel_contract.py` in this repo fails loudly if the two
sides drift apart. It verifies the published index/part format
(shape, bytes, sha256, counts, totals), that every published row
carries `jobTypes` + `indigenous` and that the index's counts are the
rows' counts, that `classify.js`'s TAXONOMY still equals
`taxonomy.json`, that `classify.py`/`classify.js` agree, and — when a
SlipCurve checkout is available (`SLIPCURVE_ENGINE` or the workspace
clone) — that SlipCurve's own `loadTenders1` consumes the published
list whole with matching per-source counts. From the SlipCurve side,
`tools/test_tenders.py`'s Tenders1Funnel class pins the reader against
fixture indexes (good list loads; tampered part, failed fetch and
wrong total all reject so the board falls back).

## Funnel contract (what SlipCurve reads)

- Index: `https://raw.githubusercontent.com/GOSTROGIS/TENDERS1/main/data/index.json`:
  `{generated, total, sources:[{id, fetchedAt, count, carried}],
    jobTypeCounts, parts:[{path, bytes, sha256, count}]}`.
- Parts: `data/parts/part-NNN.json` = `{"tenders": [rows]}`, ~3.5 MB each.
- Row shape = the existing tender row shape, PLUS `jobTypes: [...]`,
  `indigenous: bool`, and where the source carries them `unspsc: [...]`,
  `categories: [...]`, `estimatedValue`. All legacy fields unchanged.
- Reader rule (same as the .gz catalogue funnel): try TENDERS1 index first;
  verify each part's sha256 and count; on ANY failure fall back to the
  legacy `modules/tenders/tenders.json`, exactly as before. No regression.
  The legacy file also donates the envelope (source names, topics,
  link-only portals) the funnel list rides in.
- GIS Tender Map reads the same funnel feed (points + province/state
  polygons from the local `tenders-geo.json`, keyed by row id; nothing
  saved into projects) — it re-reads on each toggle-on, so a republished
  TENDERS1 list changes it with no code change.

## Board (modules/module-tenders.html)

1. Published rows load funnel-first (above); the live relay overlays
   and the Extract SAM.gov button work exactly as before.
2. Filter bar: job type (the taxonomy types, options built from the
   taxonomy itself with per-type row counts — never a hard-coded list
   in the page), country, province/state, source/family, buyer, notice
   type, method, published-since date, closing date range (plus the
   pre-existing closes-within), Indigenous/set-aside-only chip,
   estimated-value-present chip, keyword search (buyer is in the
   search haystack and has its own field). The geographic controls
   cascade (2026-12-07): Country is the parent — Region and Province
   refill from the selected country's rows alone, so Canada offers
   Canadian regions/provinces only and the United States US states
   only (the Province control is disabled under a US selection); with
   no country selected the regions arrive grouped under Canada /
   United States. An incompatible region selection resets to All on
   the switch. Every enumerated option list (source, region,
   province, job type, notice type, method) is derived from the
   loaded rows at runtime; nothing tender-shaped is hard-coded in the
   board. Force refresh re-reads the whole funnel (index + parts)
   no-store behind a cache-buster, not just the legacy snapshot. The
   zero-results state offers Clear all filters. Filters are
   presentation-only; the unfiltered list is the default view, and a
   row is excluded only when the reader actively filters on a field
   it lacks. Missing values show as 'n/a' on the card (estimated
   value always shows, 'n/a' when the notice publishes none). Rows
   arriving untagged (the legacy list) are classified at rebuild, so
   the job-type filter works there too.

## Scope gates — removed, enumerated (Gabriel's directive, 2026-12-06)

Ingestion is UNFILTERED: every open row from every integrated source
is kept and tagged; the former gate functions survive as always-True
classifiers with their former rules recorded in their docstrings.

- `server/mcserver/tenderfeed.py`: `canadabuys_in_scope`,
  `bcbid_in_scope`, `bidstenders_in_scope`, `bonfire_in_scope`,
  `apc_in_scope`, `brandon_in_scope`, `toronto_in_scope`,
  `seao_in_scope` answer True; every `parse_*` return is wrapped in
  the classifier's `tag_row`. `parse_canadabuys` keeps only its
  Open-status check and carries raw `categories` + `unspsc`.
- `tools/tenders.py`: `sam_in_scope` answers True; `parse_sam` tags.
- `engine/mc-tenders.js`: `samInScope` answers True; `parseSam` tags
  via the JS classifier.
- The Python/JS parity suite (`tools/test_tenders.py`) is pinned to
  the unfiltered fixtures — the change is enumerated there and in the
  commit messages, not loosened silently.

## Tenants

- bids&tenders: `yukon` → Government of Yukon (YT) — added; the
  territories are no longer a zero-provider region.
- (NL Hydro, St. John's, Mount Pearl, Paradise and Halifax were
  already in the live tables — verified 2026-12-06, no add needed.)

## Still queued (not part of this integration)

- NBON local fetcher in this repo's `pipeline/` (the production
  0-rows watch item; NBON answers from this network).
- NS/PEI browser lane; the USA build queue (state portals, Public
  Purchase, QuestCDN, BidNet, Ion Wave, big cities, tribal, forestry).
- Nunavut Tenders: link-only (robots.txt `Disallow: /`) — a terms
  decision for Gabriel. DemandStar / PlanetBids / MERX / SAP Ariba
  document layers remain Gabriel-decision gated.

## What does NOT change

- No sign-in / Connect / codes anywhere on the board.
- BC Bid stays (extraction store + CanadaBuys republication fallback).
- SAM stays button-only in the automatic list; its extract is unfiltered.
- No standing repo rule changes — the scope-gate removal IS the directed
  change and is enumerated above.
