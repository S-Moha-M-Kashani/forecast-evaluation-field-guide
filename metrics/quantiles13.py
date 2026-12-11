"""Gradient boosting at every stock level (alpha) for the 14 windows of the year-long backtest.
From the project root:
    uv run python metrics/quantiles13.py
Same 779-day history rule as backtest13.py (gbm_rows + fit_gbm). One cache file per (variant, alpha, cutoff) in
outputs/backtest13_quantile/, so a stopped run continues. At the end it writes outputs/backtest13_quantile.csv.gz
(columns q<alpha> for the default settings, qt0.3 for the tuned settings at alpha 0.3). costs.py and costcurve.py read it."""
import json
import time

import numpy as np
import pandas as pd

import backtest13 as B

ROOT, CUTOFFS, KEYS = B.ROOT, B.CUTOFFS, B.KEYS
DIR = ROOT / "outputs" / "backtest13_quantile"
OUT = ROOT / "outputs" / "backtest13_quantile.csv.gz"
TUNED_ALPHA = 0.3

# stock levels: the same rule as costs.py (round(cu / (cu + co), 3)); the price sweep uses r / (r + 1)
SCENARIOS = {"Cheap leftovers": {"fresh": (0.50, 0.50), "long": (0.30, 0.02)},
             "Middle": {"fresh": (0.30, 0.70), "long": (0.30, 0.05)},
             "Costly leftovers": {"fresh": (0.20, 0.80), "long": (0.30, 0.10)}}
SWEEP = (0.25, 3 / 7, 0.5, 1, 2, 4, 10)
ALPHAS = sorted({round(cu / (cu + co), 3) for g in SCENARIOS.values() for cu, co in g.values()} | {round(r / (r + 1), 3) for r in SWEEP})
TODO = [a for a in ALPHAS if a != 0.5]  # 0.5 is the saved p50_gbm
TUNED = json.loads((ROOT / "outputs" / "tuning.json").read_text())["gbm"]["winner"]

def fit(variant, alpha, cutoff):
    """Forecast of the 28 days (rows in backtest13's order), read from cache or fitted and saved."""
    DIR.mkdir(parents=True, exist_ok=True)
    file = DIR / f"{variant}_{alpha}_{cutoff.date()}.csv.gz"
    if file.exists():
        return pd.read_csv(file)["q"].to_numpy()
    history, window = B.gbm_rows(cutoff)
    q = B.fit_gbm(history, window, alpha, TUNED if variant == "tuned" else None)
    pd.DataFrame({"q": q}).to_csv(file, index=False)
    return q

def keys(cutoff):
    _, window = B.gbm_rows(cutoff)
    return window[["date", "store_nbr", "family"]].reset_index(drop=True).assign(cutoff=cutoff)

def main():
    print("alphas:", ALPHAS, "-> fitted:", TODO, flush=True)
    bt = pd.read_csv(ROOT / "outputs" / "backtest13.csv.gz", parse_dates=["cutoff", "date"])
    # checks first. The saved p50 is the middle of the sorted P10/P50/P90 fits (backtest13._long sorts them), so a raw
    # alpha 0.5 fit equals it only where the three fits do not cross.
    cutoff = CUTOFFS[-1]
    history, window = B.gbm_rows(cutoff)
    ref = bt[bt.cutoff == cutoff]
    k = keys(cutoff)
    assert (k.date.to_numpy() == ref.date.to_numpy()).all() and (k.store_nbr.to_numpy() == ref.store_nbr.to_numpy()).all() \
        and (k.family.to_numpy() == ref.family.to_numpy()).all(), "row order differs"
    for variant, col in [("default", "p50_gbm"), ("tuned", "p50_gbm_tuned")]:
        t = time.time()
        s = TUNED if variant == "tuned" else None
        p10, p50, p90 = (B.fit_gbm(history, window, a, s) for a in (0.1, 0.5, 0.9))
        saved = ref[col].to_numpy()
        ok1 = np.allclose(np.sort(np.stack([p10, p50, p90], 1), 1)[:, 1], saved, atol=1e-6)
        inside = (p10 <= p50) & (p50 <= p90)
        ok2 = np.allclose(p50[inside], saved[inside], atol=1e-6)
        print(f"check {variant} {cutoff.date()}: sorted middle of 0.1/0.5/0.9 == {col}: {'OK' if ok1 else 'FAILED'}; "
              f"raw 0.5 == {col} where P10<=P50<=P90 ({inside.sum()} of {len(inside)} rows): {'OK' if ok2 else 'FAILED'} ({time.time() - t:.0f} s)", flush=True)
        assert ok1 and ok2, f"{col} not reproduced on {cutoff.date()}"
    t0 = time.time()
    jobs = [("default", a, c) for a in TODO for c in CUTOFFS] + [("tuned", TUNED_ALPHA, c) for c in CUTOFFS]
    for i, (variant, a, c) in enumerate(jobs, 1):
        fit(variant, a, c)
        print(f"{i}/{len(jobs)} {variant} {a} {c.date()} done, {(time.time() - t0) / 60:.1f} min", flush=True)
    parts = []
    for c in CUTOFFS:
        d = keys(c)
        for a in TODO:
            d[f"q{a}"] = fit("default", a, c)
        d[f"qt{TUNED_ALPHA}"] = fit("tuned", TUNED_ALPHA, c)
        parts.append(d)
    out = pd.concat(parts, ignore_index=True)
    out = out[["cutoff", "date", "store_nbr", "family"] + [f"q{a}" for a in TODO] + [f"qt{TUNED_ALPHA}"]]
    assert len(out) == len(bt) == 698_544
    for k in ["cutoff", "date", "store_nbr", "family"]:
        assert (out[k].to_numpy() == bt[k].to_numpy()).all(), f"{k} differs from backtest13.csv.gz"
    assert out.notna().all().all() and (out.iloc[:, 4:] >= 0).all().all()
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT} {out.shape}", flush=True)

if __name__ == "__main__":
    main()
