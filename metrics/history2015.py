"""Sensitivity run: the 13 cv windows again, with the history of the published case study (it starts on 2015-06-01).
The sliding 779-day history of backtest13.py pulls months before June 2015 (several families have whole months of zero or
near-zero recorded sales there) into every cv history, but not into the test window's history. Here the history is
    from max(cutoff - 779 days, 2015-06-01) to the day before the cutoff   (an expanding history from 2015-06-01).
The test window is unchanged (its cached forecasts are copied). Models: base, ets, prophet, gbm (default settings) and gbm with
the tuned settings of outputs/tuning.json. NOTE: those settings were tuned under the SLIDING history, not under this one.
No tuned Prophet. Cache variants "h2015" and "h2015tuned" never collide with the existing files. Run from the project root:
    nohup uv run python metrics/history2015.py > <log> 2>&1 &
Writes outputs/backtest13_h2015.csv.gz."""
import json
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest13 as bt  # noqa: E402

START = pd.Timestamp("2015-06-01")
VALIDATE = bt.PUBLISHED[:3]  # 2017-04-26, 2017-05-24, 2017-06-21: published windows with the published history rule


def history_start_2015(cutoff):
    """First day a model may see: the 779-day window, but never before 2015-06-01."""
    return max(cutoff - pd.Timedelta(days=bt.HISTORY_DAYS), START)


bt.history_start = history_start_2015  # prophet_window, gbm_rows and ets_table read this global at call time
for f in (bt.prophet_window, bt.gbm_rows, bt.ets_table):
    assert f.__globals__["history_start"] is history_start_2015, f"{f.__name__} does not use the patched rule"
assert bt.history_start(bt.CV_CUTOFFS[0]) == START and bt.history_start(bt.TEST_CUTOFF) == START
assert bt.history_start(bt.CV_CUTOFFS[-1]) == START

TUNED = json.loads((bt.ROOT / "outputs" / "tuning.json").read_text())["gbm"]["winner"]
HIST_CHECKED = []


def check_first_day(c):
    """The first day the models really fit on, read from the tables they use."""
    history, _ = bt.gbm_rows(c)
    assert history.date.min() == START, history.date.min()
    assert bt.ets_table(c).index.min() == START
    HIST_CHECKED.append(str(c.date()))


def fit(c, models):
    out = {}
    for m in models:
        out[m] = bt.run_window(m, c, variant="h2015")
    return out


def validate(c, w):
    pub = {"prophet": ("prophet", "Prophet", 0.0005), "gbm": ("gbm", "Gradient boosting", 0.002)}
    rows = []
    for m, (file, label, tol) in pub.items():
        d = w["base"].merge(w[m][bt.KEYS + ["p50"]], on=bt.KEYS, validate="1:1")
        got, ref = bt.daily_scores(d)["wape"], bt.published(file, label, c)
        rows.append((m, str(c.date()), got, ref, tol))
        print(f"VALIDATION {label:18} {c.date()} WAPE {got:.6f} published {ref:.6f} diff {got - ref:+.6f} (tol {tol})", flush=True)
        assert abs(got - ref) < tol, f"history rule does not reproduce the published number: {m} {c.date()}"
    return rows


def main():
    t0 = time.time()
    models = ["base", "ets", "prophet", "gbm"]
    check_first_day(bt.CV_CUTOFFS[0])
    val = []
    done = {}
    for c in VALIDATE:  # first the three published windows: stop at once if the rule does not reproduce them
        done[c] = fit(c, ["base", "prophet", "gbm"])
        val += validate(c, done[c])
    print(f"validation passed after {(time.time() - t0) / 60:.1f} min", flush=True)
    for c in bt.CV_CUTOFFS:
        w = done.get(c, {})
        for m in models:
            if m not in w:
                w[m] = bt.run_window(m, c, variant="h2015")
        done[c] = w
        bt.run_window("gbm", c, variant="h2015tuned", settings=TUNED)
    # assemble the same columns as backtest13.csv.gz for these models
    old = pd.read_csv(bt.ROOT / "outputs" / "backtest13.csv.gz", parse_dates=["cutoff", "date"])
    names = {"ets": ("ets", "h2015"), "prophet": ("prophet", "h2015"), "gbm": ("gbm", "h2015"), "gbm_tuned": ("gbm", "h2015tuned")}
    parts = []
    for c in bt.CV_CUTOFFS:
        d = bt.run_window("base", c, variant="h2015")
        for name, (m, v) in names.items():
            w = bt.run_window(m, c, variant=v, settings=TUNED if v == "h2015tuned" else None)[bt.KEYS + ["p10", "p50", "p90"]]
            d = d.merge(w.rename(columns={q: f"{q}_{name}" for q in ("p10", "p50", "p90")}), on=bt.KEYS, validate="1:1")
        d.insert(1, "split", "cv")
        parts.append(d)
    cols = ["cutoff", "split", "date", "store_nbr", "family", "sales", "last_week", "weekday_mean", "level"] + [f"{q}_{m}" for m in names for q in ("p10", "p50", "p90")]
    out = pd.concat(parts, ignore_index=True)
    # the baselines do not depend on the history: they must equal the sliding-history file (same keys, same order)
    ref = old[old.split == "cv"].reset_index(drop=True)
    assert (out[bt.KEYS].to_numpy() == ref[bt.KEYS].to_numpy()).all()
    for c in ("sales", "last_week", "weekday_mean", "level"):
        assert abs(out[c] - ref[c]).max() < 1e-9, c
    test = old[old.split == "test"][cols]
    out = pd.concat([out[cols], test], ignore_index=True)
    assert len(out) == 698_544 and out.cutoff.nunique() == 14 and not out.duplicated(bt.KEYS).any() and out[cols].notna().all().all()
    for m in names:
        assert (out[f"p10_{m}"] <= out[f"p50_{m}"]).all() and (out[f"p50_{m}"] <= out[f"p90_{m}"]).all()
    out.to_csv(bt.ROOT / "outputs" / "backtest13_h2015.csv.gz", index=False)
    (bt.ROOT / "outputs" / "backtest13_h2015_meta.json").write_text(json.dumps({
        "history_rule": "from max(cutoff - 779 days, 2015-06-01) to the day before the cutoff (cv windows); test window copied from backtest13.csv.gz",
        "first_history_day_checked_for": HIST_CHECKED, "first_history_day": str(START.date()),
        "tuned_gbm_settings": TUNED, "tuned_note": "tuned under the sliding 779-day history, not under this one",
        "validation": [{"model": m, "cutoff": c, "wape": g, "published": r, "tolerance": t} for m, c, g, r, t in val],
        "seconds_total": round(time.time() - t0)}, indent=1))
    print(f"done: {len(out):,} rows in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
