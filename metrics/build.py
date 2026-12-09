"""Build the images, article.html and linkedin.html from article.md and metrics.json. Needs Google Chrome.
    uv run python metrics/build.py"""
import base64, json, re, statistics, subprocess, sys, tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mistune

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
    sd = lambda n, c: statistics.stdev(d[n][c]["net_by_window"].values())
    for c in ("5", "10", "20"):
        bars = "".join(f'<div style="display:flex;align-items:center;margin:7px 0"><span style="width:230px">{n}</span>'
                       f'<span style="background:{color};height:30px;border-radius:0 4px 4px 0;width:{d[n][c]["best_net"] / top * 480:.0f}px"></span>'
                       f'<b style="margin-left:14px">€{d[n][c]["best_net"]:,}</b><span style="margin-left:8px;color:#666">± {sd(n, c):,.0f}</span><span style="margin-left:14px;color:#666">final test €{d[n][c]["test_net"]:,}</span></div>' for n, color in names)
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
                     f'<td><b>{fmt(d[c]["best_cut"])}</b></td><td>€{d[c]["best_net"]:,} ± {statistics.stdev(d[c]["net_by_window"].values()):,.0f}</td><td>€{d[c]["test_net"]:,}</td></tr>')
        for c, color in shades.items():  # peaks on top of all lines
            svg += f'<circle cx="{px(d[c]["best_cut"])}" cy="{py(d[c]["best_net"])}" r="9" fill="{color}" stroke="#fff" stroke-width="3"/>'
        panels += (f'<div style="width:{W}px"><b style="font-size:32px">{name}</b><div style="color:#666;font-size:21px">{sub}</div><svg viewBox="0 0 {W} {H + 60}" width="{W}">{svg}</svg>'
                   f'<table><tr><th>False alarm</th><th>Best cut-off</th><th>Net gain</th><th>Final test</th></tr>{rows}</table></div>')
    shot("metrics-threshold.png", 1880, 1130, f'<div class="c"><h1>The best cut-off moves with the cost of a false alarm</h1>'
         f'<p class="s">Net gain per 28 days at every cut-off, if a correct alarm earns €{C["gain"]}. Lines and net gain: average of the three cross-validation periods, ± their spread. Dot = the best cut-off.</p><div style="display:flex;gap:40px">{panels}</div>'
         '<p class="f">Invented prices. "Final test" is what the same cut-off earned in the next 28 days, which were not used to choose it. Losses beyond −€20k are cut off.</p></div>',
         "svg{overflow:visible}table{font-size:21px}th{font-size:18px;padding:8px 10px}td{padding:8px 10px}")

