# -*- coding: utf-8 -*-
"""USA state-portal cluster-1 reader tests against samples captured 2026-12-06.

Run: python3 tests/test_usa_state1.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
FIX = ROOT / "tests" / "fixtures"

from ga_gpr import parse_gpr  # noqa: E402
from or_oregonbuys import parse_oregonbuys  # noqa: E402
from va_eva import parse_eva  # noqa: E402


def _read(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


def test_va_eva_sample():
    text = _read("va_solr_open_sample.json")
    assert json.loads(text)["response"]["numFound"] == 507
    assert len(parse_eva(text)) == 25


def test_ga_gpr_sample():
    text = _read("ga_eventsearch_open.json")
    assert json.loads(text)["recordsTotal"] == 491
    assert len(parse_gpr(text)) == 25


def test_oregonbuys_page1_parser():
    rows = parse_oregonbuys(_read("or_oregonbuys_table_sample.html"))
    assert len(rows) == 25, len(rows)


if __name__ == "__main__":
    test_va_eva_sample()
    test_ga_gpr_sample()
    test_oregonbuys_page1_parser()
    print("test_usa_state1: 3 tests OK")
