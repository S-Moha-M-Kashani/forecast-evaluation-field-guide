"""Expected order cost at every stock level (alpha) for the three price scenarios, from the quantile forecasts of quantiles13.py (13 cv windows).
Run from the project root: python3 metrics/costcurve.py   Writes costcurve.json next to this file."""
import json, statistics
from pathlib import Path
import numpy as np, pandas as pd
import costs as C  # the TFT stock level at any alpha comes from its saved range, by the rule of costs.py (log-normal shape)

here = Path(__file__).parent
costs = json.loads((here / "costs.json").read_text())
KEYS = ["date", "store_nbr", "family"]
bt = pd.read_csv("outputs/backtest13.csv.gz", parse_dates=["cutoff", "date"])
CUTOFFS = sorted(bt.cutoff.unique()); CV = CUTOFFS[:-1]
assert len(CV) == 13
bt = bt.merge(pd.read_csv("outputs/backtest13_quantile.csv.gz", parse_dates=["cutoff", "date"]), on=["cutoff"] + KEYS, validate="1:1")
bt["q0.5"] = bt.p50_gbm
assert len(bt) == 698_544
train = pd.read_csv("data/train.csv", usecols=["date", "store_nbr", "family", "sales"], parse_dates=["date"])
sd_ = train.groupby(["store_nbr", "date"]).sales.sum()
opened = sd_[sd_ > 0].reset_index().groupby("store_nbr").date.min()
bt = bt[(bt.cutoff - bt.store_nbr.map(opened)).dt.days >= 56].reset_index(drop=True)
fresh = set(json.load(open("outputs/series_gbm.json"))["fresh"])
bt["group"] = np.where(bt.family.isin(fresh), "fresh", "long")
alphas = costs["assumptions"]["alphas"]
assert (C.bt[["cutoff", "date", "store_nbr", "family"]].to_numpy() == bt[["cutoff", "date", "store_nbr", "family"]].to_numpy()).all()
out = {"alphas": alphas, "scenarios": {}}
for s, groups in costs["assumptions"]["scenarios"].items():
    out["scenarios"][s] = {}
    for g, p in groups.items():
        d = bt[bt.group == g]
        res, res_tft = {}, {}
        for a in alphas:
            q = d[f"q{a}"]
            c = p["cu"] * (d.sales - q).clip(lower=0) + p["co"] * (q - d.sales).clip(lower=0)
            w = c.groupby(d.cutoff).sum()
            res[str(a)] = {"cv_mean": float(statistics.mean(w[x] for x in CV)), "test": float(w[CUTOFFS[-1]])}
            q = C.range_quantile("tft", a)[bt.group == g]  # the TFT's range-based stock level (not trained on cost)
            w = (p["cu"] * (d.sales - q).clip(lower=0) + p["co"] * (q - d.sales).clip(lower=0)).groupby(d.cutoff).sum()
            res_tft[str(a)] = {"cv_mean": float(statistics.mean(w[x] for x in CV)), "test": float(w[CUTOFFS[-1]])}
        out["scenarios"][s][g] = {"cu": p["cu"], "co": p["co"], "critical": p["alpha"], "cost": res, "cost_tft": res_tft}
        # check against costs.json: trained-on-cost method total = sum of both groups at their alpha
(here / "costcurve.json").write_text(json.dumps(out, indent=1))
for s, gs in out["scenarios"].items():
    for g, v in gs.items():
        print(s, g, v["critical"], {a: round(c["cv_mean"] / 1000) for a, c in v["cost"].items()})
# consistency
for s, gs in out["scenarios"].items():
    tot = sum(v["cost"][str(v["critical"])]["cv_mean"] for v in gs.values())
    ref = costs["scenarios"][s]["methods"]["GB trained on cost"]["cv_mean"]
    print(s, round(tot), ref)
    assert abs(tot - ref) <= 1, f"{s}: curve at critical level {tot:.1f} differs from costs.json {ref}"
    tot_t = sum(v["cost_tft"][str(v["critical"])]["cv_mean"] for v in gs.values())
    ref_t = costs["scenarios"][s]["methods"]["TFT at cost level"]["cv_mean"]
    assert abs(tot_t - ref_t) <= 1, f"{s}: TFT curve at critical level {tot_t:.1f} differs from costs.json {ref_t}"
