"""Grid search for Prophet and gradient boosting on the 13 cross-validation windows (never the test window).
From the project root, in this order:
    uv run python metrics/tune.py sample    # draw the 300 Prophet series (seed 0)
    uv run python metrics/tune.py gbm       # gradient boosting grid, P50 fit only, all rows
    uv run python metrics/tune.py prophet   # Prophet grid on the 300 series
    uv run python metrics/tune.py choose    # winners -> outputs/tuning.json
    uv run python metrics/tune.py tuned     # winners on all 14 windows and all series -> outputs/backtest13/*_tuned_*
    uv run python metrics/tune.py recheck   # refit the test window with default Prophet, compare with the published number
Then: uv run python metrics/assemble13.py   # outputs/backtest13.csv.gz, backtest13_errors.csv.gz, summary table
Every candidate x window is cached in outputs/backtest13/tuning/, so a stopped run continues where it ended."""
import itertools
import json
import sys
import time

from joblib import Parallel, delayed

import numpy as np
import pandas as pd

from backtest13 import (CACHE, CUTOFFS, check_rows, prophet_window, published, series_columns, CV_CUTOFFS, H, KEYS, ROOT, TEST_CUTOFF, _fit_prophet, _long, daily_scores, fit_gbm, gbm_env,
                        gbm_rows, history_start, prophet_env, run_window, window_days)

TUNING = CACHE / "tuning"
BUDGET_SECONDS = 2.5 * 3600  # design.md: shrink the gradient boosting grid before starting if it would exceed this

# ---- Grids (design.md decision 7), fixed before the search; the default is one candidate ----
GBM_GRID = {"learning_rate": [0.05, 0.1], "max_iter": [300, 600], "max_leaf_nodes": [31, 63, 127], "min_samples_leaf": [20, 50]}
GBM_DEFAULT = {"learning_rate": 0.1, "max_iter": 300, "max_leaf_nodes": 63, "min_samples_leaf": 50}
PROPHET_GRID = {"changepoint_prior_scale": [0.001, 0.01, 0.05, 0.5], "seasonality_prior_scale": [0.1, 1, 10], "holidays_prior_scale": [0.1, 10]}
PROPHET_DEFAULT = {"changepoint_prior_scale": 0.05, "seasonality_prior_scale": 10, "holidays_prior_scale": 10}
SAMPLE_SIZE, SAMPLE_SEED = 300, 0


def candidates(grid):
    return [dict(zip(grid, v)) for v in itertools.product(*grid.values())]


def cand_id(settings):
    return "_".join(f"{k}={v}" for k, v in settings.items())


for _grid, _default in [(GBM_GRID, GBM_DEFAULT), (PROPHET_GRID, PROPHET_DEFAULT)]:
    assert len(candidates(_grid)) == 24 and _default in candidates(_grid)
    assert list(_default) == list(_grid)


def tuning_cutoffs():
    """The 13 cross-validation cutoffs; the test cutoff is never fitted or scored here."""
    assert len(CV_CUTOFFS) == 13 and TEST_CUTOFF not in CV_CUTOFFS and max(CV_CUTOFFS) < TEST_CUTOFF
    return CV_CUTOFFS


def guard(cutoff):
    assert cutoff != TEST_CUTOFF and cutoff in CV_CUTOFFS, f"{cutoff} is not a cross-validation window"


def score_file(model, settings, cutoff):
    guard(cutoff)
    return TUNING / model / f"{cand_id(settings)}__{cutoff.date()}.json"


def save_score(model, settings, cutoff, wape, bias, seconds, rows, stage2=0, stage3=0):
    f = score_file(model, settings, cutoff)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"cutoff": str(cutoff.date()), "settings": settings, "wape": float(wape), "bias": float(bias),
                             "seconds": round(seconds, 1), "rows": int(rows), "stage2": int(stage2), "stage3": int(stage3)}))


