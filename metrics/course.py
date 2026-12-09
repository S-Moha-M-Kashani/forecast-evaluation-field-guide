"""Build course.html, the full metrics course, from course.md, metrics.json, classify.json and the charts. Run metrics.py, classify.py
and build.py first, then:
    uv run python metrics/course.py
Every number in a table comes from the JSON files; {{name}} in course.md marks where a table goes."""
import base64, json, math, re, statistics
from pathlib import Path

import mistune

here = Path(__file__).parent
M = json.loads((here / "metrics.json").read_text())
C = json.loads((here / "classify.json").read_text())
CV, TEST = M["cv"], M["test"]
WINDOWS = list(M["windows"])
PERIODS = WINDOWS[:-1]  # the three cross-validation periods
TIPS = {  # shown when the mouse is over a period's name
    "2017-04-26": ("From 26 Apr", "Cross-validation period 1 of 3. A backtest: each model was trained only on days before 26 Apr 2017, then forecast "
                   "26 Apr – 23 May (28 days) in one go, without updating. Store 52, open for only 6 days, is left out."),
    "2017-05-24": ("From 24 May", "Cross-validation period 2 of 3. Trained only on days before 24 May 2017, then forecast 24 May – 20 Jun (28 days) "
                   "in one go. Store 52, open for only 34 days, is left out."),
    "2017-06-21": ("From 21 Jun", "Cross-validation period 3 of 3. Trained only on days before 21 Jun 2017, then forecast 21 Jun – 18 Jul (28 days) in one go."),
    "2017-07-19": ("Final test, from 19 Jul", "The final test. Trained only on days before 19 Jul 2017, then forecast 19 Jul – 15 Aug (28 days) in one go. "
                   "Used once, only to check the choice made in cross-validation."),
    "cv": ("Cross-validation", "The average of the three backtest periods (26 Apr – 18 Jul 2017), ± their spread (standard deviation). Each period "
           "forecasts the next 28 days from data before its start. These scores choose the best model and cut-off.")}
tip = lambda key, text=None: f'<span class="tip" data-tip="{TIPS[key][1]}">{text or TIPS[key][0]}</span>'
LABEL = {w: tip(w) for w in TIPS if w != "cv"}
FOUR = ["Last week", "Weekday mean", "Prophet", "Gradient boosting"]

# metric key: (name shown, format, which value is best)
SPEC = {"MAE": ("MAE (units)", "{:.1f}", "low"), "MedAE": ("MedAE (units)", "{:.2f}", "low"), "RMSE": ("RMSE (units)", "{:.1f}", "low"),
        "Bias": ("Bias", "{:+.1%}", "zero"), "WAPE": ("WAPE", "{:.1%}", "low"), "MAPE": ("MAPE (days with sales)", "{:.1%}", "low"),
        "sMAPE": ("sMAPE", "{:.1%}", "low"), "RMSLE": ("RMSLE", "{:.3f}", "low"), "MASE": ("MASE", "{:.3f}", "low"), "R2": ("R²", "{:.3f}", "high"),
        "fresh_over": ("Too many, per 100 fresh units sold", "{:.1f}", "low", 100), "fresh_short": ("Too few, per 100 fresh units sold", "{:.1f}", "low", 100),
        "coverage_sold": ("Coverage, days with sales (target 80%)", "{:.1%}", "target"), "width": ("Average width (units)", "{:.1f}", "none"),
        "pinball10": ("Pinball loss, P10", "{:.2f}", "low"), "pinball90": ("Pinball loss, P90", "{:.2f}", "low"),
        "interval_score": ("Interval score (80%)", "{:.1f}", "low"),
        "accuracy": ("Accuracy", "{:.1%}", "high"), "balanced_accuracy": ("Balanced accuracy", "{:.1%}", "high"), "precision": ("Precision", "{:.1%}", "high"),
        "recall": ("Recall", "{:.1%}", "high"), "specificity": ("Specificity", "{:.1%}", "high"), "F1": ("F1", "{:.3f}", "high"),
        "MCC": ("MCC", "{:.3f}", "high"), "AUC": ("ROC-AUC", "{:.3f}", "high"), "PR_AUC": ("PR-AUC", "{:.3f}", "high")}

def fmt(key, v):
    if v is None:
        return "–"
    spec = SPEC[key]
    return spec[1].format(v * (spec[3] if len(spec) > 3 else 1)).replace("-", "−")

def spread(key, vals):
    """'average ± standard deviation' of the three period scores."""
    return f"{fmt(key, statistics.mean(vals))} ± {fmt(key, statistics.stdev(vals)).lstrip('+')}"

