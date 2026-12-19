"""Evaluate the 13-window backtest (13 cross-validation windows + 1 test window). Trains nothing.
Run the backtest first (backtest13.py, tune.py, assemble13.py), then from the project root:
    uv run python metrics/evaluate13.py
Reads outputs/backtest13.csv.gz, outputs/backtest13_errors.csv.gz, outputs/tuning.json, data/train.csv."""
import json
import re
import sys
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import picwords  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent

# ---- Fixed choices, set before any score is computed (design.md decisions 5 and 6) ----
MAIN_METRICS = ["WAPE", "Bias", "MAE", "RMSLE"]
SECONDARY_METRICS = ["MAPE", "RMSE", "MASE"]
MODELS = {"Last week": "last_week", "Weekday mean": "weekday_mean", "ETS": "p50_ets", "Prophet": "p50_prophet",
          "Gradient boosting": "p50_gbm", "TFT": "p50_tft", "Prophet tuned": "p50_prophet_tuned", "Gradient boosting tuned": "p50_gbm_tuned"}
FOUR = ["ETS", "Prophet", "Gradient boosting", "TFT"]  # the four default models (was THREE)
PAIRS = ([(m, "Weekday mean") for m in MODELS if m != "Weekday mean"]            # every model against the weekday mean
         + [("ETS", "Prophet"), ("ETS", "Gradient boosting"), ("Prophet", "Gradient boosting"),
            ("TFT", "ETS"), ("TFT", "Prophet"), ("TFT", "Gradient boosting")]  # the four against each other
         + [("Prophet tuned", "Prophet"), ("Gradient boosting tuned", "Gradient boosting")])    # tuned against default
ZONE_REL = 0.02                 # "practically the same": 2% of the better score
ZONE_BIAS = 0.005               # for bias: 0.5 percentage points
ZONE_WIDTHS = [0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10]  # sensitivity, relative
N_DRAWS = 2000                  # paired bootstrap: windows, then series
SEED = 0
MIN_HISTORY = 56                # a store counts only after 56 days of sales before the cutoff
N_CV, N_ROWS_TOTAL, N_ROWS_TEST = 13, 698_544, 49_896
CHRISTMAS_CUTOFF = "2016-12-07"  # window 7 Dec 2016 to 3 Jan 2017
TOL = 0.0005                    # published-number match
Z90 = 1.2816                    # P90 of a normal shape, in standard deviations (as costs.py)
RANGE_MODELS = {"ETS": "ets", "Prophet": "prophet", "Gradient boosting": "gbm", "TFT": "tft",
                "Prophet tuned": "prophet_tuned", "Gradient boosting tuned": "gbm_tuned"}  # models with P10/P50/P90
# Price assumptions of costs.py (fresh families only): (shortage cu, leftover co) per unit in euro; stock level = cu / (cu + co)
FRESH_PRICES = {"Cheap leftovers": (0.50, 0.50), "Middle": (0.30, 0.70), "Costly leftovers": (0.20, 0.80)}
OFF_TARGET = 0.10               # flag a cost row when achieved level is >10 points from target

FILES = {"forecasts": "outputs/backtest13.csv.gz", "errors": "outputs/backtest13_errors.csv.gz", "tuning": "outputs/tuning.json"}
PRODUCERS = ("uv run python metrics/backtest13.py && uv run python metrics/tune.py "
             "&& uv run python metrics/assemble13.py")

# ---- 1. Inputs and checks ----
def check_files():
    missing = [f for f in FILES.values() if not (ROOT / f).exists()]
    if missing:
        sys.exit(f"Missing input: {', '.join(missing)}. Produce it with:\n  {PRODUCERS}")

@cache
def load_forecasts():
    bt = pd.read_csv(ROOT / FILES["forecasts"], parse_dates=["cutoff", "date"])
    cuts = bt.groupby("cutoff").split.agg(lambda s: set(s))
    ok = (bt.cutoff.nunique() == 14 and len(bt) == N_ROWS_TOTAL and (cuts == {"cv"}).sum() == N_CV and (cuts == {"test"}).sum() == 1)
    if not ok:
        sys.exit(f"{FILES['forecasts']} is incomplete (need 14 windows, {N_ROWS_TOTAL} rows, 13 cv + 1 test). Produce it with:\n  {PRODUCERS}")
    return bt

@cache
def load_errors():
    return pd.read_csv(ROOT / FILES["errors"])

@cache
def load_tuning():
    return json.loads((ROOT / FILES["tuning"]).read_text())

@cache
def first_selling_day():
    train = pd.read_csv(ROOT / "data/train.csv", usecols=["date", "store_nbr", "sales"], parse_dates=["date"])
    day = train.groupby(["store_nbr", "date"]).sales.sum()
    return day[day > 0].reset_index().groupby("store_nbr").date.min()

def apply_young_store_rule(bt):
    """Same rule as metrics.py, alike for every model: drop a store from a window if it sold for < 56 days before the cutoff."""
    keep = (bt.cutoff - bt.store_nbr.map(first_selling_day())).dt.days >= MIN_HISTORY
    return bt[keep].reset_index(drop=True)

def count_per_window(bt):
    g = bt.groupby("cutoff")
    return {str(c.date()): {"split": bt.split[g.indices[c][0]], "rows": int(len(w)), "series": int(w[["store_nbr", "family"]].drop_duplicates().shape[0])}
            for c, w in g}

def load_inputs():
    check_files()
    raw = load_forecasts()
    bt = apply_young_store_rule(raw)
    counts = count_per_window(bt)
    return bt, counts

# ---- Checks of the fixed choices against design.md decisions 5 and 6 ----
def check_constants():
    assert ZONE_REL == 0.02 and ZONE_BIAS == 0.005
    assert ZONE_WIDTHS == [0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10]
    assert N_DRAWS == 2000 and isinstance(SEED, int)
    assert MAIN_METRICS == ["WAPE", "Bias", "MAE", "RMSLE"] and SECONDARY_METRICS == ["MAPE", "RMSE", "MASE"]
    assert len(MODELS) == 8 and len(PAIRS) == 7 + 6 + 2 and len(set(PAIRS)) == len(PAIRS)
    assert all(a in MODELS and b in MODELS for a, b in PAIRS)

def check_inputs(raw, bt, counts):
    assert raw.cutoff.nunique() == 14 and len(raw) == N_ROWS_TOTAL
    assert (raw.groupby("cutoff").split.first() == "cv").sum() == N_CV and (raw.groupby("cutoff").split.first() == "test").sum() == 1
    assert len(counts) == 14 and sum(c["split"] == "cv" for c in counts.values()) == N_CV
    test = [c for c in counts.values() if c["split"] == "test"]
    assert len(test) == 1 and test[0]["rows"] == N_ROWS_TEST, test
    assert all(c["rows"] == c["series"] * 28 for c in counts.values())  # every kept series has all 28 days
    assert len(bt) == sum(c["rows"] for c in counts.values()) <= N_ROWS_TOTAL

# ---- 2. Scores ----
@cache
def fresh_families():
    return set(json.loads((ROOT / "outputs/series_gbm.json").read_text())["fresh"])

@cache
def mase_scale():
    """Per (cutoff, store, family): mean abs change from the same weekday a week earlier over the 8 weeks before the cutoff (metrics.py)."""
    train = pd.read_csv(ROOT / "data/train.csv", usecols=["date", "store_nbr", "family", "sales"], parse_dates=["date"])
    wide = train.pivot_table(index="date", columns=["store_nbr", "family"], values="sales")
    parts = [wide.loc[c - pd.Timedelta(days=63):c - pd.Timedelta(days=1)].diff(7).abs().iloc[7:].mean().rename("scale").reset_index().assign(cutoff=c)
             for c in load_forecasts().cutoff.unique()]
    return pd.concat(parts)

def add_scale(bt):
    return bt.merge(mase_scale(), on=["cutoff", "store_nbr", "family"], how="left", validate="m:1")

def window_key(c):
    return str(pd.Timestamp(c).date())

