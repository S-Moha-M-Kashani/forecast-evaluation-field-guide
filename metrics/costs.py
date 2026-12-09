"""Price the forecasts: what an order costs when a shortage and a leftover unit do not cost the same.
Run backtest.py first, then from the project root:
    uv run python metrics/costs.py
Trains gradient boosting once per stock level (alpha) and window, cached in outputs/backtest_quantile.csv.gz (delete it to retrain).
Writes costs.json next to this file."""
import json
import statistics
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

here = Path(__file__).parent
KEYS = ["date", "store_nbr", "family"]
MIN_HISTORY = 56  # days a store must have been selling before a window starts, as in metrics.py
Z90 = 1.2816      # P90 of a normal shape, in standard deviations

# The data has no prices: these costs per unit (in €) are assumptions, not measurements.
# cu = shortage = margin lost on a unit nobody could buy; co = leftover = what is lost on an unsold unit.
SCENARIOS = {  # name: {group: (cu, co)}
    "Cheap leftovers":  {"fresh": (0.50, 0.50), "long": (0.30, 0.02)},
    "Middle":           {"fresh": (0.30, 0.70), "long": (0.30, 0.05)},
    "Costly leftovers": {"fresh": (0.20, 0.80), "long": (0.30, 0.10)},
}
# stock level (critical ratio): the best order covers demand with probability cu / (cu + co)
ALPHA = {s: {g: round(cu / (cu + co), 3) for g, (cu, co) in groups.items()} for s, groups in SCENARIOS.items()}
ALPHAS = sorted({a for groups in ALPHA.values() for a in groups.values()})
GRID = np.round(np.arange(-0.5, 1.0001, 0.05), 2)  # markups on the gradient-boosting middle forecast

bt = pd.read_csv("outputs/backtest.csv.gz", parse_dates=["cutoff", "date"])
CUTOFFS = sorted(bt.cutoff.unique())
CV, TEST = CUTOFFS[:-1], CUTOFFS[-1]

# ---- Gradient boosting at every stock level, one model per alpha and window ----
cache = Path("outputs/backtest_quantile.csv.gz")
if not cache.exists():
    from sklearn.ensemble import HistGradientBoostingRegressor
    gbm = {"__name__": "__main__", "display": print}
    nb = json.loads(next(here.parent.glob("**/extras/gradient_boosting.ipynb")).read_text())["cells"]
    for i in (2, 4, 6):
        exec("".join(nb[i]["source"]), gbm)
    df, FEATURES = gbm["df"], gbm["FEATURES"]

    def fit_quantile(alpha, cutoff):
        """fit_median of the notebook with another quantile; the log target keeps the quantile in units."""
        history = df[(df.date < cutoff) & df.usable]
        window = df[df.date.between(cutoff, cutoff + pd.Timedelta(days=27))]
        model = HistGradientBoostingRegressor(loss="quantile", quantile=alpha, max_iter=300, learning_rate=0.1,
                                              max_leaf_nodes=63, min_samples_leaf=50, categorical_features="from_dtype", random_state=0)
        model.fit(history[FEATURES], np.log1p(history.sales))
        return window[KEYS].assign(cutoff=cutoff, **{f"q{alpha}": np.expm1(model.predict(window[FEATURES])).clip(0)})

    t = time.time()  # the first fit doubles as a check: alpha 0.5 must give the saved median forecasts
    check = fit_quantile(0.5, CUTOFFS[0]).merge(bt[bt.cutoff == CUTOFFS[0]], on=["cutoff"] + KEYS)
    assert np.allclose(check["q0.5"], check.p50_gbm, atol=1e-6), "alpha 0.5 does not reproduce p50_gbm"
    per_fit = time.time() - t
    todo = [a for a in ALPHAS if a != 0.5]
    print(f"one fit: {per_fit:.0f} s, {len(todo) * len(CUTOFFS)} fits to go = about {per_fit * len(todo) * len(CUTOFFS) / 60:.0f} min", flush=True)
    cols = []
    for alpha in todo:
        cols.append(pd.concat([fit_quantile(alpha, c) for c in CUTOFFS]).set_index(["cutoff"] + KEYS))
        print(f"alpha {alpha} done after {(time.time() - t) / 60:.1f} min", flush=True)
    pd.concat(cols, axis=1).reset_index().to_csv(cache, index=False)
quant = pd.read_csv(cache, parse_dates=["cutoff", "date"])
bt = bt.merge(quant, on=["cutoff"] + KEYS, validate="1:1")
bt["q0.5"] = bt.p50_gbm

# ---- Young-store rule, as in metrics.py ----
train = pd.read_csv("data/train.csv", usecols=["date", "store_nbr", "family", "sales"], parse_dates=["date"])
store_day = train.groupby(["store_nbr", "date"]).sales.sum()
opened = store_day[store_day > 0].reset_index().groupby("store_nbr").date.min()
bt = bt[(bt.cutoff - bt.store_nbr.map(opened)).dt.days >= MIN_HISTORY].reset_index(drop=True)
assert len(bt[bt.cutoff == TEST]) == 49_896
fresh = set(json.load(open("outputs/series_gbm.json"))["fresh"])
bt["group"] = np.where(bt.family.isin(fresh), "fresh", "long")

