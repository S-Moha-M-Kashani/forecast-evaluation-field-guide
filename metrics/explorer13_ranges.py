"""The 80% ranges (P10 to P90) of the test exploration, one file per store, loaded by the page only when that store is shown.

Writes series_data/ranges13/<store>.js:
  window.FX_RANGES=window.FX_RANGES||{};window.FX_RANGES["<store>"]={"<family>":{"p":[[p10 x 392],[p90 x 392]],"g":..,"t":..,"f":..,"h":..}};
Days follow DATA.dates of forecast_explorer.html (13 periods and the final test, 392 days); null where a series has no row.
Only single series get a range: a sum of P10s is not the P10 of a sum, so the totals have none. The weekday average has no range.
Rounding as in the page: whole numbers from 100 up, else one decimal. Run from the project root:
  uv run python metrics/explorer13_ranges.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "series_data" / "ranges13"
KEYS = ["cutoff", "date", "store_nbr", "family"]
TAGS = {"p": "prophet", "g": "gbm", "t": "gbm_tuned", "f": "tft"}


def rnd(v):
    return [None if np.isnan(x) else (int(round(x)) if x >= 100 else round(float(x), 1)) for x in v]


def main():
    cols = [f"p{q}_{t}" for t in TAGS.values() for q in (10, 90)]
    bt = pd.read_csv(ROOT / "outputs/backtest13.csv.gz", parse_dates=["cutoff", "date"], usecols=KEYS + cols)
    h = pd.read_csv(ROOT / "outputs/backtest13_h2015.csv.gz", parse_dates=["cutoff", "date"], usecols=KEYS + ["p10_prophet", "p90_prophet"])
    bt = bt.merge(h.rename(columns={"p10_prophet": "p10_h2015", "p90_prophet": "p90_h2015"}), on=KEYS, how="left", validate="1:1")
    tags = TAGS | {"h": "h2015"}
    dates = sorted(bt.date.unique())
    assert len(dates) == 392
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for s, d in bt.groupby("store_nbr"):
        fams = {}
        for f, r in d.groupby("family"):
            r = r.set_index("date").reindex(dates)
            fams[f] = {k: [rnd(r[f"p10_{t}"].values), rnd(r[f"p90_{t}"].values)] for k, t in tags.items()}
        body = json.dumps(fams, separators=(",", ":"))
        path = OUT / f"{s}.js"
        path.write_text(f'window.FX_RANGES=window.FX_RANGES||{{}};window.FX_RANGES["{s}"]={body};\n')
        total += path.stat().st_size
    print(f"{len(list(OUT.glob('*.js')))} files in {OUT.relative_to(ROOT)}, {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