def cover():
    """Title on the left, the classifier's real net-gain curves on the right."""
    d, W, H, lo, hi = C["curves"]["Classifier"], 900, 700, -6000, 56000
    px, py = lambda x: 20 + x / 0.85 * (W - 40), lambda v: 20 + (hi - v) / (hi - lo) * (H - 40)
    svg = f'<clipPath id="k"><rect x="0" y="0" width="{W}" height="{py(lo)}"/></clipPath><line x1="0" x2="{W}" y1="{py(0)}" y2="{py(0)}" stroke="#4b6283" stroke-width="2"/>'
    peaks = ""
    for c, color in [("5", "#6db3ff"), ("10", "#2fd3ae"), ("20", "#ff9255")]:
        pts = " ".join(f"{px(x):.1f},{py(v):.1f}" for x, v in zip(d["cuts"], d[c]["net"]) if x <= .85)
        x, y = px(d[c]["best_cut"]), py(d[c]["best_net"])
        svg += f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="9" stroke-linejoin="round" clip-path="url(#k)"/>'
        peaks += (f'<line x1="{x}" x2="{x}" y1="{y}" y2="{py(0)}" stroke="{color}" stroke-width="2" stroke-dasharray="4 9"/><circle cx="{x}" cy="{y}" r="17" fill="{color}" stroke="#0c1f3a" stroke-width="6"/>'
                  f'<text x="{x + 16}" y="{y + min(155, py(0) - y - 36)}" font-size="46" font-weight="bold" style="fill:#fff">{d[c]["best_cut"]:.0%}</text>')
    shot("metrics-cover.png", 1920, 1080, f'<div style="height:100vh;background:#0c1f3a;color:#fff;display:flex;align-items:center;padding:0 80px 0 110px;gap:50px"><div style="width:800px;flex:none">'
         '<div style="font-size:118px;font-weight:bold;line-height:1.03;letter-spacing:-3px">A good fit is not enough.</div><div style="font-size:50px;line-height:1.25;color:#b9cbe3;margin-top:40px">The best forecast depends on your business goal.</div>'
         '<div style="font-size:34px;color:#b9cbe3;margin-top:70px;border-top:2px solid #4b6283;padding-top:28px">15 metrics, from error to net gain</div></div>'
         f'<div><svg viewBox="0 0 {W} {H}" width="{W}" style="overflow:visible">{svg}{peaks}</svg><div style="font-size:30px;color:#b9cbe3;margin-top:8px">One model, three costs of a false alarm, three best cut-offs</div></div></div>')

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
    return minus(f"{na} vs {nb}, {label}: Δ = {f(d)} ± {sig}{u} → {verdict}. Window by window Δ = {', '.join(f(x) for x in per)}; {who} wins {wl} windows.")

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
    """One panel per metric. panel = (title, unit formatter, [(model, mean, sd or None, final test or None)]). Bars = cross-validation average,
    whisker = ± one standard deviation, hollow circle = final test. Same look as the order-cost chart."""
    nrows = -(-len(panels) // ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(4.2 * ncols, 3.6 * nrows + 1.4), dpi=150, squeeze=False)
    fig.subplots_adjust(left=.06, right=.98, top=1 - 1.45 / (3.6 * nrows + 1.4), bottom=1.0 / (3.6 * nrows + 1.4), hspace=.62, wspace=.28)
    for ax in axes.flat: ax.set_visible(False)
    for ax, (ptitle, fmt, rows) in zip(axes.flat, panels):
        ax.set_visible(True); style_axes(ax)
        top = max(max(m + (s or 0), t if t is not None else m, 0) for _, m, s, t in rows); bot = min(min(m - (s or 0), t if t is not None else m, 0) for _, m, s, t in rows)
        span = top - bot
        for k, (model, m, s, t) in enumerate(rows):
            ax.bar(k, m, width=.62, color=models_color[model], zorder=2)
            if s: ax.errorbar(k, m, yerr=s, color=INK, capsize=4, lw=1.4, zorder=3)
            if t is not None: ax.plot(k, t, "o", mfc="white", mec=INK, mew=1.6, ms=7, zorder=4)
            hi = max(m + (s or 0), t if t is not None else m, m)
            ax.text(k, hi + span * .03, fmt(m) + (f"\n± {fmt(s, True)}" if s else ""), ha="center", va="bottom", fontsize=8.5, color=INK, fontweight="bold", linespacing=1.15)
        ax.set_xticks(range(len(rows))); ax.set_xticklabels([r[0].replace(" ", "\n", 1) if len(r[0]) > 9 else r[0] for r in rows], fontsize=8.5, color=INK)
        ax.set_ylim(bot - span * .04 if bot < 0 else 0, top + span * .34); ax.set_xlim(-.6, len(rows) - .4)
        if fmt(.5).endswith("%"): ax.yaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%".replace("-", "−")) if abs(top) < 5 else None
        ax.axhline(0, color="#777777", lw=.9, zorder=1); ax.set_title(ptitle, loc="left", fontsize=11.5, fontweight="bold", color=INK, pad=8)
    H = 3.6 * nrows + 1.4
    fig.text(.06, 1 - .5 / H, title, fontsize=19, fontweight="bold", color=INK)
    fig.text(.06, 1 - .85 / H, subtitle, fontsize=10.5, color=MUTED)
    fig.text(.06, .012, foot, fontsize=8.5, color=MUTED, va="bottom")
    fig.savefig(here / name, facecolor="white"); plt.close(fig)

def cv_row(model, key, label=None, color_key=None):
    s = scores(model, key); return (label or model, statistics.mean(s), statistics.stdev(s), data["test"][model][key])

def comparison_charts():
    colors = {"Weekday average": GREY, "Prophet": BLUE, "Gradient boosting": ORANGE, "Classifier": AQUA, "Always no surge": GREY}
    three = lambda key: [cv_row("Weekday mean", key, "Weekday average"), cv_row("Prophet", key), cv_row("Gradient boosting", key)]
    pc, un, de = (lambda v, sd=False: f"{v * 100:.1f}%".replace("-", "−")), (lambda v, sd=False: f"{v:.1f}".replace("-", "−")), (lambda v, sd=False: f"{v:.3f}")
    foot = "Bar and whisker: cross-validation, average ± spread (standard deviation) of three 28-day periods. Hollow circle: final test. Lower is better in every panel."
    compare_chart("metrics-cmp-number.png", "Predicting a number: three models, six metrics", "Each metric has its own scale, so each gets its own panel.",
                  [("MAE (units)", un, three("MAE")), ("RMSE (units)", un, three("RMSE")), ("Bias (0 = no lean)", lambda v, sd=False: (f"{v * 100:.1f}%" if sd else f"{v * 100:+.1f}%").replace("-", "−"), three("Bias")),
                   ("WAPE", pc, three("WAPE")), ("MAPE", pc, three("MAPE")), ("RMSLE", de, three("RMSLE"))], 3, foot, colors)
    # range: final test only, so no whiskers
    t = lambda key, f=1: [("Prophet", data["test"]["Prophet"][key] * f, None, None), ("Gradient boosting", data["test"]["Gradient boosting"][key] * f, None, None)]
    compare_chart("metrics-cmp-range.png", "Predicting a range: one period only", "These scores exist for the final test only, so there is no spread to draw.",
                  [("Coverage of the 80% range (target 80%)", lambda v, sd=False: f"{v:.1f}%", t("coverage_sold", 100)), ("Pinball loss at P90 (lower is better)", un, t("pinball90"))], 2,
                  "Final test, 19 July – 15 August 2017. Coverage counts days with sales only. Not cross-validated.", colors)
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
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 5.2), dpi=150); fig.subplots_adjust(left=.05, right=.99, top=.78, bottom=.2, wspace=.2)
    cfg = [("Classifier", AQUA, "Alarm from this chance of a surge", lambda x: f"{x:.0%}"), ("Prophet", BLUE, "Alarm from this forecast, compared with usual", lambda x: f"{x - 1:+.0%}".replace("-", "−")),
           ("Gradient boosting", ORANGE, "Alarm from this forecast, compared with usual", lambda x: f"{x - 1:+.0%}".replace("-", "−"))]
    for ax, (name, color, xl, fx) in zip(axes, cfg):
        d = derive(name); style_axes(ax)
        pts = [(x, p) for x, p in zip(d["cuts"], d["prec"]) if p is not None]
        ax.plot(*zip(*pts), color=color, lw=2.6, label="Precision (alarms that are real)"); ax.plot(d["cuts"], d["rec"], color=color, lw=2.6, ls=(0, (4, 2)), label="Recall (surges caught)")
        bn = C["curves"][name]["10"]["best_cut"]; bf = d["cuts"][max(range(len(d["f1"])), key=d["f1"].__getitem__)]
        for x, txt, y, c in ((bn, f"best net gain, €10 false alarm: {fx(bn)}", .1, INK), (bf, f"best F1: {fx(bf)}", .02, "#8a8a8a")):
            left = x < (d["cuts"][0] + d["cuts"][-1]) / 2; dx = .012 * (d["cuts"][-1] - d["cuts"][0])
            ax.axvline(x, color=c, lw=1.2, ls=":")
            ax.text(x + dx if left else x - dx, y, txt, fontsize=8.5, color=c, va="bottom", ha="left" if left else "right", bbox=dict(fc="white", ec="none", pad=1.5))
        ax.set_ylim(0, 1.02); ax.set_xlim(d["cuts"][0], d["cuts"][-1]); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
        ax.xaxis.set_major_formatter(lambda v, _, f=fx: f(v)); ax.set_xlabel(xl, fontsize=9.5, color=MUTED); ax.set_title(name, loc="left", fontsize=13, fontweight="bold", color=INK)
        ax.plot([], [], color=INK, lw=2.6, label="Precision (alarms that are real)", ls="-"); ax.plot([], [], color=INK, lw=2.6, ls=(0, (4, 2)), label="Recall (surges caught)")
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h[-2:], l[-2:], loc="lower center", ncol=2, fontsize=10, frameon=False, bbox_to_anchor=(.5, .06))
    fig.text(.05, .93, "Raise the bar and the alarms get safer but fewer", fontsize=19, fontweight="bold", color=INK)
    fig.text(.05, .875, "Precision and recall at every cut-off, average of three cross-validation periods. Dotted lines: the cut-off with the best net gain (false alarm €10, correct alarm €20) and the best F1.", fontsize=10, color=MUTED)
    fig.text(.05, .015, "Where nothing is flagged, precision is not drawn. Counts rebuilt from the net-gain curves in classify.json.", fontsize=8.5, color=MUTED)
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
md = re.sub(r"\{\{x:(\w+)\}\}", lambda m: EXTRA[m[1]](), md)
assert "{{" not in md

