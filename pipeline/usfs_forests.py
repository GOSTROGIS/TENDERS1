# -*- coding: utf-8 -*-
"""US Forest Service per-forest Timber Sales pages -> rows (ALL verified forests).

One parametrized reader for the single readable pattern found by the
2026-12-06 enumeration probe (see EVIDENCE.md): the fs.usda.gov Drupal view
at  https://www.fs.usda.gov/r<NN>/<forest>/forest-products/timber-sales
with the uniform table  Current Advertisements | Bid Opening Date/Time |
Remarks. When a forest has nothing advertised, the same view renders the
text "There are no timber sales listed." instead of the table — that is a
verified-readable forest with 0 rows, NOT a failure.

Config: forests.json in this folder (forest = {name, state, region, slug,
url, pattern}). Only pattern "A" entries are read by this module. Pattern
"C" (San Juan NF: a periodic-announcement table with no bid-opening dates)
is recorded in the config for evidence and intentionally not parsed.

The table is a rolling list that RETAINS past sales, so callers must drop
rows whose bid opening has passed; parse_usfs_forest() emits all dated rows
and open_rows() applies the still-open filter. Dates look like
"November 18th, 2026;  2:00 pm" (forest-local time, timezone not printed ->
closes is date+time with no offset, never a guessed zone).

Stdlib only. robots.txt for www.fs.usda.gov (fetched 2026-12-06) disallows
/admin/, /search/, /user/* etc. — the timber-sales path is NOT disallowed.
"""
from __future__ import annotations
import json, os, re

# --- shared row shape (identical to pipeline/_common.py row_base) -----------
def _text(fragment: str) -> str:
    import html as _html
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()

def _cells(row_html: str) -> list[str]:
    return [_text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row_html or "", re.S | re.I)]

def _rows(html_text: str) -> list[str]:
    return re.findall(r"<tr[^>]*>(.*?)</tr>", html_text or "", re.S | re.I)

def _row_base(**kw) -> dict:
    base = {"id": "", "source": "", "country": "US", "title": "", "reference": "",
            "solicitation": "", "buyer": "", "buyerRegion": "", "regions": [],
            "stateCode": "", "noticeType": "", "method": "", "selection": "",
            "tradeAgreements": [], "opportunityRegions": [], "commodities": [],
            "published": "", "closes": "", "estimatedValue": "n/a", "contact": {},
            "url": "", "documents": [], "description": "", "mentions": []}
    base.update(kw)
    return base

# --- parser ------------------------------------------------------------------
MONTHS = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])}

def _closes(s: str) -> str:
    m = re.search(r"(\w+)\s+(\d{1,2})(?:st|nd|rd|th),\s*(\d{4});?\s*(\d{1,2}):(\d{2})\s*([ap]m)?", s or "", re.I)
    if not m or m.group(1).capitalize() not in MONTHS: return ""
    hh = int(m.group(4)) % 12 + (12 if (m.group(6) or "").lower() == "pm" else 0)
    return f"{m.group(3)}-{MONTHS[m.group(1).capitalize()]:02d}-{int(m.group(2)):02d}T{hh:02d}:{m.group(5)}:00"

def load_config(path: str | None = None) -> list[dict]:
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "forests.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)["forests"]

def parse_usfs_forest(html_text: str, forest: dict) -> list[dict]:
    """Parse one forest's timber-sales page. `forest` is a forests.json entry."""
    tenders, seen = [], set()
    slug = forest["slug"]
    for r in _rows(html_text):
        c = _cells(r)
        if len(c) < 2 or not _closes(c[1] if len(c) > 1 else ""): continue
        name = c[0]
        if name in seen: continue
        seen.add(name)
        link = re.search(r'href="([^"]+)"', r)
        remarks = c[2] if len(c) > 2 else ""
        tenders.append(_row_base(
            id=f"usfs:{slug}:{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}",
            source="usfs", title=f"USFS Timber Sale — {name} ({slug})",
            reference="", solicitation="",
            buyer=f"USDA Forest Service — {forest['name']} National Forest ({forest['region']})",
            buyerRegion="", regions=[], stateCode=forest.get("state", ""),
            noticeType="Timber sale", method="Auction", commodities=["Timber sale"],
            closes=_closes(c[1]),
            url=("https://www.fs.usda.gov" + link.group(1)) if link and link.group(1).startswith("/") else forest["url"],
            description=(f"Bid opening: {c[1]}. " + remarks)[:600]))
    return tenders

def open_rows(rows: list[dict], now_iso: str) -> list[dict]:
    """Rows whose bid opening is still in the future at `now_iso`
    (forest-local naive comparison; closes carries no timezone by design)."""
    return [r for r in rows if r["closes"] > now_iso]

def is_empty_view(html_text: str) -> bool:
    """True when the page is the verified pattern-A view with no sales listed."""
    return "no timber sales listed" in (html_text or "").lower()
