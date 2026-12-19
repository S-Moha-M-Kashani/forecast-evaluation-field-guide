"""Build course.html, the metrics course, from course.md and the JSON files of the year-long study (13 periods of 28 days plus a final test).
Run metrics.py, classify.py, costs.py, costcurve.py, significance.py, winner.py and evaluate13.py first, then:
    uv run python metrics/course.py
Every number in course.md comes from a placeholder:
    {{m:G|WAPE|pct1}}  mean over the 13 periods     {{s:…}} spread (SD)    {{md:…}} median    {{t:…}} final test
    {{x:name}}         a value or sentence from VALUES
    {{tab:name}}       a table from TABLES
A guard stops the build on a bare percentage or euro amount in the prose of course.md (outside exercises and an allow-list of definitions)."""
import base64, json, math, re, statistics as st, sys
from datetime import date, timedelta
from pathlib import Path

import mistune

here = Path(__file__).parent
sys.path.insert(0, str(here))
import theme  # noqa: E402

load = lambda name: json.loads((here / name).read_text())
M, C, CO, CURVE, SIG, WIN, EV = (load(f) for f in ("metrics.json", "classify.json", "costs.json", "costcurve.json", "significance.json",
                                                    "winner.json", "evaluation13.json"))
WINDOWS = list(M["windows"])
PERIODS, TEST = WINDOWS[:-1], WINDOWS[-1]
N = len(PERIODS)
MODELS = [m for m in M["cv"] if m != "extra"]
assert N == 13 and len(MODELS) == 8, (N, MODELS)
assert SIG["periods"] == PERIODS and SIG["test"] == TEST and list(C["windows"]) == WINDOWS and WIN["cuts"]["all"]["windows"] == PERIODS
# the WAPE table here and in evaluation13.json must agree
assert all(abs(st.mean(M["windows"][w][m]["WAPE"] for w in PERIODS) - EV["cv"][m]["WAPE"]["cv_mean"]) < 5e-4 for m in MODELS)

CODE = {"L": "Last week", "W": "Weekday mean", "E": "ETS", "P": "Prophet", "G": "Gradient boosting", "T": "TFT", "PT": "Prophet tuned", "GT": "Gradient boosting tuned"}
SAY = {"Last week": "last week", "Weekday mean": "the weekday mean", "ETS": "ETS", "Prophet": "Prophet", "Gradient boosting": "gradient boosting", "TFT": "the TFT",
       "Prophet tuned": "tuned Prophet", "Gradient boosting tuned": "tuned gradient boosting", "Classifier": "the classifier"}
cap = lambda t: t[0].upper() + t[1:]
MINUS = lambda t: t.replace("-", "−")

# ---------- periods and tooltips ----------
HIST = int(re.search(r"(\d+) days", WIN["history_2015"]["history_rule"])[1])        # the sliding history, 779 days
day = lambda w: f"{date.fromisoformat(w).day} {date.fromisoformat(w):%b %Y}"
short_day = lambda w: f"{date.fromisoformat(w).day} {date.fromisoformat(w):%b %y}"
end = lambda w: date.fromisoformat(w) + timedelta(days=27)
span = lambda w: f"{date.fromisoformat(w).day} {date.fromisoformat(w):%b} – {end(w).day} {end(w):%b %Y}"
TIPS = {w: (short_day(w), f"Period {i} of {N}. Every model was trained only on the {HIST} days before {day(w)}, then forecast {span(w)} "
                            f"(28 days) in one go, without updating.") for i, w in enumerate(PERIODS, 1)}
TIPS[TEST] = ("Final test", f"The final test. Trained on the {HIST} days before {day(TEST)}, then forecast {span(TEST)}. "
                            f"It never entered any choice; it is a last check.")
TIPS["cv"] = ("Average ± spread", f"The average of the {N} periods ({day(PERIODS[0])} – {end(PERIODS[-1]).day} {end(PERIODS[-1]):%b %Y}), "
                                  f"± how much a typical period differs from it (the standard deviation).")
tip = lambda key, text=None: f'<span class="tip" data-tip="{TIPS[key][1]}">{text or TIPS[key][0]}</span>'

# ---------- formats ----------
def fmt(v, f):
    out = {"pct1": lambda: f"{v * 100:.1f}%", "pct0": lambda: f"{v * 100:.0f}%", "spct1": lambda: f"{v * 100:+.1f}%",
           "u0": lambda: f"{v:,.0f}", "u1": lambda: f"{v:,.1f}", "u2": lambda: f"{v:,.2f}", "d1": lambda: f"{v:.1f}", "d2": lambda: f"{v:.2f}",
           "d3": lambda: f"{v:.3f}", "per100": lambda: f"{v * 100:.1f}"}[f]()
    return MINUS(out)
pct0 = lambda x: f"{x * 100:.0f}%"
pct1 = lambda x: f"{x * 100:.1f}%"
spct1 = lambda x: MINUS(f"{x * 100:+.1f}%")
from decimal import Decimal, ROUND_HALF_UP
eur = lambda x: ("−" if x < 0 else "") + f"€{int(Decimal(str(abs(x))).quantize(Decimal('1'), rounding=ROUND_HALF_UP)):,}"   # half up, as on every page
keur = lambda x: ("−" if x < 0 else "") + f"€{abs(x) / 1000:,.0f}k"

def chance(x):
    if x in (0, 1):
        return f"{x:.0%}"
    return "under 1%" if x < .005 else "over 99%" if x >= .995 else f"{x:.0%}"

# metric key: (name shown, format, which value is best)
SPEC = {"MAE": ("MAE (units)", "u1", "low"), "MedAE": ("MedAE (units)", "u2", "low"), "RMSE": ("RMSE (units)", "u1", "low"),
        "Bias": ("Bias", "spct1", "zero"), "WAPE": ("WAPE", "pct1", "low"), "MAPE": ("MAPE (days with sales)", "pct1", "low"),
        "sMAPE": ("sMAPE", "pct1", "low"), "RMSLE": ("RMSLE", "d3", "low"), "MASE": ("MASE", "d3", "low"), "R2": ("R²", "d3", "high"),
        "fresh_over": ("Too many, per 100 fresh units sold", "per100", "low"), "fresh_short": ("Too few, per 100 fresh units sold", "per100", "low"),
        "coverage_sold": ("Coverage, days with sales (target 80%)", "pct1", "target"), "width": ("Average width (units)", "u1", "none"),
        "pinball10": ("Pinball loss, P10", "u2", "low"), "pinball90": ("Pinball loss, P90", "u2", "low"), "interval_score": ("Interval score (80%)", "u1", "low"),
        "accuracy": ("Accuracy", "pct1", "high"), "balanced_accuracy": ("Balanced accuracy", "pct1", "high"), "precision": ("Precision", "pct1", "high"),
        "recall": ("Recall", "pct1", "high"), "specificity": ("Specificity", "pct1", "high"), "F1": ("F1", "d3", "high"),
        "MCC": ("MCC", "d3", "high"), "AUC": ("ROC-AUC", "d3", "high"), "PR_AUC": ("PR-AUC", "d3", "high")}
f_ = lambda key, v: "–" if v is None else fmt(v, SPEC[key][1])
def spread(key, vals):
    return f"{f_(key, st.mean(vals))} ± {f_(key, st.stdev(vals)).lstrip('+')}"

