"""Build the images, article.html and linkedin.html from article.md and metrics.json. Needs Google Chrome.
    uv run python publication/metrics-post/build.py"""
import base64, json, re, statistics, subprocess, sys, tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mistune
from compare import cards

here = Path(__file__).parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
data = json.loads((here / "metrics.json").read_text())
C = json.loads((here / "classify.json").read_text())
PERIODS = list(data["windows"])[:-1]  # the three cross-validation periods
scores = lambda model, key: [data["windows"][w][model][key] for w in PERIODS]
cv_mean = lambda model, key: statistics.mean(scores(model, key))
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
CSS = """*{box-sizing:border-box}body{margin:0;background:#fff;color:#191919;font:24px/1.35 "Helvetica Neue",Arial,sans-serif}
.c{padding:56px 60px;height:100vh;display:flex;flex-direction:column}h1{font-size:46px;line-height:1.12;margin:0 0 10px;letter-spacing:-.5px}
.s{color:#666;margin:0 0 28px;font-size:25px}.f{color:#666;font-size:19px;margin-top:auto}svg text{font-family:inherit;fill:#191919}
table{border-collapse:collapse;width:100%;font-size:23px;line-height:1.3}th{text-align:left;background:#eef4fc;padding:14px 16px;font-size:21px}
td{padding:15px 16px;border-bottom:1px solid #dcdcdc;vertical-align:top}td:first-child{font-size:26px;white-space:nowrap}"""

def shot(name, width, height, body, extra=""):
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "p.html"
        page.write_text(f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS}{extra}</style>{body}')
        subprocess.run([CHROME, "--headless", "--disable-gpu", f"--user-data-dir={tmp}/u", "--hide-scrollbars",
                        f"--window-size={width},{height}", f"--screenshot={here / name}", page.as_uri()], check=True, capture_output=True)

def bars(errors, color):
    out = ['<line x1="0" x2="480" y1="170" y2="170" stroke="#999"/>']
    for i, e in enumerate(errors):
        x, h = 20 + i * 92, abs(e) * 4.6
        if e:
            out.append(f'<rect x="{x}" y="{170 - h if e > 0 else 170}" width="60" height="{h}" rx="4" fill="{color}"/>')
        y = 170 - h - 10 if e >= 0 else 170 + h + 28
        out.append(f'<text x="{x + 30}" y="{y}" text-anchor="middle" font-size="25">{"+" if e > 0 else "−" if e < 0 else ""}{abs(e)}</text>')
    return f'<svg viewBox="0 0 480 260" width="480">{"".join(out)}</svg>'

def puzzle():
    cards = ""
    for name, errors in [("A", [0, 0, 0, 0, 30]), ("B", [8] * 5), ("C", [10, -10, 10, -10, 0])]:
        cards += f'<div><b style="font-size:34px">Forecast {name}</b>{bars(errors, BLUE)}</div>'
    shot("metrics-puzzle.png", 1660, 560, f'<div class="c"><h1>Which forecast would you choose?</h1><p class="s">How far off each one was in weeks 1 to 5, in units. Above the line is too high, below is too low.</p>'
         f'<div style="display:flex;gap:50px">{cards}</div></div>')

def alarms():
    def waffle(n, color):
        return '<svg viewBox="0 0 300 300" width="300">' + "".join(
            f'<rect x="{(i % 10) * 30 + 2}" y="{(i // 10) * 30 + 2}" width="26" height="26" rx="4" fill="{color if i < n else "#e3e3e3"}"/>' for i in range(100)) + "</svg>"
    cell = lambda s, color, name: (f'<div><b>{name}</b><br>{waffle(round(statistics.mean(s) * 100), color)}<div><b style="font-size:40px">{statistics.mean(s):.0%}</b>'
                                   f'<span style="color:#666;font-size:30px"> ± {statistics.stdev(s):.0%}</span></div></div>')
    col = lambda key, title, sub: (f'<div><b style="font-size:32px">{title}</b><p class="s" style="margin:4px 0 22px">{sub}</p><div style="display:flex;gap:44px">'
                                   f'{cell(scores("Prophet", key), BLUE, "Prophet")}{cell(scores("Gradient boosting", key), ORANGE, "Gradient boosting")}</div></div>')
    shot("metrics-alarms.png", 1500, 830, f'<div class="c"><h1>Better alarms, or more surges caught?</h1><p class="s">Each square is 1 in 100. Coloured squares are the good ones.</p>'
         f'<div style="display:flex;gap:90px">{col("recall", "Recall", "Of 100 real surges, how many were caught?")}{col("precision", "Precision", "Of 100 alarms, how many were real?")}</div>'
         '<p class="f">Surge = 20% or more above the usual weekday, for series selling 10+ units a day. Cross-validation: average ± spread of three periods of 28 days, Kaggle Favorita data.</p></div>')

def cost():
    xs, panels = (1, 6), ""
    px, py = lambda r: 60 + (r - 1) * 110, lambda c: 440 - c * 8
    for split, title in [("cv", "Cross-validation, average of three periods"), ("test", "Final test, one period")]:
        fresh = lambda n, k: (cv_mean(n, k) if split == "cv" else data["test"][n][k]) * 100  # per 100 units sold
        p, g = ([fresh(n, "fresh_over") + fresh(n, "fresh_short") * r for r in xs] for n in ("Prophet", "Gradient boosting"))
        be = (fresh("Gradient boosting", "fresh_over") - fresh("Prophet", "fresh_over")) / (fresh("Prophet", "fresh_short") - fresh("Gradient boosting", "fresh_short"))
        crosses = 1 < be < 6
        assert crosses or (p[0] < g[0] and p[1] < g[1])
        svg = "".join(f'<line x1="60" x2="610" y1="{py(c)}" y2="{py(c)}" stroke="{"#999" if c == 0 else "#e6e6e6"}"/><text x="48" y="{py(c) + 8}" text-anchor="end" font-size="21" style="fill:#666">{c}</text>' for c in (0, 10, 20, 30, 40))
        svg += "".join(f'<text x="{px(r)}" y="474" text-anchor="middle" font-size="21" style="fill:#666">{r}×</text>' for r in range(1, 7))
        svg += "".join(f'<line x1="{px(1)}" y1="{py(v[0])}" x2="{px(6)}" y2="{py(v[1])}" stroke="{c}" stroke-width="5" stroke-linecap="round"/>' for v, c in ((p, BLUE), (g, ORANGE)))
        if crosses:
            y = py(fresh("Prophet", "fresh_over") + fresh("Prophet", "fresh_short") * be)
            svg += f'<circle cx="{px(be)}" cy="{y}" r="9" fill="#191919" stroke="#fff" stroke-width="3"/><text x="{px(be) + 6}" y="{y + 52}" font-size="25">Equal at about {be:.1f}×</text>'
        verdict = f"Beyond about {be:.1f}×, gradient boosting is cheaper" if crosses else "Prophet is cheaper at every price"
        panels += f'<div style="width:680px"><b style="font-size:30px">{title}</b><div style="color:#666">{verdict}</div><svg viewBox="0 0 680 520" width="680">{svg}<text x="335" y="512" text-anchor="middle" font-size="22">Cost of a missing unit ÷ cost of a leftover unit</text></svg></div>'
    key = "".join(f'<span style="margin-right:36px"><span style="display:inline-block;width:20px;height:20px;border-radius:4px;background:{c};margin-right:10px"></span>{n}</span>' for n, c in (("Prophet", BLUE), ("Gradient boosting", ORANGE)))
    shot("metrics-cost.png", 1540, 910, f'<div class="c"><h1>One month can give a different answer</h1><p class="s" style="margin-bottom:14px">Cost of forecast errors per 100 fresh units sold (1 = the cost of one leftover unit)</p><div style="margin-bottom:20px">{key}</div><div style="display:flex;gap:50px">{panels}</div>'
         '<p class="f">Assumes the store orders exactly the forecast. Errors are measured against recorded sales, not real waste.</p></div>')

