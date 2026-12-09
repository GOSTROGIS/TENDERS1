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
"November 18th, 2026;  2:00 pm" (forest-local time, timezone not printed).

Since 2026-12-09 (#45) closes carries the UTC offset of the forest's own
time zone, resolved from the forests.json evidence chain: each config
entry names the forest's state, and the zone tables below map state ->
IANA zone, with per-forest entries for states split by a zone boundary
(Idaho's Salmon River line, Michigan's Upper Peninsula, Florida, Texas,
Tennessee, Kentucky, Indiana, South Dakota). Three forests genuinely
span a boundary and are left NAIVE on purpose — never guessed: Ottawa
NF (MI: Central-zone Gogebic/Iron counties and Eastern-zone Ontonagon/
Houghton/Baraga counties), Dakota Prairie Grasslands (ND: Mountain-zone
Little Missouri unit, Central-zone Sheyenne unit) and Nebraska NF (NE:
Central-zone Bessey/McKelvie units, Mountain-zone Pine Ridge unit).
Their rows keep the standing naive-as-UTC still-open reading, exactly
as before. A forest absent from both tables likewise stays naive.

Stdlib only. robots.txt for www.fs.usda.gov (fetched 2026-12-06) disallows
/admin/, /search/, /user/* etc. — the timber-sales path is NOT disallowed.
"""
from __future__ import annotations
import datetime as _dt
import json, os, re
from zoneinfo import ZoneInfo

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

# --- forest time zones (evidence: forests.json state per forest) -------------
#: States whose forests all sit in one IANA zone. Oregon is listed whole:
#: Malheur NF's lands lie in Pacific-zone Grant/Baker/Harney counties and
#: Wallowa-Whitman's in Pacific-zone Wallowa/Union/Baker counties.
STATE_ZONE = {
    "AK": "America/Anchorage", "AL": "America/Chicago", "AR": "America/Chicago",
    "AZ": "America/Phoenix", "CA": "America/Los_Angeles", "CO": "America/Denver",
    "GA": "America/New_York", "IL": "America/Chicago", "LA": "America/Chicago",
    "MN": "America/Chicago", "MO": "America/Chicago", "MS": "America/Chicago",
    "MT": "America/Denver", "NC": "America/New_York", "NH": "America/New_York",
    "NM": "America/Denver", "NV": "America/Los_Angeles", "OH": "America/New_York",
    "OR": "America/Los_Angeles", "PA": "America/New_York", "PR": "America/Puerto_Rico",
    "SC": "America/New_York", "UT": "America/Denver", "VA": "America/New_York",
    "VT": "America/New_York", "WA": "America/Los_Angeles", "WI": "America/Chicago",
    "WV": "America/New_York", "WY": "America/Denver",
}
#: Split-zone states, resolved per forest from the unit's own location.
#: A slug mapped to None spans the boundary itself and stays naive.
FOREST_ZONE = {
    # Idaho: north of the Salmon River is Pacific, the rest Mountain.
    "idahopanhandle": "America/Los_Angeles", "nezperce-clearwater": "America/Los_Angeles",
    "boise": "America/Boise", "caribou-targhee": "America/Boise",
    "payette": "America/Boise", "salmon-challis": "America/Boise",
    "sawtooth": "America/Boise",
    # Florida's combined unit: Apalachicola/Ocala/Osceola are all Eastern.
    "florida": "America/New_York",
    # Texas NF & Grasslands are all in Central-zone east Texas.
    "texas": "America/Chicago",
    # Cherokee NF is Tennessee's far-eastern (Eastern-zone) strip.
    "cherokee": "America/New_York",
    # Daniel Boone NF is in Eastern-zone eastern Kentucky.
    "danielboone": "America/New_York",
    # Hoosier NF sits in Indiana's Eastern-zone south-central counties.
    "hoosier": "America/Indiana/Indianapolis",
    # Michigan: Lower Peninsula and eastern UP Eastern; Ottawa NF spans
    # the UP's Central/Eastern county line -> None (left naive).
    "hiawatha": "America/Detroit", "huron-manistee": "America/Detroit",
    "ottawa": None,
    # Black Hills NF is in South Dakota's Mountain-zone west.
    "blackhills": "America/Denver",
    # Dakota Prairie Grasslands span ND's Mountain/Central line -> None.
    "dpg": None,
    # Nebraska NF units span NE's Central/Mountain line -> None.
    "nebraska": None,
}


def forest_zone(forest: dict) -> str | None:
    """The forest's IANA zone from the config evidence, or None when the
    unit spans a zone boundary (or is otherwise unevidenced) — in which
    case closes stays naive and is never guessed."""
    slug = forest.get("slug", "")
    if slug in FOREST_ZONE:
        return FOREST_ZONE[slug]
    return STATE_ZONE.get(forest.get("state", ""))


def _zoned(naive_iso: str, iana: str | None) -> str:
    """Naive forest-local ISO + its IANA zone -> the same wall time with
    that zone's UTC offset for the date. Unresolvable input passes
    through unchanged (the _common.zoned_iso contract, kept local so
    this module stays self-contained)."""
    if not naive_iso or not iana:
        return naive_iso
    try:
        wall = _dt.datetime.fromisoformat(str(naive_iso))
    except ValueError:
        return naive_iso
    if wall.tzinfo is not None or wall.year < 1900:
        # Already aware, or a sentinel wall time (the Ochoco page's
        # "Auction Results" row parses to year 1): not a real bid
        # deadline, and zoneinfo would give it a pre-standard-time LMT
        # offset — pass it through untouched.
        return naive_iso
    return wall.replace(tzinfo=ZoneInfo(iana)).isoformat(timespec="seconds")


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
            closes=_zoned(_closes(c[1]), forest_zone(forest)),
            url=("https://www.fs.usda.gov" + link.group(1)) if link and link.group(1).startswith("/") else forest["url"],
            description=(f"Bid opening: {c[1]}. " + remarks)[:600]))
    return tenders

def open_rows(rows: list[dict], now_iso: str) -> list[dict]:
    """Rows whose bid opening is still in the future at `now_iso`,
    compared as true instants: an offset-aware closes compares at its
    real instant; a naive closes (boundary-spanning forests) and a
    naive `now_iso` keep the standing as-UTC reading."""
    now = _dt.datetime.fromisoformat(str(now_iso).replace("Z", "+00:00"))
    if now.tzinfo is None:
        now = now.replace(tzinfo=_dt.timezone.utc)
    out = []
    for r in rows:
        if not r.get("closes"):
            continue
        moment = _dt.datetime.fromisoformat(str(r["closes"]))
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=_dt.timezone.utc)
        if moment > now:
            out.append(r)
    return out

def is_empty_view(html_text: str) -> bool:
    """True when the page is the verified pattern-A view with no sales listed."""
    return "no timber sales listed" in (html_text or "").lower()
