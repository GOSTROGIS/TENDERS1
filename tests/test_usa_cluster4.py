# -*- coding: utf-8 -*-
"""USA cluster-4 reader tests against samples captured 2026-12-06.

Run: python3 tests/test_usa_cluster4.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
FIX = ROOT / "tests" / "fixtures"

from austin import parse_austin  # noqa: E402
from chicago import parse_chicago  # noqa: E402
from la_ramp import parse_la_ramp  # noqa: E402
from nyc_crol import parse_nyc_crol  # noqa: E402
from phl_hub import parse_phl_hub  # noqa: E402
from txdot_facilities import parse_txdot_facilities  # noqa: E402


def _read(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


def test_la_ramp():
    assert len(parse_la_ramp(_read("la-ramp-full.json"))) == 215


def test_nyc_crol_sample():
    rows = parse_nyc_crol(_read("nyc-crol-open-solicitations-sample.json"))
    assert len(rows) == 40, len(rows)  # the saved sample is 40 of the 195-row open query


def test_phl_hub():
    assert len(parse_phl_hub(_read("phl-hub-carto.json"))) == 106


def test_chicago():
    assert len(parse_chicago(_read("chicago-solicitations.html"))) == 94


def test_austin():
    assert len(parse_austin(_read("austin-active-solicitations.html"))) == 22


def test_txdot_facilities():
    assert len(parse_txdot_facilities(_read("txdot-facilities-letting.html"))) == 86


if __name__ == "__main__":
    test_la_ramp()
    test_nyc_crol_sample()
    test_phl_hub()
    test_chicago()
    test_austin()
    test_txdot_facilities()
    print("test_usa_cluster4: 6 tests OK")
