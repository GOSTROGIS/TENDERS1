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
    seen = {}
    # One ad = the run of <div class="adata"> blocks starting at a block that
    # carries "Project Name:" up to (not incl.) the next such block.
    blocks = re.findall(r"<div class=\"adata\">.*?(?=<div class=\"adata\">|\Z)", text or "", re.S)
    chunks, current = [], None
    for block in blocks:
        # Three ad formats ride the same pages: the classic format starts
        # at "Project Name:", the newer one at "Ad Title:" (the whole
        # Consultant/Professional edition), and the Sole Source /
        # Emergency notices at their "Notice Of ... By:" label (all
        # measured 2026-12-06).
        if ("Project Name:" in block or "Ad Title:" in block
                or "Notice Of Intent To Sole Source By:" in block
                or "Notice Of Emergency Procurement By:" in block
                or "<b>Notice:</b>" in block):
            if current:
                chunks.append(current)
            current = block
        elif current is not None:
            current += block
    if current:
        chunks.append(current)
    for chunk in chunks:
        f = _fields(chunk)
        if "Ad Title" in f:
            tenders.append(_scbo_row_b(f, chunk, category, edition_url))
            continue
        if "Notice Of Intent To Sole Source By" in f or "Notice Of Emergency Procurement By" in f:
            tenders.append(_scbo_row_c(f, chunk, category, edition_url))
            continue
        if "Notice" in f and "Project Name" not in f:
            tenders.append(_scbo_row_d(f, category, edition_url))
            continue
        title = f.get("Project Name", "")
        reference = f.get("Project Number", "")
        if not title:
            continue
        # Identity is (number, title, closing): ads whose Project Number
        # is literally "n/a" (17 in the 2026-12-06 Construction edition)
        # share that string, and distinct projects can share a number
        # ("2027-13" x2, different titles) — either alone collapses real
        # ads. True re-publications of one solicitation (same number,
        # title and closing, newer publish date) collapse to the newest.
        usable_ref = reference if reference and reference.lower() != "n/a" else ""
        key = (usable_ref, title, f.get("Bid/Submittal Date & Time", ""))
        published = _date(f.get("Ad Publish Date", ""))
        if key in seen:
            prev = tenders[seen[key]]
            if published > (prev.get("published") or ""):
                tenders[seen[key]] = _scbo_row(f, title, reference, usable_ref, category, edition_url)
            continue
        seen[key] = len(tenders)
        tenders.append(_scbo_row(f, title, reference, usable_ref, category, edition_url))
    # Distinct ads can still collide on id (truncated slugs; measured in
    # the IT, Services and For Sale editions) — suffix repeats so the
    # build's by-id dedupe never silently drops a real ad.
    counts: dict[str, int] = {}
    for row in tenders:
        base = row["id"]
        counts[base] = counts.get(base, 0) + 1
        if counts[base] > 1:
            row["id"] = f"{base}-{counts[base]}"
    return tenders


def scbo_ad_count(text: str) -> int:
    """Ads in a category page (chunks carrying a Project Name or an
    Ad Title) — the number the index's per-category count reports.
    parse_scbo_category may return fewer rows in the classic format:
    re-publications of one solicitation collapse to the newest version."""
    blocks = re.findall(r"<div class=\"adata\">.*?(?=<div class=\"adata\">|\Z)", text or "", re.S)
    return sum(1 for b in blocks if "Project Name:" in b or "Ad Title:" in b
               or "Notice Of Intent To Sole Source By:" in b
               or "Notice Of Emergency Procurement By:" in b
               or "<b>Notice:</b>" in b)


def _scbo_row_d(f: dict, category: str, edition_url: str) -> dict:
    """The Notices format (Cooperative Purchasing edition): Notice is the
    title, Agency/Owner the buyer, Information the body. No closing date
    or solicitation number is printed — never guessed."""
    title = f.get("Notice", "")
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:64]
    return {
        "id": "scbo:notice-" + slug,
        "source": "scbo",
        "country": "US",
        "title": title,
        "reference": "",
        "solicitation": "",
        "buyer": f.get("Agency/Owner", ""),
        "buyerRegion": "South Carolina",
        "regions": ["South Carolina"],
        "stateCode": "SC",
        "noticeType": category,
        "method": "",
        "selection": "",
        "tradeAgreements": [],
        "opportunityRegions": ["South Carolina"],
        "commodities": [category] if category else [],
        "published": _date(f.get("Ad Publish Date", "")),
        "closes": "",
        "estimatedValue": "n/a",
        "contact": {},
        "url": edition_url,
        "documents": [],
        "description": f.get("Information", "")[:2400],
        "mentions": [],
    }