def best(key, values):
    """Index of the best value, or None when there is no single best."""
    rule, vals = SPEC[key][2], [v for v in values if v is not None]
    if rule == "none" or len(vals) < 2:
        return None
    pick = {"low": min, "high": max, "zero": lambda x: min(x, key=abs), "target": lambda x: min(x, key=lambda v: abs(v - .8))}[rule](vals)
    return values.index(pick)

def table(keys, models, periods, test, head=None):
    """Rows = metrics, columns = models; each cell 'average ± spread over the three periods (final test)'; bold = best average.
    periods(m, k) gives the three period scores, or None."""
    head = head or f"{tip('cv')} ({tip('2017-07-19', 'final test')})"
    lines = [f"| {head} | " + " | ".join(models) + " |", "|---|" + "---:|" * len(models)]
    for k in keys:
        cvs = [periods(m, k) for m in models]
        b = best(k, [None if c is None else statistics.mean(c) for c in cvs])
        cells = [("–" if c is None else (f"**{spread(k, c)}**" if i == b else spread(k, c))) + (f" ({fmt(k, test(m, k))})" if test(m, k) is not None else "")
                 for i, (m, c) in enumerate(zip(models, cvs))]
        lines.append(f"| {SPEC[k][0]} | " + " | ".join(cells) + " |")
    return "\n".join(lines)

get = lambda split: lambda m, k: split.get(m, {}).get(k)
def three(value):
    """The three period scores from value(window), or None if any is missing."""
    vals = [value(w) for w in PERIODS]
    return None if None in vals else vals
num = lambda keys, models=FOUR: table(keys, models, lambda m, k: three(lambda w: M["windows"][w][m].get(k)), get(TEST))

# Yes/no answers: sales models with the line at +20%, the classifier at 50% and at the cost rule's 33%
YESNO = {"Always \"no surge\"": None, "Prophet, line at +20%": ("Prophet", None), "Gradient boosting, line at +20%": ("Gradient boosting", None),
         "Classifier at 50%": ("Classifier", None), "Classifier at 33%": ("Classifier", "10")}
def yesno_value(part, label, k):
    """part is C["test"] or one period, C["windows"][w]."""
    src = YESNO[label]
    if src is None:  # never raising an alarm
        s = part["probability"]["base_rate"]
        return {"accuracy": 1 - s, "balanced_accuracy": .5, "recall": 0, "specificity": 1, "AUC": .5, "PR_AUC": s, "MCC": 0}.get(k)
    model, rule = src
    return (part["rule"][rule] if rule else part["simple_cut"][model]).get(k)
CO = json.loads((here / "costs.json").read_text())
C["test"]["rule"] = {c: r["test"] for c, r in C["rule"].items()}
yesno = lambda keys: table(keys, list(YESNO), lambda m, k: three(lambda w: yesno_value(C["windows"][w], m, k)), lambda m, k: yesno_value(C["test"], m, k))

def by_window(key, models, source=lambda w, m, k: M["windows"][w][m].get(k)):
    lines = [f"| {SPEC[key][0]} | " + " | ".join(models) + " |", "|---|" + "---:|" * len(models)]
    show = lambda vals, b: " | ".join(f"**{v}**" if i == b else v for i, v in enumerate(vals))
    for w in WINDOWS:
        if w == WINDOWS[-1]:  # the cross-validation average comes before the final test
            cvs = [[source(p, m, key) for p in PERIODS] for m in models]
            lines.append(f"| **{tip('cv', 'Cross-validation, average ± spread')}** | "
                         + show([spread(key, c) for c in cvs], best(key, [statistics.mean(c) for c in cvs])) + " |")
        vals = [source(w, m, key) for m in models]
        lines.append(f"| {LABEL[w]} | " + show([fmt(key, v) for v in vals], best(key, vals)) + " |")
    return "\n".join(lines)

def gap(key, g):
    """A difference between two scores: percentage points for percentages."""
    return (f"{g * 100:+.1f} pts" if "%" in SPEC[key][1] else SPEC[key][1].replace("{:", "{:+").format(g)).replace("-", "−")

