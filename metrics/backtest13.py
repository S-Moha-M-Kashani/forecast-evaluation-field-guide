"""Rolling backtest: 13 cross-validation windows and 1 test window of 28 days, three models, one sliding history.
From the project root:
    uv run python metrics/backtest13.py              # all 14 windows, default settings
    uv run python metrics/backtest13.py --test-only  # only the test window (cutoff 2017-07-19)
Runs the model cells of the two notebooks. Each window is fitted only on the 779 days before its cutoff.
Every finished window of every model is cached in outputs/backtest13/, so a stopped run continues where it ended.
tune.py imports the functions below (prophet_window, gbm_window, ets_window, run_window, daily_scores)."""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import cloudpickle
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

cloudpickle.register_pickle_by_value(sys.modules[__name__])  # worker processes get the functions, not an import path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)  # the notebook cells read data/ and outputs/ relative to the project root
CACHE = ROOT / "outputs" / "backtest13"
KEYS = ["cutoff", "date", "store_nbr", "family"]
H = 28
HISTORY_DAYS = 779  # 2015-06-01 to 2017-07-18: the history of the published test window
LAST = pd.Timestamp("2017-08-15")  # last day of the data
CUTOFFS = [LAST - pd.Timedelta(days=H * k - 1) for k in range(14, 0, -1)]  # window k = 14 ... 1
CV_CUTOFFS, TEST_CUTOFF = CUTOFFS[:-1], CUTOFFS[-1]
PUBLISHED = CUTOFFS[-4:]  # the four windows of the published study
FIRST_START = CUTOFFS[0] - pd.Timedelta(days=HISTORY_DAYS)  # 2014-06-02: earliest day any window uses
MIN_ETS_DAYS = 56  # fewer days than this and a series is not fitted (the study's young-store rule)
QUAKE = ("2016-04-16", "2016-04-24")

# ---- Windows and history: the 14 cutoffs, the 779-day rule ----
def history_start(cutoff):
    """First day a model may see for this cutoff (the history is the 779 days before it)."""
    return cutoff - pd.Timedelta(days=HISTORY_DAYS)

def window_days(cutoff):
    return pd.date_range(cutoff, periods=H)

assert len(CUTOFFS) == 14 and CUTOFFS[0] == pd.Timestamp("2016-07-20") and CUTOFFS[-1] == pd.Timestamp("2017-07-19")
assert [c.date().isoformat() for c in PUBLISHED] == ["2017-04-26", "2017-05-24", "2017-06-21", "2017-07-19"]
assert all((b - a).days == H for a, b in zip(CUTOFFS, CUTOFFS[1:])) and len(CV_CUTOFFS) == 13
_cv_days = np.concatenate([window_days(c).values for c in CV_CUTOFFS])
assert len(set(_cv_days)) == 364 and _cv_days.min() == np.datetime64("2016-07-20") and _cv_days.max() == np.datetime64("2017-07-18")
assert window_days(TEST_CUTOFF)[0] == pd.Timestamp("2017-07-19") and window_days(TEST_CUTOFF)[-1] == LAST
assert not set(window_days(TEST_CUTOFF).values) & set(_cv_days)
assert history_start(TEST_CUTOFF) == pd.Timestamp("2015-06-01")  # test history 2015-06-01 .. 2017-07-18
assert history_start(CUTOFFS[1]) - history_start(CUTOFFS[0]) == pd.Timedelta(days=H)  # the start slides 28 days per window

# ---- Notebook cells, with the start dates moved back so that the first window has its 779 days ----
def run(notebook, cells, replace):
    """Run cells of a notebook; replace = {old literal: new literal}, each must be found in the cells."""
    source = json.loads((ROOT / notebook).read_text())["cells"]
    code = "\n".join("".join(source[i]["source"]) for i in cells)
    for old, new in replace.items():
        assert old in code, f"start date {old} not found in {notebook}"
        code = code.replace(old, new)
    space = {"__name__": "__main__", "display": print}
    exec(code, space)
    return space

