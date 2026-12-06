# Census — NEW Canadian Tender Sources (Expanded / UNFILTERED Scope)
Date: 2026-12-06 (research run, MST) — Status: COMPLETE for this pass
Directive update applied (Gabriel, 2026-12-06 13:43 MST): Ingestion is UNFILTERED — "bring in absolutely everything." Sources are NOT screened by job-type/category fit. Categories/codes are recorded only for the tagging/classification layer. Ranking is by public readability + volume.
Original job-type taxonomy (for tagging only): Construction, Consulting, Forestry, Marketing, Web Development, GIS/Data, Construction Management, Subcontractor Trades, Business Management — plus Other/Unclassified for everything else.

Already live (not re-censused as new, gaps noted where relevant): CanadaBuys federal, BC Bid, Alberta Purchasing Connection (APC), SaskTenders, Brandon MB, Ontario Tenders Portal, Toronto, SEAO Quebec, Surrey, Coquitlam, bids&tenders tenants (173), Bonfire/Euna tenants (299 incl US), OpenGov, Atlantic NBON (New Brunswick).

Method: browser.search + browser.open (page-text fetch only — NO live browser was used). URLs below are copied verbatim from tool results; no URL was guessed. Where a check needs a live (JS-rendering) browser, that is stated explicitly. Third-party aggregator counts are labelled as third-party, not source-reported.

---

## 1. TERRITORIES — the only zero-provider region

### 1.1 Nunavut Tenders — Government of Nunavut  ★ VERIFIED PUBLIC
- Jurisdiction: Nunavut (territorial government, incl. Nunavut Housing Corp. NHC and Qulliq Energy Corp. QEC rows on the same list)
- URL: https://www.nunavuttenders.ca/
- Public-access verdict: **PUBLIC — verified by direct fetch 2026-12-06.** browser.open returned the full open list with no login: columns Ref#, Description, FOB Point/Location, Issued Date, Contact Person, Phone/Email, Closing Date/Time, Electronic Bid Submission. Page header itself says the list is "to provide interested businesses an opportunity to freely access tender information easily, and quickly."
- Caveat from the source itself: list "may not be a complete list of all Government of Nunavut Tenders/RFPs" (only those reported to Dept. of Community & Government Services); document governs over list on discrepancy. BidCaliper (third party) notes Nunavut Tenders "asks automated readers to stay out, so we do not copy it" — i.e. check robots/terms before automated harvesting; a live-browser / terms check is still needed before building a scraper. That is a terms question, not an access block: the list is human-public.
- Feed/API: None found. No RSS/JSON/CKAN feed surfaced. Plain HTML table — easiest possible scrape shape if terms allow.
- Categories/codes carried: No commodity codes on the list. Ref# prefixes carry type: RFT, RFP, NHC RFT, QEC RFT/RFP, SOA RFP, SC-* (standing/as-and-when service contracts: SC-CAR carpentry, SC-HVAC, SC-PLU plumbing, SC-VM vehicle maintenance, SC-SR snow removal), CT, CH. Free-text descriptions only — tagging must be keyword/classifier-based.
- Volume: Source itself reports no total. Direct fetch 2026-12-06 showed ~27 current rows in the first table (issued 2026-10-14 to 2026-12-04, closings to 2027-01-31) plus a second table of earlier/closed rows on the same page. Third-party TenderScan claimed "51 Open Today" (data updated November 30, 2026, includes federal buyers in Nunavut) — not source-reported, do not use as the source count.
- Example breadth (from the verified fetch, for tagging evidence): Design/Build Kitikmeot Long Term Care Facility, A/E Services for Solid Waste Facility (× several communities), Property Assessment Services, Marine Cargo Survey and Consulting, QGH Digital X-Ray Suite, snow removal / carpentry / HVAC / plumbing as-and-when, airport operations & maintenance, legal & mediation services, website rebuild (QEC, in closed table).