def gaps():
    """For each metric: model A minus model B in each period, the average gap ± spread, and in how many periods A was better."""
    rows = [(k, "Prophet", "Gradient boosting", lambda w, m, k=k: M["windows"][w][m][k]) for k in ("WAPE", "RMSE", "MAPE", "RMSLE", "MASE")]
    rows += [(k, "Classifier", "Prophet", lambda w, m, k=k: C["windows"][w]["simple_cut"][m][k]) for k in ("AUC", "PR_AUC")]
    lines = ["| Metric | Comparison | " + " | ".join(LABEL[w] for w in PERIODS) + " | Average gap ± spread | Who was better |", "|---|---|" + "---:|" * 4 + "---|"]
    for k, a, b, value in rows:
        g = [value(w, a) - value(w, b) for w in PERIODS]
        wins = sum((x < 0) == (SPEC[k][2] == "low") for x in g)
        winner, n = (a, wins) if wins >= 2 else (b, 3 - wins)
        lines.append(f"| {SPEC[k][0]} | {a} − {b} | " + " | ".join(gap(k, x) for x in g) + f" | {gap(k, statistics.mean(g))} ± {gap(k, statistics.stdev(g)).lstrip('+')} | "
                     + f"{winner}, {'all three' if n == 3 else f'{n} of 3'} |")
    net = {m: [C["curves"][m]["10"]["net_by_window"][w] for w in PERIODS] for m in ("Classifier", "Prophet")}
    g = [x - y for x, y in zip(net["Classifier"], net["Prophet"])]
    wins = sum(x > 0 for x in g)
    lines.append("| Net gain, false alarm €10 | Classifier − Prophet | " + " | ".join(f"{x:+,} €".replace("-", "−") for x in g)
                 + f" | {statistics.mean(g):+,.0f} € ± {statistics.stdev(g):,.0f} € | ".replace("-", "−")
                 + (f"Classifier, {wins} of 3 |" if wins >= 2 else f"Prophet, {3 - wins} of 3 |"))
    return "\n".join(lines)

def confusion():
    s = C["cv"]["simple_cut"]["Prophet"]
    fn, total = C["cv"]["surges"] - s["TP"], C["cv"]["rows"]
    tn = total - s["TP"] - s["FP"] - fn
    return ("| Prophet, line at +20%, cross-validation | Surge came | No surge |\n|---|---:|---:|\n"
            f"| **Alarm** | TP = {s['TP']:,} | FP = {s['FP']:,} |\n| **No alarm** | FN = {fn:,} | TN = {tn:,} |")

def probability():
    rows = []
    for split, name in [("cv", "Cross-validation"), ("test", "Final test")]:
        p, b = C[split]["probability"], C[split]["probability"]["base_rate"]
        rows.append(f"| {name} | **{p['Brier']:.3f}** | {b * (1 - b):.3f} | **{p['log_loss']:.3f}** | {-(b * math.log(b) + (1 - b) * math.log(1 - b)):.3f} |")
    return ("| | Brier score, classifier | Brier score, always say the base rate | Log loss, classifier | Log loss, always say the base rate |\n|---|---:|---:|---:|---:|\n"
            + "\n".join(rows))

def calibration():
    lines = ["| Classifier said | Cases | Average chance given | Share that really surged |", "|---|---:|---:|---:|"]
    for r in C["cv"]["calibration"]:
        lo, hi = re.findall(r"[\d.]+", r["bin"])
        lines.append(f"| {float(lo):.0%} to {float(hi):.0%} | {r['rows']:,} | {r['predicted']:.1%} | {r['real']:.1%} |")
    return "\n".join(lines)

def money():
    lines = ["| False alarm costs | " + " | ".join(C["curves"]) + " |", "|---|" + "---:|" * len(C["curves"])]
    for c in ("5", "10", "20"):
        vals = [C["curves"][n][c] for n in C["curves"]]
        top = max(v["best_net"] for v in vals)
        sd = lambda v: statistics.stdev([v["net_by_window"][w] for w in PERIODS])
        cell = lambda n, v: (f"**€{v['best_net']:,} ± {sd(v):,.0f}**" if v["best_net"] == top else f"€{v['best_net']:,} ± {sd(v):,.0f}") + f" (€{v['test_net']:,}) at " + \
            (f"{v['best_cut']:.0%}" if n == "Classifier" else f"{v['best_cut'] - 1:+.0%}")
        lines.append(f"| €{c} | " + " | ".join(cell(n, v) for n, v in zip(C["curves"], vals)) + " |")
    return "\n".join(lines)

def money_by_window():
    lines = ["| False alarm €10 | " + " | ".join(C["curves"]) + " |", "|---|" + "---:|" * len(C["curves"])]
    for w in WINDOWS:
        vals = [C["curves"][n]["10"]["net_by_window"][w] for n in C["curves"]]
        lines.append(f"| {LABEL[w]} | " + " | ".join(f"**€{v:,}**" if v == max(vals) else f"€{v:,}" for v in vals) + " |")
    return "\n".join(lines)

