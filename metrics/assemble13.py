"""Joins the cached windows into outputs/backtest13.csv.gz, scores every series (outputs/backtest13_errors.csv.gz)
and prints the summary table. Run after backtest13.py and tune.py (tuned). From the project root:
    uv run python metrics/assemble13.py"""
import json

import numpy as np
import pandas as pd

from backtest13 import CACHE, CUTOFFS, CV_CUTOFFS, KEYS, ROOT, TEST_CUTOFF, daily_scores, published

FORECASTS = {"ets": ("ets", "default"), "prophet": ("prophet", "default"), "gbm": ("gbm", "default"),
             "prophet_tuned": ("prophet", "tuned"), "gbm_tuned": ("gbm", "tuned"),
             "tft": ("tft", "default")}  # last, so the seven older forecast columns keep their order
BASELINES = ["last_week", "weekday_mean", "level"]


def read(model, variant, cutoff):
    path = CACHE / f"{model}_{variant}_{cutoff.date()}.csv.gz"
    if model == "tft" and not path.exists():
        raise SystemExit(f"missing TFT window file {path.name}. Run: cd docs/case_study/extras/tft && uv run python backtest13_tft.py")
    return pd.read_csv(path, parse_dates=["cutoff", "date"])


def build():
    parts = []
    for c in CUTOFFS:
        d = read("base", "default", c)
        for name, (model, variant) in FORECASTS.items():
            w = read(model, variant, c)[KEYS + ["p10", "p50", "p90"]]
            d = d.merge(w.rename(columns={q: f"{q}_{name}" for q in ("p10", "p50", "p90")}), on=KEYS, validate="1:1")
        d.insert(1, "split", "test" if c == TEST_CUTOFF else "cv")
        parts.append(d)
    out = pd.concat(parts, ignore_index=True)
    forecast_cols = [f"{q}_{m}" for m in FORECASTS for q in ("p10", "p50", "p90")] + BASELINES
    assert len(out) == 698_544 and out.split.value_counts().to_dict() == {"cv": 648_648, "test": 49_896}
    assert not out.duplicated(KEYS).any()
    assert out[["sales", "level"] + forecast_cols].notna().all().all()
    for m in FORECASTS:
        assert (out[f"p10_{m}"] <= out[f"p50_{m}"]).all() and (out[f"p50_{m}"] <= out[f"p90_{m}"]).all() and (out[f"p10_{m}"] >= 0).all()
    out.to_csv(ROOT / "outputs" / "backtest13.csv.gz", index=False)
    return out


def errors(d):
    """Per model x window x series, the study's definitions (pooled over the 28 days): WAPE = sum|e| / sum sales,
    bias = sum e / sum sales (e = forecast - sales), MAE = mean |e|, RMSLE on log1p."""
    rows = []
    g = d.groupby(["cutoff", "store_nbr", "family"], sort=False)
    sales = g.sales.sum()
    n = g.sales.size()
    for model, col in [(m, f"p50_{m}") for m in FORECASTS] + [(b, b) for b in BASELINES]:
        e = d[col] - d.sales
        t = pd.DataFrame({"cutoff": d.cutoff, "store_nbr": d.store_nbr, "family": d.family, "err": e, "abs": e.abs(),
                          "sq": (np.log1p(d[col]) - np.log1p(d.sales)) ** 2})
        s = t.groupby(["cutoff", "store_nbr", "family"], sort=False).agg(err_sum=("err", "sum"), abs_err_sum=("abs", "sum"), sq=("sq", "sum"))
        s["sales_sum"] = sales
        s["wape"] = s.abs_err_sum / s.sales_sum.where(s.sales_sum > 0)
        s["bias"] = s.err_sum / s.sales_sum.where(s.sales_sum > 0)
        s["mae"] = s.abs_err_sum / n
        s["rmsle"] = np.sqrt(s.sq / n)
        s.insert(0, "model", model)
        rows.append(s.drop(columns="sq").reset_index())
    out = pd.concat(rows, ignore_index=True)[["model", "cutoff", "store_nbr", "family", "sales_sum", "err_sum", "abs_err_sum", "wape", "bias", "mae", "rmsle"]]
    # the summed absolute errors over sales of a window must equal the daily WAPE of the forecast file
    tot = out.groupby(["model", "cutoff"])[["abs_err_sum", "sales_sum"]].sum()
    for model, col in [(m, f"p50_{m}") for m in FORECASTS] + [(b, b) for b in BASELINES]:
        for c, w in d.groupby("cutoff"):
            ref = daily_scores(w, col)["wape"]
            got = tot.loc[(model, c)].abs_err_sum / tot.loc[(model, c)].sales_sum
            assert abs(got - ref) < 1e-9, (model, c, got, ref)
    out.to_csv(ROOT / "outputs" / "backtest13_errors.csv.gz", index=False)
    return out


