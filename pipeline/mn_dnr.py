# -*- coding: utf-8 -*-
"""Minnesota DNR Timber Sales Calendar -> rows (auction EVENTS).

Public app: https://webapps.dnr.state.mn.us/timber_sales_calendar/
(webapps host robots.txt: 404 — no disallow; www.dnr.state.mn.us robots does
not disallow this host/path.) The calendar returns a bare HTML table:
Date | Auction Type (Regular/Intermediate) | Status (Final / In Development /
Completed) | Sale Name (link to notice_of_sales/<id>) | Time | Location.
One row = one auction event covering many tracts (tract detail is behind the
notice link, kept in documents/url). Completed events are NOT open: callers
should keep only Final + In Development (the parser emits all rows and puts
status in description, mirroring cherokee.py; probe 2026-12-06: 67 events =
50 In Development / 12 Final / 5 Completed). Intermediate auctions are a
small-business set-aside (<=30 employees) -> mentions flag on those rows.
"""
from __future__ import annotations
import re
from _common import cells, rows, row_base

LIST_URL = "https://webapps.dnr.state.mn.us/timber_sales_calendar/"
MONTHS = {m: i + 1 for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}

def _iso(d: str) -> str:
    m = re.search(r"(\w{3})\.?\s+(\d{1,2}),\s*(\d{4})", d or "")
    if not m or m.group(1)[:3] not in MONTHS: return ""
    return f"{m.group(3)}-{MONTHS[m.group(1)[:3]]:02d}-{int(m.group(2)):02d}"

def parse_mn_dnr(html_text: str) -> list[dict]:
    tenders, seen = [], set()
    for r in rows(html_text):
        c = cells(r)
        if len(c) < 6 or not _iso(c[0]): continue
        link = re.search(r'href="(https://webapps\.dnr\.state\.mn\.us/timber_sales_calendar/notice_of_sales/\d+)"', r)
        # Only Final-status events carry a notice link in the probe (17/67);
        # In Development / Completed rows are linkless — key them by
        # date+type+name instead of dropping them.
        nid = link.group(1).rsplit("/", 1)[-1] if link else re.sub(r"[^a-z0-9]+", "-", (c[0] + " " + c[1] + " " + c[3]).lower()).strip("-")
        if nid in seen: continue
        seen.add(nid)
        date, atype, status, name, time_, loc = c[0], c[1], c[2], c[3], c[4], c[5]
        tenders.append(row_base(
            id="mn-dnr:" + nid, source="mn-dnr", title=f"MN DNR Timber Sale — {name}",
            reference=nid, solicitation=nid,
            buyer="Minnesota Department of Natural Resources — Forestry",
            buyerRegion="Minnesota", regions=["Minnesota"], stateCode="MN",
            noticeType="Timber auction", method="Auction",
            opportunityRegions=["Minnesota"], commodities=["Timber sale"],
            closes=_iso(date), url=link.group(1) if link else LIST_URL,
            description=f"Auction {_iso(date)} {time_}; type: {atype}; status: {status}; location: {loc}.",
            mentions=["Small-business set-aside (Intermediate auction, <=30 employees)"] if atype == "Intermediate" else []))
    return tenders
