# -*- coding: utf-8 -*-
"""USFS enumeration reader tests against live samples saved 2026-12-06.

Expected counts are the enumeration probe's own counts for the same
fetched pages. Run: python3 tests/test_usfs_forests.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
FIX = ROOT / "tests" / "fixtures"

from usfs_forests import is_empty_view, load_config, open_rows, parse_usfs_forest  # noqa: E402

NOW = "2026-12-06T22:16:00-07:00"  # the probe instant (forests.json probedAt);
# since #45 closes carry each forest's zone offset and open_rows compares
# true instants, so NOW is stated with its own offset too
CONFIG = {f["slug"]: f for f in load_config(str(ROOT / "pipeline" / "forests.json"))}

CASES = [  # (sample file, config slug, total dated rows, still-open rows)
    ("usfs-chippewa-timber-sales-table.html", "chippewa", 20, 0),
    ("usfs-willamette-timber-sales-table.html", "willamette", 3, 1),
    ("usfs-ottawa-timber-sales-table.html", "ottawa", 5, 5),
    ("usfs-ouachita-timber-sales-table.html", "ouachita", 24, 1),
    ("usfs-superior-timber-sales-table.html", "superior", 26, 0),
    ("usfs-chequamegon-nicolet-timber-sales-table.html", "chequamegon-nicolet", 4, 3),
]


def main():
    for fname, slug, want_rows, want_open in CASES:
        html_text = (FIX / fname).read_text(encoding="utf-8")
        rows = parse_usfs_forest(html_text, CONFIG[slug])
        assert len(rows) == want_rows, (slug, len(rows), want_rows)
        assert len(open_rows(rows, NOW)) == want_open, slug
        if rows:
            r = rows[0]
            assert r["source"] == "usfs" and r["country"] == "US"
            assert r["stateCode"] == CONFIG[slug]["state"]
            assert r["id"].startswith(f"usfs:{slug}:") and r["closes"]
    html_text = (FIX / "usfs-blackhills-empty-view.html").read_text(encoding="utf-8")
    assert is_empty_view(html_text)
    assert parse_usfs_forest(html_text, CONFIG["blackhills"]) == []
    html_text = (FIX / "usfs-sanjuan-timber-sales-table.html").read_text(encoding="utf-8")
    assert parse_usfs_forest(html_text, CONFIG["sanjuan"]) == []
    assert CONFIG["sanjuan"]["pattern"] == "C"
    assert sum(1 for f in CONFIG.values() if f["pattern"] == "A") == 108
    print("test_usfs_forests: 8 tests OK")


if __name__ == "__main__":
    main()