def accuracy(d, f):
    """All seven accuracy metrics of forecast f against sales on one window (definitions of metrics.py)."""
    y, sold, e = d.sales, d.sales > 0, f - d.sales
    mase = d.assign(e=e.abs()).groupby(["store_nbr", "family"]).agg(e=("e", "mean"), s=("scale", "first")).query("s > 0")
    return {"WAPE": e.abs().sum() / y.sum(), "Bias": e.sum() / y.sum(), "MAE": e.abs().mean(), "RMSLE": np.sqrt(((np.log1p(f) - np.log1p(y)) ** 2).mean()),
            "MAPE": (e.abs()[sold] / y[sold]).mean(), "RMSE": np.sqrt((e ** 2).mean()), "MASE": (mase.e / mase.s).mean()}

def score_accuracy(bt):
    """acc[model][metric][window] for all 7 forecasts and 14 windows."""
    acc = {m: {k: {} for k in MAIN_METRICS + SECONDARY_METRICS} for m in MODELS}
    for c, d in bt.groupby("cutoff"):
        for m, col in MODELS.items():
            for k, v in accuracy(d, d[col]).items():
                acc[m][k][window_key(c)] = float(v)
    return acc

def summarize(by_window, counts):
    """One metric of one model: 13 cv window values, mean and sample SD (all 13, and without Christmas), and the test value."""
    cv = {w: v for w, v in by_window.items() if counts[w]["split"] == "cv"}
    test = next(v for w, v in by_window.items() if counts[w]["split"] == "test")
    xmas = [v for w, v in cv.items() if w != CHRISTMAS_CUTOFF]
    sd = lambda x: float(np.std(x, ddof=1))
    return {"windows": cv, "cv_mean": float(np.mean(list(cv.values()))), "cv_sd": sd(list(cv.values())),
            "cv_mean_no_christmas": float(np.mean(xmas)), "cv_sd_no_christmas": sd(xmas), "test": test}

def summarize_all(acc, counts):
    return {m: {k: summarize(w, counts) for k, w in ks.items()} for m, ks in acc.items()}

def check_published(acc, counts):
    """Test window: Prophet, GBM, both baselines vs metrics.json (WAPE, bias, RMSLE). Three published windows: baselines only."""
    pub = json.loads((OUT / "metrics.json").read_text())
    test_w = next(w for w, c in counts.items() if c["split"] == "test")
    n = 0
    for m in ["Last week", "Weekday mean", "Prophet", "Gradient boosting"]:
        for k, pk in [("WAPE", "WAPE"), ("Bias", "Bias"), ("RMSLE", "RMSLE")]:
            assert abs(acc[m][k][test_w] - pub["test"][m][pk]) < TOL, ("test", m, k, acc[m][k][test_w], pub["test"][m][pk]); n += 1
    for w, pw in pub["windows"].items():
        for m in ["Last week", "Weekday mean"]:
            for k in ["WAPE", "Bias", "RMSLE"]:
                assert abs(acc[m][k][w] - pw[m][k]) < TOL, (w, m, k, acc[m][k][w], pw[m][k]); n += 1
    return n

def check_thirteen_plus_one(summary):
    for m, ks in summary.items():
        for k, s in ks.items():
            assert len(s["windows"]) == N_CV and np.isfinite(s["test"]) and np.isfinite(s["cv_mean"]) and np.isfinite(s["cv_sd"]), (m, k)
            assert CHRISTMAS_CUTOFF in s["windows"]
    assert set(summary) == set(MODELS) and all(set(ks) == set(MAIN_METRICS + SECONDARY_METRICS) for ks in summary.values())

def range_scores(d, tag):
    """Coverage on days with sales, mean width, pinball at P10 and P90, interval score (metrics.py `ranges`)."""
    y, lo, hi = d.sales, d[f"p10_{tag}"], d[f"p90_{tag}"]
    sold = y > 0
    pin = lambda q, a: float(np.maximum(a * (y - q), (a - 1) * (y - q)).mean())
    return {"coverage_sold": float(y.between(lo, hi)[sold].mean()), "width": float((hi - lo).mean()),
            "pinball10": pin(lo, .1), "pinball90": pin(hi, .9),
            "interval_score": float(((hi - lo) + 2 / .2 * ((lo - y).clip(lower=0) + (y - hi).clip(lower=0))).mean())}

RANGE_KEYS = ["coverage_sold", "width", "pinball10", "pinball90", "interval_score"]

def score_ranges(bt, counts):
    out = {}
    for m in FOUR:
        per = {k: {} for k in RANGE_KEYS}
        for c, d in bt.groupby("cutoff"):
            for k, v in range_scores(d, RANGE_MODELS[m]).items():
                per[k][window_key(c)] = v
        out[m] = {k: summarize(w, counts) for k, w in per.items()}
        out[m]["coverage_target"] = 0.8
    return out

def check_ranges(rng, bt):
    pub = json.loads((OUT / "metrics.json").read_text())
    test_w = next(w for w, c in LAST_COUNTS.items() if c["split"] == "test")
    ref = pub["test"]["Prophet"]["coverage_sold"]
    got = range_scores(bt[bt.cutoff == test_w], "prophet")["coverage_sold"]
    assert abs(got - ref) < TOL, (got, ref)
    assert abs(rng["Prophet"]["coverage_sold"]["test"] - ref) < TOL
    for m in FOUR:
        assert all(len(rng[m][k]["windows"]) == N_CV for k in RANGE_KEYS)

def score_fresh_waste(bt, counts):
    """Units forecast above (waste) and below (shortage) sales, as a share of fresh sales, per window."""
    fr = bt[bt.family.isin(fresh_families())]
    out = {m: {"fresh_over": {}, "fresh_short": {}} for m in MODELS}
    for c, d in fr.groupby("cutoff"):
        for m, col in MODELS.items():
            out[m]["fresh_over"][window_key(c)] = float((d[col] - d.sales).clip(lower=0).sum() / d.sales.sum())
            out[m]["fresh_short"][window_key(c)] = float((d.sales - d[col]).clip(lower=0).sum() / d.sales.sum())
    return {m: {k: summarize(w, counts) for k, w in ks.items()} for m, ks in out.items()}

def check_fresh_waste(fw, counts):
    pub = json.loads((OUT / "metrics.json").read_text())
    test_w = next(w for w, c in counts.items() if c["split"] == "test")
    for m in ["Prophet", "Gradient boosting"]:
        for k in ["fresh_over", "fresh_short"]:
            assert abs(fw[m][k]["windows"].get(test_w, fw[m][k]["test"]) - pub["test"][m][k]) < TOL, (m, k, fw[m][k]["test"], pub["test"][m][k])

def stock_level(d, tag, alpha):
    """Order at stock level alpha: a normal shape on the log scale through P10, P50, P90 (costs.py, one rule for all models)."""
    lo, mid, hi = (np.log1p(d[f"p{k}_{tag}"]) for k in (10, 50, 90))
    return np.expm1(mid + norm.ppf(alpha) * (hi - lo) / (2 * Z90)).clip(lower=0)

def order_cost(d, q, cu, co):
    return float((cu * (d.sales - q).clip(lower=0) + co * (q - d.sales).clip(lower=0)).sum())

def score_costs(bt, counts):
    """Order cost on fresh families: ordering the P50 and ordering at the cost-optimal stock level, plus achieved-against-target level."""
    fr = bt[bt.family.isin(fresh_families())]
    out = {"assumption": "prices are assumptions (no prices in the data); stock level is an approximation from the saved P10/P50/P90",
           "scenarios": {}}
    for s, (cu, co) in FRESH_PRICES.items():
        alpha = round(cu / (cu + co), 3)
        res = {"alpha": alpha, "cu": cu, "co": co, "models": {}}
        for m, col in MODELS.items():
            per = {"middle": {}, "at_level": {}, "achieved": {}}
            for c, d in fr.groupby("cutoff"):
                w = window_key(c)
                per["middle"][w] = order_cost(d, d[col], cu, co)
                if m in RANGE_MODELS:
                    q = stock_level(d, RANGE_MODELS[m], alpha)
                    per["at_level"][w] = order_cost(d, q, cu, co)
                    per["achieved"][w] = float((d.sales <= q).mean())
            r = {"middle": summarize(per["middle"], counts)}
            if m in RANGE_MODELS:
                r["at_level"] = summarize(per["at_level"], counts)
                r["achieved"] = summarize(per["achieved"], counts)
                gap_cv, gap_test = abs(r["achieved"]["cv_mean"] - alpha), abs(r["achieved"]["test"] - alpha)
                r["target"] = alpha
                r["off_target_points"] = {"cv": 100 * gap_cv, "test": 100 * gap_test}
                r["unreliable"] = bool(max(gap_cv, gap_test) > OFF_TARGET)
            res["models"][m] = r
        out["scenarios"][s] = res
    return out

