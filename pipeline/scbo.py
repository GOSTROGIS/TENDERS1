# -*- coding: utf-8 -*-
"""South Carolina SCBO (scbo.sc.gov) online editions -> TENDERS1 rows.

Public list: https://scbo.sc.gov/online-edition — the index page links one
edition per category for a given date, each link labelled with the portal's
own ad count for that category (e.g. /online-edition?c=3-2026-12-06,
"Construction", 116 ads). Each category edition page carries the full ad
text inline (no detail pages): project name, agency/owner, project number,
publish date, bid/submittal date & time, location, coordinator + email +
phone, full description, document source.

robots.txt (Drupal default, saved in probes/scbo-robots.txt) disallows
/admin, /search, /user/* etc. — /online-edition is NOT disallowed.
Crawl-delay: 10 is declared; honour it between category fetches.

UNFILTERED: every ad in every category edition is a row, including
"Sole Source and Emergency" and "For Sale" categories. Dates on ads are
Eastern; parsed closes carry -05:00 (EST) — ads published during EDT
would be -04:00, the source does not state the offset per ad.
"""
from __future__ import annotations

import datetime
import html
import re

SCBO_INDEX = "https://scbo.sc.gov/online-edition"
SCBO_BASE = "https://scbo.sc.gov"


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def parse_scbo_index(text: str) -> list[dict]:
    """Category editions linked from the index: [{category, url, reported}]."""
    out = []
    for m in re.finditer(
            r"<b>([^<]+):</b>\s*<span[^>]*><a href=\"(/online-edition\?c=[^\"]+)\"[^>]*>(\d+) ads?</a>",
            text or ""):
        out.append({"category": m.group(1).strip(),
                    "url": SCBO_BASE + m.group(2),
                    "reported": int(m.group(3))})
    return out


def _fields(chunk: str) -> dict:
    """Label -> value for one ad chunk (labels are <b>Label:</b>)."""
    fields = {}
    parts = re.split(r"<b>([^<]{2,80}):</b>", chunk or "")
    # parts: [prefix, label1, value1html, label2, value2html, ...]
    for i in range(1, len(parts) - 1, 2):
        label = parts[i].strip()
        if label not in fields:
            fields[label] = _text(parts[i + 1])
    return fields


def _date(raw: str) -> str:
    m = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})", raw or "")
    if not m:
        return ""
    try:
        return datetime.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
    except ValueError:
        return ""


def _closes(raw: str) -> str:
    m = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})\s*-\s*(\d{1,2}):(\d{2})\s*([aApP][mM])", raw or "")
    if not m:
        return _date(raw)
    hour = int(m.group(2)) % 12 + (12 if m.group(4).lower() == "pm" else 0)
    day = _date(m.group(1))
    return "%sT%02d:%s:00-05:00" % (day, hour, m.group(3)) if day else ""


def parse_scbo_category(text: str, category: str = "", edition_url: str = SCBO_INDEX) -> list[dict]:
    tenders = []
    seen = set()
    # One ad = the run of <div class="adata"> blocks starting at a block that
    # carries "Project Name:" up to (not incl.) the next such block.
    blocks = re.findall(r"<div class=\"adata\">.*?(?=<div class=\"adata\">|\Z)", text or "", re.S)
    chunks, current = [], None
    for block in blocks:
        if "Project Name:" in block:
            if current:
                chunks.append(current)
            current = block
        elif current is not None:
            current += block
    if current:
        chunks.append(current)
    for chunk in chunks:
        f = _fields(chunk)
        title = f.get("Project Name", "")
        reference = f.get("Project Number", "")
        if not title:
            continue
        # Ads whose Project Number is literally "n/a" (5 of 25 in the
        # 2026-12-06 Architectural/Engineering edition) share that string;
        # dedupe on the title for them or they collapse into one row.
        usable_ref = reference if reference and reference.lower() != "n/a" else ""
        key = usable_ref or title
        if key in seen:
            continue
        seen.add(key)
        contact = {}
        if f.get("Agency Project Coordinator"):
            contact["name"] = f["Agency Project Coordinator"]
        if f.get("Email"):
            contact["email"] = f["Email"]
        if f.get("Telephone"):
            contact["phone"] = f["Telephone"]
        tenders.append({
            "id": "scbo:" + (usable_ref or re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")),
            "source": "scbo",
            "country": "US",
            "title": title,
            "reference": reference,
            "solicitation": reference,
            "buyer": f.get("Agency/Owner", ""),
            "buyerRegion": "South Carolina",
            "regions": [f["Project Location"]] if f.get("Project Location") else ["South Carolina"],
            "stateCode": "SC",
            "noticeType": category,
            "method": f.get("Project Delivery Method", ""),
            "selection": "",
            "tradeAgreements": [],
            "opportunityRegions": ["South Carolina"],
            "commodities": [category] if category else [],
            "published": _date(f.get("Ad Publish Date", "")),
            "closes": _closes(f.get("Bid/Submittal Date & Time", "")),
            "estimatedValue": f.get("Construction Cost Range", "n/a"),
            "contact": contact,
            "url": edition_url,
            "documents": [f["Document Source"]] if f.get("Document Source") else [],
            "description": f.get("Description", "")[:2400],
            "mentions": [],
        })
    return tenders
