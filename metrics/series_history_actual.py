"""Real sales for the whole history of the Model exploration page: one file per store in series_data/history/actual/.

Each file holds the units sold per day for every family of the store and for its total ("all"); the file "all"
holds every family summed over all stores and the grand total. Days run from START to the day before the test.
Run from the project root:  uv run python metrics/series_history_actual.py [START]
"""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
START = pd.Timestamp(sys.argv[1] if len(sys.argv) > 1 else "2015-03-04")  # the earliest training day of the three models (the TFT)
END = pd.Timestamp("2017-07-18")  # the last day before the test
OUT = HERE / "series_data/history/actual"

days = pd.date_range(START, END)
train = pd.read_csv(ROOT / "data/train.csv", usecols=["date", "store_nbr", "family", "sales"], parse_dates=["date"])
train = train[train.date.between(START, END)]
wide = train.pivot_table(index="date", columns=["store_nbr", "family"], values="sales", aggfunc="sum").reindex(days)  # missing days stay empty


def num(values):
    """Daily values for the page: one decimal below 100, whole numbers from 100 up, null for a day without data."""
    return [None if pd.isna(v) else (round(float(v), 1) if v < 100 else int(round(v))) for v in values]


def write(key, series):
    text = json.dumps({"start": START.strftime("%Y-%m-%d"), "end": END.strftime("%Y-%m-%d"), "series": series}, separators=(",", ":"))
    (OUT / f"{key}.js").write_text(f'window.SERIES_HISTORY=window.SERIES_HISTORY||{{}};window.SERIES_HISTORY["actual|{key}"]={text};\n')


OUT.mkdir(parents=True, exist_ok=True)
total = lambda frame: frame.sum(axis=1, min_count=1)  # a day counts as empty only when every column is empty
for store in sorted(wide.columns.get_level_values(0).unique()):
    part = wide[store]
    write(str(store), {**{f: num(part[f]) for f in part.columns}, "all": num(total(part))})
by_family = wide.T.groupby(level="family").sum(min_count=1).T
write("all", {**{f: num(by_family[f]) for f in by_family.columns}, "all": num(total(wide))})
print(f"{len(list(OUT.glob('*.js')))} files, {sum(p.stat().st_size for p in OUT.glob('*.js')) / 1e6:.1f} MB, {START.date()} to {END.date()}")
