"""Surge alarms two ways: cut a sales forecast at a line, or train a classifier. Then price both. Run backtest13.py, tune.py and assemble13.py first, then:
    uv run python metrics/classify.py
Same 13 cross-validation windows and the same test as the sales models. Each window is scored by a classifier trained only on
earlier windows that lie inside its 779-day history. Cut-offs are chosen on cross-validation, then checked once on the test. Writes classify.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score, brier_score_loss, f1_score, log_loss,
                             matthews_corrcoef, precision_score, recall_score, roc_auc_score)

here = Path(__file__).parent
sys.path.insert(0, str(here))
import backtest13  # chdir to the project root; its gradient-boosting namespace holds the feature table back to 2014-06-02
from backtest13 import CV_CUTOFFS, TEST_CUTOFF, history_start
globals().update({k: v for k, v in backtest13.gbm_env().items() if k in ("df", "sales", "FEATURES", "store_day", "n_series", "H", "OUT")})

SURGE, MIN_LEVEL, MIN_HISTORY = 1.2, 10, 56  # as in metrics.py
GAIN = 20                                 # assumed euros gained by acting on a real surge, after the cost of acting
COSTS = [5, 10, 20]                       # assumed euros lost by acting on a false alarm
TEST = TEST_CUTOFF
FOLDS = list(CV_CUTOFFS)  # the 13 cross-validation windows
KEYS = ["date", "store_nbr", "family"]

def window(cutoff):
    """28 days from the cutoff. 'Usual' comes only from the 28 days before it, so nothing leaks from the future."""
    past = sales.loc[cutoff - pd.Timedelta(days=28):cutoff - pd.Timedelta(days=1)].to_numpy()
    usual = past.reshape(4, 7, -1).mean(axis=0)
    tile = lambda block: np.tile(block, (4, 1)).ravel()
    ref = pd.DataFrame({"date": np.repeat(pd.date_range(cutoff, periods=H).values, n_series),
                        "store_nbr": np.tile(sales.columns.get_level_values(0), H), "family": np.tile(sales.columns.get_level_values(1), H),
                        "usual": tile(usual), "last_week": tile(past[-7:]), "level": np.tile(past.mean(axis=0), H)})
    w = df[df.date.between(cutoff, cutoff + pd.Timedelta(days=H - 1))].merge(ref, on=KEYS)
    w = w[(w.level >= MIN_LEVEL) & (w.usual > 0) & ((cutoff - w.store_nbr.map(opened)).dt.days >= MIN_HISTORY)].copy()
    w["surge"] = w.sales >= SURGE * w.usual
    w["cutoff"] = cutoff
    w["log_usual"] = np.log1p(w.usual)
    w["older_vs_usual"] = w.dow_mean - w.log_usual           # the weekday's level 4-7 weeks back, relative to usual
    w["last_vs_usual"] = np.log1p(w.last_week) - w.log_usual
    w["promo_vs_usual"] = np.log1p(w.onpromotion) - np.log1p(w.promo28)
    w["days_ahead"] = (w.date - cutoff).dt.days
    return w

opened = store_day[store_day > 0].reset_index().groupby("store_nbr").date.min()  # first day each store sold anything
INPUTS = FEATURES + ["log_usual", "older_vs_usual", "last_vs_usual", "promo_vs_usual", "days_ahead"]
FIRST_TRAIN = history_start(FOLDS[0])  # the earliest window any fold may train on starts on or after this day
every = pd.concat([window(TEST - pd.Timedelta(days=H * k)) for k in range(41)])
assert every.cutoff.min() >= FIRST_TRAIN and every.cutoff.min() - pd.Timedelta(days=H) < FIRST_TRAIN  # 14 windows of the backtest and 27 before them
train_mask = lambda cutoff: (every.cutoff < cutoff) & (every.cutoff >= history_start(cutoff)) & every.usable  # windows inside the 779-day history

def fit_predict(cutoff):
    """Train on the windows before the cutoff (open days only), then give every case in this window its chance of a surge."""
    train_rows, rows = every[train_mask(cutoff)], every[every.cutoff == cutoff]
    assert train_rows.date.max() < cutoff
    model = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200,
                                           categorical_features="from_dtype", early_stopping=False, random_state=0)
    return rows.assign(Classifier=model.fit(train_rows[INPUTS], train_rows.surge).predict_proba(rows[INPUTS])[:, 1])

# The sales models' real forecasts for the same rows, as a ratio to usual sales
sales_models = pd.read_csv(OUT / "backtest13.csv.gz", parse_dates=["cutoff", "date"])[["cutoff", *KEYS, "weekday_mean", "p50_prophet", "p50_gbm", "p50_tft"]]
scored = pd.concat([fit_predict(c) for c in [*FOLDS, TEST]]).merge(sales_models, on=["cutoff", *KEYS], how="left", validate="1:1")
assert np.allclose(scored.usual, scored.weekday_mean)
scored["Prophet"], scored["Gradient boosting"], scored["TFT"] = scored.p50_prophet / scored.usual, scored.p50_gbm / scored.usual, scored.p50_tft / scored.usual
cv, test_rows = scored[scored.cutoff < TEST], scored[scored.cutoff == TEST]

net = lambda d, name, cut, cost: int(GAIN * ((d[name] >= cut) & d.surge).sum() - cost * ((d[name] >= cut) & ~d.surge).sum())
per_month = lambda name, cut, cost: round(net(cv, name, cut, cost) / len(FOLDS))  # cross-validation, average per 28 days
def score(rows, name, cut):
    y, alarm = rows.surge, rows[name] >= cut
    return {"cut": round(float(cut), 3), "alarms": int(alarm.sum()), "TP": int((alarm & y).sum()), "FP": int((alarm & ~y).sum()),
            "accuracy": accuracy_score(y, alarm), "precision": precision_score(y, alarm, zero_division=0), "recall": recall_score(y, alarm),
            "F1": f1_score(y, alarm), "AUC": roc_auc_score(y, rows[name]), "specificity": (~alarm & ~y).sum() / (~y).sum(),
            "balanced_accuracy": balanced_accuracy_score(y, alarm), "MCC": matthews_corrcoef(y, alarm), "PR_AUC": average_precision_score(y, rows[name])}
probability = lambda rows: {"Brier": brier_score_loss(rows.surge, rows.Classifier), "log_loss": log_loss(rows.surge, rows.Classifier),
                            "base_rate": rows.surge.mean()}  # only the classifier gives a real probability

LINES = np.arange(80, 251) / 100           # alarm lines tried for the sales models, as a multiple of usual sales
CUTS = {"Classifier": np.arange(1, 100) / 100, "Prophet": LINES, "Gradient boosting": LINES, "TFT": LINES}
res = {"gain": GAIN, "train_rows": int(train_mask(TEST).sum())}
for split, rows in [("cv", cv), ("test", test_rows)]:
    bins = pd.cut(rows.Classifier, [0, .1, .2, .3, .4, .5, 1])
    res[split] = {"rows": len(rows), "surges": int(rows.surge.sum()), "probability": probability(rows), "simple_cut": {n: score(rows, n, 0.5 if n == "Classifier" else SURGE) for n in CUTS},
                  "calibration": [{"bin": str(k), "rows": len(g), "predicted": g.Classifier.mean(), "real": g.surge.mean()} for k, g in rows.groupby(bins, observed=True)]}
res["windows"] = {str(c.date()): {"simple_cut": {n: score(w, n, 0.5 if n == "Classifier" else SURGE) for n in CUTS}, "probability": probability(w),
                                  "rule": {str(k): score(w, "Classifier", k / (k + GAIN)) for k in COSTS}}
                  for c, w in scored.groupby("cutoff")}
res["auc_by_window"] = {str(c.date()): {n: roc_auc_score(w.surge, w[n]) for n in CUTS} for c, w in scored.groupby("cutoff")}

# Net gain at every cut-off on cross-validation. The peak is the chosen cut-off; the test shows what it earns on new days
res["curves"] = {n: {"cuts": cuts.tolist()} for n, cuts in CUTS.items()}
for n, cuts in CUTS.items():
    for c in COSTS:
        gains = [per_month(n, t, c) for t in cuts]
        best = int(np.argmax(gains))
        on_test = [net(test_rows, n, t, c) for t in cuts]
        res["curves"][n][str(c)] = {"net": gains, "best_cut": float(cuts[best]), "best_net": gains[best], "test_net": on_test[best],
                                    "at_edge": best in (0, len(cuts) - 1), "test_peak_cut": float(cuts[int(np.argmax(on_test))]), "test_peak_net": max(on_test),
                                    "net_by_window": {str(k.date()): net(w, n, cuts[best], c) for k, w in scored.groupby("cutoff")}}
# The classifier can also use the cost rule, which needs no search: act when the chance is above cost / (cost + gain)
res["rule"] = {str(c): {"cut": c / (c + GAIN), "cv_net": per_month("Classifier", c / (c + GAIN), c), "test_net": net(test_rows, "Classifier", c / (c + GAIN), c),
                        "cv": score(cv, "Classifier", c / (c + GAIN)), "test": score(test_rows, "Classifier", c / (c + GAIN)),
                        "half_cv_net": per_month("Classifier", .5, c), "half_test_net": net(test_rows, "Classifier", .5, c)} for c in COSTS}
# Walk-forward cut-off: for cv period k (k >= 2) choose the cut-off that earned most on periods 1..k-1, apply it to period k.
# Compared with the cut-off chosen on all 13 periods (in-sample), both over periods 2..13.
def net_grid(n, cuts, cost):
    """Net gain per cv period (rows) at every cut-off (columns): an alarm is a score >= the cut-off."""
    out = []
    for c in FOLDS:
        w = cv[cv.cutoff == c]
        pos, neg = (np.sort(w.loc[m, n].dropna().to_numpy()) for m in (w.surge, ~w.surge))
        out.append(GAIN * (len(pos) - np.searchsorted(pos, cuts, side="left")) - cost * (len(neg) - np.searchsorted(neg, cuts, side="left")))
    return np.array(out)

res["walk_forward"] = {"periods": [str(c.date()) for c in FOLDS[1:]], "note": "means over cv periods 2..13; in-sample = the cut-off chosen on all 13"}
for n, cuts in CUTS.items():
    res["walk_forward"][n] = {}
    for c in COSTS:
        G = net_grid(n, cuts, c)
        b_all = int(np.argmax(G.sum(axis=0)))
        assert np.isclose(cuts[b_all], res["curves"][n][str(c)]["best_cut"]), (n, c)  # same choice as the curves above
        assert [int(G[k, b_all]) for k in range(len(FOLDS))] == list(res["curves"][n][str(c)]["net_by_window"].values())[:len(FOLDS)], (n, c)
        picks = [int(np.argmax(G[:k].sum(axis=0))) for k in range(1, len(FOLDS))]
        res["walk_forward"][n][str(c)] = {"cuts": [float(cuts[i]) for i in picks],
                                          "walk_forward_net": float(np.mean([G[k, i] for k, i in zip(range(1, len(FOLDS)), picks)])),
                                          "in_sample_cut": float(cuts[b_all]), "in_sample_net": float(G[1:, b_all].mean())}
(here / "classify.json").write_text(json.dumps(res, indent=1, default=float))

pd.set_option("display.width", 250)
for split in ("cv", "test"):
    print(split, res[split]["rows"], res[split]["surges"]); print(pd.DataFrame(res[split]["simple_cut"]).T.round(3).to_string()); print(pd.DataFrame(res[split]["calibration"]).round(3).to_string())
print(pd.DataFrame(res["auc_by_window"]).round(3).to_string())
for n in CUTS:
    for c in COSTS:
        d = res["curves"][n][str(c)]
        print(f"{n:18} €{c:<3} cv best {d['best_cut']:.2f} €{d['best_net']:,} | test €{d['test_net']:,} | test peak {d['test_peak_cut']:.2f} €{d['test_peak_net']:,} | edge {d['at_edge']} | {d['net_by_window']}")
for n in CUTS:
    for c in COSTS:
        d = res["walk_forward"][n][str(c)]
        print(f"walk-forward {n:18} €{c:<3} €{d['walk_forward_net']:,.0f} vs in-sample €{d['in_sample_net']:,.0f} (periods 2..13) cuts {d['cuts']}")
for c, r in res["rule"].items():
    print("rule", c, {k: v if not isinstance(v, dict) else {a: round(b, 3) for a, b in v.items()} for k, v in r.items()})
