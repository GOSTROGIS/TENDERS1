# -*- coding: utf-8 -*-
"""Shared helpers for cluster-3 readers (bmmb.py style: stdlib only)."""
from __future__ import annotations
import html, re
import http.client
import time
import urllib.error
import urllib.request

#: One fetch's budget: total HTTP requests (initial + resumes +
#: retries) and consecutive unusable responses (transport failures,
#: mismatched ranges) tolerated. Some portal hosts cut responses
#: mid-body as a matter of course — the BMMB host truncated refresh's
#: plain read-all at ~16–32 KB of 49,740 bytes across republications
#: #30–#32 while curl read the same page whole, and GA GPR / SCBO
#: failed three consecutive refreshes (#30–#32) on IncompleteRead /
#: dropped connections. SCBO's host also ignores Range and cuts each
#: whole-body draw at a random point (~130–410 KB of a 431,705-byte
#: page, measured 2026-12-09), so completing one page is a lottery
#: over draws: the budget is sized for that, and a draw that merely
#: reaches less far than the buffer already held is not a stall.
FETCH_MAX_REQUESTS = 30
FETCH_MAX_STALLS = 6
_FETCH_CHUNK = 65536


def _declared_total(resp, status):
    """The full body's length as this response declares it: the
    Content-Range total on a 206, else Content-Length, else None."""
    if status == 206:
        m = re.match(r"bytes (\d+)-\d+/(\d+|\*)",
                     resp.headers.get("Content-Range") or "")
        if m and m.group(2) != "*":
            return int(m.group(2))
        return None
    raw = resp.headers.get("Content-Length")
    if raw:
        try:
            return int(raw)
        except ValueError:
            return None
    return None


def fetch_bytes(url: str, headers: dict | None = None, timeout: int = 180,
                opener=None, data: bytes | None = None) -> bytes:
    """One URL's whole body, resumably — the tenders_geo._fetch pattern
    (SlipCurve 8a1eb002) carried into the fetcher read path.

    The body is read in chunks. A read that ends early — an
    IncompleteRead, a dropped connection, or a clean EOF short of the
    declared Content-Length — never returns a partial body: whatever
    arrived stays in the buffer and the next request resumes there
    with a Range header. A host that answers a Range request with a
    fresh 200 body is adopted when its body reaches further than the
    buffer (the longest prefix held is always a prefix of one
    response's representation, and every fetcher verifies its counts
    downstream); a 206 is appended only when its Content-Range starts
    exactly at the buffer's end. A POST (data given) is never
    Range-resumed — a search POST is idempotent, so a truncated POST
    response restarts the whole request. The body is returned only
    when it is whole: exactly the declared length, or — with no
    length declared — a stream that ended without interruption. A
    fetch that cannot complete within the budget raises, so the
    caller's failure isolation behaves as before: a failed fetcher
    publishes from its last verified input, never a partial body."""
    open_fn = opener.open if opener is not None else urllib.request.urlopen
    buf = bytearray()
    total = None
    requests = 0
    stalls = 0
    last_error = None
    while True:
        if requests >= FETCH_MAX_REQUESTS or stalls > FETCH_MAX_STALLS:
            raise RuntimeError(
                "fetch truncated: got %d of %s bytes from %s after "
                "%d requests" % (len(buf),
                                 total if total is not None else "an unknown",
                                 url, requests)) from last_error
        if requests:
            # Breathing room between draws of one fetch (SCBO carries
            # a robots Crawl-delay: 10; a stalling host gets more).
            time.sleep(1 + min(stalls, 4))
        held_before = len(buf)
        if data is not None:
            buf = bytearray()  # a POST restarts whole on every attempt
            total = None
        hdrs = dict(headers or {})
        if buf:
            hdrs["Range"] = "bytes=%d-" % len(buf)
        req = urllib.request.Request(url, data=data, headers=hdrs)
        requests += 1
        try:
            with open_fn(req, timeout=timeout) as resp:
                status = getattr(resp, "status", 200) or 200
                resp_total = _declared_total(resp, status)
                range_start = None
                if status == 206:
                    m = re.match(r"bytes (\d+)-\d+/(\d+|\*)",
                                 resp.headers.get("Content-Range") or "")
                    if m:
                        range_start = int(m.group(1))
                tmp = bytearray()
                truncated = False
                try:
                    while True:
                        chunk = resp.read(_FETCH_CHUNK)
                        if not chunk:
                            break
                        tmp += chunk
                except http.client.IncompleteRead as e:
                    tmp += e.partial or b""
                    truncated = True
                    last_error = e
                except (http.client.HTTPException, ConnectionError,
                        TimeoutError, OSError) as e:
                    truncated = True
                    last_error = e
        except urllib.error.HTTPError as e:
            if e.code == 416 and total is not None and len(buf) >= total:
                return bytes(buf)  # we already hold the whole body
            if e.code == 416:
                # Our Range starts past the host's current end: the
                # declared total was wrong; start over.
                buf = bytearray()
                total = None
                last_error = e
                stalls += 1
                continue
            raise
        except (http.client.HTTPException, ConnectionError, TimeoutError,
                urllib.error.URLError) as e:
            # A dropped connection, at connect or before the body:
            # whatever the buffer holds stays; the next request
            # resumes (a POST restarts whole at the loop top).
            last_error = e
            stalls += 1
            continue
        if status == 206 and range_start is not None and range_start == len(buf):
            buf += tmp
            if resp_total is not None:
                total = resp_total
        else:
            # A fresh full body: adopt it when it reaches further
            # than the buffer; a shorter fresh body changes nothing.
            if resp_total is not None:
                total = resp_total
            if len(tmp) > len(buf):
                buf = bytearray(tmp)
        if total is not None and len(buf) > total:
            # More bytes than the host declared: the buffer mixes
            # representations and cannot be trusted; start over.
            buf = bytearray()
            total = None
            stalls += 1
            continue
        if total is not None and len(buf) == total:
            return bytes(buf)
        if total is None and not truncated:
            return bytes(buf)  # clean end of an undeclared-length body
        # Not whole yet: resume (or re-POST). A draw that extended
        # the buffer resets the stall count; a draw that merely
        # reached less far (a Range-ignoring host's lottery) is
        # bounded by the request budget, not the stall count.
        if len(buf) > held_before:
            stalls = 0


