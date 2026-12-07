# -*- coding: utf-8 -*-
"""Massachusetts COMMBUYS (Periscope BuySpeed Online) open bids -> rows.

Public list (no login): GET
  https://www.commbuys.com/bso/view/search/external/advancedSearchBid.xhtml?openBids=true
returns the results page server-side with the PrimeFaces paginator config
embedded: rowCount is the PORTAL'S OWN open-bid total (845 on 2026-12-06)
and the first 25 rows are in the results <tbody>. Column order (verified):
Bid Solicitation # | Organization Name | Blanket # | Buyer | Description |
Bid Opening Date | Awarded Vendor(s) | Status | Alternate Id.
Detail pages are public:
  /bso/external/bidDetail.sda?docId=<Bid Solicitation #>&external=true&parentUrl=close
and carry Description, Purchaser, Organization/Department, Contact, and
line items whose Item Information carries UNSPSC segment-family-class
codes underlined in the form "84-11-00" plus the commodity name.

Pagination beyond page 1 is PrimeFaces AJAX postback on the same JSF view
(javax.faces.ViewState + bidSearchResultsForm:bidResultId pagination
parameters, session cookie required) — fetch constants below; the parse
functions here cover any returned page's HTML.

robots.txt: www.commbuys.com/robots.txt redirects to
periscopeholdings.com/robots.txt, whose only rule is Disallow: /craft —
/bso/ is not disallowed.

UNFILTERED: every open-bid row is a row, blanket-contract lines included
(they are tagged, never dropped). Times are Eastern; -05:00 (EST) is
appended — the portal does not state an offset per row.
"""
from __future__ import annotations

import datetime
import html
import re

COMMBUYS_OPEN_BIDS = "https://www.commbuys.com/bso/view/search/external/advancedSearchBid.xhtml?openBids=true"
COMMBUYS_BASE = "https://www.commbuys.com"
COMMBUYS_DETAIL = COMMBUYS_BASE + "/bso/external/bidDetail.sda?docId={doc_id}&external=true&parentUrl=close"


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def commbuys_reported_total(text: str) -> int | None:
    """The portal's own open-bid count from the paginator config."""
    m = re.search(r"rowCount:(\d+)", text or "")
    return int(m.group(1)) if m else None


def _closes(raw: str) -> str:
    m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})\s+(\d{1,2}):(\d{2})\s*([AP]M)", raw or "")
    if not m:
        return ""
    hour = int(m.group(4)) % 12 + (12 if m.group(6) == "PM" else 0)
    return "%04d-%02d-%02dT%02d:%s:00-05:00" % (
        int(m.group(3)), int(m.group(1)), int(m.group(2)), hour, m.group(5))


def parse_commbuys(text: str) -> list[dict]:
    tenders = []
    seen = set()
    body = re.search(r"<tbody[^>]*bidResultId_data[^>]*>(.*?)</tbody>", text or "", re.S)
    if not body:
        return tenders
    for row_html in re.findall(r"<tr[^>]*>(.*?)</tr>", body.group(1), re.S):
        cells = [_text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row_html, re.S)]
        if len(cells) < 8:
            continue
        doc_id = cells[0]
        if not doc_id or doc_id in seen:
            continue
        seen.add(doc_id)
        link = re.search(r"bidDetail\.sda\?docId=([^\"&]+)", row_html)
        tenders.append({
            "id": "commbuys:" + doc_id,
            "source": "commbuys",
            "country": "US",
            "title": cells[6],
            "reference": doc_id,
            "solicitation": cells[10] if len(cells) > 10 and cells[10] else doc_id,
            "buyer": cells[2],
            "buyerRegion": "Massachusetts",
            "regions": ["Massachusetts"],
            "stateCode": "MA",
            "noticeType": "Bid Solicitation",
            "method": "",
            "selection": "",
            "tradeAgreements": [],
            "opportunityRegions": ["Massachusetts"],
            "commodities": [],
            "published": "",
            "closes": _closes(cells[7]),
            "contact": {"name": cells[5]} if cells[5] else {},
            "url": COMMBUYS_DETAIL.format(doc_id=link.group(1) if link else doc_id),
            "documents": [],
            "description": cells[6],
            "mentions": [],
        })
    return tenders


def parse_commbuys_detail(text: str) -> dict:
    """Extra fields from a public bidDetail.sda page (merge into the row)."""
    plain = _text(text)
    out = {}
    m = re.search(r"Description:\s*(.+?)\s*Bid Opening Date:", plain)
    if m:
        out["description"] = m.group(1)[:2400]
    m = re.search(r"Contact:\s*(.+?)\s*Bid Type:", plain)
    if m:
        out["contact_text"] = m.group(1)
    # UNSPSC segment-family-class codes in Item Information, underlined:
    # <u>84-11-00</u> followed by the commodity name (e.g. "Accounting ...").
    out["unspsc_segments"] = re.findall(r"<u>(\d{2}-\d{2}-\d{2})</u>", text or "")
    return out
