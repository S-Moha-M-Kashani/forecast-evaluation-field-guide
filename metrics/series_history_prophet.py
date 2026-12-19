"""Prophet's fit and 80% range for every day of its training history, for every series and total.

Same Prophet setup as the final test in case_study.ipynb (fit on 2015-06-01 .. 2017-07-18), but predicted over the
whole history so a page can draw it. One file per store key (1..54 and all) in series_data/history/prophet/.

Run:  uv run python metrics/series_history_prophet.py [--check]
(--check only fits ~30 series on the last 84 days and compares them with series_data/prophet.js)
"""
import json, logging, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from prophet import Prophet

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = Path(__file__).resolve().parent / "series_data" / "history" / "prophet"
TEST_CUT = pd.Timestamp("2017-07-19")  # the test starts here; the history ends the day before
H = 28

train = pd.read_csv(DATA / "train.csv", parse_dates=["date"])
test = pd.read_csv(DATA / "test.csv", parse_dates=["date"])
stores = pd.read_csv(DATA / "stores.csv")
holidays = pd.read_csv(DATA / "holidays_events.csv", parse_dates=["date"])
LAST = train.date.max()

# Wide tables, exactly as in the notebook
calendar = pd.date_range("2015-06-01", LAST + pd.Timedelta(days=H))
sales = train.pivot_table(index="date", columns=["store_nbr", "family"], values="sales").reindex(calendar)
promo = pd.concat([train, test]).pivot_table(index="date", columns=["store_nbr", "family"], values="onpromotion").reindex(calendar)
promo = promo.fillna(promo.shift(H).rolling(28, min_periods=1).mean())
month_start = (calendar.day <= 4).astype(int)
store_open = sales.T.groupby(level="store_nbr").sum().T > 0
quake = calendar.to_series().between("2016-04-16", "2016-04-24").to_numpy()

celebrated = holidays[~holidays.transferred & (holidays.type != "Work Day") & ~holidays.description.str.startswith("Terremoto")]
def store_holidays(store):
    info = stores.set_index("store_nbr").loc[store]
    hit = (celebrated.locale == "National") | (celebrated.locale_name == info.state) | (celebrated.locale_name == info.city)
    return celebrated[hit][["date", "description"]].drop_duplicates().rename(columns={"date": "ds", "description": "holiday"})
holiday_tables = {s: store_holidays(s) for s in stores.store_nbr}
national = celebrated[celebrated.locale == "National"][["date", "description"]].drop_duplicates().rename(columns={"date": "ds", "description": "holiday"})

# Totals, as in the notebook
store_of, family_of = sales.columns.get_level_values(0), sales.columns.get_level_values(1)
totals = {("all", "all"): sales.columns,
          **{("all", f): sales.columns[family_of == f] for f in sorted(family_of.unique())},
          **{(s, "all"): sales.columns[store_of == s] for s in sorted(store_of.unique())}}
total_sales = pd.DataFrame({k: sales[cols].sum(axis=1, min_count=1) for k, cols in totals.items()})
total_promo = pd.DataFrame({k: promo[cols].sum(axis=1) for k, cols in totals.items()})
total_holidays = lambda store: national if store == "all" else holiday_tables[store]


def fit_range(y, p, hist, table, first_day):
    """Fit on the rows in `hist`; return fit, low, high (units, clipped at 0) from first_day to the day before the test."""
    if y[hist][-56:].sum() == 0:
        return None  # no sales in the last 8 weeks: no model
    logging.getLogger("cmdstanpy").disabled = True
    np.random.seed(0)  # the same uncertainty samples on every run
    frame = pd.DataFrame({"ds": calendar, "y": np.log1p(y), "onpromotion": np.log1p(p), "month_start": month_start})
    m = Prophet(holidays=table, interval_width=0.8, uncertainty_samples=300)
    m.add_regressor("onpromotion")
    m.add_regressor("month_start")
    m.fit(frame[hist])
    shown = frame[(frame.ds >= first_day) & (frame.ds < TEST_CUT)]
    pred = m.predict(shown)[["yhat", "yhat_lower", "yhat_upper"]].to_numpy()
    return np.expm1(pred).clip(0).T  # 3 × days


def job(key, first_day):
    store, family = key
    if key in totals:
        y, p, table = total_sales[key].to_numpy(), total_promo[key].to_numpy(), total_holidays(store)
        is_open = store_open[store].to_numpy() if store != "all" else np.nan_to_num(y) > 0
    else:
        y, p, table, is_open = sales[key].to_numpy(), promo[key].to_numpy(), holiday_tables[store], store_open[store].to_numpy()
    hist = (calendar < TEST_CUT) & ~quake & is_open
    return key, fit_range(y, p, hist, table, first_day)


def start_of(store):
    """First day a store sold anything (2015-06-01 for the all-stores totals)."""
    return calendar[0] if store == "all" else calendar[store_open[store].to_numpy()][0]


def fmt(a):
    return None if np.isnan(a) else (round(float(a), 1) if a < 100 else int(round(float(a))))


def check():
    """Last 84 days of the new fit against the saved page data (first t0 values of each 'model')."""
    txt = (Path(__file__).resolve().parent / "series_data" / "prophet.js").read_text()
    saved = json.loads(txt[txt.index("]=") + 2:].rstrip().rstrip(";"))
    t0 = saved["days"].index(saved["test_start"])
    first = TEST_CUT - pd.Timedelta(days=84)
    pick = [(44, "PRODUCE"), ("all", "all"), (1, "all"), ("all", "PRODUCE")]
    rng = np.random.default_rng(1)
    cols = list(sales.columns)
    pick += [cols[i] for i in rng.choice(len(cols), 26, replace=False)]
    res = Parallel(n_jobs=6)(delayed(job)(k, first) for k in pick)
    rel = []
    for (k, r) in res:
        e = saved["series"].get(f"{k[0]}|{k[1]}")
        if r is None or e is None or "model" not in e:
            print(k, "no model"); continue
        old = np.array([np.nan if v is None else v for v in e["model"][:t0]], float)
        d = np.abs(r[0] - old) / np.maximum(old, 1)
        rel.append(np.nanmean(d)); print(k, f"mean rel diff {np.nanmean(d):.4f}  max {np.nanmax(d):.4f}")
    print(f"median of mean rel diff {np.median(rel):.4f}, max {np.max(rel):.4f}")


def main():
    t = time.time()
    keys = [*sales.columns, *totals]
    first = {s: start_of(s) for s in [*stores.store_nbr, "all"]}
    res = Parallel(n_jobs=6, verbose=5)(delayed(job)(k, first[k[0]]) for k in keys)
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for store in [*stores.store_nbr, "all"]:
        days = pd.date_range(first[store], TEST_CUT - pd.Timedelta(days=1))
        body = {}
        for k, r in res:
            if k[0] != store or r is None:
                continue
            fam = k[1]
            body[fam] = {"fit": [fmt(v) for v in r[0]], "lo": [fmt(v) for v in r[1]], "hi": [fmt(v) for v in r[2]]}
            n += 1
        doc = {"start": f"{days[0]:%Y-%m-%d}", "end": f"{days[-1]:%Y-%m-%d}", "series": body}
        (OUT / f"{store}.js").write_text(
            'window.SERIES_HISTORY=window.SERIES_HISTORY||{};window.SERIES_HISTORY["prophet|%s"]=%s;' % (store, json.dumps(doc, separators=(",", ":"))))
    print(f"{n} series/totals written in {time.time() - t:.0f} s")


if __name__ == "__main__":
    check() if "--check" in sys.argv else main()
