# -*- coding: utf-8 -*-
"""Fetch glue for USA state-portal cluster 2 (SC, CT, DC; MA + MD noted).

Probed 2026-12-06 (see ~/workspace/tenders-expansion/usa-build/state2/
EVIDENCE.md for the full evidence):

  scbo      SC SCBO — the index page reports a per-category ad count for
            the current edition (452 total on 2026-12-06); each category
            edition page is fetched and its parsed count is checked
            against the index's reported count. robots.txt declares
            Crawl-delay: 10 — honoured between category fetches.
  ctsource  CT CTsource (Proactis WebProcure) — the board's own public
            JSON search with the mandatory Open facet (f=ps=Open);
            hits is the portal's own total (185), pages of 10.
  dcocp     DC OCP — the portal's own JSON search; the FilterBy item
            shape {id,name,value} is required (a bare {} times out, an
            empty FilterBy is a 500). No total field: the single Open
            response IS the list (24 results at probe).
  commbuys  MA COMMBUYS — NOT wired: the list page is public (845 open
            bids reported, 25 on page 1) but the PrimeFaces pagination
            postback answers HTTP 403 from this VM (measured 2026-12-06)
            and no export control exists on the page. Parser integrated
            and fixture-tested; harvest parked as blocked-partial rather
            than publishing 25 of 845 as if complete.
  emma      MD eMMA — PARKED link-only: robots.txt is exactly
            "User-agent: * / Disallow: /" (verified 2026-12-06); not read.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request

from ctsource import parse_ctsource, ctsource_reported_total
from dcocp import parse_dcocp_search
from scbo import SCBO_INDEX, parse_scbo_category, parse_scbo_index, scbo_ad_count

UA = {"User-Agent": "SlipCurve/1.0 (TENDERS1 local refresh)"}
CT_SEARCH = ("https://webprocure.proactiscloud.com/wp-full-text-search/search/sols"
             "?customerid=51&q=*&from={offset}&sort=r&f=ps%3DOpen&oids=")
DC_SEARCH = "https://contracts.ocp.dc.gov/api/solicitations/search"


def _get(url: str, timeout: int = 120) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8-sig", errors="replace")


def fetch_scbo(crawl_delay: int = 10) -> tuple[list[dict], str]:
    index = parse_scbo_index(_get(SCBO_INDEX))
    if not index:
        raise ValueError("SCBO index parsed to zero categories")
    rows, checks = [], []
    for i, cat in enumerate(index):
        if i:
            time.sleep(crawl_delay)  # robots.txt Crawl-delay: 10
        page = _get(cat["url"])
        ads = scbo_ad_count(page)
        if ads != cat["reported"]:
            raise ValueError(f"SCBO {cat['category']}: page carries {ads} ads != index-reported {cat['reported']}")
        batch = parse_scbo_category(page, category=cat["category"], edition_url=cat["url"])
        # Rows may be fewer than ads: re-publications of one solicitation
        # (same number+title+closing) collapse to the newest version.
        checks.append(f"{cat['category']} {len(batch)} rows/{ads} ads")
        rows += batch
    total_reported = sum(c["reported"] for c in index)
    return rows, f"{len(rows)} rows from {total_reported} index-reported ads ({'; '.join(checks)})"


def fetch_ctsource() -> tuple[list[dict], str]:
    first = _get(CT_SEARCH.format(offset=0))
    total = ctsource_reported_total(first)
    if not total:
        raise ValueError("CTsource search reported no hits total")
    rows = parse_ctsource(first)
    offset = 10
    while len(rows) < total:
        batch = parse_ctsource(_get(CT_SEARCH.format(offset=offset)))
        if not batch:
            break
        rows += batch
        offset += 10
    if len(rows) != total:
        raise ValueError(f"CTsource: parsed {len(rows)} != reported hits {total}")
    return rows, f"{len(rows)} rows, search-reported hits {total}"


def fetch_dcocp() -> tuple[list[dict], str]:
    body = json.dumps({"FilterBy": [{"id": 0, "name": "Status", "value": "Open"}],
                       "OrderBy": []}).encode()
    req = urllib.request.Request(DC_SEARCH, data=body, headers={
        **UA, "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        text = resp.read().decode("utf-8-sig", errors="replace")
    rows = parse_dcocp_search(text)
    return rows, f"{len(rows)} results in the single Open search response (API publishes no total)"


FETCHERS = {
    "scbo": fetch_scbo,
    "ctsource": fetch_ctsource,
    "dcocp": fetch_dcocp,
}