def net_gain():
    d, names = C["curves"], [("Prophet", BLUE), ("Gradient boosting", ORANGE), ("Classifier", AQUA)]
    top, groups = max(d[n][c]["best_net"] for n, _ in names for c in ("5", "10", "20")), ""
    for c in ("5", "10", "20"):
        bars = "".join(f'<div style="display:flex;align-items:center;margin:7px 0"><span style="width:230px">{n}</span>'
                       f'<span style="background:{color};height:30px;border-radius:0 4px 4px 0;width:{d[n][c]["best_net"] / top * 480:.0f}px"></span>'
                       f'<b style="margin-left:14px">€{d[n][c]["best_net"]:,}</b><span style="margin-left:8px;color:#666">± {statistics.stdev(net_w(n, c)):,.0f}</span><span style="margin-left:14px;color:#666">final test €{d[n][c]["test_net"]:,}</span></div>' for n, color in names)
        groups += f'<div style="margin-bottom:24px"><b style="font-size:28px">A false alarm costs €{c}</b>{bars}</div>'
    shot("metrics-net.png", 1400, 890, f'<div class="c"><h1>What the surge alarms would earn</h1><p class="s">Net gain per 28 days compared with never acting, if a correct alarm earns €{C["gain"]}. Bars: cross-validation, average ± spread of three periods.</p>{groups}'
         '<p class="f">Invented prices, to show the method. Each model uses its best cut-off from cross-validation, also in the final test. Kaggle Favorita data, 26 Apr – 15 Aug 2017.</p></div>')

def curves():
    """Net gain at every cut-off in cross-validation: one panel per model, one line per price of a false alarm."""
    shades, lo, hi, W, H = {"5": "#7db4f0", "10": "#257de0", "20": "#0d3f7a"}, -20000, 60000, 560, 480
    py = lambda v: 20 + (hi - v) / (hi - lo) * H
    panels = ""
    for k, (name, sub, x0, x1, ticks, fmt) in enumerate([
            ("Classifier", "Alarm from this chance of a surge", 0, 1, [0, .25, .5, .75, 1], lambda x: f"{x:.0%}"),
            ("Prophet", "Alarm from this forecast, compared with usual", .8, 2, [.8, 1.2, 1.6, 2], lambda x: f"{x - 1:+.0%}".replace("-", "−")),
            ("Gradient boosting", "Alarm from this forecast, compared with usual", .8, 2, [.8, 1.2, 1.6, 2], lambda x: f"{x - 1:+.0%}".replace("-", "−"))]):
        d, px = C["curves"][name], lambda x: 75 + (x - x0) / (x1 - x0) * (W - 100)
        svg = "".join(f'<line x1="75" x2="{W - 25}" y1="{py(v)}" y2="{py(v)}" stroke="{"#777" if v == 0 else "#e6e6e6"}"/>'
                      f'<text x="66" y="{py(v) + 7}" text-anchor="end" font-size="20" style="fill:#666">{f"€{v // 1000}k".replace("€-", "−€") if v else "€0"}</text>' for v in range(lo, hi + 1, 20000))
        svg += "".join(f'<text x="{px(t)}" y="{H + 50}" text-anchor="middle" font-size="20" style="fill:#666">{fmt(t)}</text>' for t in ticks)
        svg += f'<clipPath id="c{k}"><rect x="75" y="20" width="{W - 100}" height="{H}"/></clipPath>'
        rows = ""
        for c, color in shades.items():
            assert not d[c]["at_edge"]  # a real peak, not the end of the range
            pts = " ".join(f"{px(x):.1f},{py(v):.1f}" for x, v in zip(d["cuts"], d[c]["net"]))
            svg += f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="4" clip-path="url(#c{k})"/>'
            rows += (f'<tr><td style="font-size:21px"><span style="display:inline-block;width:16px;height:16px;border-radius:3px;background:{color};margin-right:9px"></span>€{c}</td>'
                     f'<td><b>{fmt(d[c]["best_cut"])}</b></td><td>€{d[c]["best_net"]:,} ± {statistics.stdev(net_w(name, c)):,.0f}</td><td>€{d[c]["test_net"]:,}</td></tr>')
        for c, color in shades.items():  # peaks on top of all lines
            svg += f'<circle cx="{px(d[c]["best_cut"])}" cy="{py(d[c]["best_net"])}" r="9" fill="{color}" stroke="#fff" stroke-width="3"/>'
        panels += (f'<div style="width:{W}px"><b style="font-size:32px">{name}</b><div style="color:#666;font-size:21px">{sub}</div><svg viewBox="0 0 {W} {H + 60}" width="{W}">{svg}</svg>'
                   f'<table><tr><th>False alarm</th><th>Best cut-off</th><th>Net gain</th><th>Final test</th></tr>{rows}</table></div>')
    shot("metrics-threshold.png", 1880, 1130, f'<div class="c"><h1>The best cut-off moves with the cost of a false alarm</h1>'
         f'<p class="s">Net gain per 28 days at every cut-off, if a correct alarm earns €{C["gain"]}. Lines and net gain: average of the three cross-validation periods, ± their spread. Dot = the best cut-off.</p><div style="display:flex;gap:40px">{panels}</div>'
         '<p class="f">Invented prices. "Final test" is what the same cut-off earned in the next 28 days, which were not used to choose it. Losses beyond −€20k are cut off.</p></div>',
         "svg{overflow:visible}table{font-size:21px}th{font-size:18px;padding:8px 10px}td{padding:8px 10px}")

