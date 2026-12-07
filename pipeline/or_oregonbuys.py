# -*- coding: utf-8 -*-
"""OregonBuys (Periscope BuySpeed Online) open bids -> TENDERS1 rows.

Probed 2026-12-06 (see EVIDENCE.md): the anonymous open-bids view
/bso/view/search/external/advancedSearchBid.xhtml?openBids=true returned
HTTP 200 with a PrimeFaces data table paginating "1-25 of 157" — the
portal's own total for this view is 157 (status column reads "Sent" on
the public rows; the view itself is the open-bids view). Detail pages
/bso/external/bidDetail.sda?docId=...&external=true are public (200) and
carry line items with NIGP codes (detail enrichment, not probed parsed
here beyond one 200 read). Pagination beyond page 1 is a JSF postback —
see EVIDENCE.md blockers. robots.txt on oregonbuys.gov did not return a
rules file in this probe (request hung / no body captured).
UNFILTERED: every row in the open-bids view.
"""
from __future__ import annotations

import html
import re

OREGONBUYS_BASE = "https://oregonbuys.gov"
OREGONBUYS_LIST = (OREGONBUYS_BASE + "/bso/view/search/external/"
                   "advancedSearchBid.xhtml?openBids=true")
OREGONBUYS_DETAIL = OREGONBUYS_BASE + "/bso/external/bidDetail.sda?docId={ref}&external=true&parentUrl=close"
DESCRIPTION_LIMIT = 2400


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def parse_oregonbuys(text: str) -> list[dict]:
    """Parse the server-rendered first page of the open-bids table.

    Row cell order (verified on the captured page): bid # (link), hidden
    duplicate, organization, (blank), (hidden), buyer name, description,
    bid opening date, awarded vendor(s), status, alternate id.
    """
    tenders = []
    seen = set()
    body = re.search(r'<tbody id="bidSearchResultsForm:bidResultId_data".*?</tbody>',
                     text or "", re.S)
    if not body:
        return tenders
    for row_html in re.findall(r"<tr[^>]*>(.*?)</tr>", body.group(0), re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row_html, re.S)
        if len(cells) < 10:
            continue
        link = re.search(r'bidDetail\.sda\?docId=([^"&]+)', cells[0])
        reference = _text(cells[0])
        if not reference or reference in seen:
            continue
        seen.add(reference)
        tenders.append({
            "id": "or-oregonbuys:" + reference,
            "source": "or-oregonbuys",
            "country": "US",
            "title": _text(cells[6]),
            "reference": reference,
            "solicitation": _text(cells[10]) if len(cells) > 10 and _text(cells[10]) else reference,
            "buyer": _text(cells[2]),
            "buyerRegion": "Oregon",
            "regions": ["Oregon"],
            "stateCode": "OR",
            "noticeType": "",
            "method": "",
            "selection": "",
            "tradeAgreements": [],
            "opportunityRegions": ["Oregon"],
            "commodities": [],
            "published": "",
            "closes": _text(cells[7]),
            "contact": {"name": _text(cells[5]), "email": "", "phone": ""},
            "url": OREGONBUYS_DETAIL.format(ref=link.group(1)) if link else OREGONBUYS_LIST,
            "documents": [],
            "description": _text(cells[6])[:DESCRIPTION_LIMIT],
            "mentions": [],
        })
    return tenders
