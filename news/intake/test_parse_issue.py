#!/usr/bin/env python3
"""Suite for parse_issue.py — SOM-DOC-11165.

Runs the fixture issue end to end (records asserted field by field), the
real seed issue (Hybrid's 2026-12-08 roundup: counts, tally reconciliation,
spot fields), and the failure modes the honesty rules exist for.
Run: python3 test_parse_issue.py   (exit 0 = all pass)
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from parse_issue import parse_issue  # noqa: E402

HERE = Path(__file__).parent


def load(rel):
    return (HERE / rel).read_text()


class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parsed = parse_issue(load("fixtures/mini-issue.txt"),
                                 json.loads(load("fixtures/mini-issue.annotations.json")))
        cls.recs = {r["id"]: r for r in cls.parsed["records"]}

    def test_counts_and_tally(self):
        self.assertEqual(len(self.parsed["records"]), 4)
        self.assertEqual(self.parsed["issue"]["item_count"], 4)
        self.assertEqual(self.parsed["issue"]["funding_sum_usd_m"], 15.0)
        self.assertEqual(self.parsed["issue"]["tally_figures_usd_m"], [15.0])
        self.assertEqual(self.parsed["issue"]["id"], "2027-01-01-fixture-daily")

    def test_funding_record(self):
        r = self.recs["acme-photonics"]
        self.assertEqual(r["company"], "Acme Photonics")
        self.assertEqual(r["section"], "funding")
        self.assertEqual(r["amount_usd_m"], 10.0)
        self.assertEqual(r["amount_text"], "$10M")
        self.assertIsNone(r["total_funding_usd_m"])
        self.assertIsNone(r["place"])
        self.assertEqual(r["heat"], 0.95)
        self.assertEqual(r["gloss"],
                         "Acme Photonics raised $10M at a $40M valuation to build "
                         "lasers for fixture inference. Test Capital led the round.")

    def test_handle_led_record_with_total(self):
        r = self.recs["widgetlabs"]
        self.assertEqual(r["company"], "Widget Labs (@widgetlabs)")
        self.assertEqual(r["amount_usd_m"], 5.0)
        self.assertEqual(r["total_funding_usd_m"], 9.0)
        self.assertEqual(r["heat"], 0.15)

    def test_no_amount_records(self):
        for rid in ("fixture-model-1", "fixturebot"):
            self.assertIsNone(self.recs[rid]["amount_usd_m"])
            self.assertEqual(self.recs[rid]["heat"], 0.1)
        self.assertEqual(self.recs["fixture-model-1"]["section"], "models-tools")

    def test_placed_only_with_basis(self):
        r = self.recs["fixturebot"]
        self.assertEqual(r["place_anchor"], "united-states")
        self.assertIn("stated in item", r["place_basis"])
        placed = [x for x in self.parsed["records"] if x["place"]]
        self.assertEqual(len(placed), 1)


class SeedRoundup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parsed = parse_issue(
            load("issues/2026-12-08-hybrid-roundup.txt"),
            json.loads(load("issues/2026-12-08-hybrid-roundup.annotations.json")))
        cls.recs = {r["id"]: r for r in cls.parsed["records"]}

    def test_counts(self):
        self.assertEqual(len(self.parsed["records"]), 24)
        funding = [r for r in self.parsed["records"] if r["section"] == "funding"]
        self.assertEqual(len(funding), 14)
        self.assertTrue(all(r["amount_usd_m"] for r in funding))
        placed = [r for r in self.parsed["records"] if r["place"]]
        self.assertEqual({r["id"] for r in placed},
                         {"bites", "quickbooks-in-claude",
                          "ec-dma-gatekeepers", "doj-nvidia-diversion"})

    def test_tally_reconciles_to_authors_numbers(self):
        iss = self.parsed["issue"]
        self.assertEqual(iss["tally_figures_usd_m"], [493.2, 355.0, 848.2])
        self.assertEqual(iss["funding_sum_usd_m"], 848.2)
        ai_only = round(sum(r["amount_usd_m"] for r in self.parsed["records"]
                            if r["section"] == "funding"
                            and r["id"] != "atom-computing"), 4)
        self.assertEqual(ai_only, 493.2)  # the author's 13-company tally

    def test_spot_fields(self):
        self.assertEqual(self.recs["atom-computing"]["amount_usd_m"], 355.0)
        self.assertEqual(self.recs["obin"]["total_funding_usd_m"], 35.0)
        self.assertEqual(self.recs["white-circle"]["amount_usd_m"], 60.0)
        self.assertIsNone(self.recs["muse-ember-1-1"]["amount_usd_m"])  # prices are not raises
        self.assertIsNone(self.recs["beam-2"]["amount_usd_m"])
        self.assertEqual(len(self.recs["doj-nvidia-diversion"]["cross_links"]), 1)
        self.assertEqual(self.recs["litellm"]["amount_usd_m"], 24.7)

    def test_heat_ordering(self):
        h = {k: v["heat"] for k, v in self.recs.items()}
        self.assertGreater(h["atom-computing"], h["epana-biotech"])
        self.assertGreater(h["epana-biotech"], h["apptor-ai"])
        self.assertEqual(h["atom-computing"], 0.95)
        self.assertEqual(h["nano-banana-3"], 0.1)

    def test_every_amount_traces(self):
        for r in self.parsed["records"]:
            if r["amount_text"]:
                self.assertIn(r["amount_text"], r["item_text"])


class HonestyRules(unittest.TestCase):
    def test_place_without_basis_refused(self):
        ann = json.loads(load("fixtures/mini-issue.annotations.json"))
        del ann["records"]["fixturebot"]["place_basis"]
        with self.assertRaises(ValueError):
            parse_issue(load("fixtures/mini-issue.txt"), ann)

    def test_tally_mismatch_refused(self):
        txt = load("fixtures/mini-issue.txt").replace("$15M across 2", "$16M across 2")
        with self.assertRaises(ValueError):
            parse_issue(txt, json.loads(load("fixtures/mini-issue.annotations.json")))

    def test_orphan_annotation_refused(self):
        ann = json.loads(load("fixtures/mini-issue.annotations.json"))
        ann["records"]["ghost"] = {"company": "Ghost", "match": "no such text anywhere"}
        with self.assertRaises(ValueError):
            parse_issue(load("fixtures/mini-issue.txt"), ann)


if __name__ == "__main__":
    unittest.main(verbosity=2)