def door(fill, frame, open_=False):
    """An arched door; the winning one stands ajar with a money bag inside."""
    arch = '<path d="M10 300 V90 A80 80 0 0 1 170 90 V300 Z" fill="%s"/>' % frame
    if open_:
        return (f'<svg width="150" height="250" viewBox="0 0 180 300">{arch}<path d="M24 300 V94 A66 66 0 0 1 156 94 V300 Z" fill="#fff3c4"/>'
                f'<text x="90" y="250" font-size="96" text-anchor="middle">💰</text><path d="M24 300 V94 L70 74 V318 Z" fill="{fill}"/>'
                '<circle cx="60" cy="200" r="6" fill="#f3b54a"/></svg>')
    return (f'<svg width="150" height="250" viewBox="0 0 180 300">{arch}<path d="M24 300 V94 A66 66 0 0 1 156 94 V300 Z" fill="{fill}"/>'
            + "".join(f'<rect x="44" y="{y}" width="92" height="{h}" rx="8" fill="none" stroke="{frame}" stroke-width="4" opacity=".45"/>' for y, h in ((120, 64), (204, 70)))
            + '<circle cx="138" cy="196" r="8" fill="#f3b54a"/></svg>')

def cover():
    """Three doors: error metrics, classification metrics and the business metric that pays. Kept inside LinkedIn's 1.91:1 feed crop."""
    M = json.loads((here / "costs.json").read_text())["scenarios"]["Middle"]["methods"]
    saving = max(1 - M[aim]["cv_mean"] / M[mid]["cv_mean"] for mid, aim in (("Prophet middle", "Prophet at cost level"), ("GB middle", "GB trained on cost")))
    doors = [("Lowest error", "Error metrics", "e.g. MAE · RMSE · WAPE"), ("Most alarms right", "Classification metrics", "e.g. precision · recall · F1"),
             ("Best payoff", "Business metrics", "e.g. net gain · total cost")]
    cards = ""
    for n, (title, family, examples) in enumerate(doors, 1):
        win = n == 3
        cards += (f'<div class="d{" w" if win else ""}">' + (f'<div class="b">up to −{saving:.0%} cost</div>' if win else "")
                  + f'<div class="n">DOOR {n}</div>{door("#b93a26", "#8f2817", True) if win else door("#d9ccb6", "#c3b397")}'
                  f'<h2>{title}</h2><p><b>{family}</b><br>{examples}</p></div>')
    shot("metrics-cover.png", 1920, 1080,
         f'<div class="k">BEYOND ACCURACY</div><h1>Three “best” models.<br>Only one <em>pays the bills.</em></h1><div class="row">{cards}</div>'
         '<div class="f"><span><b>Dr. Moha Kashani</b> · AI &amp; ML Consultant</span><span><b>15 metrics</b> · tested on <b>1,782</b> real retail series</span></div>',
         """body{width:1920px;height:1080px;overflow:hidden;background:#fbf5ec;color:#22252e;padding:80px 120px 0;position:relative}
.k{font-size:28px;letter-spacing:7px;font-weight:bold;color:#e8573f}
h1{font-size:100px;letter-spacing:-3.5px;line-height:1.02;margin:18px 0 0;font-weight:bold}h1 em{font-style:normal;color:#e8573f}
.row{display:flex;gap:44px;margin-top:40px;align-items:flex-end}
.d{flex:1;border-radius:34px;padding:30px 40px 34px;height:470px;position:relative;background:#efe6d8;display:flex;flex-direction:column;justify-content:flex-end}
.d.w{height:520px;background:#e8573f;color:#fff;box-shadow:0 30px 80px rgba(232,87,63,.35)}
.n{font-size:22px;letter-spacing:5px;font-weight:bold;margin-bottom:auto;color:#7b7468}.d svg{margin:0 0 18px -6px}
.d:not(.w) .n,.d:not(.w) svg{opacity:.55}.d.w .n{color:#ffe1d9}
.d h2{font-size:46px;letter-spacing:-1px;margin:0}.d p{font-size:26px;margin:8px 0 0;line-height:1.35;color:#7b7468}.d.w p{color:#ffe1d9}
.b{position:absolute;top:-26px;right:-18px;background:#22252e;color:#fff;font-weight:bold;font-size:34px;padding:14px 26px;border-radius:999px;transform:rotate(6deg);box-shadow:0 10px 24px rgba(0,0,0,.2)}
.f{position:absolute;left:120px;right:120px;bottom:84px;display:flex;justify-content:space-between;font-size:27px;color:#7b7468}.f b{color:#22252e}""")

def order_cost():
    """The middle price scenario of costs.json: five ways to order, cross-validation average ± spread, final test beside it."""
    S = json.loads((here / "costs.json").read_text())["scenarios"]["Middle"]["methods"]
    rows = [("GB middle", "Gradient boosting, middle forecast", "#f9b791"), ("Prophet middle", "Prophet, middle forecast", "#92bef0"),
            ("GB middle + markup", "Gradient boosting, middle + one markup", "#f9b791"),
            ("GB trained on cost", "Gradient boosting, retrained on the cost", ORANGE), ("Prophet at cost level", "Prophet, at the cost level", BLUE)]
    k, out = 0.62, ""  # pixels per € thousand
    for key, label, color in rows:
        m = S[key]; mean, sd = m["cv_mean"] / 1000, m["cv_sd"] / 1000
        out += (f'<div style="margin:0 0 30px"><div style="font-size:26px;margin-bottom:6px">{label}</div><div style="position:relative;height:44px">'
                f'<div style="position:absolute;left:0;top:0;height:44px;width:{mean * k:.0f}px;background:{color};border-radius:0 5px 5px 0"></div>'
                f'<div style="position:absolute;top:21px;height:2px;background:#191919;left:{(mean - sd) * k:.0f}px;width:{2 * sd * k:.0f}px"></div>'
                f'<div style="position:absolute;top:12px;height:20px;width:2px;background:#191919;left:{(mean - sd) * k:.0f}px"></div>'
                f'<div style="position:absolute;top:12px;height:20px;width:2px;background:#191919;left:{(mean + sd) * k:.0f}px"></div>'
                f'<div style="position:absolute;top:2px;left:{(mean + sd) * k + 22:.0f}px;white-space:nowrap"><b style="font-size:32px">€{mean:.0f}k</b>'
                f'<span style="color:#666;margin-left:18px">± {sd:.0f}k · final month €{m["test"] / 1000:.0f}k</span></div></div></div>')
    shot("metrics-order-cost.png", 1600, 900, f'<div class="c"><h1>Aim at the cost level, not the middle</h1><p class="s">Cost of shortages and leftovers per 28 days, 54 stores. Bar: average of three test periods. Line: ± one standard deviation.</p>{out}'
         '<p class="f">Assumed prices per unit: fresh food €0.30 short, €0.70 left over (level 30%); long-lasting goods €0.30 short, €0.05 left over (level 86%). '
         "Prophet's level is estimated from its 80% range. Kaggle Favorita data, 26 Apr – 15 Aug 2017.</p></div>")

