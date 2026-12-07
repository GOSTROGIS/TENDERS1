# -*- coding: utf-8 -*-
"""Fetch glue for USA cluster 4 (big cities + DOT lettings).

Probed 2026-12-06 (see ~/workspace/tenders-expansion/usa-build/cluster4/
EVIDENCE.md):

  la-ramp   Los Angeles RAMP via the city's official Socrata dataset
            hf3r-utnq on data.lacity.org (215 rows at probe: 177 Open +
            38 Amended — both are live solicitations).
  nyc-crol  NYC City Record via NYC Open Data dataset dg92-zbpx; the
            open set is TypeOfNoticeDescription=Solicitation with a
            future DueDate (195 at probe). Award/meeting/hearing notices
            in the same dataset are not solicitations and are not rows.
  phl-hub   Philadelphia Contracts Hub via its public CARTO SQL API
            (106 rows = the hub's own "106 available" at probe). The
            BuySpeed PHLContracts list is a subset (its 25 page-1 rows
            are all inside the 106) — the Hub is canonical.
  chicago   Chicago + CTA static solicitation lists (94 at probe:
            70 CITY ACTIVE + 24 CTA OPEN).
  austin    Austin AFO solicitations page, read UNFILTERED (the census's
            ccat=110 filtered page holds only 2 of the 22 rows).
  txdot-facilities  TxDOT facilities letting table (the DOT-lettings
            pattern reader; the Bidx platform itself is account/fee —
            per-DOT pages are the read). Rolling list: 0 open at probe,
            past/Pending rows drop at build by the still-open rule.
Blocked, NOT wired (recorded in the registry): CivCast (login-gated,
free registration — Gabriel-decision class), Houston Beacon Bid and
San Francisco City Partner and Miami-Dade (JS/bot-walled to plain
fetch — browser-lane queue). Atlanta is substantially covered via
GA GPR (City of Atlanta is a GPR buyer) — no separate reader.
"""
from __future__ import annotations

import datetime as dt
import time
import urllib.parse
import urllib.request

from austin import LIST_URL as AUSTIN_LIST, parse_austin
from chicago import LIST_URL as CHICAGO_LIST, parse_chicago
from la_ramp import FEED_URL as LA_FEED, parse_la_ramp
from nyc_crol import parse_nyc_crol
from phl_hub import FEED_URL as PHL_FEED, parse_phl_hub
from txdot_facilities import LIST_URL as TXDOT_LIST, parse_txdot_facilities

UA = {"User-Agent": "SlipCurve/1.0 (TENDERS1 local refresh)"}
NYC_FEED = "https://data.cityofnewyork.us/resource/dg92-zbpx.json"


def _get(url: str, timeout: int = 120) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8-sig", errors="replace")


def fetch_la_ramp() -> tuple[list[dict], str]:
    rows = parse_la_ramp(_get(LA_FEED))
    return rows, f"{len(rows)} rows in the Socrata feed (dataset hf3r-utnq)"


def fetch_nyc_crol() -> tuple[list[dict], str]:
    """The direct due_date $where query 503s on Socrata (unindexed scan
    over the 1.1M-row dataset; measured 2026-12-06, though the identical
    query answered 195 rows at probe time). The bounded read: page
    Solicitation notices published since 2024-01-01 (2,753 records by
    the API's own count) and keep future-DueDate rows client-side."""
    import json
    today = dt.date.today().isoformat()
    where = "type_of_notice_description='Solicitation' AND start_date>'2024-01-01T00:00:00'"
    raw, offset = [], 0
    while True:
        url = NYC_FEED + "?" + urllib.parse.urlencode(
            {"$where": where, "$order": "request_id", "$limit": 1000, "$offset": offset})
        batch = None
        for attempt in range(3):  # Socrata sheds this dataset intermittently (503s)
            try:
                batch = json.loads(_get(url))
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(20)
        if not batch:
            break
        raw += batch
        offset += len(batch)
        if len(batch) < 1000:
            break
    open_raw = [r for r in raw if (r.get("due_date") or "") > today]
    rows = parse_nyc_crol(json.dumps(open_raw))
    return rows, (f"{len(rows)} open solicitations (future DueDate among {len(raw)} "
                  f"Solicitation notices published since 2024-01-01)")


def fetch_phl_hub() -> tuple[list[dict], str]:
    rows = parse_phl_hub(_get(PHL_FEED))
    return rows, f"{len(rows)} rows from the CARTO contract_opportunities table"


def fetch_chicago() -> tuple[list[dict], str]:
    rows = parse_chicago(_get(CHICAGO_LIST))
    return rows, f"{len(rows)} rows on the city + CTA lists"


def fetch_austin() -> tuple[list[dict], str]:
    rows = parse_austin(_get(AUSTIN_LIST))
    return rows, f"{len(rows)} rows on the unfiltered AFO page"


def fetch_txdot_facilities() -> tuple[list[dict], str]:
    rows = parse_txdot_facilities(_get(TXDOT_LIST))
    return rows, f"{len(rows)} letting rows (past/Pending drop at build)"


FETCHERS = {
    "la-ramp": fetch_la_ramp,
    "nyc-crol": fetch_nyc_crol,
    "phl-hub": fetch_phl_hub,
    "chicago": fetch_chicago,
    "austin-afo": fetch_austin,
    "txdot-facilities": fetch_txdot_facilities,
}