def fetch_text(url: str, headers: dict | None = None, timeout: int = 180,
               opener=None, data: bytes | None = None) -> str:
    """fetch_bytes decoded as the fetchers have always decoded:
    utf-8-sig with replacement."""
    return fetch_bytes(url, headers=headers, timeout=timeout,
                       opener=opener, data=data).decode(
                           "utf-8-sig", errors="replace")


#: Displayed zone labels (the abbreviations the portals print and the
#: full names the DemandStar records state) -> the IANA zone whose
#: offset the wall time carries. The label only selects the zone
#: family; zoneinfo resolves the actual offset for the date, so a
#: "PST" label on a July date yields the -07:00 daylight offset the
#: portal means by Pacific time.
ZONE_LABEL_TO_IANA = {
    "PST": "America/Los_Angeles", "PDT": "America/Los_Angeles",
    "Pacific": "America/Los_Angeles",
    "MST": "America/Denver", "MDT": "America/Denver",
    "Mountain": "America/Denver",
    "CST": "America/Chicago", "CDT": "America/Chicago",
    "Central": "America/Chicago",
    "EST": "America/New_York", "EDT": "America/New_York",
    "Eastern": "America/New_York",
    "AST": "America/Halifax", "ADT": "America/Halifax",
    "Atlantic": "America/Halifax",
}


def zoned_iso(naive_iso: str, zone: str | None) -> str:
    """A naive local ISO datetime + its evidenced displayed zone ->
    the same wall time carrying that zone's UTC offset, e.g.
    zoned_iso("2026-12-09T11:00:00", "PST") ->
    "2026-12-09T11:00:00-08:00".

    The browser-lane stores carried closes as naive local time
    exactly as displayed, and build_list.still_open read a naive
    value as UTC — shedding rows up to 8 hours ahead of their true
    labelled-zone close (republication #42: Carlsbad 27970-147973,
    displayed 11:00 AM PST = 19:00Z, shed at the 11:21Z build).
    Storing the offset makes still_open compare the true instant
    while the wall time stays exactly as displayed.

    Anything unresolvable — no zone, an unknown label, an
    unparseable or already-aware value — is returned unchanged:
    the caller never guesses a zone the record does not evidence."""
    import datetime as _dt
    from zoneinfo import ZoneInfo
    if not naive_iso or not zone:
        return naive_iso
    iana = ZONE_LABEL_TO_IANA.get(zone) or (zone if "/" in zone else None)
    if iana is None:
        return naive_iso
    try:
        wall = _dt.datetime.fromisoformat(str(naive_iso))
    except ValueError:
        return naive_iso
    if wall.tzinfo is not None:
        return naive_iso
    return wall.replace(tzinfo=ZoneInfo(iana)).isoformat(timespec="seconds")

def text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()

def cells(row_html: str) -> list[str]:
    return [text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row_html or "", re.S | re.I)]

def rows(html_text: str) -> list[str]:
    return re.findall(r"<tr[^>]*>(.*?)</tr>", html_text or "", re.S | re.I)

def row_base(**kw) -> dict:
    base = {"id": "", "source": "", "country": "US", "title": "", "reference": "",
            "solicitation": "", "buyer": "", "buyerRegion": "", "regions": [],
            "stateCode": "", "noticeType": "", "method": "", "selection": "",
            "tradeAgreements": [], "opportunityRegions": [], "commodities": [],
            "published": "", "closes": "", "estimatedValue": "n/a", "contact": {},
            "url": "", "documents": [], "description": "", "mentions": []}
    base.update(kw)
    return base
