"""How sure is each comparison? A paired bootstrap over the 13 cross-validation periods and the series inside them gives
three chances per comparison: A better, practically the same, B better. Two more sets of chances check the first one:
series only (every period once), and a block bootstrap (circular blocks of 3 neighbouring periods, then series).
Run metrics.py, quantiles13.py and costs.py first, then from the project root:
    uv run python metrics/significance.py
Trains nothing. Writes significance.json next to this file.
Zones are fixed in advance and are the same as evaluate13.py: 2% of the better mean score (bias: 0.5 points); costs ±2%."""
import json
import resource
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

here = Path(__file__).parent
sys.path.insert(0, str(here))
T0 = time.time()
KEYS = ["store_nbr", "family"]
SURGE, MIN_LEVEL, MIN_HISTORY = 1.2, 10, 56   # as in metrics.py
DRAWS, SEED = 2000, 0                          # seed 0 as in evaluate13.py and winner.py
ZONE_REL, ZONE_BIAS = 0.02, 0.005              # the zone of evaluate13.py: 2% of the better score; bias 0.5 points absolute
COST_ZONE = 0.02                               # ±2% of order cost: a planner would not change an ordering rule for less
WIDTHS = [0, .01, .02, .03, .05, .075, .10]    # zone widths for the sensitivity curve, relative to the better score
BLOCK = 3                                      # block bootstrap: 3 neighbouring periods, circular
CHUNK = 500                                    # bootstrap rows drawn at once (memory)
MODELS = {"p": ("Prophet", "p50_prophet"), "g": ("Gradient boosting", "p50_gbm"), "w": ("Weekday mean", "weekday_mean"), "t": ("TFT", "p50_tft")}
CLEAR = 0.95                                   # rule 1: a side is named only with >= 95% in the bootstrap AND the block bootstrap, stable zone

import evaluate13 as E  # noqa: E402  (constants only; its report runs under __main__)
assert (E.ZONE_REL, E.ZONE_BIAS, E.ZONE_WIDTHS, E.N_DRAWS, E.SEED) == (ZONE_REL, ZONE_BIAS, WIDTHS, DRAWS, SEED), "zone, draws or seed differ from evaluate13.py"

# ---- Load the forecasts and check them against the published study ----
bt = pd.read_csv("outputs/backtest13.csv.gz", parse_dates=["cutoff", "date"])
CUTOFFS = sorted(bt.cutoff.unique())
CV, TEST = CUTOFFS[:-1], CUTOFFS[-1]
assert len(CV) == 13
wape = lambda d, col: float((d[col] - d.sales).abs().sum() / d.sales.sum())
pub = {r["model"]: r for f in ("prophet", "gbm") for r in json.load(open(f"outputs/{f}.json"))["per_window"]}
# outputs/prophet.json and gbm.json were scored before the young-store rule and on the last four cutoffs of the year only.
# The weekday mean is the same rule on those four; Prophet and gradient boosting share the study's 779-day history on the test cutoff only.
for c in CUTOFFS[-4:]:
    got, ref = wape(bt[bt.cutoff == c], "weekday_mean"), pub["4-week weekday mean"][f"daily {c.date()}"]
    assert abs(got - ref) < 0.0005, ("weekday mean", c, got, ref)
for name, col in [("Prophet", "p50_prophet"), ("Gradient boosting", "p50_gbm")]:
    got, ref = wape(bt[bt.cutoff == TEST], col), pub[name][f"daily {TEST.date()}"]
    assert abs(got - ref) < 0.0005, (name, got, ref)

train = pd.read_csv("data/train.csv", usecols=["date", "store_nbr", "sales"], parse_dates=["date"])
store_day = train.groupby(["store_nbr", "date"]).sales.sum()
opened = store_day[store_day > 0].reset_index().groupby("store_nbr").date.min()
bt = bt[(bt.cutoff - bt.store_nbr.map(opened)).dt.days >= MIN_HISTORY].reset_index(drop=True)
M = json.loads((here / "metrics.json").read_text())
assert list(M["windows"]) == [str(c.date()) for c in CUTOFFS]
for c in CUTOFFS:  # ... and after it, against metrics.json, period by period, every model
    for name, col in E.MODELS.items():
        assert abs(wape(bt[bt.cutoff == c], col) - M["windows"][str(c.date())][name]["WAPE"]) < 0.0005, (name, c)
