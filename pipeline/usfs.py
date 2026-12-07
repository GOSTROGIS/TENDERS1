# -*- coding: utf-8 -*-
"""US Forest Service per-forest Timber Sales pages -> rows.

Pattern (uniform, census §8.1): https://www.fs.usda.gov/r<NN>/<forest>/forest-products/timber-sales
robots.txt disallows /admin/, /search/, /user/* etc. — the timber-sales path
is NOT disallowed. Table: Current Advertisements | Bid Opening Date/Time |
Remarks, sale name linking to a per-sale page. The table is a rolling list
that RETAINS past sales (Chippewa probe 2026-12-06: 20 rows, latest bid
opening Nov 18, 2026 — all in the past at probe time), so the caller must
drop rows whose bid opening has passed; the parser emits all rows with the
parsed date. Dates look like "November 18th, 2026;  2:00 pm" (forest-local
time, timezone not printed -> closes is date+time with no offset, never a
guessed zone). Forest/region come from the URL the caller fetched.
"""
from __future__ import annotations
import re
from _common import cells, rows, row_base, text

MONTHS = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])}

def _closes(s: str) -> str:
    m = re.search(r"(\w+)\s+(\d{1,2})(?:st|nd|rd|th),\s*(\d{4});?\s*(\d{1,2}):(\d{2})\s*([ap]m)?", s or "", re.I)
    if not m or m.group(1).capitalize() not in MONTHS: return ""
    hh = int(m.group(4)) % 12 + (12 if (m.group(6) or "").lower() == "pm" else 0)
    return f"{m.group(3)}-{MONTHS[m.group(1).capitalize()]:02d}-{int(m.group(2)):02d}T{hh:02d}:{m.group(5)}:00"

def parse_usfs(html_text: str, page_url: str) -> list[dict]:
    tenders, seen = [], set()
    fm = re.search(r"/(r\d{2})/([^/]+)/forest-products/timber-sales", page_url or "")
    region, forest = (fm.group(1), fm.group(2)) if fm else ("", "")
    for r in rows(html_text):
        c = cells(r)
        if len(c) < 2 or not _closes(c[1] if len(c) > 1 else ""): continue
        name = c[0]
        if name in seen: continue
        seen.add(name)
        link = re.search(r'href="([^"]+)"', r)
        remarks = c[2] if len(c) > 2 else ""
        tenders.append(row_base(
            id=f"usfs:{forest}:{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}",
            source="usfs", title=f"USFS Timber Sale — {name} ({forest})",
            reference="", solicitation="",
            buyer=f"USDA Forest Service — {forest} National Forest ({region})",
            buyerRegion="", regions=[], stateCode="",
            noticeType="Timber sale", method="Auction", commodities=["Timber sale"],
            closes=_closes(c[1]), url=("https://www.fs.usda.gov" + link.group(1)) if link and link.group(1).startswith("/") else page_url,
            description=(f"Bid opening: {c[1]}. " + remarks)[:600]))
    return tenders
