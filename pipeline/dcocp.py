# -*- coding: utf-8 -*-
"""District of Columbia OCP Contracts & Procurement Transparency Portal
(contracts.ocp.dc.gov) -> TENDERS1 rows.

The portal is an Angular SPA with a public JSON API on the same origin
(reverse-read from its own bundles, 2026-12-06; no robots.txt is served —
the /robots.txt path returns the SPA shell, i.e. no Disallow rules):

  Search: POST https://contracts.ocp.dc.gov/api/solicitations/search
          Content-Type: application/json
          body {"FilterBy":[{"id":0,"name":"Status","value":"Open"}],
                "OrderBy":[]}
          -> {"results":[{solicitationNumber, title, agencyNames[],
                           marketType ("Open" | "Set Aside"),
                           closingDate "M/D/YYYY", closingTime "2:00 PM",
                           specialist {name, email, phone}}],
              "filters":[...], "ordering":[...]}
          Status=Open is the portal's own default search criterion. The
          response carries NO total field — len(results) is the count
          (24 on 2026-12-06). A bare {} body times out and
          {"FilterBy":[],"OrderBy":[]} returns HTTP 500; the FilterBy
          item shape {id, name, value} is required.
  Detail: GET https://contracts.ocp.dc.gov/api/solicitations/details?id=<SolicitationNumber>
          -> adds status, solicitationType, synopsis, openDate,
             contractingOfficer, documents[], and commodities[] with
             NIGP codes in 7-digit extended form
             (e.g. "6150000 OFFICE SUPPLIES, GENERAL").
  Reference list: GET /api/solicitations/titles (all titles, JSON array).

Public detail-page URL pattern (from the census):
  https://contracts.ocp.dc.gov/solicitations/details?id=<SolicitationNumber>

UNFILTERED within Open: "Set Aside" (CBE) market-type rows are included —
marketType is kept on the row as the set-aside signal for classify.py.
Times are Eastern; closingDate+closingTime are combined with -05:00
(EST; the portal does not state an offset per row).
"""
from __future__ import annotations

import datetime
import json
import re

DCOCP_SEARCH = "https://contracts.ocp.dc.gov/api/solicitations/search"
DCOCP_SEARCH_BODY = {"FilterBy": [{"id": 0, "name": "Status", "value": "Open"}], "OrderBy": []}
DCOCP_DETAIL = "https://contracts.ocp.dc.gov/api/solicitations/details?id={solicitation}"
DCOCP_TITLES = "https://contracts.ocp.dc.gov/api/solicitations/titles"
DCOCP_PAGE = "https://contracts.ocp.dc.gov/solicitations/details?id={solicitation}"


def _closes(date_raw: str, time_raw: str) -> str:
    m = re.match(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})", date_raw or "")
    if not m:
        return ""
    out = "%04d-%02d-%02d" % (int(m.group(3)), int(m.group(1)), int(m.group(2)))
    t = re.match(r"\s*(\d{1,2}):(\d{2})\s*([AP]M)", time_raw or "")
    if t:
        hour = int(t.group(1)) % 12 + (12 if t.group(3) == "PM" else 0)
        out += "T%02d:%s:00-05:00" % (hour, t.group(2))
    return out


def _clean(raw: str) -> str:
    # The API embeds U+001A separator characters inside at least one
    # solicitation number (raw "DCKA\x1a2027\x1aQ\x1a0018"); strip control
    # characters rather than guessing a display separator.
    return re.sub(r"[\x00-\x1f\x7f]", "", raw or "").strip()


def _row(r: dict) -> dict:
    reference = _clean(r.get("solicitationNumber") or "")
    specialist = r.get("specialist") or r.get("contractingOfficer") or {}
    contact = {}
    if specialist.get("name"):
        contact["name"] = specialist["name"]
    if specialist.get("email"):
        contact["email"] = specialist["email"]
    if (specialist.get("phone") or "").strip():
        contact["phone"] = specialist["phone"].strip()
    return {
        "id": "dcocp:" + reference,
        "source": "dcocp",
        "country": "US",
        "title": re.sub(r"\s+", " ", r.get("title") or "").strip(),
        "reference": reference,
        "solicitation": reference,
        "buyer": "; ".join(r.get("agencyNames") or []),
        "buyerRegion": "District of Columbia",
        "regions": ["District of Columbia"],
        "stateCode": "DC",
        "noticeType": r.get("solicitationType") or "",
        "method": r.get("marketType", ""),
        "selection": "",
        "tradeAgreements": [],
        "opportunityRegions": ["District of Columbia"],
        "commodities": list(r.get("commodities") or []),
        "published": r.get("openDate", ""),
        "closes": _closes(r.get("closingDate", ""), r.get("closingTime", "")),
        "contact": contact,
        "url": DCOCP_PAGE.format(solicitation=reference),
        "documents": [d.get("name") or d.get("title") or str(d) for d in (r.get("documents") or [])][:12],
        "description": (r.get("synopsis") or "")[:2400],
        "mentions": ["CBE set-aside (marketType=Set Aside)"] if r.get("marketType") == "Set Aside" else [],
    }


def parse_dcocp_search(text: str) -> list[dict]:
    try:
        data = json.loads(text)
    except Exception:
        return []
    return [_row(r) for r in data.get("results", []) if (r.get("solicitationNumber") or "").strip()]


def parse_dcocp_detail(text: str) -> dict:
    """One detail response -> a full row (superset of the search row)."""
    try:
        data = json.loads(text)
    except Exception:
        return {}
    return _row(data) if data.get("solicitationNumber") else {}
