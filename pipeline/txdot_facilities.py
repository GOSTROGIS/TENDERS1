# -*- coding: utf-8 -*-
"""DOT lettings representative reader: TxDOT facilities projects letting.

DOT lettings family verdict (2026-12-06 probe): the Bid Express / Bidx
platform itself (www.bidx.com -> infotechinc.com marketing page; robots
disallows only /*/apparentbids and /*/planholders) runs on paid Infotech
accounts — the buildable public read is per-DOT letting pages, exactly as
both censuses said. This module is the pattern reader for one such page:
  https://www.txdot.gov/business/suppliers-vendors/facilities-projects-letting.html
(HTTP 200, static HTML table; txdot.gov/robots.txt returned the site's
404 page — no robots file, no disallow signal.)
Columns: Let date | District | Project ID | Description | Status |
Contractor | Address | Bid amount | O/U $.
ROLLING LIST: the table keeps Awarded / Not Awarded rows next to Pending
ones (91 rows at probe, incl. let dates in the past). The reader emits
all rows with Status in description; ingest must keep only open rows
(Status Pending and let date >= today) — never publish as-is.
Let dates print M/D/YY with no time -> closes is date only.
"""
from __future__ import annotations
import re
from _common import cells, rows, row_base

LIST_URL = "https://www.txdot.gov/business/suppliers-vendors/facilities-projects-letting.html"

def _iso(mdy: str) -> str:
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{2,4})", mdy or "")
    if not m:
        return ""
    y = int(m.group(3))
    if y < 100: y += 2000
    return f"{y}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"

def parse_txdot_facilities(html_text: str) -> list[dict]:
    tenders, seen = [], set()
    for r in rows(html_text):
        c = cells(r)
        if len(c) < 5 or not re.match(r"\d{1,2}/\d{1,2}/\d{2}", c[0]):
            continue
        let_date, district, pid, desc, status = c[0], c[1], c[2], c[3], c[4]
        if pid in seen:
            continue
        seen.add(pid)
        amount = c[7] if len(c) > 7 else ""
        tenders.append(row_base(
            id="txdot-facilities:" + pid, source="txdot-facilities",
            title=desc, reference=pid, solicitation=pid,
            buyer="Texas Department of Transportation",
            buyerRegion="Texas", regions=["Texas"], stateCode="TX",
            noticeType="DOT letting (facilities)", method="Letting",
            opportunityRegions=["Texas"],
            commodities=["Transportation facilities construction"],
            closes=_iso(let_date),
            estimatedValue=("USD " + amount.replace("$", "").replace(",", "")) if amount.startswith("$") else "n/a",
            url=LIST_URL,
            description=f"Let date: {let_date}; district: {district}; status: {status}."))
    return tenders
