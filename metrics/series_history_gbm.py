"""Gradient boosting's in-sample fit with its 80% range, for every training day of every series.

Reproduces the final-test model of docs/case_study/extras/gradient_boosting/forecast_gradient_boosting.ipynb
(default settings, trained before 2017-07-19) and writes one file per store:
series_data/history/gradient-boosting/<store>.js (and all.js for totals).

Run: uv run python metrics/series_history_gbm.py
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

t_start = time.time()
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTDIR = Path(__file__).resolve().parent / "series_data" / "history" / "gradient-boosting"
H = 28

train = pd.read_csv(DATA / "train.csv", parse_dates=["date"], usecols=["date", "store_nbr", "family", "sales", "onpromotion"])
test = pd.read_csv(DATA / "test.csv", parse_dates=["date"])
stores = pd.read_csv(DATA / "stores.csv")
holidays = pd.read_csv(DATA / "holidays_events.csv", parse_dates=["date"])
LAST = train.date.max()

# ---- features: copied from the notebook (cell 4) ----
calendar = pd.date_range("2015-01-01", LAST + pd.Timedelta(days=H))
sales = train.pivot_table(index="date", columns=["store_nbr", "family"], values="sales").reindex(calendar)
sales.loc[sales.index <= LAST] = sales.loc[sales.index <= LAST].fillna(0)  # 25 Dec: stores closed, 0 sold
promo = pd.concat([train, test]).pivot_table(index="date", columns=["store_nbr", "family"], values="onpromotion").reindex(calendar)
promo = promo.fillna(promo.shift(H).rolling(28, min_periods=1).mean())

lagged = sales.shift(H)
frames = {
    "sales": sales, "onpromotion": promo,
    "lag28": lagged, "lag35": sales.shift(35), "lag42": sales.shift(42), "lag49": sales.shift(49),
    "mean7": lagged.rolling(7).mean(), "mean28": lagged.rolling(28).mean(), "mean91": lagged.rolling(91).mean(),
    "zero28": lagged.eq(0).rolling(28).mean(), "promo28": promo.shift(H).rolling(28).mean(),
}
n_dates, n_series = sales.shape
df = pd.DataFrame({
    "date": np.repeat(sales.index.values, n_series),
    "store_nbr": np.tile(sales.columns.get_level_values(0), n_dates),
    "family": np.tile(sales.columns.get_level_values(1), n_dates),
    **{name: frame.to_numpy().ravel() for name, frame in frames.items()},
})
del frames, lagged
df = df[df.date >= "2015-06-01"].merge(stores[["store_nbr", "city", "state", "type", "cluster"]], on="store_nbr")

celebrated = holidays[~holidays.transferred & (holidays.type != "Work Day")]
local = pd.concat([
    celebrated[celebrated.locale == "Regional"].merge(stores, left_on="locale_name", right_on="state"),
    celebrated[celebrated.locale == "Local"].merge(stores, left_on="locale_name", right_on="city"),
])
df["national_holiday"] = df.date.isin(celebrated[celebrated.locale == "National"].date).astype(int)
df["local_holiday"] = pd.MultiIndex.from_frame(df[["date", "store_nbr"]]).isin(
    pd.MultiIndex.from_frame(local[["date", "store_nbr"]])).astype(int)
df["dow"], df["dom"], df["month"] = df.date.dt.dayofweek, df.date.dt.day, df.date.dt.month
df["payday"] = ((df.dom == 15) | df.date.dt.is_month_end).astype(int)
df["dow_mean"] = df[["lag28", "lag35", "lag42", "lag49"]].mean(axis=1)
SALES_FEATURES = ["lag28", "lag35", "lag42", "lag49", "dow_mean", "mean7", "mean28", "mean91"]
df[SALES_FEATURES] = np.log1p(df[SALES_FEATURES])
for col in ["store_nbr", "family", "type", "cluster"]:
    df[col + "_cat"] = df[col].astype("category")

store_day = train.groupby(["date", "store_nbr"]).sales.sum()
open_days = store_day[store_day > 0].index
df["usable"] = pd.MultiIndex.from_frame(df[["date", "store_nbr"]]).isin(open_days) \
    & ~df.date.between("2016-04-16", "2016-05-31") & df.lag49.notna()

FEATURES = ["store_nbr_cat", "family_cat", "type_cat", "cluster_cat", "dow", "dom", "month", "payday",
            "national_holiday", "local_holiday", "onpromotion", "promo28", "zero28", *SALES_FEATURES]

# ---- three fits on the rows before the test cutoff (notebook: cutoffs[-1] = LAST - 27 days) ----
cutoff = LAST - pd.Timedelta(days=H - 1)
rows = df[(df.date < cutoff) & df.usable]
START, END = rows.date.min(), cutoff - pd.Timedelta(days=1)
days = pd.date_range(START, END)
print("training days", START.date(), "to", END.date(), f"{len(rows):,} rows")
pred = df[(df.date >= START) & (df.date <= END)]  # predict every day, usable or not
pred_idx = pd.MultiIndex.from_arrays([pred.date, pred.store_nbr, pred.family])
model = HistGradientBoostingRegressor(loss="quantile", quantile=0.5, max_iter=300, learning_rate=0.1,
                                      max_leaf_nodes=63, min_samples_leaf=50,
                                      categorical_features="from_dtype", random_state=0)
model.fit(rows[FEATURES], np.log1p(rows.sales))
p50_log = pd.Series(model.predict(pred[FEATURES]), index=pred_idx)
print(f"median fitted, {time.time() - t_start:.0f}s")

# The 80% range as in the notebook: no extra models, but the 10% and 90% levels of the log errors around the median,
# by sales volume. The notebook takes them from earlier test periods; on training days they come from the training errors.
level = rows[rows.date > END - pd.Timedelta(days=28)].groupby(["store_nbr", "family"]).sales.mean()  # units a day before the cutoff
volume = pd.cut(level, [-np.inf, 1, 10, 100, np.inf], labels=["<1 / day", "1–10", "10–100", ">100"])
fit_rows = pd.Series(model.predict(rows[FEATURES]), index=pd.MultiIndex.from_arrays([rows.store_nbr, rows.family]))
err = np.log1p(rows.sales.to_numpy()) - fit_rows.to_numpy()
bands = pd.Series(err).groupby(volume.reindex(fit_rows.index).to_numpy(), observed=True).quantile([0.1, 0.9]).unstack()
print("log-error levels by volume (training days):", bands.round(3).to_dict("index"))
q = bands.reindex(volume.reindex(pd.MultiIndex.from_arrays([pred.store_nbr, pred.family])).to_numpy()).to_numpy()
out = {0.5: np.expm1(p50_log).clip(0), 0.1: np.expm1(p50_log + q[:, 0]).clip(0), 0.9: np.expm1(p50_log + q[:, 1]).clip(0)}
cube = {k: s.unstack(["store_nbr", "family"]).reindex(days) for k, s in out.items()}  # days x series
del df, rows, pred


def fmt(x):
    return None if not np.isfinite(x) else (round(float(x), 1) if x < 100 else int(round(x)))


def arr(values):
    return [fmt(v) for v in values]


def entry(fit, lo=None, hi=None):
    n = len(fit)
    return {"fit": arr(fit), "lo": arr(lo) if lo is not None else [None] * n,
            "hi": arr(hi) if hi is not None else [None] * n}


p10, p50, p90 = cube[0.1], cube[0.5], cube[0.9]
files = {}
for s in sorted(p50.columns.get_level_values(0).unique()):
    cols = p50[s]
    series = {f: entry(p50[(s, f)].to_numpy(), p10[(s, f)].to_numpy(), p90[(s, f)].to_numpy()) for f in cols.columns}
    series["all"] = entry(cols.sum(axis=1).to_numpy())
    files[str(s)] = series
fam_tot = p50.T.groupby(level=1).sum().T
series = {f: entry(fam_tot[f].to_numpy()) for f in fam_tot.columns}
series["all"] = entry(p50.sum(axis=1).to_numpy())
files["all"] = series

OUTDIR.mkdir(parents=True, exist_ok=True)
for key, series in files.items():
    body = {"start": str(START.date()), "end": str(END.date()), "series": series}
    (OUTDIR / f"{key}.js").write_text(
        'window.SERIES_HISTORY=window.SERIES_HISTORY||{};window.SERIES_HISTORY["gradient-boosting|%s"]=%s;\n'
        % (key, json.dumps(body, separators=(",", ":"))))

# ---- check against the fit saved on the page (first t0 days of each series' "model") ----
s = (OUTDIR.parent.parent / "gradient-boosting.js").read_text()
page = json.loads(s[s.index("]=") + 2:].rstrip().rstrip(";"))
t0 = page["days"].index(page["test_start"])
idx = {d: i for i, d in enumerate(days.strftime("%Y-%m-%d"))}
sel = [idx[d] for d in page["days"][:t0]]
rel = {}
for k, v in page["series"].items():
    if "|" not in k or k.endswith("|all") or k.startswith("all"):
        continue
    st, fam = k.split("|", 1)
    mine = p50[(int(st), fam)].to_numpy()[sel]
    saved = np.array(v["model"][:t0], float)
    ok = saved > 5
    if ok.any():
        rel[k] = np.median(np.abs(mine[ok] - saved[ok]) / saved[ok]), np.max(np.abs(mine[ok] - saved[ok]) / saved[ok])
med = np.array([r[0] for r in rel.values()]); mx = np.array([r[1] for r in rel.values()])
print(f"match over {len(rel)} series: median of medians {np.median(med):.4%}, worst median {med.max():.4%}, max {mx.max():.4%}")
for k in ("44|PRODUCE", "3|DAIRY"):
    print(k, rel.get(k))
print(f"done in {time.time() - t_start:.0f}s")