def best(key, values):
    """Index of the best value, or None."""
    rule, vals = SPEC[key][2], [v for v in values if v is not None]
    if rule == "none" or len(vals) < 2:
        return None
    pick = {"low": min, "high": max, "zero": lambda x: min(x, key=abs), "target": lambda x: min(x, key=lambda v: abs(v - .8))}[rule](vals)
    return values.index(pick)

def scores(m, k):
    vals = [M["windows"][w][m].get(k) for w in PERIODS]
    return None if None in vals else vals
mean = lambda m, k: st.mean(scores(m, k))
test = lambda m, k: M["test"][m].get(k)
bold = lambda t, yes: f"**{t}**" if yes else t

# ---------- tables ----------
def summary(keys, models=MODELS, src=scores, tsrc=test, names=None):
    """Rows = models, columns = metrics; cell 'average ± spread (final test)'; bold = best average in the column."""
    names = names or {m: m for m in models}
    lines = [f"| {tip('cv')} ({tip(TEST, 'final test')}) | " + " | ".join(SPEC[k][0] for k in keys) + " |", "|---|" + "---:|" * len(keys)]
    cols = {k: [src(m, k) for m in models] for k in keys}
    top = {k: best(k, [None if c is None else st.mean(c) for c in cols[k]]) for k in keys}
    for i, m in enumerate(models):
        cells = []
        for k in keys:
            c, t = cols[k][i], tsrc(m, k)
            cells.append("–" if c is None else bold(spread(k, c), top[k] == i) + (f" ({f_(k, t)})" if t is not None else ""))
        lines.append(f"| {names[m]} | " + " | ".join(cells) + " |")
    return "\n".join(lines)

def per_period(key, models, src, tsrc, title, names=None):
    """The short summary (average ± spread, median, best in n of 13, final test) and the 13-period table in a fold."""
    names = names or {m: m for m in models}
    vals = {m: src(m) for m in models}
    wins = {m: 0 for m in models}
    for i in range(N):
        wins[models[best(key, [vals[m][i] for m in models])]] += 1
    tests = [tsrc(m) for m in models]
    means, meds = [st.mean(vals[m]) for m in models], [st.median(vals[m]) for m in models]
    bm, bd, bt = best(key, means), best(key, meds), best(key, tests)
    top = max(wins.values())
    lines = [f"| {SPEC[key][0]} | {tip('cv')} | Median period | Best in … of {N} periods | {tip(TEST)} |", "|---|---:|---:|---:|---:|"]
    for i, m in enumerate(models):
        lines.append(f"| {names[m]} | {bold(spread(key, vals[m]), bm == i)} | {bold(f_(key, meds[i]), bd == i)} | {bold(str(wins[m]), wins[m] == top)} | "
                     f"{bold(f_(key, tests[i]), bt == i)} |")
    detail = [f"| {SPEC[key][0]} | " + " | ".join(names[m] for m in models) + " |", "|---|" + "---:|" * len(models)]
    for i, w in enumerate(PERIODS):
        row = [vals[m][i] for m in models]
        b = best(key, row)
        detail.append(f"| {tip(w)} | " + " | ".join(bold(f_(key, v), j == b) for j, v in enumerate(row)) + " |")
    detail.append(f"| **{tip(TEST)}** | " + " | ".join(bold(f_(key, v), j == bt) for j, v in enumerate(tests)) + " |")
    return "\n".join(lines) + f"\n\n:::fold plain {title}\n\n" + "\n".join(detail) + "\n\n:::"

ROW_KEYS = {"Last week": "Last week", "Weekday mean": "Weekday mean", "ETS": "ETS", "Prophet": "Prophet", "Gradient boosting": "Gradient boosting",
            "Prophet tuned": "Prophet tuned", "Gradient boosting tuned": "Gradient boosting tuned"}

# the three chances and decision rule 1 (significance.json)
SC, SPG, SK = SIG["comparisons"], SIG["comparisons_prophet_gb"], SIG["cost"]["comparisons"]
assert all(v["verdict"] in ("a", "same", "b", "none") for g in (SC, SPG, SK) for v in g.values())

def rule1(v, a, b):
    """A side only with >= 95% in the series and block bootstrap and a stable zone (significance.json); otherwise no clear winner, with the lean."""
    side = {"a": a, "b": b}
    if v["verdict"] in side:
        return f"{side[v['verdict']]} is ahead"
    if v["verdict"] == "same":
        return "practically the same"
    if v["lean"] == "same":
        return f"no clear winner (most likely practically the same, {chance(v['lean_share'])})"
    return f"no clear winner (leans to {side[v['lean']]}, {chance(v['lean_share'])})"

def gap_text(v, key):
    g, lo, hi = v["gap"], *v["interval90"]
    if key == "Bias":
        return MINUS(f"{g * 100:+.1f} pts"), MINUS(f"{lo * 100:+.1f} to {hi * 100:+.1f}")
    if "pct" in SPEC[key][1]:
        return MINUS(f"{g * 100:+.1f} pts"), MINUS(f"{lo * 100:+.1f} to {hi * 100:+.1f}")
    d = 1 if SPEC[key][1].startswith("u") else 3
    return MINUS(f"{g:+,.{d}f}"), MINUS(f"{lo:+,.{d}f} to {hi:+,.{d}f}")

SHORT = {"Gradient boosting": "GB", "Weekday mean": "weekday mean", "Prophet": "Prophet"}
def pairs(keys):
    lines = ["| Metric | Pair (A − B) | Gap | 90% range of the gap | Chances: A better / same / B better | Same, blocks of 3 periods | A ahead in | Verdict |",
             "|---|---|---:|---:|---:|---:|---:|---|"]
    for k in keys:
        v = SC[k]
        a, b = SHORT[v["a_name"]], SHORT[v["b_name"]]
        g, r = gap_text(v, k)
        lines.append(f"| {SPEC[k][0].split(' (')[0]} | {a} − {b} | {g} | {r} | {chance(v['p_a'])} / {chance(v['p_same'])} / {chance(v['p_b'])} | "
                     f"{chance(v['p_a_block'])} / {chance(v['p_same_block'])} / {chance(v['p_b_block'])} | {v['wins']} of {v['n_windows']} | "
                     f"{rule1(v, a, b)} |")
    return "\n".join(lines)

R1, R2 = WIN["cuts"]["all"]["rule_all7"], WIN["cuts"]["all"]["rule_defaults"]
def rule_table(r):
    lines = [f"| Rival of {SAY[r['candidate']]} | Ahead in | Chance clearly better | Same, blocks of 3 periods | Wilcoxon p (Holm) | Diebold–Mariano p (Holm) | Passes the rule? |",
             "|---|---:|---:|---:|---:|---:|---|"]
    for m, x in r["rivals"].items():
        lines.append(f"| {m} | {x['wins']} of {N} | {chance(x['boot_clear'])} | {chance(x['block_clear'])} | {x['wilcoxon_p_holm']:.4f} | {x['dm_p_holm']:.3f} | "
                     f"{'yes' if x['separated'] else 'no'} |")
    return "\n".join(lines)

