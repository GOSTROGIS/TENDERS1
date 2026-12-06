# -*- coding: utf-8 -*-
"""Quebec BMMB (Bureau de mise en marche des bois) timber auctions -> rows.

Public list: https://encheres.forets.gouv.qc.ca/Auction/Auctions/ ("Ventes en
cours"). The site's robots.txt explicitly Allows the auction list paths.
Each sale row carries: appel d'offres number, type de vente, prix de depart,
and either a closing date/time (HE = heure de l'Est) or "Vente en continu"
(continuous sale — no closing date; the row stays open). The detail URL uses
the same hash token the row's AfficherIcones(...) call carries.
UNFILTERED: every sale on the page is a row.
"""
from __future__ import annotations

import html
import re

BMMB_LIST = "https://encheres.forets.gouv.qc.ca/Auction/Auctions/"
BMMB_BASE = "https://encheres.forets.gouv.qc.ca"


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def parse_bmmb(text: str) -> list[dict]:
    tenders = []
    seen = set()
    for row_html in re.findall(r"<tr[^>]*>(.*?)</tr>", text or "", re.S | re.I):
        plain = _text(row_html)
        ref_match = re.search(r"appel d'offres\s+([A-Z]{2}\d{4}[A-Z]{2}\d+)", plain)
        if not ref_match:
            continue
        reference = ref_match.group(1)
        if reference in seen:
            continue
        seen.add(reference)
        token = re.search(r'AfficherIcones\("([^"]+)"', row_html)
        sale_type = re.search(r"Type de vente:\s*(.+?)\s*Prix de départ:", plain)
        price = re.search(r"Prix de départ:\s*([\d\s\u00a0]+)\s*\$", plain)
        closing = re.search(r"Date de fin:\s*(\d{4}-\d{2}-\d{2})\s+(\d{1,2}:\d{2})", plain)
        tenders.append({
            "id": "bmmb:" + reference,
            "source": "bmmb",
            "country": "CA",
            "title": "Vente de bois BMMB " + reference + (" — " + sale_type.group(1) if sale_type else ""),
            "reference": reference,
            "solicitation": reference,
            "buyer": "Bureau de mise en marché des bois (Québec)",
            "buyerRegion": "Quebec",
            "regions": ["Quebec"],
            "stateCode": "QC",
            "noticeType": "Timber auction",
            "method": "Auction",
            "selection": "",
            "tradeAgreements": [],
            "opportunityRegions": ["Quebec"],
            "commodities": ["Timber sale / vente de bois"],
            "published": "",
            "closes": (closing.group(1) + "T" + closing.group(2) + ":00-05:00") if closing else "",
            "estimatedValue": ("CAD " + re.sub(r"[\s\u00a0]+", "", price.group(1))) if price else "n/a",
            "contact": {},
            "url": (BMMB_BASE + "/Auction/Auctions/Details/" + token.group(1)) if token else BMMB_LIST,
            "documents": [],
            "description": plain[:600],
            "mentions": [],
        })
    return tenders