def check_costs(costs, bt):
    fr = bt[bt.family.isin(fresh_families())]
    for m, tag in RANGE_MODELS.items():  # at level 0.5 the order is the P50
        assert np.allclose(stock_level(fr, tag, 0.5), fr[f"p50_{tag}"], atol=1e-9), m
    for s, res in costs["scenarios"].items():
        for m, r in res["models"].items():
            if "unreliable" in r:
                assert r["unreliable"] == (max(r["off_target_points"].values()) > 100 * OFF_TARGET), (s, m)
        if res["alpha"] == 0.5:  # ordering at level 0.5 costs the same as ordering the P50
            for m in RANGE_MODELS:
                assert abs(res["models"][m]["at_level"]["test"] - res["models"][m]["middle"]["test"]) < 1e-3 * max(1, res["models"][m]["middle"]["test"])

# ---- 3. Breakdowns, comparisons, winners ----
BANDS = [("<1", 0, 1), ("1-10", 1, 10), ("10-100", 10, 100), (">100", 100, np.inf)]
ID_MAP = {"ETS": "ets", "Prophet": "prophet", "Gradient boosting": "gbm", "Weekday mean": "weekday_mean", "Last week": "last_week", "TFT": "tft",
          "Prophet tuned": "prophet_tuned", "Gradient boosting tuned": "gbm_tuned"}
WINNER_MODELS = ["ETS", "Prophet", "Gradient boosting", "TFT", "Weekday mean"]  # four default models + the weekday mean (spec)

def volume_band(level):
    return pd.cut(level, [b[1] for b in BANDS] + [np.inf], right=False, labels=[b[0] for b in BANDS]).astype(str)

