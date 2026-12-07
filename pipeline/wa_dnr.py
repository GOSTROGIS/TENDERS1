# -*- coding: utf-8 -*-
"""Washington DNR upcoming timber auctions -> rows.

Public list: https://dnr.wa.gov/product-sales-and-leasing/timber-sales/timber-auction-packets/upcoming-timber-auctions
robots.txt (dnr.wa.gov, Drupal defaults) disallows /admin/, /search/,
/user/* etc. — the timber-auction path is NOT disallowed.
Table columns (td order): Auction Date | County | Region | Agree# | FSC |
SFI | Sale Name | Volume (MBF) | Value | Notes. The page carries several
monthly tables (e.g. December #1090, January #1091); every data row on the
page is a row here (UNFILTERED). Value is the appraised value -> estimatedValue.
Closes = auction date (no time printed on this table -> date only).
"""
from __future__ import annotations
import re
from _common import cells, rows, row_base

LIST_URL = "https://dnr.wa.gov/product-sales-and-leasing/timber-sales/timber-auction-packets/upcoming-timber-auctions"

def _iso(mdy: str) -> str:
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", mdy or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""

def parse_wa_dnr(html_text: str) -> list[dict]:
    tenders, seen = [], set()
    for r in rows(html_text):
        c = cells(r)
        if len(c) < 9 or not re.match(r"\d{1,2}/\d{1,2}/\d{4}", c[0]): continue
        date, county, region, agree = c[0], c[1], c[2], c[3]
        if agree in seen: continue
        seen.add(agree)
        name, volume, value = c[6], c[7], c[8]
        notes = c[9] if len(c) > 9 else ""
        certs = [x for x, f in (("FSC", c[4]), ("SFI", c[5])) if f.upper() == "X"]
        tenders.append(row_base(
            id="wa-dnr:" + agree, source="wa-dnr", title=f"WA DNR Timber Sale {name} (Agree# {agree})",
            reference=agree, solicitation=agree,
            buyer="Washington State Department of Natural Resources",
            buyerRegion="Washington", regions=["Washington"], stateCode="WA",
            noticeType="Timber auction", method="Auction",
            opportunityRegions=["Washington"], commodities=["Timber sale"],
            closes=_iso(date),
            estimatedValue=("USD " + value.replace("$", "").replace(",", "")) if value.startswith("$") else "n/a",
            url=LIST_URL,
            description=f"Auction {_iso(date)}; county: {county}; DNR region: {region}; volume: {volume} MBF; appraised value: {value}." + (f" Certifications: {', '.join(certs)}." if certs else "") + (f" Notes: {notes}" if notes else "")))
    return tenders
