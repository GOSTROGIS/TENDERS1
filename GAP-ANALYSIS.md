# Tenders Gap Analysis — Canada & USA, expanded scope
**Date:** 2026-12-06 · **For:** Gabriel Ostrowidzki, Landbraid Consulting / SlipCurve
**Method:** verified against live state, not memory: SLIPCURVE main read via the GitHub API
(head 2026-12-05T23:42Z; published snapshot blob read and counted in full), tenant tables
parsed from live `server/mcserver/catalog.py`, plus two fresh censuses run today
(`registry/census-canada-new.md`, `registry/census-usa-new.md`). A local SLIPCURVE clone
was flagged by an execution-risk check and was NOT used; no SLIPCURVE code was executed.

## 0. The scope change (Gabriel, 2026-12-06)

Ingestion is now **UNFILTERED** — absolutely everything from every integrated source.
The old gates were the single largest gap in the whole programme:

| Reader | Old gate | Rows kept (2026-12-04 snapshot) |
|---|---|---|
| CanadaBuys | category CNST or UNSPSC segment 72 only | 180 of **976** open (18%) |
| SAM.gov | NAICS 23/5413, PSC Y/Z only | button-only (unchanged ruling) |
| BC Bid | construction + eng/arch consulting titles | subset of browse |
| bids&tenders / Bonfire / OpenGov | construction + eng/arch keywords | subset per tenant |

Filters are now **classification + UI only**: job-type tags (Construction, Consulting,
Forestry, Marketing, Web Development, GIS/Data, Construction Management, Subcontractor
Trades, Business Management, Other) plus country, province/state, source, buyer, dates,
notice type, method, set-aside/Indigenous, value, keyword. See `taxonomy/taxonomy.json`.

## 1. Verified baseline (what we HAVE)

Published snapshot (frozen 2026-12-04T18:18:49Z, Actions down): **2,059 rows** —
canadabuys 180, seao 649, apc 321, bidstenders 231, opengov 404, bcbid 117 (carried),
bonfire 89, sasktenders 48, toronto 15, surrey 3, coquitlam 1, otp 1; brandon failed 0,
nbon failed 0, sam skipped 0 (button-only by ruling).
Live relay registry (counted from catalog.py): **985 sources** — bids&tenders 182 tenants
(BC 17, AB 27, SK 4, ON 125, NL 4, NB 4, NS 1), Bonfire 306 (BC 13, AB 20, SK 5, MB 3,
ON 33, NB 2, NS 3, PE 2, US 225), OpenGov 485 (US + HI/ME; **confirmed live** — the Dec 2
staged push landed), 11 single portals, SAM button-only.
Corrections to earlier reporting: Atlantic tenants (NL Hydro, St. John's, Mount Pearl,
Paradise, Halifax, Moncton, Saint John, Dieppe, Miramichi, NB Power, UNB, SMU, StFX, UPEI,
Health PEI) ARE in the live tables; the Dec 4 "Atlantic live" claim holds at tenant level.
What Atlantic lacked was provincial portals (below). **Yukon is NOT in any live table** —
the territories were a true zero at provincial/territorial level.

**First TENDERS1 list (2026-12-06, this repo `data/`): 2,756 rows** — CanadaBuys 976
fresh unfiltered, BMMB 10 (new), 1,770 carried relay rows still open (109 Dec-4 rows had
closed and dropped under the still-open rule). Job-type distribution: other 1,167,
construction 1,016, consulting 394, subcontractor-trades 326, gis-data 215,
business-management 184, web-development 172, construction-management 133, marketing 58,
forestry 41 (rows carry multiple tags; counts are tag assignments).

## 2. Canada — have-not / gated / blocked

| Jurisdiction | State after 2026-12-06 |
|---|---|
| Federal | CanadaBuys FULL open list integrated unfiltered (976). SAM is US. PSIB text flag built into the tagger. |
| BC | BC Bid + 17 bids&tenders + 13 Bonfire + Surrey + Coquitlam live. BCTS Sales Schedule PDFs registered (enrichment queued); BCTS notices already flow via BC Bid. |
| AB | APC live. Alberta commercial timber permits: public, seasonal — source reports no current sealed tenders in December. |
| SK | SaskTenders + tenants live (page-1-only read on SaskTenders remains a known undercount from Dec 1, owner decision still open). |
| MB | **Provincial = MERX only — the largest remaining provincial gap, excluded-by-decision.** Brandon + 3 Bonfire tenants live. MERX free Basic tier reportedly covers the MB Gov tenant — Gabriel's call, not built. |
| ON | OTP, Toronto, 125 bids&tenders, 33 Bonfire live. OPG/Hydro One (Ariba) and Ottawa/Metrolinx (MERX) excluded-by-decision; notice layer partly visible via CanadaBuys. Crown timber: no public auction portal exists. |
| QC | SEAO live (649). **BMMB timber auctions INTEGRATED** (separate channel SEAO never carried). |
| NB | NBON live-wired but **0 rows in production** (runner fetch fails; answers from this VM — local-route fetcher is the queued fix). 4 bids&tenders + 2 Bonfire tenants live. Crown timber: no portal (FMAs). |
| NS | **Provincial portal is PUBLIC** (procurement-portal.novascotia.ca) but JS-rendered — server fetch returns the shell. Browser-lane / XHR discovery queued. Tenants live (Halifax, SMU, StFX, Interuniversity). |
| PE | **Public list exists** but the tenders app is JS + bot-checked on server fetch (verified today: Radware shell). Browser-lane queued. Province states provincial tenders are also on CanadaBuys (already in list). PEI Public Land Forest Tenders ride the same page. |
| NL | No provincial portal of its own — open calls are on MERX (excluded-by-decision, confirmed with the precise reason). Other public bodies already live via bids&tenders; Corner Brook runs a public own-site table (registered, queued). |
| YT | **Yukon is a bids&tenders tenant (yukon.bidsandtenders.ca, public previews) and is NOT in the live tables** — one-tenant add prepared in `docs/slipcurve-integration.md`. |
| NT | GNWT portal is **login-gated** (PeopleSoft, verified). Mitigation already live: GNWT notices syndicate to CanadaBuys. Gwich'in.biz public mirror registered. |
| NU | **Nunavut Tenders is public** (~27 rows) BUT its robots.txt is `Disallow: /` for all agents — registered as link-only, **not scraped**; integration gated on a permission/terms decision. QIA RFPs public (registered). |
| Indigenous buyers | No pan-Canadian portal exists. Already reachable: Onion Lake Cree Nation (APC), FNHA + Westbank First Nation (Bonfire), Naut'sa mawt (CanadaBuys). The three-trigger Indigenous flag is built (tagger). IBD registration remains Gabriel-side (needed to *bid* PSIB set-asides, not to list them). |