def order_rule():
    card = lambda item, short, left, lvl, note, c: (f'<div style="flex:1;background:#132c50;border-radius:14px;padding:40px 44px"><div style="font-size:44px;font-weight:bold">{item}</div>'
        f'<div style="font-size:30px;color:#b9cbe3;margin:14px 0 26px">€{short} lost per missing unit<br>€{left} lost per leftover unit</div>'
        f'<div style="font-size:120px;font-weight:bold;color:{c};line-height:1">{lvl}</div><div style="font-size:30px;color:#b9cbe3;margin-top:12px">{note}</div></div>')
    shot("metrics-order-rule.png", 1920, 1080, '<div style="height:100vh;background:#0c1f3a;color:#fff;padding:80px 110px;display:flex;flex-direction:column">'
         '<div style="font-size:92px;font-weight:bold;letter-spacing:-2px;line-height:1.05">Don\'t order the middle forecast.</div>'
         '<div style="font-size:46px;color:#b9cbe3;margin:30px 0 60px">Order level = shortage cost ÷ (shortage cost + leftover cost)</div><div style="display:flex;gap:50px">'
         + card("Bread", "0.30", "0.70", "30%", "level: order below the middle", "#ff9255") + card("Rice", "0.30", "0.05", "86%", "level: order above the middle", "#6db3ff")
         + '</div><div style="font-size:30px;color:#b9cbe3;margin-top:auto">Example prices. The level is how often sales should stay below the order (the newsvendor rule).</div></div>')

# ---------- reliability of differences, comparison charts, threshold and cost-level charts ----------
INK, MUTED, GREY = "#191919", "#666666", "#9aa3ad"
plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
COST = json.loads((here / "costs.json").read_text())
CURVE = json.loads((here / "costcurve.json").read_text())
minus = lambda t: t.replace("-", "−")

def rel(label, na, nb, A, B, lower=True, scale=1, unit="", dec=1, absval=False, money=False):
    """One reliability line. A, B = the three cross-validation scores. delta = mean A - mean B, sigma = sqrt(sdA^2 + sdB^2)."""
    d, s = statistics.mean(A) - statistics.mean(B), (statistics.stdev(A) ** 2 + statistics.stdev(B) ** 2) ** .5
    verdict = "reliable" if abs(d) >= 2 * s else "a hint, not proof" if abs(d) >= s else "not reliable (within the noise)"
    f = (lambda x: f"{x * scale:+,.{dec}f}") if not money else (lambda x: f"{x:+,.0f}")
    per = [a - b for a, b in zip(A, B)]
    good = lambda a, b: (abs(a) < abs(b) if absval else a < b) == lower
    wins = sum(good(a, b) for a, b in zip(A, B))
    who, k = (na, wins) if wins >= 2 else (nb, 3 - wins)
    wl = "all 3" if k == 3 else f"{k} of 3"
    sig = f"{s * scale:,.{dec}f}" if not money else f"{s:,.0f}"
    u = f" {unit}" if unit else ""
    return minus(f"{na} vs {nb}, {label}: gap {f(d)} ± {sig}{u} → {verdict}. Per window: {', '.join(f(x) for x in per)}; {who} wins {wl} windows.")

W3 = lambda model, key: scores(model, key)
cls_win = lambda key: [C["windows"][w]["simple_cut"]["Classifier"][key] for w in PERIODS]
def always_no(w):  # accuracy of "never a surge" = share of normal cases, rebuilt from the classifier's counts in that window
    r = C["windows"][w]["simple_cut"]["Classifier"]
    surges = r["TP"] / r["recall"]; normal = r["FP"] / (1 - r["specificity"])
    return normal / (normal + surges)
ALWAYS_NO = [always_no(w) for w in PERIODS]; ALWAYS_NO_TEST = always_no(list(C["windows"])[-1])
net_w = lambda n, c: [C["curves"][n][c]["net_by_window"][w] for w in PERIODS]
cost_w = lambda n, s="Middle": [COST["scenarios"][s]["methods"][n]["windows"][w] for w in PERIODS]
P, G, N = "Prophet", "gradient boosting", "Gradient boosting"
VERDICTS = {
    "mae": lambda: rel("MAE", P, G, W3(P, "MAE"), W3(N, "MAE"), unit="units"),
    "rmse": lambda: rel("RMSE", P, G, W3(P, "RMSE"), W3(N, "RMSE"), unit="units"),
    "bias": lambda: rel("bias", P, G, W3(P, "Bias"), W3(N, "Bias"), scale=100, unit="points", absval=True),
    "wape": lambda: rel("WAPE", P, G, W3(P, "WAPE"), W3(N, "WAPE"), scale=100, unit="points"),
    "mape": lambda: rel("MAPE", P, G, W3(P, "MAPE"), W3(N, "MAPE"), scale=100, unit="points"),
    "rmsle": lambda: rel("RMSLE", P, G, W3(P, "RMSLE"), W3(N, "RMSLE"), dec=3),
    "r2": lambda: rel("R²", P, G, W3(P, "R2"), W3(N, "R2"), lower=False, dec=3),
    "acc": lambda: rel("accuracy", P, G, W3(P, "accuracy"), W3(N, "accuracy"), lower=False, scale=100, unit="points"),
    "prec": lambda: rel("precision", P, G, W3(P, "precision"), W3(N, "precision"), lower=False, scale=100, unit="points"),
    "rec": lambda: rel("recall", P, G, W3(P, "recall"), W3(N, "recall"), lower=False, scale=100, unit="points"),
    "f1": lambda: rel("F1", P, G, W3(P, "F1"), W3(N, "F1"), lower=False, dec=3),
    "auc": lambda: rel("AUC", P, G, W3(P, "AUC"), W3(N, "AUC"), lower=False, dec=3),
    "auc_cls": lambda: rel("AUC", "Classifier", P, cls_win("AUC"), W3(P, "AUC"), lower=False, dec=3),
    "net5": lambda: rel("net gain, false alarm €5", "Classifier", P, net_w("Classifier", "5"), net_w("Prophet", "5"), lower=False, unit="euros", money=True),
    "net10": lambda: rel("net gain, false alarm €10", "Classifier", P, net_w("Classifier", "10"), net_w("Prophet", "10"), lower=False, unit="euros", money=True),
    "net20": lambda: rel("net gain, false alarm €20", "Classifier", P, net_w("Classifier", "20"), net_w("Prophet", "20"), lower=False, unit="euros", money=True),
    "fresh_over": lambda: rel("too many (fresh)", P, G, W3(P, "fresh_over"), W3(N, "fresh_over"), scale=100, unit="per 100 units sold"),
    "fresh_short": lambda: rel("too few (fresh)", P, G, W3(P, "fresh_short"), W3(N, "fresh_short"), scale=100, unit="per 100 units sold"),
    "cost_level": lambda: rel("order cost", "Prophet at the cost level", "gradient boosting trained on the cost", cost_w("Prophet at cost level"), cost_w("GB trained on cost"), scale=1e-3, dec=0, unit="€ thousand"),
    "cost_mid": lambda: rel("order cost", "Prophet at the cost level", "Prophet's middle forecast", cost_w("Prophet at cost level"), cost_w("Prophet middle"), scale=1e-3, dec=0, unit="€ thousand"),
}

