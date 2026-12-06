# TENDERS1 — Landbraid / SlipCurve Tenders Programme

The home of ALL SlipCurve tender work, migrated out of the SLIPCURVE repo on
2026-12-06 (Gabriel's direction): source registry, scope taxonomy, local
extraction pipeline, and the generated published tender list that SlipCurve's
Tenders board and GIS Tender Map read through a mirror funnel — the same
pattern as CONSULTING* → slipcurve-samples → SlipCurve GIS and
SUPPLIERS1 → SlipCurve Estimating.

## The one rule that changed everything (2026-12-06)

**Ingestion is UNFILTERED.** Gabriel: "Bring in absolutely everything. We
don't want to miss out on any potential opportunities." Every open tender
from every integrated source is published, whatever its category, NAICS,
PSC, UNSPSC or keywords — goods, janitorial, software, everything. The old
in-scope gates (CanadaBuys CNST/UNSPSC-72 only, SAM NAICS 23/5413 + PSC Y/Z
only, portal keyword scopes) are removed at ingest.

**Filters are classification + board UI only.** Every row is tagged with
every job type it matches (`taxonomy/taxonomy.json`): Construction,
Consulting, Forestry, Marketing, Web Development, GIS/Data, Construction
Management, Subcontractor Trades, Business Management — or `other`. Rows
also keep the source's raw category/commodity/NAICS/PSC/UNSPSC fields, plus
an `indigenous` flag (PSIB/set-aside text, Indigenous buyer, on-reserve
location). The board filters on: job type, country, province/state,
source/family, buyer, closing date, published date, notice type, method,
set-aside/Indigenous, estimated value (where published, else `n/a`), and
keyword search. A row is hidden only when the user actively filters on a
field it lacks.

## Layout

- `registry/sources.json` — every portal/family/tenant: country,
  province/state, URL, access method, status (live / integrated /
  censused-not-built / gated+evidence / excluded-by-decision). Seeded from
  SLIPCURVE main's relay catalogue (985 live entries, counted) + the
  2026-12-06 new-source census (44 entries). Full census reports:
  `registry/census-canada-new.md`, `registry/census-usa-new.md`.
- `taxonomy/taxonomy.json` — the tagging taxonomy and the board filter list.
- `pipeline/` — the local refresh (no GitHub Actions; Actions is down):
  - `canadabuys.py` — CanadaBuys open file, ALL Open rows, raw codes kept.
  - `bmmb.py` — Québec BMMB timber auctions (new 2026-12-06).
  - `classify.py` / `classify.js` — the tagger (Python/JS parity, tested).
  - `build_list.py` — dedupe, still-open rule, sharded parts + light index.
  - `refresh.py` — fetch server-readable sources fresh; carry relay/browser
    sources forward from the last verified snapshot (marked `carried`).
    SAM.gov stays button-only (Gabriel's ruling) — never in this list.
- `data/index.json` + `data/parts/part-NNN.json` — the GENERATED published
  list. This is the only place extracted tender rows live; no tender row is
  ever hard-coded in code.
- `GAP-ANALYSIS.md` — have / have-not / gated / blocked, per jurisdiction.
- `docs/slipcurve-integration.md` — the funnel contract for SlipCurve.

## Publishing protocol

Local git as GOSTROGIS, small frequent verified batches, read back from
origin before marking done. Counts are checked against each source's own
open total where the source reports one. Unknown values are `n/a`, never
guessed. No sign-ins, no passwords, no Connect on the board — any browser
opens it, just refresh.
