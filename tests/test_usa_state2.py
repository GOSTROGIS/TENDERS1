# -*- coding: utf-8 -*-
"""USA state-portal cluster-2 reader tests against samples captured 2026-12-06.

Run: python3 tests/test_usa_state2.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
FIX = ROOT / "tests" / "fixtures"

from commbuys import commbuys_reported_total, parse_commbuys  # noqa: E402
from ctsource import ctsource_reported_total, parse_ctsource  # noqa: E402
from dcocp import parse_dcocp_search  # noqa: E402
from scbo import parse_scbo_index  # noqa: E402


def _read(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


def test_scbo_index_counts():
    cats = parse_scbo_index(_read("scbo-online-edition.html"))
    assert len(cats) == 15, len(cats)
    assert sum(c["reported"] for c in cats) == 452


def test_ctsource_page1():
    text = _read("ctsource-search-open-page1.json")
    assert ctsource_reported_total(text) == 185
    assert len(parse_ctsource(text)) == 10


def test_dcocp_search():
    rows = parse_dcocp_search(_read("dcocp-search-open.json"))
    assert len(rows) == 24, len(rows)
    assert all(r["source"] == "dcocp" for r in rows)


def test_commbuys_page1_parser():
    text = _read("commbuys-openbids-results-excerpt.html")
    assert commbuys_reported_total(text) == 845
    assert len(parse_commbuys(text)) == 25


if __name__ == "__main__":
    test_scbo_index_counts()
    test_ctsource_page1()
    test_dcocp_search()
    test_commbuys_page1_parser()
    print("test_usa_state2: 4 tests OK")
