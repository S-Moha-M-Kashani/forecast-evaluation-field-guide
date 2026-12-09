"""Draw metrics-winners.png from metrics.json: uv run python metrics/chart.py"""
import json, statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).parent
m = json.loads((here / "metrics.json").read_text())
PERIODS = list(m["windows"])[:-1]  # the three cross-validation periods
scores = lambda model, key: [m["windows"][w][model][key] for w in PERIODS]
pct, units, dec = (lambda v: f"{v:.1%}"), (lambda v: f"{v:.1f}"), (lambda v: f"{v:.3f}")
ROWS = [("WAPE", "WAPE · units missed per 100 sold", pct, True), ("RMSE", "RMSE · big misses count extra", units, True),
        ("MAPE", "MAPE · average % miss per row", pct, True), ("RMSLE", "RMSLE · relative miss, small sellers count", dec, True),
        ("precision", "Precision · are the surge alarms right?", pct, False), ("recall", "Recall · how many surges are caught?", pct, False)]
INK, MUTED, BLUE, ORANGE = "#191919", "#666666", "#257de0", "#f47230"
plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]

fig, ax = plt.subplots(figsize=(10.8, 8.2), dpi=150)
fig.subplots_adjust(left=0.05, right=0.95, top=0.86, bottom=0.10)
for i, (key, label, fmt, lower) in enumerate(ROWS):
    sa, sb = scores("Prophet", key), scores("Gradient boosting", key)
    a, b = statistics.mean(sa), statistics.mean(sb)
    prophet_wins = (a < b) == lower
    assert prophet_wins == ((m["test"]["Prophet"][key] < m["test"]["Gradient boosting"][key]) == lower)  # the footnote says so
    win, lose = (a, b) if prophet_wins else (b, a)
    gain = abs(win - lose) / lose * 100
    side = -1 if prophet_wins else 1
    ax.barh(i, side * gain, height=0.34, color=BLUE if prophet_wins else ORANGE)
    ax.text(0, i - 0.36, label, ha="center", va="center", fontsize=12.5, color=INK, fontweight="bold", bbox=dict(fc="white", ec="none", pad=1.5))
    inside = gain > 30  # a long bar would run into the numbers at the edge, so its label goes inside
    ax.text(side * (gain - 0.7 if inside else gain + 0.7), i, f"{gain:.0f}% better", ha=("left" if prophet_wins else "right") if inside else ("right" if prophet_wins else "left"),
            va="center", fontsize=12, color="white" if inside else INK, fontweight="bold" if inside else "normal")
    ax.text(-60, i, f"{fmt(a)} ± {fmt(statistics.stdev(sa))}", ha="left", va="center", fontsize=12.5, color=INK if prophet_wins else MUTED, fontweight="bold" if prophet_wins else "normal")
    ax.text(60, i, f"{fmt(b)} ± {fmt(statistics.stdev(sb))}", ha="right", va="center", fontsize=12.5, color=MUTED if prophet_wins else INK, fontweight="normal" if prophet_wins else "bold")
for x, ha, name, c in [(-60, "left", "Prophet", BLUE), (60, "right", "Gradient boosting", ORANGE)]:
    ax.plot([x + (0.6 if ha == "left" else -0.6)], [-1], "s", color=c, ms=10)
    ax.text(x + (2 if ha == "left" else -2), -1, name, ha=ha, va="center", fontsize=14, color=INK, fontweight="bold")
ax.axvline(0, ymin=0.0, ymax=0.9, color="#cccccc", lw=1, zorder=0)
ax.set(xlim=(-60.5, 60.5), ylim=(len(ROWS) - 0.5, -1.4)); ax.axis("off")
fig.text(0.05, 0.93, "Same forecasts, different winners", fontsize=23, fontweight="bold", color=INK)
fig.text(0.05, 0.875, "Each bar points to the model that wins on that metric. Its length is the winner's lead over the other model.", fontsize=12.5, color=MUTED)
fig.text(0.05, 0.025, "Cross-validation: average ± spread (standard deviation) of three 28-day periods, 26 Apr – 18 Jul 2017,\n"
         "1,782 series, Kaggle Favorita data. The final test has the same winner on every row.\n"
         "Surge = 20%+ above the usual weekday, series selling 10+ units a day.\n"
         "For precision and recall higher is better; for the rest lower is better.", fontsize=10, color=MUTED)
fig.savefig(here / "metrics-winners.png", facecolor="white")
