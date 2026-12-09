# -*- coding: utf-8 -*-
"""Regression: browser-lane closes must shed at their TRUE instant.

Before the 2026-12-09 fix, the PlanetBids/DemandStar stores carried
closes as naive local time exactly as displayed and
build_list.still_open read a naive value as UTC — so a row displayed
as closing 2:00 PM Pacific shed at 14:00Z instead of 22:00Z, up to
8 hours early (republication #42: Carlsbad 27970-147973, displayed
11:00 AM PST = 19:00Z, shed at the 11:21:49Z build). The converters
now store closes with the UTC offset of the displayed zone via
pipeline/_common.zoned_iso; these tests pin that behaviour:

    python3 -m unittest tests.test_still_open_zones -v
"""
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from _common import zoned_iso  # noqa: E402
from build_list import still_open  # noqa: E402


def at(iso_z: str) -> dt.datetime:
    return dt.datetime.fromisoformat(iso_z.replace("Z", "+00:00"))


class ZonedIso(unittest.TestCase):
    def test_pacific_winter_offset(self):
        self.assertEqual(zoned_iso("2026-12-09T11:00:00", "PST"),
                         "2026-12-09T11:00:00-08:00")

    def test_label_selects_zone_family_not_fixed_offset(self):
        # A "PST" label on a July date means Pacific time: zoneinfo
        # resolves the daylight offset in force on that date.
        self.assertEqual(zoned_iso("2026-07-01T14:00:00", "PST"),
                         "2026-07-01T14:00:00-07:00")

    def test_eastern_and_central_names_and_labels(self):
        self.assertEqual(zoned_iso("2026-12-09T14:00:00", "Eastern"),
                         "2026-12-09T14:00:00-05:00")
        self.assertEqual(zoned_iso("2026-12-09T14:00:00", "EST"),
                         "2026-12-09T14:00:00-05:00")
        self.assertEqual(zoned_iso("2026-12-09T14:00:00", "Central"),
                         "2026-12-09T14:00:00-06:00")
        self.assertEqual(zoned_iso("2026-12-09T14:00:00", "CST"),
                         "2026-12-09T14:00:00-06:00")

    def test_unevidenced_zone_is_never_guessed(self):
        naive = "2026-12-09T14:00:00"
        self.assertEqual(zoned_iso(naive, None), naive)
        self.assertEqual(zoned_iso(naive, ""), naive)
        self.assertEqual(zoned_iso(naive, "NOPE"), naive)
        self.assertEqual(zoned_iso("", "PST"), "")

    def test_already_aware_value_passes_through(self):
        aware = "2026-12-09T14:00:00+00:00"
        self.assertEqual(zoned_iso(aware, "PST"), aware)


class StillOpenZones(unittest.TestCase):
    def test_pacific_row_open_at_20z_closed_at_23z(self):
        # "today 2:00 PM Pacific" (December) = 22:00Z.
        row = {"closes": zoned_iso("2026-12-09T14:00:00", "PST")}
        self.assertTrue(still_open(row, at("2026-12-09T20:00:00Z")))
        self.assertTrue(still_open(row, at("2026-12-09T21:59:59Z")))
        self.assertFalse(still_open(row, at("2026-12-09T23:00:00Z")))

    def test_eastern_row_at_its_true_instant(self):
        # 2:00 PM Eastern (December) = 19:00Z.
        row = {"closes": zoned_iso("2026-12-09T14:00:00", "Eastern")}
        self.assertTrue(still_open(row, at("2026-12-09T18:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-09T20:00:00Z")))

    def test_central_row_at_its_true_instant(self):
        # 2:00 PM Central (December) = 20:00Z.
        row = {"closes": zoned_iso("2026-12-09T14:00:00", "CST")}
        self.assertTrue(still_open(row, at("2026-12-09T19:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-09T21:00:00Z")))

    def test_carlsbad_row_would_have_survived_the_42_build(self):
        # The #42 build ran 2026-12-09T11:21:49Z; Carlsbad's true
        # close is 19:00Z. With the offset stored, the row is open
        # at that build clock and sheds only at its true instant.
        row = {"closes": zoned_iso("2026-12-09T11:00:00", "PST")}
        self.assertTrue(still_open(row, at("2026-12-09T11:21:49Z")))
        self.assertTrue(still_open(row, at("2026-12-09T18:59:59Z")))
        self.assertFalse(still_open(row, at("2026-12-09T19:00:01Z")))

    def test_naive_row_keeps_the_standing_as_utc_treatment(self):
        # Sources whose closes carries no evidenced zone stay naive
        # and keep the pre-fix reading — the fix changes only what
        # the browser-lane converters store.
        row = {"closes": "2026-12-09T11:00:00"}
        self.assertFalse(still_open(row, at("2026-12-09T11:21:49Z")))
        self.assertTrue(still_open(row, at("2026-12-09T10:00:00Z")))


if __name__ == "__main__":
    unittest.main()