def cd(title, na, nb, A, B, **kw):
    """Same inputs as rel(), as keyword arguments for compare.row()."""
    return dict(title=title, a=(na, A), b=(nb, B), **kw)
LOW, HIGH, ZERO = "lower is better", "higher is better", "closer to zero is better"
PTS = dict(scale=100, unit="%", gap_unit=" points")
SOLD = dict(scale=100, unit="", gap_unit=" per 100 sold")
KE = dict(scale=1e-3, dec=0, unit=" k€", gap_unit=" k€")
CLS, PL, GL = "Classifier", "Prophet at the cost level", "gradient boosting trained on the cost"
CARDS = {
    "mae": cd(f"MAE · {LOW}", P, G, W3(P, "MAE"), W3(N, "MAE"), gap_unit=" units"),
    "rmse": cd(f"RMSE · {LOW}", P, G, W3(P, "RMSE"), W3(N, "RMSE"), gap_unit=" units"),
    "bias": cd(f"Bias · {ZERO}", P, G, W3(P, "Bias"), W3(N, "Bias"), absval=True, **PTS),
    "wape": cd(f"WAPE · {LOW}", P, G, W3(P, "WAPE"), W3(N, "WAPE"), **PTS),
    "mape": cd(f"MAPE · {LOW}", P, G, W3(P, "MAPE"), W3(N, "MAPE"), **PTS),
    "rmsle": cd(f"RMSLE · {LOW}", P, G, W3(P, "RMSLE"), W3(N, "RMSLE"), dec=3),
    "r2": cd(f"R² · {HIGH}", P, G, W3(P, "R2"), W3(N, "R2"), lower=False, dec=3),
    "acc": cd(f"Accuracy · {HIGH}", P, G, W3(P, "accuracy"), W3(N, "accuracy"), lower=False, **PTS),
    "prec": cd(f"Precision · {HIGH}", P, G, W3(P, "precision"), W3(N, "precision"), lower=False, **PTS),
    "rec": cd(f"Recall · {HIGH}", P, G, W3(P, "recall"), W3(N, "recall"), lower=False, **PTS),
    "f1": cd(f"F1 · {HIGH}", P, G, W3(P, "F1"), W3(N, "F1"), lower=False, dec=3),
    "auc": cd(f"AUC · {HIGH}", P, G, W3(P, "AUC"), W3(N, "AUC"), lower=False, dec=3),
    "auc_cls": cd(f"AUC · {HIGH}", CLS, P, cls_win("AUC"), W3(P, "AUC"), lower=False, dec=3),
    **{f"net{c}": cd(f"Net gain, false alarm €{c} · {HIGH}", CLS, P, net_w(CLS, str(c)), net_w("Prophet", str(c)), lower=False, dec=0, unit=" €", gap_unit=" €") for c in (5, 10, 20)},
    "fresh_over": cd(f"Too many (fresh) · {LOW}", P, G, W3(P, "fresh_over"), W3(N, "fresh_over"), **SOLD),
    "fresh_short": cd(f"Too few (fresh) · {LOW}", P, G, W3(P, "fresh_short"), W3(N, "fresh_short"), **SOLD),
    "cost_level": cd(f"Order cost · {LOW}", PL, GL, cost_w("Prophet at cost level"), cost_w("GB trained on cost"), **KE),
    "cost_mid": cd(f"Order cost · {LOW}", PL, "Prophet's middle forecast", cost_w("Prophet at cost level"), cost_w("Prophet middle"), **KE),
}
assert CARDS.keys() == VERDICTS.keys()

def derive(name):
    """Alarms, hits, precision, recall, F1 and net gain at every cut-off (average per 28 days, cross-validation).
    The net gain at two false-alarm prices gives the alarm counts: net = 20 TP - c FP."""
    c, S = C["curves"][name], C["cv"]["surges"] / len(PERIODS)
    fp = [(a - b) / 15 for a, b in zip(c["5"]["net"], c["20"]["net"])]
    tp = [(a + 5 * f) / 20 for a, f in zip(c["5"]["net"], fp)]
    return {"cuts": c["cuts"], "tp": tp, "fp": fp, "S": S, "alarms": [t + f for t, f in zip(tp, fp)],
            "prec": [t / (t + f) if t + f > 50 else None for t, f in zip(tp, fp)], "rec": [t / S for t in tp], "f1": [2 * t / (t + f + S) for t, f in zip(tp, fp)]}
_p = derive("Prophet"); _i = _p["cuts"].index(1.2)
assert abs(_p["tp"][_i] * 3 - 7782) < 3 and abs(_p["fp"][_i] * 3 - 7803) < 3  # the derivation reproduces the table counts