def group_keys(bt):
    """Grouping columns of the five breakdowns (design.md decision 8)."""
    lvl = bt.groupby(["cutoff", "store_nbr", "family"])["level"].transform("mean")
    return {"fresh_or_long_lasting": np.where(bt.family.isin(fresh_families()), "fresh", "long-lasting"),
            "volume_band": volume_band(lvl), "horizon_week": ((bt.date - bt.cutoff).dt.days // 7 + 1).astype(int).astype(str),
            "family": bt.family.to_numpy(), "window": bt.cutoff.map(window_key).to_numpy()}

def score_breakdowns(bt, counts):
    """WAPE and bias per group, per window (ratio of sums), cv mean +- SD, test value and sales share of each group."""
    cols = {"sales": bt.sales.to_numpy()}
    for m, col in MODELS.items():
        e = (bt[col] - bt.sales).to_numpy()
        cols[f"e|{m}"], cols[f"a|{m}"] = e, np.abs(e)
    base = pd.DataFrame(cols).assign(w=bt.cutoff.map(window_key).to_numpy())
    test_w = next(w for w, c in counts.items() if c["split"] == "test")
    out = {}
    for bname, keys in group_keys(bt).items():
        S = base.assign(g=keys).groupby(["g", "w"]).sum()
        cvmask = S.index.get_level_values("w").map(lambda w: counts[w]["split"] == "cv")
        tot_cv, tot_test = S.sales[cvmask].sum(), S.sales[~cvmask].sum()
        groups = {}
        for g, Sg in S.groupby(level="g"):
            Sg = Sg.droplevel("g")
            cv = Sg[[counts[w]["split"] == "cv" for w in Sg.index]]
            rec = {"sales_share_cv": float(cv.sales.sum() / tot_cv), "sales_share_test": float(Sg.sales.get(test_w, 0.0) / tot_test), "models": {}}
            if bname == "window":
                rec["christmas"] = g == CHRISTMAS_CUTOFF
                rec["split"] = counts[g]["split"]
            for m in MODELS:
                with np.errstate(divide="ignore", invalid="ignore"):
                    wape, bias = Sg[f"a|{m}"] / Sg.sales, Sg[f"e|{m}"] / Sg.sales
                wape, bias = wape.where(Sg.sales > 0), bias.where(Sg.sales > 0)  # a window without sales has no ratio
                cvw, cvb = wape[cv.index].dropna(), bias[cv.index].dropna()
                rec["models"][m] = {"WAPE": {"cv_mean": float(cvw.mean()), "cv_sd": float(cvw.std(ddof=1)) if len(cvw) > 1 else None, "n_windows": int(len(cvw)),
                                             "test": None if pd.isna(wape.get(test_w, np.nan)) else float(wape[test_w]), "windows": {w: (None if pd.isna(v) else float(v)) for w, v in wape.items()}},
                                    "Bias": {"cv_mean": float(cvb.mean()), "cv_sd": float(cvb.std(ddof=1)) if len(cvb) > 1 else None,
                                             "test": None if pd.isna(bias.get(test_w, np.nan)) else float(bias[test_w]), "windows": {w: (None if pd.isna(v) else float(v)) for w, v in bias.items()}}}
            groups[g] = rec
        out[bname] = groups
    return out

def check_breakdowns(bd, counts):
    for bname, groups in bd.items():
        assert abs(sum(g["sales_share_cv"] for g in groups.values()) - 1) < 1e-9, (bname, "cv")
        assert abs(sum(g["sales_share_test"] for g in groups.values()) - 1) < 1e-9, (bname, "test")
    win = bd["window"]
    assert len(win) == 14 and [w for w, g in win.items() if g["christmas"]] == [CHRISTMAS_CUTOFF]
    assert sum(g["split"] == "cv" for g in win.values()) == N_CV
    assert set(bd["horizon_week"]) == {"1", "2", "3", "4"} and set(bd["fresh_or_long_lasting"]) == {"fresh", "long-lasting"}
    assert set(bd["volume_band"]) <= {b[0] for b in BANDS}

# -- paired bootstrap (design.md decision 6): windows, then series; the 13 cv windows only --
def metric_sums(bt):
    """One row per (cutoff, series) with the sums every metric is a ratio of."""
    cols = {"y": bt.sales.to_numpy(), "n": np.ones(len(bt))}
    for m, col in MODELS.items():
        e = (bt[col] - bt.sales).to_numpy()
        cols[f"abs|{m}"], cols[f"e|{m}"] = np.abs(e), e
        cols[f"log|{m}"] = (np.log1p(bt[col].to_numpy()) - np.log1p(bt.sales.to_numpy())) ** 2
    return pd.DataFrame(cols).assign(cutoff=bt.cutoff.to_numpy(), store_nbr=bt.store_nbr.to_numpy(), family=bt.family.to_numpy()) \
        .groupby(["cutoff", "store_nbr", "family"]).sum()

def draw_stat(m, k, tot):
    with np.errstate(divide="ignore", invalid="ignore"):
        return {"WAPE": lambda: tot[f"abs|{m}"] / tot["y"], "Bias": lambda: np.abs(tot[f"e|{m}"]) / tot["y"],
                "MAE": lambda: tot[f"abs|{m}"] / tot["n"], "RMSLE": lambda: np.sqrt(tot[f"log|{m}"] / tot["n"])}[k]()

def bootstrap_draws(sums, cv_cutoffs):
    """For each model and main metric, N_DRAWS values of its mean over the picked windows. Same draws for every model (paired).
    Per draw and slot: pick a window (with replacement), then resample its series (multinomial weights). Bias is |bias| (lower is better).
    Heavy tails (Prophet windows with WAPE >> 1) are plain ratios of float64 sums, so nothing overflows; asserted finite."""
    rng = np.random.default_rng(SEED)
    pick = rng.integers(0, len(cv_cutoffs), size=(N_DRAWS, len(cv_cutoffs)))
    vals = {(m, k): np.zeros(pick.shape) for m in MODELS for k in MAIN_METRICS}
    for j, c in enumerate(cv_cutoffs):
        X = sums.loc[c]
        names, A = list(X.columns), X.to_numpy(float)
        where = np.argwhere(pick == j)
        if not len(where):
            continue
        W = rng.multinomial(len(A), np.full(len(A), 1 / len(A)), size=len(where)).astype(float)
        tot = dict(zip(names, (W @ A).T))
        for (m, k), v in vals.items():
            v[where[:, 0], where[:, 1]] = draw_stat(m, k, tot)
    out = {key: v.mean(axis=1) for key, v in vals.items()}
    assert all(np.isfinite(v).all() for v in out.values()), "non-finite bootstrap draw"
    return out

def window_scores(sums, cv_cutoffs):
    """Observed per-window main metrics of every model: obs[(m, k)] = array over the cv windows (|bias| for Bias)."""
    out = {}
    for m in MODELS:
        for k in MAIN_METRICS:
            out[(m, k)] = np.array([float(draw_stat(m, k, {c: sums.loc[w][c].sum() for c in sums.columns})) for w in cv_cutoffs])
    return out

def three_chances(d, zone):
    """Chances A better (gap below -zone), practically the same, B better; lower is better for every main metric here."""
    a, b = float((d < -zone).mean()), float((d > zone).mean())
    return {"p_a": a, "p_same": 1 - a - b, "p_b": b}

def zone_for(k, best, width):
    return width * ZONE_BIAS / ZONE_REL if k == "Bias" else width * max(best, 1e-12)  # bias: absolute; others: relative to the better score

def verdict_of(ch):
    return max((("A better", ch["p_a"]), ("practically the same", ch["p_same"]), ("B better", ch["p_b"])), key=lambda t: t[1])[0]

def run_bootstrap(sums, counts):
    cv_cutoffs = sorted(pd.Timestamp(w) for w, c in counts.items() if c["split"] == "cv")
    assert len(cv_cutoffs) == N_CV and all(counts[window_key(c)]["split"] == "cv" for c in cv_cutoffs)  # the test window is not used
    draws = bootstrap_draws(sums, cv_cutoffs)
    obs = window_scores(sums, cv_cutoffs)
    test_c = next(pd.Timestamp(w) for w, c in counts.items() if c["split"] == "test")
    res = {"draws": N_DRAWS, "seed": SEED, "design": "windows with replacement, then series with replacement, paired; 13 cv windows only; Bias compared as |bias|",
           "zone": {"relative": ZONE_REL, "bias_points": ZONE_BIAS, "fixed": "before the numbers were computed"}, "widths": ZONE_WIDTHS, "pairs": {}}
    for a, b in PAIRS:
        for k in MAIN_METRICS:
            oa, ob = obs[(a, k)], obs[(b, k)]
            ma, mb = float(oa.mean()), float(ob.mean())
            best = min(ma, mb)
            d = draws[(a, k)] - draws[(b, k)]
            if k != "Bias":
                d = d / max(best, 1e-12)  # relative gap; zone below is then a pure fraction
            zone_of = lambda w: (w * ZONE_BIAS / ZONE_REL) if k == "Bias" else w
            ch = three_chances(d, zone_of(ZONE_REL))
            sens = {f"{w:g}": {**three_chances(d, zone_of(w)), "verdict": verdict_of(three_chances(d, zone_of(w)))} for w in ZONE_WIDTHS}
            depends = sens["0.01"]["verdict"] != sens["0.05"]["verdict"]
            ta = float(draw_stat(a, k, {c: sums.loc[test_c][c].sum() for c in sums.columns}))
            tb = float(draw_stat(b, k, {c: sums.loc[test_c][c].sum() for c in sums.columns}))
            res["pairs"][f"{a} vs {b}|{k}"] = {
                "a": a, "b": b, "metric": k, "a_cv_mean": ma, "b_cv_mean": mb, "gap": (ma - mb) / (1 if k == "Bias" else max(best, 1e-12)),
                "gap_unit": "absolute (|bias|)" if k == "Bias" else "relative to the better score", "lower_is_better": True,
                "interval90": [float(np.quantile(d, .05)), float(np.quantile(d, .95))],
                "zone": zone_of(ZONE_REL), "zone_unit": "absolute (|bias|)" if k == "Bias" else "relative to the better score",
                "seed": SEED, "draws": N_DRAWS, **ch, "verdict": verdict_of(ch), "sensitivity": sens, "depends_on_zone": bool(depends),
                "windows_a_better": int((oa < ob).sum()), "test_a": ta, "test_b": tb, "test_agrees": bool((ta < tb) == (ma < mb))}
    return res

def check_bootstrap(res, sums, counts):
    assert len(res["pairs"]) == len(PAIRS) * len(MAIN_METRICS)
    for key, r in res["pairs"].items():
        assert abs(r["p_a"] + r["p_same"] + r["p_b"] - 1) < 1e-12, key
        assert r["verdict"] in ("A better", "practically the same", "B better") and r["zone"] >= 0, key
        assert r["seed"] == SEED and r["draws"] == N_DRAWS and set(r["sensitivity"]) == {f"{w:g}" for w in ZONE_WIDTHS}, key
        assert isinstance(r["depends_on_zone"], bool), key
        for s in r["sensitivity"].values():
            assert abs(s["p_a"] + s["p_same"] + s["p_b"] - 1) < 1e-12
    again = run_bootstrap(sums, counts)  # repeatable: same seed, same output
    assert again == res, "two bootstrap runs differ"
    return again == res

# -- per-series winners from the error file (design.md decision 9) --
def score_winners(bt, counts):
    err = load_errors()
    keep = bt[["cutoff", "store_nbr", "family"]].drop_duplicates().assign(cutoff=lambda d: d.cutoff.map(window_key))
    err = err.merge(keep, on=["cutoff", "store_nbr", "family"], how="inner")  # same young-store rule as every other score
    cv_w = {w for w, c in counts.items() if c["split"] == "cv"}
    err = err[err.cutoff.isin(cv_w)]
    tab = {m: err[err.model == ID_MAP[m]].groupby(["store_nbr", "family"])[["sales_sum", "abs_err_sum"]].sum() for m in WINNER_MODELS}
    sales = tab["Prophet"].sales_sum
    assert all(np.allclose(t.sales_sum, sales) for t in tab.values())
    wape = pd.DataFrame({m: t.abs_err_sum / sales.where(sales > 0) for m, t in tab.items()})
    has = sales > 0
    win = wape[has].idxmin(axis=1)
    total = float(sales.sum())
    out = {"n_series_scored": int(len(sales)), "n_series_no_sales": int((~has).sum()), "models": {}, "among": WINNER_MODELS,
           "note": "lowest 13-window cv WAPE per series among the three default models and the weekday mean; a finding, not used to pick models"}
    for m in WINNER_MODELS:
        sel = win == m
        out["models"][m] = {"series": int(sel.sum()), "sales_share": float(sales[has][sel].sum() / total)}
    return out

def check_winners(w):
    assert sum(r["series"] for r in w["models"].values()) + w["n_series_no_sales"] == w["n_series_scored"]
    assert abs(sum(r["sales_share"] for r in w["models"].values()) - 1) < 1e-9

# -- tuning verdict (spec: winning settings, gain in cv and test, tuned-against-default) --
def score_tuning(summary, comparisons):
    tun = load_tuning()
    out = {"selection": tun["selection"], "test_cutoff_excluded": tun["test_cutoff_excluded"], "models": {}}
    for fam, dflt, tuned in [("prophet", "Prophet", "Prophet tuned"), ("gbm", "Gradient boosting", "Gradient boosting tuned")]:
        d, t = summary[dflt]["WAPE"], summary[tuned]["WAPE"]
        cmp_ = comparisons["pairs"][f"{tuned} vs {dflt}|WAPE"]
        out["models"][tuned] = {
            "default_settings": tun[fam]["default"], "winning_settings": tun[fam]["winner"], "tuned_on": tun[fam]["tuned_on"],
            "tuning_file_mean_wape": {"default": tun[fam]["default_mean_wape"], "winner": tun[fam]["winner_mean_wape"]},
            "cv": {"default_mean": d["cv_mean"], "default_sd": d["cv_sd"], "tuned_mean": t["cv_mean"], "tuned_sd": t["cv_sd"], "gain": d["cv_mean"] - t["cv_mean"],
                   "label": "optimistic: the same 13 windows chose the settings"},
            "test": {"default": d["test"], "tuned": t["test"], "gain": d["test"] - t["test"], "label": "honest: the test window was not used for tuning"},
            "comparison_wape": {k: cmp_[k] for k in ("p_a", "p_same", "p_b", "verdict", "zone", "depends_on_zone")}}
    return out

def check_tuning(tv):
    assert set(tv["models"]) == {"Prophet tuned", "Gradient boosting tuned"}
    for m, r in tv["models"].items():
        assert all(np.isfinite(r["cv"][k]) for k in ("default_mean", "default_sd", "tuned_mean", "tuned_sd")), m
        assert np.isfinite(r["test"]["default"]) and np.isfinite(r["test"]["tuned"]), m
        assert "optimistic" in r["cv"]["label"] and r["winning_settings"], m

def heavy_tail_report(bd, summary):
    """Diagnostic: which windows/families drive the extreme Prophet scores."""
    lines = []
    for m in ["Prophet", "Prophet tuned"]:
        w = {k: v["models"][m]["WAPE"]["cv_mean"] for k, v in bd["window"].items() if v["split"] == "cv"}
        med = float(np.median(list(w.values())))
        bad = {k: v for k, v in w.items() if v > 2 * med}
        mean_ex = float(np.mean([v for k, v in w.items() if k not in bad]))
        lines.append((m, {k: round(v, 3) for k, v in w.items()}, f"median {med:.3f}; windows > 2x median: {list(bad)}; cv mean {np.mean(list(w.values())):.3f} -> {mean_ex:.3f} without them"))
        for k in bad:
            fam = sorted(((f, g["models"][m]["WAPE"]["windows"].get(k), g["sales_share_cv"]) for f, g in bd["family"].items()
                          if g["models"][m]["WAPE"]["windows"].get(k) is not None), key=lambda t: -(t[1] * t[2]))[:3]
            lines.append((f"  {m} {k} top families by wape*share", [(f, round(v, 2), round(s, 3)) for f, v, s in fam]))
    return lines

def run_scores(bt, counts):
    global LAST_COUNTS
    LAST_COUNTS = counts
    bt = add_scale(bt)
    acc = score_accuracy(bt)
    n = check_published(acc, counts)
    summary = summarize_all(acc, counts)
    check_thirteen_plus_one(summary)
    rng = score_ranges(bt, counts)
    check_ranges(rng, bt)
    fw = score_fresh_waste(bt, counts)
    check_fresh_waste(fw, counts)
    costs = score_costs(bt, counts)
    check_costs(costs, bt)
    print(f"2.1 published numbers reproduced ({n} comparisons within {TOL})")
    print("2.2 13 window values + test per model and metric: ok")
    print("2.3 Prophet test coverage matches metrics.json; 2.4 fresh_over/fresh_short match; 2.5 P50 at level 0.5 ok, off-target flags consistent")
    return {"accuracy": summary, "ranges": rng, "fresh_waste": fw, "costs": costs, "published_comparisons": n}

def run_group3(bt, counts, results):
    bd = score_breakdowns(bt, counts)
    check_breakdowns(bd, counts)
    print("3.1 breakdown sales shares sum to 1 (cv and test) for all 5 breakdowns; Christmas window marked:", CHRISTMAS_CUTOFF)
    sums = metric_sums(bt)
    comp = run_bootstrap(sums, counts)
    check_bootstrap(comp, sums, counts)
    print(f"3.2 {len(comp['pairs'])} pair x metric comparisons: chances sum to 1, test window excluded, two bootstrap runs identical")
    print(f"3.3 one verdict per pair and metric saved with its zone ({len(comp['pairs'])}), sensitivity over {len(ZONE_WIDTHS)} widths")
    win = score_winners(bt, counts)
    check_winners(win)
    print(f"3.4 winners: series counts + no-sales sum to {win['n_series_scored']}, sales shares sum to 1")
    tv = score_tuning(results["accuracy"], comp)
    check_tuning(tv)
    print("3.5 tuning verdict: default and tuned WAPE in cv and test shown; cv gain labelled optimistic")
    return {"breakdowns": bd, "comparisons": comp, "winners": win, "tuning": tv}

def print_table(res):
    rows = {m: {"WAPE cv": f"{s['WAPE']['cv_mean']:.4f} ± {s['WAPE']['cv_sd']:.4f}", "WAPE test": f"{s['WAPE']['test']:.4f}",
                "Bias cv": f"{s['Bias']['cv_mean']:+.4f} ± {s['Bias']['cv_sd']:.4f}", "Bias test": f"{s['Bias']['test']:+.4f}"}
            for m, s in res["accuracy"].items()}
    print(pd.DataFrame(rows).T.to_string())
    for s, r in res["costs"]["scenarios"].items():
        print(s, "alpha", r["alpha"], {m: (round(100 * v["off_target_points"]["cv"], 0) / 100, v["unreliable"]) for m, v in r["models"].items() if "unreliable" in v})

def print_group3(res):
    import hashlib
    print("\nVerdicts (main metric WAPE, then others), chances A better / same / B better, zone 2% (bias 0.5 pt):")
    for key, r in res["comparisons"]["pairs"].items():
        print(f"  {key:55s} {r['p_a']:.3f} {r['p_same']:.3f} {r['p_b']:.3f}  {r['verdict']:21s} depends_on_zone={r['depends_on_zone']}")
    print("\nWinners:", json.dumps(res["winners"], indent=1))
    print("\nTuning:", json.dumps({m: {k: v for k, v in r.items() if k in ("cv", "test", "comparison_wape", "winning_settings")} for m, r in res["tuning"]["models"].items()}, indent=1))
    print("\nHeavy tails:")
    for l in heavy_tail_report(res["breakdowns"], res["accuracy"]):
        print(" ", *l)
    print("\nresult hash:", hashlib.sha256(json.dumps({k: res[k] for k in ("breakdowns", "comparisons", "winners", "tuning")}, sort_keys=True).encode()).hexdigest()[:16])

# ---- 4. Report: evaluation13.json, evaluation13.md, three charts ----
JSON_PATH, MD_PATH = OUT / "evaluation13.json", OUT / "evaluation13.md"
CHARTS = {"year": OUT / "eval13-year.png", "models": OUT / "eval13-models.png", "ranges": OUT / "eval13-ranges.png"}
SECTIONS = ["models", "windows", "cv", "test", "ranges", "business", "breakdowns", "comparisons", "winners", "tuning", "checks"]
DEFAULTS = ["Last week", "Weekday mean", "ETS", "Prophet", "Gradient boosting", "TFT"]
TUNED = ["Prophet tuned", "Gradient boosting tuned"]
CHANCE_KEYS = {"p_a", "p_same", "p_b"}
EXTREME_FACTOR = 2              # a Prophet window is "extreme" when its WAPE is above 2x the median of the 13

def clean(x, key=None):
    """Plain JSON values: numpy to python, NaN to None, round to 6 digits, no negative zero, chances clipped to [0, 1]."""
    if isinstance(x, dict):
        return {str(k): clean(v, k) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, (np.integer, int)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        v = float(x)
        if not np.isfinite(v):
            return None
        if key in CHANCE_KEYS:
            v = min(1.0, max(0.0, v))
        v = round(v, 6)
        return 0.0 if v == 0 else v
    return x

def build_json(results, counts):
    acc = results["accuracy"]
    models = {m: {"column": col, "kind": "tuned" if m in TUNED else ("baseline" if m in ("Last week", "Weekday mean") else "default"),
                  "has_range": m in RANGE_MODELS} for m, col in MODELS.items()}
    cv = {m: {k: {f: s[f] for f in ("cv_mean", "cv_sd", "cv_mean_no_christmas", "cv_sd_no_christmas", "windows")} for k, s in ks.items()} for m, ks in acc.items()}
    test = {m: {k: s["test"] for k, s in ks.items()} for m, ks in acc.items()}
    checks = {"published_comparisons_within_0.0005": results["published_comparisons"], "inputs": {"cutoffs": 14, "rows_total": N_ROWS_TOTAL, "cv_windows": N_CV, "test_windows": 1},
              "test_window_rows": N_ROWS_TEST, "bootstrap_repeatable": True, "chances_sum_to_1": True, "breakdown_sales_shares_sum_to_1": True,
              "winners_sum_to_series_scored": True, "all_asserts_passed_before_write": True}
    js = {"models": models, "windows": {**counts, "_christmas_cutoff": CHRISTMAS_CUTOFF}, "cv": cv, "test": test, "ranges": results["ranges"],
          "business": {"fresh_waste": results["fresh_waste"], "costs": results["costs"]}, "breakdowns": results["breakdowns"],
          "comparisons": results["comparisons"], "winners": results["winners"], "tuning": results["tuning"], "checks": checks}
    return clean(js)

def write_json(js):
    JSON_PATH.write_text(json.dumps(js, indent=1))
    back = json.loads(JSON_PATH.read_text())
    assert all(s in back for s in SECTIONS), [s for s in SECTIONS if s not in back]
    assert back == js and not re.search(r"-0\.0+(?![0-9])", JSON_PATH.read_text()), "reload differs or negative zero present"
    for r in back["comparisons"]["pairs"].values():
        assert all(0 <= r[k] <= 1 for k in CHANCE_KEYS)
    return back

# -- numbers for the limits section, computed from the data --
def extreme_windows(js, model):
    w = js["cv"][model]["WAPE"]["windows"]
    med = float(np.median(list(w.values())))
    bad = {k: v for k, v in w.items() if v > EXTREME_FACTOR * med}
    rest = [v for k, v in w.items() if k not in bad]
    fam = {}
    for k in bad:
        share = lambda f: (js["breakdowns"]["family"][f]["models"][model]["WAPE"]["windows"].get(k) or 0) * js["breakdowns"]["family"][f]["sales_share_cv"]
        fam[k] = max(js["breakdowns"]["family"], key=share)  # largest error contribution: family WAPE in the window x its share of sales
    return {"median": med, "mean_all": float(np.mean(list(w.values()))), "mean_without": float(np.mean(rest)), "windows": bad, "top_family": fam}

# -- readable formats --
pc = lambda v, d=1: f"{v * 100:.{d}f}%"
def spc(v, d=1):
    t = f"{v * 100:+.{d}f}%"
    return t.replace("-0.0%", "0.0%").replace("+0.0%", "0.0%")
def cell(s, f=pc, mean="cv_mean", sd="cv_sd", test="test", fsd=None):
    return f"{f(s[mean])} ± {(fsd or f)(s[sd])} [{f(s[test])}]"
def eur(v):
    return f"{v:,.0f}"

def pair_text(r, metric):
    mark = "*" if r["depends_on_zone"] else ""
    who = {"A better": r["a"], "B better": r["b"], "practically the same": "same"}[r["verdict"]]
    return f"{who}{mark}"

def write_md(js):
    L = []
    add = L.append
    cvk = lambda m, k: js["cv"][m][k]
    row = lambda m, k: {**cvk(m, k), "test": js["test"][m][k]}
    add("# Evaluation of the 13-window backtest\n")
    add("Plain-language report, written by `evaluate13.py` from `evaluation13.json`. Numbers are the mean ± the spread (sample SD) over the "
        "13 cross-validation windows (28 days each, 20 Jul 2016 to 21 Jun 2017). The last window (19 Jul 2017) is the test, shown in [brackets]. "
        "The test is never mixed into a mean or a verdict.\n")
    add("## 1. Main table (default settings)\n")
    add("WAPE = units missed per 100 sold (lower is better). Bias = forecast minus sales, as a share of sales (0 is best). "
        "MAE = units missed per row. RMSLE = relative miss. The last column drops the Christmas window (7 Dec 2016 to 3 Jan 2017).\n")
    add("| Model | WAPE cv ± SD [test] | Bias cv ± SD [test] | MAE cv ± SD [test] | RMSLE cv ± SD [test] | WAPE cv without Christmas |")
    add("|---|---|---|---|---|---|")
    for m in DEFAULTS:
        w, b, a, r = row(m, "WAPE"), row(m, "Bias"), row(m, "MAE"), row(m, "RMSLE")
        add(f"| {m} | {cell(w)} | {cell(b, spc, fsd=pc)} | {cell(a, lambda v: f'{v:.2f}')} | {cell(r, lambda v: f'{v:.3f}')} | "
            f"{pc(w['cv_mean_no_christmas'])} ± {pc(w['cv_sd_no_christmas'])} |")
    add("")
    add("## 2. Range quality (P10 to P90, target 80% of days with sales inside)\n")
    add("| Model | Coverage cv ± SD [test] | Width (units) cv ± SD [test] | Interval score cv ± SD [test] |")
    add("|---|---|---|---|")
    for m in FOUR:
        r = js["ranges"][m]
        add(f"| {m} | {cell(r['coverage_sold'])} | {cell(r['width'], lambda v: f'{v:.1f}')} | {cell(r['interval_score'], lambda v: f'{v:.1f}')} |")
    add("\nA range is honest when its coverage sits near 80%. Lower width and interval score are better, but only at similar coverage.\n")
    add("## 3. Fresh families: waste and shortage\n")
    add("Waste = units forecast above sales, shortage = units forecast below sales, both as a share of fresh sales (cv mean ± SD [test]).\n")
    add("| Model | Waste | Shortage |")
    add("|---|---|---|")
    for m in DEFAULTS + TUNED:
        fw = js["business"]["fresh_waste"][m]
        add(f"| {m} | {cell(fw['fresh_over'])} | {cell(fw['fresh_short'])} |")
    add("")
    add("## 4. Order cost on fresh families\n")
    add(f"Prices are assumptions (the data has none). The stock level is an approximation: a normal shape on the log scale through the saved P10/P50/P90, "
        f"the same rule for every model. Cost is euros per 28-day window, summed over fresh series: shortage price × units short + leftover price × units left. "
        f"\"Middle\" = ordering the P50 forecast. \"At level\" = ordering at the cost-optimal stock level. \"Achieved\" = share of days with sales at or below the order, "
        f"next to the target. **OFF TARGET** = more than {int(OFF_TARGET * 100)} points from the target, so that cost row is unreliable.\n")
    for s, res in js["business"]["costs"]["scenarios"].items():
        add(f"### {s} (shortage {res['cu']:.2f}, leftover {res['co']:.2f}, target level {pc(res['alpha'], 0)})\n")
        add("| Model | Cost, middle (cv ± SD [test]) | Cost, at level (cv ± SD [test]) | Achieved vs target (cv) | Flag |")
        add("|---|---|---|---|---|")
        for m in DEFAULTS + TUNED:
            r = res["models"][m]
            mid = cell(r["middle"], eur)
            if "at_level" in r:
                flag = "**OFF TARGET**" if r["unreliable"] else "ok"
                add(f"| {m} | {mid} | {cell(r['at_level'], eur)} | {pc(r['achieved']['cv_mean'])} vs {pc(r['target'], 0)} | {flag} |")
            else:
                add(f"| {m} | {mid} | n/a (no range) | n/a | n/a |")
        add("")
    add("## 5. Verdicts (paired resampling of windows, then series)\n")
    cm = js["comparisons"]
    add(f"{cm['draws']:,} draws, seed {cm['seed']}, the 13 cv windows only. Zone of \"practically the same\": "
        f"{pc(cm['zone']['relative'], 0)} of the better score (bias: {cm['zone']['bias_points'] * 100:.1f} points). "
        "Each cell names the more likely winner, or \"same\". A star (*) means the verdict flips between zone widths of 1% and 5% (depends on the zone). "
        "Bias is compared as its size, ignoring sign.\n")
    add("| A vs B | WAPE: chances A / same / B | WAPE verdict | Bias | MAE | RMSLE |")
    add("|---|---|---|---|---|---|")
    for a, b in PAIRS:
        w = cm["pairs"][f"{a} vs {b}|WAPE"]
        add(f"| {a} vs {b} | {w['p_a']:.2f} / {w['p_same']:.2f} / {w['p_b']:.2f} | {pair_text(w, 'WAPE')} | "
            + " | ".join(pair_text(cm["pairs"][f"{a} vs {b}|{k}"], k) for k in ("Bias", "MAE", "RMSLE")) + " |")
    add("")
    win = js["winners"]
    add("### Winner per series\n")
    add(f"Lowest 13-window WAPE per series among ETS, Prophet, gradient boosting, the TFT and the weekday mean. {win['n_series_scored']} series scored, "
        f"{win['n_series_no_sales']} had no sales in the year. A finding, not used to pick models.\n")
    add("| Model | Series won | Share of sales |")
    add("|---|---|---|")
    for m, r in win["models"].items():
        add(f"| {m} | {r['series']} | {pc(r['sales_share'])} |")
    add("")
    add("## 6. Tuning\n")
    add("Settings were chosen on the same 13 cv windows, so the cv gain is optimistic. The test window was not used, so the test gain is the honest one.\n")
    add("| Model | Winning settings | WAPE cv default → tuned | cv gain (optimistic) | WAPE test default → tuned | test gain (honest) |")
    add("|---|---|---|---|---|---|")
    for m, r in js["tuning"]["models"].items():
        c, t = r["cv"], r["test"]
        sett = ", ".join(f"{k} {v}" for k, v in r["winning_settings"].items())
        add(f"| {m} | {sett} | {pc(c['default_mean'])} ± {pc(c['default_sd'])} → {pc(c['tuned_mean'])} ± {pc(c['tuned_sd'])} | {spc(c['gain'])} | "
            f"{pc(t['default'])} → {pc(t['tuned'])} | {spc(t['gain'])} |")
    add("")
    for m, r in js["tuning"]["models"].items():
        add(f"- {m} vs default on WAPE: chances tuned better / same / default better = {r['comparison_wape']['p_a']:.2f} / {r['comparison_wape']['p_same']:.2f} / "
            f"{r['comparison_wape']['p_b']:.2f}.")
    add("\nTuned rows over the same windows (WAPE cv ± SD [test]):\n")
    add("| Model | WAPE | Bias |")
    add("|---|---|---|")
    for m in TUNED:
        add(f"| {m} | {cell(row(m, 'WAPE'))} | {cell(row(m, 'Bias'), spc, fsd=pc)} |")
    add("")
    add("## 7. Limits\n")
    for m in ("Prophet", "Prophet tuned"):
        e = extreme_windows(js, m)
        ws = " and ".join(f"{w} (WAPE {v:.2f})" for w, v in e["windows"].items())
        fams = sorted(set(e["top_family"].values()))
        add(f"- **{m} has extreme windows.** {ws}: each is more than {EXTREME_FACTOR}× the median window. "
            f"The family with the largest error contribution is {' and '.join(fams)} in each of them. "
            f"Mean WAPE over the 13 windows is {pc(e['mean_all'])}; without these windows it is {pc(e['mean_without'])}; the median is {pc(e['median'])}. "
            f"The mean and the SD of {m} are driven by these windows, so read its median next to the mean.")
    p = js["tuning"]["models"]["Prophet tuned"]
    g = js["tuning"]["models"]["Gradient boosting tuned"]
    add(f"- **Tuning's cv gain is optimistic.** The same windows chose the settings. Prophet: cv gain {spc(p['cv']['gain'])}, test gain {spc(p['test']['gain'])}"
        f"{' (the gain does not carry to the test)' if p['test']['gain'] <= 0 else ''}. Gradient boosting: cv gain {spc(g['cv']['gain'])}, test gain {spc(g['test']['gain'])}"
        f"{' (the gain does not carry to the test)' if g['test']['gain'] <= 0 else ''}.")
    off = {}
    for s, res in js["business"]["costs"]["scenarios"].items():
        for m, r in res["models"].items():
            if r.get("unreliable"):
                off.setdefault(m, []).append(s)
    if off:
        txt = "; ".join(f"{m}: {', '.join(v)}" for m, v in off.items())
        add(f"- **Cost rows are partly unreliable.** The stock level is approximated from P10/P50/P90 and is off target (by more than {int(OFF_TARGET * 100)} points) for: {txt}. "
            f"Those rows are flagged OFF TARGET in section 4 and should not be quoted as exact euros. Prices are assumptions in any case.")
    add("- **One test window is one sample.** It was already studied with default settings. Verdicts come from cross-validation; the test is a check.")
    add("- **Windows are not independent.** A bad month carries into the next, so the resampling is somewhat too sure of itself. Look at the per-window chart for streaks.")
    add("- **Zone of 2% is a judgement,** fixed before the numbers were computed; stars in section 5 show where it matters.")
    add("- **Young stores** (fewer than 56 days of sales before the cutoff) are left out alike for every model, so the series count is 1,749 in 12 windows and 1,782 in the last two.")
    MD_PATH.write_text("\n".join(L) + "\n")
    return "\n".join(L)

def check_md(md, js):
    """Three spot checks: numbers read back out of the md agree with the JSON; and no negative zero in the text."""
    def num(line_start, col, scale=1.0):
        line = next(l for l in md.splitlines() if l.startswith(line_start))
        txt = line.split("|")[col].strip()
        return float(re.match(r"[+-]?\d+(?:\.\d+)?", txt).group(0)) / scale
    t1 = num("| Prophet |", 2, 100)                                  # Prophet WAPE cv mean (section 1)
    assert abs(t1 - js["cv"]["Prophet"]["WAPE"]["cv_mean"]) < 6e-4, t1
    t2 = float(re.search(r"\[([\d.]+)%\]", next(l for l in md.splitlines() if l.startswith("| Gradient boosting |")).split("|")[2]).group(1)) / 100
    assert abs(t2 - js["test"]["Gradient boosting"]["WAPE"]) < 6e-4, t2   # GBM WAPE test
    t3 = float(re.match(r"[\d.]+", next(l for l in md.splitlines() if l.startswith("| ETS |") and "% ±" in l and "[" in l).split("|")[2].strip()).group(0)) / 100
    assert abs(t3 - js["cv"]["ETS"]["WAPE"]["cv_mean"]) < 6e-4, t3
    cov = next(l for l in md.splitlines() if l.startswith("| Prophet |") and l.count("|") == 5)
    assert abs(float(re.match(r"[\d.]+", cov.split("|")[2].strip()).group(0)) / 100 - js["ranges"]["Prophet"]["coverage_sold"]["cv_mean"]) < 6e-4
    assert not re.search(r"-0\.0+(?![0-9])", md), "negative zero in md"
    return t1, t2, t3

# -- charts, in the style of chart.py (same colours, font, white background, bold left title) --
INK, MUTED, BLUE, ORANGE, GREEN, GREY = "#191919", "#666666", "#257de0", "#f47230", "#1a7f37", "#aaaaaa"
STYLE = {"Last week": (GREY, "-"), "Weekday mean": (MUTED, "-"), "ETS": (GREEN, "-"), "Prophet": (BLUE, "-"), "Gradient boosting": (ORANGE, "-"), "TFT": ("#7b5cd6", "-"),
         "Prophet tuned": (BLUE, "--"), "Gradient boosting tuned": (ORANGE, "--")}

def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
    return plt

def title(fig, head, sub):
    fig.text(0.05, 0.94, head, fontsize=24, fontweight="bold", color=INK)
    fig.text(0.05, 0.925, sub, fontsize=13, color=MUTED, va="top")

def draw_year(js, ymax=0.6):
    plt = _plt()
    cvw = sorted(js["cv"]["Prophet"]["WAPE"]["windows"])
    test_w = next(w for w, c in js["windows"].items() if w != "_christmas_cutoff" and c["split"] == "test")
    fig, ax = plt.subplots(figsize=(12.5, 7.4), dpi=150)
    fig.subplots_adjust(left=0.07, right=0.80, top=0.84, bottom=0.27)
    ax.axvspan(len(cvw) - 0.5, len(cvw) + 0.5, color="#eeeeee", zorder=0)
    ax.text(len(cvw), ymax * 0.985, "test", ha="center", va="top", fontsize=12, color=MUTED, style="italic")
    xm = cvw.index(CHRISTMAS_CUTOFF)
    ax.axvline(xm, color="#d9d9d9", lw=1, zorder=0)
    ax.text(xm + 0.08, 0.005, "Christmas", ha="left", va="bottom", fontsize=11, color=MUTED, style="italic", rotation=90)
    npts, offscale = {}, []
    for k, m in enumerate(MODELS):
        col, ls = STYLE[m]
        dx = (k - (len(MODELS) - 1) / 2) * 0.09  # small horizontal offsets keep the test diamonds apart
        ys = [js["cv"][m]["WAPE"]["windows"][w] for w in cvw]
        npts[m] = len(ys)
        ax.plot(range(len(ys)), np.minimum(ys, ymax), ls, color=col, lw=2.2 if m in FOUR else 1.6, marker="o", ms=4.5, label=m, zorder=3)
        t = js["test"][m]["WAPE"]
        ax.plot([len(cvw) + dx], [min(t, ymax)], "D", color=col, ms=6, zorder=4)
        for i, v in enumerate(ys + [t]):
            if v > ymax:  # off the scale: a triangle at the top edge, value next to it
                ax.plot([i + (dx if i == len(cvw) else 0)], [ymax], "^", color=col, ms=9, zorder=5, clip_on=False)
                offscale.append(f"{m}, {(cvw + [test_w])[i]}: {v:.0%}")
    ax.text(1.02, 1.0, "Off the scale (triangles):\n" + "\n".join(offscale), transform=ax.transAxes, ha="left", va="top", fontsize=9.5, color=INK,
            linespacing=1.35, bbox=dict(fc="white", ec="#d0d0d0", pad=6), zorder=6)
    ax.set_xticks(range(len(cvw) + 1))
    ax.set_xticklabels([w[2:] for w in cvw] + [test_w[2:]], rotation=45, ha="right", fontsize=10.5, color=MUTED)
    ax.set_ylim(0, ymax); ax.set_xlim(-0.6, len(cvw) + 0.6)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_ylabel("WAPE (units missed per 100 sold)", color=MUTED, fontsize=12)
    ax.tick_params(colors=MUTED)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#eeeeee")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.24), frameon=False, fontsize=11)
    title(fig, "A year of forecasts, period by period", f"WAPE of each 28-day period (cutoff date on the axis). Shaded: the test period. Triangles: values above {ymax:.0%}, written in the box.")
    picwords.save(fig, CHARTS["year"], facecolor="white"); plt.close(fig)
    return npts

def draw_models(js, xmax=0.7):
    plt = _plt()
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.6), dpi=150, sharey=True)
    fig.subplots_adjust(left=0.2, right=0.97, top=0.8, bottom=0.12, wspace=0.08)
    order = DEFAULTS + TUNED
    for ax, kind in zip(axes, ("mean", "median")):
        for i, m in enumerate(order):
            col = STYLE[m][0]
            w = list(js["cv"][m]["WAPE"]["windows"].values())
            c = js["cv"][m]["WAPE"]["cv_mean"] if kind == "mean" else float(np.median(w))
            sd = js["cv"][m]["WAPE"]["cv_sd"] if kind == "mean" else None
            ax.barh(i, min(c, xmax), color=col, alpha=0.9 if m not in TUNED else 0.55, height=0.62, hatch="//" if m in TUNED else None, edgecolor="white")
            if sd is not None:
                ax.plot([max(c - sd, 0), min(c + sd, xmax)], [i, i], color=INK, lw=1.6)
            t = js["test"][m]["WAPE"]
            ax.plot([min(t, xmax)], [i], "D", color=INK, ms=7, zorder=5)
            label = f"{c:.1%}" + (f" ± {sd:.1%}" if sd is not None else "")
            far = c + (sd or 0) > xmax - 0.12  # bar or SD line runs off the scale: label sits above the bar, at the left
            ax.text(0.01 if far else c + (sd or 0) + 0.012, i - 0.46 if far else i - 0.36, label, va="center", fontsize=10.5, color=INK, ha="left", fontweight="bold")
        ax.set_xlim(0, xmax); ax.set_ylim(len(order) - 0.4, -0.7)
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
        ax.tick_params(colors=MUTED)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
        ax.set_title("Mean ± SD over 13 windows (bars cut at 70%)" if kind == "mean" else "Median over 13 windows", fontsize=13, color=INK, loc="left", fontweight="bold")
    axes[0].set_yticks(range(len(order))); axes[0].set_yticklabels(order, fontsize=12, color=INK)
    axes[0].plot([], [], "D", color=INK, label="test window"); axes[0].legend(loc="lower right", frameon=False, fontsize=11)
    title(fig, "Model overview: WAPE", "Bars: cross-validation. Diamond: test. Hatched: tuned on these windows (cv is optimistic).\nProphet's mean is pulled up by a few extreme windows; its median is not.")
    picwords.save(fig, CHARTS["models"], facecolor="white"); plt.close(fig)

