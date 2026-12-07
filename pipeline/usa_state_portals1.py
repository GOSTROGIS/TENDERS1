# -*- coding: utf-8 -*-
"""Fetch glue for USA state-portal cluster 1 (VA, GA; TX/NC/OR noted).

Probed 2026-12-06 (see ~/workspace/tenders-expansion/usa-build/state1/
EVIDENCE.md):

  va-eva    Virginia eVA/VBO — public Solr proxy (solrconnect.jsp);
            q=status:Open is the source's own status field, numFound is
            the portal's own open total (507 at probe). start/rows paging.
            NOT wired at integration: the host now answers this VM with
            an AWS WAF challenge (HTTP 202, x-amzn-waf-action: challenge,
            empty body — measured 2026-12-06, hours after the successful
            probe). Parser + fetcher integrated and fixture-tested;
            harvest parked as WAF-blocked, browser lane is the route.
  ga-gpr    Georgia Procurement Registry — DataTables server-side POST
            to /gpr/eventSearch with eventStatus=OPEN; recordsTotal is
            the portal's own count (491 at probe). The endpoint is slow
            (one retry built in) and a minimal POST is a 400 — the full
            DataTables parameter set is required.
  tx-esbd   Texas ESBD — PARKED link-only: txsmartbuy.gov robots.txt is
            exactly "User-agent: * / Disallow: /" (verified 2026-12-06),
            covering the listing AND its CSV export. Not read.
  nc-evp    North Carolina eVP — BLOCKED (technical): the Power Pages
            grid endpoint never returned rows to plain fetch (404 GET /
            500 POST with token + cookies); the decoded view config is
            recorded in the registry so one live-browser capture of the
            real grid request unblocks it. Browser-lane queue.
  oregonbuys OregonBuys — BLOCKED-PARTIAL: page 1 public (25 of the
            portal-reported 157), pages 2-7 need a JSF/PrimeFaces
            ViewState postback not reproduced by plain fetch (same class
            as COMMBUYS). Parser integrated + fixture-tested; harvest
            NOT wired rather than publishing 25 of 157 as complete.
"""
from __future__ import annotations

import http.cookiejar
import json
import urllib.parse
import urllib.request

from ga_gpr import GPR_BASE, GPR_SEARCH, parse_gpr
from va_eva import EVA_SOLR, parse_eva

UA = {"User-Agent": "SlipCurve/1.0 (TENDERS1 local refresh)"}
# GPR browser-sniffs: a non-browser UA is redirected to /gpr/unsupported
# (measured 2026-12-06). Its fetcher presents a browser identity, the
# SlipCurve relay's reviewed per-entry precedent for such portals.
GPR_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/126.0 Safari/537.36"}


def _get(url: str, timeout: int = 120) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8-sig", errors="replace")


def fetch_va_eva(page_size: int = 100) -> tuple[list[dict], str]:
    rows, start, total = [], 0, None
    while total is None or len(rows) < total:
        q = urllib.parse.urlencode({"q": "status:Open", "wt": "json",
                                    "rows": page_size, "start": start,
                                    "sort": "closedate asc"})
        text = _get(EVA_SOLR + "?" + q)
        if total is None:
            total = int(json.loads(text)["response"]["numFound"])
        batch = parse_eva(text)
        if not batch and len(rows) < total:
            raise ValueError(f"VA eVA: page at start={start} parsed empty before numFound {total}")
        rows += batch
        start += page_size
    if len(rows) != total:
        raise ValueError(f"VA eVA: parsed {len(rows)} != numFound {total}")
    return rows, f"{len(rows)} rows, Solr numFound {total}"


_GPR_COLUMNS = ["electronicBid", "esourceNumber", "title", "agencyName",
                "postingDate", "closingDate", "endingIn", "status"]


def _gpr_params(draw: int, start: int, length: int) -> dict:
    params = {"draw": str(draw), "start": str(start), "length": str(length),
              "order[0][column]": "5", "order[0][dir]": "desc",
              "search[value]": "", "search[regex]": "false",
              "responseType": "", "eventStatus": "OPEN", "eventIdTitle": "",
              "govType": "", "govEntity": "", "catType": "", "eventProcessType": "",
              "dateRangeType": "", "rangeStartDate": "", "rangeEndDate": "",
              "isReset": "false", "persisted": "false", "refreshSearchData": "false"}
    for i, name in enumerate(_GPR_COLUMNS):
        params[f"columns[{i}][data]"] = name
        params[f"columns[{i}][name]"] = ""
        params[f"columns[{i}][searchable]"] = "true"
        params[f"columns[{i}][orderable]"] = "true"
        params[f"columns[{i}][search][value]"] = ""
        params[f"columns[{i}][search][regex]"] = "false"
    return params


def fetch_ga_gpr(page_size: int = 100) -> tuple[list[dict], str]:
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

    def _post(params: dict) -> str:
        body = urllib.parse.urlencode(params).encode()
        req = urllib.request.Request(GPR_SEARCH, data=body, headers={
            **GPR_UA, "Referer": GPR_BASE + "/",
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Requested-With": "XMLHttpRequest"})
        with opener.open(req, timeout=180) as resp:
            return resp.read().decode("utf-8-sig", errors="replace")

    with opener.open(urllib.request.Request(GPR_BASE + "/", headers=GPR_UA), timeout=120) as resp:
        resp.read()  # the search page sets the session the POST rides on
    rows, start, total = [], 0, None
    draw = 1
    while total is None or len(rows) < total:
        try:
            text = _post(_gpr_params(draw, start, page_size))
        except Exception:
            text = _post(_gpr_params(draw, start, page_size))  # the endpoint is slow; one retry
        payload = json.loads(text)
        if total is None:
            total = int(payload.get("recordsTotal") or 0)
        batch = parse_gpr(text)
        if not batch and len(rows) < total:
            raise ValueError(f"GA GPR: page at start={start} parsed empty before recordsTotal {total}")
        rows += batch
        start += page_size
        draw += 1
    if len(rows) != total:
        raise ValueError(f"GA GPR: parsed {len(rows)} != recordsTotal {total}")
    return rows, f"{len(rows)} rows, eventSearch recordsTotal {total}"


FETCHERS = {
    # "va-eva": fetch_va_eva,  # parked: AWS WAF challenge from this VM (see header)
    "ga-gpr": fetch_ga_gpr,
}