H15 = WIN["history_2015"]; HC = H15["cut"]
HD, HT = HC["rule_defaults"], HC["rule_defaults_plus_gbm_tuned"]
HPG = HC["key_pairs"]["Prophet vs Gradient boosting"]
h_scores = lambda m: HC["wape_by_window"][m]
def history_table():
    lines = [f"| WAPE | {HIST}-day history: average ± spread | Median | History from June 2015: average ± spread | Median |", "|---|---:|---:|---:|---:|"]
    a = {m: scores(m, "WAPE") for m in MODELS}
    b = {m: h_scores(m) for m in MODELS if m in HC["wape_by_window"]}
    ba, bb = min(a, key=lambda m: st.mean(a[m])), min(b, key=lambda m: st.mean(b[m]))
    for m in MODELS:
        right = (f"{bold(spread('WAPE', b[m]), m == bb)} | {f_('WAPE', st.median(b[m]))}") if m in b else "not run | not run"
        lines.append(f"| {m} | {bold(spread('WAPE', a[m]), m == ba)} | {f_('WAPE', st.median(a[m]))} | {right} |")
    return "\n".join(lines)

def best_by_metric():
    """Which forecast is best on each metric, over the year and in the final test: the answer changes with the question."""
    keys = ["MAE", "MedAE", "RMSE", "Bias", "WAPE", "MAPE", "sMAPE", "RMSLE", "MASE", "R2", "coverage_sold", "pinball90", "precision", "recall", "F1", "AUC"]
    lines = [f"| Metric | Best over the year ({tip('cv', 'average of ' + str(N) + ' periods')}) | Best in the {tip(TEST, 'final test')} |", "|---|---|---|"]
    for k in keys:
        ms = [m for m in MODELS if scores(m, k) is not None]
        a = ms[best(k, [mean(m, k) for m in ms])]
        t = ms[best(k, [test(m, k) for m in ms])]
        label = SPEC[k][0] if len(ms) == len(MODELS) else f"{SPEC[k][0]}, among the {len(ms)} forecasts with this score"
        lines.append(f"| {label} | {a} ({f_(k, mean(a, k))}) | {t} ({f_(k, test(t, k))}) |")
    return "\n".join(lines)

def confusion():
    s = C["cv"]["simple_cut"]["Prophet"]
    fn, total = C["cv"]["surges"] - s["TP"], C["cv"]["rows"]
    tn = total - s["TP"] - s["FP"] - fn
    return (f"| Prophet, line at +20%, all {N} periods together | Surge came | No surge |\n|---|---:|---:|\n"
            f"| **Alarm** | TP = {s['TP']:,} | FP = {s['FP']:,} |\n| **No alarm** | FN = {fn:,} | TN = {tn:,} |")

YESNO = {"Always \"no surge\"": None, "Prophet, line at +20%": ("Prophet", None), "Gradient boosting, line at +20%": ("Gradient boosting", None),
         "Classifier at 50%": ("Classifier", None), "Classifier at 33%": ("Classifier", "10")}
C["test"]["rule"] = {c: r["test"] for c, r in C["rule"].items()}
def yesno_value(part, label, k):
    src = YESNO[label]
    if src is None:  # never raising an alarm
        s = part["probability"]["base_rate"]
        return {"accuracy": 1 - s, "balanced_accuracy": .5, "recall": 0, "specificity": 1, "AUC": .5, "PR_AUC": s, "MCC": 0}.get(k)
    model, rule = src
    return (part["rule"][rule] if rule else part["simple_cut"][model]).get(k)
def yn_scores(label, k):
    vals = [yesno_value(C["windows"][w], label, k) for w in PERIODS]
    return None if None in vals else vals
yn_test = lambda label, k: yesno_value(C["test"], label, k)
yesno = lambda keys: summary(keys, list(YESNO), yn_scores, yn_test)

def probability():
    rows = []
    for split, name in [("cv", f"All {N} periods together"), ("test", "Final test")]:
        p, b = C[split]["probability"], C[split]["probability"]["base_rate"]
        rows.append(f"| {name} | **{p['Brier']:.3f}** | {b * (1 - b):.3f} | **{p['log_loss']:.3f}** | {-(b * math.log(b) + (1 - b) * math.log(1 - b)):.3f} |")
    return ("| | Brier score, classifier | Brier score, always say the base rate | Log loss, classifier | Log loss, always say the base rate |\n"
            "|---|---:|---:|---:|---:|\n" + "\n".join(rows))

def calibration():
    lines = ["| Classifier said | Cases | Average chance given | Share that really surged |", "|---|---:|---:|---:|"]
    for r in C["cv"]["calibration"]:
        lo, hi = re.findall(r"[\d.]+", r["bin"])
        lines.append(f"| {float(lo):.0%} to {float(hi):.0%} | {r['rows']:,} | {r['predicted']:.1%} | {r['real']:.1%} |")
    return "\n".join(lines)

net_w = lambda n, c: [C["curves"][n][c]["net_by_window"][w] for w in PERIODS]
for _n in C["curves"]:
    for _c in ("5", "10", "20"):
        assert abs(st.mean(net_w(_n, _c)) - C["curves"][_n][_c]["best_net"]) < 1, (_n, _c)
cutword = lambda n, v: f"{v['best_cut']:.0%}" if n == "Classifier" else MINUS(f"{v['best_cut'] - 1:+.0%}")
def money():
    lines = ["| False alarm costs | " + " | ".join(C["curves"]) + " |", "|---|" + "---:|" * len(C["curves"])]
    for c in ("5", "10", "20"):
        vals = {n: C["curves"][n][c] for n in C["curves"]}
        top = max(v["best_net"] for v in vals.values())
        cells = []
        for n, v in vals.items():
            if v["best_net"] <= 0:
                cells.append(f"never act (best cut-off {cutword(n, v)} loses {eur(-v['best_net'])})")
            else:
                cells.append(bold(f"{eur(v['best_net'])} ± {st.stdev(net_w(n, c)):,.0f}", v["best_net"] == top) + f" ({eur(v['test_net'])}) at {cutword(n, v)}")
        lines.append(f"| €{c} | " + " | ".join(cells) + " |")
    return "\n".join(lines)

def net_periods():
    SPEC["net10"] = ("Net gain, false alarm €10 (euros)", "u0", "high")
    out = per_period("net10", list(C["curves"]), lambda n: net_w(n, "10"), lambda n: C["curves"][n]["10"]["test_net"],
                     f"Net gain in each of the {N} periods, false alarm €10, in euros")
    return out

def auc_periods():
    models = ["Prophet", "Gradient boosting", "Classifier"]
    tauc = lambda m: C["test"]["simple_cut"]["Classifier"]["AUC"] if m == "Classifier" else M["test"][m]["AUC"]
    return per_period("AUC", models, lambda m: [C["auc_by_window"][w][m] for w in PERIODS], tauc, f"ROC-AUC in each of the {N} periods")

# ---------- costs (fresh food, middle prices: significance.json; scenarios: costs.json) ----------
EU = SIG["cost"]["euros"]
def cost_prices():
    lines = ["| Scenario | Fresh: shortage / leftover, per unit | Fresh cost level | Long-lasting: shortage / leftover, per unit | Long-lasting cost level |",
             "|---|---:|---:|---:|---:|"]
    for s, g in CO["assumptions"]["scenarios"].items():
        lines.append(f"| {s} | €{g['fresh']['cu']:.2f} / €{g['fresh']['co']:.2f} | {g['fresh']['alpha']:.0%} | €{g['long']['cu']:.2f} / €{g['long']['co']:.2f} | "
                     f"{g['long']['alpha']:.0%} |")
    return "\n".join(lines)