## 3. USA — have-not / gated / blocked

Live today: SAM button-only + Bonfire 225 tenants + OpenGov 485 tenants (US rows in the
snapshot: 414). Everything below is censused 2026-12-06 (`registry/census-usa-new.md`),
publicly readable at list level unless stated, **none built yet** — they are the build queue:

- **State portals (all 10 priority portals public):** VA eVA (~500 open), GA GPR (~496,
  locals mandated), TX ESBD (~327, CSV export), NC eVP (253 portal-counted), OregonBuys,
  SCBO, MA COMMBUYS (UNSPSC, very high volume), CTsource (UNSPSC v17), DC OCP (NIGP + CBE
  flags), eMMA MD (public; possible automated browser check → browser lane).
- **Public Purchase:** region directory still fully public (UT = 96 agencies incl. Ute
  Indian Tribe) BUT per-agency list visibility now varies (WY State Construction page is
  login-gated, verified) — probe tenant-by-tenant at build time.
- **QuestCDN upgraded:** per-owner public project tables are anonymously readable
  (documents paid — listings only). CivCast: headlines public, documents need free
  registration → gated-lite, no registration without Gabriel.
- **BidNet Direct:** public lists, but some solicitation numbers are masked and
  exclusive-vs-aggregated is indistinguishable → build last among families, dedupe on
  buyer+title+closing date, home portal canonical.
- **Big cities:** NYC City Record/PASSPort public (~111/day), LA RAMP public (~206 open,
  likely Socrata feed via LA open data), Chicago public table, Houston moved to **Beacon
  Bid** (Feb 2025, new small family), Austin AFO public, SF City Partner public,
  Philadelphia PHLContracts (59) + Contracts Hub (106, NIGP), Miami-Dade public,
  Atlanta public (heavy GPR overlap — dedupe), Boston covered by COMMBUYS,
  **Seattle is an OpenGov tenant — already covered, no build.**
- **Tribal:** Cherokee Nation re-verified public (TERO flag). **Navajo Nation (nnooc.org)
  is a new find** — public RFP list, dozens open. Choctaw/Chickasaw/Salt River/Gila River
  unverified — mini-census queued.
- **Forestry (all fully public):** USFS per-forest timber-sale tables (~155 forests),
  WA DNR (richest tables), MN DNR (Intermediate auctions = small-business set-aside),
  OR ODF prospectus app.
- **GATED — not built, Gabriel's decision:** DemandStar/Euna OpenBids ($5/doc outside
  subscription), PlanetBids (per-agency registration, no master account).
- The ~90,000-local-government long tail (own sites/newspapers) remains unreachable by
  any public read — a census finding, not a buildable gap.

## 4. Cross-cutting

- **Freshness:** the snapshot froze 2026-12-04 because Actions is down. TENDERS1's local
  refresh (`pipeline/refresh.py`, this VM) replaces the runner job for server-readable
  sources; relay/browser sources still need the SlipCurve backend or a browser lane.
- **NBON 0-rows** and the NS/PEI portals share one root cause — runner/server fetching —
  and one fix family: local + browser lanes. Queued in that order.
- **Excluded-by-decision (unchanged, not silently dropped or added):** MERX (MB Gov, NL
  Gov, Ottawa, Metrolinx), SAP Ariba document layers (OPG, Hydro One, TransLink docs) —
  their public notice layers are already captured via CanadaBuys where they exist.
- **SlipCurve-side application** (funnel reader, filter bar, gate removal in the shared
  readers, Yukon tenant) is specified in `docs/slipcurve-integration.md` and awaits
  application through the normal SlipCurve route — blocked in this session only by the
  execution-risk flag on the local clone, not by any product decision.
