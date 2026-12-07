# -*- coding: utf-8 -*-
"""NBON (New Brunswick Opportunities Network) -> tender rows, read LOCALLY.

NBON is New Brunswick's own tender channel (nbon-rpanb.gnb.ca, an OGMA
"O&PEN" system). SlipCurve's relay reader for it (server/mcserver/
tenderfeed.py, measured 2026-12-04) proves the public read is the portal's
own three requests, no account:

  1. GET welcome?language=En — mints the numeric sessionId (hidden field)
     and sets the tokenID cookie;
  2. GET submitLogin with User_Name=Anonymous — the portal's own anonymous
     browse login, which activates the session server-side;
  3. POST submitDocSearchAdvanced — advanced search, status=Active, the
     form's largest page (100), earliest closing first.

In production the published snapshot carried 0 NBON rows because the read
did not answer from GitHub's runners; it DOES answer from this VM, so the
read lives here in the local pipeline (the local-refresh pattern), not in
a hosted job. Pages are ISO-8859-1 (bilingual buyer names). A listing row
carries Document #, Organization, Published Date, Closing Date and Title,
and no category code — rows carry no codes, the shared classifier tags
them from text. UNFILTERED: every open opportunity the portal lists is a
row. A row's detail link embeds the per-session sessionId, so it is not a
stable public URL: the row's url is the portal's public entry (the BC Bid
browse-fallback precedent) and the Document # is the row's identity.
Dates print as yyyy/mm/dd HH:MM in Atlantic Time; the offset is computed
under the classic North-American daylight rules, never read from the
host's zone database.
"""
from __future__ import annotations

import datetime as dt
import html
import http.cookiejar
import re
import urllib.parse
import urllib.request

NBON_HOME = "https://nbon-rpanb.gnb.ca/"
NBON_WELCOME = NBON_HOME + "welcome?language=En"
NBON_LOGIN = (NBON_HOME + "submitLogin?sessionID={sid}"
              "&User_Name=Anonymous&Language=En&cssStyle=ext/"
              "&validate_method=OPEN")
NBON_SEARCH = NBON_HOME + "submitDocSearchAdvanced"
NBON_PAGE_SIZE = 100
UA = {"User-Agent": "SlipCurve/1.0 (TENDERS1 local refresh)"}

_ATLANTIC_STD = dt.timezone(dt.timedelta(hours=-4), "AST")
_ATLANTIC_DST = dt.timezone(dt.timedelta(hours=-3), "ADT")


def clean_text(raw: str) -> str:
    text = re.sub(r"<br\s*/?>|</p>|</li>", "\n", raw or "", flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text).replace("\xa0", " ")
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    return re.sub(r"\s*\n\s*", "\n", text).strip()


def _atlantic_offset(moment: dt.datetime) -> dt.tzinfo:
    year = moment.year
    march1 = dt.date(year, 3, 1)
    dst_start = march1 + dt.timedelta(days=(6 - march1.weekday()) % 7 + 7)
    nov1 = dt.date(year, 11, 1)
    dst_end = nov1 + dt.timedelta(days=(6 - nov1.weekday()) % 7)
    start = dt.datetime(year, 3, dst_start.day, 2)
    end = dt.datetime(year, 11, dst_end.day, 2)
    return _ATLANTIC_DST if start <= moment < end else _ATLANTIC_STD


def _nbon_local_time(value) -> str:
    try:
        parsed = dt.datetime.strptime(str(value or "").strip(), "%Y/%m/%d %H:%M")
    except ValueError:
        return ""
    return parsed.replace(tzinfo=_atlantic_offset(parsed)).isoformat()


def nbon_session(text: str, cookie_header: str) -> dict:
    """sessionId from the welcome page + the tokenID cookie it set."""
    sid = re.search(r'id="sessionId" value="(\d+)"', text or "")
    if not sid:
        sid = re.search(r'name="sessionID" value="(\d+)"', text or "")
    token = re.search(r"tokenID=([^;]+)", cookie_header or "")
    if not sid or not token:
        raise ValueError("NBON welcome page carries %s"
                         % ("no sessionId" if not sid else "no tokenID cookie"))
    return {"sid": sid.group(1), "cookie": "tokenID=" + token.group(1)}


def nbon_search_form(session: dict) -> dict:
    """The advanced search's own fields: open ('Active') only, no criteria,
    largest page, earliest closing first. searchResult is the flag the
    page's own script sets before posting; without it the portal answers
    an empty body (measured 2026-12-04)."""
    return {
        "sessionID": (session or {}).get("sid", ""),
        "queryObjectId": "",
        "searchResult": "True",
        "isChanged": "no",
        "ajaxTag": "List_Results",
        "recordNum": "",
        "dllPage": "open_tenders_content.html",
        "dllAnchor_pageLevel": "pageLevel",
        "document_search_status": "Active",
        "keywords": "",
        "inItems": "Y",
        "inCatalogue": "Y",
        "inTitle": "Y",
        "inComments": "Y",
        "inMisc": "Y",
        "document_no": "",
        "docNoMatch": "starts",
        "org_name": "",
        "org_id": "",
        "org_search_issued": "issuedBy",
        "product_name": "",
        "product_id": "",
        "location_name": "",
        "location_id": "",
        "beg_date": "",
        "end_date": "",
        "sortOrder": "ClosingDate",
        "_prevNextCount": str(NBON_PAGE_SIZE),
    }