# ---- 3.2: the Prophet sample ----
def draw_sample():
    """300 series, seed 0, stratified by volume band (quartiles of mean daily sales before the first window) x fresh."""
    f = TUNING / "sample.json"
    if f.exists():
        return [tuple(s) for s in json.loads(f.read_text())["series"]]
    sales = gbm_env()["sales"]
    train = sales.loc[:CV_CUTOFFS[0] - pd.Timedelta(days=1)]  # only days before the first tuning window
    volume = train.loc[CV_CUTOFFS[0] - pd.Timedelta(days=779):].mean()
    band = pd.qcut(volume.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    fresh_set = set(json.load(open(ROOT / "outputs" / "series_gbm.json"))["fresh"])
    info = pd.DataFrame({"store": sales.columns.get_level_values(0), "family": sales.columns.get_level_values(1),
                         "band": band.to_numpy()})
    info["fresh"] = info.family.isin(fresh_set)
    rng = np.random.default_rng(SAMPLE_SEED)
    shares = info.groupby(["band", "fresh"]).size() / len(info) * SAMPLE_SIZE
    take = np.floor(shares).astype(int)
    for k in shares.sub(take).sort_values(ascending=False).index[: SAMPLE_SIZE - take.sum()]:
        take[k] += 1  # largest remainders fill up to exactly 300
    picked = []
    for (b, fr), n in take.items():
        pool = info[(info.band == b) & (info.fresh == fr)]
        picked += pool.iloc[np.sort(rng.choice(len(pool), n, replace=False))][["store", "family"]].itertuples(index=False, name=None)
    picked = [(int(s), f_) for s, f_ in picked]
    assert len(picked) == SAMPLE_SIZE and len(set(picked)) == SAMPLE_SIZE
    strata = {f"band{b}_{'fresh' if fr else 'other'}": int(n) for (b, fr), n in take.items()}
    assert len(strata) == 8 and all(n > 0 for n in strata.values())
    TUNING.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"seed": SAMPLE_SEED, "size": SAMPLE_SIZE, "strata": strata, "series": picked}))
    print("sample drawn:", strata)
    return picked


# ---- 3.4: gradient boosting grid (P50 fit, all rows) ----
def run_gbm(drop_msl=False):
    grid = {k: v for k, v in GBM_GRID.items() if not (drop_msl and k == "min_samples_leaf")}
    cands = candidates(grid)
    if drop_msl:
        cands = [c | {"min_samples_leaf": 50} for c in cands]  # same dict order as the grid
    cands = [{k: c[k] for k in GBM_GRID} for c in cands]
    cutoffs = tuning_cutoffs()
    t_start = time.time()
    for i, cutoff in enumerate(cutoffs):
        history, window = gbm_rows(cutoff)
        t_window = time.time()
        for s in cands:
            if score_file("gbm", s, cutoff).exists():
                continue
            t = time.time()
            p50 = fit_gbm(history, window, 0.5, s)
            sec = time.time() - t
            d = pd.DataFrame({"sales": window.sales.to_numpy(), "p50": p50})
            sc = daily_scores(d)
            save_score("gbm", s, cutoff, sc["wape"], sc["bias"], sec, len(d))
        if i == 0:
            spent = time.time() - t_window
            projected = spent * len(cutoffs)  # no score is printed before this decision
            print(f"gbm first window: {spent:.0f} s for {len(cands)} candidates, projected {projected / 3600:.2f} h "
                  f"(budget {BUDGET_SECONDS / 3600:.1f} h)", flush=True)
            if projected > BUDGET_SECONDS and not drop_msl:
                print("OVER BUDGET: rerun with --drop-msl (shrinks the grid before any score is read)", flush=True)
                sys.exit(3)
        print(f"gbm window {cutoff.date()} done, {(time.time() - t_start) / 60:.0f} min elapsed", flush=True)



# ---- Hang-proof Prophet fit for the grid: three stages, the same for every candidate ----
STAGE2_KWARGS = {"iter": 2000}  # caps L-BFGS and the Newton fallback (Prophet gives both the same kwargs); default is 10,000
STAGE1_SECONDS, STAGE2_SECONDS = 60, 120


def _timed_fit(seconds, args, fit_kwargs):
    """backtest13._fit_prophet with a wall-clock limit; None on a timeout or any error. The timer also kills the
    stuck Stan child process, so no orphan keeps using a CPU."""
    import os
    import signal
    import subprocess
    from prophet import Prophet  # noqa: F401  imported before the timer starts: an import cut short leaves a broken module

    def on_alarm(signum, frame):
        subprocess.run(["pkill", "-9", "-P", str(os.getpid())])
        raise TimeoutError
    signal.signal(signal.SIGALRM, on_alarm)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        return _fit_prophet(*args, fit_kwargs)
    except BaseException:
        return None
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        subprocess.run(["pkill", "-9", "-P", str(os.getpid())])


def _staged_fit(limits, kwargs2, *args):
    """Stage 1: the default fit, time-limited. Stage 2 (only if 1 fails): same series and settings, optimizer capped.
    Returns (forecast or None, stage that produced it: 1, 2, or 3 = both failed)."""
    out = _timed_fit(limits[0], args, None)
    if out is not None:
        return out, 1
    out = _timed_fit(limits[1], args, kwargs2)
    return (out, 2) if out is not None else (None, 3)


