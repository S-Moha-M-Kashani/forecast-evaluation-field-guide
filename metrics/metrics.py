"""Score the saved 28-day forecasts: cross-validation (three windows) to compare models, the final test to check. Run backtest.py first, then:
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
MODELS = {"Last week": "last_week", "Weekday mean": "weekday_mean", "Prophet": "p50_prophet", "Gradient boosting": "p50_gbm"}

bt = pd.read_csv("outputs/backtest.csv.gz", parse_dates=["cutoff", "date"])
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
published_cv = bt[bt.cutoff < TEST]  # as the study scored it, kept only to check against the study below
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
        if name == "Prophet":  # Prophet's 80% range, P10 to P90
            lo, hi = d.p10_prophet, d.p90_prophet
            m |= ranges(y, lo, hi) | {"coverage_sold": y.between(lo, hi)[sold].mean()}
        out[name] = {k: round(float(v), 5) for k, v in m.items()}
    p, g = out["Prophet"], out["Gradient boosting"]
    out["extra"] = {"rows": len(d), "surge_rows": len(busy), "surges": int(surge.sum()), "lazy_accuracy": round(1 - surge.mean(), 5),
                    "r2_flat_average": round(r2_score(y, d.level), 5),  # one flat number per series: its last 28-day average
                    # shortage cost ÷ leftover cost at which both models cost the same on fresh food
                    "break_even_cost_ratio": round((g["fresh_over"] - p["fresh_over"]) / (p["fresh_short"] - g["fresh_short"]), 3)}
    return out

test = bt[bt.cutoff == TEST]
res = {"cv": score(bt[bt.cutoff < TEST]), "test": score(test), "windows": {str(c.date()): score(w) for c, w in bt.groupby("cutoff")}}
assert len(test) == 49_896  # no store is that young in the test window

# Gradient boosting's ranges: test only. They are built from its cross-validation errors, so scoring them there would not be fair
days = pd.to_datetime(gbm_json["days"][-28:])
assert days[0] == TEST
stores = set(test.store_nbr.astype(str))
families = set(test.family)
gbm_ranges = pd.concat([pd.DataFrame({"date": days, "store_nbr": int(k.split("|")[0]), "family": k.split("|")[1], "p10_gbm": s["lo"], "p90_gbm": s["hi"]})
                    for k, s in gbm_json["series"].items() if k.split("|")[0] in stores and k.split("|")[1] in families])
test = test.merge(gbm_ranges, on=KEYS, validate="1:1")
assert len(test) == 49_896
for name, tag in [("Prophet", "prophet"), ("Gradient boosting", "gbm")]:
    lo, hi, sold = test[f"p10_{tag}"], test[f"p90_{tag}"], test.sales > 0
    # the saved gradient-boosting ranges are rounded to 0.1 units, which shifts coverage on tiny series: use the study's exact value
    exact = next(r for r in json.load(open("outputs/gbm.json"))["coverage"] if r["volume"] == "all series")["days with sales"]
    res["test"][name] |= {"coverage_sold": round(float(test.sales.between(lo, hi)[sold].mean() if tag == "prophet" else exact), 5),
                          **{k: round(float(v), 5) for k, v in ranges(test.sales, lo, hi).items()}}

# Must agree with the published study, for cross-validation (before the young-store rule) and test
for split, label in [("cv", "Cross-validation"), ("test", "Test")]:
    for name, file in [("Prophet", "prophet"), ("Gradient boosting", "gbm"), ("Weekday mean", "prophet"), ("Last week", "prophet")]:
        ref = next(r for r in json.load(open(f"outputs/{file}.json"))["results"] if r["split"] == label and r["model"] == name.replace("Weekday mean", "4-week weekday mean"))
        for k in ["MAE", "RMSE", "Bias", "WAPE", "MAPE", "RMSLE", "R²"]:
            got = (score(published_cv) if split == "cv" else res["test"])[name][k.replace("²", "2")]
            assert abs(got - ref[k]) < 0.002 * max(1, abs(ref[k])), (split, name, k, got, ref[k])

Path(__file__).with_name("metrics.json").write_text(json.dumps(res, indent=1))
for split in ("cv", "test"):
    print(split, res[split]["extra"]); print(pd.DataFrame({n: res[split][n] for n in MODELS}).round(4).to_string())
SHOW = ["WAPE", "MAE", "RMSE", "Bias", "MAPE", "RMSLE", "precision", "recall", "F1", "AUC", "accuracy"]
print("\nProphet | gradient boosting, window by window")
print(pd.DataFrame({c: {k: f"{w['Prophet'][k]:.4f} | {w['Gradient boosting'][k]:.4f}" for k in SHOW} for c, w in res["windows"].items()}).to_string())
