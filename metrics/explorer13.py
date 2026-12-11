"""Forecast explorer for three models: pick a store and a family (or a total) and see actual sales against
Prophet, gradient boosting and tuned gradient boosting over the 13 backtest periods and the final test.

Reads outputs/backtest13.csv.gz, outputs/backtest13_h2015.csv.gz and metrics.json; writes forecast_explorer.html.
The scores use the same young-store rule as metrics.py and evaluate13.py (a series counts in a period only if its store
had sold for 56 days before the cutoff). The build fails if the all-series WAPE differs from metrics.json by 0.0005 or more,
or if the file is 30 MB or larger. Run from the project root:  uv run python metrics/explorer13.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import theme  # noqa: E402

MIN_HISTORY = 56
TOLERANCE = 0.0005
MAX_MB = 30
OUT = HERE / "forecast_explorer.html"
# short key in the page -> column of the p50 forecast; label in metrics.json
MODELS = {"p": ("p50_prophet", "Prophet"), "g": ("p50_gbm", "Gradient boosting"), "t": ("p50_gbm_tuned", "Gradient boosting tuned")}
KEYS = ["cutoff", "date", "store_nbr", "family"]


def load():
    bt = pd.read_csv(ROOT / "outputs/backtest13.csv.gz", parse_dates=["cutoff", "date"])
    h = pd.read_csv(ROOT / "outputs/backtest13_h2015.csv.gz", parse_dates=["cutoff", "date"], usecols=KEYS + ["p50_prophet"])
    bt = bt.merge(h.rename(columns={"p50_prophet": "p50_h2015"}), on=KEYS, how="left", validate="1:1")
    assert bt.p50_h2015.notna().all(), "the 2015-history run does not cover every row"
    train = pd.read_csv(ROOT / "data/train.csv", usecols=["date", "store_nbr", "sales"], parse_dates=["date"])
    day = train.groupby(["store_nbr", "date"]).sales.sum()
    opened = day[day > 0].reset_index().groupby("store_nbr").date.min()
    keep = (bt.cutoff - bt.store_nbr.map(opened)).dt.days >= MIN_HISTORY
    return bt, keep


COLS = {"p": "p50_prophet", "g": "p50_gbm", "t": "p50_gbm_tuned", "h": "p50_h2015"}


def pack(d, cutoffs, dates):
    """Daily arrays and per-period sums for the rows of one series or one total (already filtered by the young-store rule)."""
    day = d.groupby("date")[["sales", *COLS.values()]].sum().reindex(dates)
    ci = {c: i for i, c in enumerate(cutoffs)}
    per = d.assign(i=d.cutoff.map(ci))
    ss = per.groupby("i").sales.sum().reindex(range(len(cutoffs)))
    out = {"a": day.sales, **{k: day[c] for k, c in COLS.items()}}
    out = {k: [None if pd.isna(v) else (int(v) if abs(v - round(v)) < 1e-9 else round(float(v), 1)) for v in s.values] for k, s in out.items()}
    out["ss"] = [round(float(v), 2) for v in ss.fillna(0).values]
    out["ae"] = {k: [round(float(v), 2) for v in per.assign(e=(per[c] - per.sales).abs()).groupby("i").e.sum().reindex(range(len(cutoffs))).fillna(0).values] for k, c in COLS.items()}
    out["n"] = [int(v) for v in per.groupby("i").size().reindex(range(len(cutoffs))).fillna(0).values // 28]  # series scored per period
    return out


def build_data(bt, keep):
    cutoffs = sorted(bt.cutoff.unique())
    dates = sorted(bt.date.unique())
    assert len(dates) == 392 and len(cutoffs) == 14
    scored = bt[keep]
    series = {}
    for (s, f), d in bt.groupby(["store_nbr", "family"]):  # individual series: show everything, score only the periods that count
        dk = d.assign(ok=keep[d.index])
        p = pack(dk[dk.ok], cutoffs, dates)
        full = d.set_index("date").reindex(dates)
        for k, c in {"a": "sales", **COLS}.items():  # draw the lines in the periods that are not scored too
            v = full[c].values
            p[k] = [None if pd.isna(x) else (int(x) if abs(x - round(x)) < 1e-9 else round(float(x), 1)) for x in v]
        series[f"{s}|{f}"] = p
    for s, d in scored.groupby("store_nbr"):
        series[f"{s}|all"] = pack(d, cutoffs, dates)
    for f, d in scored.groupby("family"):
        series[f"all|{f}"] = pack(d, cutoffs, dates)
    series["all|all"] = pack(scored, cutoffs, dates)
    return {"dates": [str(pd.Timestamp(x).date()) for x in dates], "cutoffs": [str(pd.Timestamp(c).date()) for c in cutoffs],
            "series": series}


def wape(ae, ss):
    return ae / ss if ss > 0 else None


def check_against_metrics(data):
    """The all-series totals must reproduce metrics.json: per period, the 13-period mean and the final test."""
    m = json.load(open(HERE / "metrics.json"))
    ev13 = json.load(open(HERE / "evaluation13.json"))
    t = data["series"]["all|all"]
    worst, rows = 0.0, []
    for k, (_, label) in MODELS.items():
        per = [t["ae"][k][i] / t["ss"][i] for i in range(14)]
        for i, c in enumerate(data["cutoffs"]):
            pub = m["windows"][c][label]["WAPE"]
            worst = max(worst, abs(per[i] - pub))
        mean13 = float(np.mean(per[:13]))
        pub13 = float(np.mean([m["windows"][c][label]["WAPE"] for c in data["cutoffs"][:13]]))  # the 13-period mean = mean of the 13 per-period scores
        ev = ev13["cv"][label]["WAPE"]["cv_mean"]
        assert abs(pub13 - ev) < TOLERANCE, f"{label}: metrics.json and evaluation13.json disagree"
        assert abs(mean13 - pub13) < TOLERANCE, f"{label}: 13-period mean {mean13:.5f} vs metrics.json {pub13:.5f}"
        rows.append((label, mean13, pub13, per[13], m["test"][label]["WAPE"]))
    assert worst < TOLERANCE, f"a per-period WAPE differs from metrics.json by {worst:.5f}"
    return rows, worst


def main():
    bt, keep = load()
    data = build_data(bt, keep)
    rows, worst = check_against_metrics(data)
    for r in rows:
        print(f"{r[0]:24s} 13-period mean {r[1]:.5f} (published {r[2]:.5f})   final test {r[3]:.5f} (published {r[4]:.5f})")
    print(f"largest per-period difference from metrics.json: {worst:.6f}")
    payload = json.dumps(data, separators=(",", ":"))
    tpl = (HERE / "explorer13_template.html").read_text()
    html = (tpl.replace("/*__CSS_VARS__*/", theme.css_vars()).replace("/*__NAV_CSS__*/", theme.NAV_CSS)
            .replace("/*__FOLD_CSS__*/", theme.FOLD_CSS).replace("<!--__NAV__-->", theme.nav_html("explorer13"))
            .replace("/*__COLOURS__*/", json.dumps(theme.MODEL_COLOURS)).replace("/*__DATA__*/", "const DATA=" + payload + ";"))
    OUT.write_text(html)
    mb = OUT.stat().st_size / 1e6
    print(f"{OUT.name}: {mb:.1f} MB, {len(data['series'])} series and totals")
    assert mb < MAX_MB, f"file is {mb:.1f} MB, limit {MAX_MB} MB"


if __name__ == "__main__":
    main()