OPTIONS = [("Gradient boosting", "G"), ("Tuned gradient boosting", "T"), ("Prophet", "P")]
RULES = [("mid", "Middle forecast"), ("mk", "Middle + flat markup"), ("lvl", "Cost level")]
def cost_table():
    lines = [f"| Order cost, fresh food, € thousands per 28 days ({tip('cv', 'average ± spread')}, final test) | " + " | ".join(r for _, r in RULES) + " |",
             "|---|" + "---:|" * len(RULES)]
    for name, t in OPTIONS:
        vals = [EU[f"{t}_{r}"] for r, _ in RULES]
        b = min(range(len(vals)), key=lambda i: vals[i]["cv_mean"])
        lines.append(f"| {name} | " + " | ".join(bold(f"{v['cv_mean'] / 1000:,.0f} ± {v['cv_sd'] / 1000:,.0f}", i == b) + f" ({v['test'] / 1000:,.0f})"
                                               for i, v in enumerate(vals)) + " |")
    return "\n".join(lines)

saving = lambda v: 1 - v["ratio"]
def cost_pairs():
    rows = [("Gradient boosting", "rule_vs_middle", "cost level", "middle"), ("Gradient boosting", "rule_vs_markup", "cost level", "markup"),
            ("Gradient boosting", "markup_vs_middle", "markup", "middle"), ("Tuned gradient boosting", "t_rule_vs_middle", "cost level", "middle"),
            ("Tuned gradient boosting", "t_rule_vs_markup", "cost level", "markup"), ("Tuned gradient boosting", "t_markup_vs_middle", "markup", "middle")]
    lines = ["| Model | A against B | A cheaper by | 90% range | Chances: A cheaper / same / B cheaper | A cheaper in | Final test agrees? | Verdict |",
             "|---|---|---:|---:|---:|---:|---|---|"]
    for model, key, a, b in rows:
        v = SK[key]
        lo, hi = 1 - v["ratio_interval90"][1], 1 - v["ratio_interval90"][0]
        lines.append(f"| {model} | {a} against {b} | {spct1(saving(v))} | {spct1(lo)} to {spct1(hi)} | {chance(v['p_a'])} / {chance(v['p_same'])} / {chance(v['p_b'])} | "
                     f"{v['wins']} of {N} | {'yes' if v['test_agrees'] else 'no'} | {rule1(v, 'the ' + a, 'the ' + b)} |")
    return "\n".join(lines)

def cost_periods():
    cols = [(f"{n}, {r.lower()}", f"{t}_{k}") for n, t in OPTIONS[:2] for k, r in RULES]
    lines = ["| Fresh order cost, € thousands | " + " | ".join(c for c, _ in cols) + " |", "|---|" + "---:|" * len(cols)]
    for i, w in enumerate(PERIODS):
        row = [EU[k]["windows"][i] for _, k in cols]
        lines.append(f"| {tip(w)} | " + " | ".join(bold(f"{x / 1000:,.0f}", x == min(row)) for x in row) + " |")
    row = [EU[k]["test"] for _, k in cols]
    lines.append(f"| **{tip(TEST)}** | " + " | ".join(bold(f"{x / 1000:,.0f}", x == min(row)) for x in row) + " |")
    return "\n".join(lines)

def appendix():
    out = []
    head = lambda name: f"| {name} | " + " | ".join(tip(w) for w in PERIODS) + f" | {tip('cv')} | {tip(TEST)} |"
    for m in MODELS:
        keys = [k for k in SPEC if k in M["windows"][PERIODS[0]][m]]
        lines = [head(m), "|---|" + "---:|" * (N + 2)]
        for k in keys:
            vals = scores(m, k)
            lines.append(f"| {SPEC[k][0]} | " + " | ".join(f_(k, v) for v in vals) + f" | {spread(k, vals)} | {f_(k, test(m, k))} |")
        out.append(f":::fold plain {m}: every metric in every period\n\n" + "\n".join(lines) + "\n\n:::")
    keys = ["accuracy", "balanced_accuracy", "precision", "recall", "specificity", "F1", "MCC", "AUC", "PR_AUC"]
    lines = [head("Classifier at 50%"), "|---|" + "---:|" * (N + 2)]
    for k in keys:
        vals = [C["windows"][w]["simple_cut"]["Classifier"][k] for w in PERIODS]
        lines.append(f"| {SPEC[k][0]} | " + " | ".join(f_(k, v) for v in vals) + f" | {spread(k, vals)} | {f_(k, C['test']['simple_cut']['Classifier'][k])} |")
    out.append(":::fold plain Classifier at 50%: every yes/no metric in every period\n\n" + "\n".join(lines) + "\n\n:::")
    return "\n\n".join(out)

TABLES = {
    "best_by_metric": best_by_metric,
    "wape": lambda: per_period("WAPE", MODELS, lambda m: scores(m, "WAPE"), lambda m: test(m, "WAPE"), f"WAPE in each of the {N} periods"),
    "pairs": lambda: pairs(["MAE", "RMSE", "Bias", "WAPE", "MAPE", "RMSLE"]),
    "rule_all7": lambda: rule_table(R1), "rule_defaults": lambda: rule_table(R2), "history": history_table,
    "size": lambda: summary(["MAE", "MedAE", "RMSE"]), "bias": lambda: summary(["Bias"]),
    "percent": lambda: summary(["WAPE", "MAPE", "sMAPE", "RMSLE"]), "relative": lambda: summary(["MASE", "R2"]),
    "ranges": lambda: summary(["coverage_sold", "width", "pinball10", "pinball90", "interval_score"],
                              [m for m in MODELS if scores(m, "coverage_sold") is not None]),
    "confusion": confusion, "yesno": lambda: yesno(["accuracy", "balanced_accuracy", "precision", "recall", "specificity", "F1", "MCC"]),
    "ranking": lambda: yesno(["AUC", "PR_AUC"]), "auc_periods": auc_periods,
    "probability": probability, "calibration": calibration, "money": money, "net_periods": net_periods,
    "fresh": lambda: summary(["fresh_over", "fresh_short"]), "cost_prices": cost_prices, "cost_table": cost_table, "cost_pairs": cost_pairs,
    "cost_periods": cost_periods, "appendix": appendix,
}

# ---------- values for the prose ----------
cls_mean = lambda k: st.mean(C["windows"][w]["simple_cut"]["Classifier"][k] for w in PERIODS)
r33_mean = lambda k: st.mean(C["windows"][w]["rule"]["10"][k] for w in PERIODS)
yn = lambda label, k: st.mean(yn_scores(label, k))
def fit_minutes(tag):
    """Minutes of training for the 13 periods (outputs/backtest13/times.json, seconds per fit)."""
    times = json.loads((here.parents[1] / "outputs" / "backtest13" / "times.json").read_text())
    return sum(times[f"{tag}_default_{w}"] for w in PERIODS) / 60
