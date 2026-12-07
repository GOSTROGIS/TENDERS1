# -*- coding: utf-8 -*-
"""Cherokee Nation bids (cherokeebids.org) -> rows.

Public list: https://www.cherokeebids.org/websiteadmin/Procurement/Index/Size/10/Page/1
(robots.txt: 404 — no disallow). Table columns: Id | Title | Description |
OpenDate | CloseDate | Status | View/Print. Buyer is NOT a column: it is the
entity named in the title/description (Cherokee Nation / Cherokee Nation
Entertainment / Cherokee Nation Businesses / Housing Authority of the
Cherokee Nation ...), so buyer defaults to "Cherokee Nation" and the entity
text stays in title+description for the tagging layer. Only Status=Active
rows are open; the parser keeps every row it is handed and records status in
description — the caller pages Size/10/Page/N. TERO Indian preference
applies (census §7.1) -> mentions flag. Detail page per row:
 /WebsiteAdmin/Procurement/Details/<Id> (carries the posting PDF).
Dates are MM/DD/YYYY, no time on the list (HACN PDFs state 5:00 PM) -> closes
is date-only, never a guessed time.
"""
from __future__ import annotations
import re
from _common import cells, rows, row_base, text

LIST_URL = "https://www.cherokeebids.org/websiteadmin/Procurement/Index/Size/10/Page/{page}"
BASE = "https://www.cherokeebids.org"

def _iso(mdy: str) -> str:
    m = re.match(r"(\d{2})/(\d{2})/(\d{4})", mdy or "")
    return f"{m.group(3)}-{m.group(1)}-{m.group(2)}" if m else ""

def parse_cherokee(html_text: str) -> list[dict]:
    tenders, seen = [], set()
    for r in rows(html_text):
        c = cells(r)
        if len(c) < 7 or not re.fullmatch(r"\d{6}", c[1] if len(c) > 1 else ""):
            continue
        pid, title, desc, opened, closes, status = c[1], c[2], c[3], c[4], c[5], c[6]
        if pid in seen: continue
        seen.add(pid)
        detail = re.search(r'href="(/WebsiteAdmin/Procurement/Details/' + pid + r')"', r)
        tenders.append(row_base(
            id="cherokee:" + pid, source="cherokee", title=title, reference=pid,
            solicitation=pid, buyer="Cherokee Nation", buyerRegion="Oklahoma",
            regions=["Oklahoma"], stateCode="OK", noticeType="Solicitation",
            method="", published=_iso(opened), closes=_iso(closes),
            url=(BASE + detail.group(1)) if detail else LIST_URL.format(page=1),
            description=(desc + f" [Status: {status}]")[:600],
            mentions=["TERO Indian preference"]))
    return tenders