fresh = set(json.load(open("outputs/series_gbm.json"))["fresh"])
bt["fresh"] = bt.family.isin(fresh)

# ---- Sums per period × series: every metric is a ratio of these, so one bootstrap draw is a weighted sum ----
y = bt.sales
group = bt.groupby(["cutoff", *KEYS], sort=True).ngroup().to_numpy()
INDEX = bt.groupby(["cutoff", *KEYS], sort=True).size().index
SUMS = {}  # column name -> sum per (period, series); summed at once so no row-level table of all columns is kept

def add(**columns):
    for name, v in columns.items():
        SUMS[name] = np.bincount(group, weights=np.asarray(v, dtype=float), minlength=len(INDEX))

add(n=np.ones(len(bt)), y=y, y2=y ** 2, sold=(y > 0) * 1.0, y_fresh=y * bt.fresh)
busy = (bt.level >= MIN_LEVEL) & (bt.weekday_mean > 0)
surge = busy & (y >= SURGE * bt.weekday_mean)
for k, (_, col) in MODELS.items():
    f = bt[col]; e = f - y
    flag = busy & (f >= SURGE * bt.weekday_mean)
    add(**{f"abs_{k}": e.abs(), f"sq_{k}": e ** 2, f"e_{k}": e, f"ape_{k}": (e.abs() / y).where(y > 0, 0),
           f"log_{k}": (np.log1p(f) - np.log1p(y)) ** 2, f"over_{k}": e.clip(lower=0) * bt.fresh, f"short_{k}": (-e).clip(lower=0) * bt.fresh,
           f"tp_{k}": (flag & surge) * 1.0, f"fp_{k}": (flag & ~surge) * 1.0, f"fn_{k}": (~flag & surge) * 1.0, f"tn_{k}": (busy & ~flag & ~surge) * 1.0})

# ---- Order cost per row, fresh families only, for each price ratio (shortage ÷ leftover). Order rules come from costs.py ----
import costs as C  # noqa: E402  (loads the cached forecasts; its report only runs as a script)
assert (C.bt[["cutoff", "date", "store_nbr", "family"]].to_numpy() == bt[["cutoff", "date", "store_nbr", "family"]].to_numpy()).all()
MIDDLE = C.SCENARIOS["Middle"]["fresh"]                       # (€0.30 shortage, €0.70 leftover): the article's middle scenario
RATIOS = (0.25, 3 / 7, 0.5, 1, 2, 4, 10)                      # sweep: price of a leftover = 1; 3/7 = Middle
PRICES = {"Middle": MIDDLE} | {f"{r:g}": (r, 1.0) for r in RATIOS}
rowcost = lambda q, cu, co: (cu * (y - q).clip(lower=0) + co * (q - y).clip(lower=0)) * bt.fresh
MARKUPS, LEVELS = {}, {}

def tuned(mid, cu, co):
    """A flat markup on a middle forecast, as in costs.py: each cv period tuned on the other 12, the test on all 13."""
    tot = pd.DataFrame({m: rowcost(mid * (1 + m), cu, co).groupby(bt.cutoff).sum() for m in C.GRID}).loc[CV]
    mk = {c: float(tot.drop(index=c).sum().idxmin()) for c in CV} | {TEST: float(tot.sum().idxmin())}
    return mid * (1 + bt.cutoff.map(mk)), {str(c.date()): v for c, v in mk.items()}

