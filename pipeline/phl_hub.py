# -*- coding: utf-8 -*-
"""Philadelphia Contracts Hub -> rows, via the hub's public CARTO SQL API.

Verified 2026-12-06: contracts.phila.gov is a JS app whose data comes from
  https://phl.carto.com/api/v2/sql?q=select * from contract_opportunities
(the exact query string sits in the app's /js/app.js). The API returned
106 rows — the hub's own "Showing all 106 available opportunities" count
from the census crawl. The table aggregates PHLContracts (BuySpeed) and
eContract Philly; data_source says which. Rows carry NIGP codes.
The hub client date-filters in the browser; the table itself can hold
rows whose bid_due_date has passed — the reader emits all rows and the
caller date-cuts (counts in EVIDENCE.md). Timestamps are UTC (Z) as
stored — verified against the live API 2026-12-09: every bid_due_date
ends in "Z" and the wall times are Philadelphia deadlines expressed in
UTC (05:00Z = midnight EST, 04:00Z = midnight EDT, 22:00Z = 5 PM EST).
Do NOT relabel them as Philadelphia local time. Until 2026-12-09 the
parser truncated the value to [:19], silently dropping the Z; the
still-open rule happened to read the naive string as UTC, so the shed
instant was right by accident. Since #45 (2026-12-09) closes keeps the
offset explicitly (+00:00) — the same instant, stated honestly. The raw
value is also preserved in description.
"""
from __future__ import annotations
import json
from _common import row_base

FEED_URL = "https://phl.carto.com/api/v2/sql?q=select%20*%20from%20contract_opportunities"
HUB_URL = "https://contracts.phila.gov/"


def _utc_iso(value: str) -> str:
    """The API's UTC timestamp with its offset made explicit:
    '2027-07-13T04:00:00Z' -> '2027-07-13T04:00:00+00:00'. A value with
    no Z (none seen in the feed) passes through truncated as before."""
    v = (value or "").strip()
    return v[:19] + "+00:00" if v.endswith("Z") else v[:19]

def parse_phl_hub(json_text: str) -> list[dict]:
    data = json.loads(json_text or "{}")
    tenders, seen = [], set()
    for r in data.get("rows", []):
        num = (r.get("bid_number") or "").strip()
        key = num or str(r.get("cartodb_id"))
        if key in seen:
            continue
        seen.add(key)
        dept = (r.get("department") or "").strip()
        nigp = r.get("nigp_codes") or []
        if isinstance(nigp, str):
            try:
                nigp = json.loads(nigp)
            except ValueError:
                nigp = [nigp]
            if not isinstance(nigp, list):
                nigp = [str(nigp)]
        amount = r.get("estimated_amount")
        tenders.append(row_base(
            id="phl-hub:" + key, source="phl-hub",
            title=(r.get("opportunity_title") or "").strip(),
            reference=num, solicitation=num,
            buyer=("City of Philadelphia — " + dept) if dept else "City of Philadelphia",
            buyerRegion="Pennsylvania", regions=["Pennsylvania"], stateCode="PA",
            noticeType=(r.get("type_code") or "").strip(),
            method=(r.get("type_code") or "").strip(),
            opportunityRegions=["Pennsylvania"],
            commodities=[f"NIGP {c}" for c in nigp],
            published=(r.get("bid_post_date") or "")[:19],
            closes=_utc_iso(r.get("bid_due_date") or ""),
            estimatedValue=("USD " + str(amount)) if amount not in (None, "", 0, "0") else "n/a",
            contact={"name": r["contact_information"]} if r.get("contact_information") else {},
            url=HUB_URL,
            description=((r.get("opportunity_description") or "")[:550] +
                         f" Category: {r.get('contract_category','')}; source platform: {r.get('data_source','')}; due (UTC as stored): {r.get('bid_due_date','')}.").strip()))
    return tenders
