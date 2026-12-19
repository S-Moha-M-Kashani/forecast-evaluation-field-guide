"""Run from the repository root with the forecast outputs and Kaggle data available."""
import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NEEDS = [ROOT / "outputs/backtest13.csv.gz", ROOT / "data/train.csv", ROOT / "outputs/series_gbm.json"]


@unittest.skipUnless(all(p.exists() for p in NEEDS), "needs the forecast outputs and the Kaggle data (see the run order)")
class HoldoutIsolationTest(unittest.TestCase):
    def test_cv_markups_use_only_the_other_cv_windows(self):
        forecasts = pd.read_csv(NEEDS[0], parse_dates=["cutoff"])
        training = pd.read_csv(NEEDS[1], usecols=["store_nbr", "date", "sales"], parse_dates=["date"])
        by_day = training.groupby(["store_nbr", "date"]).sales.sum()
        opened = by_day[by_day > 0].reset_index().groupby("store_nbr").date.min()
        eligible = forecasts[(forecasts.cutoff - forecasts.store_nbr.map(opened)).dt.days >= 56]
        cv = eligible[eligible.cutoff < eligible.cutoff.max()].copy()
        self.assertEqual(cv.cutoff.nunique(), 13)
        fresh = json.loads(NEEDS[2].read_text())["fresh"]
        cv["group"] = np.where(cv.family.isin(fresh), "fresh", "long")
        results = json.loads(Path(__file__).with_name("costs.json").read_text())
        grid = np.round(np.arange(-0.5, 1.0001, 0.05), 2)
        for scenario, groups in results["assumptions"]["scenarios"].items():
            for group, costs in groups.items():
                group_rows = cv[cv.group == group]
                for cutoff in sorted(cv.cutoff.unique()):
                    with self.subTest(scenario=scenario, group=group, cutoff=cutoff):
                        tuning = group_rows[group_rows.cutoff != cutoff]
                        losses = []
                        for candidate in grid:
                            shortage = tuning.sales - tuning.p50_gbm * (1 + candidate)
                            loss = (costs["cu"] * shortage.clip(lower=0) +
                                    costs["co"] * (-shortage).clip(lower=0))
                            losses.append(loss.sum())
                        stored = results["scenarios"][scenario]["markup"][group]
                        self.assertEqual(stored[str(cutoff.date())], float(grid[np.argmin(losses)]))


if __name__ == "__main__":
    unittest.main()