def cost_prices():
    lines = ["| Scenario | Fresh: shortage / leftover, per unit | Fresh level | Long-lasting: shortage / leftover, per unit | Long-lasting level |", "|---|---:|---:|---:|---:|"]
    for s, g in CO["assumptions"]["scenarios"].items():
        lines.append(f"| {s} | €{g['fresh']['cu']:.2f} / €{g['fresh']['co']:.2f} | {g['fresh']['alpha']:.0%} | €{g['long']['cu']:.2f} / €{g['long']['co']:.2f} | {g['long']['alpha']:.0%} |")
    return "\n".join(lines)

def costs():
    """Rows = scenarios, columns = ordering methods; cell 'cv average ± spread (final test)' in € thousands, bold = lowest cv average."""
    sc = CO["scenarios"]
    names = list(next(iter(sc.values()))["methods"])
    lines = [f"| Cost, € thousands per 28 days | " + " | ".join(n.replace("GB", "Gradient boosting") for n in names) + " |", "|---|" + "---:|" * len(names)]
    for s, v in sc.items():
        m = v["methods"]
        top = min(names, key=lambda n: m[n]["cv_mean"])
        cell = lambda n: (lambda t: f"**{t}**" if n == top else t)(f"{m[n]['cv_mean'] / 1000:,.0f} ± {m[n]['cv_sd'] / 1000:,.0f}") + f" ({m[n]['test'] / 1000:,.0f})"
        lines.append(f"| {s} | " + " | ".join(cell(n) for n in names) + " |")
    return "\n".join(lines)

def appendix():
    out = []
    for m in FOUR:
        keys = [k for k in SPEC if k in M["windows"][WINDOWS[0]][m] and k not in ("flagged", "hits")]
        lines = [f"| {m} | " + " | ".join(LABEL[w] for w in WINDOWS[:-1]) + f" | {tip('cv')} | {tip('2017-07-19', 'Final test')} |", "|---|" + "---:|" * (len(WINDOWS) + 1)]
        for k in keys:
            vals = [M["windows"][w][m][k] for w in PERIODS]
            lines.append(f"| {SPEC[k][0]} | " + " | ".join(fmt(k, v) for v in vals) + f" | {spread(k, vals)} | {fmt(k, TEST[m].get(k))} |")
        out.append(f"#### {m}\n\n" + "\n".join(lines))
    keys = ["accuracy", "balanced_accuracy", "precision", "recall", "specificity", "F1", "MCC", "AUC", "PR_AUC"]
    lines = ["| Classifier at 50% | " + " | ".join(LABEL[w] for w in WINDOWS[:-1]) + f" | {tip('cv')} | {tip('2017-07-19', 'Final test')} |", "|---|" + "---:|" * (len(WINDOWS) + 1)]
    for k in keys:
        vals = [C["windows"][w]["simple_cut"]["Classifier"][k] for w in PERIODS]
        lines.append(f"| {SPEC[k][0]} | " + " | ".join(fmt(k, v) for v in vals) + f" | {spread(k, vals)} | {fmt(k, C['test']['simple_cut']['Classifier'][k])} |")
    out.append("#### Classifier\n\n" + "\n".join(lines))
    return "\n\n".join(out)

