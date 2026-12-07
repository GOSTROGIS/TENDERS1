# -*- coding: utf-8 -*-
"""Fetch glue for USA state-portal cluster 1 (VA, GA; TX/NC/OR noted).

Probed 2026-12-06 (see ~/workspace/tenders-expansion/usa-build/state1/
EVIDENCE.md):

  va-eva    Virginia eVA/VBO — public Solr proxy (solrconnect.jsp);
            q=status:Open is the source's own status field, numFound is
            the portal's own open total (507 at the 2026-12-06 probe, 506
            on 2026-12-07). LIVE FETCHER since 2026-12-07: the AWS WAF
            challenge measured 2026-12-06 (HTTP 202, x-amzn-waf-action:
            challenge) did not recur — the parent's browser pass read
            506/506 in-session and a plain curl + this fetcher answered
            from this VM. The harvest is a SINGLE rows=600 request with
            the stable sort "closedate asc,id asc": the browser pass
            found start/rows paging on closedate alone silently drops
            rows (identical closing timestamps reshuffle between
            pages). The fetcher verifies its parsed count against
            numFound on every run and raises on mismatch.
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


def fetch_va_eva() -> tuple[list[dict], str]:
    # Single-request harvest (see header): rows=600 covers numFound in
    # one response; the stable sort is REQUIRED — paging on closedate
    # alone silently drops rows. A browser UA is presented (the GPR
    # precedent in this module; the endpoint answered curl with a
    # browser UA from this VM on 2026-12-07). One retry on any failure;
    # the count check against numFound runs on the accepted response.
    # The query string is built LITERALLY, not with urlencode: measured
    # 2026-12-07, the urlencode form (commas %2C, spaces +) is answered
    # with a 5-byte newline-only body (3/3), while this literal form
    # returns the full JSON (3/3). Do not "fix" it back to urlencode.
    url = (EVA_SOLR + "?q=status:Open&wt=json&rows=600"
           "&sort=closedate%20asc,id%20asc"
           "&fl=shortdesc,id,agencyname,pubdate,closedate,status")
    last = None
    for _attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=GPR_UA)
            with urllib.request.urlopen(req, timeout=120) as resp:
                text = resp.read().decode("utf-8-sig", errors="replace")
            total = int(json.loads(text)["response"]["numFound"])
            rows = parse_eva(text)
            if len(rows) != total:
                raise ValueError(f"VA eVA: parsed {len(rows)} != numFound {total}")
            return rows, f"{len(rows)} rows, Solr numFound {total}"
        except Exception as exc:  # noqa: BLE001 - one retry, then reported
            last = exc
    raise last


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
    "va-eva": fetch_va_eva,  # live since 2026-12-07 (WAF did not recur; see header)
    "ga-gpr": fetch_ga_gpr,
}