_ENV = {}
PROPHET_NB = "case_study.ipynb"
GBM_NB = "extras/gradient_boosting.ipynb"

def prophet_env():
    if "prophet" not in _ENV:
        start = str(FIRST_START.date())
        env = run(PROPHET_NB, (2, 17, 19), {'"2015-06-01"': f'"{start}"'})
        assert env["calendar"][0] == FIRST_START  # the table reaches back to the first window's history
        _ENV["prophet"] = env
    return _ENV["prophet"]

def gbm_env():
    if "gbm" not in _ENV:
        start = str(FIRST_START.date())
        # lags and rolling means need 118 days before the first history day: the table starts 2014-01-01
        env = run(GBM_NB, (2, 4, 6), {'"2015-01-01"': '"2014-01-01"', '"2015-06-01"': f'"{start}"'})
        assert env["calendar"][0] == pd.Timestamp("2014-01-01") and env["df"].date.min() == FIRST_START
        # A rolling mean carries rounding noise (about 1e-15) that depends on where its table starts, and a
        # boosted tree amplifies it (the test window moved by 0.0013 WAPE). So the rows from 2015-06-01 on come
        # from the notebook as it is, bit for bit; only the earlier rows come from the longer table.
        pub = run(GBM_NB, (2, 4, 6), {})
        early = env["df"][env["df"].date < pub["df"].date.min()]
        assert list(early.columns) == list(pub["df"].columns) and early.dtypes.equals(pub["df"].dtypes)
        df = pd.concat([early, pub["df"]], ignore_index=True)
        assert all(df[c].dtype == "category" for c in df.columns if c.endswith("_cat")), "categories differ between the two parts"
        env["df"] = df
        _ENV["gbm"] = env
    return _ENV["gbm"]

def series_columns():
    cols = gbm_env()["sales"].columns
    assert list(cols) == list(prophet_env()["sales"].columns)  # both tables list the 1,782 series alike
    return cols

# ---- Prophet: one model per series ----
def _fit_prophet(y, promo_s, calendar, month_start, hist, future_dates, holiday_table, settings, fit_kwargs=None):
    """One series, as fit_prophet of the notebook; settings go to Prophet (empty = the notebook's model)."""
    import logging
    from prophet import Prophet
    if y[hist][-56:].sum() == 0:
        return np.zeros((len(future_dates), 3))
    logging.getLogger("cmdstanpy").disabled = True
    np.random.seed(0)  # the same uncertainty samples on every run
    frame = pd.DataFrame({"ds": calendar, "y": np.log1p(y), "onpromotion": np.log1p(promo_s), "month_start": month_start})
    m = Prophet(holidays=holiday_table, interval_width=0.8, uncertainty_samples=300, **settings)
    m.add_regressor("onpromotion")
    m.add_regressor("month_start")
    m.fit(frame[hist], **(fit_kwargs or {}))  # fit_kwargs=None: the notebook's fit (tuning passes an iteration cap)
    return np.expm1(m.predict(frame[frame.ds.isin(future_dates)])[["yhat_lower", "yhat", "yhat_upper"]].to_numpy()).clip(0)

def _long(cutoff, cols, out):
    """days × series × 3 array to the long table (date outer, series inner)."""
    out = np.sort(np.clip(out, 0, None), axis=2)  # P10 <= P50 <= P90, never below 0
    days = window_days(cutoff)
    return pd.DataFrame({
        "cutoff": cutoff, "date": np.repeat(days.values, len(cols)),
        "store_nbr": np.tile(cols.get_level_values(0), H), "family": np.tile(cols.get_level_values(1), H),
        "p10": out[..., 0].ravel(), "p50": out[..., 1].ravel(), "p90": out[..., 2].ravel()})