def table(d):
    times = json.loads((CACHE / "times.json").read_text())
    stages = json.loads((CACHE / "tuned_stages.json").read_text())
    names = {"last_week": "Last week", "weekday_mean": "4-week weekday mean", "ets": "Exp. smoothing",
             "prophet": "Prophet default", "prophet_tuned": "Prophet tuned", "gbm": "Grad. boosting default", "tft": "TFT default", "gbm_tuned": "Grad. boosting tuned"}
    lines = [f"{'model':24} {'CV WAPE mean +- SD':>20} {'CV bias mean +- SD':>20} {'test WAPE':>10} {'test bias':>10} {'seconds (14 windows)':>21}"]
    cv_mean = {}
    for m, label in names.items():
        col = f"p50_{m}" if m in FORECASTS else m
        per = {c: daily_scores(w, col) for c, w in d.groupby("cutoff")}
        cv = pd.DataFrame([per[c] for c in CV_CUTOFFS])
        cv_mean[m] = cv.wape.mean()
        key = {"last_week": None, "weekday_mean": None, "ets": "ets_default", "prophet": "prophet_default", "gbm": "gbm_default", "tft": "tft_default",
               "prophet_tuned": "prophet_tuned", "gbm_tuned": "gbm_tuned"}[m]
        sec = round(sum(v for k, v in times.items() if key and k.startswith(key))) if key else None
        lines.append(f"{label:24} {cv.wape.mean():.4f} +- {cv.wape.std():.4f}   {cv.bias.mean():+.4f} +- {cv.bias.std():.4f}   "
                     f"{per[TEST_CUTOFF]['wape']:10.4f} {per[TEST_CUTOFF]['bias']:+10.4f} {sec if sec is not None else '-':>21}")
    print("\n".join(lines))
    t = d[d.cutoff == TEST_CUTOFF]
    assert abs(daily_scores(t, "p50_prophet")["wape"] - published("prophet", "Prophet", TEST_CUTOFF)) < 0.0005
    assert abs(daily_scores(t, "p50_gbm")["wape"] - published("gbm", "Gradient boosting", TEST_CUTOFF)) < 0.0005
    print("default test values equal the published ones (Prophet, gradient boosting): checked")
    for m in ("prophet", "gbm"):
        verdict = "better" if cv_mean[f"{m}_tuned"] < cv_mean[m] else "NOT better: the default stays the recommendation"
        print(f"{m}: tuned CV WAPE {cv_mean[f'{m}_tuned']:.4f} vs default {cv_mean[m]:.4f} -> tuned is {verdict}")
    print("tuned Prophet fallback counts per window (stage2, stage3):", {k: (v["stage2"], v["stage3"]) for k, v in stages.items()},
          "totals", sum(v["stage2"] for v in stages.values()), sum(v["stage3"] for v in stages.values()))
    print(f"total run time of cached windows: {sum(times.values()) / 60:.0f} min")


if __name__ == "__main__":
    data = build()
    errors(data)
    table(data)