def cut33():
    d, i = derive("Classifier"), derive("Classifier")["cuts"].index(.33)
    return (f"At 33% the classifier raises about {d['alarms'][i]:,.0f} alarms per 28 days. About {d['tp'][i]:,.0f} of them meet a real surge "
            f"(precision {d['prec'][i]:.0%}) and the other {d['fp'][i]:,.0f} are false alarms. Those hits are {d['rec'][i]:.0%} of the {d['S']:,.0f} real surges (recall).")
EXTRA = {"cut33": cut33}

def style_axes(ax):
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color("#bbbbbb")
    ax.tick_params(colors=MUTED, labelsize=9, length=0); ax.yaxis.grid(True, color="#e8e8e8", lw=.8); ax.set_axisbelow(True)

def compare_chart(name, title, subtitle, panels, ncols, foot, models_color):
    """One panel per metric, horizontal bars like the comparison cards. panel = (title, unit formatter, [(model, mean, sd or None, final test or None)]).
    Bar = cross-validation average, dashed line = the same average across the panel, whisker = ± one standard deviation, hollow circle = final test."""
    ncols = 2 if len(panels) > 1 else 1
    nrows = -(-len(panels) // ncols)
    ph = max(len(p[2]) for p in panels) * .62 + 1.0
    H = ph * nrows + 1.6
    fig, axes = plt.subplots(nrows, ncols, figsize=(6.4 * ncols if ncols == 2 else 9, H), dpi=150, squeeze=False)
    fig.subplots_adjust(left=.13 if ncols == 2 else .2, right=.97, top=1 - (1.85 if any(len(p) > 3 for p in panels) else 1.45) / H, bottom=.75 / H, hspace=.75, wspace=.42)
    for ax in axes.flat: ax.set_visible(False)
    for ax, (ptitle, fmt, rows, *note) in zip(axes.flat, panels):
        ax.set_visible(True); style_axes(ax); ax.grid(False); ax.grid(axis="x", color="#e6e6e6", lw=.8, zorder=0)
        hi = max(max(m + (s or 0), t if t is not None else m, 0) for _, m, s, t in rows); lo = min(min(m - (s or 0), t if t is not None else m, 0) for _, m, s, t in rows)
        span = (hi - lo) or 1
        n = len(rows)
        for k, (model, m, s, t) in enumerate(rows):
            y = n - 1 - k; c = models_color[model]
            ax.barh(y, m, height=.58, color=c, zorder=2)
            ax.axvline(m, color=c, ls=(0, (4, 3)), lw=1.4, zorder=3, alpha=.9)
            if s: ax.errorbar(m, y, xerr=s, color=INK, capsize=4, lw=1.3, zorder=4)
            if t is not None: ax.plot(t, y, "o", mfc="white", mec=INK, mew=1.5, ms=6.5, zorder=5)
            right = max(m + (s or 0), t if t is not None else m, m)
            ax.text(right + span * .04, y, fmt(m) + (f" ± {fmt(s, True)}" if s else ""), va="center", ha="left", fontsize=9.5, color=INK,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1.2), zorder=6)
        ax.set_yticks(range(n)); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=10)
        for lab, r in zip(ax.get_yticklabels(), rows[::-1]): lab.set_color(models_color[r[0]] if models_color[r[0]] != GREY else MUTED); lab.set_fontweight("bold")
        ax.set_xlim(lo - span * .04 if lo < 0 else 0, min(hi + span * .55, 1.0) if 0 <= lo and hi <= 1 else hi + span * .55); ax.set_ylim(-.6, n - .4)
        if fmt(.5).endswith("%") and abs(hi) < 5: ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%".replace("-", "−"))
        ax.axvline(0, color="#777777", lw=.9, zorder=1); ax.tick_params(axis="y", length=0)
        ax.set_title(ptitle, loc="left", fontsize=12, fontweight="bold", color=INK, pad=24 if note else 8)
        if note: ax.text(0, 1.03, note[0], transform=ax.transAxes, fontsize=10, color=MUTED, va="bottom")
    fig.text(.03, 1 - .5 / H, title, fontsize=19, fontweight="bold", color=INK)
    fig.text(.03, 1 - .85 / H, subtitle, fontsize=10.5, color=MUTED)
    fig.text(.03, .2 / H, foot, fontsize=8.5, color=MUTED, va="bottom", wrap=True)
    fig.savefig(here / name, facecolor="white"); plt.close(fig)

def cv_row(model, key, label=None, color_key=None):
    s = scores(model, key); return (label or model, statistics.mean(s), statistics.stdev(s), data["test"][model][key])

def comparison_charts():
    colors = {"Weekday average": GREY, "Prophet": BLUE, "Gradient boosting": ORANGE, "Classifier": "#7a4cc2", "Always no surge": GREY}
    three = lambda key: [cv_row("Weekday mean", key, "Weekday average"), cv_row("Prophet", key), cv_row("Gradient boosting", key)]
    pc, un, de = (lambda v, sd=False: f"{v * 100:.1f}%".replace("-", "−")), (lambda v, sd=False: f"{v:.1f}".replace("-", "−")), (lambda v, sd=False: f"{v:.3f}")
    foot = "Bar and whisker: cross-validation, average ± spread (standard deviation) of three 28-day periods. Hollow circle: final test. Lower is better in every panel."
    compare_chart("metrics-cmp-number.png", "Predicting a number: three models, six metrics", "Each metric has its own scale, so each gets its own panel.",
                  [("MAE (units)", un, three("MAE")), ("RMSE (units)", un, three("RMSE")), ("Bias (0 = no lean)", lambda v, sd=False: (f"{v * 100:.1f}%" if sd else f"{v * 100:+.1f}%").replace("-", "−"), three("Bias")),
                   ("WAPE", pc, three("WAPE")), ("MAPE", pc, three("MAPE")), ("RMSLE", de, three("RMSLE"))], 3, foot, colors)
    # range: final test only, so no whiskers
    t = lambda key, f=1: [("Prophet", data["test"]["Prophet"][key] * f, None, None), ("Gradient boosting", data["test"]["Gradient boosting"][key] * f, None, None)]
    note = "Final test, 19 July – 15 August 2017. Not cross-validated."
    compare_chart("metrics-cmp-coverage.png", "Coverage: does the 80% range catch 80%?", "Final test only, so there is no spread to draw.",
                  [("Coverage of the 80% range (target 80%)", pc, t("coverage_sold"), "Gradient boosting closer to 80% · one period, reliability unknown")], 1,
                  note + " Days with sales only.", colors)
    compare_chart("metrics-cmp-pinball.png", "Pinball loss: is the upper edge set well?", "Final test only, so there is no spread to draw.",
                  [("Pinball loss at P90 (lower is better)", un, t("pinball90"), "Prophet lower · one period, reliability unknown")], 1, note, colors)
    # yes/no
    cls_auc = [C["auc_by_window"][w]["Classifier"] for w in PERIODS]
    row = lambda model, key: cv_row(model, key)
    an = ("Always no surge", statistics.mean(ALWAYS_NO), statistics.stdev(ALWAYS_NO), ALWAYS_NO_TEST)
    compare_chart("metrics-cmp-yes-no.png", "Predicting yes or no: surge alarms", "Prophet and gradient boosting with the line at +20%; the classifier appears where the text uses it (AUC).",
                  [("Accuracy", pc, [an, row("Prophet", "accuracy"), row("Gradient boosting", "accuracy")]), ("Precision", pc, [row("Prophet", "precision"), row("Gradient boosting", "precision")]),
                   ("Recall", pc, [("Always no surge", 0, 0, 0), row("Prophet", "recall"), row("Gradient boosting", "recall")]), ("F1", de, [row("Prophet", "F1"), row("Gradient boosting", "F1")]),
                   ("AUC (0.5 = guessing)", de, [("Prophet", *row("Prophet", "AUC")[1:]), ("Gradient boosting", *row("Gradient boosting", "AUC")[1:]),
                                                  ("Classifier", statistics.mean(cls_auc), statistics.stdev(cls_auc), C["test"]["simple_cut"]["Classifier"]["AUC"])])], 3,
                  "Bar and whisker: cross-validation, average ± spread of three 28-day periods. Hollow circle: final test. Higher is better in every panel. Surge = 20%+ above usual.", colors)

