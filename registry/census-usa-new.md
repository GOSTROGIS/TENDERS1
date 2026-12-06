# USA Tender Source Census — NEW Sources (SlipCurve Tenders Expansion)

**Date:** 2026-12-06 · **Baseline:** Dec 2 census at `~/workspace/usa-tenders-work/research/census.md` (read first; this file only covers sources NOT already live on SlipCurve and deepens its "NOT BUILT" candidates).
**Already live/known — excluded:** SAM.gov federal (button-only), Bonfire US tenants (~225), OpenGov tenants (~485).
**Scope (updated directive, Gabriel 2026-12-06 13:43 MST):** ingestion is **UNFILTERED** — every publicly readable open-tender source is in scope regardless of what it sells. Category/code systems are recorded for the tagging layer only, never as an inclusion gate. Unmatched rows publish as Other/Unclassified. Ranking = public readability × volume.
**Method:** `browser.search` / `browser.open` text fetches only (no live browser). URLs are copied verbatim from tool results. Verdict key: `PUBLIC LIST` = open list readable with no account · `MIXED` = list/headlines public, documents or detail behind free registration · `GATED` = list itself behind registration/payment.

---

## 1. Public Purchase (The Public Group) — platform family

- **Jurisdiction:** national; strongest Mountain West, HI, WA, FL. Carries the **State of Wyoming** (incl. WYDOT and WY State Construction Dept) and the **Ute Indian Tribe** (UT region).
- **URL (agency directory JSON, re-verified live 2026-12-06):** `https://www.publicpurchase.com/gems/global/home/getAgenciesByRegion?region=UT` — returned the full Utah agency list (96 agencies, incl. "State of Utah" and "Ute Indian Tribe" at index 88). One GET per state = exact tenant census.
- **URL (per-agency public home, verbatim from a WY legal notice):** `https://www.publicpurchase.com/gems/wyoconstruction,wy/buyer/public/home`
- **⚠ ACCESS CHANGE vs Dec 2 census:** the Dec 2 census verified anonymous open-bid lists on agency home pages. A direct fetch of the Wyoming State Construction Dept home page on 2026-12-06 rendered the bid table with the row **"Please log in to view the open bids for this agency"** — i.e. at least some agencies' lists are now login-walled, or list visibility is agency-configurable and this tenant has it off. Third-party guides (Nov–Dec 2026) still describe the WY GSD public bid list as browsable without signing in, with sign-in needed only for full posting/documents. **Verdict: MIXED / per-agency variable — the directory endpoint is fully public; list visibility must be probed per agency at build time.** This is the single most important re-verification flag in this census.
- **Feed type:** JSON (region directory). Per-agency lists are HTML; no public API/RSS found.
- **Codes carried:** NIGP-style class codes appear on solicitations (WY notices cite class codes e.g. 550-78, 745-08, 934-64, 910-42, 914-68); platform supports NIGP / UNSPSC / NAICS / SIC (agency-configured). Codes rarely on the public list surface.
- **Volume:** UT = 96 agencies verified; national total n/a (enumerable exactly via the region endpoint, 50 states + territories).
- **Job types (tagging only):** all — general government purchasing.

## 2. State portals (priority set)

### 2.1 Virginia eVA — VA
- **URL:** `https://eva.virginia.gov` (public board = Virginia Business Opportunities / VBO)
- **Access: PUBLIC LIST.** Anyone can search open bids without an account (VBO public search; filters: status, keyword, agency/buyer, category/NIGP, solicitation type, closing date). Account needed to download some documents/respond.
- **Feed type:** HTML search; eVA also publishes procurement data as open data (purchase-order data, not bids). No public bids API/RSS found.
- **Codes:** NIGP (filterable on the public search).
- **Volume:** ~497–511 open business opportunities (two independent aggregator reads, Dec 4–6 2026). Broadest local opt-in of any state portal: state agencies, higher-ed, and many cities/counties/school districts post here.
- **Job types:** all.

### 2.2 Georgia Procurement Registry (GPR) — GA
- **URL (live event pages, verified Dec 2026):** `https://pur.doas.ga.gov/gpr/eventDetails?eSourceNumber=PE-55632-NONST-2027-000000015&sourceSystemType=gpr20` (portal root per Dec 2 census: `ssl.doas.state.ga.us/gpr` — note the live event host is now pur.doas.ga.gov)
- **Access: PUBLIC LIST.** Free public bid board; search by keyword, government type, entity, category; event detail pages fully public, including buyer contact, full description, and **NIGP code table per event** (verified on live pages: e.g. 91336, 91438, 91240). Registration (now via GA@WORK Marketplace, replaced Team Georgia Marketplace in 2026) only to respond.
- **Feed type:** HTML; no API/RSS found. Aggregators read it daily, so the public read is crawl-stable.
- **Codes:** NIGP (on every event page) + GPR category types (e.g. "Construction / Public Works").
- **Volume:** ~496 open solicitations (aggregator read, Dec 2026). GA law requires counties/cities/school boards to advertise goods/services ≥ $100k here — real local coverage, not just state agencies.
- **Job types:** all.

### 2.3 Texas ESBD (Electronic State Business Daily) — TX
- **URL:** `https://www.txsmartbuy.gov/esbd`
- **Access: PUBLIC LIST.** Free, no login to search; filters by agency, NIGP class/item code, keyword, solicitation ID, status, date range; **results export to CSV** (up to 20,000 rows) — the closest thing to a feed among state portals. Bulletin board only; responses go per-solicitation instructions.
- **Feed type:** HTML search + CSV export. No API/RSS.
- **Codes:** NIGP class/item (5-digit class).
- **Volume:** ~327 open solicitations (aggregator read, Dec 2026); all state procurements > $25k must post; agency filter includes some cities, counties, school districts, COGs that opt in. Most TX locals still post on their own portals/families.
- **Job types:** all.

