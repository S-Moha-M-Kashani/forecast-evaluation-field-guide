"""Build the images, article.html and linkedin.html from article.md and metrics.json. Needs Google Chrome.
    uv run python metrics/build.py"""
import base64, json, re, subprocess, sys, tempfile
from pathlib import Path

import mistune

here = Path(__file__).parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
data = json.loads((here / "metrics.json").read_text())
C = json.loads((here / "classify.json").read_text())
P, G = data["cv"]["Prophet"], data["cv"]["Gradient boosting"]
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
    cell = lambda v, color, name: f'<div><b>{name}</b><br>{waffle(round(v * 100), color)}<div><b style="font-size:40px">{v:.0%}</b></div></div>'
    col = lambda key, title, sub: (f'<div><b style="font-size:32px">{title}</b><p class="s" style="margin:4px 0 22px">{sub}</p><div style="display:flex;gap:44px">'
                                   f'{cell(P[key], BLUE, "Prophet")}{cell(G[key], ORANGE, "Gradient boosting")}</div></div>')
    shot("metrics-alarms.png", 1500, 830, f'<div class="c"><h1>Better alarms, or more surges caught?</h1><p class="s">Each square is 1 in 100. Coloured squares are the good ones.</p>'
         f'<div style="display:flex;gap:90px">{col("recall", "Recall", "Of 100 real surges, how many were caught?")}{col("precision", "Precision", "Of 100 alarms, how many were real?")}</div>'
         '<p class="f">Surge = 20% or more above the usual weekday, for series selling 10+ units a day. Cross-validation, three periods of 28 days, Kaggle Favorita data.</p></div>')

def cost():
    xs, panels = (1, 6), ""
    px, py = lambda r: 60 + (r - 1) * 110, lambda c: 440 - c * 8
    for split, title in [("cv", "Cross-validation, three periods"), ("test", "Final test, one period")]:
        p, g = ([data[split][n]["fresh_over"] * 100 + data[split][n]["fresh_short"] * 100 * r for r in xs] for n in ("Prophet", "Gradient boosting"))
        be = data[split]["extra"]["break_even_cost_ratio"]
        crosses = 1 < be < 6
        assert crosses or (p[0] < g[0] and p[1] < g[1])
        svg = "".join(f'<line x1="60" x2="610" y1="{py(c)}" y2="{py(c)}" stroke="{"#999" if c == 0 else "#e6e6e6"}"/><text x="48" y="{py(c) + 8}" text-anchor="end" font-size="21" style="fill:#666">{c}</text>' for c in (0, 10, 20, 30, 40))
        svg += "".join(f'<text x="{px(r)}" y="474" text-anchor="middle" font-size="21" style="fill:#666">{r}×</text>' for r in range(1, 7))
        svg += "".join(f'<line x1="{px(1)}" y1="{py(v[0])}" x2="{px(6)}" y2="{py(v[1])}" stroke="{c}" stroke-width="5" stroke-linecap="round"/>' for v, c in ((p, BLUE), (g, ORANGE)))
        if crosses:
            y = py(data[split]["Prophet"]["fresh_over"] * 100 + data[split]["Prophet"]["fresh_short"] * 100 * be)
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
                       f'<span style="background:{color};height:30px;border-radius:0 4px 4px 0;width:{d[n][c]["best_net"] / top * 700:.0f}px"></span>'
                       f'<b style="margin-left:14px">€{d[n][c]["best_net"]:,}</b><span style="margin-left:14px;color:#666">final test €{d[n][c]["test_net"]:,}</span></div>' for n, color in names)
        groups += f'<div style="margin-bottom:24px"><b style="font-size:28px">A false alarm costs €{c}</b>{bars}</div>'
    shot("metrics-net.png", 1400, 890, f'<div class="c"><h1>What the surge alarms would earn</h1><p class="s">Net gain per 28 days compared with never acting, if a correct alarm earns €{C["gain"]}. Bars: cross-validation, average of three periods.</p>{groups}'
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
                     f'<td><b>{fmt(d[c]["best_cut"])}</b></td><td>€{d[c]["best_net"]:,}</td><td>€{d[c]["test_net"]:,}</td></tr>')
        for c, color in shades.items():  # peaks on top of all lines
            svg += f'<circle cx="{px(d[c]["best_cut"])}" cy="{py(d[c]["best_net"])}" r="9" fill="{color}" stroke="#fff" stroke-width="3"/>'
        panels += (f'<div style="width:{W}px"><b style="font-size:32px">{name}</b><div style="color:#666;font-size:21px">{sub}</div><svg viewBox="0 0 {W} {H + 60}" width="{W}">{svg}</svg>'
                   f'<table><tr><th>False alarm</th><th>Best cut-off</th><th>Net gain</th><th>Final test</th></tr>{rows}</table></div>')
    shot("metrics-threshold.png", 1880, 1130, f'<div class="c"><h1>The best cut-off moves with the cost of a false alarm</h1>'
         f'<p class="s">Net gain per 28 days at every cut-off, if a correct alarm earns €{C["gain"]}. Average of the three cross-validation periods. Dot = the best cut-off.</p><div style="display:flex;gap:40px">{panels}</div>'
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

md = (here / "article.md").read_text()
html = mistune.create_markdown(plugins=["table"])(md).replace("<h2>The metrics at a glance", '<h2 id="the-metrics-at-a-glance">The metrics at a glance')
tables = re.findall(r"<table>.*?</table>", html, re.S)
assert len(tables) == 12
RECIPE = next(t for t in tables if "Ask a question someone will act on" in t)

puzzle(); alarms(); cost(); net_gain(); curves(); cover()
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
(here / "article.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>A good fit is not enough: the best forecast depends on your business goal</title><style>{STYLE}</style></head><body>{page}</body></html>')

# linkedin.html: no tables; result tables become bullets, reference tables become images
def bullets(table):
    rows = [re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S) for r in re.findall(r"<tr>(.*?)</tr>", table, re.S)]
    items = "".join(f"<li><strong>{r[0]}</strong>: " + ", ".join(f"{h} {v}" for h, v in zip(rows[0][1:], r[1:]) if v != "–") + "</li>" for r in rows[1:])
    if len(rows) == 2:
        return items.replace("<li>", "<p>").replace("</li>", "</p>")
    return f"<p>{rows[0][0] or 'The results'}:</p><ul>{items}</ul>"
li = html
for i, t in enumerate(tables):
    li = li.replace(t, "<p>[[metrics-puzzle.png]]</p>" if i == 0 else "<p>[[metrics-recipe.png]]</p>" if t == RECIPE else f"<p>[[{REFERENCE[i - 9][0]}]]</p>" if i >= 9 else bullets(t), 1)
li = re.sub(r'<p><img src="([\w.-]+)"[^>]*></p>', r"<p>[[\1]]</p>", li)
li = re.sub(r"<h1>.*?</h1>\s*", "", li, flags=re.S)
li = re.sub(r'<a href="#[^"]*">(.*?)</a>', r"\1", li).replace("In a hurry? Jump to the metrics at a glance, one", 'In a hurry? Scroll down to "The metrics at a glance", one')
(here / "linkedin.html").write_text(li)
print(re.findall(r"\[\[.*?\]\]", li), len(li))