html = mistune.create_markdown(plugins=["table"])(md).replace("<h2>📘 The metrics at a glance", '<h2 id="the-metrics-at-a-glance">📘 The metrics at a glance')
tables = re.findall(r"<table>.*?</table>", html, re.S)
assert len(tables) == 13
RECIPE = next(t for t in tables if "Ask a question someone will act on" in t)

comparison_charts(); threshold_pr(); order_level()
puzzle(); alarms(); cost(); net_gain(); curves(); cover(); order_cost(); order_rule()
shot("metrics-recipe.png", 1600, 890, f'<div class="c"><h1>How to build a yes/no model</h1><p class="s">Seven steps that work for almost any yes/no question</p>{RECIPE}</div>', "td:first-child{font-size:23px;font-weight:bold;white-space:normal;width:32%}")
subprocess.run([sys.executable, here / "chart.py"], check=True)
REFERENCE = [("metrics-table-number.png", "Metrics for predicting a number", "F = forecast, A = actual value, Σ = add them all up", 1110),
             ("metrics-table-range.png", "Metrics for predicting a range", "F = forecast, A = actual value, q = the edge you score, such as 0.9", 530),
             ("metrics-table-yes-no.png", "Metrics for predicting yes or no", "TP = correct alarm, FP = false alarm, FN = missed event, TN = correctly no alarm", 1010)]
