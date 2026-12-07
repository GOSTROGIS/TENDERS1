# -*- coding: utf-8 -*-
"""Fetch glue for the USA cluster-3 readers (tribal + forestry sources).

Each fetcher returns (rows, note) with rows in the standard tender shape,
UNFILTERED except where the source itself marks a row closed/completed or
its date has passed — those are not open opportunities on any reading
(build_list.py's still-open rule drops past dates again at build time).
Probed 2026-12-06 (see registry/census-usa-new.md and the cluster-3
evidence in ~/workspace/tenders-expansion/usa-build/cluster3/EVIDENCE.md):

  cherokee  cherokeebids.org — pages of 10, Status column; Active only.
  navajo    nnooc.org RFP list — 26 bid numbers; due dates live in the
            PDFs, so closes stays empty ('n/a' at list level).
  wa-dnr    WA DNR upcoming timber auctions — Dec/Jan tables.
  mn-dnr    MN DNR timber sales calendar — Completed events dropped;
            In Development + Final are upcoming sales.
  usfs      USFS forest timber-sales pages — Chippewa NF is the wired
            representative; the ~155-forest enumeration is queued.
  odf       OR ODF prospectus list — rolling FY list, mostly past at
            probe; still-open rows only.
Parked, NOT fetched here (recorded in the registry): QuestCDN and
Ion Wave (robots.txt Disallow: / on the listing paths — link-only),
Public Purchase open-bid lists (login-gated on every agency probed —
its public directory is a census of agencies, not tender rows).
"""
from __future__ import annotations

import urllib.request

from cherokee import LIST_URL as CHEROKEE_LIST, parse_cherokee
from mn_dnr import LIST_URL as MN_LIST, parse_mn_dnr
from navajo import LIST_URL as NAVAJO_LIST, parse_navajo
from odf import LIST_URL as ODF_LIST, parse_odf
from usfs import parse_usfs
from wa_dnr import LIST_URL as WA_LIST, parse_wa_dnr

UA = {"User-Agent": "SlipCurve/1.0 (TENDERS1 local refresh)"}
USFS_PAGES = ["https://www.fs.usda.gov/r09/chippewa/forest-products/timber-sales"]


def _get(url: str, timeout: int = 120) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8-sig", errors="replace")


def fetch_cherokee(max_pages: int = 60) -> tuple[list[dict], str]:
    """The list is the full archive (thousands of rows, newest first);
    still-open solicitations cluster in the early pages. Page until 3
    consecutive pages hold no Active row that is still open (or dateless),
    capped at max_pages — measured 2026-12-06: pages >= 30 all close in
    mid-2026 or earlier, pages 100+ in 2025."""
    import datetime as dt
    today = dt.date.today().isoformat()
    rows, seen, stale_pages, page = [], set(), 0, 0
    for page in range(1, max_pages + 1):
        batch = parse_cherokee(_get(CHEROKEE_LIST.format(page=page)))
        fresh = [r for r in batch if r["id"] not in seen]
        if not fresh:
            break
        seen.update(r["id"] for r in fresh)
        active = [r for r in fresh if "[Status: Active]" in (r.get("description") or "")]
        rows += active
        if any((not r.get("closes")) or r["closes"] >= today for r in active):
            stale_pages = 0
        else:
            stale_pages += 1
            if stale_pages >= 3:
                break
    return rows, f"{len(rows)} Active rows over {page} page(s) (archive scan stopped after {stale_pages} stale page(s))"


def fetch_navajo() -> tuple[list[dict], str]:
    rows = parse_navajo(_get(NAVAJO_LIST))
    return rows, f"{len(rows)} bid notices (due dates inside the PDFs)"


def fetch_wa_dnr() -> tuple[list[dict], str]:
    rows = parse_wa_dnr(_get(WA_LIST))
    return rows, f"{len(rows)} sale rows on the upcoming-auctions page"


def fetch_mn_dnr() -> tuple[list[dict], str]:
    all_rows = parse_mn_dnr(_get(MN_LIST))
    rows = [r for r in all_rows if "status: Completed" not in (r.get("description") or "")]
    return rows, f"{len(rows)} upcoming of {len(all_rows)} calendar events (Completed dropped)"


def fetch_usfs() -> tuple[list[dict], str]:
    rows = []
    for url in USFS_PAGES:
        rows += parse_usfs(_get(url), url)
    return rows, f"{len(rows)} sale rows across {len(USFS_PAGES)} forest page(s) (past openings drop at build)"


def fetch_odf() -> tuple[list[dict], str]:
    rows = parse_odf(_get(ODF_LIST))
    return rows, f"{len(rows)} prospectus rows (past openings drop at build)"


def _normalize(rows: list[dict]) -> list[dict]:
    """The shared classifier reads mentions as {key,label,quotes} dicts
    (the SlipCurve row shape); these readers emit plain strings. Convert
    at the glue layer so every published row carries the one shape."""
    for r in rows:
        r["mentions"] = [
            m if isinstance(m, dict) else {"key": "note", "label": "Note", "quotes": [str(m)]}
            for m in (r.get("mentions") or [])]
    return rows


FETCHERS = {
    "cherokee": lambda: (lambda rows, note: (_normalize(rows), note))(*fetch_cherokee()),
    "navajo": lambda: (lambda rows, note: (_normalize(rows), note))(*fetch_navajo()),
    "wa-dnr": lambda: (lambda rows, note: (_normalize(rows), note))(*fetch_wa_dnr()),
    "mn-dnr": lambda: (lambda rows, note: (_normalize(rows), note))(*fetch_mn_dnr()),
    "usfs": lambda: (lambda rows, note: (_normalize(rows), note))(*fetch_usfs()),
    "odf": lambda: (lambda rows, note: (_normalize(rows), note))(*fetch_odf()),
}