### 2.4 OregonBuys — OR (Periscope BuySpeed Online)
- **URL (open-bids view, verbatim from a current provider doc):** `https://oregonbuys.gov/bso/view/search/external/advancedSearchBid.xhtml?openBids=true`
- **Access: PUBLIC LIST (summary) / MIXED for documents.** Browse anonymously: homepage → Supplier Activities → Open Bids gives a sortable list; advanced search public. Full solicitation download/bidding requires free supplier registration. Detail pages (bidDetail.sda) are public and carry header fields, attachments with stateless download URLs, and **line items with NIGP codes**.
- **Feed type:** HTML (JSF, 25-row pagination). No official API; third-party wrappers exist (Firecrawl Alexandria lists an OregonBuys provider built on the public pages — evidence the public read is machine-consumable).
- **Codes:** NIGP (at line-item level on detail pages).
- **Volume:** ~181 open bids in the sampled public view (provider doc snapshot); state agencies + opting-in local governments/political subdivisions (e.g. Medford School District, Clackamas County directs bidders here).
- **Job types:** all. Note: ODOT highway/bridge construction is NOT here — it runs on ODOT's separate eBids system (see §5).

### 2.5 North Carolina eVP (electronic Vendor Portal) — NC
- **URL:** `https://evp.nc.gov/solicitations/?status=0`
- **Access: PUBLIC LIST.** The solicitations table is publicly readable with no login (verified via current crawl: "253 records found" in the default Open view, rows carry solicitation #, title, full description, opening date/time, posted date, status, department). Covers state agencies, UNC system, community colleges, counties and municipalities (Guilford County, City of Raleigh seen in the live list).
- **Feed type:** HTML table; no API/RSS found. (Solicitation documents route onward to NC eProcurement/Ariba Discovery public postings.)
- **Codes:** n/a on the public table (no code column seen); departments/categories by buyer name.
- **Volume:** 253 open records (portal's own count at crawl time, early Dec 2026).
- **Job types:** all.

### 2.6 South Carolina SCBO — SC
- **URL:** `https://scbo.sc.gov/online-edition?c=9-2026-10-09` (online-edition pattern; category/date editions)
- **Access: PUBLIC LIST.** Fully public to view, no registration (multiple current sources confirm; live edition pages carry full ad text: project name, agency/owner, publish date, project #, cost range, due date/time, location, coordinator, full description, document source). Registration only for email notifications.
- **Feed type:** HTML online editions (by category/month); no API/RSS found.
- **Codes:** SCBO's own category taxonomy (ads are filed by category); commodity codes on registration side. Ads include state agencies AND local/political subdivisions (towns, counties, school districts seen live).
- **Volume:** ~260+ tenders/month (secondary claim); SC is credited with 545 open bids across sources in a Dec 2026 aggregator census, SCBO the primary official source.
- **Job types:** all (construction-heavy in practice).

### 2.7 Massachusetts COMMBUYS — MA (Periscope/Unison, now Proactis)
- **URL:** `https://www.commbuys.com/bso/`
- **Access: PUBLIC LIST.** Open bids browsable free without logging in (mass.gov directs the public to the COMMBUYS public search: Contract & Bid search → Advanced Search → Bids). Free vendor account only for notifications/electronic response. Covers executive departments, higher-ed, and many municipalities.
- **Feed type:** HTML (JSF/PrimeFaces); **no public API** (a public open-source CLI exists that drives the public JSF interface — proof the public read is automatable). No RSS.
- **Codes:** UNSPSC (FY2019 version referenced by mass.gov); bids also searchable by NIGP keyword.
- **Volume:** high — Dec 2 census noted an aggregator snapshot of ~68k open records including blanket-contract lines (treat with care; includes contract/blanket lines, not only fresh solicitations).
- **Job types:** all. Side note: MA public-building notices also run in the Central Register (weekly; individual notices searchable free online, full delivery paid) and DCAMM/MassDOT run their own construction channels.

### 2.8 Connecticut CTsource Bid Board — CT
- **URL:** portal root per Dec 2 census `portal.ct.gov/das/ctsource`; official Bid Board User Guide (updated April 24, 2026): `https://portal.ct.gov/das/-/media/das/ctsource/documents/ctsource-bid-board-guide.pdf?rev=6b508b1e02504673bb34214f0dea3a78`
- **Access: PUBLIC LIST.** The Bid Board "provides public access" to DAS, all other CT state agencies, **municipalities, and political subdivisions** (DAS's own guide). No registration to view/search; registration only to respond/receive notifications. Filters: organization, status, bid type, commodities, free-text.
- **Feed type:** HTML board; no API/RSS found.
- **Codes:** UNSPSC v17 (commodity filter).
- **Volume:** n/a (no count published in sources read; CT has 169 municipalities, participation partial — big cities like Hartford run PlanetBids, Bridgeport runs OpenGov).
- **Job types:** all. CTDOT construction advertisements are also distributed through CTsource.

### 2.9 Maryland eMMA (eMaryland Marketplace Advantage) — MD
- **URL:** `emma.maryland.gov` (per Dec 2 census; public board reachable from it — no deeper verbatim URL returned by this pass's searches)
- **Access: PUBLIC LIST (view) / MIXED (documents).** The public solicitations board is browseable without a login and individual postings (BPM-numbered) view publicly in a browser; downloading full bid packages and responding requires a free registered account. Note: multiple Dec 2026 guides report eMMA presents an **automated browser check** that a normal browser clears — flag for the build (a plain fetcher may be challenged; may need the live-browser lane).
- **Feed type:** HTML; no API/RSS found.
- **Codes:** UNSPSC (per Dec 2 census); solicitations carry category labels (e.g. "bridge construction and repair service").
- **Volume:** n/a. Local/public bodies may post (counties and a county library system seen live: Washington, Worcester, Harford, Prince George's).
- **Job types:** all.

### 2.10 District of Columbia — OCP Contracts & Procurement Transparency Portal — DC
- **URL:** `https://contracts.ocp.dc.gov/solicitations/details?id=Doc855157` (detail pattern; portal landing: `https://ocp.dc.gov/page/ocp-contracts-and-procurement-transparency-portal`)
- **Access: PUBLIC LIST.** The transparency portal is a public clearinghouse: Solicitations module lists current open + archived solicitations for DC agencies with sort/filter, full synopsis text, open/closed dates, contracting officer, market type (Open / Set Aside — CBE), and **NIGP codes in 7-digit extended form** (e.g. 9136600 Construction Services, Heavy; 9687200 Public Works). Responding routes to Ariba/eSourcing (PASS).
- **Feed type:** HTML; DC open-data may mirror it — not verified this pass. No RSS confirmed.
- **Codes:** NIGP (extended 7-digit).
- **Volume:** n/a (portal covers the ~78 agencies OCP buys for; independent agencies — DC Water, WMATA, UDC, DCPS — run their own and are NOT here).
- **Job types:** all.

## 3. BidNet Direct — aggregator/state purchasing groups

- **URL (group page pattern, verified):** `https://www.bidnetdirect.com/sandag/solicitations/open-bids?selectedContent=BUYER` · public abstract pattern: `https://www.bidnetdirect.com/public/supplier/solicitations/statewide/443928791105/abstract`
- **Access: PUBLIC LIST (partial).** State/group open-bid lists and per-bid public abstracts are readable without login: title, location, publication date/time, closing date/time, issuing organization, description. **But solicitation number and issuing-org fields are sometimes masked as "Locked — Registered members only"** on abstracts, and documents/addenda sit behind registration (free tier = home group only; paid tiers for statewide/federal).
- **Feed type:** HTML; no public API/RSS.
- **Codes:** NIGP used inside accounts for matching; NOT shown on public rows → tagging from title/description only.
- **Volume:** 41 state purchasing groups (vendor claim, Dec 2 census); ~1,000 agencies publish exclusively + thousands aggregated (vendor claims).
- **⚠ Dedup problem (confirmed shape):** BidNet mixes (a) exclusive member-agency postings and (b) rows aggregated from agencies' own public postings, with nothing on the public list distinguishing them. The same solicitation can therefore appear on BidNet AND on its home portal (state portal, Bonfire/OpenGov tenant, city site). **Integration rule: ingest BidNet LAST among overlapping sources, dedupe on (buyer-normalized + title + closing date), and prefer the home-portal row as canonical (it carries codes/times BidNet's public list lacks).** Also note some buyers appear ONLY as BidNet group pages (e.g. SANDAG's opportunity list lives here).
- **Job types:** all.

## 4. Ion Wave Technologies — platform family

- **URL (public detail pattern, verified live):** `https://lebanonmissouri.ionwave.net/PublicDetail.aspx?bidID=617&SourceType=2` · tenant pattern `https://<agency>.ionwave.net`
- **Access: PUBLIC DETAIL pages; list visibility varies by tenant.** PublicDetail.aspx pages are anonymously readable and carry bid #, title, type, issue date, question deadline and **response deadline with timezone** (verified: City of Lebanon MO ITB, response deadline "12/1/2026 02:00 PM (CT)"). Some tenants state registration is "not required to view bid items" (Little Rock Water Reclamation Authority on the shared AR Bid portal `arkansas.ionwave.net`); others require registration to download documents/submit. Detail pages are indexable/crawlable once surfaced.
- **Feed type:** HTML (ASP.NET); no API/RSS. Aggregators do index the public detail pages (seen in this pass).
- **Codes:** none on public pages → tagging from title/description.
- **Volume:** n/a; several hundred tenants estimated (Dec 2 census). Skew: school districts, small/mid cities, education service centers; heavy TX, OK, KS, MO, IN, AR, Midwest/South. Note shared multi-agency portals exist (AR Bid covers Central Arkansas Water + LRWRA + Pulaski County under one subdomain).
- **Job types:** all.

## 5. Construction lettings: DOT / Bid Express, QuestCDN, CivCast

### 5.1 State DOT lettings + Bid Express / Bidx (Infotech)
- **Access: PUBLIC via DOT letting pages; the Bidx platform itself is account/fee-based.** The buildable public read is per-DOT letting notices (project #, county, work description, letting date) — unchanged from Dec 2 census; NJDOT's split still applies (Bidx = construction lettings, Bid Express = professional services). ODOT (Oregon) highway work runs on its own eBids, not OregonBuys. No per-DOT re-verification was done in this pass beyond Oregon; treat the Dec 2 verdict as standing. Volume: dozens of state DOTs; large-dollar, construction-only universe. Codes: none (project/work-type text).

### 5.2 QuestCDN — UPGRADE vs Dec 2 census
- **URL (public owner project lists, verified live Dec 2026):** `https://qcpi.questcdn.com/cdn/posting/?group=5650361&provider=5650361` (City of Fort Wayne IN) · detail pattern `https://qcpi.questcdn.com/cdn/posting/10445177/?group=83&provider=1960875`
- **Access: PUBLIC LIST at the owner level.** Per-owner/per-provider project tables on qcpi.questcdn.com are anonymously readable: post date, **Quest project #**, **category code** (Quest's own category taxonomy, e.g. "Sewer and Water Construction", "Stormwater Improvements"), bid/request name, **closing date/time with timezone**, city/county/state, owner, solicitor, posting type (Construction Project / Goods and Services / RFQ). Detail pages are public too (full description, category codes, owner/solicitor contacts, document terms). What costs money is documents: free Regular membership to view, per-project download fees (~$22–50) and vBid submission fees (~$42). Listing-level ingestion needs neither.
- **Feed type:** HTML tables per owner group/provider ID; no public API/RSS. Owner enumeration = the work (group/provider IDs are numeric and discoverable from owner/agency pages and project references).
- **Codes:** Quest category codes (own taxonomy, multi-code per project).
- **Volume:** national plan-room; per-owner lists are small (Fort Wayne: 15 current) but the owner count is large (cities, state public-works divisions — Nevada SPWD verified — utilities, A/E-posted owners).
- **Job types:** construction-dominant but NOT construction-only (goods/services and RFQ postings appear in the same tables — under unfiltered ingestion, take all rows).

### 5.3 CivCast USA
- **URL:** `https://www.civcastusa.com/bids` (cited verbatim in a live City of San Antonio solicitation)
- **Access: MIXED.** Project documents "may be viewed and downloaded free of charge" but **bidders must register (free) on the website to view/download**; submission is through CivCast, no charge. Owner notices and aggregators expose title/owner/dates publicly, so headline-level rows are obtainable without an account, but the platform's own list sits behind free registration → treat like QuestCDN's document wall, one notch more gated: public-read = notice mirrors + aggregator-visible headlines; full list needs the free account (a Gabriel decision, same class as DemandStar/PlanetBids but free).
- **Feed type:** HTML; no API/RSS found.
- **Codes:** none.
- **Volume:** TX municipal public works + utility districts (MUDs) are the density (Harris/Montgomery County MUDs, San Antonio PWD construction); n/a count.
- **Job types:** construction (public works) effectively only.

## 6. Big-city own portals

### 6.1 New York City — City Record Online (CROL) + PASSPort public portal — NY
- **URL:** `https://a856-cityrecord.nyc.gov/RequestDetail/20261027026` (notice detail pattern) · PASSPort public browse (verbatim from notices): `https://passport.cityofnewyork.us/page.aspx/en/rfp/request_browse_public`
- **Access: PUBLIC LIST (two surfaces).** CROL publishes every procurement notice publicly: PIN/EPIN, title, agency, category (NYC's own taxonomy, e.g. "Construction/Construction Services", "Services (other than human services)"), selection method, publication date, due date/time, full description, contact. PASSPort also has a **public portal** (browse/search RFx by EPIN keyword without an account); documents download and response need an NYC ID/PASSPort account.
- **Feed type:** HTML; NYC Open Data may mirror City Record data — not verified this pass.
- **Codes:** NYC category taxonomy + PIN structure; no NIGP/UNSPSC on notices.
- **Volume:** ~111 open bids/day (aggregator read, Dec 2 census) — the largest single-city source in the US.
- **Job types:** all.

### 6.2 Los Angeles — RAMP (Regional Alliance Marketplace for Procurement) — CA
- **URL:** `https://www.rampla.org/s/` · opportunities search `https://www.rampla.org/s/opportunities`
- **Access: PUBLIC LIST.** The opportunity search and recent-opportunities tables are publicly readable (title/RAMP ID, organization, post date, due date/time; covers City of LA, LA County, LADWP, LAWA, LA28 Olympics announcements). Free registration to respond/be notified.
- **Feed type:** Salesforce-site HTML — **plus a data feed: RAMP open opportunities are published by the City of Los Angeles on its open data portal** (aggregator sourcing note, Dec 2026: "RAMP open bid opportunities, published by the City of Los Angeles on its open data portal (public domain), read once a day") → a Socrata-style API read is very likely available; confirm dataset ID at build time.
- **Codes:** NAICS (opportunities carry NAICS code lists, verified on agency pages citing RAMP IDs).
- **Volume:** ~206 open city+county bids (Dec 5, 2026 aggregator read; ~61 posted/week).
- **Job types:** all.

### 6.3 Chicago — City eProcurement solicitation search — IL
- **URL:** `https://webapps1.chicago.gov/vcsearch/prtf/solicitations`
- **Access: PUBLIC LIST.** The Active Solicitations table is anonymously readable: agency (CITY/CTA…), procurement type, specification #, contract name, status, **category** (Construction, Commodities, Work Services, Professional Services…), response due date. Responding requires iSupplier registration; documents sit behind it.
- **Feed type:** HTML; no API/RSS found (Chicago's open-data portal does not appear to carry live solicitations).
- **Codes:** the portal's own category labels; spec # is the key.
- **Volume:** n/a count; dozens active at any time across city + sister agencies.
- **Job types:** all.

### 6.4 Houston — Beacon Bid — TX
- **Access: PUBLIC LIST (view) / MIXED (documents).** The City of Houston Strategic Procurement Division moved solicitations to **Beacon Bid** on Feb 1, 2025 (city supplier pages: `https://purchasing.houstontx.gov/` and `https://www.houstontx.gov/bizwithhou/Beacon.html`). Postings viewable without signing in (description, attachments list, deadlines, buyer contact); free Beacon supplier account to download documents/submit. Beacon Bid is a small multi-agency platform, so this doubles as a mini-family find.
- **Feed type:** HTML; no API/RSS found.
- **Codes:** n/a on public pages.
- **Volume:** n/a; citywide (incl. Houston Airport System).
- **Job types:** all.

### 6.5 San Antonio — SAePS + city postings (CivCast for construction) — TX
- **Access: PUBLIC LIST via mirrors.** City solicitations run in SAePS (city e-procurement portal) for goods/services and via **CivCast** for Public Works/Capital Delivery construction (official city postings link out to CivCast). The city also posts its solicitations to **TX ESBD** (§2.3 — the city's ESBD buyer record carried 123 quality-indexed notices in an aggregator read, latest Dec 2, 2026), so a large share of San Antonio is reachable through the ESBD adapter with zero new code; SAePS/CivCast reads add the remainder.
- **Feed type:** HTML (city/ESBD); no API.
- **Codes:** NIGP via ESBD rows; none on CivCast.
- **Volume:** ~48 open public bids in the metro snapshot (Dec 4, 2026, incl. CPS Energy/VIA/TxDOT district).
- **Job types:** all.

### 6.6 Austin — Austin Finance Online (AFO) — TX
- **URL:** `https://financeonline.austintexas.gov/afo/account_services/solicitation/solicitations.cfm?ccat=110` · search `https://financeonline.austintexas.gov/afo/account_services/solicitation/search.cfm`
- **Access: PUBLIC LIST.** Active Solicitations pages are anonymously readable (solicitation #, type IFB/RFP, title, description excerpt, due date/time) for the city incl. Austin Energy and Austin Water; ~600 bids/year (secondary guide figure). Platform is Periscope S2G/Euna underneath — but the public AFO front end is a clean HTML read, which upgrades Austin from the Dec 2 census's "Periscope = weak" verdict for this tenant. Registration required before submitting.
- **Feed type:** HTML (ColdFusion); no API/RSS.
- **Codes:** none on public list.
- **Volume:** ~600 bids/year.
- **Job types:** all.

### 6.7 San Francisco — SF City Partner (PeopleSoft) — CA
- **URL (event search, verbatim from solicitation documents):** `https://sfcitypartner.sfgov.org/pages/Events-BS3/eventsearch .aspx` (space as returned; portal root `https://sfcitypartner.sfgov.org/pages/index.aspx`)
- **Access: PUBLIC DETAIL; list search is a PeopleSoft guest flow.** Individual sourcing-event detail pages are publicly indexed and readable in full (event ID SFGOV-…, title, start/due dates with Pacific time, full description, line items, contact) via a guest bidder identity baked into the public URLs. Registration as BIDDER/SUPPLIER is required to submit, not to read event details. SF Public Works also posts announcements on its own bid-opportunities app.
- **Feed type:** HTML (PeopleSoft); no API/RSS. Event IDs are sequential integers — enumerable.
- **Codes:** none standard on event pages (city commodity/line descriptions).
- **Volume:** n/a; citywide (OCA, PUC, DPW, DPH, Sheriff…).
- **Job types:** all.

### 6.8 Seattle — OpenGov tenant — WA
- **Verdict: NOT a new source.** Verified this pass that the City of Seattle runs its solicitations on OpenGov Procurement (`procurement.opengov.com/portal/seattle/…`, live project pages carry Project ID, NIGP-style category codes, Pacific-time-stated dates) — i.e. Seattle arrives with the already-live OpenGov family, not as an own-portal build. The city's own vendor guide points bidders to OpenGov signup. No separate Seattle adapter needed; just confirm the `seattle` tenant is in the live OpenGov tenant list.

### 6.9 Denver — BidNet (Rocky Mountain E-Purchasing) + city page — CO
- **URL (city page):** `https://denvergov.org/Government/Agencies-Departments-Offices/Agencies-Departments-Offices-Directory/General-Services/Purchasing/Bidding-Opportunities?lang_update=638600734561168762` · BidNet buyer page (verified): `https://www.bidnetdirect.com/colorado/cityandcountyofdenverdepartmentofaviation/solicitations/open-bids`
- **Access: covered by §3 BidNet + a thin public city list.** Denver General Services, DOTI and Denver International Airport all publish formal solicitations on BidNet's Rocky Mountain E-Purchasing System (public group lists show solicitation #, title, published/closing dates). The city's own Bidding Opportunities page (Granicus) publicly lists a *selected* subset of open RFPs (reference #, closing date/time, description, status) — a partial mirror, useful as a cross-check, not full coverage.
- **Codes:** none public. **Volume:** DEN alone showed 58 closed solicitations in the trailing 12 months on its BidNet page. **Job types:** all.

### 6.10 Philadelphia — PHLContracts + Contracts Hub — PA
- **URL (open bids, verified live):** `https://www.phlcontracts.phila.gov/bso/view/search/external/advancedSearchBid.xhtml?openBids=true` · forecast (context): `https://phila.gov/media/20261002165619/Final-Fall-2026-Procurement-Forecast.pdf`
- **Access: PUBLIC LIST (two surfaces).** (1) PHLContracts (Periscope BuySpeed — same engine as OregonBuys) serves an anonymous open-bids search: 59 open solicitations at crawl time, rows carry bid #, organization, buyer, description, bid opening date/time, status. (2) The city's **Contracts Hub** (phila.gov) publicly lists opportunities across platforms (106 available at crawl time) with contract type, size band, due date, posting department — **and NIGP codes printed on each card** (e.g. 495-15, 966-60, 269-44). Professional services run on eContract Philly; streets/highway work partly on PennDOT ECMS.
- **Feed type:** HTML both; no API/RSS found.
- **Codes:** NIGP (on Contracts Hub cards and in the city's procurement forecast, which also prints NAICS).
- **Volume:** 59 open on PHLContracts / 106 on Contracts Hub (Dec 2026 crawls).
- **Job types:** all.

### 6.11 Atlanta — Solicitation Abstracts / ATLSuppliers + GPR — GA
- **Access: PUBLIC LIST.** The city's Solicitation Abstracts portal is publicly accessible with no account (title, number, type, closing date per listing; documents/response via the Oracle Cloud supplier portal at atlsuppliers.com). Independently, Atlanta posts heavily on the **Georgia Procurement Registry** (§2.2) — live GPR event pages for buyer "66062 ATLANTA, CITY OF" verified this pass, with full descriptions and NIGP tables — so a large share of Atlanta is captured by the GPR adapter; the city portal adds the remainder. The two systems are independent (a solicitation on one does not automatically appear on the other) → dedupe on solicitation #/title if both are ingested.
- **Feed type:** HTML; no API/RSS. **Codes:** NIGP (via GPR rows). **Volume:** n/a. **Job types:** all.

### 6.12 Miami-Dade County — Strategic Procurement solicitation list — FL
- **URL (official, verbatim from county legal ads):** `https://www8.miamidade.gov/Apps/ISD/DPMWW/SolicitationList.aspx` · current-solicitations app: `https://www.miamidade.gov/apps/isd/StratProc/Home/CurrentSolicitations` · detail pattern: `https://www.miamidade.gov/apps/isd/stratproc/Home/SolicitationDetails?solNumber=20260228%20(MCC%207360)`
- **Access: PUBLIC LIST + PUBLIC DETAIL.** The county's solicitation list and detail pages are anonymously readable: title, opening date/time, full scope text, technical certifications, **commodity codes (NIGP-style, e.g. 96842 General Construction)** and the solicitation package/addenda file list. Vendor registration (INFORMS, free) is required to be awarded/respond, not to read.
- **Feed type:** HTML; no API/RSS found.
- **Codes:** NIGP-style commodity codes on detail pages.
- **Volume:** dozens open at a time (aggregators counted ~35 county-buyer bids open Dec 5, 2026; construction subset 19 on Dec 3).
- **Job types:** all (county incl. aviation, transit, water/sewer, parks).

### 6.13 Portland — SAP Ariba (city bid pages) + legacy BuySpeed — OR
- **URL (city bid page pattern, verified):** `https://www.portland.gov/business-opportunities/events/2026/11/3/construction-doc2360634014-headworks-road-10-rehabilitation` · legacy portal: `https://procure.portlandoregon.gov/bso/`
- **Access: MIXED.** The city has moved solicitations to **SAP Ariba**; portland.gov publishes a public bid page per solicitation (bid/Doc #, type, bureau, open/close dates with time, prequalification category for construction, buyer contact) — headline-level public read. The legacy BuySpeed portal (procure.portlandoregon.gov/bso/) still hosts documents/responses for some solicitations and, being BuySpeed, has the same anonymous open-bids shape as OregonBuys/PHLContracts. Full documents/response sit behind Ariba/BuySpeed supplier registration. Portland does NOT post on OregonBuys (independent system; some notices cross-posted).
- **Feed type:** HTML; no API/RSS. **Codes:** none standard (construction prequalification categories are the city's own). **Volume:** n/a (~$1.9B annual spend, secondary claim). **Job types:** all.

### 6.14 Boston — COMMBUYS + City Record — MA
- **Verdict: largely covered by §2.7.** Boston posts its bids on COMMBUYS (the City Record states this explicitly). The city's own additional public surface is the **City Record**, the weekly official chronicle, published free as a PDF at boston.gov/procurement (all advertisements ≥ $50k: event #, title, department, bid opening date, contact) — a clean, complete, free weekly PDF feed of Boston notices that duplicates COMMBUYS with a lag. Ingest COMMBUYS for Boston; the City Record is an optional completeness cross-check, not a separate adapter priority.
- **Codes:** UNSPSC via COMMBUYS. **Volume:** ~32 open city opportunities (aggregator read, Dec 6, 2026). **Job types:** all.

## 7. Tribal buyers

### 7.1 Cherokee Nation — cherokeebids.org — OK — RE-VERIFIED PUBLIC
- **URL:** `https://www.cherokeebids.org/WebsiteAdmin/docs//2026/11/165032_RFB_Bid_2.pdf` (posting-PDF pattern; board index at cherokeebids.org)
- **Access: PUBLIC LIST + PUBLIC DOCUMENTS.** Re-verified Dec 2026: the board is live with current RFB/RFP postings (Housing Authority of the Cherokee Nation rehab RFBs due Dec 3 and Dec 7, 2026 in this pass), each posting a full public PDF: solicitation #, trade categories, county, due date/time (5:00 P.M.), buyer contact, full scope. A structured mirror of Cherokee procurement also exists (procurement #s 165xxx with OpenDate/CloseDate/Status fields visible via aggregators), suggesting the board itself carries structured list data.
- **Feed type:** HTML index + PDF postings; no API/RSS.
- **Codes:** none (trade-category text on HACN postings). **TERO Indian preference** applies (preference for TERO-certified Indian-owned firms; bids accepted from Indian and non-Indian bidders) → set-aside/preference flag for the tagging layer.
- **Volume:** steady small-batch flow (multiple new RFBs/week across the Nation + Housing Authority). **Job types:** all (construction trades-heavy).

### 7.2 Navajo Nation — Office of the Controller / Purchasing — AZ/NM/UT — NEW
- **URL:** `https://www.nnooc.org/request-for-proposals-2026/`
- **Access: PUBLIC LIST.** The Navajo Nation Office of the Controller publishes a running RFP list page: each entry gives the solicitation PDF link, buying department/chapter, and **Bid No.** (e.g. 26-02-4027SB, RE-BID 26-06-4170SB), including addenda markers. Dozens of live entries for 2026 in this pass (chapters, Capital Projects Management, Water Resources, Dine Education, Judicial Branch…). PDFs are public; due dates live inside the PDFs (list page itself does not print them) → detail extraction needs PDF reads.
- **Feed type:** HTML list + PDFs; no API/RSS.
- **Codes:** none. Navajo Business Opportunity Act / Navajo preference applies → preference flag.
- **Volume:** dozens of open RFPs at a time; the largest tribal buyer by volume found in this pass. **Job types:** all (construction, A/E, planning, services, goods).

### 7.3 Other tribal buyers
- **Ute Indian Tribe (UT)** — posts via Public Purchase (§1); arrives with that family, tagged as a tribal buyer.
- Choctaw, Chickasaw, Salt River Pima-Maricopa, Gila River own portals: **not verified in this pass** (the Dec 2 census also left them UNVERIFIED). No public portal was confirmed for them in the searches run; carry as an open mini-census item, not as sources. Expect the pattern to repeat (own procurement pages + PDF postings) when checked.

## 8. Forestry — timber sales & forestry services

### 8.1 US Forest Service timber sales — fs.usda.gov — federal, per-forest pages
- **URL (pattern, multiple verified):** `https://www.fs.usda.gov/r09/chippewa/forest-products/timber-sales` · `http://www.fs.usda.gov/r06/willamette/forest-products/timber-sales` · `https://www.fs.usda.gov/r01/nezperce-clearwater/forest-products/timber-sales`
- **Access: PUBLIC LIST, per National Forest.** Every National Forest maintains a Timber Sales page with a uniform table: **Current Advertisements | Bid Opening Date/Time | Remarks** (sale name, district, species/product notes, stewardship/salvage flags). Verified across ≥10 forests in 6 regions this pass (Mark Twain, Chippewa, Willamette, GMUG, GW-Jefferson, Allegheny, Mississippi, Okanogan-Wenatchee, Nez Perce-Clearwater, Eldorado, Daniel Boone). No central USFS timber-sale aggregator exists — enumeration is ~155 National Forests on one URL pattern. Note: USFS *services* contracting (incl. forestry services) goes through SAM.gov (already live); these pages are the timber/stewardship sale channel SAM does not carry.
- **Feed type:** HTML tables; no API/RSS.
- **Codes:** none (sale-type text: timber sale / stewardship contract / salvage; species in remarks). Tagging: Forestry.
- **Volume:** each forest runs a handful to a few dozen sales/year; nationally, hundreds of advertised sales/year.

### 8.2 Washington DNR timber sales — WA
- **URL:** `https://dnr.wa.gov/product-sales-and-leasing/timber-sales/timber-auction-packets/upcoming-timber-auctions` · previews: `https://dnr.wa.gov/product-sales-and-leasing/timber-sales/timber-auction-packets/early-timber-sale-previews` · dates: `https://dnr.wa.gov/product-sales-and-leasing/timber-sales/timber-auction-packets/timber-auction-dates`
- **Access: PUBLIC LIST — the richest timber feed found.** Upcoming Timber Auctions publishes full tables (Board sales / Region sales / Federal sales): auction date, county, region, agreement #, FSC/SFI flags, sale name, **volume (MBF) and appraised value**. Early Timber Sale Previews adds pre-approval drafts. Auction books and sale packets (with shapefiles/GeoPDFs on DNR's file-sharing site) are public.
- **Feed type:** HTML tables + PDF packets; no API/RSS.
- **Codes:** none (agreement # is the key). **Volume:** monthly auction rounds (3 days/month), dozens of sales per round; values routinely $100k–$3.5M per sale. **Job types:** Forestry (timber sales only).

### 8.3 Minnesota DNR timber sales — MN
- **URL:** `https://webapps.dnr.state.mn.us/timber_sales_calendar/` · programme page: `https://www.dnr.state.mn.us/forestry/timbersales/calendar.html`
- **Access: PUBLIC LIST.** The Timber Sales Calendar is a public web app: date, auction type (Regular / Intermediate), status (Final / In Development / Completed), sale (area) name, time, location; sale notices ~30 days ahead, tract-level detail behind each sale; unsold-tract notices updated nightly Mon–Fri. Bidding requires pre-registration as a Qualified Purchaser (paper form) — reading does not. **Intermediate auctions are a small-business set-aside** (≤30 employees) → set-aside flag.
- **Feed type:** HTML web app; no API/RSS found.
- **Codes:** none. **Volume:** dozens of auction events/year across forestry areas, each covering many tracts. **Job types:** Forestry (timber sales only).

### 8.4 Oregon Dept. of Forestry timber sale prospectuses — OR
- **URL:** `https://apps.odf.oregon.gov/Divisions/management/asset_management/prospectus.asp` (per-district views via ProspDownLoad.asp?optDist=…)
- **Access: PUBLIC LIST + PUBLIC DOCUMENTS.** The prospectus app lists every state-forest timber sale: district, sale name, sale number, bid opening date, and the full document set (Notice/Bid/T&E/contract body/exhibits) as public downloads. Verified current (FY2026–27 sales listed).
- **Feed type:** HTML tables; no API/RSS.
- **Codes:** none (sale # pattern encodes district/programme, incl. GNA — Good Neighbor Authority federal sales). **Volume:** ~50–100 sales/year across districts. **Job types:** Forestry (timber sales only).

### 8.5 Forestry services (non-timber-sale)
Forestry *services* (planting, thinning, fuels, consulting forestry) are bought through the general portals above (state portals, SAM.gov for USFS/BLM service contracts) — no separate public forestry-services exchange was found. Under unfiltered ingestion they arrive with those sources; the four timber-sale sources in §8.1–8.4 are the only forestry-specific NEW channels.

## 9. GATED — confirmed, do NOT build (per directive)

### 9.1 DemandStar → Euna OpenBids — GATED
- **URL:** network.demandstar.com / demandstar.com (per Dec 2 census).
- **Evidence (Dec 2026, vendor's own pricing as reported by multiple current reviews):** searching is free, but the usable product is account-based: free Basic covers notifications for **one** agency only; **bid document packages cost $5 each** outside a subscription area; geographic plans run $60/yr (county) → $100–$1,499/yr (state) → $2,699/yr (national). Renamed **Euna OpenBids** (June 2025), same platform/login. Vendor claim: 1,400+ agencies, FL-local density highest.
- **Verdict: GATED** (paid documents + per-area subscriptions). Not proposed for building.

### 9.2 PlanetBids — GATED (per-agency registration wall)
- **URL:** `https://home.planetbids.com/vendor-support` (vendor's own FAQ, updated 2026-02-25).
- **Evidence:** PlanetBids' own support pages state vendors **must register with each agency individually** ("Each agency using PlanetBids has its own specially configured registration form… Vendors must register in order to view solicitation documents"), there is no master account, and the cross-agency aggregation product (VendorLine, incl. "a complete list of all PlanetBids agencies in one place") is a **paid subscription** ($547/yr tier seen on the VendorLine pricing page). The same pages also say the public may view a bid *posting* and agency-released documents without registering on an agency portal — but there is no unified public list, document visibility is agency-configurable, and By-Invitation-Only bids are invisible unregistered. Vendor claim: 1,879 US agencies, CA-densest (LA County, San Diego, Sacramento…).
- **Verdict: GATED** for census purposes (no unified public read; per-agency free-registration wall at ~1,879 tenants). Not proposed for building.

## 10. Code systems carried (tagging layer reference)

| System | Where seen in this census |
|---|---|
| NIGP (5-digit class-item; DC uses 7-digit extended) | GA GPR, TX ESBD, VA eVA, OR OregonBuys (line items), DC OCP, PHL Contracts Hub, Miami-Dade (NIGP-style), Portland n/a |
| UNSPSC | MA COMMBUYS, CT CTsource (v17), MD eMMA |
| NAICS | LA RAMP (opportunity code lists), PHL forecast |
| Own taxonomy | NYC City Record categories, SCBO categories, QuestCDN category codes, Chicago category labels, SF/USFS/WA-DNR/MN-DNR/ODF (none — text only) |
| Set-aside / preference flags | DC CBE "Set Aside" market type, Cherokee TERO preference, Navajo Business Opportunity Act preference, MN DNR Intermediate auctions (small-business set-aside) |

Expanded-scope tagging note: with unfiltered ingestion, codes serve only the classifier. The Dec 2 NIGP/UNSPSC include-lists are superseded as gates; retain them as tag mappings (Construction 909–914 etc.) alongside the new job-type tags (Forestry, Marketing, Web Development, GIS/Data, Construction Management, Business Management…), with unmatched rows published as Other/Unclassified per Gabriel's directive.

## 11. Ranked integration list (public readability × volume)

1. **GA GPR** — fully public incl. NIGP + full text, ~496 open, mandated local posting. Easiest high-yield state adapter.
2. **TX ESBD** — fully public, NIGP filters, **CSV export**; ~327 open + opt-in locals.
3. **VA eVA (VBO)** — fully public search, NIGP, ~500 open, strongest local opt-in in the US.
4. **NC eVP** — fully public table, portal-counted 253 open, state+UNC+colleges+locals.
5. **Public Purchase** — exact tenant census via public JSON directory (96 in UT alone; WY state + Ute Tribe); per-agency list visibility must be probed (one login-wall sighting, §1) — probe cost is one fetch per agency.
6. **OregonBuys** — public open-bids + public detail with NIGP line items; same BuySpeed engine as #7, build once for both.
7. **PHLContracts + Contracts Hub (Philadelphia)** — public open-bids (59) + NIGP-coded hub (106).
8. **DC OCP Transparency Portal** — public, NIGP + CBE set-aside flags, full synopses.
9. **MA COMMBUYS** — public browse, UNSPSC, very high volume (discount blanket lines at ingest, don't filter them out — tag them).
10. **NYC City Record Online** — public, ~111/day notices, largest single city; PASSPort public portal as the detail source.
11. **LA RAMP** — public list, NAICS, ~206 open, likely open-data (Socrata) feed — confirm dataset at build.
12. **SC SCBO** — fully public full-text ads, state + locals, ~260+/month.
13. **QuestCDN owner lists** — public per-owner tables with Quest #s, category codes, tz-stated closings; owner enumeration is the cost.
14. **CT CTsource Bid Board** — public, UNSPSC, municipalities included.
15. **MD eMMA** — public view (browser-check caveat — may need the live-browser lane), UNSPSC, county participation.
16. **Miami-Dade StratProc** — public list+detail with commodity codes.
17. **Chicago solicitation search** — public table with categories.
18. **BidNet Direct** — public group lists at national scale, but ingest AFTER the home portals above and dedupe (buyer+title+closing date); fills gaps (Denver/DEN, SANDAG, Rocky Mountain/MITN locals) nothing else covers.
19. **Ion Wave** — public detail pages; tenant discovery + list-page variance make it a crawl-from-search-indexes build.
20. **Austin AFO** — public list, ~600/yr (upgrades Periscope S2G from "weak" for this tenant).
21. **SF City Partner** — public event details, enumerable event IDs; PeopleSoft fragility.
22. **Atlanta abstracts** — public; partially redundant with GPR (#1) — ingest after GPR, dedupe.
23. **Houston Beacon Bid** — public view; also seeds a small Beacon family census.
24. **San Antonio** — mostly arrives via ESBD (#2); SAePS/CivCast remainder is small.
25. **Portland** — public headline pages only (Ariba); legacy BuySpeed surface may yield more — probe at build.
26. **Forestry bundle** — WA DNR (richest) → MN DNR calendar → ODF prospectuses → USFS per-forest pages (~155 enumerations, uniform pattern). All fully public; modest volume, unique content nothing else carries.
27. **Tribal bundle** — Cherokee Nation (re-verified) + Navajo Nation (new, dozens open). Public; Navajo needs PDF-level detail extraction.
28. **DOT lettings via state DOT pages** (incl. Bid Express states, ODOT eBids) — public notices, construction-only, per-state one-offs; unchanged from Dec 2 census, lowest priority per unit volume.
29. **Boston City Record PDF** — optional cross-check only; Boston proper arrives via COMMBUYS (#9).

**Not ranked — gated, do not build:** DemandStar/Euna OpenBids, PlanetBids (§9).

## 12. Caveats & flags for the parent

- **Public Purchase changed since Dec 2** (§1): one agency home page now demands login to view open bids. Per-agency variance is likely; the build round must probe, not assume.
- **eMMA browser check**: multiple Dec 2026 guides say a real browser clears an automated check on eMMA — a plain fetcher may not. Flagging as a possible live-browser-lane item; this census used text fetch only and did not test it.
- **No live browser was used** anywhere in this pass; all verdicts rest on direct page fetches (Public Purchase directory + WY page, NC eVP via crawl) or current (Nov–Dec 2026) secondary sources, labelled as such per source.
- Aggregator volume figures (GovBidAlerts, GovContractLab, SAM Directory, BidLasso, etc.) are indicative reads, not audited counts; portal-reported counts (NC eVP 253, PHLContracts 59, Contracts Hub 106, OregonBuys ~181 sample) are marked as the portal's own.
- New finds beyond the Dec 2 census's frame: **Navajo Nation RFP list, WA DNR / MN DNR / ODF timber tables, USFS per-forest pattern confirmation, QuestCDN public owner lists (upgrade), Houston on Beacon Bid (family find), Seattle confirmed as an OpenGov tenant (no new build), Boston covered by COMMBUYS.**
