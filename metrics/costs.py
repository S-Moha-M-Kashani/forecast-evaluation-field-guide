"""Price the forecasts: what an order costs when a shortage and a leftover unit do not cost the same.
Year-long backtest: 13 cross-validation windows and 1 test window of 28 days.
Run backtest13.py, tune.py and quantiles13.py first, then from the project root:
    uv run python metrics/costs.py
Reads outputs/backtest13.csv.gz and outputs/backtest13_quantile.csv.gz (gradient boosting at every stock level, made by quantiles13.py).
Writes costs.json next to this file."""
import json
import statistics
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

bt = pd.read_csv("outputs/backtest13.csv.gz", parse_dates=["cutoff", "date"])
CUTOFFS = sorted(bt.cutoff.unique())
CV, TEST = CUTOFFS[:-1], CUTOFFS[-1]
assert len(CV) == 13

# ---- Gradient boosting at every stock level: raw single-quantile fits from quantiles13.py ----
cache = Path("outputs/backtest13_quantile.csv.gz")
if not cache.exists():
    raise FileNotFoundError(f"{cache} is missing: run metrics/quantiles13.py first (it trains gradient boosting once per stock level and window)")
quant = pd.read_csv(cache, parse_dates=["cutoff", "date"])
bt = bt.merge(quant, on=["cutoff"] + KEYS, validate="1:1")
assert len(bt) == len(quant) == 698_544 and bt[[c for c in quant.columns if c.startswith("q")]].notna().all().all()
bt["q0.5"] = bt.p50_gbm  # the 0.5 level is the saved median (the sorted middle of the P10/P50/P90 fits)

# ---- Young-store rule, as in metrics.py ----
train = pd.read_csv("data/train.csv", usecols=["date", "store_nbr", "family", "sales"], parse_dates=["date"])
store_day = train.groupby(["store_nbr", "date"]).sales.sum()
opened = store_day[store_day > 0].reset_index().groupby("store_nbr").date.min()
bt = bt[(bt.cutoff - bt.store_nbr.map(opened)).dt.days >= MIN_HISTORY].reset_index(drop=True)
assert len(bt[bt.cutoff == TEST]) == 49_896
fresh = set(json.load(open("outputs/series_gbm.json"))["fresh"])
bt["group"] = np.where(bt.family.isin(fresh), "fresh", "long")

# Prophet was fitted on log1p(sales): its P10/P50/P90 are back-transformed. Approximation: a normal shape on the log scale.
# The same rule gives the stock level of every model that saves a P10/P50/P90 range (tag "prophet", "tft").
def range_quantile(tag, alpha):
    lo, mid, hi = (np.log1p(bt[f"p{k}_{tag}"]) for k in (10, 50, 90))
    sigma = (hi - lo) / (2 * Z90)
    return np.expm1(mid + norm.ppf(alpha) * sigma).clip(lower=0)

# ---- Scoring ----
def cost(d, q, cu, co):
    short, left = cu * (d.sales - q).clip(lower=0), co * (q - d.sales).clip(lower=0)
    return short, left

def pick(s, per_group):
    """Order column per group: per_group = {group: Series}."""
    return pd.Series(np.select([bt.group == g for g in per_group], [per_group[g] for g in per_group]), index=bt.index)

def orders(s):
    """Order quantity per row and method for scenario s (the 'GB middle + markup' method is added in the report)."""
    a = ALPHA[s]
    q = {"Prophet middle": bt.p50_prophet, "GB middle": bt.p50_gbm,
         "Prophet at cost level": pick(s, {g: range_quantile("prophet", a[g]) for g in a}),
         "GB trained on cost": pick(s, {g: bt[f"q{a[g]}"] for g in a}),
         "TFT middle": bt.p50_tft, "TFT at cost level": pick(s, {g: range_quantile("tft", a[g]) for g in a})}
    if s == "Middle":  # the tuned model, only in this scenario
        assert a["fresh"] == 0.3
        q["GB tuned middle"] = bt.p50_gbm_tuned
        # tuned fit exists only at alpha 0.3 (fresh food); long-lasting goods use the DEFAULT model's level
        q["GB tuned trained on cost"] = pick(s, {"fresh": bt["qt0.3"], "long": bt[f"q{a['long']}"]})
    return q

def window_costs(d, q, cu, co):
    sh, le = cost(d, q, cu, co)
    return sh.groupby(d.cutoff).sum(), le.groupby(d.cutoff).sum()

def share_covered(q, mask):
    """Share of rows with sales > 0 where sales <= order: should land near the target stock level."""
    m = mask & (bt.sales > 0)
    return float((bt.sales[m] <= q[m]).mean())