# Prophet was fitted on log1p(sales): its P10/P50/P90 are back-transformed. Approximation: a normal shape on the log scale.
lo, mid, hi = (np.log1p(bt[f"p{k}_prophet"]) for k in (10, 50, 90))
sigma = (hi - lo) / (2 * Z90)
def prophet_quantile(alpha):
    return np.expm1(mid + norm.ppf(alpha) * sigma).clip(lower=0)

# ---- Scoring ----
def cost(d, q, cu, co):
    short, left = cu * (d.sales - q).clip(lower=0), co * (q - d.sales).clip(lower=0)
    return short, left

def orders(s):
    """Order quantity per row and method for scenario s."""
    q = {"Prophet middle": bt.p50_prophet, "GB middle": bt.p50_gbm,
         "Prophet at cost level": pd.Series(np.select([bt.group == g for g in ALPHA[s]], [prophet_quantile(ALPHA[s][g]) for g in ALPHA[s]]), index=bt.index),
         "GB trained on cost": pd.Series(np.select([bt.group == g for g in ALPHA[s]], [bt[f"q{ALPHA[s][g]}"] for g in ALPHA[s]]), index=bt.index)}
    return q

def window_costs(d, q, cu, co):
    sh, le = cost(d, q, cu, co)
    return sh.groupby(d.cutoff).sum(), le.groupby(d.cutoff).sum()

res = {"assumptions": {"scenarios": {s: {g: {"cu": cu, "co": co, "alpha": ALPHA[s][g]} for g, (cu, co) in groups.items()} for s, groups in SCENARIOS.items()},
                       "alphas": ALPHAS, "note": "no prices in the data: costs per unit in euro are assumptions; cost = cu*shortage + co*leftover over 28 days"},
       "scenarios": {}}
print("share of days with sales <= order, test window (should be near alpha)")
for s, groups in SCENARIOS.items():
    cu = bt.group.map({g: c[0] for g, c in groups.items()})
    co = bt.group.map({g: c[1] for g, c in groups.items()})
    q = orders(s)

    # Tune each validation markup on the other two CV windows and the final markup on all three.
    grid_cost = {g: pd.DataFrame({m: cost(bt[bt.group == g], bt.p50_gbm[bt.group == g] * (1 + m), cu[bt.group == g], co[bt.group == g])[0].add(
                                  cost(bt[bt.group == g], bt.p50_gbm[bt.group == g] * (1 + m), cu[bt.group == g], co[bt.group == g])[1]).groupby(bt.cutoff[bt.group == g]).sum()
                                  for m in GRID}) for g in groups}  # window × markup
    markup = {}
    for group in groups:
        cv_costs = grid_cost[group].loc[CV]
        markup[group] = {
            str(c.date()): float(cv_costs.drop(index=c).sum().idxmin()) for c in CV
        }
        markup[group][str(TEST.date())] = float(cv_costs.sum().idxmin())
    mk = bt.apply(lambda r: markup[r.group][str(r.cutoff.date())], axis=1)
    q["GB middle + markup"] = bt.p50_gbm * (1 + mk)
    order = ["Prophet middle", "GB middle", "GB middle + markup", "Prophet at cost level", "GB trained on cost"]

    methods = {}
    for name in order:
        sh, le = cost(bt, q[name], cu, co)
        tot = (sh + le)
        def block(mask):
            w = tot[mask].groupby(bt.cutoff[mask]).sum()
            v = [float(w[c]) for c in CV]
            return {"windows": {str(c.date()): round(float(w[c])) for c in CUTOFFS}, "cv_mean": round(statistics.mean(v)),
                    "cv_sd": round(statistics.stdev(v)), "test": round(float(w[TEST]))}
        t = bt.cutoff == TEST
        methods[name] = block(bt.index == bt.index) | {"fresh": block(bt.group == "fresh"), "long": block(bt.group == "long"),
                        "shortage_share_test": round(float(sh[t].sum() / tot[t].sum()), 3),
                        "fill_rate_test": round(float(np.minimum(bt.sales, q[name])[t].sum() / bt.sales[t].sum()), 3)}
    # sanity: at alpha 0.5 the cost-trained model is the median model
    for g in groups:
        if ALPHA[s][g] == 0.5:
            assert (q["GB trained on cost"][bt.group == g] == bt.p50_gbm[bt.group == g]).all()
    for g in groups:
        t = (bt.cutoff == TEST) & (bt.group == g)
        print(f"{s:17} {g:5} alpha {ALPHA[s][g]}: GB {(bt.sales[t] <= q['GB trained on cost'][t]).mean():.3f}  Prophet approx {(bt.sales[t] <= q['Prophet at cost level'][t]).mean():.3f}")
    win = min(order, key=lambda n: methods[n]["cv_mean"])
    res["scenarios"][s] = {"methods": methods, "markup": markup, "winner_cv": win,
                           "test_winner": min(order, key=lambda n: methods[n]["test"])}
    print(f"\n{s}: € per 28 days (all stores and families)")
    print(pd.DataFrame({n: {"CV mean": methods[n]["cv_mean"], "CV sd": methods[n]["cv_sd"], "test": methods[n]["test"],
                            "short %": methods[n]["shortage_share_test"] * 100, "fill": methods[n]["fill_rate_test"]} for n in order}).T.to_string())
    print("markups", markup, "| CV winner:", win, "| test winner:", res["scenarios"][s]["test_winner"], "\n")

here.joinpath("costs.json").write_text(json.dumps(res, indent=1))
