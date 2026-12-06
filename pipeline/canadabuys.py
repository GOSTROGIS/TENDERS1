# -*- coding: utf-8 -*-
"""CanadaBuys open tender notices -> TENDERS1 tender rows. UNFILTERED.

Gabriel, 2026-12-06: absolutely everything. The only test applied to a row is
the one the source itself applies: tenderStatus == "Open". No category,
UNSPSC, keyword, or value gate of any kind. The row keeps the source's raw
procurementCategory list and raw UNSPSC codes so the tagging layer (and any
future filter) loses nothing.

Column handling follows the published CanadaBuys open-data CSV format
(headers matched by prefix, as some headers are truncated differently
between files). Notice text topics (bid checklist mentions) are computed by
the SlipCurve relay reader; the TENDERS1 row carries the description and the
Indigenous/set-aside text detection happens in classify.py.
"""
from __future__ import annotations

import csv
import html
import io
import re

CANADABUYS_CSV = "https://canadabuys.canada.ca/opendata/pub/openTenderNotice-ouvertAvisAppelOffres.csv"
CANADABUYS_NOTICE = "https://canadabuys.canada.ca/en/tender-opportunities/tender-notice/"
DESCRIPTION_LIMIT = 2400


def _clean(raw: str) -> str:
    text = re.sub(r"<br\s*/?>|</p>|</li>", "\n", raw or "", flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text).replace("\xa0", " ")
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    return re.sub(r"\s*\n\s*", "\n", text).strip()


def _values(cell: str) -> list[str]:
    return [v.strip().lstrip("*").strip() for v in (cell or "").split("\n") if v.strip().lstrip("*").strip()]


def _col(row: dict, prefix: str) -> str:
    return next((v for k, v in row.items() if k.startswith(prefix)), "") or ""


def parse_canadabuys_all(text: str) -> list[dict]:
    """Every Open row in the CanadaBuys open file. No scope gate."""
    tenders = []
    for row in csv.DictReader(io.StringIO(text.lstrip("﻿"))):
        if _col(row, "tenderStatus-appelOffresStatut-eng").strip() != "Open":
            continue
        reference = _col(row, "referenceNumber-").strip()
        description = _clean(_col(row, "tenderDescription-descriptionAppelOffres-eng"))
        closes = _col(row, "tenderClosingDate-").strip()
        notice_url = _col(row, "noticeURL-URLavis-eng").strip()
        url = notice_url or (CANADABUYS_NOTICE + reference.lower()
                             if re.fullmatch(r"cb-\d+-\d+|WS\d+-Doc\d+", reference, re.I) else None)
        tenders.append({
            "id": "canadabuys:" + reference,
            "source": "canadabuys",
            "country": "CA",
            "title": _col(row, "title-titre-eng").strip(),
            "reference": reference,
            "solicitation": _col(row, "solicitationNumber-").strip(),
            "buyer": _col(row, "contractingEntityName-nomEntitContractante-eng").strip(),
            "buyerRegion": _col(row, "contractingEntityAddressProvince-entiteContractanteAdresseProvince-eng").strip(),
            "regions": _values(_col(row, "regionsOfDelivery-regionsLivraison-eng")),
            "noticeType": _col(row, "noticeType-avisType-eng").strip(),
            "method": _col(row, "procurementMethod-methodeApprovisionnement-eng").strip(),
            "selection": _col(row, "selectionCriteria-criteresSelection-eng").strip(),
            "tradeAgreements": _values(_col(row, "tradeAgreements-accordsCommerciaux-eng")),
            "opportunityRegions": _values(_col(row, "regionsOfOpportunity-regionAppelOffres-eng")),
            "commodities": _values(_col(row, "unspscDescription-eng")),
            "unspsc": _values(_col(row, "unspsc") or row.get("unspsc", "")),
            "categories": _values(_col(row, "procurementCategory-")),
            "published": _col(row, "publicationDate-").strip(),
            "closes": closes + "-05:00" if closes else "",
            "contact": {"name": _col(row, "contactInfoName-").strip(),
                        "email": _col(row, "contactInfoEmail-").strip(),
                        "phone": _col(row, "contactInfoPhone-").strip()},
            "url": url,
            "documents": _values(_col(row, "attachment-piecesJointes-eng"))[:12],
            "description": description[:DESCRIPTION_LIMIT] + ("…" if len(description) > DESCRIPTION_LIMIT else ""),
            "mentions": [],
        })
    return tenders
