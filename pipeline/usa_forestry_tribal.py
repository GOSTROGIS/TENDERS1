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
  usfs      USFS forest timber-sales pages — the 2026-12-06 enumeration
            found ONE Drupal view pattern across 109 web units (108
            pattern-A forests wired via usfs_forests.py + config;
            San Juan NF is pattern C, no bid dates, not parsed).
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
from usfs_forests import load_config as _usfs_config, parse_usfs_forest
from wa_dnr import LIST_URL as WA_LIST, parse_wa_dnr

UA = {"User-Agent": "SlipCurve/1.0 (TENDERS1 local refresh)"}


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
    """All pattern-A forests from usfs_forests.json (108 units verified
    2026-12-06; the enumeration probe found ONE Drupal view pattern, not
    ~155 bespoke tables). fs.usda.gov intermittently 403-throttles —
    pace the reads and retry a 403 twice before counting a forest as
    failed for this run; a failed forest is reported, not fatal, unless
    every forest fails."""
    import time
    import urllib.error
    forests = [f for f in _usfs_config() if f.get("pattern") == "A"]
    rows, failed = [], []
    for forest in forests:
        html = None
        for attempt in range(3):
            try:
                html = _get(forest["url"], timeout=60)
                break
            except urllib.error.HTTPError as e:
                if e.code == 403 and attempt < 2:
                    time.sleep(15)
                    continue
                failed.append(forest["slug"])
                break
            except Exception:
                failed.append(forest["slug"])
                break
        if html:
            rows += parse_usfs_forest(html, forest)
        time.sleep(0.5)
    if forests and len(failed) == len(forests):
        raise RuntimeError("every USFS forest read failed")
    note = (f"{len(rows)} dated sale rows across {len(forests) - len(failed)}/{len(forests)} "
            f"pattern-A forests (past openings drop at build)")
    if failed:
        note += f"; failed this run: {', '.join(failed[:8])}" + ("…" if len(failed) > 8 else "")
    return rows, note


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