def prophet_window_guarded(cutoff, settings, series, weekday_mean, limits=(STAGE1_SECONDS, STAGE2_SECONDS), kwargs2=STAGE2_KWARGS):
    """As backtest13.prophet_window, with the three stages. Stage 3 takes the 4-week weekday mean of the series for
    P10, P50 and P90. Returns the forecast table and the counts {"stage2": n, "stage3": n}."""
    env = prophet_env()
    calendar, sales, promo = env["calendar"], env["sales"], env["promo"]
    cols = pd.MultiIndex.from_tuples(series, names=sales.columns.names)
    future = window_days(cutoff)
    in_history = (calendar >= history_start(cutoff)) & (calendar < cutoff) & ~env["quake"]
    res = Parallel(n_jobs=-1)(
        delayed(_staged_fit)(limits, kwargs2, sales[c].to_numpy(), promo[c].to_numpy(), calendar, env["month_start"],
                             in_history & env["store_open"][c[0]].to_numpy(), future, env["holiday_tables"][c[0]], settings)
        for c in cols)
    results, stages = [r[0] for r in res], [r[1] for r in res]
    failed = [j for j, st in enumerate(stages) if st == 3]
    if failed:
        wm = weekday_mean.set_index(["date", "store_nbr", "family"]).weekday_mean
        for j in failed:
            c = cols[j]
            fill = wm.loc[[(d, c[0], c[1]) for d in future]].to_numpy()
            results[j] = np.repeat(fill[:, None], 3, axis=1)
    return _long(cutoff, cols, np.stack(results, axis=1)), {"stage2": stages.count(2), "stage3": stages.count(3)}

# ---- 3.5: Prophet grid on the sample ----
def run_prophet():
    series = draw_sample()
    cutoffs = tuning_cutoffs()
    base = {c: run_window("base", c, "default") for c in cutoffs}
    sales_by_window = {c: b[KEYS + ["sales"]] for c, b in base.items()}
    t_start = time.time()
    for cutoff in cutoffs:
        sample_sales = sales_by_window[cutoff]
        for s in candidates(PROPHET_GRID):
            if score_file("prophet", s, cutoff).exists():
                continue
            t = time.time()
            d, counts = prophet_window_guarded(cutoff, s, series, base[cutoff][KEYS + ["weekday_mean"]])
            sec = time.time() - t
            d = d.merge(sample_sales, on=KEYS, validate="1:1")
            assert len(d) == 28 * SAMPLE_SIZE
            sc = daily_scores(d)
            save_score("prophet", s, cutoff, sc["wape"], sc["bias"], sec, len(d), counts["stage2"], counts["stage3"])
        print(f"prophet window {cutoff.date()} done, {(time.time() - t_start) / 60:.0f} min elapsed", flush=True)


# ---- 3.6: winners and the record ----
def summarize(model, grid, default):
    cuts = tuning_cutoffs()
    rows = []
    for s in candidates(grid):
        recs = []
        for c in cuts:
            f = score_file(model, s, c)
            if f.exists():
                recs.append(json.loads(f.read_text()))
        if not recs:
            continue
        assert len(recs) == 13, f"{model} {cand_id(s)}: {len(recs)} windows"
        w, b = np.array([r["wape"] for r in recs]), np.array([r["bias"] for r in recs])
        rows.append({"settings": s, "is_default": s == default, "wape_per_window": dict(zip([r["cutoff"] for r in recs], w.tolist())),
                     "bias_per_window": dict(zip([r["cutoff"] for r in recs], b.tolist())), "mean_wape": w.mean(),
                     "sd_wape": w.std(ddof=1), "mean_bias": b.mean(), "seconds": round(sum(r["seconds"] for r in recs), 1),
                     "stage2_per_window": {r["cutoff"]: r.get("stage2", 0) for r in recs},
                     "stage3_per_window": {r["cutoff"]: r.get("stage3", r.get("fallbacks", 0)) for r in recs}})
    assert rows and any(r["is_default"] for r in rows)
    win = min(rows, key=lambda r: (round(r["mean_wape"], 6), abs(r["mean_bias"])))
    dflt = next(r for r in rows if r["is_default"])
    assert win["mean_wape"] <= dflt["mean_wape"]
    for r in rows:
        r["winner"] = r is win
    assert sum(r["winner"] for r in rows) == 1
    return {"grid": grid, "default": default, "n_candidates": len(rows), "candidates": rows, "winner": win["settings"],
            "winner_mean_wape": win["mean_wape"], "winner_sd_wape": win["sd_wape"],
            "default_mean_wape": dflt["mean_wape"], "default_sd_wape": dflt["sd_wape"], "total_seconds": round(sum(r["seconds"] for r in rows), 1)}