for key, (cu, co) in PRICES.items():
    alpha = round(cu / (cu + co), 3)                           # the cached level of costs.py / quantiles13.py
    LEVELS[key] = alpha
    rules = {"P_mid": bt.p50_prophet, "P_lvl": C.range_quantile("prophet", alpha), "G_mid": bt.p50_gbm, "G_lvl": C.bt[f"q{alpha:g}"],
             "TFT_mid": bt.p50_tft, "TFT_lvl": C.range_quantile("tft", alpha)}
    rules["P_mk"], mp = tuned(bt.p50_prophet, cu, co)
    rules["G_mk"], mg = tuned(bt.p50_gbm, cu, co)
    if key == "Middle":                                        # tuned gradient boosting: middle and its own fit at 0.3
        rules |= {"T_mid": bt.p50_gbm_tuned, "T_lvl": C.bt["qt0.3"]}
        rules["T_mk"], mt = tuned(bt.p50_gbm_tuned, cu, co)
    MARKUPS[key] = {"Prophet": mp, "Gradient boosting": mg} | ({"Gradient boosting tuned": mt} if key == "Middle" else {})
    for r, q in rules.items():
        add(**{f"cost_{key}_{r}": rowcost(q, cu, co)})
sums = pd.DataFrame(SUMS, index=INDEX)
COLS = list(sums.columns)
del SUMS

def metric(name, k):
    """The metric as a function of a table S of column totals (a dict of numbers or of arrays)."""
    def prf(S):
        tp, fp, fn = S[f"tp_{k}"], S[f"fp_{k}"], S[f"fn_{k}"]
        return tp / (tp + fp), tp / (tp + fn), 2 * tp / (2 * tp + fp + fn)
    return {"MAE": lambda S: S[f"abs_{k}"] / S["n"], "RMSE": lambda S: np.sqrt(S[f"sq_{k}"] / S["n"]),
            "Bias": lambda S: np.abs(S[f"e_{k}"]) / S["y"], "WAPE": lambda S: S[f"abs_{k}"] / S["y"],
            "MAPE": lambda S: S[f"ape_{k}"] / S["sold"], "RMSLE": lambda S: np.sqrt(S[f"log_{k}"] / S["n"]),
            "R2": lambda S: 1 - S[f"sq_{k}"] / (S["y2"] - S["y"] ** 2 / S["n"]),
            "fresh_over": lambda S: S[f"over_{k}"] / S["y_fresh"], "fresh_short": lambda S: S[f"short_{k}"] / S["y_fresh"],
            "accuracy": lambda S: (S[f"tp_{k}"] + S[f"tn_{k}"]) / (S[f"tp_{k}"] + S[f"tn_{k}"] + S[f"fp_{k}"] + S[f"fn_{k}"]),
            "precision": lambda S: prf(S)[0], "recall": lambda S: prf(S)[1], "F1": lambda S: prf(S)[2]}[name]

# AUC is left out: it is a ranking score over rows, not a ratio of sums, so a draw would need a full re-sort.
LOWER = {"MAE": True, "RMSE": True, "Bias": True, "WAPE": True, "MAPE": True, "RMSLE": True, "R2": False, "fresh_over": True,
         "fresh_short": True, "accuracy": False, "precision": False, "recall": False, "F1": False}
# recombining the sums must give metrics.json: pooled cross-validation and each period (bias as a signed value there)
signed = lambda name, k, S: metric(name, k)(S) * (np.sign(S[f"e_{k}"]) if name == "Bias" else 1)
cv_tot = sums.loc[CV].sum()
worst_recombine = 0.0
for name in LOWER:
    for k, (model, _) in MODELS.items():
        if name not in M["cv"][model]:   # the weekday mean has no yes/no scores in metrics.json (it never raises an alarm)
            continue
        checks = [(cv_tot, M["cv"][model][name])] + [(sums.loc[c].sum(), M["windows"][str(c.date())][model][name]) for c in CUTOFFS]
        for S, ref in checks:
            got = float(signed(name, k, S))
            worst_recombine = max(worst_recombine, abs(got - ref) / max(1, abs(ref)))
            assert abs(got - ref) < 5e-5 * max(1, abs(ref)), (name, model, got, ref)  # metrics.json keeps 5 decimals

