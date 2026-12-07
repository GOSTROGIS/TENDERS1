# -*- coding: utf-8 -*-
"""Los Angeles RAMP open opportunities -> rows, via LA Open Data (Socrata).

Verified 2026-12-06: the City of Los Angeles publishes "RAMP Open Bid
Opportunities" on data.lacity.org as Socrata dataset hf3r-utnq (provenance:
official; rowsUpdatedAt 2026-12-07). This beats scraping the Salesforce
RAMP site (www.rampla.org/s/opportunities returns a 518 KB JS page; its
robots.txt path redirects to a login page).
data.lacity.org robots.txt disallows only browse/catalog query paths and
/OData.svc/ + /api/odata/ — the SODA resource API (/resource/<id>.json)
is NOT disallowed.
Feed URL (page with $limit/$offset; dataset is small, ~215 rows):
  https://data.lacity.org/resource/hf3r-utnq.json?$limit=500
Dataset holds stagename Open (177) + Amended (38) at probe time — both are
live opportunities; the caller keeps both (UNFILTERED). Dates in the
dataset are floating local timestamps (no offset printed) -> kept as-is.
"""
from __future__ import annotations
import json
from _common import row_base

FEED_URL = "https://data.lacity.org/resource/hf3r-utnq.json?$limit=500"
DATASET_URL = "https://data.lacity.org/resource/hf3r-utnq.json"

def parse_la_ramp(json_text: str) -> list[dict]:
    tenders, seen = [], set()
    for r in json.loads(json_text or "[]"):
        ramp_id = (r.get("rampid") or "").strip()
        if not ramp_id or ramp_id in seen:
            continue
        seen.add(ramp_id)
        dept = (r.get("department") or "").strip()
        url = ((r.get("url") or {}).get("url") or "").strip()
        tenders.append(row_base(
            id="la-ramp:" + ramp_id, source="la-ramp",
            title=(r.get("title") or "").strip(),
            reference=ramp_id, solicitation=ramp_id,
            buyer=("City of Los Angeles — " + dept) if dept else "City of Los Angeles",
            buyerRegion="California", regions=["California"], stateCode="CA",
            noticeType=(r.get("type") or "").strip(),
            method=(r.get("type") or "").strip(),
            opportunityRegions=["California"],
            commodities=[(r.get("category") or "").strip()] if r.get("category") else [],
            published=(r.get("bidpost") or "")[:19],
            closes=(r.get("closedate") or "")[:19],
            url=url or DATASET_URL,
            description=f"RAMP status: {r.get('stagename','')}; department: {dept}; category: {r.get('category','')}."))
    return tenders
