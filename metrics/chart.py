"""Draw metrics-winners.png from metrics.json: uv run python publication/metrics-post/chart.py"""
import json, statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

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

fig, ax = plt.subplots(figsize=(10.8, 11.4), dpi=150)
fig.subplots_adjust(left=0.05, right=0.95, top=0.86, bottom=0.11)
for i, (key, label, fmt, lower) in enumerate(ROWS):
    sa, sb = scores("Prophet", key), scores("Gradient boosting", key)
    a, b = statistics.mean(sa), statistics.mean(sb)
    prophet_wins = (a < b) == lower
    assert prophet_wins == ((m["test"]["Prophet"][key] < m["test"]["Gradient boosting"][key]) == lower)  # the footnote says so
    win, lose = (a, b) if prophet_wins else (b, a)
    gain = abs(win - lose) / lose * 100
    err = (statistics.stdev(sa) ** 2 + statistics.stdev(sb) ** 2) ** .5 / lose * 100  # error propagation: sigma_delta = sqrt(sdA^2 + sdB^2), as % of the loser
    sure = gain >= 2 * err  # reliable when the gap is at least twice its uncertainty
    side = -1 if prophet_wins else 1
    color = BLUE if prophet_wins else ORANGE
    x = side * gain
    ax.plot([x - err, x + err], [i, i], color=color, lw=2.2, alpha=0.45, solid_capstyle="butt")  # the gap ± its uncertainty
    ax.plot([x - err, x - err], [i - 0.07, i + 0.07], color=color, lw=2.2, alpha=0.45)
    ax.plot([x + err, x + err], [i - 0.07, i + 0.07], color=color, lw=2.2, alpha=0.45)
    ax.plot([x], [i], "o", color=color, ms=13, zorder=3)
    name, question = label.split(" · ")
    ax.add_patch(FancyBboxPatch((-95, i - 0.42), 186, 0.82, boxstyle="round,pad=0,rounding_size=1.5", fc="none", ec="#d0d0d0", lw=1.2, mutation_aspect=0.05))
    ax.text(-99.5, i - 0.09, name, ha="center", va="center", rotation=90, fontsize=15, color=INK, fontweight="bold")
    d, sd = abs(a - b), (statistics.stdev(sa) ** 2 + statistics.stdev(sb) ** 2) ** .5  # absolute gap and its error propagation
    gap = f"{d * 100:.1f} ± {sd * 100:.1f} points" if fmt is pct else f"{d:.1f} ± {sd:.1f} units" if fmt is units else f"{d:.3f} ± {sd:.3f}"
    ax.text(x, i - 0.2, f"{'Prophet' if prophet_wins else 'Gradient boosting'} {gap} better", ha="center", va="center", fontsize=14, color=color, fontweight="bold", bbox=dict(fc="white", ec="none", pad=1.5))
    ax.text(x, i + 0.25, "✓ reliable" if sure else "✗ not reliable", ha="center", va="center", fontsize=16, fontweight="bold", color="#1a7f37" if sure else "#d1242f", bbox=dict(fc="white", ec="none", pad=1.5))
    ax.text(-92, i, f"{fmt(a)} ± {fmt(statistics.stdev(sa))}", ha="left", va="center", fontsize=15, color=INK if prophet_wins else MUTED, fontweight="bold" if prophet_wins else "normal")
    ax.text(90, i, f"{fmt(b)} ± {fmt(statistics.stdev(sb))}", ha="right", va="center", fontsize=15, color=MUTED if prophet_wins else INK, fontweight="normal" if prophet_wins else "bold")
for x, ha, name, c in [(-92, "left", "Prophet", BLUE), (90, "right", "Gradient boosting", ORANGE)]:
    ax.plot([x + (0.6 if ha == "left" else -0.6)], [-1], "s", color=c, ms=10)
    ax.text(x + (2 if ha == "left" else -2), -1, name, ha=ha, va="center", fontsize=16, color=INK, fontweight="bold")
ax.axvline(0, ymin=0.03, ymax=0.88, color="#cccccc", lw=1, zorder=0)
ax.text(0, -0.62, "no difference", ha="center", va="bottom", fontsize=13, color=MUTED, style="italic")
ax.text(0, -0.55, "▼", ha="center", va="top", fontsize=9, color="#bbbbbb")
ax.set(xlim=(-102, 92), ylim=(len(ROWS) - 0.5, -1.4)); ax.axis("off")
fig.text(0.05, 0.93, "Same forecasts, different winners", fontsize=26, fontweight="bold", color=INK)
fig.text(0.05, 0.875, "The dot shows who wins and by how much. The line shows the uncertainty (±).", fontsize=15, color=MUTED)
fig.text(0.05, 0.03, "WAPE: units missed per 100 sold · RMSE: big misses count extra · MAPE: average % miss per row\n"
         "RMSLE: relative miss, small sellers count · Precision: are the surge alarms right? · Recall: how many surges are caught?\n"
         "Average ± spread over three 28-day test periods (Apr–Jul 2017), 1,782 series. Gap ± = √(σA² + σB²). Reliable = gap at least twice the ±.", fontsize=11, color=MUTED)
fig.savefig(here / "metrics-winners.png", facecolor="white")
