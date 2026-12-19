"""Save the real 28-day forecasts of both sales models for three cross-validation windows and the test. From the project root:
    uv run python metrics/backtest.py
Runs the models of both notebooks. Each window is fitted only on the days before it. Writes outputs/backtest.csv.gz."""
import json
from pathlib import Path

import pandas as pd

here = Path(__file__).parent
KEYS = ["cutoff", "date", "store_nbr", "family"]

def run(notebook, cells):
    source = json.loads(next(here.parent.glob(f"**/{notebook}")).read_text())["cells"]
    space = {"__name__": "__main__", "display": print}
    for i in cells:
        exec("".join(source[i]["source"]), space)
    return space

prophet = run("case_study.ipynb", (2, 17, 19))                  # data, inputs, model
gbm = run("extras/gradient_boosting.ipynb", (2, 4, 6))
cutoffs = [prophet["LAST"] - pd.Timedelta(days=28 * k - 1) for k in (4, 3, 2, 1)]
p = pd.concat([prophet["backtest"](c)[0] for c in cutoffs])
g = pd.concat([gbm["backtest"](c)[0] for c in cutoffs])
out = p[KEYS + ["sales", "last_week", "weekday_mean", "level", "p10", "p50", "p90"]].merge(g[KEYS + ["p50"]], on=KEYS, suffixes=("_prophet", "_gbm"), validate="1:1")
out = out.rename(columns={"p10": "p10_prophet", "p90": "p90_prophet"})
assert len(out) == 4 * 49_896 and out.notna().all().all()

# Must agree with the published study, window by window
for col, file, label in [("p50_prophet", "prophet", "Prophet"), ("p50_gbm", "gbm", "Gradient boosting"), ("weekday_mean", "prophet", "4-week weekday mean")]:
    ref = next(r for r in json.load(open(f"outputs/{file}.json"))["per_window"] if r["model"] == label)
    for c, w in out.groupby("cutoff"):
        wape = (w[col] - w.sales).abs().sum() / w.sales.sum()
        print(f"{label:20} {c.date()} WAPE {wape:.4f} published {ref[f'daily {c.date()}']:.4f}")
        assert abs(wape - ref[f"daily {c.date()}"]) < 0.0005
out.to_csv("outputs/backtest.csv.gz", index=False)
