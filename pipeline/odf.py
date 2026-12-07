# -*- coding: utf-8 -*-
"""Oregon Dept. of Forestry timber sale prospectuses -> rows.

Public list: https://apps.odf.oregon.gov/Divisions/management/asset_management/prospectus.asp
(robots.txt on apps.odf.oregon.gov: 404 — no disallow.)
Table columns: District | Sale Name | Sale Number | Bid Opening (M/D/YYYY) |
Documents (Notice/Bid/T&E, Contract Body, Exhibit A, Other Exhibits,
Attachments — relative links under .../Prospectus/). The list is a rolling
FY list, NOT open-only: probe 2026-12-06 parsed 166 data rows and ZERO had a
bid-opening date >= the probe date, so at ingest the caller must drop rows
whose bid opening has passed (parser emits all + date; never relabels past
sales as open). Sale number pattern: <DIST>-341-<FY>-W<#####>-<##> (incl.
GNA federal sales).
"""
from __future__ import annotations
import re, urllib.parse
from _common import cells, rows, row_base

LIST_URL = "https://apps.odf.oregon.gov/Divisions/management/asset_management/prospectus.asp"
BASE = "https://apps.odf.oregon.gov/Divisions/management/asset_management/"

def _iso(mdy: str) -> str:
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", mdy or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""

def parse_odf(html_text: str) -> list[dict]:
    tenders, seen = [], set()
    for r in rows(html_text):
        c = cells(r)
        if len(c) < 5 or not re.match(r"[A-Z]{2}-\d{3}-\d{4}-", c[2] if len(c) > 2 else ""): continue
        district, name, number, opening = c[0], c[1], c[2], c[3]
        if number in seen: continue
        seen.add(number)
        docs = [{"name": txt, "url": urllib.parse.urljoin(BASE, href)}
                for href, txt in re.findall(r"href='([^']+)'[^>]*>([^<]+)</a>", r)]
        tenders.append(row_base(
            id="odf:" + number, source="odf", title=f"ODF Timber Sale {name} ({district})",
            reference=number, solicitation=number,
            buyer="Oregon Department of Forestry", buyerRegion="Oregon",
            regions=["Oregon"], stateCode="OR", noticeType="Timber sale",
            method="Auction", opportunityRegions=["Oregon"],
            commodities=["Timber sale"], closes=_iso(opening), url=LIST_URL,
            documents=docs,
            description=f"District: {district}; bid opening: {_iso(opening)}; sale documents on the prospectus page."))
    return tenders