if __name__ == "__main__":  # the report; importing this file only loads the forecasts and the order rules
    qcols = sorted(c for c in bt.columns if c.startswith("q") and c != "q0.5")
    is_cv, is_test = bt.cutoff.isin(CV), bt.cutoff == TEST
    def crossing(c):
        """Share of rows where the trained level lies on the wrong side of the saved median (q<0.5 above it, q>0.5 below it)."""
        low = float(c.lstrip("qt")) < 0.5
        return round(float(((bt[c] > bt.p50_gbm) if low else (bt[c] < bt.p50_gbm)).mean()), 4)
    wrong = {c: crossing(c) for c in qcols}
    res = {"assumptions": {"scenarios": {s: {g: {"cu": cu, "co": co, "alpha": ALPHA[s][g]} for g, (cu, co) in groups.items()} for s, groups in SCENARIOS.items()},
                           "alphas": ALPHAS, "note": "no prices in the data: costs per unit in euro are assumptions; cost = cu*shortage + co*leftover over 28 days",
                           "trained_levels_note": "the trained levels q<alpha> are raw single-quantile gradient-boosting fits (not sorted against the saved P10/P50/P90); "
                                                  "the 0.5 level is the saved p50_gbm, the sorted middle of the 0.1/0.5/0.9 fits. "
                                                  "GB tuned trained on cost uses the tuned model at alpha 0.3 for fresh food and the default model's level for long-lasting goods.",
                           "crossing_share_of_rows": wrong},
           "scenarios": {}, "trained_quantile_calibration": {}}
    print("crossing of the saved median, share of rows:", wrong)
    print("\nachieved share (sales <= order, days with sales) of the trained quantiles, cv pooled / test")
    for c in qcols + ["q0.5"]:
        row = {g: {"cv": round(share_covered(bt[c], is_cv & (bt.group == g)), 3), "test": round(share_covered(bt[c], is_test & (bt.group == g)), 3)} for g in ("fresh", "long")}
        res["trained_quantile_calibration"][c] = row
        print(f"{c:7} fresh cv {row['fresh']['cv']:.3f} test {row['fresh']['test']:.3f} | long cv {row['long']['cv']:.3f} test {row['long']['test']:.3f}")
    for s, groups in SCENARIOS.items():
        cu = bt.group.map({g: c[0] for g, c in groups.items()})
        co = bt.group.map({g: c[1] for g, c in groups.items()})
        q = orders(s)

        # Markup: each cv window is tuned on the OTHER 12 cv windows (leave one window out), the test window on all 13.
        grid_cost = {}  # group -> window x markup
        for g in groups:
            m_g = bt.group == g
            d = bt[m_g]
            cols = {}
            for m in GRID:
                sh, le = cost(d, d.p50_gbm * (1 + m), cu[m_g], co[m_g])
                cols[m] = (sh + le).groupby(d.cutoff).sum()
            grid_cost[g] = pd.DataFrame(cols)
        markup = {}
        for g in groups:
            cv_costs = grid_cost[g].loc[CV]
            markup[g] = {str(c.date()): float(cv_costs.drop(index=c).sum().idxmin()) for c in CV}
            markup[g][str(TEST.date())] = float(cv_costs.sum().idxmin())
        mk = bt.apply(lambda r: markup[r.group][str(r.cutoff.date())], axis=1)
        q["GB middle + markup"] = bt.p50_gbm * (1 + mk)
        order = ["Prophet middle", "GB middle", "GB middle + markup", "Prophet at cost level", "GB trained on cost", "TFT middle", "TFT at cost level"]
        if s == "Middle":
            order += ["GB tuned middle", "GB tuned trained on cost"]
        target = {"Prophet middle": {g: 0.5 for g in groups}, "GB middle": {g: 0.5 for g in groups}, "GB tuned middle": {g: 0.5 for g in groups}, "TFT middle": {g: 0.5 for g in groups},
                  "GB middle + markup": {g: None for g in groups},
                  "Prophet at cost level": dict(ALPHA[s]), "GB trained on cost": dict(ALPHA[s]),
                  "GB tuned trained on cost": dict(ALPHA[s]), "TFT at cost level": dict(ALPHA[s])}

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
                            "fill_rate_test": round(float(np.minimum(bt.sales, q[name])[t].sum() / bt.sales[t].sum()), 3),
                            "achieved": {g: {"target": target[name][g], "achieved_cv": round(share_covered(q[name], is_cv & (bt.group == g)), 3),
                                             "achieved_test": round(share_covered(q[name], is_test & (bt.group == g)), 3)} for g in groups}}
        # sanity: at alpha 0.5 the cost-trained model is the median model
        for g in groups:
            if ALPHA[s][g] == 0.5:
                assert (q["GB trained on cost"][bt.group == g] == bt.p50_gbm[bt.group == g]).all()
        win = min(order, key=lambda n: methods[n]["cv_mean"])
        res["scenarios"][s] = {"methods": methods, "markup": markup, "winner_cv": win,
                               "test_winner": min(order, key=lambda n: methods[n]["test"])}
        print(f"\n{s}: € per 28 days (all stores and families)")
        print(pd.DataFrame({n: {"CV mean": methods[n]["cv_mean"], "CV sd": methods[n]["cv_sd"], "test": methods[n]["test"],
                                "fresh CV": methods[n]["fresh"]["cv_mean"], "short %": methods[n]["shortage_share_test"] * 100, "fill": methods[n]["fill_rate_test"]} for n in order}).T.to_string())
        print("achieved share cv (target): " + "; ".join(f"{n}: " + ", ".join(f"{g} {v['achieved_cv']:.3f} ({v['target']})" for g, v in methods[n]["achieved"].items()) for n in order))
        print("markups", markup, "| CV winner:", win, "| test winner:", res["scenarios"][s]["test_winner"], "\n")

    here.joinpath("costs.json").write_text(json.dumps(res, indent=1))