TFT_MIN, GB_MIN = fit_minutes("tft"), fit_minutes("gbm")
assert TFT_MIN > 60 and 3 <= round(TFT_MIN / 60) <= 6 and GB_MIN < 30, (TFT_MIN, GB_MIN)   # "about four hours" against "about 13 minutes"
_bn_ = lambda n, c: C["curves"][n][c]["best_net"]
def cost_tft():
    """The TFT in lesson 13: its cost level against its middle forecast, and the cheapest method in the three price scenarios."""
    v = SK["tft_rule_vs_middle"]
    assert v["verdict"] == "a" and saving(v) > 0
    for g in CO["scenarios"].values():
        cv = {m: x["fresh"]["cv_mean"] for m, x in g["methods"].items()}
        ts = {m: x["fresh"]["test"] for m, x in g["methods"].items()}
        assert g["winner_cv"] == "TFT at cost level" and cv[g["winner_cv"]] == min(cv.values())
        assert g["test_winner"] == "Prophet at cost level" and ts[g["test_winner"]] == min(ts.values())
    return (f"the cost level is {pct1(saving(v))} cheaper than the middle forecast (verdict: clearly cheaper). Over the {N} periods the TFT at its cost level was the cheapest "
            f"of all the ordering methods I priced, in all three price scenarios. In the final test it was not: Prophet at its cost level was. "
            f"Its cost level is read from its own 80% range, which is too narrow (lesson 7), and no flat markup was tried for it")
RIV = R1["rivals"]
CAND, CAND_D = R1["candidate"], R2["candidate"]                 # the model with the best average rank, with and without the tuned models
RIV_OTHER = {m: r for m, r in RIV.items() if m not in R1["unseparated_group"]}               # the rivals the candidate beats clearly
RIV_D_OTHER = {m: r for m, r in R2["rivals"].items() if m not in R2["unseparated_group"]}
TR, TRD = RIV["TFT"], R2["rivals"]["TFT"]
def chances3(r, a, b):
    return f"{a} better {chance(r['boot_clear'])}, practically the same {chance(r['boot_same'])}, {b} better {chance(r['boot_rival_clear'])}"
CLS_AUC_WINS = sum(C["auc_by_window"][w]["Classifier"] > max(C["auc_by_window"][w]["Prophet"], C["auc_by_window"][w]["Gradient boosting"]) for w in PERIODS)
ROWS = WIN["inputs"]["rows_per_window"]
SERIES = ROWS[TEST] // 28
FAMILIES = WIN["gap_families"]["n_families"] + len(WIN["gap_families"]["excluded_median_zero"])
YOUNG_FROM = next(w for w in PERIODS if ROWS[w] == ROWS[TEST])
RULE10 = C["rule"]["10"]
WF = C["walk_forward"]["Classifier"]["10"]
TQC = CO["trained_quantile_calibration"]
MID = SIG["cost"]
h_mean = lambda m: st.mean(h_scores(m))
rank_test = sorted(MODELS, key=lambda m: test(m, "WAPE"))

def curve_sentence():
    rows = []
    for s_, g in CURVE["scenarios"].items():
        v = g["fresh"]
        if abs(v["critical"] - .5) < 1e-9:
            continue
        cv = {float(a): c["cv_mean"] for a, c in v["cost"].items()}
        cheapest = min(cv, key=cv.get)
        rows.append((v["critical"], cheapest))
    hits = sum(abs(a - b) < 1e-9 for a, b in rows)
    nums = "none" if hits == 0 else f"{hits}"
    return (f"For fresh food, the cost level differs from the middle in {len(rows)} of the price scenarios, and it was the cheapest of the six "
            f"trained levels in {nums} of them")

