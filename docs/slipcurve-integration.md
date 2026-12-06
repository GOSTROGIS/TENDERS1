# SlipCurve integration — the TENDERS1 mirror funnel

Status: TENDERS1 side built and published 2026-12-06. SlipCurve-side code
changes are PREPARED here as a spec; applying them to GOSTROGIS/SLIPCURVE
was blocked in the coordinator session by an execution-risk flag on the
local SLIPCURVE clone (no clone/checkout/test execution of that repo was
performed). Apply via the normal SlipCurve route and verify locally there.

## Funnel contract (what SlipCurve reads)

- Index: `https://raw.githubusercontent.com/GOSTROGIS/TENDERS1/main/data/index.json`
  (or the GitHub Pages / blob equivalent the funnel reader standardises on):
  `{generated, total, sources:[{id, fetchedAt, count, carried}],
    jobTypeCounts, parts:[{path, bytes, sha256, count}]}`.
- Parts: `data/parts/part-NNN.json` = `{"tenders": [rows]}`, ~3.5 MB each.
- Row shape = the existing tender row shape, PLUS `jobTypes: [...]`,
  `indigenous: bool`, and where the source carries them `unspsc: [...]`,
  `categories: [...]`, `estimatedValue`. All legacy fields unchanged.
- Reader rule (same as the .gz catalogue funnel): try TENDERS1 index first;
  verify each part's sha256; on ANY failure fall back to the legacy
  `modules/tenders/tenders.json`, exactly as before. No regression.
- GIS Tender Map keeps reading the same merged row list (points + province/
  state polygons, nothing saved into projects) — it re-reads on each open,
  so a republished TENDERS1 list changes it with no code change.

## Board changes (modules/tenders + engine/mc-tenders.js)

1. Load published rows from the funnel (above) instead of only the local
   snapshot; keep the live relay overlays (BC Bid store, bids&tenders,
   Bonfire, OpenGov, CanadaBuys relay, SAM button) exactly as they are.
2. Filter bar — add: job type (the 9 taxonomy types + Other), country,
   province/state, source/family, buyer, closing-soon/date-range,
   published date, notice type, method, Indigenous/set-aside only,
   estimated value present, keyword (existing search extends to buyer).
   Filters are presentation-only; the unfiltered list is the default view.
3. Scope-gate removal in the shared readers (the directed expansion):
   - `server/mcserver/tenderfeed.py`: `canadabuys_in_scope`,
     `bcbid_in_scope`, `bidstenders_in_scope` stop gating — parse functions
     return every Open row; keep the functions as *classifiers* feeding
     `pipeline/classify` equivalents, or call the TENDERS1 tagger.
   - `tools/tenders.py` (now superseded by TENDERS1 `pipeline/refresh.py`)
     and `engine/mc-tenders.js`: `sam_in_scope` stops gating the button
     extract — SAM returns everything in the posted window; tagging only.
   - Python/JS parity test (`tools/test_tenders.py`) must be re-pinned to
     the unfiltered fixtures — enumerate the change, do not loosen silently.
4. Tenant adds to `server/mcserver/catalog.py` (verified NOT present):
   - bids&tenders: `yukon` → Yukon (YT) — closes the Yukon zero.
   - (NL Hydro, St. John's, Mount Pearl, Paradise and Halifax are already
     in the live tables — verified 2026-12-06, no add needed.)
5. NBON: the local refresh route (this VM) is the fix candidate for the
   production 0-rows watch item — NBON answers from this network; add an
   NBON fetcher to TENDERS1 `pipeline/` in the next round and drop the
   runner-based fetch.

## What does NOT change

- No sign-in / Connect / codes anywhere on the board.
- BC Bid stays (extraction store + CanadaBuys republication fallback).
- SAM stays button-only in the automatic list; its extract is unfiltered.
- No standing repo rule changes — the scope-gate removal IS the directed
  change and is enumerated above.