def _scbo_row_c(f: dict, chunk: str, category: str, edition_url: str) -> dict:
    """The Sole Source / Emergency notice format: the agency named in the
    Notice-Of label is the buyer; the vendor, contract amount and publish
    date are fields; the rest of the chunk is the notice body. There is
    no closing date and no solicitation number — never guessed."""
    emergency = "Notice Of Emergency Procurement By" in f
    buyer = f.get("Notice Of Emergency Procurement By" if emergency
                  else "Notice Of Intent To Sole Source By", "")
    vendor = f.get("Vendor Name", "")
    kind = "Emergency Procurement" if emergency else "Notice of Intent to Sole Source"
    title = f"{kind} — {vendor}" if vendor else kind
    contact = {}
    if f.get("Agency Procurement Manager"):
        contact["name"] = f["Agency Procurement Manager"]
    if f.get("Email"):
        contact["email"] = f["Email"]
    if f.get("Telephone"):
        contact["phone"] = f["Telephone"]
    slug = re.sub(r"[^a-z0-9]+", "-", (title + " " + buyer).lower()).strip("-")[:64]
    amount = f.get("Contract Amount", "")
    return {
        "id": "scbo:notice-" + slug,
        "source": "scbo",
        "country": "US",
        "title": title,
        "reference": "",
        "solicitation": "",
        "buyer": buyer,
        "buyerRegion": "South Carolina",
        "regions": ["South Carolina"],
        "stateCode": "SC",
        "noticeType": category,
        "method": "Sole Source" if not emergency else "Emergency",
        "selection": "",
        "tradeAgreements": [],
        "opportunityRegions": ["South Carolina"],
        "commodities": [category] if category else [],
        "published": _date(f.get("Notice Publish Date", "")),
        "closes": "",
        "estimatedValue": ("USD " + amount) if amount else "n/a",
        "contact": contact,
        "url": edition_url,
        "documents": [],
        "description": _text(chunk)[:2400],
        "mentions": [],
    }


def _scbo_row_b(f: dict, chunk: str, category: str, edition_url: str) -> dict:
    """The newer ad format: Ad Title / Purchasing Agent/Entity /
    Solicitation # / Direct Inquiries To / Bid/Submittal Due Date /
    Buyer Phone# / Buyer Email / Description / Full Details / Download."""
    title = f.get("Ad Title", "")
    reference = f.get("Solicitation #", "")
    link = re.search(r"<b>Full Details / Download:</b>.*?<a href=\"([^\"]+)\"", chunk or "", re.S)
    contact = {}
    if f.get("Direct Inquiries To"):
        contact["name"] = f["Direct Inquiries To"]
    if f.get("Buyer Email"):
        contact["email"] = f["Buyer Email"]
    if f.get("Buyer Phone#"):
        contact["phone"] = f["Buyer Phone#"]
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48]
    usable_ref = reference if reference and reference.lower() != "n/a" else ""
    return {
        "id": "scbo:" + ((usable_ref + "-") if usable_ref else "") + slug,
        "source": "scbo",
        "country": "US",
        "title": title,
        "reference": reference,
        "solicitation": reference,
        "buyer": f.get("Purchasing Agent/Entity", ""),
        "buyerRegion": "South Carolina",
        "regions": ["South Carolina"],
        "stateCode": "SC",
        "noticeType": category,
        "method": "",
        "selection": "",
        "tradeAgreements": [],
        "opportunityRegions": ["South Carolina"],
        "commodities": [category] if category else [],
        "published": _date(f.get("Ad Publish Date", "")),
        "closes": _closes(f.get("Bid/Submittal Due Date", "")),
        "estimatedValue": "n/a",
        "contact": contact,
        "url": link.group(1) if link else edition_url,
        "documents": [link.group(1)] if link else [],
        "description": f.get("Description", "")[:2400],
        "mentions": [],
    }


def _scbo_row(f: dict, title: str, reference: str, usable_ref: str, category: str, edition_url: str) -> dict:
    contact = {}
    if f.get("Agency Project Coordinator"):
        contact["name"] = f["Agency Project Coordinator"]
    if f.get("Email"):
        contact["email"] = f["Email"]
    if f.get("Telephone"):
        contact["phone"] = f["Telephone"]
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48]
    return {
            "id": "scbo:" + ((usable_ref + "-") if usable_ref else "") + slug,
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
        }
