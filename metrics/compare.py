"""Compact two-model comparison cards, stacked one row per comparison. The verdict box reads the three chances from
significance.json (paired bootstrap over 13 periods and the series inside them, see significance.py). Called from build.py."""
import math
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import picwords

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
    kinds = ["gap", "range", "a", "same", "b", "block", "verdict", "foot"] if sig else ["gap", "none", "none", "none", "foot"]
    assert len(kinds) == len(lines)
    told = notes(title.split(" · ")[0], na, nb, ma, mb, lower, scale, unit, gap_unit, dec, absval, sig, why, (ta, tb), cost, wins, n, agree, [l[0] for l in lines])
    half = step * bh * 0.46
    return [[66.8, round((1 - (y0 + bh * (0.92 - step * k)) - half) * 100, 2), 31.4, round(2 * half * 100, 2), told[kind][0], told[kind][1], told[kind][2]]
            for k, kind in enumerate(kinds)]


DRAWS = 2000   # as in significance.py (checked in build.py)
REPLAY = ("<ol><li>Pick 13 periods at random from the 13 real ones. A period may come up twice, another not at all (resampling with replacement).</li>"
          "<li>Inside each picked period, pick the series the same way. A series is one store with one product family.</li>"
          "<li>Score both sides on exactly this same pick (paired), average the 13 periods, and take the gap.</li>"
          f"<li>Do this {DRAWS:,} times. Each time is one replay (paired bootstrap).</li></ol>")