### 1.2 Yukon — Government of Yukon bids&tenders tenant  ★ PUBLIC PREVIEW / GAP-CHECK vs live 173
- Jurisdiction: Yukon (territorial government)
- URL: https://yukon.bidsandtenders.ca/
- Public-access verdict: **PUBLIC for bid-opportunity notices and free preview; login required for secured documents and some detail.** Verified by direct fetch 2026-12-06 of the tenant homepage, and by a fetched bid-detail page stating: "Bid Opportunity notices and awards and a free preview of the bid documents is available on this site free of charge without registration… some documents may be secured and you will be required to register for the bid to download." Homepage (post-update wording) says: "All the same information prior to this update is available publicly once you have logged into an account" and a free account exists. A Yukon buyer-directory PDF states the eProcurement system "is a free site and you do not have to register to visit."
- GAP NOTE: Yukon is a bids&tenders tenant. The task brief lists bids&tenders tenants (173) as already live, but also lists the Territories as the only zero-provider region — these conflict for Yukon. **Action for parent: verify whether yukon.bidsandtenders.ca is inside the live 173-tenant list. If yes, Yukon is already covered and the zero-provider gap is NWT+Nunavut only. If no, this is a one-tenant add on an already-built connector pattern (highest-leverage territory fix).** This census could not verify the tenant list from the sources available here.
- Feed/API: No tenant RSS/API found. Separate open-data route is stale: Yukon Government Open Tenders / Closed Tenders / Tender Forecast datasets on https://open.yukon.ca/data/?organization=procurement-support-centre&year_published=2021&tags=tenders — CKAN (portal itself advertises a CKAN API), but the tender datasets show Date updated 2021-07-26 / 2021-07-27 — NOT a live open-tender feed. Do not integrate as live data.
- Categories/codes carried: bids&tenders commodity codes (vendor accounts select commodity codes for notifications); Bid Classification (e.g. Services), Bid Type (RFP/RFT etc.) on detail pages.
- Volume: n/a (source does not report a total on the fetched pages). Third-party BidCaliper Yukon page listed many current Yukon-government rows with Dec 2026–Jan 2027 closings — indicative only.

### 1.3 Northwest Territories — GNWT Contract Event Opportunities  — LOGIN-GATED (native portal); notices mirrored on CanadaBuys (already live)
- Jurisdiction: Northwest Territories (GNWT, Procurement Shared Services)
- URL (login, verbatim from a GNWT-event posting): https://contracts.fin.gov.nt.ca/psp/fsprdsp/SUPPLIER/ERP/c/GNT_SS.GNT_LOGIN.GBL
  Base referenced in notices: https://contracts.fin.gov.nt.ca/
