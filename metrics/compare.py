"""Compact two-model comparison cards with error propagation, stacked one row per comparison. Called from build.py."""
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

here = Path(__file__).parent
INK, MUTED, GREEN, RED = "#191919", "#666666", "#1a7f37", "#d1242f"
plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]


def color(n):
    n = n.lower()
    return "#7a4cc2" if "classifier" in n else "#f47230" if "gradient" in n else "#8a8a8a" if "weekday" in n else "#257de0" if "middle" not in n else "#9cc3f0"


def short(n):
    return {"Gradient boosting": "GB", "gradient boosting": "GB", "Prophet at the cost level": "Prophet at cost level",
            "gradient boosting trained on the cost": "GB on cost", "Prophet's middle forecast": "Prophet middle"}.get(n, n)


LABEL = {"Prophet at the cost level": "Prophet at the\ncost level", "gradient boosting trained on the cost": "Gradient boosting\ntrained on the cost",
         "Prophet's middle forecast": "Prophet's middle\nforecast"}
mn = lambda t: t.replace("-", "−")


def row(fig, top, h, title, a, b, lower=True, scale=1, unit="", gap_unit="", dec=1, absval=False):
    """One comparison in the band [top - h, top] of the figure. a, b = (model, three cross-validation scores)."""
    (na, A), (nb, B) = a, b
    ma, mb = statistics.mean(A) * scale, statistics.mean(B) * scale
    sa, sb = statistics.stdev(A) * scale, statistics.stdev(B) * scale
    d, sd = abs(ma - mb), (sa ** 2 + sb ** 2) ** .5  # error propagation
    good = (lambda x: abs(x)) if absval else (lambda x: x)
    win = na if (good(ma) < good(mb)) == lower else nb
    nhi, nlo = (na, nb) if ma > mb else (nb, na)
    sure = d >= 2 * sd
    fig.text(0.015, top - 0.1 * h, title, fontsize=13, fontweight="bold", color=INK, va="center")
    ax = fig.add_axes([0.24, top - 0.84 * h, 0.46, 0.6 * h])
    for y, (n, m, s) in enumerate([(na, ma, sa), (nb, mb, sb)]):
        c = color(n)
        ax.barh(y, m, height=0.55, color=c, alpha=0.85)
        ax.errorbar(m, y, xerr=s, fmt="none", ecolor=INK, elinewidth=1.1, capsize=4)
        ax.axvline(m, color=c, ls="--", lw=1.3, zorder=0)
        ax.text(-0.015, y, LABEL.get(n, n[0].upper() + n[1:]), transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=11, color=c, fontweight="bold")
        span = max(abs(ma) + sa, abs(mb) + sb)
        ax.text(max(m + s, 0) + span * 0.05, y, mn(f"{m:,.{dec}f}{unit} ± {s:,.{dec}f}"), ha="left", va="center", fontsize=10.5, color=INK, bbox=dict(fc="white", ec="none", pad=0.8), zorder=5)
    lo = min(0, ma - sa, mb - sb) * 1.3
    ax.set(ylim=(1.5, -0.5), xlim=(lo, min(span * 1.5, 100 if unit == "%" else 1e12))); ax.set_yticks([])
    if lo < 0: ax.axvline(0, color="#999999", lw=0.8)
    for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9); ax.spines["bottom"].set_color("#cccccc")
    ax.xaxis.set_major_formatter(lambda v, _: mn(f"{v:,.{max(dec - 1, 0) if dec else 0}f}"))
    y0 = top - 0.88 * h
    fig.patches.append(FancyBboxPatch((0.745, y0), 0.235, 0.68 * h, boxstyle="round,pad=0.008,rounding_size=0.02", transform=fig.transFigure, fc="#f6f6f6", ec="#dddddd"))
    for k, (t, c, s, w) in enumerate([(gap_label(nhi, nlo), MUTED, 9.5, "normal"), (f"{d:,.{dec}f} ± {sd:,.{dec}f}{gap_unit}", INK, 12.5, "bold"),
                                      (f"{short(win)} ahead", color(win), 11, "bold"), ("✓ reliable" if sure else "✗ not reliable", GREEN if sure else RED, 11.5, "bold")]):
        fig.text(0.8625, y0 + 0.68 * h * (0.85 - 0.24 * k), t, ha="center", va="center", fontsize=s, color=c, fontweight=w)


def gap_label(hi, lo):
    t = f"Gap ({short(hi)} − {short(lo)})"
    return t if len(t) <= 30 else f"Gap ({short(hi)} −\n{short(lo)})"


def cards(name, rows):
    """Stack several comparisons in one image: rows = list of keyword dicts for row()."""
    n = len(rows)
    fig = plt.figure(figsize=(9, 2.4 * n), dpi=150)
    h = 1 / n
    for i, r in enumerate(rows):
        row(fig, 1 - i * h, h, **r)
    fig.savefig(here / f"{name}.png", facecolor="white")
    plt.close(fig)
