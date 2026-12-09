# -*- coding: utf-8 -*-
"""NYC City Record Online -> rows, via NYC Open Data (Socrata).

Verified 2026-12-06: NYC Open Data dataset dg92-zbpx "City Record Online"
(provenance: official) mirrors every City Record notice (1,121,972 rows
all-time at probe). The open set = TypeOfNoticeDescription "Solicitation"
with DueDate in the future. Probe query returned 195 open solicitations:
  https://data.cityofnewyork.us/resource/dg92-zbpx.json?$where=due_date>'<today>T00:00:00' AND type_of_notice_description='Solicitation'&$order=due_date&$limit=500
data.cityofnewyork.us robots.txt is the standard Socrata file (browse/
catalog query paths only); the SODA resource API is NOT disallowed.
The a856-cityrecord.nyc.gov detail pages are also public (robots.txt 404
there) and are the row URL: /RequestDetail/<request_id>.
UNFILTERED within the Solicitation notice type: award/meeting/hearing
notices in the same dataset are NOT solicitations and are out of this
reader's query by design (they are not open tenders).
DueDate/start_date are floating local timestamps (New York local time;
verified against the live feed 2026-12-09 — values carry no offset).
Since 2026-12-09 (#45) closes carries the America/New_York UTC offset
via _common.zoned_iso, so build_list's still-open rule sheds at the
true instant instead of reading the wall time as UTC.
contract_amount is in USD when present.
"""
from __future__ import annotations
import json
from _common import row_base, zoned_iso

DETAIL_BASE = "https://a856-cityrecord.nyc.gov/RequestDetail/"

def parse_nyc_crol(json_text: str) -> list[dict]:
    tenders, seen = [], set()
    for r in json.loads(json_text or "[]"):
        req = str(r.get("request_id") or "").strip()
        if not req or req in seen:
            continue
        seen.add(req)
        agency = (r.get("agency_name") or "").strip()
        pin = (r.get("pin") or "").strip()
        desc_parts = [r.get("additional_description_1") or "", r.get("additional_description_2") or "",
                      r.get("additional_description_3") or ""]
        contact = {}
        if r.get("contact_name"): contact["name"] = r["contact_name"]
        if r.get("email"): contact["email"] = r["email"]
        if r.get("contact_phone"): contact["phone"] = r["contact_phone"]
        amount = r.get("contract_amount")
        tenders.append(row_base(
            id="nyc-crol:" + req, source="nyc-crol",
            title=(r.get("short_title") or "").strip(),
            reference=pin or req, solicitation=pin or req,
            buyer=("City of New York — " + agency) if agency else "City of New York",
            buyerRegion="New York", regions=["New York"], stateCode="NY",
            noticeType=(r.get("type_of_notice_description") or "Solicitation").strip(),
            method=(r.get("selection_method_description") or "").strip(),
            selection=(r.get("selection_method_description") or "").strip(),
            opportunityRegions=["New York"],
            commodities=[(r.get("category_description") or "").strip()] if r.get("category_description") else [],
            published=(r.get("start_date") or "")[:19],
            closes=(zoned_iso((r.get("due_date") or "")[:19], "America/New_York")
                    if "T" in (r.get("due_date") or "") else (r.get("due_date") or "")[:19]),
            estimatedValue=("USD " + str(amount)) if amount not in (None, "", 0, "0") else "n/a",
            contact=contact,
            url=DETAIL_BASE + req,
            documents=[r["document_links"]["url"]] if isinstance(r.get("document_links"), dict) and r["document_links"].get("url") else [],
            description=" ".join(p for p in desc_parts if p)[:600]))
    return tenders
