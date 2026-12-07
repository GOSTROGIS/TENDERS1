# -*- coding: utf-8 -*-
"""Connecticut CTsource Bid Board (Proactis WebProcure) -> TENDERS1 rows.

The board at portal.ct.gov/das/ctsource/bidboard is an Angular shell whose
public JSON backend was reverse-read from its own bundles (2026-12-06):

  1. GET https://webprocure.proactiscloud.com/wp-web-public/en/resource/?eboId=51
     -> {"apiBaseURL": "https://webprocure.proactiscloud.com/wp-full-text-search", ...}
     (eboId 51 = State of Connecticut, from the board's ?customerid=51.)
  2. GET {apiBaseURL}/search/sols?customerid=51&q=*&from=<offset>&sort=r
         &f=ps%3DOpen&oids=
     -> {"hits": 185, "records": [ ...10 per page... ]}
     "hits" is the SEARCH ENGINE'S OWN total for the Open-status facet
     (ps=Open is the board's Status facet; without it the same endpoint
     returns every status incl. awarded/cancelled, hits capped at 10000).
     Page size is 10; page N uses from=(N-1)*10.

Record field notes (verified on the Open page-1 fixture):
  bidNumber (solicitation #), title, description, ctBidstatus.publicStatus
  ("Open"), ownerOrg.name (buyer), startDate (ms epoch, published),
  openDate (ms epoch — the bid opening/response deadline; collabEndDate is
  the earlier collaboration/Q&A end and is NOT the close), bidContacts,
  bidHeaderCats / bidItems (commodity structure, often empty on list rows),
  bidDocs. Detail/documents: GET {apiBaseURL}/soldetail?... and
  /wp-solicitation/public/bid/<bidid>/qna exist in the same API family.

robots: portal.ct.gov/robots.txt allows / generally (search-result paths
disallowed, the DAS pages are not); webprocure.proactiscloud.com serves
the public board explicitly for anonymous access per the DAS Bid Board
User Guide ("provides public access").

UNFILTERED within Open: grants/RFAs and every bid type are rows.
Epoch ms are UTC; converted to America/New_York ISO below.
"""
from __future__ import annotations

import datetime
import json
import re
from zoneinfo import ZoneInfo

CTSOURCE_RESOURCE = "https://webprocure.proactiscloud.com/wp-web-public/en/resource/?eboId=51"
CTSOURCE_API_BASE = "https://webprocure.proactiscloud.com/wp-full-text-search"
CTSOURCE_SEARCH = (CTSOURCE_API_BASE + "/search/sols?customerid=51&q=*"
                   "&from={offset}&sort=r&f=ps%3DOpen&oids=")
CTSOURCE_BOARD = "https://webprocure.proactiscloud.com/wp-web-public/#/bidboard/bid/{bidid}?customerid=51"
CT_CUSTOMER_ID = 51
PAGE_SIZE = 10
_ET = ZoneInfo("America/New_York")

# WebProcure bidType ids seen on CTsource; unknown ids stay numeric text.
_BID_TYPES = {1: "Solicitation"}


def _iso(ms) -> str:
    if not isinstance(ms, (int, float)) or not ms:
        return ""
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).astimezone(_ET).isoformat()


def ctsource_reported_total(text: str) -> int | None:
    try:
        return int(json.loads(text)["hits"])
    except Exception:
        return None


def parse_ctsource(text: str) -> list[dict]:
    try:
        data = json.loads(text)
    except Exception:
        return []
    tenders = []
    seen = set()
    for r in data.get("records", []):
        reference = (r.get("bidNumber") or "").strip()
        bidid = r.get("bidid")
        if not reference or reference in seen:
            continue
        seen.add(reference)
        owner = r.get("ownerOrg") or r.get("creatorOrg") or {}
        contacts = []
        for c in r.get("bidContacts") or []:
            name = " ".join(x for x in [c.get("firstName"), c.get("lastName")] if x).strip()
            contacts.append({"name": name, "email": c.get("email") or "",
                             "phone": c.get("phone") or ""})
        commodities = []
        for cat in r.get("bidHeaderCats") or []:
            label = cat.get("catName") or cat.get("name") or ""
            if label:
                commodities.append(label)
        tenders.append({
            "id": "ctsource:" + reference,
            "source": "ctsource",
            "country": "US",
            "title": (r.get("title") or "").strip(),
            "reference": reference,
            "solicitation": reference,
            "buyer": owner.get("name", ""),
            "buyerRegion": "Connecticut",
            "regions": ["Connecticut"],
            "stateCode": "CT",
            "noticeType": _BID_TYPES.get(r.get("bidType"), str(r.get("bidType") or "")),
            "method": "",
            "selection": "",
            "tradeAgreements": [],
            "opportunityRegions": ["Connecticut"],
            "commodities": commodities,
            "published": _iso(r.get("startDate")),
            "closes": _iso(r.get("openDate")),
            "estimatedValue": ("USD " + str(r["estimatedTotal"])) if r.get("estimatedTotal") else "n/a",
            "contact": contacts[0] if contacts else {},
            "url": CTSOURCE_BOARD.format(bidid=bidid) if bidid else
                   "https://portal.ct.gov/das/ctsource/bidboard",
            "documents": [d.get("title") or d.get("docName") or "" for d in (r.get("bidDocs") or [])][:12],
            "description": re.sub(r"<[^>]+>", " ", r.get("description") or "")[:2400].strip(),
            "mentions": [],
        })
    return tenders