VALUES = {
    "N": str(N), "hist": str(HIST), "series": f"{SERIES:,}", "families": str(FAMILIES), "stores": str(SERIES // FAMILIES),
    "first_day": day(PERIODS[0]), "last_day": f"{end(PERIODS[-1]).day} {end(PERIODS[-1]):%b %Y}", "test_span": span(TEST),
    "young_from": day(YOUNG_FROM),
    # Lesson 1 and 2: the winner
    "five_sentence": (lambda ks: f"Five of these questions ({', '.join(SPEC[k][0].split(' (')[0].split(',')[0].replace('Bias', 'bias').replace('Coverage', 'coverage') for k in ks[:-1])} and "
                                 f"{SPEC[ks[-1]][0].lower()}) already pick {len({MODELS[best(k, [mean(m, k) if scores(m, k) else None for m in MODELS])] for k in ks})} "
                                 f"different winners over the year")(["MAE", "Bias", "sMAPE", "coverage_sold", "recall"]),
    "candidate": SAY[CAND], "candidate_def": SAY[CAND_D],
    "win_min": str(min(r["wins"] for r in RIV_OTHER.values())),
    "win_text": (f"all {N} periods" if min(r["wins"] for r in RIV_OTHER.values()) == N else f"at least {min(r['wins'] for r in RIV_OTHER.values())} of {N} periods"),
    "def_win_text": (f"all {N} periods" if min(r["wins"] for r in RIV_D_OTHER.values()) == N
                     else f"at least {min(r['wins'] for r in RIV_D_OTHER.values())} of {N} periods"), "wins_GT_G": str(RIV["Gradient boosting"]["wins"]),
    "wins_GT_TFT": str(TR["wins"]), "wins_G_TFT": str(TRD["wins"]),
    "chances_GT_TFT": chances3(TR, "tuned gradient boosting", "the TFT"), "chances_G_TFT": chances3(TRD, "gradient boosting", "the TFT"),
    "chance_min": chance(min(r["boot_clear"] for r in RIV_OTHER.values())), "holm_max": f"{max(r['wilcoxon_p_holm'] for r in RIV_OTHER.values()):.4f}",
    "holm_GT_TFT": f"{TR['wilcoxon_p_holm']:.2f}",
    "rank_GT": f"{R1['mean_ranks'][CAND]:.2f}", "rank_G": f"{R2['mean_ranks'][CAND_D]:.2f}", "rank_TFT": f"{R1['mean_ranks']['TFT']:.2f}",
    "test_rank_GT": str(rank_test.index("Gradient boosting tuned") + 1), "test_first": SAY[rank_test[0]],
    "test_first_def": SAY[[m for m in rank_test if m in R2["models"]][0]],
    "tft_hours": str(round(TFT_MIN / 60)), "gb_minutes": str(round(GB_MIN)),
    "tft_net": f"{eur(_bn_('TFT', '20'))} per 28 days for the TFT against {eur(_bn_('Classifier', '20'))} for the classifier at the €20 price",
    "cost_tft": cost_tft(),
    "n_models": str(len(MODELS)), "n_default": str(len(R2["models"])),
    "dm_group": (lambda xs: ", ".join(xs[:-1]) + " and " + xs[-1] if len(xs) > 1 else xs[0])(
        [SAY[m] for m in R1["unseparated_group_dm_gate"] if m != CAND]),
    "zone": pct0(SIG["zone"]["relative"]), "draws": f"{SIG['draws']:,}", "block": str(SIG["block_length"]),
    # history from June 2015
    "h_P": pct1(h_mean("Prophet")), "h_G": pct1(h_mean("Gradient boosting")), "h_GT": pct1(h_mean("Gradient boosting tuned")),
    "h_P_med": pct1(st.median(h_scores("Prophet"))),
    "h_p3": f"Prophet better {chance(HPG['boot']['p_a'])}, practically the same {chance(HPG['boot']['p_same'])}, gradient boosting better {chance(HPG['boot']['p_b'])}",
    "h_G_wins_P": str(N - HPG["wins_a"]), "h_GT_P": chance(HT["rivals"]["Prophet"]["boot_clear"]),
    "n_gap": str(len(WIN["gap_families"]["flagged_by_threshold"]["60%"])), "gap_share": pct0(WIN["gap_sales_share"]["gap"]),
    # Lesson 3 to 6
    "ratio_rmse_G": f"{mean('Gradient boosting', 'RMSE') / mean('Gradient boosting', 'MAE'):.1f}",
    "ratio_rmse_P": f"{mean('Prophet', 'RMSE') / mean('Prophet', 'MAE'):.1f}",
    "bias_least": SAY[min(MODELS, key=lambda m: abs(mean(m, "Bias")))], "bias_most_low": SAY[min(MODELS, key=lambda m: mean(m, "Bias"))],
    "bias_v": rule1(SC["Bias"], "gradient boosting", "the weekday mean"), "rmsle_v": rule1(SC["RMSLE"], "gradient boosting", "the weekday mean"),
    "smape_best": SAY[MODELS[best("sMAPE", [mean(m, "sMAPE") for m in MODELS])]],
    "smape_last": SAY[max(MODELS, key=lambda m: mean(m, "sMAPE"))],
    "mase_best": SAY[MODELS[best("MASE", [mean(m, "MASE") for m in MODELS])]],
    "mase_test_min": f"{min(test(m, 'MASE') for m in MODELS):.2f}", "flat_r2": f"{st.mean(M['windows'][w]['extra']['r2_flat_average'] for w in PERIODS):.3f}",   # same way as the models: mean of the periods
    "r2_P_min": MINUS(f"{min(scores('Prophet', 'R2')):.1f}"),
    # Lesson 7
    "n_ranges": str(sum(scores(m, "coverage_sold") is not None for m in MODELS)),
    "cov_closest_def": SAY[min([m for m in ("ETS", "Prophet", "Gradient boosting", "TFT")], key=lambda m: abs(mean(m, "coverage_sold") - .8))],
    "cov_closest": SAY[min([m for m in MODELS if scores(m, "coverage_sold")], key=lambda m: abs(mean(m, "coverage_sold") - .8))],
    # Lesson 8 to 11
    "surges": f"{C['cv']['surges']:,}", "surge_rows": f"{C['cv']['rows']:,}", "test_surges": f"{C['test']['surges']:,}", "test_surge_rows": f"{C['test']['rows']:,}",
    "surge_share": pct0(C["cv"]["surges"] / C["cv"]["rows"]),
    "lazy": pct1(yn('Always "no surge"', "accuracy")),
    "prec_P": pct0(yn("Prophet, line at +20%", "precision")), "rec_P": pct0(yn("Prophet, line at +20%", "recall")),
    "cls_acc50": pct1(cls_mean("accuracy")), "cls_rec50": pct0(cls_mean("recall")), "cls_rec33": pct0(r33_mean("recall")),
    "train_rows": f"{C['train_rows']:,}", "cls_auc_wins": str(CLS_AUC_WINS), "pr_guess": f"{C['cv']['surges'] / C['cv']['rows']:.2f}",
    **{f"cut{c}": pct0(C["curves"]["Classifier"][c]["best_cut"]) for c in ("5", "10", "20")},
    "net50": eur(RULE10["half_cv_net"]), "net50_t": eur(RULE10["half_test_net"]), "net33": eur(RULE10["cv_net"]), "net33_t": eur(RULE10["test_net"]),
    "false33": pct0(1 - r33_mean("precision")), "gain33": pct0(RULE10["cv_net"] / RULE10["half_cv_net"] - 1),
    "wf_net": eur(WF["walk_forward_net"]), "wf_in": eur(WF["in_sample_net"]),
    # Lesson 12 and 13
    "break_even": f"{M['test']['extra']['break_even_cost_ratio']:.1f}",
    "t_saving": pct1(saving(SK["t_rule_vs_middle"])), "t_wins": str(SK["t_rule_vs_middle"]["wins"]),
    "t_mid_v": rule1(SK["t_rule_vs_middle"], "the cost level", "the middle forecast"),
    "t_mk_v": rule1(SK["t_rule_vs_markup"], "the cost level", "the markup"),
    "g_dearer": pct1(-saving(SK["rule_vs_middle"])), "g_mid_v": rule1(SK["rule_vs_middle"], "the cost level", "the middle forecast"),
    "g_mk_v": rule1(SK["rule_vs_markup"], "the cost level", "the markup"),
    "g_markup_saving": pct1(saving(SK["markup_vs_middle"])), "g_markup_v": rule1(SK["markup_vs_middle"], "the markup", "the middle forecast"),
    "level_cv": pct0(TQC["q0.3"]["fresh"]["cv"]), "level_test": pct0(TQC["q0.3"]["fresh"]["test"]),
    "models_level": pct0(saving(SK["models_at_level"])), "curve_sentence": curve_sentence(),
    "shortage": f"€{MID['prices']['shortage']:.2f}", "leftover": f"€{MID['prices']['leftover']:.2f}", "level": pct0(MID["level"]),
}

# ---------- claims in course.md that the numbers must keep true ----------
assert R1["winner"] is None and R1["candidate"] == "Gradient boosting tuned" and set(R1["unseparated_group"]) == {"Gradient boosting tuned", "TFT"}
assert R2["winner"] is None and R2["candidate"] == "Gradient boosting" and set(R2["unseparated_group"]) == {"Gradient boosting", "TFT"}
assert R1["tied_candidates"] == ["Gradient boosting tuned"] and TR["wins"] < N and not TR["separated"] and TRD["wins"] < N     # "ahead of the TFT in only 9 of 13"
assert R1["mean_ranks"][CAND] < R1["mean_ranks"]["TFT"] and rank_test[0] == "Gradient boosting tuned"                                # the candidate is first on average and in the final test
assert R1["verdict_dm_gate"].startswith("No single winner") and R2["verdict_dm_gate"].startswith("No single winner")
assert HD["winner"] is None and set(HD["unseparated_group"]) == {"Gradient boosting", "Prophet"} and HT["winner"] == "Gradient boosting tuned"
assert h_mean("Prophet") < mean("Prophet", "WAPE") and abs(h_mean("Gradient boosting") - mean("Gradient boosting", "WAPE")) < .005
assert H15["no_tuned_prophet"]
assert all(mean("Gradient boosting tuned", k) == min(mean(m, k) for m in MODELS) for k in ("MAE", "WAPE", "RMSLE"))
assert all(mean("TFT", k) == min(mean(m, k) for m in MODELS) for k in ("MedAE", "RMSE", "MAPE"))                 # lesson 3 and 5: the TFT leads these by a small margin
assert test("Prophet", "MAE") < test("Gradient boosting", "MAE") and test("Prophet", "WAPE") < test("Gradient boosting", "WAPE")
assert mean("Gradient boosting", "RMSE") > 4 * mean("Gradient boosting", "MAE")
assert mean("Prophet", "Bias") > 0 and mean("Gradient boosting", "Bias") < 0
assert VALUES["smape_best"] in ("the weekday mean", "last week") and VALUES["smape_last"] not in ("the weekday mean", "last week")
assert all(test(m, "MASE") > 1 for m in MODELS) and mean("Gradient boosting", "MASE") < 1 and min(scores("Prophet", "R2")) < 0
assert mean("Prophet", "coverage_sold") < .8 < min(mean("Gradient boosting", "coverage_sold"), mean("ETS", "coverage_sold"))
assert mean("Gradient boosting", "pinball90") < min(mean("Prophet", "pinball90"), mean("ETS", "pinball90"))
assert abs(yn('Always "no surge"', "accuracy") - yn("Prophet, line at +20%", "accuracy")) < .03   # "about as much as Prophet"
_yn = {k: {l: yn(l, k) for l in YESNO if yn_scores(l, k)} for k in ("accuracy", "precision", "specificity", "F1", "MCC")}
assert all(max(_yn[k], key=_yn[k].get) == "Classifier at 50%" for k in ("accuracy", "precision"))
assert all(max(_yn[k], key=_yn[k].get) == "Classifier at 33%" for k in ("F1", "MCC"))
assert cls_mean("recall") < .25 and r33_mean("recall") > cls_mean("recall")
assert CLS_AUC_WINS >= N - 1 and C["test"]["simple_cut"]["Classifier"]["AUC"] > max(test("Prophet", "AUC"), test("Gradient boosting", "AUC"))
_bn = lambda n, c: C["curves"][n][c]["best_net"]
assert all(_bn("Classifier", c) == max(_bn(n, c) for n in C["curves"]) for c in ("5", "10"))                  # Lesson 11: the classifier earns most at the two lower prices
assert all(_bn("Classifier", c) == max(_bn(n, c) for n in ("Classifier", "Prophet", "Gradient boosting")) for c in ("5", "10", "20"))
assert _bn("TFT", "20") > _bn("Classifier", "20") and _bn("TFT", "20") < _bn("Classifier", "20") * 1.02      # ... and the TFT is slightly ahead at the highest price
assert RULE10["cv_net"] > RULE10["half_cv_net"]
assert all(mean("Gradient boosting", k) < mean("Prophet", k) for k in ("fresh_over", "fresh_short")) and M["test"]["extra"]["break_even_cost_ratio"] > 1
assert SK["t_rule_vs_middle"]["verdict"] == "a" and SK["rule_vs_middle"]["verdict"] == "none" and saving(SK["rule_vs_middle"]) < 0
assert SK["rule_vs_markup"]["verdict"] != "a" and SK["t_rule_vs_markup"]["verdict"] != "a" and SK["models_at_level"]["verdict"] == "a"
assert not SK["models_at_level"]["test_agrees"]
assert abs(TQC["q0.3"]["fresh"]["cv"] - .3) < .05                                                  # "close to the aim"
assert max(MODELS[:], key=lambda m: mean(m, "recall") if scores(m, "recall") else -1) == "Prophet"   # Lesson 1: "Prophet catches the most surges"
assert VALUES["bias_least"] == VALUES["smape_best"] == "the weekday mean"                          # Lesson 1: "the simplest rules lean least and score best on sMAPE"
_net_wins = sum(max(C["curves"], key=lambda n: C["curves"][n]["10"]["net_by_window"][w]) == "Classifier" for w in PERIODS)
assert N // 2 < _net_wins < N                                                                      # Lesson 11: "its lead holds in most periods, not all"

# ---------- placeholders ----------
def stat(m):
    kind, model, key, f = m[1], CODE[m[2]], m[3], m[4]
    v = {"m": st.mean, "s": st.stdev, "md": st.median}.get(kind, lambda _: test(model, key))(scores(model, key))
    return fmt(abs(v) if f == "pct1" and kind == "s" else v, f)

STAT = re.compile(r"\{\{(m|s|md|t):(\w+)\|(\w+)\|(\w+)\}\}")
OTHER = re.compile(r"\{\{(x|tab):(\w+)\}\}")
def render(text):
    """Fill the placeholders of a piece of course text. build.py uses it for the student parts of the guide (student.md)."""
    out = OTHER.sub(lambda m: TABLES[m[2]]() if m[1] == "tab" else VALUES[m[2]], STAT.sub(stat, text))
    assert "{{" not in out, re.findall(r"\{\{[^}]*\}\}", out)[:5]
    return out
import domains  # noqa: E402
src = domains.fill((here / "course.md").read_text())

# guard: no bare percentage or euro amount in the prose (exercises and the "at a glance" tables are definitions, not results)
ALLOW = {"0%", "1%", "2%", "5%", "10%", "20%", "25%", "30%", "33%", "50%", "60%", "80%", "86%", "90%", "95%", "100%", "200%", "35%", "99%",  # 35% and 99% are illustrations of a probability
         "€5", "€10", "€20", "€0.30", "€0.70", "€0.05"}
def guard(text):
    bad, in_ex = [], False
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith(":::fold ex"):
            in_ex = True
        elif line.strip() == ":::":
            in_ex = False
        if in_ex or line.startswith("|"):
            continue
        clean = re.sub(r"\{\{[^}]*\}\}", "", line)
        clean = re.sub(r"https?://\S+", "", clean)
        for tok in re.findall(r"€\s?\d[\d,.]*|\d[\d,.]*\s?%", clean):
            if tok.replace(" ", "").rstrip(".,") not in ALLOW:
                bad.append((i, tok))
    return bad
_bad = guard(src)
assert not _bad, f"bare numbers in the prose of course.md (use a placeholder): {_bad[:8]}"

used = set(m[1] for m in re.finditer(r"\{\{tab:(\w+)\}\}", src))
assert used == set(TABLES), used ^ set(TABLES)
unknown = [m[2] for m in OTHER.finditer(src) if m[1] == "x" and m[2] not in VALUES]
assert not unknown, unknown
md = STAT.sub(stat, src)
md = OTHER.sub(lambda m: TABLES[m[2]]() if m[1] == "tab" else VALUES[m[2]], md)
assert "{{" not in md, re.findall(r"\{\{[^}]*\}\}", md)[:5]

# folds: ':::fold <class> [open] <title>' … ':::' become native <details>
def fold_open(m):
    cls, is_open, title = m[1], m[2], m[3]
    css = "fold" if cls == "plain" else f"fold {cls}"
    return (f'<details class="{css}"{" data-open" if is_open else ""}><summary>{title}<span class="hint">click to open</span></summary>'
            f'<div class="foldb">\n')
md = re.sub(r"^:::fold (\w+)( open)? (.+)$", fold_open, md, flags=re.M)
md = re.sub(r"^:::$", "\n</div></details>", md, flags=re.M)

html = mistune.create_markdown(escape=False, plugins=["table"])(md)
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", re.sub(r"<.*?>", "", t).lower()).strip("-")
html = re.sub(r"<h([23])>(.*?)</h\1>", lambda m: f'<h{m[1]} id="{slug(m[2])}">{m[2]}</h{m[1]}>', html)
html = re.sub(r"<blockquote>(\s*<p><strong>)(💼|🔬)", lambda m: f'<blockquote class="{"biz" if m[2] == "💼" else "ds"}">{m[1]}{m[2]}', html)
html = html.replace("<p><strong>In short.</strong>", '<p class="short"><strong>In short.</strong>')
html = html.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
html = re.sub(r'src="([\w-]+\.png)"', lambda m: f'src="data:image/png;base64,{base64.b64encode((here / m[1]).read_bytes()).decode()}"', html)
assert not re.search(r'src="[\w-]+\.png"', html) and "<details" in html and ":::" not in html

# lesson contents bar: one chip per h2
heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', html)
def chip(i, t):
    t = re.sub(r"<.*?>", "", t)
    m = re.match(r"Lesson (\d+)\. (.*)", t)
    return (m[1], f"Lesson {m[1]}: {m[2]}") if m else ({"The study": "Start", "The metrics at a glance": "Glance",
                                                     "What these numbers do not prove": "Limits"}.get(t, "Appendix" if t.startswith("Appendix") else t[:10]), t)
bar = "".join(f'<a href="#{i}" title="{chip(i, t)[1]}">{chip(i, t)[0]}</a>' for i, t in heads)
TOOLS = ('<span class="lv">Reading level: <button data-level="simple">Simple</button><button data-level="manager">Manager</button>'
         '<button data-level="all">Everything</button></span>')
html = html.replace("</h1>", f'</h1><div class="cbar"><nav class="lessons" aria-label="Lessons">{bar}</nav>{TOOLS}</div>', 1)

STYLE = theme.css_vars() + theme.NAV_CSS + theme.FOLD_CSS + """
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 var(--font)}
main{max-width:1100px;margin:0 auto;padding:28px 24px 80px}
p,ul,ol,h1,h2,h3,h4,blockquote,details.fold{max-width:780px}img{max-width:100%;margin:1em 0;border-radius:10px;background:#fff}
h1{font-size:2.1em;line-height:1.15;margin:.4em 0 .3em;letter-spacing:-.5px}h2{margin-top:2.4em;padding-top:.8em;border-top:2px solid var(--line);scroll-margin-top:64px}
h3{margin-top:1.8em;scroll-margin-top:64px}a{color:var(--link)}code{background:var(--line);padding:1px 5px;border-radius:4px;font-size:15px}
.tw{max-width:100%;margin:1.2em 0;overflow-x:auto;border-radius:12px;border:1px solid var(--line);background:var(--surface)}
details.fold .tw{margin:.6em 0}
table{border-collapse:collapse;font-size:14px;line-height:1.4;font-variant-numeric:tabular-nums;min-width:100%}
th,td{padding:8px 12px;vertical-align:top;text-align:left;border-bottom:1px solid var(--line)}
th{background:var(--th);color:#fff;font-weight:600;font-size:12.5px}td:first-child{font-weight:600;white-space:nowrap}
td[style*="right"]{white-space:nowrap}tbody tr:hover td{background:var(--hover)}td strong{color:var(--strong)}
blockquote{margin:1.2em 0;padding:10px 18px;border-left:5px solid var(--warm);background:var(--surface);border-radius:6px}
blockquote.biz{background:var(--biz-bg);border-left:7px solid var(--biz)}blockquote.ds{background:var(--ds-bg);border-left:7px solid var(--ds)}
blockquote.biz>p:first-child>strong:first-child{color:var(--biz-ink)}blockquote.ds>p:first-child>strong:first-child{color:var(--ds-ink)}
body.lvl-simple blockquote.ds{display:none}
p.short{background:var(--surface);border:1px solid var(--line);border-left:5px solid var(--warm);border-radius:8px;padding:10px 16px;font-size:1.02em}
.cbar{position:sticky;top:0;z-index:40;background:color-mix(in srgb,var(--bg) 96%,transparent);backdrop-filter:blur(4px);border-bottom:1px solid var(--line);
margin:0 -24px;padding:8px 24px;display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center}
.cbar .lessons{display:flex;gap:4px;overflow-x:auto;flex:1 1 420px;scrollbar-width:thin}
.cbar a{flex:none;text-decoration:none;color:var(--ink-2);font-size:13px;font-weight:600;padding:3px 9px;border-radius:999px;border:1px solid var(--line);background:var(--surface)}
.cbar a.on{background:var(--warm);border-color:var(--warm);color:#fff}
.lv{font-size:12.5px;color:var(--muted);white-space:nowrap}.lv button{font:600 12.5px var(--font);margin-left:4px;padding:3px 9px;border-radius:999px;
border:1px solid var(--line);background:var(--surface);color:var(--ink-2);cursor:pointer}.lv button.on{background:var(--th);color:#fff;border-color:var(--th)}
details.fold.ex{border-style:dashed}
.tip{border-bottom:1px dotted #777;cursor:help}#tipbox{position:fixed;display:none;max-width:340px;background:#191919;color:#fff;
font-size:14px;line-height:1.45;padding:9px 12px;border-radius:6px;pointer-events:none;z-index:60;box-shadow:0 4px 14px rgba(0,0,0,.2)}
@media (max-width:600px){body{font-size:16px}main{padding:16px 14px 60px}.cbar{margin:0 -14px;padding:6px 14px}h1{font-size:1.6em}.lv{white-space:normal}}
@media print{.cbar{display:none}}"""
SCRIPT = """const box=document.getElementById('tipbox');
function showTip(t,x,y){box.textContent=t.dataset.tip;box.style.display='block';
box.style.left=Math.max(8,Math.min(x+14,innerWidth-box.offsetWidth-8))+'px';box.style.top=(y+18+box.offsetHeight>innerHeight?y-box.offsetHeight-12:y+18)+'px'}
document.addEventListener('mousemove',e=>{const t=e.target.closest('.tip');if(!t){box.style.display='none';return}showTip(t,e.clientX,e.clientY)});
document.addEventListener('click',e=>{const t=e.target.closest('.tip');if(t){const r=t.getBoundingClientRect();showTip(t,r.left,r.bottom-18)}});
const chips=[...document.querySelectorAll('.cbar .lessons a')],secs=chips.map(a=>document.getElementById(a.getAttribute('href').slice(1)));
function mark(){let k=0;secs.forEach((s,i)=>{if(s&&s.getBoundingClientRect().top<120)k=i});chips.forEach((a,i)=>a.classList.toggle('on',i===k));
const on=chips[k];if(on&&on.parentElement){const p=on.parentElement;if(on.offsetLeft<p.scrollLeft||on.offsetLeft+on.offsetWidth>p.scrollLeft+p.clientWidth)p.scrollLeft=on.offsetLeft-20}}
addEventListener('scroll',mark,{passive:true});mark();"""
title = re.sub(r"<.*?>", "", re.search(r"<h1>(.*?)</h1>", html)[1])
html = html.replace("<h1>", '<h1 id="top">', 1)
page = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{title}</title><style>{STYLE}</style></head><body>{theme.nav_html("course")}<main>{html}</main><div id="tipbox"></div>'
        f'<script>{SCRIPT}</script><script>{theme.FOLD_JS}</script></body></html>')
assert "{{" not in page
(here / "course.html").write_text(page)
print("course.html", len(page), "characters,", page.count("<table>"), "tables,", page.count('<details class="fold'), "folds")
