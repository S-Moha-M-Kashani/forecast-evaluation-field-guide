"""The explorer's all-series scores must equal metrics.json (within 0.0005) and the page must stay under 30 MB.
Run from the repository root: uv run --with pytest pytest metrics/test_explorer.py"""
import json
import sys
import unittest
from pathlib import Path

here = Path(__file__).parent
sys.path.insert(0, str(here))
import explorer13  # noqa: E402


class ExplorerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bt, keep = explorer13.load()
        cls.data = explorer13.build_data(bt, keep)

    def test_totals_match_metrics_json(self):
        rows, worst = explorer13.check_against_metrics(self.data)  # raises above 0.0005
        self.assertLess(worst, explorer13.TOLERANCE)
        self.assertEqual(len(rows), 3)

    def test_axis_and_series(self):
        d = self.data
        self.assertEqual(len(d["dates"]), 392)
        self.assertEqual(d["cutoffs"][0], "2016-07-20")
        self.assertEqual(d["cutoffs"][-1], "2017-07-19")
        self.assertIn("44|PRODUCE", d["series"])
        self.assertIn("all|all", d["series"])
        self.assertEqual(len(d["series"]["44|PRODUCE"]["p"]), 392)

    def test_young_store_dropped_from_totals(self):
        n = self.data["series"]["all|all"]["n"]
        self.assertEqual(n[0], 1749)
        self.assertEqual(n[-1], 1782)

    def test_file_size(self):
        f = explorer13.OUT
        if f.exists():
            self.assertLess(f.stat().st_size / 1e6, explorer13.MAX_MB)


if __name__ == "__main__":
    unittest.main()
