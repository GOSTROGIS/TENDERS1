# -*- coding: utf-8 -*-
"""Virginia eVA / VBO (Virginia Business Opportunities) -> TENDERS1 rows.

Probed 2026-12-06 (see EVIDENCE.md): the public VBO list at
mvendor.cgieva.com/Vendor/public/AllOpportunities.jsp is a React/Solr app
backed by a public Solr proxy, solrconnect.jsp, on the same host. A plain
GET with q=status:Open returned numFound=507 (the portal's own count for
Open) — no account, no session data beyond cookies set by the list page.
robots.txt: eva.virginia.gov/robots.txt is a 404 page (no rules);
mvendor.cgieva.com/robots.txt returned HTTP 202 with an empty body
(no rules). UNFILTERED: every doc the source itself marks status=Open.

Update 2026-12-07: the AWS WAF challenge this VM hit at integration
time (2026-12-06) did not recur — the parent's browser pass verified
506/506 in-session and the endpoint then answered curl and the
pipeline fetcher from this VM. The harvest is wired as a live fetcher
(usa_state_portals1.fetch_va_eva): ONE rows=600 request with the
stable sort "closedate asc,id asc" and a field list of
shortdesc,id,agencyname,pubdate,closedate,status — with those fields
the docs carry no per-row detail URL, so rows link to the public list
(the PEI pattern). Timestamps stay UTC exactly as Solr returns them.
"""
from __future__ import annotations

import json

EVA_BASE = "https://mvendor.cgieva.com/Vendor/public"
EVA_LIST = EVA_BASE + "/AllOpportunities.jsp"
EVA_SOLR = EVA_BASE + "/solrconnect.jsp"
# Solr query the reader issues (cursor pagination in the app; start/rows
# paging works on the same endpoint): q=status:Open&wt=json&rows=100&start=N
EVA_OPEN_QUERY = "status:Open"
DESCRIPTION_LIMIT = 2400


def _detail_url(doc: dict) -> str:
    # IVDetails.jsp pattern is the one external readers cite for app=IV
    # notices (rfp_id_lot=externalid, rfp_id_round=version). Other apps'
    # detail JSPs were not verified in this probe, so fall back to the list.
    if doc.get("app") == "IV" and doc.get("externalid"):
        return (EVA_BASE + "/IVDetails.jsp?rfp_id_lot=" + str(doc["externalid"])
                + "&rfp_id_round=" + str(doc.get("version") or "0"))
    return EVA_LIST


def parse_eva(text: str) -> list[dict]:
    """Parse one solrconnect.jsp JSON response (q=status:Open) into rows."""
    data = json.loads(text)
    tenders = []
    for doc in data.get("response", {}).get("docs", []):
        if doc.get("status") != "Open":
            continue
        reference = doc.get("id") or ""
        commodities = list(doc.get("commlinedesc") or [])
        if doc.get("category"):
            commodities.append(doc["category"])
        description = doc.get("longdesc") or ""
        tenders.append({
            "id": "va-eva:" + reference,
            "source": "va-eva",
            "country": "US",
            "title": doc.get("shortdesc") or "",
            "reference": reference,
            "solicitation": reference,
            "buyer": doc.get("agencyname") or "",
            "buyerRegion": "Virginia",
            "regions": [doc["workloc"]] if doc.get("workloc") else ["Virginia"],
            "stateCode": "VA",
            "noticeType": doc.get("doccddesc") or doc.get("doccd") or "",
            "method": doc.get("doccd") or "",
            "selection": "",
            "tradeAgreements": [],
            "opportunityRegions": ["Virginia"],
            "commodities": commodities,
            "published": doc.get("pubdate") or "",
            "closes": doc.get("closedate") or "",
            "contact": {"name": doc.get("buyername") or "", "email": "", "phone": ""},
            "url": _detail_url(doc),
            "documents": [],
            "description": description[:DESCRIPTION_LIMIT],
            "mentions": [],
        })
    return tenders