def threshold_pr():
    """Precision and recall at every cut-off, one panel per model, with the best net-gain cut-off and the best F1 marked."""
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 5.8), dpi=150); fig.subplots_adjust(left=.05, right=.975, top=.79, bottom=.25, wspace=.2)
    cfg = [("Classifier", "#5a2f9e", "Alarm when the chance of a surge is at least", lambda x: f"{x:.0%}"), ("Prophet", "#1655a8", "Alarm when the forecast is this much above usual", lambda x: f"{x - 1:+.0%}".replace("-", "−")),
           ("Gradient boosting", "#c2470f", "Alarm when the forecast is this much above usual", lambda x: f"{x - 1:+.0%}".replace("-", "−"))]
    for ax, (name, color, xl, fx) in zip(axes, cfg):
        d = derive(name); style_axes(ax)
        for sp in ("left", "bottom"): ax.spines[sp].set_color("#333333"); ax.spines[sp].set_linewidth(1.2)
        ax.tick_params(colors=INK, labelsize=11); ax.yaxis.grid(True, color="#cfcfcf", lw=.9)
        pts = [(x, p) for x, p in zip(d["cuts"], d["prec"]) if p is not None]
        ax.plot(*zip(*pts), color=color, lw=3.2, label="Precision: share of alarms that were right"); ax.plot(d["cuts"], d["rec"], color=color, lw=3.2, ls=(0, (4, 2)), label="Recall: share of surges that got an alarm")
        bn = C["curves"][name]["10"]["best_cut"]; bf = d["cuts"][max(range(len(d["f1"])), key=d["f1"].__getitem__)]
        for x, txt, y, c in ((bn, f"most money: {fx(bn)}", .1, INK), (bf, f"best F1 score: {fx(bf)}", .02, "#222222")):
            left = x < (d["cuts"][0] + d["cuts"][-1]) / 2; dx = .012 * (d["cuts"][-1] - d["cuts"][0])
            ax.axvline(x, color=c, lw=1.6, ls=":")
            ax.text(x + dx if left else x - dx, y, txt, fontsize=10.5, color=c, fontweight="bold", va="bottom", ha="left" if left else "right", bbox=dict(fc="white", ec="none", pad=1.5))
        ax.set_ylim(0, 1.02); ax.set_xlim(d["cuts"][0], d["cuts"][-1]); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
        ax.xaxis.set_major_locator(plt.MaxNLocator(5)); ax.xaxis.set_major_formatter(lambda v, _, f=fx: f(v)); ax.set_xlabel(xl, fontsize=11, color=INK); ax.set_title(name, loc="left", fontsize=13, fontweight="bold", color=INK)
        ax.plot([], [], color=INK, lw=2.6, label="Precision: share of alarms that were right", ls="-"); ax.plot([], [], color=INK, lw=2.6, ls=(0, (4, 2)), label="Recall: share of surges that got an alarm")
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h[-2:], l[-2:], loc="lower center", ncol=2, fontsize=11.5, frameon=False, labelcolor=INK, bbox_to_anchor=(.5, .045))
    fig.text(.05, .935, "Raise the bar: fewer alarms, but more of them are right", fontsize=19, fontweight="bold", color=INK)
    fig.text(.05, .88, "Move right and the model needs more before it raises an alarm. Dotted lines: the bar that earns the most money, and the bar with the best F1 score.", fontsize=10.5, color="#333333")
    fig.text(.05, .015, "Money: a right alarm earns €20, a false alarm costs €10. Average of three test periods. Precision stops where the model raises no alarms at all.", fontsize=9.5, color="#333333")
    fig.savefig(here / "metrics-threshold-pr.png", facecolor="white"); plt.close(fig)