# ---- The bootstrap: column totals per (draw, slot), one tensor per scheme, shared by every comparison (paired) ----
tables = {c: sums.loc[c].to_numpy(float) for c in CUTOFFS}
rng = np.random.default_rng(SEED)
NS = len(CV)

def totals(pick):
    """pick[draw, slot] = which cv period fills that slot. Inside each picked period the series are drawn again with replacement.
    Returns T[draw, slot, column]: column totals of the resampled period."""
    T = np.empty((DRAWS, NS, len(COLS)))
    for j, c in enumerate(CV):
        A = tables[c]
        where = np.argwhere(pick == j)
        for s in range(0, len(where), CHUNK):
            part = where[s:s + CHUNK]
            W = rng.multinomial(len(A), np.full(len(A), 1 / len(A)), size=len(part)).astype(float)
            T[part[:, 0], part[:, 1]] = W @ A
    return T

SCHEMES = {"two": totals(rng.integers(0, NS, size=(DRAWS, NS)))}                                  # periods, then series (first: the same stream as evaluate13.py)
SCHEMES["series"] = totals(np.tile(np.arange(NS), (DRAWS, 1)))                                     # every period once
starts = rng.integers(0, NS, size=(DRAWS, -(-NS // BLOCK)))
SCHEMES["block"] = totals(((starts[:, :, None] + np.arange(BLOCK)) % NS).reshape(DRAWS, -1)[:, :NS])  # blocks of 3, then series

def draws(fn, scheme):
    """The statistic per draw: fn of the column totals in each slot, averaged over the 13 slots."""
    T = SCHEMES[scheme]
    with np.errstate(divide="ignore", invalid="ignore"):
        v = fn({c: T[:, :, i] for i, c in enumerate(COLS)})
    assert np.isfinite(v).all(), "non-finite bootstrap draw"
    return v.mean(axis=1)

def three(d, zone, lower):
    """Chances that A is better, the same, B is better, from the gap draws d = A − B."""
    a = d < -zone if lower else d > zone
    b = d > zone if lower else d < -zone
    return float(a.mean()), float(1 - a.mean() - b.mean()), float(b.mean())

LABELS = ("a", "same", "b")
top = lambda p: LABELS[int(np.argmax(p))]

def compare(fa, fb, lower, kind):
    """fa, fb: statistic functions of a column-total table. kind: 'accuracy', 'bias' or 'cost'.
    Accuracy: gap A − B in metric units, zone 2% of the better mean. Bias: |bias|, zone 0.5 points. Cost: gap relative to the cheaper, zone ±2%."""
    wa = [float(fa(dict(zip(COLS, tables[c].sum(0))))) for c in CV]
    wb = [float(fb(dict(zip(COLS, tables[c].sum(0))))) for c in CV]
    a, b = statistics.mean(wa), statistics.mean(wb)
    best = min(a, b) if lower else max(a, b)
    scale = abs(best) if kind == "cost" else 1
    unit = (lambda w: w * ZONE_BIAS / ZONE_REL) if kind == "bias" else (lambda w: w) if kind == "cost" else (lambda w: w * abs(best))
    zone = COST_ZONE if kind == "cost" else unit(ZONE_REL)
    D = {s: (draws(fa, s) - draws(fb, s)) / scale for s in SCHEMES}
    A2, B2 = draws(fa, "two"), draws(fb, "two")
    p, s1, bk = (three(D[s], zone, lower) for s in ("two", "series", "block"))
    better = lambda u, v: u < v if lower else u > v
    ta, tb = (float(f(dict(zip(COLS, tables[TEST].sum(0))))) for f in (fa, fb))
    q = lambda d: [float(np.quantile(d, .05)), float(np.quantile(d, .95))]
    extra = {}
    if kind == "cost":
        ma, mb = statistics.median(wa), statistics.median(wb)
        extra = {"a_median": ma, "b_median": mb, "median_gap": ma / mb - 1, "period_ratios": [u / v for u, v in zip(wa, wb)]}
    return {**extra, "a": a, "b": b, "a_windows": wa, "b_windows": wb, "gap": (a - b) / scale,
            "gap_unit": "relative to the cheaper" if kind == "cost" else "absolute |bias|" if kind == "bias" else "metric units",
            "interval90": q(D["two"]), "interval90_series_only": q(D["series"]), "interval90_block": q(D["block"]),
            "ratio": a / b, "ratio_interval90": q(A2 / B2),
            "zone": zone, "zone_rule": "±2% of order cost" if kind == "cost" else "0.5 points of bias" if kind == "bias" else "2% of the better mean score",
            "p_a": p[0], "p_same": p[1], "p_b": p[2],
            "p_a_series_only": s1[0], "p_same_series_only": s1[1], "p_b_series_only": s1[2],
            "p_a_block": bk[0], "p_same_block": bk[1], "p_b_block": bk[2], "block_changes_largest": top(bk) != top(p),
            "wins": int(sum(better(u, v) for u, v in zip(wa, wb))), "n_windows": NS, "test_a": ta, "test_b": tb,
            "test_agrees": bool(better(ta, tb) == better(a, b)), "lower_is_better": lower,
            "sensitivity": {f"{w:g}": dict(zip(("p_a", "p_same", "p_b"), three(D["two"], w if kind == "cost" else unit(w), lower))) for w in WIDTHS}}

def verdict(v):
    """Rule 1. A side (A better, practically the same, B better) is named only if its share is >= 95% in the bootstrap AND in the
    block bootstrap AND the largest share is the same for zones of 1% to 5%. Otherwise 'none' (no clear winner); v['lean'] keeps the largest."""
    p = [v["p_a"], v["p_same"], v["p_b"]]
    main = top(p)
    stable = {main} == {top(list(v["sensitivity"][f"{w:g}"].values())) for w in (.01, .02, .03, .05)}
    return main if max(p) >= CLEAR and v[f"p_{main}_block"] >= CLEAR and stable else "none"

def lean(v):
    p = [v["p_a"], v["p_same"], v["p_b"]]
    return {"lean": top(p), "lean_share": max(p), "zone_stable": {top(p)} == {top(list(v["sensitivity"][f"{w:g}"].values())) for w in (.01, .02, .03, .05)}}

res = {"draws": DRAWS, "seed": SEED, "periods": [str(c.date()) for c in CV], "test": str(TEST.date()), "block_length": BLOCK,
       "zone": {"relative": ZONE_REL, "bias_points": ZONE_BIAS, "cost": COST_ZONE, "fixed": "before the chances were computed; the same as evaluate13.py"},
       "widths": WIDTHS, "auc": "not resampled: AUC is a ranking score over rows, not a ratio of sums", "comparisons": {}}
YES_NO = {"accuracy", "precision", "recall", "F1"}   # the weekday mean never raises an alarm: these compare with Prophet
kind_of = lambda name: "bias" if name == "Bias" else "accuracy"
signed_bias = lambda k: [float(sums.loc[c][f"e_{k}"].sum() / sums.loc[c]["y"].sum()) for c in CV]
res["comparisons_prophet_gb"], res["comparisons_tft_gb"], res["comparisons_tft"] = {}, {}, {}  # TFT against gradient boosting; TFT against the weekday mean (yes/no scores: against Prophet)
for name, lower in LOWER.items():   # the card pairs: gradient boosting against the manager's rule (numbers) or against Prophet (yes/no)
    b = "p" if name in YES_NO else "w"
    res["comparisons"][name] = {"a_name": "Gradient boosting", "b_name": MODELS[b][0], **compare(metric(name, "g"), metric(name, b), lower, kind_of(name))}
    res["comparisons_prophet_gb"][name] = {"a_name": "Prophet", "b_name": "Gradient boosting", **compare(metric(name, "p"), metric(name, "g"), lower, kind_of(name))}
    res["comparisons_tft_gb"][name] = {"a_name": "TFT", "b_name": "Gradient boosting", **compare(metric(name, "t"), metric(name, "g"), lower, kind_of(name))}
    res["comparisons_tft"][name] = {"a_name": "TFT", "b_name": MODELS[b][0], **compare(metric(name, "t"), metric(name, b), lower, kind_of(name))}
PAIR_GROUPS = {"comparisons": ("g", "w"), "comparisons_prophet_gb": ("p", "g"), "comparisons_tft_gb": ("t", "g"), "comparisons_tft": ("t", "w")}
for group, (ka, kb) in PAIR_GROUPS.items():   # bias: the bars are mean |bias|; the signed mean lets the reader reconcile
    v = res[group]["Bias"]
    v["a_signed_mean"], v["b_signed_mean"] = statistics.mean(signed_bias(ka)), statistics.mean(signed_bias(kb))

costfn = lambda key, rule: (lambda S, col=f"cost_{key}_{rule}": S[col])
COST_PAIRS = {  # name: (A, B). G = gradient boosting, P = Prophet, T = tuned gradient boosting; mid = middle forecast, mk = tuned flat markup, lvl = cost level
    "rule_vs_middle": ("G_lvl", "G_mid"), "rule_vs_markup": ("G_lvl", "G_mk"), "markup_vs_middle": ("G_mk", "G_mid"),
    "p_rule_vs_middle": ("P_lvl", "P_mid"), "p_rule_vs_markup": ("P_lvl", "P_mk"),
    "models_at_level": ("G_lvl", "P_lvl"), "models_at_middle": ("G_mid", "P_mid"), "models_with_markup": ("G_mk", "P_mk"),
    "tuned_at_level": ("T_lvl", "G_lvl"), "tuned_at_middle": ("T_mid", "G_mid"),
    "t_rule_vs_middle": ("T_lvl", "T_mid"), "t_rule_vs_markup": ("T_lvl", "T_mk"), "t_markup_vs_middle": ("T_mk", "T_mid"),
    "tft_rule_vs_middle": ("TFT_lvl", "TFT_mid"), "tft_vs_gb_at_level": ("TFT_lvl", "G_lvl"), "tft_vs_gb_at_middle": ("TFT_mid", "G_mid"),
    "tft_vs_p_at_level": ("TFT_lvl", "P_lvl"), "tft_vs_p_at_middle": ("TFT_mid", "P_mid")}
cost_compare = lambda key, a, b: {"a_rule": a, "b_rule": b, **compare(costfn(key, a), costfn(key, b), True, "cost")}
rules_of = lambda key: {c.split("_", 2)[2] for c in COLS if c.startswith(f"cost_{key}_")}
res["cost"] = {"group": "fresh", "prices": {"shortage": MIDDLE[0], "leftover": MIDDLE[1]}, "level": LEVELS["Middle"], "markups": MARKUPS["Middle"],
               "euros": {r: {"cv_mean": statistics.mean(w := [float(tables[c][:, COLS.index(f"cost_Middle_{r}")].sum()) for c in CV]),
                             "cv_sd": statistics.stdev(w), "windows": w, "test": float(tables[TEST][:, COLS.index(f"cost_Middle_{r}")].sum())}
                         for r in sorted(rules_of("Middle"))},
               "comparisons": {n: cost_compare("Middle", a, b) for n, (a, b) in COST_PAIRS.items()}}
res["sweep"] = []
for r in RATIOS:
    key, have = f"{r:g}", rules_of(f"{r:g}")
    res["sweep"].append({"ratio": r, "level": LEVELS[key], "markups": MARKUPS[key],
                         "comparisons": {n: cost_compare(key, a, b) for n, (a, b) in COST_PAIRS.items() if {a, b} <= have}})
for group in (res["comparisons"], res["comparisons_prophet_gb"], res["comparisons_tft_gb"], res["comparisons_tft"], res["cost"]["comparisons"], *[s_["comparisons"] for s_ in res["sweep"]]):
    for v in group.values():
        v["verdict"] = verdict(v)
        v.update(lean(v))
res["rule"] = ("A side is named only if its share is at least 95% in the bootstrap and in the block bootstrap, and the largest share "
               "is the same for zones of 1% to 5%; otherwise no clear winner.")


if __name__ == "__main__":
    checks = []
    # 1. a forecast compared with itself is always practically the same; the three chances sum to 1 in every set
    f = metric("WAPE", "p")
    me = compare(f, f, True, "accuracy")
    assert me["p_same"] == me["p_same_series_only"] == me["p_same_block"] == 1
    for v in [*res["comparisons"].values(), *res["comparisons_prophet_gb"].values(), *res["comparisons_tft_gb"].values(), *res["comparisons_tft"].values(), *res["cost"]["comparisons"].values()]:
        for suf in ("", "_series_only", "_block"):
            assert abs(v[f"p_a{suf}"] + v[f"p_same{suf}"] + v[f"p_b{suf}"] - 1) < 1e-12
    checks.append("self-comparison: practically the same in all draws; chances sum to 1 in every set")
    # 2. period scores and wins equal metrics.json
    for name, v in [*res["comparisons"].items(), *res["comparisons_prophet_gb"].items(), *res["comparisons_tft_gb"].items(), *res["comparisons_tft"].items()]:
        ref_a = [M["windows"][p_][v["a_name"]][name] for p_ in res["periods"]]
        ref_b = [M["windows"][p_][v["b_name"]][name] for p_ in res["periods"]]
        if name == "Bias":
            ref_a, ref_b = [abs(x) for x in ref_a], [abs(x) for x in ref_b]
        assert max(abs(u - w) for u, w in zip(v["a_windows"] + v["b_windows"], ref_a + ref_b)) < 5e-5 * max(1, *map(abs, ref_a + ref_b)), name
        lower = LOWER[name]
        assert v["wins"] == sum((u < w) if lower else (u > w) for u, w in zip(ref_a, ref_b)), name
        if name == "Bias":
            sa = [M["windows"][p_][v["a_name"]]["Bias"] for p_ in res["periods"]]
            assert abs(v["a_signed_mean"] - statistics.mean(sa)) < 5e-5, "signed bias"
    checks.append(f"period scores of every accuracy comparison equal metrics.json (largest relative recombination error {worst_recombine:.2e})")
    # 3. every pair that also exists in evaluation13.json (same draws: seed 0, periods then series): chances within ±0.03
    ev = json.loads((here / "evaluation13.json").read_text())["comparisons"]["pairs"]
    worst_cross, n_cross = 0.0, 0
    for group in PAIR_GROUPS:
        for k in ("WAPE", "MAE", "RMSLE", "Bias"):
            got = res[group][k]
            key = f"{got['a_name']} vs {got['b_name']}|{k}"
            if key not in ev:
                continue
            ref = ev[key]
            diff = max(abs(got[c_] - ref[c_]) for c_ in ("p_a", "p_same", "p_b"))
            worst_cross, n_cross = max(worst_cross, diff), n_cross + 1
            print(f"cross-check {key:40} here {got['p_a']:.4f}/{got['p_same']:.4f}/{got['p_b']:.4f}  evaluation13 {ref['p_a']:.4f}/{ref['p_same']:.4f}/{ref['p_b']:.4f}  max diff {diff:.4f}")
            assert diff <= 0.03, (key, diff)
    assert n_cross >= 8, n_cross
    res["cross_check_max_diff"] = worst_cross
    checks.append(f"{n_cross} pairs also in evaluation13.json: chances within 0.03 (largest difference {worst_cross:.4f})")
    # 4. order costs equal costs.json (Middle scenario, fresh block), period by period, and the markups are the same
    CJ = json.loads((here / "costs.json").read_text())["scenarios"]["Middle"]
    NAMES = {"P_mid": "Prophet middle", "P_lvl": "Prophet at cost level", "G_mid": "GB middle", "G_lvl": "GB trained on cost",
             "G_mk": "GB middle + markup", "T_mid": "GB tuned middle", "T_lvl": "GB tuned trained on cost",
             "TFT_mid": "TFT middle", "TFT_lvl": "TFT at cost level"}
    for r, name in NAMES.items():
        ref = CJ["methods"][name]["fresh"]
        assert len(ref["windows"]) == 14, name
        for c in CUTOFFS:
            got = float(tables[c][:, COLS.index(f"cost_Middle_{r}")].sum())
            assert abs(got - ref["windows"][str(c.date())]) <= 1, (r, c, got, ref["windows"][str(c.date())])
        assert abs(res["cost"]["euros"][r]["cv_mean"] - ref["cv_mean"]) <= 1 and abs(res["cost"]["euros"][r]["test"] - ref["test"]) <= 1, r
    assert MARKUPS["Middle"]["Gradient boosting"] == CJ["markup"]["fresh"], (MARKUPS["Middle"]["Gradient boosting"], CJ["markup"]["fresh"])
    checks.append("fresh order cost of 7 rules × 14 periods equals costs.json (±€1); the tuned markups are the same")
    # 5. equal prices: the cost level is the middle forecast, so no saving, for both models
    one = next(x for x in res["sweep"] if x["ratio"] == 1)["comparisons"]
    assert abs(one["rule_vs_middle"]["gap"]) < 1e-9 and abs(one["p_rule_vs_middle"]["gap"]) < 1e-6, (one["rule_vs_middle"]["gap"], one["p_rule_vs_middle"]["gap"])
    # 6. the sweep at 3/7 is the Middle scenario in other units (same ratio, same verdict)
    mid37 = next(x for x in res["sweep"] if abs(x["ratio"] - 3 / 7) < 1e-9)["comparisons"]
    for n, v in mid37.items():
        assert abs(v["ratio"] - res["cost"]["comparisons"][n]["ratio"]) < 1e-9 and v["verdict"] == res["cost"]["comparisons"][n]["verdict"], n
    checks.append("equal prices give zero saving; the sweep at 3/7 equals the Middle scenario")
    res["checks"] = checks
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 30  # bytes on macOS
    res["run"] = {"seconds": round(time.time() - T0), "peak_memory_gb": round(peak, 2)}
    (here / "significance.json").write_text(json.dumps(res, indent=1))

    word = {"a": "A", "same": "same", "b": "B", "none": "no clear winner"}
    show = pd.DataFrame({k: {"A": v["a"], "B": v["b"], "gap": v["gap"], "zone": v["zone"], "P(A)": v["p_a"], "same": v["p_same"], "P(B)": v["p_b"],
                             "block A/s/B": f"{v['p_a_block']:.2f}/{v['p_same_block']:.2f}/{v['p_b_block']:.2f}", "wins": v["wins"],
                             "test ok": v["test_agrees"], "verdict": word[v["verdict"]]}
                         for k, v in (res["comparisons"] | {f"P-G {k_}": v_ for k_, v_ in res["comparisons_prophet_gb"].items()} | res["cost"]["comparisons"]).items()}).T
    pd.set_option("display.width", 250)
    print(show.to_string(float_format=lambda x: f"{x:.4f}"))
    print("\nfresh order cost, Middle prices (€ per 28 days): cv mean ± sd, test")
    for r, e in res["cost"]["euros"].items():
        print(f"  {r:6} {e['cv_mean']:>10,.0f} ± {e['cv_sd']:>9,.0f}   test {e['test']:>10,.0f}")
    print("\nprice sweep (fresh, gradient boosting): ratio, level, saving vs middle, vs markup")
    for x in res["sweep"]:
        m, k = x["comparisons"]["rule_vs_middle"], x["comparisons"]["rule_vs_markup"]
        print(f"  {x['ratio']:>5.3g}  {x['level']:.3f}  {1 - m['ratio']:+.1%} [{1 - m['ratio_interval90'][1]:+.1%}, {1 - m['ratio_interval90'][0]:+.1%}] {m['verdict']:>22}"
              f"   {1 - k['ratio']:+.1%} [{1 - k['ratio_interval90'][1]:+.1%}, {1 - k['ratio_interval90'][0]:+.1%}] {k['verdict']}")
    print("\nchecks:", *checks, sep="\n  ")
    print(f"runtime {res['run']['seconds']} s, peak memory {peak:.2f} GB")