def choose():
    sample = json.loads((TUNING / "sample.json").read_text())
    out = {"cutoffs": [str(c.date()) for c in tuning_cutoffs()], "test_cutoff_excluded": str(TEST_CUTOFF.date()),
           "selection": "lowest mean daily WAPE over the 13 windows, tie-break smaller mean |bias|",
           "gbm": summarize("gbm", GBM_GRID, GBM_DEFAULT) | {"tuned_on": "P50 fit, all 1,782 series; P10 and P90 take the winner's settings"},
           "prophet": summarize("prophet", PROPHET_GRID, PROPHET_DEFAULT) | {"tuned_on": f"fixed sample of {SAMPLE_SIZE} series", "sample": sample},
           "ets": {"tuned": False, "note": "self-selecting: AutoETS picks its form per series on each window's history; no grid"}}
    for m in ("gbm", "prophet"):
        assert all(len(c["wape_per_window"]) == 13 for c in out[m]["candidates"])
        assert str(TEST_CUTOFF.date()) not in {k for c in out[m]["candidates"] for k in c["wape_per_window"]}
    (ROOT / "outputs" / "tuning.json").write_text(json.dumps(out, indent=1))
    for m in ("gbm", "prophet"):
        r = out[m]
        print(f"{m}: {r['n_candidates']} candidates, winner {r['winner']}\n   mean WAPE {r['winner_mean_wape']:.4f} +- {r['winner_sd_wape']:.4f}"
              f"  default {r['default_mean_wape']:.4f} +- {r['default_sd_wape']:.4f}  seconds {r['total_seconds']}")


# ---- 4.1: the frozen winners on all 14 windows and all series ----
def run_tuned():
    win = json.loads((ROOT / "outputs" / "tuning.json").read_text())
    p_set, g_set = win["prophet"]["winner"], win["gbm"]["winner"]
    cols = list(series_columns())
    stages_file = CACHE / "tuned_stages.json"
    stages = json.loads(stages_file.read_text()) if stages_file.exists() else {}
    times = CACHE / "times.json"
    for cutoff in CUTOFFS:
        file = CACHE / f"prophet_tuned_{cutoff.date()}.csv.gz"
        if not file.exists():
            t = time.time()
            wm = run_window("base", cutoff, "default")[KEYS + ["weekday_mean"]]
            d, counts = prophet_window_guarded(cutoff, p_set, cols, wm)
            check_rows(d, "prophet")
            d.to_csv(file, index=False)
            log = json.loads(times.read_text())
            log[file.name.removesuffix(".csv.gz")] = round(time.time() - t, 1)
            times.write_text(json.dumps(log, indent=1))
            stages[str(cutoff.date())] = counts
            stages_file.write_text(json.dumps(stages, indent=1))
            print(f"prophet tuned {cutoff.date()}: {time.time() - t:.0f} s, {counts}", flush=True)
        run_window("gbm", cutoff, "tuned", g_set)


# ---- 4.1: the default path after the _fit_prophet change (temporary result, the cache is not touched) ----
def recheck():
    cutoff = TEST_CUTOFF
    t = time.time()
    d = prophet_window(cutoff, {})
    check_rows(d, "prophet")
    base = run_window("base", cutoff, "default")
    m = base.merge(d[KEYS + ["p50"]], on=KEYS, validate="1:1")
    got, ref = daily_scores(m)["wape"], published("prophet", "Prophet", cutoff)
    cached = run_window("prophet", cutoff, "default")
    x = d.merge(cached, on=KEYS, suffixes=("", "_c"))
    diff = max((x[c] - x[c + "_c"]).abs().max() for c in ("p10", "p50", "p90"))
    print({"wape": got, "published": ref, "max_abs_diff_to_cache": float(diff), "seconds": round(time.time() - t, 1)}, flush=True)
    assert abs(got - ref) < 0.0005, "default Prophet no longer matches the published WAPE"


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "sample":
        draw_sample()
    elif cmd == "gbm":
        run_gbm(drop_msl="--drop-msl" in sys.argv)
    elif cmd == "prophet":
        run_prophet()
    elif cmd == "choose":
        choose()
    elif cmd == "tuned":
        run_tuned()
    elif cmd == "recheck":
        recheck()
    else:
        print(__doc__)