for (name, title, sub, height), table in zip(REFERENCE, tables[-3:]):
    table = table.replace("F − A", "F&nbsp;−&nbsp;A").replace("A − F", "A&nbsp;−&nbsp;F").replace("1 + ", "1&nbsp;+&nbsp;")
    shot(name, 1800, height, f'<div class="c"><h1>{title}</h1><p class="s">{sub}</p>{table}</div>')

# article.html: one self-contained page to read
page = re.sub(r'src="(metrics-[\w-]+\.png)"', lambda m: f'src="data:image/png;base64,{base64.b64encode((here / m[1]).read_bytes()).decode()}"', html)
STYLE = """body{max-width:1080px;margin:0 auto;padding:40px 24px;font:17px/1.6 -apple-system,"Helvetica Neue",Arial,sans-serif;color:#191919;background:#fff}
p,ul,ol,h1,h2,h3{max-width:760px}img{max-width:100%}h2{margin-top:2em}table{border-collapse:collapse;margin:1.2em 0;font-size:14px;line-height:1.4}
th,td{border-bottom:1px solid #ddd;padding:8px 10px;vertical-align:top;text-align:left}th{background:#f4f6f8}a{color:#1a66bd}"""
(here / "article.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>From Statistics to Business Decisions: how to judge a sales forecast</title><style>{STYLE}</style></head><body>{page}</body></html>')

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
    li = li.replace(t, "<p>[[metrics-puzzle.png]]</p>" if i == 0 else "<p>[[metrics-recipe.png]]</p>" if t == RECIPE else f"<p>[[{REFERENCE[i - len(tables) + 3][0]}]]</p>" if i >= len(tables) - 3 else bullets(t), 1)
li = re.sub(r'<p><img src="([\w.-]+)"[^>]*></p>', r"<p>[[\1]]</p>", li)
li = re.sub(r"<h1>.*?</h1>\s*", "", li, flags=re.S)
li = re.sub(r'<a href="#[^"]*">(.*?)</a>', r"\1", li).replace("In a hurry? Jump to the metrics at a glance, one", 'In a hurry? Scroll down to "The metrics at a glance", one')
(here / "linkedin.html").write_text(li)
print(re.findall(r"\[\[.*?\]\]", li), len(li))
