"""Score the saved 28-day forecasts of the year-long backtest: 13 cross-validation windows to compare models, the final test to check.
Run backtest13.py, tune.py and assemble13.py first, then:
    uv run python metrics/metrics.py
Trains nothing. Writes metrics.json next to this file."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, f1_score, mean_absolute_error, mean_pinball_loss,
                             precision_score, r2_score, recall_score, roc_auc_score, root_mean_squared_error)

KEYS = ["date", "store_nbr", "family"]
SURGE, MIN_LEVEL = 1.2, 10  # surge = 20% above the usual weekday; only series selling 10+ units a day
MIN_HISTORY = 56            # days a store must have been selling before a window starts
MODELS = {"Last week": "last_week", "Weekday mean": "weekday_mean", "ETS": "p50_ets", "Prophet": "p50_prophet", "Gradient boosting": "p50_gbm", "TFT": "p50_tft",
          "Prophet tuned": "p50_prophet_tuned", "Gradient boosting tuned": "p50_gbm_tuned"}
RANGE_TAGS = {"ETS": "ets", "Prophet": "prophet", "Gradient boosting": "gbm", "TFT": "tft", "Prophet tuned": "prophet_tuned", "Gradient boosting tuned": "gbm_tuned"}

bt = pd.read_csv("outputs/backtest13.csv.gz", parse_dates=["cutoff", "date"])
TEST = bt.cutoff.max()
# A store counts in a window only after it has sold for 56 days before the cutoff: no model can learn a store from a few days.
# This removes store 52 (opened 20 Apr 2017) from the April and May windows, for every model alike.
train = pd.read_csv("data/train.csv", usecols=["date", "store_nbr", "family", "sales"], parse_dates=["date"])
store_day = train.groupby(["store_nbr", "date"]).sales.sum()
opened = store_day[store_day > 0].reset_index().groupby("store_nbr").date.min()
# MASE scale: each series' average change from the same weekday a week earlier, over the 8 weeks before the cutoff
wide = train.pivot_table(index="date", columns=["store_nbr", "family"], values="sales")
naive = [wide.loc[c - pd.Timedelta(days=63):c - pd.Timedelta(days=1)].diff(7).abs().iloc[7:].mean().rename("scale").reset_index().assign(cutoff=c)
         for c in bt.cutoff.unique()]
bt = bt.merge(pd.concat(naive), on=["cutoff", "store_nbr", "family"], how="left", validate="m:1")
raw = bt  # before the young-store rule, kept only to check against the study below
bt = bt[(bt.cutoff - bt.store_nbr.map(opened)).dt.days >= MIN_HISTORY]
gbm_json = json.load(open("outputs/series_gbm.json"))
fresh = set(gbm_json["fresh"])

def ranges(y, lo, hi):
    """Width, pinball loss of each edge, and the interval score: width plus 10 × how far the value falls outside the 80% range."""
    return {"width": (hi - lo).mean(), "pinball10": mean_pinball_loss(y, lo, alpha=.1), "pinball90": mean_pinball_loss(y, hi, alpha=.9),
            "interval_score": ((hi - lo) + 2 / .2 * ((lo - y).clip(lower=0) + (y - hi).clip(lower=0))).mean()}

def score(d):
    y, sold, is_fresh, out = d.sales, d.sales > 0, d.family.isin(fresh), {}
    busy = d[(d.level >= MIN_LEVEL) & (d.weekday_mean > 0)]
    surge = busy.sales >= SURGE * busy.weekday_mean
    for name, col in MODELS.items():
        f = d[col]
        m = {"MAE": mean_absolute_error(y, f), "RMSE": root_mean_squared_error(y, f),
             "Bias": (f - y).sum() / y.sum(), "WAPE": (f - y).abs().sum() / y.sum(),
             "MAPE": ((f - y).abs()[sold] / y[sold]).mean(), "MedAE": (f - y).abs().median(),
             "sMAPE": (2 * (f - y).abs() / (f.abs() + y.abs())).fillna(0).mean(),
             "MASE": d.assign(e=(f - y).abs()).groupby(["cutoff", "store_nbr", "family"]).agg(e=("e", "mean"), s=("scale", "first")).query("s > 0").pipe(lambda t: (t.e / t.s).mean()),
             "RMSLE": np.sqrt(((np.log1p(f) - np.log1p(y)) ** 2).mean()), "R2": r2_score(y, f),
             "fresh_over": (f - y).clip(lower=0)[is_fresh].sum() / y[is_fresh].sum(),
             "fresh_short": (y - f).clip(lower=0)[is_fresh].sum() / y[is_fresh].sum()}
        if col != "weekday_mean":  # the weekday mean defines the surge, so it can never predict one
            flag = busy[col] >= SURGE * busy.weekday_mean
            m |= {"accuracy": accuracy_score(surge, flag), "precision": precision_score(surge, flag),
                  "recall": recall_score(surge, flag), "F1": f1_score(surge, flag),
                  "AUC": roc_auc_score(surge, busy[col] / busy.weekday_mean), "flagged": int(flag.sum()), "hits": int((flag & surge).sum())}
        if name in RANGE_TAGS:  # the 80% range of every model that has one, P10 to P90
            lo, hi = d[f"p10_{RANGE_TAGS[name]}"], d[f"p90_{RANGE_TAGS[name]}"]
            m |= ranges(y, lo, hi) | {"coverage_sold": y.between(lo, hi)[sold].mean()}
        out[name] = {k: round(float(v), 5) for k, v in m.items()}
    p, g = out["Prophet"], out["Gradient boosting"]
    out["extra"] = {"rows": len(d), "surge_rows": len(busy), "surges": int(surge.sum()), "lazy_accuracy": round(1 - surge.mean(), 5),
                    "r2_flat_average": round(r2_score(y, d.level), 5),  # one flat number per series: its last 28-day average
                    # shortage cost ÷ leftover cost at which both models cost the same on fresh food
                    "break_even_cost_ratio": round((g["fresh_over"] - p["fresh_over"]) / (p["fresh_short"] - g["fresh_short"]), 3) if p["fresh_short"] != g["fresh_short"] else None}
    return out

test = bt[bt.cutoff == TEST]
res = {"cv": score(bt[bt.cutoff < TEST]), "test": score(test), "windows": {str(c.date()): score(w) for c, w in bt.groupby("cutoff")}}
assert len(test) == 49_896  # no store is that young in the test window

# Must agree with the published study on the test window (same 779 days of history)
for name, file in [("Prophet", "prophet"), ("Gradient boosting", "gbm"), ("Weekday mean", "prophet"), ("Last week", "prophet")]:
    ref = next(r for r in json.load(open(f"outputs/{file}.json"))["results"] if r["split"] == "Test" and r["model"] == name.replace("Weekday mean", "4-week weekday mean"))
    for k in ["MAE", "RMSE", "Bias", "WAPE", "MAPE", "RMSLE", "R²"]:
        got = res["test"][name][k.replace("²", "2")]
        diff = abs(got - ref[k]) / max(1, abs(ref[k]))
        print(f"published check test {name:18} {k:6} got {got:.5f} study {ref[k]:.5f} rel diff {diff:.5f}")
        assert diff < 0.002, ("test", name, k, got, ref[k])
# The weekday mean of the last three cross-validation windows is the same rule as in the study (before the young-store rule)
for c in raw.cutoff.drop_duplicates().sort_values().iloc[-4:-1]:
    w = raw[raw.cutoff == c]
    got = (w.weekday_mean - w.sales).abs().sum() / w.sales.sum()
    ref = next(r for r in json.load(open("outputs/prophet.json"))["per_window"] if r["model"] == "4-week weekday mean")[f"daily {c.date()}"]
    print(f"weekday mean WAPE {c.date()} got {got:.5f} study {ref:.5f}")
    assert abs(got - ref) < 0.0005, (c, got, ref)
# Every window and model against evaluation13.json (cv windows and test, after the young-store rule)
ev = json.load(open(Path(__file__).with_name("evaluation13.json")))
worst = 0
for name in MODELS:
    for c, w in res["windows"].items():
        ref = ev["cv"][name]["WAPE"]["windows"][c] if c in ev["cv"][name]["WAPE"]["windows"] else ev["test"][name]["WAPE"]
        worst = max(worst, abs(w[name]["WAPE"] - ref))
        assert abs(w[name]["WAPE"] - ref) < 0.0005, (name, c, w[name]["WAPE"], ref)
print(f"evaluation13.json cross-check: 14 windows x {len(MODELS)} models, largest WAPE difference {worst:.6f}")

Path(__file__).with_name("metrics.json").write_text(json.dumps(res, indent=1))
for split in ("cv", "test"):
    print(split, res[split]["extra"]); print(pd.DataFrame({n: res[split][n] for n in MODELS}).round(4).to_string())
print("\nWAPE, window by window")
print(pd.DataFrame({c: {n: w[n]["WAPE"] for n in MODELS} for c, w in res["windows"].items()}).T.round(4).to_string())
