# -*- coding: utf-8 -*-
"""USA cluster-3 reader tests against the live samples captured 2026-12-06.

Run: python3 tests/test_usa_cluster3.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
FIX = ROOT / "tests" / "fixtures"

from cherokee import parse_cherokee  # noqa: E402
from mn_dnr import parse_mn_dnr  # noqa: E402
from navajo import parse_navajo  # noqa: E402
from usfs import parse_usfs  # noqa: E402
from wa_dnr import parse_wa_dnr  # noqa: E402


def _read(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


def test_cherokee_page1():
    rows = parse_cherokee(_read("cherokee-page1.html"))
    assert len(rows) == 10, len(rows)
    assert all(r["source"] == "cherokee" and r["id"].startswith("cherokee:") for r in rows)
    assert all("[Status: Active]" in r["description"] for r in rows)


def test_navajo_bid_numbers():
    rows = parse_navajo(_read("navajo-rfp-2026.html"))
    assert len(rows) == 26, len(rows)
    assert all(r["closes"] == "" for r in rows)  # due dates live in the PDFs — never guessed


def test_wa_dnr_sales():
    rows = parse_wa_dnr(_read("wa-dnr-upcoming-auctions-table.html"))
    assert len(rows) == 25, len(rows)
    assert all(r["stateCode"] == "WA" for r in rows)


def test_mn_dnr_calendar():
    rows = parse_mn_dnr(_read("mn-dnr-calendar.html"))
    assert len(rows) == 67, len(rows)


def test_usfs_chippewa():
    rows = parse_usfs(_read("usfs-chippewa-timber-sales-table.html"),
                      "https://www.fs.usda.gov/r09/chippewa/forest-products/timber-sales")
    assert len(rows) >= 10, len(rows)  # table excerpt of the 20-row live page


if __name__ == "__main__":
    test_cherokee_page1()
    test_navajo_bid_numbers()
    test_wa_dnr_sales()
    test_mn_dnr_calendar()
    test_usfs_chippewa()
    print("test_usa_cluster3: 5 tests OK")