- Public-access verdict: **LOGIN-GATED — verified.** Direct fetch 2026-12-06 returned a PeopleSoft sign-in error page: "You must have cookies enabled in order to sign in to your PeopleSoft application." Corroborating evidence: Gwich'in.biz event postings state "Businesses must be registered on the Contract Event Opportunities website to view and download documents" and instruct logging in / registering as a bidder and clicking "express interest." The 2015 GNWT supplier-portal navigation guide (fin.gov.nt.ca) describes viewing open events, but document access/bidding is via registered sign-in.
- Feed/API: None public found.
- IMPORTANT GAP MITIGATION: GNWT notices are syndicated to CanadaBuys (already live). Multiple fetched notices are CanadaBuys tender notices whose text points back to contracts.fin.gov.nt.ca for documents (e.g. EV9490 Computer Aided Dispatch Replacement, UNSPSC 43232600 in a third-party mirror). So SlipCurve already sees GNWT headline notices via CanadaBuys; what is missing is (a) any GNWT events NOT cross-posted to CanadaBuys, and (b) documents (login-gated anyway). Third parties (CrewBid/TenderComps, Dec 5–6 2026) counted 12 GNWT open tenders, all on CanadaBuys — suggests cross-posting is currently near-complete, but that is third-party evidence, not a GNWT guarantee.
- Categories/codes carried: CanadaBuys side carries UNSPSC + Category (Goods/Services/Construction). Native portal uses Event IDs (EV#### / numeric events, e.g. Event 9091, 9065).
- Volume: Source itself: n/a. Third-party: 12 open (Dec 2026).

---

## 2. ATLANTIC — re-examination under a LOCAL fetch route

Dec 4 status being re-tested: NS portal, PEI listings and NL provincial channel were "flagged off with evidence." Re-test below uses search-index crawls + direct page-text fetches from this (local) environment, not GitHub runners.

### 2.1 Nova Scotia Procurement Portal  ★ PUBLIC (JS-rendered — needs live browser or underlying-API discovery)
- Jurisdiction: Nova Scotia (provincial government + municipalities, universities, school boards, health — e.g. Cape Breton Regional Municipality, Dalhousie, East Hants, Link Nova Scotia, HealthPro on the fetched list)
- URL: https://procurement-portal.novascotia.ca/tenders
  Detail pattern (verbatim examples): https://procurement-portal.novascotia.ca/tenders/CBRM-Q08-2026 , https://procurement-portal.novascotia.ca/tenders/IWK-2024-0187
- Public-access verdict: **PUBLIC — no login to browse.** Evidence: (1) Portal's own text in search-index crawl: "Select one of the tabs below to view Public Tender Notices, Standing Offers and Supply Arrangements… For access to additional features and functions, click 'Log In' above" + "All Nova Scotia tender notices are posted below." (2) The official NS guide "Navigating the Procurement Portal" (Sept 2026, v2.2, at https://procurement.novascotia.ca/media/pse-navigating-portal-user-guide.pdf) states: "The Tenders, Standing Offers/Supply Arrangements, and Alternative Procurement links are available to the public." Login (MyNS account) is for TONS notifications/account features, not for reading notices. (3) Multiple public bodies direct vendors to the portal as the public list (SRCE: "all current public tender opportunities are listed" there; CBRM: tenders "can be accessed and downloaded through" it).
- LOCAL-FETCH CAVEAT (why Dec 4 may have flagged it off): direct browser.open of a detail URL on 2026-12-06 returned only the JS shell ("Skip to main content", 4 lines) — the list is client-side rendered ("Loading tenders..." in crawls). **A plain HTTP text fetch does NOT get the rows. Integration needs a live browser session OR discovery of the portal's underlying JSON/XHR endpoint. That live-browser/API-discovery check is explicitly still required — flag for parent to delegate to a browser-capable agent.** Search-engine crawls DO capture full rows, so the data is public and indexable, not walled.
- Feed/API: No public RSS/JSON for OPEN tenders found. Separate awards-only open data: Nova Scotia "Awarded Public Tenders" on Socrata at https://data.novascotia.ca/resource/m6ps-8j6u.json?$limit=100&$order=awarded_date DESC (URL as published by a third-party guide; dataset confirmed on data.novascotia.ca — "Contains the awarded vendor & amount for government & public sector tenders by entity, vendor, category, start date, end date and awarded date", monthly, Nova Scotia Open Government Licence). Awards ≠ open list; useful for market/award history under unfiltered ingestion, not a substitute for the open portal.
- Categories/codes carried: Filters for Organization, Category, Status, Solicitation Type, Closing/Posted/Award dates; detail pages carry Tender ID, Solicitation Type, Commodity Level 1 (and further commodity levels), Procurement Entity, Closing Location.
- Volume: Portal itself reported "30087 Results" in a Nov 2026 crawl — that is ALL statuses/history, NOT open count. Open-only count: n/a from source. Third parties: Adjulo 62 open (incl. federal in NS), CrewBid 36 open — neither is the portal's own count.

### 2.2 Prince Edward Island — PEI Government Tenders  ★ PUBLIC LIST; documents via Euna/Bonfire; also fully advertised on CanadaBuys
- Jurisdiction: Prince Edward Island (provincial government + other organizations listing through the province)
- URLs: https://www.princeedwardisland.ca/en/topic/tender-opportunities-and-procurement (topic page, fetched 2026-12-06) and the search list at http://www.princeedwardisland.ca/tenders (verbatim from search result: "Search for Tenders and Procurement Opportunities")
- Public-access verdict: **PUBLIC for the list/search.** The province's own search page states: "All tenders and procurement opportunities issued by the Province and other organizations are listed below. Enter a keyword from the tender's title, description or solicitation number (e.g. PEIG-5950)…" — no login mentioned for searching. Direct fetch of the topic page succeeded with no wall.
- Documents/submission: via Euna Procurement (formerly Bonfire) — PEI's own guide (https://www.princeedwardisland.ca/en/node/80072) says "Only Registered Suppliers Can Submit" and vendors register (free tier exists) to download documents/receive addenda. So: list = public, docs = free-account-gated on Euna. Check whether PEI's Euna/Bonfire tenant is already inside the live 299 Bonfire tenants — same gap-check as Yukon.
- KEY DUPLICATION FACT (province's own words on the search page): "All Provincial PEI Tenders are currently being advertised on Canada Buys. By May 2027 all Federal and most provincial and territorial tender and procurement opportunities will also be posted in Canada Buys." And: "Most provincial tenders are also posted on the Canada Buys website" (Government Tenders and Procurement page, https://www.princeedwardisland.ca/en/taxonomy/term/2430). So PEI provincial headlines are largely ALREADY flowing via CanadaBuys (already live); the PEI-native list adds PEI-only/other-organization rows and the forest tenders below. Low incremental volume, near-zero integration cost (HTML search page).
- Feed/API: None found.
- Categories/codes carried: Solicitation numbers PEIG-#### (province), UPEI-#### (University of PEI, via Bonfire/Euna); Category on CanadaBuys side (Goods/Services/Construction); organization/department (e.g. Gov of PEI - Transportation and Infrastructure, Health and Wellness, Education and Early Years).
- Volume: n/a from source. Third-party Adjulo: 19 open in PEI (mostly federal); CrewBid: 11 open.
- PEI FOREST TENDERS (see also §3.4): the same topic page lists "2026-2027 Public Land Forest Tenders — Eastern Forest District / Western Forest District: Fuelwood, Standing Timber, Salvage Timber, Planting Tenders, Plantation Maintenance, Mechanical Site Preparation." Public page, seasonal.

### 2.3 Newfoundland & Labrador — provincial channel is MERX (paid/login, §5) + a public PPA directory of other bodies
- Jurisdiction: Newfoundland and Labrador
- (a) Government of NL open calls: on MERX — URL https://www.merx.com/govnl (verbatim from gov.nl.ca PPA pages: "Award information for open calls for Government Departments are located on MERX System - https://www.merx.com/govnl"; PPA awards page: open-call awards "can be found on the Merx/SOVRA e-procurement platform: www.merx.com/govnl"). Verdict: **MERX-gated — see §5. No separate free provincial open-list was found.** This confirms the Dec 4 flag for the provincial channel itself, with the reason now precise: there is no NL-owned public portal; the province chose MERX.
- (b) Public Procurement Agency directory page — PUBLIC and valuable as a source map: https://www.gov.nl.ca/ppa/accessing-open-call-for-bids-of-other-public-bodies/ (fetched in full 2026-12-06). It lists, per public body, where their bids live. Notable non-MERX public channels on it:
  - Newfoundland and Labrador Hydro: nlhydro.bidsandtenders.ca/Module/Tenders/en — a bids&tenders tenant (gap-check vs live 173; Hydro is the single biggest NL buyer — third-party SIGNAL counted 35 open Hydro postings on Dec 6, 2026; TenderScan counted 40)
  - City of St. John's: stjohns.bidsandtenders.ca/Module/Tenders/en ; City of Mount Pearl: mountpearl.bidsandtenders.ca/Module/Tenders/en/Home/BidsHomepage ; Town of Paradise: paradise.bidsandtenders.ca/Module/Tenders/en — all bids&tenders tenants (gap-check vs 173)
  - City of Corner Brook own site: https://www.cornerbrook.com/by-laws-policies-and-reports/tenders-rfps-expression-interest-2017/ — PUBLIC, fetched: live tables of Tenders/RFPs/EOIs with post/close dates (e.g. RFP 2026-19 Replacement of End-of-Life Virtual Infrastructure, closes Dec 17, 2026)
  - Dozens of small-town own-site tender pages (Gander, Grand Falls-Windsor, Clarenville, Conception Bay South, Torbay, etc. — full list is on the PPA page above)
  - MERX tenants for NLHC, NLLC, WorkplaceNL, Carbonear, Deer Lake etc. — gated per §5.
- (c) PPA awards PDFs on gov.nl.ca (e.g. https://www.gov.nl.ca/ppa/files/2026-October-16-31-Contract-Awards-Report.pdf) — public, but awards/limited-call reporting, not open calls.
- Categories/codes: MERX side uses MERX categories/UNSPSC; PPA reports use Commodity Type (Goods/Services/Construction implied) + Type (Open Call / Limited Call).
- Volume: Source itself: n/a. Third-party SIGNAL (Dec 6, 2026 morning scan): 88 open public postings in NL from 13 buyers / 5 NL sources + CanadaBuys; TenderScan: 150 open (Nov 30, includes federal). Both third-party.

---

## 3. FORESTRY / TIMBER SALES

### 3.1 BC Timber Sales (BCTS) — notices already via BC Bid (live); sales schedules are NEW public PDFs
- Jurisdiction: British Columbia
- Portal page: https://www2.gov.bc.ca/gov/content/industry/forestry/bc-timber-sales/tsl
- Public-access verdict: **PUBLIC.** The BCTS page states: "Timber sale licence opportunities are posted on BC Bid Portal" (BC Bid is already live on SlipCurve) and "Each business area publishes a sales schedule of potential timber sales licences for a 12-month period." Bidding requires BCTS enterprise registration (Categories 1, 4, 5 etc.) — registration to BID, not to read.
- NEW incremental source: the per-business-area Sales Schedule PDFs are public and structured — example fetched: https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/forestry/bc-timber-sales/timber-sale-licence/cariboo_chilcotin_sales_schedule.pdf (Cariboo-Chilcotin, Oct 1 2026–Sep 30 2027: TSL #, blocks, geographic location, category, species composition, yarding system, term months, area ha, volume m³, silviculture system, status incl. SOLD rows). 12 business areas × schedules = a small, high-value Forestry feed not identical to BC Bid notices (it is forward-looking/planned sales).
- Feed/API: None; PDFs only. TSL notices themselves carry full detail on BC Bid / mirrored on MERX abstracts (e.g. TA2710 Twin Lake West, closing Jan 28, 2026, upset stumpage $54.72/m³, 13,504 m³).
- Categories/codes: TSL numbers (TA####/A#####), BCTS Category 1/4/5, species groups, harvest system. Volume per sale in m³.
- Volume: BCTS "sells about 20% of the provincial harvest" (source page). Open-sale count at any moment: n/a.

### 3.2 Alberta Commercial Timber Permits — seasonal sealed-tender sales on alberta.ca  ★ PUBLIC, currently zero open
- Jurisdiction: Alberta
- URL: https://www.alberta.ca/timber-permits-commercial
- Public-access verdict: **PUBLIC — verified by direct fetch 2026-12-06.** Page states commercial permits "are allocated by competitive auctions or tenders… sold annually to eligible bidders by sealed tender. The government advertises the sales at least 2 weeks in advance online. The sales are usually between August to October. The sale notice placed on this page will include, the place and time of the sale, conditions and procedures."
- Current status on fetch: "There are no current sealed tender opportunities at this time." (Expected — December is outside the Aug–Oct window.) Sale RESULTS are published as PDFs back to 2021 (Sept 2026, Jan 2026, 2025, 2024…), with disposition #, volumes, winning bidder, $/m³.
- Feed/API: None. Single HTML page to poll (cheap seasonal watch, Aug–Oct).
- Categories/codes: Disposition numbers (CTP*/DTP* in results), coniferous/deciduous volumes m³, area ha. Permits generally <5,000 m³. Eligibility: Alberta residency 6 months (individuals) / Alberta Corporate Registry good standing — bid eligibility, not read access.
- Volume: 0 open at census date (source-reported, above).

### 3.3 Québec BMMB timber auctions (encheres.forets.gouv.qc.ca) — SEPARATE from SEAO  ★ PUBLIC summaries
- Jurisdiction: Québec (Bureau de mise en marché des bois, MRNF)
- URLs (verbatim from results): auction detail pattern https://encheres.forets.gouv.qc.ca/Auction/Auctions/Details/MBDfvF5QAhw7M8rnbkfe0w ; a tender-summary document at https://encheres.forets.gouv.qc.ca/Auction/File/GetHashable/kd3x46dAOiono0K75lkfmw ; submission route quoted inside a summary: https://bmmb.gouv.qc.ca/ventes/soumission-electronique/
- Public-access verdict: **PUBLIC for auction summaries — fetched in full.** Example summary NO202504661 (Secteur Pinede Grise, UA 08666, Territoire Nord-Ouest): closing date/time, estimated price $113,000, bid guarantee $5,000, sale type (sur pied selon mesurage), auction type (enchère de base), contract end date, volumes by species/quality class (bois d'oeuvre / trituration, m³), harvest/road works. Bidding is online-only via the BMMB submission page and requires being on the BMMB register of eligible buyers (registration to BID).
- Relationship to SEAO (already live): BMMB auctions are NOT SEAO notices — this is a distinct forestry-only channel that SEAO coverage does not capture. Québec auctions ~20–25% of public-forest timber (BMMB mandate, multiple sources).
- Feed/API: None found. HTML auction list/detail on encheres.forets.gouv.qc.ca.
- Categories/codes: Appel d'offres numbers (e.g. NO202504661, NE201609038), management unit (UA #####), pricing zone, species groups (Résineux SEPM, Feuillus durs, Peupliers), SFI certification fees.
- Volume: n/a from source at census time (fetched examples include a 2025 sale and a 2016 non-awarded sale — the list mixes current and historical; open-only count needs the live list view, a live-browser check may be needed).

### 3.4 PEI Public Land Forest Tenders — see §2.2
- On https://www.princeedwardisland.ca/en/topic/tender-opportunities-and-procurement : "2026-2027 Public Land Forest Tenders" for Eastern and Western Forest Districts — categories verbatim: Fuelwood, Standing Timber, Salvage Timber, Planting Tenders, Plantation Maintenance, Mechanical Site Preparation. Public page; small seasonal volume (n/a).

### 3.5 Ontario forestry — NO central provincial timber-sale portal found
- No Ontario-government timber auction/tender listing was found in this pass. Crown timber in Ontario is largely allocated under Sustainable Forest Licences / supply agreements, not open auction. What exists publicly is ad-hoc and local: e.g. County of Simcoe "NOVEMBER 2026 FORESTRY - Seven Softwood & Hardwood Timber Sales" (via municipal tendering, due Nov 25, 2026), County of Renfrew timber sales on Renfrew County Forest (email/sealed tender, $20 package fee in a 2021 example), Long Point Region Conservation Authority timber tenders (PDF tender forms). These ride municipal/conservation-authority channels (Ontario Tenders Portal / bids&tenders tenants may already capture some). Verdict: **no new central source to integrate; note as a structural gap, not a blocked portal.** Volume: n/a.

### 3.6 New Brunswick Crown timber — NO public auction portal
- Per https://www.gnb.ca/en/topic/environment-resources/forestry-conservation/forest-products.html (fetched): "Access to Crown timber is granted through Forest Management Agreements with the department. Approved mills are known as Licensees and Sub-licensees…" Stumpage/royalty rates are set annually by regulation (Timber Regulation, Schedule A — fair market value by species class). Fifteen First Nation communities hold commercial harvesting agreements (~5% of AAC). Verdict: **no open timber-sale listing exists to integrate** — allocation is by agreement, not auction. Forestry SERVICE work in NB flows through NBON (already live).

### 3.7 Saskatchewan forestry — no separate portal; rides SaskTenders (already live)
- No standalone SK timber-sale/auction portal found. Forestry competitions surface inside SaskTenders (already live) — e.g. Ministry of Environment, Forest Service "Forest Resource Inventory on the Bronson-Green Lake Timber Supply Area" ACAN, firewood/log RFSQs for provincial parks (also mirrored on CanadaBuys, e.g. SK-RFSQ8703). Verdict: **covered by existing SaskTenders + CanadaBuys ingestion; no new source.**

### 3.8 Québec forestry services via SEAO — already live
- SEAO (already live) carries Québec forestry service/supply notices. The only Québec forestry gap was BMMB timber auctions (§3.3).

---

## 4. OTHER PROVINCIAL GAPS + INDIGENOUS BUYERS

### 4.1 Manitoba provincial — MERX is the official channel (confirming old status)
- URL: https://www.merx.com/mbgov/solicitations/open-bids?pageNumber=6 (Manitoba Tendering Portal on MERX; tenant slug mbgov)
- Evidence: MERX Manitoba page text: "Government tenders that exceed trade agreement thresholds are advertised and distributed by MERX… All Manitoba Infrastructure tenders for the construction and maintenance of highways, bridges, water control infrastructure, ferries and airports as well as related goods and services (including professional services) can be found here." Search-index crawls show the open list IS readable in abstract (titles, buyer, published/closing dates visible without payment in crawled pages, e.g. 13+ current rows in one crawl). See §5 for the paid/login split.
- Status vs old decision: **CONFIRMED — Manitoba has no free provincial portal of its own; MERX is it.** Brandon MB (already live) is municipal only, so Manitoba PROVINCIAL remains the largest single-province gap in Canada coverage. Any fix runs through the MERX decision in §5, not a new portal.
- Volume: third-party Cornerstone counted 68 open Manitoba construction tenders (Oct 3, 2026, MERX incl. Gov of Manitoba tenant + CanadaBuys). Source itself: n/a (one crawl showed "no open solicitations" on a filtered view and 621 closed in last 12 months on another — filter-dependent, do not use).

### 4.2 Indigenous buyers — no single portal; a long tail of own-site / existing-platform postings
Finding: there is NO pan-Canadian First Nations / tribal-council tender portal that is public. Indigenous buyers post (a) on platforms already live, or (b) as PDFs/notices on their own sites. Concrete, sourced examples:
- **Qikiqtani Inuit Association (QIA), Nunavut** — own site qia.ca, RFP PDFs public. Example (verbatim): https://www.qia.ca/wp-content/uploads/2026/06/Mobile-equipment-Lumber-RFP-Amended-extension.pdf — submissions to procurement@qia.ca (email in the RFP document itself). CrewBid tracks QIA's own bid page: 6 postings in last 12 months, incl. "Standing Offer Agreements for Consulting and Professional Services", "QIA RFP for Audit Services", IT Policy & Strategy Development. Verdict: **PUBLIC (own-site PDFs/notices), low volume (~6/yr), no feed.** Integration = watch qia.ca procurement postings.
- **Gwich'in (Gwich'in Tribal Council / Gwich'in.biz), NWT** — https://www.gwichin.biz/opportunities.html — PUBLIC opportunities page (fetched via search crawl) that republishes GNWT procurement opportunities relevant to Gwich'in businesses (Event 9091, Event 9065 — the latter "Limited to bidders registered with the Gwich'in Business Registry"). It points back to the login-gated GNWT portal for documents. Value: a public WINDOW into GNWT events + Indigenous-set-aside flagging, not an independent tender list.
- **Onion Lake Cree Nation, AB/SK** — posts on Alberta Purchasing Connection (ALREADY LIVE): e.g. https://purchasing.alberta.ca/posting/AB-2026-07325 — RFP CP2026-06 Governance Building (architectural/engineering consulting, design, construction administration), documents downloadable from APC. Evidence that APC ingestion already captures some First Nations buyers.
- **First Nations Health Authority (FNHA), BC** — posts on Bonfire: "https://fnha.bonfirehub.ca/opportunities" (URL quoted in its CanadaBuys notice). Gap-check vs live 299 Bonfire tenants.
- **Westbank First Nation, BC** — RFPs via Bonfire portal + own site (CivicIQ evidence: Building Network Infrastructure Upgrade 2027.101, submissions "via the Bonfire portal or via email"; 2 open at crawl). Gap-check vs Bonfire tenants.
- **Naut'sa mawt Tribal Council, BC** — posts at least some notices on CanadaBuys (ALREADY LIVE) (e.g. Request-for-Pre-Qualification for Annual Performance Inspections; First Nations Housing - Policy Toolkit Engagement and Evaluation).
- **Whitefish River First Nation, ON** — own-site PDF tenders: https://www.whitefishriver.ca/wp-content/uploads/2026/04/Request-for-Tender.pdf (WRFN-SCH-2026-01). PUBLIC PDF, email submission. Representative of the long tail: dozens of individual First Nations post this way; there is no aggregator to ingest — out of scope for a single integration, note as long-tail.
- Also on the NL PPA directory (§2.3) and CanadaBuys: Indigenous set-asides (PSIB) are a CanadaBuys attribute — tagging, not a new source.

### 4.3 Other checks
- Saskatchewan provincial: SaskTenders already live — no second provincial portal found.
- Alberta: APC already live; the only AB gap found is the seasonal timber-permit page (§3.2).
- BC: BC Bid already live; only gap is BCTS schedules (§3.1).
- Ontario: Ontario Tenders Portal + Toronto already live; no provincial forestry portal (§3.5).
- New Brunswick: NBON already live (0-rows-in-production watch item from Dec 4 is a production issue, not a census gap — NBON itself was not re-censused per brief).

---

## 5. MERX and SAP Ariba — excluded-by-decision, status CONFIRMED

### 5.1 MERX (SOVRA / mdf commerce) — paid for full access; free abstract browsing for some buyers
- URLs: https://www.merx.com/govnl , https://www.merx.com/mbgov/solicitations/open-bids?pageNumber=6 , FAQ https://www.merx.com/public/faq
- Evidence: MERX is "not a government owned service… a subsidiary of mdf commerce" (its own FAQ). Pricing evidence (third-party, Sept 2026): free Basic tier covers solicitations from buyers that paid for supplier access — that list explicitly includes **the Manitoba Government and the Government of Newfoundland and Labrador** — while Premium runs ~$50–$167/month billed annually (Local→National), bid docs $70 per solicitation pay-as-you-go for non-covered buyers. DCC FAQ confirms: "You do not need an account to view the opportunities however; you will not be able to order the documents and submit a bid or proposal unless you have an account" (fees on registration page).
- Verdict: **CONFIRMED paid/login-gated for documents and bidding nationally; abstract-level browsing is public, and for the MB and NL government tenants specifically the Basic (free) tier is stated to cover supplier access.** Per the brief: excluded-by-decision stands; **no login scraper is proposed.** Note for Gabriel's decision only: MB + NL provincial coverage (the two biggest remaining provincial gaps, §4.1/§2.3) both sit behind this one platform — if the exclusion is ever revisited, a single MERX Basic/registration route is the question, not two portals.
- Categories/codes: UNSPSC on notices; MERX reference numbers (cb-* CanadaBuys-derived for federal/GNWT mirrors), solicitation types RFP/RFT/RFQ, issuing organization.

### 5.2 SAP Ariba / SAP Business Network — login-gated for documents/bidding; notices public on CanadaBuys (already live)
- Evidence from CanadaBuys notices themselves: "The full Request for Proposal (RFP) and attachments can only be accessed and downloaded when logged into your SAP Ariba account and you have filled out your Government of Canada profile." CanadaBuys registration guide: one SAP Business Network account per CRA business number; account needed to view bidding details/submit. Also from a CanadaBuys notice: "Note that there are no fees to access the information or bid on SAP Business Network" — it is **free-but-login-gated**, not paid.
- Verdict: **CONFIRMED login-gated (free account).** SlipCurve's CanadaBuys ingestion already captures the public notice layer (title, category, dates, UNSPSC); only documents/bid submission sit behind Ariba. Per the brief: excluded — **no Ariba login scraper is proposed.**

---

## 6. RANKED INTEGRATION LIST (by public readability + volume, per unfiltered directive)

1. **Nunavut Tenders (nunavuttenders.ca)** — Fully public HTML table, verified live fetch, ~27+ current rows, zero login. Only blocker to resolve first: the site's stance on automated readers (BidCaliper note) — terms/robots check + possibly a live-browser check. Highest territory value: closes a zero-provider region.
2. **Nova Scotia Procurement Portal (procurement-portal.novascotia.ca/tenders)** — Public, province-wide + MASH sector, by far the largest Atlantic volume (30,087 all-status records; open count likely in the hundreds). Cost: JS-rendered — needs live-browser session or XHR/API discovery (explicit browser-capable follow-up). Also add the Socrata Awarded Public Tenders JSON as a secondary awards feed.
3. **Yukon bids&tenders tenant (yukon.bidsandtenders.ca)** — IF not already in the live 173: a one-tenant add on an existing connector pattern, public previews, territory gap closed. First step is a tenant-list verification, not a build.
4. **NL Hydro + St. John's + Mount Pearl + Paradise bids&tenders tenants** — Same tenant-list gap-check; NL Hydro alone is the largest NL buyer (~35 open per third-party scan). If not in the 173, add with Yukon in one batch.
5. **Québec BMMB timber auctions (encheres.forets.gouv.qc.ca)** — Public HTML summaries, forestry-only, distinct from SEAO. Moderate volume, clean structured fields (volumes, prices, guarantees, closing).
6. **PEI provincial list (princeedwardisland.ca/tenders)** — Public HTML search; low incremental volume because the province states all provincial tenders are also on CanadaBuys (already live), but cheap to add and captures PEI-only/other-org rows + PEI Public Land Forest Tenders (fuelwood/standing timber/salvage/planting/site prep).
7. **BCTS Sales Schedules (gov.bc.ca PDFs, 12 business areas)** — Public structured PDFs, forward-looking planned sales; complements BC Bid notices already live. Low frequency (annual schedules with updates), parse-on-change.
8. **Alberta Commercial Timber Permits page (alberta.ca/timber-permits-commercial)** — Public, single page, seasonal (Aug–Oct), currently 0 open. Poll cheaply; also ingest published sale-results PDFs as award history.
9. **City of Corner Brook tenders page + NL PPA directory as a source map** — Public HTML tables, small volume; the PPA directory (gov.nl.ca/ppa/accessing-open-call-for-bids-of-other-public-bodies) should be stored as the registry of NL municipal channels for future tenant adds.
10. **QIA (qia.ca) procurement postings** — Public PDFs, ~6/yr. Tiny volume, high Indigenous-buyer relevance. Watch-page integration only.
11. **Gwich'in.biz opportunities** — Public mirror of selected GNWT events with Indigenous-eligibility flags; useful as a GNWT cross-check/set-aside tagger, not a primary feed (primary GNWT headlines already arrive via CanadaBuys).
NOT RANKED / EXCLUDED: MERX (MB Gov, GovNL, national) and SAP Ariba — gated, excluded-by-decision, no login scrapers proposed (§5). GNWT native PeopleSoft portal — login-gated, no public list (§1.3). Yukon open-data tender datasets — stale 2021, not live (§1.2). Ontario/NB Crown timber auctions — no such public portal exists (§3.5/§3.6).

## 7. Counts for this census
- Sources examined in depth: 17 (3 territories, 3 Atlantic, 6 forestry channels, Manitoba, MERX, SAP Ariba, 2 Indigenous aggregations + long tail)
- **Verified public (list readable without login): 8** — Nunavut Tenders, NS Procurement Portal (JS caveat), PEI list, Yukon bids&tenders (preview level), BCTS schedules + BC Bid notices, Alberta timber permits page, Québec BMMB summaries, Corner Brook/NL PPA directory pages, QIA/Gwich'in pages (own-site public)
- **Login-gated: 3** — GNWT PeopleSoft portal, SAP Ariba (free account, docs/bidding), Euna/Bonfire document layer for PEI (list public)
- **Paid (full access): 1 platform** — MERX (with the MB/NL Basic-tier nuance in §5.1)
- **No portal exists (structural, not blocked): 2** — Ontario Crown timber sales, NB Crown timber sales
- **Live-browser follow-ups explicitly required: 2** — (1) NS portal: discover underlying JSON/XHR or confirm live-browser rendering route; (2) Nunavut Tenders: robots/terms stance on automated reading before scraping. Plus 2 tenant-list verifications (Yukon vs 173; NL bids&tenders tenants + FNHA/Westbank vs 173/299) that need the live SlipCurve tenant registry, not a browser.