def prophet_window(cutoff, settings=None, series=None):
    """P10/P50/P90 of Prophet for the 28 days from cutoff. series = list of (store, family) to fit only those (tuning)."""
    env, settings = prophet_env(), settings or {}
    calendar, sales, promo = env["calendar"], env["sales"], env["promo"]
    cols = sales.columns if series is None else pd.MultiIndex.from_tuples(series, names=sales.columns.names)
    future = window_days(cutoff)
    in_history = (calendar >= history_start(cutoff)) & (calendar < cutoff) & ~env["quake"]
    results = Parallel(n_jobs=-1)(
        delayed(_fit_prophet)(sales[c].to_numpy(), promo[c].to_numpy(), calendar, env["month_start"],
                              in_history & env["store_open"][c[0]].to_numpy(), future, env["holiday_tables"][c[0]], settings)
        for c in cols)
    return _long(cutoff, cols, np.stack(results, axis=1))

# ---- Gradient boosting: one model for all series, three quantile fits ----
def fit_gbm(history, window, quantile, settings=None):
    """fit_median of the notebook with another quantile (as costs.py does); settings override the notebook's."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    env = gbm_env()
    params = dict(max_iter=300, learning_rate=0.1, max_leaf_nodes=63, min_samples_leaf=50) | (settings or {})
    model = HistGradientBoostingRegressor(loss="quantile", quantile=quantile, categorical_features="from_dtype", random_state=0, **params)
    model.fit(history[env["FEATURES"]], np.log1p(history.sales))
    return np.expm1(model.predict(window[env["FEATURES"]])).clip(0)

def gbm_rows(cutoff):
    """The history rows (779 days before the cutoff, open stores) and the 28 window rows, in the table's own order."""
    df = gbm_env()["df"]
    history = df[(df.date >= history_start(cutoff)) & (df.date < cutoff) & df.usable]
    window = df[df.date.between(cutoff, cutoff + pd.Timedelta(days=H - 1))]
    assert history.date.max() < cutoff and len(window) == 49_896
    return history, window

def gbm_window(cutoff, settings=None, quantiles=(0.1, 0.5, 0.9)):
    history, window = gbm_rows(cutoff)
    out = np.stack([fit_gbm(history, window, q, settings) for q in quantiles], axis=1)  # rows × 3, date outer, series inner
    cols = series_columns()
    assert (window.store_nbr.to_numpy() == np.tile(cols.get_level_values(0), H)).all()
    return _long(cutoff, cols, out.reshape(H, len(cols), 3))

# ---- Exponential smoothing: AutoETS per series, season 7, log scale ----
def ets_table(cutoff):
    """Daily sales without gaps: closed days are 0 (the table fills them), the earthquake days take the value of one week before."""
    sales = gbm_env()["sales"]
    mat = sales.loc[history_start(cutoff): cutoff - pd.Timedelta(days=1)].copy()
    for day in pd.date_range(*QUAKE):
        if day in mat.index:
            mat.loc[day] = mat.loc[day - pd.Timedelta(days=7)].to_numpy()  # in date order, so the last two days chain back
    return mat

def ets_window(cutoff, settings=None):
    from statsforecast import StatsForecast
    from statsforecast.models import AutoETS
    mat = ets_table(cutoff)
    cols = mat.columns
    values = mat.to_numpy()
    out = np.zeros((H, len(cols), 3))
    parts = []
    for j, c in enumerate(cols):
        y = values[:, j]
        if y[-56:].sum() == 0:
            continue  # no sales in the last 56 days: forecast 0, as for Prophet
        first = np.argmax(y > 0)  # a store's days before its first sale are not history
        if len(y) - first < MIN_ETS_DAYS:  # too young to fit (the study leaves these out of scoring): flat at its mean
            out[:, j, :] = y[first:].mean()
            continue
        parts.append(pd.DataFrame({"unique_id": j, "ds": mat.index[first:], "y": np.log1p(y[first:])}))
    sf = StatsForecast(models=[AutoETS(season_length=7, **(settings or {}))], freq="D", n_jobs=-1)
    fc = sf.forecast(df=pd.concat(parts), h=H, level=[80]).sort_values(["unique_id", "ds"])
    for j, g in fc.groupby("unique_id"):
        out[:, j, :] = np.expm1(g[["AutoETS-lo-80", "AutoETS", "AutoETS-hi-80"]].to_numpy()).clip(0)
    return _long(cutoff, cols, out)