def order_level():
    """Expected order cost at every stock level for the three price scenarios (gradient boosting quantile forecasts, cross-validation)."""
    shades = {"Cheap leftovers": "#7db4f0", "Middle": BLUE, "Costly leftovers": "#0d3f7a"}
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.6), dpi=150); fig.subplots_adjust(left=.07, right=.985, top=.76, bottom=.2, wspace=.16)
    for ax, (g, title) in zip(axes, (("fresh", "Fresh food"), ("long", "Long-lasting goods"))):
        style_axes(ax)
        for s, color in shades.items():
            v = CURVE["scenarios"][s][g]; xs = CURVE["alphas"]; ys = [v["cost"][str(a)]["cv_mean"] / 1000 for a in xs]
            ax.plot(xs, ys, color=color, lw=2.6, marker="o", ms=4, label=f"{s}: short €{v['cu']:.2f}, left over €{v['co']:.2f}")
            best = min(range(len(xs)), key=ys.__getitem__); assert abs(xs[best] - v["critical"]) < 1e-9  # the cheapest level is the critical ratio
            ax.plot(xs[best], ys[best], "o", ms=11, color=color, mec="white", mew=2, zorder=5)
            ax.annotate(f"{v['critical']:.0%}", (xs[best], ys[best]), xytext=(0, -22), textcoords="offset points", ha="center", fontsize=9, fontweight="bold", color=color, bbox=dict(fc="white", ec="none", pad=1, alpha=.85), zorder=6)
        ax.set_xlabel("Order level: how often sales should stay below the order", fontsize=9.5, color=MUTED); ax.set_xticks(CURVE["alphas"]); ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
        ax.tick_params(axis="x", labelsize=8.5); ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK); ax.set_ylim(0, None)
        ax.legend(loc="upper center" if g == "fresh" else "upper right", fontsize=8.5, frameon=False)
    axes[0].set_ylabel("Cost, € thousand per 28 days", fontsize=9.5, color=MUTED)
    fig.text(.07, .92, "The cheapest order level moves with the price of a leftover", fontsize=19, fontweight="bold", color=INK)
    fig.text(.07, .865, "Cost of shortages plus leftovers at each level, average of three cross-validation periods. Dot = cheapest level = shortage cost ÷ (shortage + leftover cost).", fontsize=10, color=MUTED)
    fig.text(.07, .03, "Gradient boosting trained at each level (quantile forecasts). Invented prices per unit. 54 stores, all families of the group, Kaggle Favorita data.", fontsize=8.5, color=MUTED)
    fig.savefig(here / "metrics-order-level.png", facecolor="white"); plt.close(fig)

DECK = "https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html"

md = (here / "article.md").read_text()
md = re.sub(r"\{\{v:(\w+)\}\}", lambda m: VERDICTS[m[1]](), md)
def card_images(m):
    keys = m[1].split(",")
    name = "cmp-" + "-".join(keys)
    cards(name, [CARDS[k] for k in keys])
    return f"![Comparison with uncertainty]({name}.png)"
md = re.sub(r"\{\{c:([\w,]+)\}\}", card_images, md)
md = re.sub(r"\{\{x:(\w+)\}\}", lambda m: EXTRA[m[1]](), md)
assert "{{" not in md

html = mistune.create_markdown(plugins=["table"])(md).replace("<h2>📘 7. The metrics at a glance", '<h2 id="the-metrics-at-a-glance">📘 7. The metrics at a glance')
tables = re.findall(r"<table>.*?</table>", html, re.S)
assert len(tables) == 8
RECIPE = next(t for t in tables if "Ask a question someone will act on" in t)
GLANCE = html.index('id="the-metrics-at-a-glance"')
REF_START = next(i for i, t in enumerate(tables) if html.index(t) > GLANCE)  # the three reference tables follow this heading

comparison_charts(); threshold_pr(); order_level()
puzzle(); alarms(); cost(); net_gain(); curves(); cover(); order_cost(); order_rule()
shot("metrics-recipe.png", 1600, 890, f'<div class="c"><h1>How to build a yes/no model</h1><p class="s">Seven steps that work for almost any yes/no question</p>{RECIPE}</div>', "td:first-child{font-size:23px;font-weight:bold;white-space:normal;width:32%}")
subprocess.run([sys.executable, here / "chart.py"], check=True)
REFERENCE = [("metrics-table-number.png", "Metrics for predicting a number", "F = forecast, A = actual value, Σ = add them all up", 800),
             ("metrics-table-range.png", "Metrics for predicting a range", "F = forecast, A = actual value, q = the edge you score, such as 0.9", 440),
             ("metrics-table-yes-no.png", "Metrics for predicting yes or no", "TP = correct alarm, FP = false alarm, FN = missed event, TN = correctly no alarm", 770)]
for (name, title, sub, height), table in zip(REFERENCE, tables[REF_START:REF_START + 3]):
    table = table.replace("F − A", "F&nbsp;−&nbsp;A").replace("A − F", "A&nbsp;−&nbsp;F").replace("1 + ", "1&nbsp;+&nbsp;")
    shot(name, 1800, height, f'<div class="c"><h1>{title}</h1><p class="s">{sub}</p>{table}</div>')

# article.html: one self-contained page to read
page = re.sub(r'src="((?:metrics|cmp)-[\w-]+\.png)"', lambda m: f'src="data:image/png;base64,{base64.b64encode((here / m[1]).read_bytes()).decode()}"', html)
STYLE = """body{max-width:1080px;margin:0 auto;padding:40px 24px;font:17px/1.6 -apple-system,"Helvetica Neue",Arial,sans-serif;color:#191919;background:#fff}
p,ul,ol,h1,h2,h3{max-width:760px}img{max-width:100%}h2{margin-top:2em}table{border-collapse:collapse;margin:1.2em 0;font-size:14px;line-height:1.4}
th,td{border-bottom:1px solid #ddd;padding:8px 10px;vertical-align:top;text-align:left}th{background:#f4f6f8}a{color:#1a66bd}"""
(here / "article.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Beyond Accuracy: Evaluating Forecasting Models for Business Decisions</title><style>{STYLE}</style></head><body>{page}</body></html>')

# linkedin.html: no tables; result tables become bullets, reference tables become images
def bullets(table):
    rows = [re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S) for r in re.findall(r"<tr>(.*?)</tr>", table, re.S)]
    one = len(rows[0]) == 2  # a single value column: the header would only repeat itself
    items = "".join(f"<li><strong>{r[0]}</strong>: " + ", ".join((v if one else f"{h} {v}") for h, v in zip(rows[0][1:], r[1:]) if v != "–") + "</li>" for r in rows[1:])
    if len(rows) == 2:
        return items.replace("<li>", "<p>").replace("</li>", "</p>")
    return f"<p>{rows[0][0] or 'The results'}:</p><ul>{items}</ul>"
li = html
for i, t in enumerate(tables):
    li = li.replace(t, "<p>[[metrics-puzzle.png]]</p>" if i == 0 else "<p>[[metrics-recipe.png]]</p>" if t == RECIPE else f"<p>[[{REFERENCE[i - REF_START][0]}]]</p>" if REF_START <= i < REF_START + 3 else bullets(t), 1)
li = re.sub(r'<p><img src="([\w.-]+)"[^>]*></p>', r"<p>[[\1]]</p>", li)
li = re.sub(r"<h1>.*?</h1>\s*", "", li, flags=re.S)
li = re.sub(r'<a href="#[^"]*">(.*?)</a>', r"\1", li).replace("In a hurry? Jump to the metrics at a glance, one", 'In a hurry? Scroll down to "The metrics at a glance", one')
(here / "linkedin.html").write_text(li)
print(re.findall(r"\[\[.*?\]\]", li), len(li))
