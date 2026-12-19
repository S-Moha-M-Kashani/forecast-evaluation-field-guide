"""Test exploration for four models: pick a store and a family (or a total) and see actual sales against
Prophet, gradient boosting, tuned gradient boosting and the TFT (and the weekday average as reference) over the 13 backtest periods and the final test.

Reads outputs/backtest13.csv.gz, outputs/backtest13_h2015.csv.gz and metrics.json; writes forecast_explorer.html.
The scores use the same young-store rule as metrics.py and evaluate13.py (a series counts in a period only if its store
had sold for 56 days before the cutoff). It also packs the sums behind the other scores (bias, surges and alarms, ranges, fresh waste), pooled over the 13 periods and for the final test.
Also packed (for the compact page): DATA.K (constants for the texts), DATA.opened ({store: first day with sales}), per selection "hw" (weekly means of
recorded sales, 2014-06-02 to 2016-07-19: week i starts hist0 + 7i; whole numbers from 100 up, else 1 decimal; null for a week without days),
for the 88 totals "qp" (14 blocks like q, one per period) and for the 1,782 single series "x" (14 entries, one per period: null when the series
does not count, else [busy bitmask of the 28 days (bit j = day j busy), {"p","g","t","f": days with sales inside P10..P90}]). Single series carry no
"ae"/"ss" (the page computes them); totals keep them.
The build fails if an all-series score differs from metrics.json by 0.0005 or more, if a per-window score of the all-series total differs from metrics.json["windows"], or if the file is 30 MB or larger. Run from the project root:  uv run python metrics/explorer13.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import guide  # noqa: E402
import theme  # noqa: E402

MIN_HISTORY = 56
TOLERANCE = 0.0005
MAX_MB = 30
OUT = HERE / "forecast_explorer.html"
# short key in the page -> column of the p50 forecast; label in metrics.json
MODELS = {"p": ("p50_prophet", "Prophet"), "g": ("p50_gbm", "Gradient boosting"), "t": ("p50_gbm_tuned", "Gradient boosting tuned"),
          "f": ("p50_tft", "TFT")}
KEYS = ["cutoff", "date", "store_nbr", "family"]
SURGE, MIN_LEVEL = 1.2, 10  # as in metrics.py: a surge is 20% above the usual weekday, scored only on series selling 10+ units a day
GAIN, COST = 20, 10  # as in classify.py (GAIN = 20, COSTS = [5, 10, 20]): euros gained on a real surge, lost on a false alarm; the page uses the middle cost
TAGS = {"p": "prophet", "g": "gbm", "t": "gbm_tuned", "f": "tft"}  # models with a P10 to P90 range


HIST0, H2015, HIST_END, HIST_DAYS = "2014-06-02", "2015-06-01", "2016-07-19", 779  # the history drawn left of each period (cutoff - 779 days)


def read_train():
    return pd.read_csv(ROOT / "data/train.csv", usecols=["date", "store_nbr", "family", "sales"], parse_dates=["date"])


def opened_dates(train):
    day = train.groupby(["store_nbr", "date"]).sales.sum()
    return day[day > 0].reset_index().groupby("store_nbr").date.min()


def weekly(v):
    """Weekly means of a (rows x 779 days) array; NaN days (not in train.csv) are skipped; a week with no days is None."""
    pad = np.full((v.shape[0], 784), np.nan)
    pad[:, :HIST_DAYS] = v
    w = pad.reshape(v.shape[0], 112, 7)
    n = (~np.isnan(w)).sum(2)
    mean = np.where(n > 0, np.nansum(w, 2) / np.maximum(n, 1), np.nan)
    return [[None if np.isnan(x) else (int(round(x)) if x >= 100 else round(float(x), 1)) for x in r] for r in mean]


def histories(train):
    """Weekly means of recorded sales for every selection key of build_data()."""
    days = pd.date_range(HIST0, HIST_END)
    assert len(days) == HIST_DAYS
    t = train[train.date.isin(days)]
    pv = t.pivot_table(index=["store_nbr", "family"], columns="date", values="sales", aggfunc="sum").reindex(columns=days)
    V = pv.values
    out = {}
    keys = list(pv.index)
    def add(name, rows):
        sub = V[rows]
        present = ~np.isnan(sub).all(0)
        tot = np.where(present, np.nansum(sub, 0), np.nan)
        out[name] = weekly(tot[None])[0]
    for (s, f), w in zip(keys, weekly(V)):
        out[f"{s}|{f}"] = w
    ss = np.array([k[0] for k in keys]); ff = np.array([k[1] for k in keys])
    for s in sorted(set(ss)):
        add(f"{s}|all", np.where(ss == s)[0])
    for f in sorted(set(ff)):
        add(f"all|{f}", np.where(ff == f)[0])
    add("all|all", np.arange(len(keys)))
    return out


def load():
    bt = pd.read_csv(ROOT / "outputs/backtest13.csv.gz", parse_dates=["cutoff", "date"])
    h = pd.read_csv(ROOT / "outputs/backtest13_h2015.csv.gz", parse_dates=["cutoff", "date"], usecols=KEYS + ["p50_prophet"])
    bt = bt.merge(h.rename(columns={"p50_prophet": "p50_h2015"}), on=KEYS, how="left", validate="1:1")
    assert bt.p50_h2015.notna().all(), "the 2015-history run does not cover every row"
    opened = opened_dates(read_train())
    keep = (bt.cutoff - bt.store_nbr.map(opened)).dt.days >= MIN_HISTORY
    return bt, keep


COLS = {"p": "p50_prophet", "g": "p50_gbm", "t": "p50_gbm_tuned", "f": "p50_tft", "w": "weekday_mean", "h": "p50_h2015"}  # w = the reference


def block(d):
    """The sums of one block of rows (scores as metrics.py score() defines them, kept as sums so any selection can be re-added)."""
    y, w = d.sales.values, d.weekday_mean.values
    busy, fresh, sold = d.busy.values, d.fresh.values, y > 0
    surge = busy & (y >= SURGE * w)
    m = {}
    for k, c in COLS.items():
        f = d[c].values
        e = f - y
        a = {"e": round(float(e.sum()), 2), "ae": round(float(np.abs(e).sum()), 2), "se": round(float((e * e).sum()), 2),
             "ape": round(float((np.abs(e)[sold] / y[sold]).sum()), 4), "sle": round(float(((np.log1p(f) - np.log1p(y)) ** 2).sum()), 4)}
        flag = busy & (f >= SURGE * w)
        cov = int((sold & (d[f"p10_{TAGS[k]}"].values <= y) & (y <= d[f"p90_{TAGS[k]}"].values)).sum()) if k in TAGS else None
        m[k] = [a["e"], a["ae"], a["se"], a["ape"], a["sle"], None if k == "w" else int(flag.sum()), None if k == "w" else int((flag & surge).sum()), cov,
                round(float(np.clip(e, 0, None)[fresh].sum()), 2), round(float(np.clip(-e, 0, None)[fresh].sum()), 2)]
    return {"n": len(d), "ns": int(sold.sum()), "y": round(float(y.sum()), 2), "y2": round(float((y * y).sum()), 2), "sr": int(busy.sum()), "su": int(surge.sum()),
            "fy": round(float(y[fresh].sum()), 2), "m": m}


def pack(d, cutoffs, dates, totals=True):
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
    out["q"] = [block(d[d.cutoff.isin(cutoffs[:13])]), block(d[d.cutoff == cutoffs[13]])]  # [13 periods pooled, final test]
    if totals:
        out["qp"] = [block(d[d.cutoff == c]) for c in cutoffs]  # one block per period (the 13 and the final test)
    else:  # a single series: the page computes the period sums from the daily arrays (rounded to 0.1), so the exact 13-period mean WAPE is packed
        w = {k: [a / s for a, s in zip(v[:13], out["ss"][:13]) if s > 0] for k, v in out["ae"].items()}
        out["wm"] = {k: round(float(np.mean(v)), 5) if v else None for k, v in w.items()}
        del out["ae"], out["ss"]
    return out


def prep(bt):
    """Helper columns for block(): busy series rows (can have a surge) and rows of fresh families."""
    fresh = set(json.load(open(ROOT / "outputs/series_gbm.json"))["fresh"])
    return bt.assign(busy=(bt.level >= MIN_LEVEL) & (bt.weekday_mean > 0), fresh=bt.family.isin(fresh))


def extras(d, cutoffs):
    """Per period of one series: [busy bitmask of the 28 days, range hits per model] or None when the series does not count."""
    out = []
    for c in cutoffs:
        r = d[(d.cutoff == c) & d.ok].sort_values("date")
        if r.empty:
            out.append(None)
            continue
        y = r.sales.values
        mask = sum(1 << j for j, b in enumerate(r.busy.values) if b)
        out.append([int(mask), {k: int(((y > 0) & (r[f"p10_{t}"].values <= y) & (y <= r[f"p90_{t}"].values)).sum()) for k, t in TAGS.items()}])
    return out


def build_data(bt, keep):
    bt = prep(bt)
    cutoffs = sorted(bt.cutoff.unique())
    dates = sorted(bt.date.unique())
    assert len(dates) == 392 and len(cutoffs) == 14
    scored = bt[keep]
    series = {}
    for (s, f), d in bt.groupby(["store_nbr", "family"]):  # individual series: show everything, score only the periods that count
        dk = d.assign(ok=keep[d.index])
        p = pack(dk[dk.ok], cutoffs, dates, totals=False)
        p["x"] = extras(dk, cutoffs)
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
    train = read_train()
    for k, w in histories(train).items():
        series[k]["hw"] = w
    opened = opened_dates(train)
    return {"dates": [str(pd.Timestamp(x).date()) for x in dates], "cutoffs": [str(pd.Timestamp(c).date()) for c in cutoffs],
            "prices": {"gain": GAIN, "cost": COST},
            "K": {"surge": SURGE, "min_level": MIN_LEVEL, "gain": GAIN, "cost": COST, "hist_days": HIST_DAYS, "h2015": H2015, "hist0": HIST0,
                  "min_history": MIN_HISTORY},
            "opened": {str(s): str(pd.Timestamp(v).date()) for s, v in opened.items()}, "series": series}


def wape(ae, ss):
    return ae / ss if ss > 0 else None


def compare(q, k, pub):
    """Scores of model k from the sums of block q against the published ones: {name: difference} (shares relative above 1; counts must be equal).
    Names missing in pub (the weekday average has no alarm scores) are skipped."""
    e, ae, se, ape, sle, fl, hit, cov, fo, fs = q["m"][k]
    n, y = q["n"], q["y"]
    mine = {"Bias": e / y, "WAPE": ae / y, "MAE": ae / n, "RMSE": (se / n) ** .5, "MAPE": ape / q["ns"], "RMSLE": (sle / n) ** .5,
            "R2": 1 - se / (q["y2"] - y * y / n), "fresh_over": fo / q["fy"], "fresh_short": fs / q["fy"]}
    if k != "w":
        mine |= {"precision": hit / fl, "recall": hit / q["su"], "accuracy": (q["sr"] - fl - q["su"] + 2 * hit) / q["sr"], "F1": 2 * hit / (fl + q["su"])}
    if k in TAGS:
        mine["coverage_sold"] = cov / q["ns"]
    out = {name: abs(v - pub[name]) / max(1, abs(pub[name])) for name, v in mine.items() if name in pub}
    if k != "w":
        assert (fl, hit) == (pub["flagged"], pub["hits"]), f"flagged/hits {fl}/{hit} vs metrics.json {pub['flagged']}/{pub['hits']}"
    return out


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
    big = (0.0, "")
    for bi, key in enumerate(["cv", "test"]):
        q = t["q"][bi]
        for k, label in [*((k, v[1]) for k, v in MODELS.items()), ("w", "Weekday mean")]:
            pub = m[key][label]
            for name, diff in compare(q, k, pub).items():
                if diff > big[0]:
                    big = (diff, f"{key} {label} {name}")
                assert diff < TOLERANCE, f"{key} {label} {name}: page sums differ from metrics.json by {diff:.5f}"
        ex = m[key]["extra"]
        assert (q["su"], q["sr"], q["n"]) == (ex["surges"], ex["surge_rows"], ex["rows"]), f"{key}: surges/surge rows/rows differ from metrics.json"
    win = (0.0, "")
    for i, c in enumerate(data["cutoffs"]):
        q = t["qp"][i]
        for k, label in [*((k, v[1]) for k, v in MODELS.items()), ("w", "Weekday mean")]:
            for name, diff in compare(q, k, m["windows"][c][label]).items():
                if diff > win[0]:
                    win = (diff, f"{c} {label} {name}")
                assert diff < TOLERANCE, f"window {c} {label} {name}: page sums differ from metrics.json by {diff:.5f}"
        ex = m["windows"][c]["extra"]
        assert (q["su"], q["sr"], q["n"]) == (ex["surges"], ex["surge_rows"], ex["rows"]), f"window {c}: surges/surge rows/rows differ from metrics.json"
    return rows, worst, big, win


def model_results(bt, keep):
    """The results table and the produce sentence of the box "About the models", from the scored rows (young-store rule)."""
    d = bt[keep]
    names = {"p": "Prophet", "g": "Gradient boosting", "t": "Gradient boosting tuned", "f": "TFT (default settings, not tuned)", "w": "Weekday average (reference)",
             "h": "Prophet without the early near-empty months"}
    ss = d.groupby("cutoff").sales.sum()
    wape = pd.DataFrame({k: (d[c] - d.sales).abs().groupby(d.cutoff).sum() / ss for k, c in COLS.items()})
    cv, test = wape.iloc[:13], wape.iloc[13]
    in_cv = d.cutoff.isin(cv.index)
    wins = cv[list(MODELS)].idxmin(axis=1).value_counts()
    pct = lambda v: f"{100 * v:.1f}%"
    rows = ""
    for k, name in names.items():
        bias = (d.loc[in_cv, COLS[k]] - d.loc[in_cv, "sales"]).sum() / d.loc[in_cv, "sales"].sum()
        won = f"{wins.get(k, 0)} of 13" if k in MODELS else "not ranked"
        rows += (f"<tr><td>{name}</td><td>{pct(cv[k].mean())}</td><td>{pct(cv[k].median())}</td>"
                 f"<td>{pct(cv[k].max())} ({cv[k].idxmax():%-d %b %Y})</td><td>{100 * bias:+.1f}%</td><td>{won}</td><td>{pct(test[k])}</td></tr>")
    table = ("<div class='scroll'><table><tr><th>Model</th><th>Mean of 13 periods</th><th>Middle period (median)</th><th>Worst period (its first day)</th>"
             "<th>Bias over the 13 periods</th><th>Periods won</th><th>Final test</th></tr>" + rows + "</table></div>")
    cvd = d[in_cv]
    extra = ((cvd.p50_prophet - cvd.sales).abs() - (cvd.p50_h2015 - cvd.sales).abs()).groupby(cvd.family).sum()
    first = d[(d.cutoff == cv.index[0]) & (d.family == "PRODUCE")]
    produce = (f"Fresh produce alone carries {100 * extra['PRODUCE'] / extra.sum():.0f}% of the extra absolute error of Prophet with the sliding history "
               f"over the 13 periods. In the first period Prophet forecast {first.p50_prophet.sum() / first.sales.sum():.0f} times the produce that was sold; "
               f"without the early near-empty months the factor is {first.p50_h2015.sum() / first.sales.sum():.2f}.")
    return table, produce


def main():
    bt, keep = load()
    data = build_data(bt, keep)
    results_table, produce_sentence = model_results(bt, keep)
    rows, worst, big, win = check_against_metrics(data)
    for r in rows:
        print(f"{r[0]:24s} 13-period mean {r[1]:.5f} (published {r[2]:.5f})   final test {r[3]:.5f} (published {r[4]:.5f})")
    print(f"largest per-period difference from metrics.json: {worst:.6f}")
    print(f"surges in the 13 periods: {data['series']['all|all']['q'][0]['su']} (published {json.load(open(HERE / 'metrics.json'))['cv']['extra']['surges']})")
    print(f"largest score difference from metrics.json: {big[0]:.6f} ({big[1]})")
    print(f"largest per-window score difference from metrics.json: {win[0]:.6f} ({win[1]})")
    payload = json.dumps(data, separators=(",", ":"))
    tpl = guide.fill((HERE / "explorer13_template.html").read_text(), "explorer", {k: label for k, (_, label) in MODELS.items()})
    html = (tpl.replace("/*__CSS_VARS__*/", theme.css_vars()).replace("/*__NAV_CSS__*/", theme.NAV_CSS)
            .replace("/*__FOLD_CSS__*/", theme.FOLD_CSS).replace("<!--__NAV__-->", theme.nav_html("explorer13"))
            .replace("/*__COLOURS__*/", json.dumps(theme.MODEL_COLOURS)).replace("/*__DATA__*/", "const DATA=" + payload + ";")
            .replace("<!--__MODEL_RESULTS__-->", results_table).replace("<!--__PRODUCE__-->", produce_sentence))
    assert "<!--__" not in html and "/*__" not in html, "a placeholder of the template was not filled"
    OUT.write_text(html)
    mb = OUT.stat().st_size / 1e6
    print(f"{OUT.name}: {mb:.1f} MB, {len(data['series'])} series and totals")
    assert mb < MAX_MB, f"file is {mb:.1f} MB, limit {MAX_MB} MB"


if __name__ == "__main__":
    main()
