# -*- coding: utf-8 -*-
"""Georgia Procurement Registry (GPR) -> TENDERS1 rows.

Probed 2026-12-06 (see EVIDENCE.md): the public search page at
pur.doas.ga.gov/gpr/ is a jQuery DataTables server-side table fed by
POST /gpr/eventSearch (form-encoded DataTables params + eventStatus).
With eventStatus=OPEN it returned recordsTotal=491 (the portal's own
count). Detail pages /gpr/eventDetails?eSourceNumber=...&sourceSystemType=
gpr20 are server-rendered and public: buyer contact, full description and
the NIGP code table. robots.txt on pur.doas.ga.gov is a 404 page
(no rules). UNFILTERED: every event the source itself marks Open.
"""
from __future__ import annotations

import html
import json
import re

GPR_BASE = "https://pur.doas.ga.gov/gpr"
GPR_LIST = GPR_BASE + "/"
GPR_SEARCH = GPR_BASE + "/eventSearch"
# POST body (form-encoded): DataTables draw/start/length/order/search +
# columns[0..7] definitions + responseType=&eventStatus=OPEN&eventIdTitle=
# &govType=&govEntity=&catType=&eventProcessType=&dateRangeType=
# &rangeStartDate=&rangeEndDate=&isReset=false&persisted=false
# &refreshSearchData=false  (full working param set in EVIDENCE.md probe)
GPR_DETAIL = GPR_BASE + "/eventDetails?eSourceNumber={ref}&sourceSystemType={src}"
DESCRIPTION_LIMIT = 2400


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def parse_gpr(text: str) -> list[dict]:
    """Parse one eventSearch JSON response (eventStatus=OPEN) into rows."""
    data = json.loads(text)
    tenders = []
    for row in data.get("data", []):
        if row.get("status") != "Open":
            continue
        reference = row.get("esourceNumber") or ""
        tenders.append({
            "id": "ga-gpr:" + reference,
            "source": "ga-gpr",
            "country": "US",
            "title": row.get("title") or "",
            "reference": reference,
            "solicitation": reference,
            "buyer": row.get("agencyName") or "",
            "buyerRegion": "Georgia",
            "regions": ["Georgia"],
            "stateCode": "GA",
            "noticeType": row.get("bidProcessType") or "",
            "method": "",
            "selection": "",
            "tradeAgreements": [],
            "opportunityRegions": ["Georgia"],
            "commodities": [],
            "published": row.get("postingDate") or "",
            "closes": row.get("closingDate") or "",
            "contact": {},
            "url": GPR_DETAIL.format(ref=row.get("esourceNumberKey") or reference,
                                     src=row.get("sourceId") or "gpr20"),
            "documents": [],
            "description": (row.get("esourceDescription") or "")[:DESCRIPTION_LIMIT],
            "mentions": [],
        })
    return tenders


def parse_gpr_detail(text: str) -> dict:
    """Enrichment fields from one public eventDetails page (plain text cues).

    Returns buyer contact, description and NIGP codes as printed on the
    page; anything not present is 'n/a'/empty, never guessed.
    """
    plain = _text(text)
    contact = {}
    m = re.search(r"Buyer Contact:\s*(.+?)\s+([\w.+-]+@[\w-]+\.[\w.]+)\s+(\d{7,})", plain)
    if m:
        contact = {"name": m.group(1), "email": m.group(2), "phone": m.group(3)}
    desc = ""
    m = re.search(r"Description\s+(.+?)(?:\s+NIGP Codes|\s+Conference|$)", plain, re.S)
    if m:
        desc = m.group(1)[:DESCRIPTION_LIMIT]
    nigp = []
    m = re.search(r"NIGP Codes\s+Code\s+Description\s+(.+?)(?:\s+Conference|$)", plain, re.S)
    if m:
        nigp = [c + " " + d.strip() for c, d in
                re.findall(r"\b(\d{5})\s+(.+?)(?=\s+\d{5}\s+|\s*$)", m.group(1))]
    return {"contact": contact, "description": desc, "commodities": nigp}