# ---- Actuals and baselines ----
def base_window(cutoff):
    """Actual sales (closed days count as 0) and the two baselines plus the level, from the 28 days before the cutoff."""
    cols = series_columns()
    base = prophet_env()["baselines"](cutoff)
    long = _long(cutoff, cols, np.zeros((H, len(cols), 3)))[KEYS]
    long["sales"] = gbm_env()["sales"].loc[window_days(cutoff)].to_numpy().ravel()
    return pd.concat([long, base], axis=1)

# ---- One window of one model, cached ----
MODELS = {"prophet": prophet_window, "gbm": gbm_window, "ets": ets_window, "base": lambda cutoff, settings=None: base_window(cutoff)}

def check_rows(d, model):
    assert len(d) == 49_896 and d.notna().all().all(), f"{model}: rows or missing values"
    if model != "base":
        assert (d.p10 <= d.p50).all() and (d.p50 <= d.p90).all() and (d.p10 >= 0).all(), f"{model}: range not ordered"

def run_window(model, cutoff, variant="default", settings=None):
    """Forecast table of one model and window; read from outputs/backtest13/ if it is there, else fitted and saved."""
    CACHE.mkdir(parents=True, exist_ok=True)
    file = CACHE / f"{model}_{variant}_{cutoff.date()}.csv.gz"
    if file.exists():
        return pd.read_csv(file, parse_dates=["cutoff", "date"])
    t = time.time()
    d = MODELS[model](cutoff, settings)
    seconds = time.time() - t
    check_rows(d, model)
    d.to_csv(file, index=False)
    times = CACHE / "times.json"
    log = json.loads(times.read_text()) if times.exists() else {}
    log[file.name.removesuffix(".csv.gz")] = round(seconds, 1)
    times.write_text(json.dumps(log, indent=1))
    print(f"{model} {variant} {cutoff.date()}: {seconds:.0f} s", flush=True)
    return d

# ---- Scoring (the definitions of the study: pooled over all rows) ----
def daily_scores(d, col="p50"):
    """WAPE and bias of one forecast column against sales."""
    return {"wape": (d[col] - d.sales).abs().sum() / d.sales.sum(), "bias": (d[col] - d.sales).sum() / d.sales.sum()}

def published(file, model, cutoff):
    ref = next(r for r in json.load(open(ROOT / "outputs" / f"{file}.json"))["per_window"] if r["model"] == model)
    return ref[f"daily {cutoff.date()}"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-only", action="store_true", help="run only the test window")
    ap.add_argument("--models", default="base,ets,prophet,gbm")
    args = ap.parse_args()
    cutoffs = [TEST_CUTOFF] if args.test_only else CUTOFFS
    models = args.models.split(",")
    t0 = time.time()
    wins = {}
    for c in cutoffs:
        wins[c] = {m: run_window(m, c) for m in models}
    # Must agree with the published study (default settings, same 779 days on the test window)
    for c in cutoffs:
        w = wins[c]
        if "base" in models and c in PUBLISHED:
            got, ref = daily_scores(w["base"], "weekday_mean")["wape"], published("prophet", "4-week weekday mean", c)
            print(f"weekday mean {c.date()} WAPE {got:.4f} published {ref:.4f}")
            assert abs(got - ref) < 0.0005
        for m, file, label in [("prophet", "prophet", "Prophet"), ("gbm", "gbm", "Gradient boosting")]:
            if m in models and c in PUBLISHED:
                d = w["base"].merge(w[m][KEYS + ["p50"]], on=KEYS, validate="1:1")
                got, ref = daily_scores(d)["wape"], published(file, label, c)
                note = "" if c == TEST_CUTOFF else "  (history now starts earlier: not asserted)"
                print(f"{label:18} {c.date()} WAPE {got:.6f} published {ref:.6f} diff {got - ref:+.6f}{note}")
                if c == TEST_CUTOFF:
                    assert abs(got - ref) < 0.0005
    print(f"done in {(time.time() - t0) / 60:.1f} min")

if __name__ == "__main__":
    main()
