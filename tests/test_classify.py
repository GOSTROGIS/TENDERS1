# -*- coding: utf-8 -*-
"""Classifier + unfiltered CanadaBuys parser tests. Run: python3 -m pytest tests/ -q
(or plain: python3 tests/test_classify.py)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from classify import classify  # noqa: E402
from canadabuys import parse_canadabuys_all  # noqa: E402


def test_nothing_is_dropped_and_other_is_the_floor():
    row = classify({"title": "Supply of office paper", "description": "", "buyer": "X"})
    assert row["jobTypes"] == ["other"]


def test_unspsc_segment_tags_construction():
    row = classify({"title": "x", "commodities": ["72101500 building maintenance"], "unspsc": ["72101500"]})
    assert "construction" in row["jobTypes"]


def test_sam_style_codes_tag_gis():
    row = classify({"title": "x", "commodities": ["NAICS 541370", "PSC T002"]})
    assert "gis-data" in row["jobTypes"]


def test_forestry_keyword_fr():
    row = classify({"title": "Travaux de sylviculture 2027", "description": "", "buyer": "MRNF"})
    assert "forestry" in row["jobTypes"]


def test_indigenous_psib_text():
    row = classify({"title": "Janitorial services", "description": "This procurement is set aside under the Procurement Strategy for Indigenous Business (PSIB)."})
    assert row["indigenous"] is True
    assert row["jobTypes"] == ["other"]  # janitorial is not gated out; it is tagged other


CSV = """title-titre-eng,referenceNumber-numeroReference,tenderStatus-appelOffresStatut-eng,unspsc,unspscDescription-eng,procurementCategory-categorieApprovisionnement,tenderClosingDate-appelOffresDateCloture
"Office paper",cb-1,Open,14111500,paper,GD,2027-01-01
"Road paving",cb-2,Open,72141000,paving,CNST,2027-01-01
"Closed thing",cb-3,Closed,72141000,paving,CNST,2027-01-01
"""


def test_canadabuys_unfiltered_keeps_goods_drops_only_closed():
    rows = parse_canadabuys_all(CSV)
    assert [r["reference"] for r in rows] == ["cb-1", "cb-2"]
    assert rows[0]["categories"] == ["GD"] and rows[0]["unspsc"] == ["14111500"]


if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