def notes(metric, na, nb, ma, mb, lower, scale, unit, gap_unit, dec, absval, sig, why, test, cost, wins, n, agree, shown):
    """The explanation behind every line of one verdict box: {kind: (topic, title, html)}. shown = the lines as drawn, in order."""
    A, B = (x[0].upper() + x[1:] for x in (na, nb))
    f = lambda x: mn(f"{x:,.{dec}f}{unit}")
    part = lambda head, body: f"<h5>{head}</h5>{body}"
    p = lambda t: f"<p>{t}</p>"
    q = lambda t: f"<p class='q'>The box says: <b>{t}</b></p>"
    absval = absval or bool(sig and sig.get("zone_rule") == "0.5 points of bias")   # the bias card compares sizes of the lean
    aim = "closer to zero" if absval else "lower" if lower else "higher"
    lead = A if ((ma < mb) == lower) else B
    ta, tb = test
    out = {}
    foot = (q(shown[-1]) + part("In plain words", p(f"A simple count with no replay: in how many of the {n} periods did a side have the better score? "
            "The mark at the end is the final test: the last 28 days, kept aside and never used to choose anything. "
            "✓ means the same side is ahead there as in the average of the periods. ✗ means the other side is ahead there."))
            + part("In this chart", p(f"{short(na) if wins * 2 >= n else short(nb)} had the better score in {max(wins, n - wins)} of {n} periods. "
                                       f"Final test: {A} {f(ta * scale)}, {B} {f(tb * scale)}. {'It agrees' if agree else 'It disagrees'} with the average."))
            + part("Keep in mind", p("The final test is one single period. It is a sanity check, not a proof.")))
    out["foot"] = ("foot", "Ahead in how many periods, and the final test", foot)
    if not sig:
        g = ma - mb
        out["gap"] = ("gap", "The gap: how far apart the two are",
                      q(shown[0]) + part("In plain words", p(f"The average score of {A} minus the average score of {B}, in the unit of the score itself"
                                         f"{' (' + gap_unit.strip() + ')' if gap_unit.strip() else ''}. It is not a percentage of improvement."))
                      + part("In this chart", p(f"{A} averages {f(ma)} over the {n} periods and {B} averages {f(mb)}. For {metric}, {aim} is better, so {lead} is ahead on average.")))
        reason = ("AUC is a ranking score. Every replay would need all rows sorted again, and the score is not a simple sum, so it was left out."
                  if "ranking" in why else "The classifier's scores were saved per period only, not series by series, so the series cannot be picked again.")
        out["none"] = ("none", "Why this box has no chances",
                       part("In plain words", p(f"Other boxes show three chances. They come from replaying the study {DRAWS:,} times on slightly different picks of the data (bootstrap). "
                                                "That was not possible here.")) + part("Why not", p(reason))
                       + part("What the box does instead", p("It shows the gap, the count of periods and the final test, and it names no winner.")))
        return out
    pc = lambda x: "under 1%" if 0 < x < .005 else "over 99%" if .995 <= x < 1 else f"{x:.0%}"
    three = lambda suf="": f"{short(na)} better {pc(sig['p_a' + suf])}, the same {pc(sig['p_same' + suf])}, {short(nb)} better {pc(sig['p_b' + suf])}"
    if cost:
        zone_words = "±2% of the order cost of the cheaper side"
        zone_here = "A cost gap of less than 2% counts as the same. A planner would not change an ordering rule for less."
        r_lo, r_hi = (1 - r for r in reversed(sig["ratio_interval90"]))
        saving = 1 - sig["ratio"]
        out["gap"] = ("gap", "Cheaper by how much",
                      q(shown[0]) + part("In plain words", p("Order cost is the money lost on ordering too much plus the money lost on ordering too little, at the prices of this guide. "
                                         "The line compares the average cost of the two sides."))
                      + part("In this chart", p(f"{A} costs {f(ma)} per period on average and {B} costs {f(mb)}. "
                                                 f"For every €100 that {short(nb)} costs, {short(na)} costs about €{100 * sig['ratio']:.0f}. That is {abs(saving):.1%} {'cheaper' if saving > 0 else 'dearer'}."))
                      + part("Scale", p("A percentage of the other side's cost. This one is a size, not a chance.")))
        rng_here = mn(f"From {r_lo:+.1%} to {r_hi:+.1%}. ") + ("Both ends are savings, so the direction did not flip." if r_lo > 0 else
                                                              "Both ends are extra costs, so the direction did not flip." if r_hi < 0 else "Zero is inside the range, so the direction is open.")
        what = "saving"
    else:
        best = (min if lower else max)(sig["a"], sig["b"]) if not absval else min(abs(sig["a"]), abs(sig["b"]))
        if absval:
            zone_words = "±0.5 points, fixed for bias"
            zone_here = "A gap in the size of the lean of less than 0.5 points counts as the same."
        else:
            zone_words = "2% of the better average score"
            zone_here = (f"The better average is {f(best * scale)}. 2% of that is {sig['zone'] * scale:.2g}{gap_unit}. A gap smaller than that counts as the same. "
                         "So ±2% is 2% of the score, not 2 percentage points.")
        g = sig["gap"] * scale
        i_lo, i_hi = (x * scale for x in sig["interval90"])
        out["gap"] = ("gap", "The gap: how far apart the two are",
                      q(shown[0]) + part("In plain words", p((f"The size of the lean (bias without its sign) of {A} minus that of {B}" if absval else f"The average score of {A} minus the average score of {B}")
                                         + f", in the unit of the score itself{' (' + gap_unit.strip() + ')' if gap_unit.strip() else ''}. It is a size, not a chance and not a percentage of improvement."))
                      + part("In this chart", p(f"{A} averages {f(ma)} over the {n} periods and {B} averages {f(mb)}. The gap is " + mn(f"{g:+,.{dec}f}{gap_unit}")
                                                 + f". For {metric}, {aim} is better, so {lead} is ahead on average.")))
        rng_here = mn(f"From {i_lo:+,.{dec}f} to {i_hi:+,.{dec}f}{gap_unit}. ") + ("Zero is outside the range, so the direction did not flip." if i_lo * i_hi > 0
                                                                                  else "Zero is inside the range, so the direction is open.")
        what = "gap"
    out["range"] = ("range", f"The 90% range: how much the {what} could move",
                    q(shown[1]) + part("In plain words", p(f"With a slightly different year the {what} would come out a little different. We replay the study {DRAWS:,} times and look at the {what} each time. "
                                       f"The range holds the middle 90 of every 100 replays (5th to 95th percentile).")) + part("In this chart", p(rng_here))
                    + part("How one replay works", REPLAY))
    for side, name, other in (("a", na, nb), ("b", nb, na)):
        share = sig[f"p_{side}"]
        out[side] = ("chance", f"“{short(name)} better”: a chance, not a size",
                     q(shown[2 if side == "a" else 4]) + part("In plain words", p(f"This does not mean {short(name)} is {pc(share)} better. It is a chance: in how many of {DRAWS:,} replays of the study "
                                        f"did {short(name)} come out ahead by more than a hair?"))
                     + part("Scale", p(f"A share of the {DRAWS:,} replays, from 0% (never) to 100% (every time). The three lines always add up to 100%."))
                     + part("In this chart", p(f"{three()[0].upper() + three()[1:]}. "
                                                + ("100% means all replays here. It is not a promise about the future." if share == 1 else "")))
                     + part("How it is counted", REPLAY + p(f"Then count the replays where {short(name)} leads {short(other)} by more than the “same” zone ({zone_words}).")))
    out["same"] = ("same", "“Same”: too close to matter",
                   q(shown[3]) + part("In plain words", p("A tiny gap changes no decision. So a small zone around zero is called practically the same (region of practical equivalence). "
                                      "The zone was fixed before the results were seen."))
                   + part("In this chart", p(f"{zone_here} That happened in {pc(sig['p_same'])} of the {DRAWS:,} replays."))
                   + part("How it is counted", REPLAY + p("Then count the replays where the gap stays inside the zone.")))
    moved = sig["block_changes_largest"]
    out["block"] = ("block", "Check in 3-period blocks: a second opinion",
                    q(shown[5]) + part("In plain words", p("Periods next to each other look alike (autocorrelation). Picking them one by one can make us too sure. "
                                       "So we count again and pick the periods in blocks of 3 neighbours (circular block bootstrap)."))
                    + part("In this chart", p(f"The three numbers are in the order of the lines above. Blocks: {three('_block')}. Main count: {three()}. "
                                               + ("The largest share changes sides, so the answer depends on how the periods are picked." if moved else "The same side stays largest, so the answer does not depend on this choice.")))
                    + part("How it is used", p("A winner is named only if the main count and this check both give it at least 95%.")))
    v = sig["verdict"]
    top = max(("a", "same", "b"), key=lambda k: sig[f"p_{k}"])
    out["verdict"] = ("verdict", "The bold line: when a winner is named",
                      q(shown[6]) + part("In plain words", p("The box names a side only when all three checks pass. Otherwise it says “No clear winner” and tells which way the count leans."))
                      + part("The three checks", "<ol><li>The side gets at least 95% in the main count.</li><li>It also gets at least 95% in the check with 3-period blocks.</li>"
                                                "<li>It stays the largest when the “same” zone is made 1%, 2%, 3% or 5% wide.</li></ol>")
                      + part("In this chart", p(f"Largest share: {pc(sig['p_' + top])} in the main count and {pc(sig['p_' + top + '_block'])} in blocks. "
                                                 f"It {'stays' if sig['zone_stable'] else 'does not stay'} the largest for every zone width. "
                                                 + ("All three pass, so the side is named." if v != "none" else "Not all three pass, so no winner is named."))))
    return out


def cards(name, rows):
    """Stack several comparisons in one image: rows = list of keyword dicts for row()."""
    n = len(rows)
    foot = 0.3 / (2.5 * n + 0.3)                       # a strip at the bottom for the one-line legend
    fig = plt.figure(figsize=(9, 2.5 * n + 0.3), dpi=150)
    h = (1 - foot) / n
    spots = []
    for i, r in enumerate(rows):
        spots += row(fig, 1 - i * h, h, **r)
    fig.text(0.015, foot * 0.45, LEGEND, fontsize=9.5, color=MUTED, va="center")
    picwords.save(fig, here / f"{name}.png", facecolor="white")
    plt.close(fig)
    return spots   # [left %, top %, width %, height %, topic, title, explanation] per line of every verdict box
