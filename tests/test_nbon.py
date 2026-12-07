# -*- coding: utf-8 -*-
"""NBON parser tests — a trimmed live-shaped answer (measured 2026-12-06).

Run: python3 -m pytest tests/test_nbon.py -q  (or plain: python3 tests/test_nbon.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from nbon import nbon_open_count, parse_nbon  # noqa: E402

ANSWER = """
<table>
<tr><td class="searchResultsNumber"><a href="showDoc?disID=11">&nbsp;DOC-001</a></td>
<td class="searchResultsBody">City of Example</td>
<td class="searchResultsBody">2026/11/30 09:00</td>
<td class="searchResultsBody">2027/01/15 14:00</td></tr>
<tr><td class="searchResultsTitle">Road paving and watermain renewal</td></tr>
<tr><td class="searchResultsNumberAlternateBG"><a href="showDoc?disID=12">&nbsp;DOC-002</a></td>
<td class="searchResultsBodyAlternateBG">Universit&eacute; d'Exemple</td>
<td class="searchResultsBodyAlternateBG">2026/12/01 08:30</td>
<td class="searchResultsBodyAlternateBG">2026/12/20 13:30</td></tr>
<tr><td class="searchResultsTitleAlternateBG">Nursery fertilizer 2027</td></tr>
</table>
"""


def test_both_row_styles_parse():
    rows = parse_nbon(ANSWER)
    assert [r["reference"] for r in rows] == ["DOC-001", "DOC-002"]
    assert nbon_open_count(ANSWER) == 2


def test_row_shape_and_atlantic_times():
    rows = parse_nbon(ANSWER)
    first = rows[0]
    assert first["id"] == "nbon:DOC-001"
    assert first["source"] == "nbon"
    assert first["buyer"] == "City of Example"
    assert first["stateCode"] == "NB"
    # January is standard time in Atlantic Canada (-04:00); December too.
    assert first["closes"] == "2027-01-15T14:00:00-04:00"
    assert rows[1]["closes"] == "2026-12-20T13:30:00-04:00"
    assert first["url"] == "https://nbon-rpanb.gnb.ca/"


def test_row_without_document_number_is_skipped():
    assert parse_nbon('<td class="searchResultsNumber">x</td>') == []


if __name__ == "__main__":
    test_both_row_styles_parse()
    test_row_shape_and_atlantic_times()
    test_row_without_document_number_is_skipped()
    print("test_nbon: 3 tests OK")
