# -*- coding: utf-8 -*-
"""Regression: browser-lane closes must shed at their TRUE instant.

Before the 2026-12-09 fix, the PlanetBids/DemandStar stores carried
closes as naive local time exactly as displayed and
build_list.still_open read a naive value as UTC — so a row displayed
as closing 2:00 PM Pacific shed at 14:00Z instead of 22:00Z, up to
8 hours early (republication #42: Carlsbad 27970-147973, displayed
11:00 AM PST = 19:00Z, shed at the 11:21:49Z build). The converters
now store closes with the UTC offset of the displayed zone via
pipeline/_common.zoned_iso; these tests pin that behaviour.

Republication #45 (2026-12-09) completed the migration for the
remaining naive-close sources found by the #43 survey — the USA city
fetchers (Austin, LA RAMP, NYC), the Philadelphia hub (whose CARTO
timestamps are UTC as stored and now carry +00:00 explicitly), USFS
(per-forest zones from the forests.json state evidence), and the other
browser-lane stores (COMMBUYS, NC eVP, OregonBuys, SF City Partner,
PEI, Houston, Miami-Dade timed rows). StillOpenMigratedSources pins
one true-instant case per migrated source family.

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


class StillOpenMigratedSources(unittest.TestCase):
    """#45: one true-instant case per source family migrated after the
    #43 survey. Each uses the zone its producer now applies."""

    def test_austin_afo_central(self):
        # Austin AFO due 5:00 PM Central = 23:00Z.
        row = {"closes": zoned_iso("2026-12-09T17:00:00", "America/Chicago")}
        self.assertTrue(still_open(row, at("2026-12-09T22:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-09T23:30:00Z")))

    def test_la_ramp_is_los_angeles_pacific(self):
        # LA RAMP is the City of Los Angeles (data.lacity.org): its
        # floating closedate is Pacific. 10:00 PM Pacific = 06:00Z next day.
        row = {"closes": zoned_iso("2026-12-22T22:00:00", "America/Los_Angeles")}
        self.assertEqual(row["closes"], "2026-12-22T22:00:00-08:00")
        self.assertTrue(still_open(row, at("2026-12-23T05:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-23T07:00:00Z")))

    def test_nyc_crol_eastern(self):
        # NYC City Record due 4:00 PM Eastern = 21:00Z.
        row = {"closes": zoned_iso("2026-12-09T16:00:00", "America/New_York")}
        self.assertTrue(still_open(row, at("2026-12-09T20:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-09T22:00:00Z")))

    def test_phl_hub_utc_made_explicit(self):
        # PHL CARTO stores UTC (Z): 05:00Z is midnight EST expressed in
        # UTC. The migrated closes keeps that instant with +00:00 — it
        # must NOT be relabelled America/New_York.
        row = {"closes": "2026-12-21T05:00:00+00:00"}
        self.assertTrue(still_open(row, at("2026-12-21T04:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-21T06:00:00Z")))

    def test_commbuys_massachusetts_eastern(self):
        # COMMBUYS bid opening 11:00 AM Eastern = 16:00Z.
        row = {"closes": zoned_iso("2026-12-21T11:00:00", "America/New_York")}
        self.assertTrue(still_open(row, at("2026-12-21T15:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-21T17:00:00Z")))

    def test_nc_evp_north_carolina_eastern(self):
        # NC eVP opening 2:00 PM Eastern = 19:00Z.
        row = {"closes": zoned_iso("2027-01-06T14:00:00", "America/New_York")}
        self.assertTrue(still_open(row, at("2027-01-06T18:00:00Z")))
        self.assertFalse(still_open(row, at("2027-01-06T20:00:00Z")))

    def test_oregonbuys_pacific(self):
        # OregonBuys bid opening 2:00 PM Pacific = 22:00Z.
        row = {"closes": zoned_iso("2026-12-18T14:00:00", "America/Los_Angeles")}
        self.assertTrue(still_open(row, at("2026-12-18T21:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-18T23:00:00Z")))

    def test_sf_citypartner_own_pdt_label(self):
        # SF City Partner rows carry their own label: a May PDT close
        # resolves to the daylight offset. 2:00 PM PDT = 21:00Z.
        row = {"closes": zoned_iso("2027-05-31T14:00:00", "PDT")}
        self.assertEqual(row["closes"], "2027-05-31T14:00:00-07:00")
        self.assertTrue(still_open(row, at("2027-05-31T20:00:00Z")))
        self.assertFalse(still_open(row, at("2027-05-31T22:00:00Z")))

    def test_pei_atlantic(self):
        # PEI listing close 12:00 PM Atlantic (AST, -04:00) = 16:00Z.
        row = {"closes": zoned_iso("2026-12-17T12:00:00", "America/Halifax")}
        self.assertEqual(row["closes"], "2026-12-17T12:00:00-04:00")
        self.assertTrue(still_open(row, at("2026-12-17T15:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-17T17:00:00Z")))

    def test_houston_own_cst_label(self):
        # Houston rows are labelled CST by the portal itself.
        row = {"closes": zoned_iso("2026-12-07T11:30:00", "CST")}
        self.assertEqual(row["closes"], "2026-12-07T11:30:00-06:00")
        self.assertTrue(still_open(row, at("2026-12-07T17:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-07T18:00:00Z")))

    def test_miamidade_timed_row_eastern(self):
        # Only Miami-Dade's 4 detail-verified timed rows migrated;
        # 2:00 PM Eastern = 19:00Z. The 21 date-only rows are untouched.
        row = {"closes": zoned_iso("2026-12-16T14:00:00", "America/New_York")}
        self.assertTrue(still_open(row, at("2026-12-16T18:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-16T20:00:00Z")))
        # The date-only rows are untouched by the migration and keep
        # the standing date-only reading (the date's 00:00Z).
        self.assertTrue(still_open({"closes": "2026-12-09"}, at("2026-12-08T12:00:00Z")))
        self.assertFalse(still_open({"closes": "2026-12-09"}, at("2026-12-09T12:00:00Z")))

    def test_usfs_per_forest_zones(self):
        import usfs_forests
        cfg = {f["slug"]: f for f in usfs_forests.load_config()}
        # Idaho splits at the Salmon River: Boise NF is Mountain,
        # Idaho Panhandle NF is Pacific.
        self.assertEqual(usfs_forests.forest_zone(cfg["boise"]), "America/Boise")
        self.assertEqual(usfs_forests.forest_zone(cfg["idahopanhandle"]),
                         "America/Los_Angeles")
        # A Boise sale at 10:00 AM Mountain (Dec) = 17:00Z.
        row = {"closes": usfs_forests._zoned(
            "2026-12-16T10:00:00", usfs_forests.forest_zone(cfg["boise"]))}
        self.assertEqual(row["closes"], "2026-12-16T10:00:00-07:00")
        self.assertTrue(still_open(row, at("2026-12-16T16:00:00Z")))
        self.assertFalse(still_open(row, at("2026-12-16T18:00:00Z")))
        # Arizona never observes DST: a July close is still -07:00.
        row = {"closes": usfs_forests._zoned(
            "2027-07-01T10:00:00", usfs_forests.forest_zone(cfg["apache-sitgreaves"]))}
        self.assertEqual(row["closes"], "2027-07-01T10:00:00-07:00")

    def test_usfs_boundary_forests_stay_naive(self):
        import usfs_forests
        cfg = {f["slug"]: f for f in usfs_forests.load_config()}
        for slug in ("ottawa", "dpg", "nebraska"):
            self.assertIsNone(usfs_forests.forest_zone(cfg[slug]), slug)
            naive = "2026-12-29T14:00:00"
            self.assertEqual(
                usfs_forests._zoned(naive, usfs_forests.forest_zone(cfg[slug])), naive)


if __name__ == "__main__":
    unittest.main()
