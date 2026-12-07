# -*- coding: utf-8 -*-
"""Chicago city eProcurement Active Solicitations -> rows.

Public list: https://webapps1.chicago.gov/vcsearch/prtf/solicitations
(HTTP 200, static HTML table, verified 2026-12-06). webapps1.chicago.gov
robots.txt is an empty file (0 bytes — no disallow). Chicago's Socrata
portal carries NO solicitation dataset (catalog search "solicitation"
returned only unrelated innovation-zone/ACS datasets), so HTML is the read.
Columns: Agency | Procurement Type | Specification # | Contract Name
(prefixed "<spec#>: ") | Status | Category | Response Due Date | Details.
CITY rows carry the spec # in its own cell and Status ACTIVE; CTA rows
leave the spec cell empty and embed the number at the head of the
Contract Name (e.g. "B25OP80046-..."), with Status OPEN. The reader
handles both shapes, emits every row, and keeps the status in
description so the caller can cut. Due dates print no time -> date only.
"""
from __future__ import annotations
import re
from _common import cells, rows, row_base, text

LIST_URL = "https://webapps1.chicago.gov/vcsearch/prtf/solicitations"
BASE = "https://webapps1.chicago.gov"

def _iso(mdy: str) -> str:
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", mdy or "")
    return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else ""

def parse_chicago(html_text: str) -> list[dict]:
    tenders, seen = [], set()
    for r in rows(html_text):
        c = cells(r)
        if len(c) < 7 or c[0] in ("Agency", ""):
            continue
        agency, ptype, spec, name, status, category, due = c[0], c[1], c[2], c[3], c[4], c[5], c[6]
        title = name
        if spec:
            title = re.sub(r"^" + re.escape(spec) + r":\s*", "", name)
        else:
            m = re.match(r"^([A-Z]{1,3}\d[A-Z0-9]*\d)\s*[–—-]?\s*", name)
            if not m:
                continue
            spec = m.group(1).rstrip("-")
            title = name[m.end():] or name
        if spec in seen:
            continue
        seen.add(spec)
        link = re.search(r'href="([^"]+)"', r)
        tenders.append(row_base(
            id="chicago:" + spec, source="chicago",
            title=title, reference=spec, solicitation=spec,
            buyer="City of Chicago" if agency == "CITY" else agency,
            buyerRegion="Illinois", regions=["Illinois"], stateCode="IL",
            noticeType=ptype, method=ptype,
            opportunityRegions=["Illinois"],
            commodities=[category] if category else [],
            closes=_iso(due),
            url=(BASE + link.group(1)) if link and link.group(1).startswith("/") else LIST_URL,
            description=f"Agency: {agency}; status: {status}; category: {category}; procurement type: {ptype}."))
    return tenders