def draw_ranges(js):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(10.8, 6.6), dpi=150)
    fig.subplots_adjust(left=0.2, right=0.95, top=0.8, bottom=0.12)
    for i, m in enumerate(FOUR):
        c = js["ranges"][m]["coverage_sold"]
        col = STYLE[m][0]
        ax.barh(i, c["cv_mean"], color=col, height=0.55, alpha=0.9)
        ax.plot([c["cv_mean"] - c["cv_sd"], c["cv_mean"] + c["cv_sd"]], [i, i], color=INK, lw=1.8)
        ax.plot([c["test"]], [i], "D", color=INK, ms=8, zorder=5)
        ax.text(0.015, i - 0.38, f"cv {c['cv_mean']:.1%} ± {c['cv_sd']:.1%}   test {c['test']:.1%}", fontsize=11, color=INK, va="center", fontweight="bold")
    ax.axvline(0.8, color=INK, lw=1.6, ls="--")
    ax.text(0.8, -0.72, "target 80%", ha="center", va="bottom", fontsize=12, color=INK, bbox=dict(fc="white", ec="none", pad=2))
    ax.set_yticks(range(len(FOUR))); ax.set_yticklabels(FOUR, fontsize=13, color=INK)
    ax.set_xlim(0, 1); ax.set_ylim(len(FOUR) - 0.5, -0.85)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.tick_params(colors=MUTED)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
    ax.plot([], [], "D", color=INK, label="test window"); ax.legend(loc="lower right", frameon=False, fontsize=11)
    title(fig, "Do the P10 to P90 ranges hold 80%?", "Share of days with sales inside the range. Bar: mean over 13 windows, line: ± SD, diamond: test.")
    picwords.save(fig, CHARTS["ranges"], facecolor="white"); plt.close(fig)

