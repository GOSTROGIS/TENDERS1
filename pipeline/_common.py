# -*- coding: utf-8 -*-
"""Shared helpers for cluster-3 readers (bmmb.py style: stdlib only)."""
from __future__ import annotations
import html, re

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
