"""Compact two-model comparison cards, stacked one row per comparison. The verdict box reads the three chances from
significance.json (paired bootstrap over 13 periods and the series inside them, see significance.py). Called from build.py."""
import math
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

here = Path(__file__).parent
INK, MUTED, GREEN, RED = "#191919", "#666666", "#1a7f37", "#d1242f"
plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
plt.rcParams["savefig.dpi"] = 220   # sharper text
BANNED = ("reliable", "hint", "noise", "significant")


def color(n):
    n = n.lower()
    if "classifier" in n:
        return "#7a4cc2"
    if "gradient" in n:
        return "#f9b791" if ("middle" in n or "markup" in n) else "#f47230"
    if "weekday" in n:
        return "#8a8a8a"
    return "#9cc3f0" if ("middle" in n or "markup" in n) else "#257de0"


SHORT = {"Gradient boosting": "GB", "Weekday average": "Weekday avg.", "Tuned gradient boosting at the cost level": "Tuned GB at cost level",
         "Tuned gradient boosting's middle forecast": "Tuned GB middle", "Tuned gradient boosting + a flat markup": "Tuned GB + markup", "gradient boosting": "GB", "Prophet at the cost level": "Prophet at cost level",
         "Gradient boosting at the cost level": "GB at cost level", "Gradient boosting's middle forecast": "GB middle",
         "Gradient boosting + a flat markup": "GB + markup", "Prophet's middle forecast": "Prophet middle", "Prophet + a flat markup": "Prophet + markup"}
short = lambda n: SHORT.get(n, n)
LABEL = {"Prophet at the cost level": "Prophet at the\ncost level", "Gradient boosting at the cost level": "Gradient boosting\nat the cost level",
         "Gradient boosting's middle forecast": "Gradient boosting's\nmiddle forecast", "Gradient boosting + a flat markup": "Gradient boosting\n+ a flat markup",
         "Prophet's middle forecast": "Prophet's middle\nforecast", "Prophet + a flat markup": "Prophet + a\nflat markup",
         "Tuned gradient boosting at the cost level": "Tuned gradient boosting\nat the cost level", "Tuned gradient boosting's middle forecast": "Tuned gradient\nboosting's middle forecast",
         "Tuned gradient boosting + a flat markup": "Tuned gradient boosting\n+ a flat markup"}
LEGEND = "Bar: average of 13 periods · black line: ± spread · ✓ / ✗: the final test agrees / disagrees on who is better"
mn = lambda t: t.replace("-", "−")


def limits(values):
    """Axis limits that keep the smaller bar readable: a side is cut at 3 × the smallest non-zero size when a bar is far longer."""
    small = min((abs(v) for v in values if v), default=1)
    cap = 3 * small
    hi, lo = max(0, *values), min(0, *values)
    return max(lo, -cap) if lo < -cap else lo, min(hi, cap) if hi > cap else hi