def draw_charts(js):
    npts = draw_year(js)
    draw_models(js); draw_ranges(js)
    assert all(p.exists() and p.stat().st_size > 10_000 for p in CHARTS.values())
    assert set(npts) == set(MODELS) and all(n == N_CV for n in npts.values()), npts
    return npts

def run_report(results, counts):
    js = write_json(build_json(results, counts))
    print(f"4.1 {JSON_PATH.name} written, reloaded, holds all {len(SECTIONS)} sections; no negative zero, chances within [0, 1]")
    md = write_md(js)
    t = check_md(md, json.loads(JSON_PATH.read_text()))
    print(f"4.2 {MD_PATH.name} written from the JSON; spot checks agree (Prophet WAPE cv {t[0]:.4f}, gradient boosting WAPE test {t[1]:.4f}, ETS WAPE cv {t[2]:.4f})")
    npts = draw_charts(js)
    print(f"4.3 charts written: {', '.join(p.name for p in CHARTS.values())}; year chart has {N_CV} cv points for each of {len(npts)} models plus the shaded test window")
    return js

def main():
    check_constants()
    bt, counts = load_inputs()
    check_inputs(load_forecasts(), bt, counts)
    print(f"inputs ok: {load_forecasts().cutoff.nunique()} cutoffs, {len(load_forecasts()):,} rows, "
          f"{sum(c['split'] == 'cv' for c in counts.values())} cv + {sum(c['split'] == 'test' for c in counts.values())} test; "
          f"{len(bt):,} rows after the young-store rule; constants match design.md 5 and 6")
    print(pd.DataFrame(counts).T.to_string())
    load_errors(); load_tuning()  # later groups read these
    results = run_scores(bt, counts)
    print_table(results)
    results.update(run_group3(bt, counts, results))
    print_group3(results)
    run_report(results, counts)
    return bt, counts, results

if __name__ == "__main__":
    main()