TABLES = {
    "wape_by_window": by_window("WAPE", FOUR), "size": num(["MAE", "MedAE", "RMSE"]), "bias": num(["Bias"]),
    "percent": num(["WAPE", "MAPE", "sMAPE", "RMSLE"]), "relative": num(["MASE", "R2"]),
    "ranges": table(["coverage_sold", "width", "pinball10", "pinball90", "interval_score"], ["Prophet", "Gradient boosting"],
                    lambda m, k: three(lambda w: M["windows"][w][m].get(k)) if m == "Prophet" else None, get(TEST)),
    "confusion": confusion(), "yesno": yesno(["accuracy", "balanced_accuracy", "precision", "recall", "specificity", "F1", "MCC"]),
    "ranking": yesno(["AUC", "PR_AUC"]),
    "auc_by_window": by_window("AUC", ["Prophet", "Gradient boosting", "Classifier"], lambda w, m, k: C["auc_by_window"][w][m]), "gaps": gaps(),
    "probability": probability(), "calibration": calibration(), "money": money(), "money_by_window": money_by_window(),
    "cost_prices": cost_prices(), "costs": costs(),
    "fresh": num(["fresh_over", "fresh_short"], ["Prophet", "Gradient boosting"]), "appendix": appendix(),
}
VALUES = {"flat_r2": f"{CV['extra']['r2_flat_average']:.3f}", "surges": f"{CV['extra']['surges']:,}", "surge_rows": f"{CV['extra']['surge_rows']:,}",
          "test_surges": f"{TEST['extra']['surges']:,}", "test_surge_rows": f"{TEST['extra']['surge_rows']:,}",
          "lazy": f"{CV['extra']['lazy_accuracy']:.1%}", "break_even": f"{TEST['extra']['break_even_cost_ratio']:.1f}", "train_rows": f"{C['train_rows']:,}",
          **{f"cut{c}": f"{C['curves']['Classifier'][c]['best_cut']:.0%}" for c in ("5", "10", "20")},
          "rule_cv": f"€{C['rule']['10']['cv_net']:,}", "rule_test": f"€{C['rule']['10']['test_net']:,}",
          "half_cv": f"€{C['rule']['10']['half_cv_net']:,}", "half_test": f"€{C['rule']['10']['half_test_net']:,}"}

md = (here / "course.md").read_text()
used = set(re.findall(r"\{\{(\w+)\}\}", md))
assert used == set(TABLES) | set(VALUES), (used ^ (set(TABLES) | set(VALUES)))
md = re.sub(r"\{\{(\w+)\}\}", lambda m: TABLES.get(m[1]) or VALUES[m[1]], md)
html = mistune.create_markdown(escape=False, plugins=["table"])(md)
html = re.sub(r"<h([23])>(.*?)</h\1>", lambda m: f'<h{m[1]} id="{re.sub(r"[^a-z0-9]+", "-", re.sub(r"<.*?>", "", m[2]).lower()).strip("-")}">{m[2]}</h{m[1]}>', html)
html = re.sub(r'src="(metrics-[\w-]+\.png)"', lambda m: f'src="data:image/png;base64,{base64.b64encode((here / m[1]).read_bytes()).decode()}"', html)
STYLE = """body{max-width:1100px;margin:0 auto;padding:40px 24px 80px;font:17px/1.6 -apple-system,"Helvetica Neue",Arial,sans-serif;color:#191919;background:#fff}
p,ul,ol,h1,h2,h3,h4,details,blockquote{max-width:780px}img{max-width:100%;margin:1em 0}h2{margin-top:2.4em;padding-top:.6em;border-top:2px solid #e6ebf1}h3{margin-top:1.8em}
table{border-collapse:collapse;margin:1.2em 0;font-size:14px;line-height:1.4;display:block;overflow-x:auto}th,td{border-bottom:1px solid #ddd;padding:8px 10px;vertical-align:top;text-align:left}
th{background:#f4f6f8}td[style*="right"]{white-space:nowrap}a{color:#1a66bd}code{background:#f4f6f8;padding:1px 5px;border-radius:4px;font-size:15px}
details{background:#f7f9fc;border-left:4px solid #257de0;padding:10px 16px;margin:1em 0;border-radius:4px}summary{cursor:pointer;font-weight:600}
blockquote{margin:1em 0;padding:8px 16px;border-left:4px solid #f47230;background:#fff7f2}.toc ol{columns:2;column-gap:40px}"""
STYLE += """.tip{border-bottom:1px dotted #777;cursor:help}#tipbox{position:fixed;display:none;max-width:340px;background:#191919;color:#fff;
font-size:14px;line-height:1.45;padding:9px 12px;border-radius:6px;pointer-events:none;z-index:9;box-shadow:0 4px 14px rgba(0,0,0,.2)}"""
SCRIPT = """const box=document.getElementById('tipbox');document.addEventListener('mousemove',e=>{const t=e.target.closest('.tip');
if(!t){box.style.display='none';return}box.textContent=t.dataset.tip;box.style.display='block';
box.style.left=Math.min(e.clientX+14,innerWidth-box.offsetWidth-8)+'px';box.style.top=(e.clientY+18+box.offsetHeight>innerHeight?e.clientY-box.offsetHeight-12:e.clientY+18)+'px'})"""
title = re.search(r"<h1>(.*?)</h1>", html)[1]
(here / "course.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                                  f'<title>{title}</title><style>{STYLE}</style></head><body>{html}<div id="tipbox"></div><script>{SCRIPT}</script></body></html>')
print("course.html", len(html), "characters,", html.count("<table>"), "tables")