def row(fig, top, h, title, a, b, lower=True, scale=1, unit="", gap_unit="", dec=1, absval=False, sig=None, why="", test=None, cost=False, xmax=None, sub=None, signed=False):
    """One comparison in the band [top - h, top] of the figure. a, b = (model, cross-validation scores per period).
    sig = its entry in significance.json; without one, why says why no chances exist and test = (final test A, final test B).
    xmax: the largest possible value (1 or 100%) where the axis ends; sub: {model: small text under its name};
    signed: the score can be negative (net gain), so the axis makes room for whiskers below zero."""
    (na, A), (nb, B) = a, b
    n = len(A)
    ma, mb = statistics.mean(A) * scale, statistics.mean(B) * scale
    sa, sb = statistics.stdev(A) * scale, statistics.stdev(B) * scale
    good = (lambda x: abs(x)) if absval else (lambda x: x)
    better = lambda u, v: (good(u) < good(v)) == lower
    fig.text(0.015, top - 0.1 * h, title, fontsize=13, fontweight="bold", color=INK, va="center")
    ax = fig.add_axes([0.24, top - 0.86 * h, 0.38, 0.64 * h])
    lo, hi = limits([ma, mb, ma + sa, mb + sb])   # room for the whiskers too, unless one side is far longer (then cut)
    if signed:
        lo = min(lo, ma - sa, mb - sb)
    pad = 0.06 * (hi - lo)
    right = xmax if xmax is not None else hi + pad   # a bounded score: the axis ends at its largest possible value
    ax.set(xlim=(lo - (pad if lo < 0 else 0), right), ylim=(1.55, -0.75)); ax.set_yticks([])
    inset = 0.012 * (right - lo)    # whisker caps stay inside the axes
    for y, (name, m, s) in enumerate([(na, ma, sa), (nb, mb, sb)]):
        c = color(name)
        shown = min(max(m, lo), hi)
        ax.barh(y, shown, height=0.45, color=c, alpha=0.9)
        if shown != m:  # the bar is cut at the axis edge: a white break mark, the true value is in the label
            ax.plot([shown - 0.03 * (hi - lo) * (1 if m > 0 else -1)] * 2, [y - 0.3, y + 0.3], color="white", lw=4)
        left_end = (lo if lo >= 0 else lo - pad) + inset   # a score that cannot be negative: whisker stops at zero; caps stay inside
        ax.errorbar(shown, y, xerr=[[max(0, min(s, shown - left_end))], [max(0, min(s, right - inset - shown))]], fmt="none", ecolor=INK, elinewidth=1.1, capsize=3)
        label = LABEL.get(name, name[0].upper() + name[1:])
        ax.text(-0.015, y - (0.12 if sub else 0), label, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=10.5, color=c, fontweight="bold")
        if sub:
            ax.text(-0.015, y + 0.3, sub[name], transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=9.5, color=MUTED)
        cut = "  (bar cut)" if shown != m else ""
        ax.text(0.0, y - 0.3, mn(f"{m:,.{dec}f}{unit} ± {s:,.{dec}f}{cut}"), transform=ax.get_yaxis_transform(), ha="left", va="bottom", fontsize=9.5, color=INK,
                bbox=dict(facecolor="white", edgecolor="none", pad=1), zorder=5)
    if lo < 0: ax.axvline(0, color="#999999", lw=0.8)
    for side in ("top", "right", "left"): ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8.5); ax.spines["bottom"].set_color("#cccccc")
    ax.xaxis.set_major_locator(plt.MaxNLocator(4, steps=[1, 2, 5, 10]))
    tick_dec = max(0, -math.floor(math.log10(ax.get_xticks()[1] - ax.get_xticks()[0]))) if len(ax.get_xticks()) > 1 else 0
    ax.xaxis.set_major_formatter(lambda v, _: mn(f"{v:,.{tick_dec}f}"))
    y0, bh = top - 0.94 * h, 0.86 * h
    fig.patches.append(FancyBboxPatch((0.665, y0), 0.32, bh, boxstyle="round,pad=0.008,rounding_size=0.02", transform=fig.transFigure, fc="#f6f6f6", ec="#dddddd"))
    wins = sum(better(u, v) for u, v in zip(A, B))
    lead = na if wins * 2 >= n else nb
    if sig:
        assert sig["n_windows"] == n
        ta, tb = sig["test_a"], sig["test_b"]
        if cost:  # costs: how much cheaper A is, with the 90% range of that saving
            r_lo, r_hi = (1 - r for r in reversed(sig["ratio_interval90"]))
            gap = f"{short(na)} {abs(1 - sig['ratio']):.1%} {'cheaper' if sig['ratio'] < 1 else 'dearer'}"
            rng = mn(f"90% range of the saving: {r_lo:+.1%} to {r_hi:+.1%}")
            zone = f"within ±{sig['zone']:.0%}"
        else:
            i_lo, i_hi = (x * scale for x in sig["interval90"])
            g = sig["gap"] * scale
            gap = mn(f"Gap {short(na)} − {short(nb)}: {g:+,.{dec}f}{gap_unit}") if not absval else mn(f"Size of the lean, gap: {g:+,.{dec}f}{gap_unit}")
            rng = mn(f"90% range of the gap: {i_lo:+,.{dec}f} to {i_hi:+,.{dec}f}")
            zone = "within ±0.5 points" if (absval or sig["zone_rule"] == "0.5 points of bias") else "within ±2%"
        best = max(("a", "same", "b"), key=lambda k: sig[f"p_{k}"])
        pc = lambda x: "under 1%" if 0 < x < .005 else "over 99%" if .995 <= x < 1 else f"{x:.0%}"
        side = {"a": short(na), "same": "practically the same", "b": short(nb)}
        lines = [(gap, INK, 10.5, "bold"), (rng, MUTED, 9.5, "normal"),
                 (f"{short(na)} better: {pc(sig['p_a'])}", color(na), 10.5, "bold" if best == "a" else "normal"),
                 (f"Same ({zone}): {pc(sig['p_same'])}", INK, 10.5, "bold" if best == "same" else "normal"),
                 (f"{short(nb)} better: {pc(sig['p_b'])}", color(nb), 10.5, "bold" if best == "b" else "normal"),
                 (f"Check in 3-period blocks: {pc(sig['p_a_block'])} / {pc(sig['p_same_block'])} / {pc(sig['p_b_block'])}", MUTED, 9.5, "normal")]
        v = sig["verdict"]
        lines.append((f"{side[v][0].upper() + side[v][1:]} ahead" if v in ("a", "b") else "Practically the same" if v == "same"
                      else (f"No clear winner · leans to {side[best]}, {pc(sig['p_' + best])}" if best != "same"
                            else f"No clear winner · most likely the same, {pc(sig['p_same'])}"), INK, 10, "bold"))
        agree = sig["test_agrees"]
    else:
        ta, tb = test
        lines = [(mn(f"Gap {short(na)} − {short(nb)}: {(ma - mb):+,.{dec}f}{gap_unit}"), INK, 10.5, "bold"),
                 ("Three chances not computed:", MUTED, 9.5, "normal"), (why, MUTED, 9.5, "normal"), ("No winner named.", INK, 10.5, "bold")]
        agree = (ta - tb > 0) == (ma - mb > 0)          # the final test points the same way as the 13-period gap
    foot = f"{short(lead)} ahead in {max(wins, n - wins)} of {n} · final test {'✓' if agree else '✗'}"
    lines.append((foot, MUTED, 9.5 if len(foot) < 42 else 9, "normal"))
    step = min(0.16, 0.84 / (len(lines) - 1))
    for k, (t, c, size, w) in enumerate(lines):
        assert not any(word in t.lower() for word in BANNED), t
        fig.text(0.825, y0 + bh * (0.92 - step * k), t, ha="center", va="center", fontsize=size, color=c, fontweight=w)


def cards(name, rows):
    """Stack several comparisons in one image: rows = list of keyword dicts for row()."""
    n = len(rows)
    foot = 0.3 / (2.5 * n + 0.3)                       # a strip at the bottom for the one-line legend
    fig = plt.figure(figsize=(9, 2.5 * n + 0.3), dpi=150)
    h = (1 - foot) / n
    for i, r in enumerate(rows):
        row(fig, 1 - i * h, h, **r)
    fig.text(0.015, foot * 0.45, LEGEND, fontsize=9.5, color=MUTED, va="center")
    fig.savefig(here / f"{name}.png", facecolor="white")
    plt.close(fig)
