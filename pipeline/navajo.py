# -*- coding: utf-8 -*-
"""Navajo Nation Office of the Controller RFP list (nnooc.org) -> rows.

Public list: https://www.nnooc.org/request-for-proposals-2026/
(robots.txt: 404 — no disallow). Each entry is an Elementor block pairing a
solicitation PDF link (/wp-content/uploads/documents/RFP/<num>/<title>.pdf)
with a text block "Navajo Nation <buyer> / BID No. NN-NN-NNNNXX" (suffix SB /
DB / JB ...; RE-BID and ADDENDUM markers appear in the text). The list page
prints NO due dates — they live inside the PDFs — so closes stays "" (n/a),
never guessed. Title comes from the PDF filename. Navajo Business
Opportunity Act / Navajo preference applies -> mentions flag.
"""
from __future__ import annotations
import re, urllib.parse
from _common import row_base, text

LIST_URL = "https://www.nnooc.org/request-for-proposals-2026/"
# List text varies: "BID No. 26-02-4027SB", "RE-BID 26-06-4170SB", and
# "RE-BID No. 26-08-4267SB" (the last splits RE-BID and No. across tags).
BID_RE = re.compile(r"(\d{2}-\d{2}-\d{4}[A-Z]{2})")

def parse_navajo(html_text: str) -> list[dict]:
    tenders, seen = [], set()
    # Split on PDF anchors; each chunk pairs one PDF with the nearest Bid No.
    for m in re.finditer(r'href="([^"]+\.pdf)"[^>]*>(.*?)</a>', html_text or "", re.S | re.I):
        url = m.group(1)
        tail = (html_text[m.end():m.end() + 3000])
        bid = BID_RE.search(tail)
        if not bid: continue
        ref = re.sub(r"\s+", " ", bid.group(1)).strip()
        if ref in seen: continue
        seen.add(ref)
        fname = text(m.group(2)) or urllib.parse.unquote(url.rsplit("/", 1)[-1])
        title = re.sub(r"\.pdf$", "", fname, flags=re.I)
        buyer_m = re.search(r"Navajo Nation\s+([^<]{3,80}?)\s*(?:<br|BID No)", tail)
        buyer = ("Navajo Nation " + text(buyer_m.group(1))) if buyer_m else "Navajo Nation"
        addendum = "ADDENDUM" in tail[:1500].upper()
        tenders.append(row_base(
            id="navajo:" + ref, source="navajo", title=title, reference=ref,
            solicitation=ref, buyer=buyer, buyerRegion="Arizona",
            regions=["Arizona", "New Mexico", "Utah"], stateCode="AZ",
            noticeType="Request for Proposals", method="",
            url=LIST_URL, documents=[{"name": title + ".pdf", "url": urllib.parse.urljoin(LIST_URL, url)}],
            description=("Addendum posted. " if addendum else "") + f"Bid No. {ref}; due date inside the solicitation PDF (not printed on the list page).",
            mentions=["Navajo preference (Navajo Business Opportunity Act)"]))
    return tenders
