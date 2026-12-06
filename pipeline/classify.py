# -*- coding: utf-8 -*-
"""TENDERS1 job-type classifier — a TAGGING layer, never a gate.

Gabriel, 2026-12-06: ingestion is unfiltered; absolutely everything from every
integrated source is published. This module only *adds* `jobTypes` tags to a
row (plus the Indigenous flag). It never drops, hides, or reorders a row.
Rows matching nothing are tagged ["other"].

Tagging evidence, in order of strength:
  1. Structured codes the source itself carries (UNSPSC, NAICS, PSC, NIGP,
     CanadaBuys procurementCategory) — kept verbatim on the row regardless.
  2. Keyword matches over title + description + buyer, EN + FR.

The same rules are mirrored in pipeline/classify.js for the browser board;
tests/test_classify.py pins both to the same fixtures.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

TAXONOMY = json.loads((Path(__file__).resolve().parents[1] / "taxonomy" / "taxonomy.json").read_text(encoding="utf-8"))
JOB_TYPES = [jt for jt in TAXONOMY["jobTypes"] if jt["id"] != "other"]

_INDIGENOUS = re.compile(
    r"procurement strategy for indigenous business|\bPSIB\b|indigenous business directory|"
    r"set[- ]aside for indigenous|indigenous set[- ]aside|"
    r"first nation|tribal council|inuit|métis|metis nation|"
    r"on[- ]reserve|reserve lands|indigenous lands|"
    r"stratégie d'approvisionnement auprès des entreprises autochtones|entreprise autochtone|première nation",
    re.I)


def _codes(row: dict) -> dict:
    """Structured codes from a tender row, in the shapes the existing readers emit."""
    unspsc = []
    for c in row.get("commodities") or []:
        unspsc.append(str(c))
    return {
        "unspsc_text": " ".join(unspsc + [str(c) for c in row.get("unspsc") or []]),
        "naics": [str(c) for c in row.get("naics") or []] + re.findall(r"NAICS\s+(\d+)", " ".join(unspsc)),
        "psc": [str(c) for c in row.get("psc") or []] + re.findall(r"PSC\s+([A-Z]\d*)", " ".join(unspsc)),
        "categories": [str(c) for c in row.get("categories") or []],
    }


def classify(row: dict) -> dict:
    """Return a copy of `row` with `jobTypes` and `indigenous` added. Never filters."""
    codes = _codes(row)
    text = " ".join(str(row.get(k) or "") for k in ("title", "description", "buyer")).lower()
    tags: list[str] = []
    for jt in JOB_TYPES:
        hit = False
        seg = codes["unspsc_text"]
        for s in jt.get("unspscSegments", []):
            if re.search(r"(?<!\d)" + s + r"\d{4}", seg):
                hit = True
        for cl in jt.get("unspscClasses", []):
            if re.search(r"(?<!\d)" + cl + r"\d{2}", seg):
                hit = True
        for p in jt.get("naicsPrefixes", []):
            if any(n.startswith(p) for n in codes["naics"]):
                hit = True
        for p in jt.get("pscPrefixes", []):
            if any(x.upper().startswith(p) for x in codes["psc"]):
                hit = True
        if not hit:
            for kw in jt.get("keywords", []):
                if kw.lower() in text:
                    hit = True
                    break
        if hit:
            tags.append(jt["id"])
    out = dict(row)
    out["jobTypes"] = tags or ["other"]
    mentions_text = " ".join(
        q for m in row.get("mentions") or [] for q in m.get("quotes") or [])
    haystack = " ".join([text, mentions_text.lower(),
                         str(row.get("buyer") or "").lower(),
                         " ".join(str(r) for r in row.get("regions") or []).lower()])
    out["indigenous"] = bool(_INDIGENOUS.search(haystack)) or any(
        m.get("key") in ("indigenous", "set_aside") for m in row.get("mentions") or [])
    return out


def classify_all(rows: list[dict]) -> list[dict]:
    return [classify(r) for r in rows]