def nbon_open_count(text: str) -> int:
    """Opportunity rows in a search answer (both alternating row styles)."""
    return len(re.findall(r'class="searchResultsNumber(?:AlternateBG)?"', text or ""))


def nbon_capped(text: str) -> bool:
    """True when the answer filled the read's page — the open list may run
    past it; that is reported, never presented as a total."""
    return nbon_open_count(text) >= NBON_PAGE_SIZE


_NBON_ROW_SPLIT = re.compile(r'(?=<td[^>]*class="searchResultsNumber(?:AlternateBG)?")')
_NBON_DISID = re.compile(r"disID=(\d+)")
_NBON_DOCNO = re.compile(r"&nbsp;\s*([^<]+?)\s*</a>")
_NBON_DOCNO_ALT = re.compile(r'alt="Open Document Number ([^"]+)"')
_NBON_CELL = re.compile(r'class="searchResultsBody(?:AlternateBG)?">([^<]*)</td>')
_NBON_TITLE = re.compile(r'class="searchResultsTitle(?:AlternateBG)?">([^<]+)</td>')


def parse_nbon(text: str) -> list[dict]:
    """One advanced-search answer read into tender rows: every open
    opportunity listed. A row whose Document # cannot be read is skipped —
    without it the row has no stable identity."""
    tenders = []
    seen = set()
    for block in _NBON_ROW_SPLIT.split(text or ""):
        disid = _NBON_DISID.search(block)
        if not disid:
            continue
        docno_m = _NBON_DOCNO.search(block) or _NBON_DOCNO_ALT.search(block)
        docno = clean_text(docno_m.group(1)) if docno_m else ""
        if not docno or docno in seen:
            continue
        cells = [clean_text(c) for c in _NBON_CELL.findall(block)]
        title_m = _NBON_TITLE.search(block)
        title = clean_text(title_m.group(1)) if title_m else ""
        if not title:
            continue
        seen.add(docno)
        tenders.append({
            "id": "nbon:" + docno,
            "source": "nbon",
            "country": "CA",
            "title": title,
            "reference": docno,
            "solicitation": docno,
            "buyer": cells[0] if len(cells) > 0 else "",
            "buyerRegion": "New Brunswick",
            "regions": ["New Brunswick"],
            "stateCode": "NB",
            "noticeType": "",
            "method": "",
            "selection": "",
            "tradeAgreements": [],
            "opportunityRegions": [],
            "commodities": [],
            "published": _nbon_local_time(cells[1]) if len(cells) > 1 else "",
            "closes": _nbon_local_time(cells[2]) if len(cells) > 2 else "",
            "contact": {},
            "url": NBON_HOME,
            "documents": [],
            "description": "",
            "mentions": [],
        })
    return tenders


def fetch_nbon(timeout: int = 60) -> tuple[list[dict], dict]:
    """The portal's own three requests, from this machine. Returns
    (rows, info) where info carries the portal-side row count in the
    answer and whether the read filled its page (capped)."""
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

    def _read(req) -> str:
        with opener.open(req, timeout=timeout) as resp:
            return resp.read().decode("iso-8859-1", errors="replace")

    welcome = _read(urllib.request.Request(NBON_WELCOME, headers=UA))
    cookie_header = "; ".join(c.name + "=" + c.value for c in jar)
    session = nbon_session(welcome, cookie_header)
    login = _read(urllib.request.Request(NBON_LOGIN.format(sid=session["sid"]), headers=UA))
    if "Bad Referer" in login or "showMainMenu" not in login:
        raise ValueError("NBON anonymous browse login was refused (Bad Referer page)"
                         if "Bad Referer" in login else
                         "NBON login answer carries no showMainMenu marker")
    # The login ROTATES the tokenID cookie (measured 2026-12-06: its 302
    # sets a fresh tokenID, and the search presented with the welcome
    # page's stale one answers Bad Referer). The jar now holds the fresh
    # one — let it present the session cookie; do not pin the old value.
    form = urllib.parse.urlencode(nbon_search_form(session)).encode("ascii")
    req = urllib.request.Request(NBON_SEARCH, data=form, headers={
        **UA, "Content-Type": "application/x-www-form-urlencoded"})
    text = _read(req)
    rows = parse_nbon(text)
    return rows, {"listed": nbon_open_count(text), "capped": nbon_capped(text)}


if __name__ == "__main__":
    rows, info = fetch_nbon()
    print(f"nbon: {len(rows)} rows parsed; portal answer carried {info['listed']} rows; capped={info['capped']}")
    for r in rows[:5]:
        print(" ", r["reference"], "|", r["buyer"], "|", r["closes"], "|", r["title"][:80])
