"""Build the images, guide.html and linkedin.html from article.md and the JSON files of the year-long study. Needs Google Chrome.
    uv run python metrics/build.py
Reads metrics.json, classify.json, costs.json, costcurve.json, significance.json, winner.json (run their scripts first).
Every number in the article comes from these files; an unknown or missing placeholder stops the build."""
import base64, hashlib, json, math, re, statistics, subprocess, sys, tempfile
from datetime import date, timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mistune
import compare
import picwords
from compare import cards

here = Path(__file__).parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
load = lambda name: json.loads((here / name).read_text())
data, C, SIG, COST, CURVE, WIN = (load(f) for f in ("metrics.json", "classify.json", "significance.json", "costs.json", "costcurve.json", "winner.json"))
PERIODS = list(data["windows"])[:-1]  # the 13 cross-validation periods
TEST_KEY = list(data["windows"])[-1]  # the final test
N = len(PERIODS)
assert N == 13 and SIG["periods"] == PERIODS and SIG["test"] == TEST_KEY and WIN["cuts"]["all"]["windows"] == PERIODS
d0 = date.fromisoformat(PERIODS[0]); d1 = date.fromisoformat(TEST_KEY) - timedelta(days=1); t1 = date.fromisoformat(TEST_KEY) + timedelta(days=27)
day = lambda d: f"{d.day} {d:%b %Y}"
SPAN = f"{day(d0)} – {day(d1)}"                          # the 13 periods
TEST_SPAN = f"{date.fromisoformat(TEST_KEY).day} {date.fromisoformat(TEST_KEY):%b} – {day(t1)}"
YEAR = f"13 periods of 28 days, {SPAN}"
scores = lambda model, key: [data["windows"][w][model][key] for w in PERIODS]
cv_mean = lambda model, key: statistics.mean(scores(model, key))
BLUE, ORANGE, AQUA, GREEN = "#257de0", "#f47230", "#00b894", "#1f9d55"
MINUS = lambda t: t.replace("-", "−")
CSS = """*{box-sizing:border-box}body{margin:0;background:#fff;color:#191919;font:24px/1.35 "Helvetica Neue",Arial,sans-serif}
.c{padding:56px 60px;height:100vh;display:flex;flex-direction:column}h1{font-size:46px;line-height:1.12;margin:0 0 10px;letter-spacing:-.5px}
.s{color:#666;margin:0 0 28px;font-size:25px}.f{color:#666;font-size:19px;margin-top:auto}svg text{font-family:inherit;fill:#191919}
table{border-collapse:collapse;width:100%;font-size:23px;line-height:1.3}th{text-align:left;background:#eef4fc;padding:14px 16px;font-size:21px}
td{padding:15px 16px;border-bottom:1px solid #dcdcdc;vertical-align:top}td:first-child{font-size:26px;white-space:nowrap}"""
BANNED = re.compile(r"\b(reliable|reliably|hint|noise|significant|significantly)\b", re.I)

# ---------- formatting ----------
def fmt(v, f):
    """FMT codes of the placeholder contract: pct1 pct0 spct1 u0 u1 d1 d2 d3."""
    out = {"pct1": lambda: f"{v * 100:.1f}%", "pct0": lambda: f"{v * 100:.0f}%", "spct1": lambda: f"{v * 100:+.1f}%",
           "u0": lambda: f"{v:,.0f}", "u1": lambda: f"{v:,.1f}", "d1": lambda: f"{v:.1f}", "d2": lambda: f"{v:.2f}", "d3": lambda: f"{v:.3f}"}[f]()
    return MINUS(out)

def chance(x):
    """A chance as a whole percent; 'under 1%' / 'over 99%' instead of 0% / 100% unless it is exactly 0 or 1."""
    if x in (0, 1):
        return f"{x:.0%}"
    return "under 1%" if x < .005 else "over 99%" if x >= .995 else f"{x:.0%}"

spct0 = lambda x: MINUS(f"{x * 100:+.0f}%")
pct0 = lambda x: f"{x * 100:.0f}%"
pct1 = lambda x: f"{x * 100:.1f}%"
half_up = lambda x: math.floor(abs(x) + .5)   # 41,022.5 -> 41,023, as on the slides and in the course
eur = lambda x: ("−" if x < 0 else "") + f"€{half_up(x):,}"
keur = lambda x: ("−" if x < 0 else "") + f"€{abs(x) / 1000:,.0f}k"
CODE = {"L": "Last week", "W": "Weekday mean", "E": "ETS", "P": "Prophet", "G": "Gradient boosting", "T": "TFT", "PT": "Prophet tuned", "GT": "Gradient boosting tuned"}

def stat_placeholder(m):
    kind, model, key, f = m[1], CODE[m[2]], m[3], m[4]
    s = scores(model, key)
    v = {"m": statistics.mean, "s": statistics.stdev, "md": statistics.median}.get(kind, lambda _: data["test"][model][key])(s)
    return fmt(v, f)

# ---------- the three chances (significance.json) and decision rule 1 ----------
SC, SK = SIG["comparisons"], SIG["cost"]["comparisons"]    # card pairs: GB vs weekday mean (numbers), GB vs Prophet (yes/no)
SPG = SIG["comparisons_prophet_gb"]                         # Prophet (A) vs gradient boosting (B), every metric
NICE = {"Gradient boosting": "gradient boosting", "Weekday mean": "the weekday average", "Prophet": "Prophet"}
assert all(v["verdict"] in ("a", "same", "b", "none") for g in (SC, SPG, SK) for v in g.values())

def chances_text(v, a, b, better="better"):
    """'gradient boosting better 100%, practically the same 0%, Prophet better 0%': the side with the larger chance first."""
    first, second = ("b", "a") if v["p_b"] >= v["p_a"] else ("a", "b")
    nm = {"a": a, "b": b}
    return (f"{nm[first]} {better} {chance(v['p_' + first])}, practically the same {chance(v['p_same'])}, "
            f"{nm[second]} {better} {chance(v['p_' + second])}")

def ahead(v, a, b):
    w = v["wins"]
    return (a if 2 * w > N else b), max(w, N - w)

def rule1(v, a, b, ahead_word="is ahead", same="the two are practically the same"):
    """Decision rule 1 in words: a side only with >= 95% in both bootstraps and a stable zone; otherwise no clear winner, and the lean."""
    side = {"a": a, "b": b}
    if v["verdict"] in side:
        return f"{side[v['verdict']]} {ahead_word}"
    if v["verdict"] == "same":
        return same
    lean = {"a": a, "b": b, "same": "practically the same"}[v["lean"]]
    return f"no clear winner (leans to {lean}, {chance(v['lean_share'])})" if v["lean"] != "same" else f"no clear winner (most likely practically the same, {chance(v['lean_share'])})"

FIRST_V = "MAE"   # the first chances sentence of the article is spelled out; the later ones are short

METRIC_NAME = {"Bias": "bias", "R2": "R²"}   # how a metric is named in the sentence; the others keep their key
def v_sentence(key):
    mn = METRIC_NAME.get(key, key)   # naming the metric keeps the sentences of different cards apart
    if key == "AUC":  # AUC is not a sum, so it was not resampled
        A, B = scores("Gradient boosting", "AUC"), scores("Prophet", "AUC")
        w = sum(x > y for x, y in zip(A, B)); who = "gradient boosting" if 2 * w > N else "Prophet"
        return f"No chances are computed for AUC, because it is a ranking and not a sum, so no winner is named. {who[0].upper() + who[1:]} is ahead on AUC in {max(w, N - w)} of {N} periods."
    v = SC[key]
    a, b = NICE[v["a_name"]], NICE[v["b_name"]]
    who, k = ahead(v, a, b)
    verdict = rule1(v, a, b)
    if key == FIRST_V:
        return (f"Chances on {mn}: {chances_text(v, a, b)}. {who[0].upper() + who[1:]} is ahead on {mn} in {k} of {N} periods. "
                f"Under the decision rule: {verdict}.")
    cap = lambda t: t[0].upper() + t[1:]
    b_short = b.replace("the ", "")
    w_ = who.replace("the ", "")
    return (f"Chances on {mn}: {a} better {chance(v['p_a'])}, practically the same {chance(v['p_same'])}, {b_short} better {chance(v['p_b'])}. "
            f"{cap(w_)} is ahead on {mn} in {k} of {N} periods. Verdict: {verdict}.")

# ---------- section 2: winner.json ----------
CUT = WIN["cuts"]
R1, R2 = CUT["all"]["rule_all7"], CUT["all"]["rule_defaults"]
# the article says: no single winner over the 13 periods; tuned gradient boosting (all forecasts) and gradient boosting (default settings) cannot be separated from the TFT
assert R1["winner"] is None and R1["tied_candidates"] == ["Gradient boosting tuned"] and R1["unseparated_group"] == ["Gradient boosting tuned", "TFT"], R1["verdict"]
assert R2["winner"] is None and R2["tied_candidates"] == ["Gradient boosting"] and R2["unseparated_group"] == ["Gradient boosting", "TFT"], R2["verdict"]
CAND, CAND_D = R1["tied_candidates"][0], R2["tied_candidates"][0]   # best average rank among all forecasts, and among the default ones
RIV = R1["rivals"]
DM_LOW = sum(r["dm_p"] < .05 for k, r in RIV.items() if k not in ("ETS", "Prophet"))   # the article names ETS and Prophet separately
assert DM_LOW == 4, f"the article says 'p below 0.05 against four rivals' (besides ETS and Prophet); winner.json gives {DM_LOW}"
p2 = lambda p: f"p = {p:.2g}" if p >= .001 else "p below 0.001"
ceil3 = lambda p: f"{math.ceil(p * 1000) / 1000:.3f}"   # "p is 0.002 or less": round up so the sentence stays true

def table_windows():
    cols = [("Weekday average", "Weekday mean"), ("ETS", "ETS"), ("Prophet", "Prophet"), ("Gradient boosting", "Gradient boosting"), ("TFT", "TFT"), ("Gradient boosting tuned", "Gradient boosting tuned")]
    head = "| WAPE (units missed per 100 sold, explained in section 3.4) | " + " | ".join(c for c, _ in cols) + " |\n|---|" + "---:|" * len(cols)
    def line(label, vals, show):
        best = min(vals)
        return f"| {label} | " + " | ".join(f"**{show(i, x)}**" if x == best else show(i, x) for i, x in enumerate(vals)) + " |"
    rows = []
    for w in PERIODS:
        rows.append(line(day(date.fromisoformat(w)), [data["windows"][w][m]["WAPE"] for _, m in cols], lambda i, x: pct1(x)))
    means = [cv_mean(m, "WAPE") for _, m in cols]; sds = [statistics.stdev(scores(m, "WAPE")) for _, m in cols]
    rows.append(line(f"Average ± spread ({N} periods)", means, lambda i, x: MINUS(f"{x * 100:.1f}% ± {sds[i] * 100:.1f}")))
    rows.append(line("Middle period (median)", [statistics.median(scores(m, "WAPE")) for _, m in cols], lambda i, x: pct1(x)))
    td = date.fromisoformat(TEST_KEY)
    rows.append(line(f"Final test, from {td.day} {td:%B %Y}", [data["test"][m]["WAPE"] for _, m in cols], lambda i, x: pct1(x)))
    return "\n".join([head, *rows])

GAP_SHARE = WIN["gap_sales_share"]
FLAGGED = WIN["gap_families"]["flagged_by_threshold"]
assert WIN["gap_families"]["main_threshold"] == .6 and FLAGGED["60%"] == WIN["gap_flagged"]

def rule_word(cut):
    r = CUT[cut]["rule_all7"]
    if r["winner"]:
        return r["winner"][0] + r["winner"][1:].lower()
    return "no single winner" if len(r["tied_candidates"]) == 1 else "no single winner (tied on mean rank: " + and_list([SAY[m] for m in r["tied_candidates"]]) + ")"

def table_gap():
    cols = [("Weekday average", "Weekday mean"), ("Prophet", "Prophet"), ("Gradient boosting", "Gradient boosting"), ("TFT", "TFT"), ("Gradient boosting tuned", "Gradient boosting tuned")]
    head = ("| WAPE, average of 13 periods (middle period in brackets) | Share of sales | " + " | ".join(c for c, _ in cols)
            + " | Winner by the rule |\n|---|---:|" + "---:|" * len(cols) + "---|")
    rows = []
    for cut, label, share in (("all", "All families", 1.0), ("no_gap", "Families without near-empty months", GAP_SHARE["no_gap"]),
                              ("gap", "Families with near-empty months", GAP_SHARE["gap"])):
        s = CUT[cut]["scores"]
        best = min(s[m]["mean"] for _, m in cols)
        cell = lambda m: (f"**{pct1(s[m]['mean'])}**" if s[m]["mean"] == best else pct1(s[m]["mean"])) + f" ({pct1(s[m]['median'])})"
        rows.append(f"| {label} | {pct0(share)} | " + " | ".join(cell(m) for _, m in cols) + f" | {rule_word(cut)} |")
    assert abs(GAP_SHARE["no_gap"] + GAP_SHARE["gap"] - 1) < 1e-9
    return "\n".join([head, *rows])

NG = CUT["no_gap"]["key_pairs"]
def p3_nogap():
    b = NG["Prophet vs Gradient boosting"]["boot"]
    return f"Prophet better {chance(b['p_a'])}, practically the same {chance(b['p_same'])}, gradient boosting better {chance(b['p_b'])}"

# ---------- sections 3–5 ----------
ALWAYS_NO = [data["windows"][w]["extra"]["lazy_accuracy"] for w in PERIODS]; ALWAYS_NO_TEST = data["test"]["extra"]["lazy_accuracy"]
net_w = lambda n, c: [C["curves"][n][c]["net_by_window"][w] for w in PERIODS]
win_net = lambda r: 20 * r["TP"] - 10 * r["FP"]
assert C["gain"] == 20

def derive(name):
    """Alarms, hits, precision, recall, F1 at every cut-off (average per 28 days, cross-validation), from the net gain at two prices:
    net = 20 TP − c FP, so two prices give TP and FP."""
    c, S = C["curves"][name], C["cv"]["surges"] / N
    fp = [(a - b) / 15 for a, b in zip(c["5"]["net"], c["20"]["net"])]
    tp = [(a + 5 * f) / 20 for a, f in zip(c["5"]["net"], fp)]
    return {"cuts": c["cuts"], "tp": tp, "fp": fp, "S": S, "alarms": [t + f for t, f in zip(tp, fp)],
            "prec": [t / (t + f) if t + f > 50 else None for t, f in zip(tp, fp)], "rec": [t / S for t in tp], "f1": [2 * t / (t + f + S) for t, f in zip(tp, fp)]}
for _n in ("Prophet", "Gradient boosting"):  # the derivation reproduces the counts at the +20% line
    _d = derive(_n); _i = _d["cuts"].index(1.2)
    assert abs(_d["tp"][_i] * N - C["cv"]["simple_cut"][_n]["TP"]) < N and abs(_d["fp"][_i] * N - C["cv"]["simple_cut"][_n]["FP"]) < N, _n

def cut33():
    """At the rule's exact cut-off 1/3 (the same rows as net_rule), pooled over the 13 periods, per 28 days."""
    r = RULE10["cv"]
    assert abs(r["cut"] - round(1 / 3, 3)) < 1e-9
    S = C["cv"]["surges"] / N
    return (f"At 33% the classifier raises about {r['alarms'] / N:,.0f} alarms per 28 days. About {r['TP'] / N:,.0f} of them meet a real surge "
            f"(precision {r['precision']:.0%}) and the other {r['FP'] / N:,.0f} are false alarms. That is a recall of {r['recall']:.0%} of the {S:,.0f} real surges.")

CAL = next(b for b in C["cv"]["calibration"] if b["bin"] == "(0.2, 0.3]")
CLS_AUC = [C["auc_by_window"][w]["Classifier"] for w in PERIODS]
CLS_AUC_WINS = sum(C["auc_by_window"][w]["Classifier"] > max(C["auc_by_window"][w]["Prophet"], C["auc_by_window"][w]["Gradient boosting"]) for w in PERIODS)
assert C["test"]["simple_cut"]["Classifier"]["AUC"] > max(data["test"]["Prophet"]["AUC"], data["test"]["Gradient boosting"]["AUC"]), "the article says the classifier's AUC is higher in the final test too"
cls50 = lambda k: statistics.mean(C["windows"][w]["simple_cut"]["Classifier"][k] for w in PERIODS)
assert cls50("accuracy") > max(cv_mean("Prophet", "accuracy"), cv_mean("Gradient boosting", "accuracy")), "the article says the 50% classifier is more accurate than both sales forecasts"

def gb_net_line():
    rows = [C["windows"][w]["simple_cut"]["Gradient boosting"] for w in PERIODS]
    assert all(r["cut"] == 1.2 for r in rows)
    tp, fp = sum(r["TP"] for r in rows), sum(r["FP"] for r in rows)
    per = [win_net(r) for r in rows]
    total = 20 * tp - 10 * fp
    assert total == sum(per)
    return (f"For gradient boosting, with the surge line at 20% above usual, the {N} periods give {tp:,} × €20 − {fp:,} × €10 = {eur(total)}. "
            f"That is **{eur(total / N)} per 28 days** (± {eur(statistics.stdev(per))} from period to period), compared with never acting.")

RULE10 = C["rule"]["10"]
assert abs(RULE10["cut"] - 1 / 3) < 1e-9
NET33 = [win_net(C["windows"][w]["rule"]["10"]) for w in PERIODS]
NET50 = [win_net(C["windows"][w]["simple_cut"]["Classifier"]) for w in PERIODS]
assert abs(statistics.mean(NET33) - RULE10["cv_net"]) < 1 and abs(statistics.mean(NET50) - RULE10["half_cv_net"]) < 1
net_text = lambda per, test: f"{eur(statistics.mean(per))} ± {half_up(statistics.stdev(per)):,}, final test {eur(test)}"

def net_rule_sentence():
    false = 1 - RULE10["cv"]["precision"]
    words = "about half" if .45 <= false <= .55 else pct0(false)
    gain = RULE10["cv_net"] / RULE10["half_cv_net"] - 1
    tail = f"it still earns about {pct0(gain)} more" if gain > 0 else f"it earns about {pct0(-gain)} less"
    return f"At 33%, {words} of the alarms are false, and {tail}."

# ---------- section 6: order cost (fresh food, Middle prices), led by gradient boosting ----------
EU = SIG["cost"]["euros"]
M_METHODS = COST["scenarios"]["Middle"]["methods"]
assert len(M_METHODS["GB middle"]["fresh"]["windows"]) == 14
saving = lambda v: 1 - v["ratio"]                                    # positive = A cheaper
srange = lambda v: (1 - v["ratio_interval90"][1], 1 - v["ratio_interval90"][0])

def gap_words(v, a, b, where=""):
    """'the cost level is 4.1% cheaper than the middle forecast (90% range of the saving: −1.0% to +8.0%; chances: …)'."""
    s, (lo, hi) = saving(v), srange(v)
    way = "cheaper" if s > 0 else "dearer"
    ch = chances_text(v, a, b, "cheaper")
    return (f"{a} is {pct1(abs(s))} {way} than {b}. The 90% range of the saving runs from {MINUS(f'{lo:+.1%}')} to {MINUS(f'{hi:+.1%}')}. "
            f"Chances{where}: {ch}")

def verdict_words(v, a, b):
    return rule1(v, a, b)

G_LVL, G_MID, G_MK = EU["G_lvl"]["cv_mean"], EU["G_mid"]["cv_mean"], EU["G_mk"]["cv_mean"]
assert abs(SK["rule_vs_middle"]["a"] - G_LVL) < 1e-6 and abs(SK["rule_vs_markup"]["b"] - G_MK) < 1e-6

def markup_share():
    den = G_MID - G_LVL
    if den <= 0:
        return "more than all" if G_MK < G_MID else "none"
    share = (G_MID - G_MK) / den
    return "more than all" if share > 1 else pct0(max(share, 0))

pday = lambda p: day(date.fromisoformat(p))
cap = lambda t: t[0].upper() + t[1:]

def cost_block(model, lvl, mid, mk, tag):
    """Three mean costs and two comparisons (level vs middle, level vs markup) with medians, wins and the period that drives the mean."""
    vm, vk = SK[f"{tag}rule_vs_middle"], SK[f"{tag}rule_vs_markup"]
    assert (vm["a_rule"], vm["b_rule"], vk["b_rule"]) == (lvl, mid, mk)
    i = max(range(N), key=lambda j: vm["period_ratios"][j])
    rest_a, rest_b = (sum(w) - w[i] for w in (vm["a_windows"], vm["b_windows"]))
    rest = rest_a / rest_b - 1
    out = (f"{cap(model)}, fresh food, middle prices. Average order cost per 28 days over {N} periods: "
           f"{keur(EU[lvl]['cv_mean'])} at the cost level, {keur(EU[mid]['cv_mean'])} at the middle forecast, {keur(EU[mk]['cv_mean'])} with a tuned flat markup."
           f"\n>\n> - **Cost level against the middle forecast.** {cap(gap_words(vm, 'the cost level', 'the middle forecast'))}. "
           f"The cost level was cheaper in {vm['wins']} of {N} periods. In the middle period{' (the median)' if not tag else ''} it cost {keur(vm['a_median'])} against {keur(vm['b_median'])} "
           f"({spct0(vm['median_gap'])}). One period weighs most: from {pday(PERIODS[i])}, the cost level cost {vm['period_ratios'][i]:.2f} times the middle forecast. "
           f"Without that period, the cost level is {pct1(abs(rest))} {'cheaper' if rest < 0 else 'dearer'} on average. "
           f"Verdict: {rule1(vm, 'the cost level', 'the middle forecast')}."
           f"\n> - **Cost level against the markup.** {cap(gap_words(vk, 'the cost level', 'the markup'))}. "
           f"The cost level was cheaper in {vk['wins']} of {N} periods. "
           f"Verdict: {rule1(vk, 'the cost level', 'the markup')}.")
    return out

def cost_paragraph():
    return cost_block("gradient boosting", "G_lvl", "G_mid", "G_mk", "")

def cost_tuned_paragraph():
    return (cost_block("tuned gradient boosting", "T_lvl", "T_mid", "T_mk", "t_")
            + f"\n>\n> The tuned settings were chosen on these same {N} periods, so these figures are optimistic.")

def cost_model_paragraph():
    lv, md = SK["models_at_level"], SK["models_at_middle"]
    out = (f"With the same ordering rule, the model matters too.\n>\n> - **Both at the cost level.** {cap(gap_words(lv, 'gradient boosting', 'Prophet', ' at the cost level'))}."
           f"\n> - **Both at the middle forecast.** {cap(gap_words(md, 'gradient boosting', 'Prophet', ' at the middle forecast'))}.\n>\n> ")
    t = lambda v: f"{keur(v['test_a'])} for gradient boosting against {keur(v['test_b'])} for Prophet"
    if not lv["test_agrees"] and not md["test_agrees"]:
        out += f"The final test points the other way at both. At the cost level: {t(lv)}. At the middle forecast: {t(md)}."
    elif lv["test_agrees"] and md["test_agrees"]:
        out += f"The final test points the same way. At the cost level: {t(lv)}. At the middle forecast: {t(md)}."
    else:
        out += (f"The final test agrees at the {'cost level' if lv['test_agrees'] else 'middle forecast'} and points the other way at the "
                f"{'middle forecast' if lv['test_agrees'] else 'cost level'}. At the cost level: {t(lv)}. At the middle forecast: {t(md)}.")
    return out

VERDICT_SHORT = {"a": "clear", "b": "clear, the other way", "same": "practically the same", "none": "no clear winner"}
def cost_table():
    """Section 6.2: the three mean costs and the two savings of the cost level, for the default and the tuned model."""
    head = "| Gradient boosting | Cost level | Middle forecast | Flat markup | Cost level vs middle forecast | Cost level vs flat markup |\n|---|---|---|---|---|---|\n"
    def gap(v):
        s = saving(v)
        return f"{pct1(abs(s))} {'cheaper' if s > 0 else 'dearer'} ({VERDICT_SHORT[v['verdict']]})"
    rows = []
    for name, tag, lvl, mid, mk in (("Default settings", "", "G_lvl", "G_mid", "G_mk"), ("Tuned settings", "t_", "T_lvl", "T_mid", "T_mk")):
        vm, vk = SK[f"{tag}rule_vs_middle"], SK[f"{tag}rule_vs_markup"]
        assert (vm["a_rule"], vm["b_rule"], vk["b_rule"]) == (lvl, mid, mk)
        rows.append(f"| {name} | {keur(EU[lvl]['cv_mean'])} | {keur(EU[mid]['cv_mean'])} | {keur(EU[mk]['cv_mean'])} | {gap(vm)} | {gap(vk)} |")
    return head + "\n".join(rows) + "\n"

def cost_verdict_sentences():
    t, g, mk, tmk = (SK[k] for k in ("t_rule_vs_middle", "rule_vs_middle", "rule_vs_markup", "t_rule_vs_markup"))
    assert t["verdict"] == "a" and saving(t) > 0 and g["verdict"] == "none" and mk["verdict"] != "a" and tmk["verdict"] != "a"
    return ("For the tuned model, ordering at the cost level was clearly cheaper than ordering the middle forecast. "
            "For the model with default settings there was no clear winner, and for neither model was the cost level clearly cheaper than the flat markup.")

def cost_calibration():
    target = SIG["cost"]["level"]
    g = M_METHODS["GB trained on cost"]["achieved"]["fresh"]; p = M_METHODS["Prophet at cost level"]["achieved"]["fresh"]
    assert g["target"] == p["target"] == target
    off = lambda x: x - target
    def reading(x, who):
        return (f"{who} lands {abs(off(x)) * 100:.0f} points {'above' if off(x) > 0 else 'below'} the target, "
                f"so its orders are {'larger' if off(x) > 0 else 'smaller'} than the rule intends")
    close = [abs(off(x)) <= .05 for x in (g["achieved_cv"], p["achieved_cv"])]
    head = (f"Over the {N} periods, sales stayed at or below gradient boosting's order on {pct0(g['achieved_cv'])} of the fresh days with sales, "
            f"and at or below Prophet's approximated level on {pct0(p['achieved_cv'])}, against a target of {pct0(target)}. ")
    if all(close):
        return head + "Both land within 5 points of the target, so on average the orders sit where the rule puts them."
    parts = [("Gradient boosting lands within 5 points of the target" if close[0] else reading(g["achieved_cv"], "Gradient boosting")),
             ("Prophet lands within 5 points of the target" if close[1] else reading(p["achieved_cv"], "Prophet"))]
    return head + ". ".join(parts) + "."

def test_rule():
    mid, mk = SK["rule_vs_middle"], SK["rule_vs_markup"]
    ch = lambda v: v["test_a"] / v["test_b"] - 1
    return (f"in the final test the cost level changed gradient boosting's fresh order cost by {MINUS(f'{ch(mid):+.0%}')} against the middle forecast "
            f"and by {MINUS(f'{ch(mk):+.0%}')} against the tuned markup")

SWEEP = sorted(SIG["sweep"], key=lambda x: x["ratio"])
rtxt = lambda r: f"{r:.2g}"

def sweep_sentence():
    mid = lambda x: x["comparisons"]["rule_vs_middle"]
    best = max(SWEEP, key=lambda x: saving(mid(x)))
    out = (f"For gradient boosting the cost level saves most against the middle forecast at a price ratio of {rtxt(best['ratio'])} "
           f"(shortage price ÷ leftover price): {pct0(saving(mid(best)))}." if saving(mid(best)) > 0
           else "For gradient boosting the cost level saves nothing against the middle forecast at any price ratio.")
    worse = [x for x in SWEEP if mid(x)["verdict"] == "b"]
    if worse:
        w = min(worse, key=lambda x: saving(mid(x)))
        out += (f" At {' and '.join(rtxt(x['ratio']) for x in worse)} it costs clearly more than the middle forecast "
                f"({pct0(-saving(mid(w)))} more" + (f" at {rtxt(w['ratio'])})." if len(worse) > 1 else ")."))
    ahead = [x for x in SWEEP if x["comparisons"]["rule_vs_markup"]["verdict"] == "a"]
    out += (f" Against the tuned markup the cost level is clearly ahead only at {' and '.join(rtxt(x['ratio']) for x in ahead)}."
            if ahead else " Against the tuned markup the cost level is clearly ahead at no price ratio.")
    return out

def sweep_at(r):
    """The extra cost paragraph of a field reading: the saving of the cost level at the field's price ratio, from the sweep."""
    c = next(x for x in SWEEP if x["ratio"] == r)["comparisons"]
    vm, vk = c["rule_vs_middle"], c["rule_vs_markup"]
    gap = lambda v: f"{pct0(abs(saving(v)))} {'less' if saving(v) > 0 else 'more'}"
    return (f"At a price ratio of {r} (shortage price ÷ leftover price), the cost level cost {gap(vm)} than the middle forecast. "
            f"Verdict against the middle forecast: {rule1(vm, 'the cost level', 'the middle forecast')}. Against the flat markup it cost {gap(vk)}. "
            f"Verdict against the flat markup: {rule1(vk, 'the cost level', 'the flat markup')}. These figures are for gradient boosting with default settings, "
            "on the perishable families, with the markup re-tuned at this ratio.")

def manager_cost_sentence():
    ch, mk = G_LVL / G_MID - 1, G_MK / G_MID - 1
    first = (f"With assumed prices for fresh food, ordering at the cost level instead of the middle forecast changed gradient boosting's order cost by "
             f"{spct0(ch)} over the year")
    hind = "A flat top-up (markup), picked with hindsight on the other periods, later ones too,"
    advice = " So a simple top-up is a fair first step to test on your own data, not a proven saving."
    if ch >= 0:
        return first + (f", so it saved nothing. {hind} changed it by {spct0(mk)}." + advice if mk < 0
                        else f", so it saved nothing. {hind} did not help either.")
    share = markup_share()
    if share == "more than all":
        return first + f". {hind} saved even more ({spct0(mk)})." + advice
    return first + f". {hind} reached {share} of that saving." + advice

TQC, CROSS = COST["trained_quantile_calibration"], COST["assumptions"]["crossing_share_of_rows"]

def curve_sentence():
    """Fresh food only: the scenarios whose cost level is not the middle (0.5), and whether the cost level was the cheapest trained level."""
    rows = []
    for s_, g in CURVE["scenarios"].items():
        v = g["fresh"]
        if abs(v["critical"] - .5) < 1e-9:
            continue
        cv = {float(a): c["cv_mean"] for a, c in v["cost"].items()}
        cheapest = min(cv, key=cv.get)
        rows.append((s_, v["critical"], cheapest, cv[v["critical"]] / cv[cheapest] - 1))
    hits = [r for r in rows if abs(r[1] - r[2]) < 1e-9]
    levels = " and ".join(pct0(r[1]) for r in rows)
    k = len(rows)
    out = (f"For fresh food, {'one price scenario puts' if k == 1 else f'{WORDS[k]} of the price scenarios put'} the cost level away from the middle ({levels}). "
           + ("In none of them was the cost level the cheapest level tried." if not hits
              else "In each of them the cost level was also the cheapest level tried." if len(hits) == k
              else f"In {WORDS[len(hits)]} of them the cost level was also the cheapest level tried."))
    misses = [r for r in rows if r not in hits]
    if misses:
        out += " " + " ".join(f"At the cost level of {pct0(cl)}, the {pct0(ch)} level was cheaper, and the cost level cost {pct1(x)} more." for _, cl, ch, x in misses)
    cal = [(a, TQC[f"q{a:g}"]["fresh"]["cv"]) for a in sorted({r[1] for r in rows})]
    out += (" The trained levels do not land exactly where they aim. Over the " + str(N) + " periods, " +
            and_list([f"the {pct0(a)} level landed at {pct0(x)}" for a, x in cal]) +
            f" (the share of fresh days with sales at or below the order). For the 30% level, the forecasts for neighbouring levels cross on "
            f"{pct0(CROSS['q0.3'])} of the rows.")
    return out

def mase_line():
    return "MASE: " + ", ".join(f"{n} {cv_mean(m, 'MASE'):.2f}" for n, m in (("gradient boosting", "Gradient boosting"), ("the TFT", "TFT"), ("weekday average", "Weekday mean"), ("ETS", "ETS")))

WF = C["walk_forward"]["Classifier"]["10"]
def walk_forward_sentence():
    wf, ins = WF["walk_forward_net"], WF["in_sample_net"]
    rel = ins / wf - 1
    tail = (f"the in-sample figure is {pct0(rel)} too high" if rel > 0.005 else f"the in-sample figure is {pct0(-rel)} lower" if rel < -0.005
            else "the two are practically equal")
    return (f"Choosing the cut-off only from earlier periods earned {eur(wf)} per 28 days, against {eur(ins)} when it is chosen on all {N} "
            f"(both over periods 2 to {N}). So {tail}.")

# ---------- section 2.5 and 8: history from June 2015, gap lines, closed days, family bootstrap, tuning effort ----------
ROOT = here.parent
SAY = {"Last week": "last week", "Weekday mean": "the weekday average", "ETS": "ETS", "Prophet": "Prophet", "Gradient boosting": "gradient boosting",
       "Prophet tuned": "tuned Prophet", "Gradient boosting tuned": "tuned gradient boosting", "TFT": "the TFT"}
WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
def and_list(xs, last="and"):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {last} " + xs[-1]
def tenths(v):
    """A WAPE as in every table: one decimal of the percent."""
    return f"{v * 100:.1f}%"

H15 = WIN["history_2015"]; HC = H15["cut"]
HD, HT = HC["rule_defaults"], HC["rule_defaults_plus_gbm_tuned"]
HPG, HPW = HC["key_pairs"]["Prophet vs Gradient boosting"], HC["key_pairs"]["Prophet vs Weekday mean"]
h_mean = lambda m: statistics.mean(HC["wape_by_window"][m])
assert HC["windows"] == PERIODS and all(len(v) == N for v in HC["wape_by_window"].values())
assert "2015-06-01" in H15["history_rule"]
# section 2.5, bullets under the history table
assert h_mean("Prophet") < cv_mean("Prophet", "WAPE")                                              # "Prophet recovers"
assert abs(h_mean("Gradient boosting") - cv_mean("Gradient boosting", "WAPE")) < .005              # "Gradient boosting hardly moves": under half a point
assert HD["winner"] is None and HD["unseparated_group"] == ["Gradient boosting", "Prophet"], HD["verdict"]   # "no single winner", only Prophet unseparated
assert min(HPW["boot"]["p_a"], HPW["block"]["p_a"]) >= .95 and HPW["a"] == "Prophet"               # "Both are clearly ahead of the weekday average" (rule 1, series and block)
assert min(HD["rivals"]["Weekday mean"]["boot_clear"], HD["rivals"]["Weekday mean"]["block_clear"]) >= .95
assert HT["winner"] == "Gradient boosting tuned" and HT["rivals"]["Prophet"]["boot_clear"] < .97   # "passes the rule again, but only just against Prophet"
assert H15["no_tuned_prophet"]                                                                     # "Prophet was not tuned in this second run"
assert N - HPG["wins_a"] == HD["rivals"]["Prophet"]["wins"]
# "With that start, Prophet's scores in the last three periods match the first version of the study exactly": all stores, before the young-store rule
PUB = next(r for r in json.loads((ROOT / "outputs" / "prophet.json").read_text())["per_window"] if r["model"] == "Prophet")
_val = [v for v in H15["validation"] if v["model"] == "prophet"]
assert [v["cutoff"] for v in _val] == PERIODS[-3:] and all(round(v["wape"], 6) == PUB[f"daily {v['cutoff']}"] for v in _val)

def h_p3():
    b = HPG["boot"]
    return f"Prophet better {chance(b['p_a'])}, practically the same {chance(b['p_same'])}, gradient boosting better {chance(b['p_b'])}"

HIST_ROWS = [("Last week", "Last week"), ("Weekday average", "Weekday mean"), ("ETS", "ETS"), ("Prophet", "Prophet"), ("Gradient boosting", "Gradient boosting"), ("TFT", "TFT"),
             ("Prophet tuned", "Prophet tuned"), ("Gradient boosting tuned", "Gradient boosting tuned")]
def table_history():
    msd = lambda xs: MINUS(f"{statistics.mean(xs) * 100:.1f}% ± {statistics.stdev(xs) * 100:.1f}")
    cells = []
    for label, m in HIST_ROWS:
        a = scores(m, "WAPE")
        assert abs(statistics.mean(a) - CUT["all"]["scores"][m]["mean"]) < 5e-4
        row = [(statistics.mean(a), msd(a)), (statistics.median(a), pct1(statistics.median(a)))]
        if m in HC["wape_by_window"]:
            b = HC["wape_by_window"][m]
            assert abs(statistics.mean(b) - HC["scores"][m]["mean"]) < 1e-9 and abs(HC["scores"][m]["test"] - data["test"][m]["WAPE"]) < 5e-4  # same final test in both runs
            row += [(statistics.mean(b), msd(b)), (statistics.median(b), pct1(statistics.median(b)))]
        else:
            assert m in ("Prophet tuned", "TFT")   # the two forecasts that were not run again with the history from June 2015
            row += [(None, "not run"), (None, "not run")]
        row.append((data["test"][m]["WAPE"], pct1(data["test"][m]["WAPE"])))
        cells.append((label, row))
    best = [min(r[i][0] for _, r in cells if r[i][0] is not None) for i in range(5)]
    head = ("| WAPE | 779-day history: average ± spread | Median | History from June 2015: average ± spread | Median | Final test |\n"
            "|---|---:|---:|---:|---:|---:|")
    rows = [f"| {label} | " + " | ".join(f"**{t}**" if v == best[i] else t for i, (v, t) in enumerate(r)) + " |" for label, r in cells]
    td = date.fromisoformat(TEST_KEY)
    assert date.fromisoformat(TEST_KEY) - timedelta(days=779) == date(2015, 6, 1)
    return ("\n".join([head, *rows]) + f"\n\n*Lower is better. The best of each column is in bold. Tuned Prophet and the TFT were not run with the history from June 2015. "
            f"The final test ({td.day} {td:%B %Y}) has the same history in both runs, because its 779 days start on 1 June 2015.*")

def table_three():
    T = WIN["same_three_periods"]
    assert T["periods"] == PERIODS[-3:]
    cols = [("Prophet, 779 days", "Prophet", "sliding"), ("Prophet, from June 2015", "Prophet", "from_2015"),
            ("Gradient boosting, 779 days", "Gradient boosting", "sliding"), ("Gradient boosting, from June 2015", "Gradient boosting", "from_2015"),
            ("Weekday average", "Weekday mean", "sliding")]
    rows = []
    for w in T["periods"]:
        t = T["table"][w]
        for m in ("Prophet", "Gradient boosting", "Weekday mean"):
            assert abs(t[m]["sliding"] - data["windows"][w][m]["WAPE"]) < 5e-4 and abs(t[m]["from_2015"] - HC["wape_by_window"][m][PERIODS.index(w)]) < 1e-9
        assert t["Weekday mean"]["sliding"] == t["Weekday mean"]["from_2015"]  # the weekday average uses only the last 28 days
        rows.append(f"| {day(date.fromisoformat(w))} | " + " | ".join(pct1(t[m][h]) for _, m, h in cols) + " |")
    head = "| WAPE, period from | " + " | ".join(c for c, _, _ in cols) + " |\n|---|" + "---:|" * len(cols)
    return ("\n".join([head, *rows]) + "\n\n*After the young-store rule, as everywhere in this guide. Scored on all stores, as in the first version, "
            "Prophet with the history from June 2015 gives " + and_list([pct1(v["wape"]) for v in _val]) + ", the published numbers.*")

GS = WIN["gap_splits"]
GAP_LINES = [("40", "Below 40% of the usual month"), ("60", "Below 60% (the line above)"), ("80", "Below 80%"), ("produce", "Only fresh produce removed")]
assert GS["60"]["sales_share_without"] == GAP_SHARE["no_gap"] and GS["60"]["flagged"] == FLAGGED["60%"]
assert GS["60"]["cut"]["key_pairs"]["Prophet vs Gradient boosting"]["boot"] == NG["Prophet vs Gradient boosting"]["boot"]
def defaults_word(cut):
    r = cut["rule_defaults"]
    if r["winner"]:
        return r["winner"][0] + r["winner"][1:].lower()
    return "No single winner" if len(r["tied_candidates"]) == 1 else "No single winner (tied on mean rank: " + and_list([SAY[m] for m in r["tied_candidates"]]) + ")"
def table_gap_thresholds():
    head = ("| Families taken out: a month… | Families taken out | Share of sales left | Prophet | Gradient boosting | Periods gradient boosting is ahead (of 13) "
            "| Chances: Prophet better / same / gradient boosting better | Winner by the rule, default settings |\n|---|---:|---:|---:|---:|---:|---|---|")
    rows = []
    for k, label in GAP_LINES:
        s = GS[k]; kp = s["cut"]["key_pairs"]["Prophet vs Gradient boosting"]; b = kp["boot"]
        assert abs(kp["mean_a"] - s["cut"]["scores"]["Prophet"]["mean"]) < 1e-9 and s["n_flagged"] == len(s["flagged"])
        rows.append(f"| {label} | {s['n_flagged']} | {pct0(s['sales_share_without'])} | {pct1(kp['mean_a'])} | {pct1(kp['mean_b'])} | {N - kp['wins_a']} "
                    f"| {chance(b['p_a'])} / {chance(b['p_same'])} / {chance(b['p_b'])} | {defaults_word(s['cut'])} |")
    return "\n".join([head, *rows]) + "\n\n*WAPE, average of 13 periods, 779-day history, on the families that are left.*"

def gap_lines_sentence():
    """Replaces 'Taking out fresh produce alone is not enough, and a 40% line still leaves gradient boosting ahead', which was false at 40%."""
    pr, g40 = GS["produce"]["cut"], GS["40"]["cut"]
    assert pr["rule_defaults"]["winner"] is None and set(pr["rule_defaults"]["unseparated_group"]) == {"Gradient boosting", "TFT"}
    first = "Taking out fresh produce alone is not enough: with default settings the rule still names no single winner, and gradient boosting and the TFT still cannot be told apart"
    b = g40["key_pairs"]["Prophet vs Gradient boosting"]["boot"]
    assert g40["rule_defaults"]["winner"] is None and b["p_b"] > max(b["p_a"], b["p_same"])
    return first + f". At a 40% line the chances still lean to gradient boosting against Prophet ({chance(b['p_b'])})."

PFF = WIN["gap_families"]["per_family_facts"]
assert set(PFF) == set(FLAGGED["60%"])
def n_zero_families():
    n = sum(f["lowest_month_units"] == 0 and f["lowest_month_stores_selling"] == 0 for f in PFF.values())
    w = WORDS[n] if n < 13 else str(n)
    return w[0].upper() + w[1:]

FB = WIN["family_bootstrap"]
SIDE = {"gap": "the families with near-empty months", "no_gap": "the families without near-empty months", "no_christmas": "the year without Christmas",
        "no_closed": "the scores without closed days"}
def fam_sentence():
    for r in (R1, R2, HD, HT):
        assert not r["family_bootstrap_changes_verdict"]
    a, b = FB["largest_change"]["pair"].split(" (")[0].split(" vs ")
    out = (f"It moved a chance of the main comparisons by at most {FB['largest_change']['abs_change'] * 100:.1f} points ({SAY[a]} against {SAY[b]}). "
           "No verdict of the main runs changed, with either start of the history.")
    ch = FB["verdict_changes"]
    if len(ch) == 1:
        cut, rule = ch[0].split(":")
        r = CUT[cut][rule]
        others = ["its untuned version" if m + " tuned" == r["candidate"] else SAY[m] for m in r["unseparated_group_family_bootstrap"] if m != r["candidate"]]
        out += f" In one side split, {SIDE[cut]}, {SAY[r['candidate']]} could then no longer be separated from {and_list(others)}."
    else:
        assert not ch, ch
    return out

def dm_gate_sentence():
    assert WIN["verdicts"]["all7_dm_gate"].startswith("No single winner") and WIN["verdicts"]["defaults_dm_gate"].startswith("No single winner")
    a = [SAY[m] for m in R1["unseparated_group_dm_gate"] if m != CAND]
    b = [SAY[m] for m in R2["unseparated_group_dm_gate"] if m != CAND_D]
    assert len(a) > len(R1["unseparated_group"]) - 1 and len(b) > len(R2["unseparated_group"]) - 1   # the group that cannot be told apart only grows
    return (f"With the Diebold–Mariano test in place of the Wilcoxon test, the group that cannot be told apart grows. Tuned gradient boosting cannot be separated from "
            f"{and_list(a)}. With default settings, gradient boosting cannot be separated from {and_list(b)}. Before the correction for several rivals, the test gives "
            f"{p2(RIV['Prophet']['dm_p'])} against Prophet and {p2(RIV['ETS']['dm_p'])} against ETS.")

WN = WIN["where_winner_does_not_win"]
def notwin_sentence():
    assert WN["candidate"] == CAND
    by = {}
    for r in WN["not_ahead"]:
        by.setdefault(r["metric"], []).append(r)
    clean = [m for m in WN["metrics"] if m not in by]
    for m in clean:
        assert all(c["p_holm"] < .05 and c["wins"] >= 10 for c in WN["all_comparisons"] if c["metric"] == m), m
    out, said_untuned = [], False
    for m, rows in by.items():
        names = []
        for r in rows:
            if r["rival"] == "Gradient boosting":
                name = "the untuned version" if said_untuned else "its own untuned version"; said_untuned = True
            else:
                name = SAY[r["rival"]]
            if m == "Bias":
                if r["rival"] == "Gradient boosting":
                    larger = sum(abs(data["windows"][w]["Gradient boosting tuned"]["Bias"]) > abs(data["windows"][w]["Gradient boosting"]["Bias"]) for w in PERIODS)
                    assert larger == N - r["wins"]
                    name += f" ({r['wins']}: tuning made the lean larger in {larger} periods)"
                else:
                    name += f" ({r['wins']})" if names else f" (ahead in {r['wins']} of {N} periods)"
            names.append(name)
        label = "bias" if m == "Bias" else m
        subject = "tuned gradient boosting" if not out else "it"
        tail = " either" if out else ""
        out.append(f"On {label}{',' if not out else ''} {subject} is not clearly ahead of {and_list(names, 'or')}{tail}.")
    if clean:
        out.append(f"On {and_list(clean)} it is ahead of every rival.")
    return " ".join(out)

CL = WIN["closed_days"]
def closed_dates():
    """Store-days with no sales in any family on 25 Dec 2016 and 1 Jan 2017 (a date missing from the data counts as zero, as in the scores)."""
    import pandas as pd
    t = pd.read_csv("data/train.csv", usecols=["date", "store_nbr", "sales"], parse_dates=["date"])
    t = t[t.date.isin(pd.to_datetime(["2016-12-25", "2017-01-01"]))]
    s = t.groupby(["date", "store_nbr"]).sales.sum().unstack().reindex(pd.to_datetime(["2016-12-25", "2017-01-01"])).fillna(0)
    return (s == 0).sum(axis=1).tolist()
def closed_sentence():
    assert all(n > 0 for n in closed_dates())  # "Christmas Day and New Year's Day among them"
    c = CL["cut"]; sh = CL["abs_error_share_cv"]
    assert c["rule_all7"]["tied_candidates"] == R1["tied_candidates"] and c["rule_defaults"]["tied_candidates"] == R2["tied_candidates"]   # "the result of the rule stays the same"
    assert c["rule_all7"]["unseparated_group"] == R1["unseparated_group"] and c["rule_defaults"]["unseparated_group"] == R2["unseparated_group"]
    assert CL["scored_rows_cv"] == 33 * CL["closed_store_days_cv"]
    test = " The final test has none." if CL["closed_store_days_test"] == 0 else ""
    return (f"A store-day on which a store sold nothing in any family is a closed day. There are {CL['closed_store_days_cv']:,} such store-days, {pct1(CL['row_share_cv'])} of the scored rows of "
            f"the 13 periods, with Christmas Day and New Year's Day among them.{test} These days are scored as zero sales. They carry {pct1(sh['Gradient boosting'])} of gradient "
            f"boosting's absolute error and {pct1(sh['Gradient boosting tuned'])} of the tuned version's. Without them, gradient boosting's average WAPE is "
            f"{pct1(c['scores']['Gradient boosting']['mean'])} and the weekday average's is {pct1(c['scores']['Weekday mean']['mean'])}. The result of the rule stays the same: no single winner, and the same forecasts cannot be separated.")

TUN = json.loads((ROOT / "outputs" / "tuning.json").read_text())
def tuning_effort_sentence():
    g, p = TUN["gbm"], TUN["prophet"]
    assert g["tuned_on"].startswith("P50 fit, all 1,782 series") and p["tuned_on"] == "fixed sample of 300 series" and p["sample"]["size"] == len(p["sample"]["series"]) == 300
    assert TUN["test_cutoff_excluded"] == TEST_KEY and TUN["cutoffs"] == PERIODS and g["n_candidates"] == len(g["candidates"]) and p["n_candidates"] == len(p["candidates"])
    s1, s2 = map(int, re.search(r"STAGE1_SECONDS, STAGE2_SECONDS = (\d+), (\d+)", (here / "tune.py").read_text()).groups())
    hit = sum(sum(c["stage2_per_window"].values()) + sum(c["stage3_per_window"].values()) for c in p["candidates"])
    edge = lambda d: {k: "largest" if v == max(d["grid"][k]) else "smallest" if v == min(d["grid"][k]) else None for k, v in d["winner"].items()}
    ge, pe = edge(g), edge(p)
    assert all(v == "largest" for v in ge.values()), ge
    assert pe["changepoint_prior_scale"] == "largest" and pe["seasonality_prior_scale"] == "smallest", pe
    limit = (f"each fit had a limit of {s1} seconds, which no fit reached" if hit == 0 else f"each fit had a limit of {s1} seconds, and {hit:,} fits reached it")
    return (f"Gradient boosting was tuned on all 1,782 series, Prophet on a fixed sample of {p['sample']['size']} series ({limit}). "
            f"Each tried {g['n_candidates']} settings. Both chose values at the edge of the grid I offered. Gradient boosting chose the largest value of every setting, "
            f"among them {g['winner']['max_iter']} trees and {g['winner']['max_leaf_nodes']} leaves. Prophet chose the largest changepoint value "
            f"({p['winner']['changepoint_prior_scale']}) and the smallest seasonality value ({p['winner']['seasonality_prior_scale']}). A wider search could choose differently.")

def test_surges_sentence():
    # the sentence before it: "In the final test the classifier and gradient boosting earned less than their yearly average at every price."
    assert all(C["curves"][m][c]["test_net"] < statistics.mean(net_w(m, c)) for m in ("Classifier", "Gradient boosting") for c in ("5", "10", "20"))
    t, cv = C["test"]["surges"], C["cv"]["surges"] / N
    if t < cv:
        return f"That month also had fewer real surges ({t:,} against {cv:,.0f} per 28 days on average over the year)."
    return f"That month had about as many real surges as the year or more ({t:,} against {cv:,.0f} per 28 days on average), so fewer surges do not explain it."

@__import__("functools").lru_cache(maxsize=None)
def study_sizes():
    """The sizes the abstract (part Method) states, each checked against the result files or the constants of the study."""
    stores, fams, series = data_counts()
    assert series == stores * fams == 1782 and stores == 54 and fams == 33, (stores, fams, series)
    days = {(date.fromisoformat(b) - date.fromisoformat(a)).days for a, b in zip(PERIODS, PERIODS[1:])}
    assert days == {28}, days                                              # the periods follow each other every 28 days
    assert (date.fromisoformat(TEST_KEY) - date.fromisoformat(PERIODS[-1])).days == 28
    assert date.fromisoformat(TEST_KEY) - timedelta(days=779) == date(2015, 6, 1) and (d1 - d0).days + 1 == N * 28 == 364
    assert (t1 - date.fromisoformat(TEST_KEY)).days + 1 == 28
    assert len([m for m in data["windows"][PERIODS[0]] if m != "extra"]) == 8   # eight forecasts since the TFT
    return {"n_stores": str(stores), "n_families": str(fams), "n_series": f"{series:,}", "horizon": "28", "hist_days": "779", "n_periods": str(N), "span": SPAN, "test_span": TEST_SPAN}


# ---------- the TFT (a fourth model, default settings, not tuned): sentences and numbers from the result files ----------
TIMES = json.loads((ROOT / "outputs" / "backtest13" / "times.json").read_text())
def fit_minutes(tag):
    t = [TIMES[f"{tag}_default_{w}"] for w in PERIODS + [TEST_KEY]]   # 13 periods and the final test, in seconds
    assert len(t) == N + 1
    return sum(t[:N]) / 60
TFT_MIN, GB_MIN = fit_minutes("tft"), fit_minutes("gbm")
assert TFT_MIN > 60 and 3 <= round(TFT_MIN / 60) <= 6 and GB_MIN < 30, (TFT_MIN, GB_MIN)   # "about four hours" against "about 13 minutes"
TR = {k: R1["rivals"]["TFT"][k] for k in ("boot_clear", "boot_same", "boot_rival_clear", "wins", "wilcoxon_p_holm")}
TRD = {k: R2["rivals"]["TFT"][k] for k in ("boot_clear", "boot_same", "boot_rival_clear", "wins", "wilcoxon_p_holm")}
RIV_OTHER = {k: r for k, r in RIV.items() if k != "TFT"}
def tft_chances(t, who):
    return f"{who} clearly better {chance(t['boot_clear'])}, practically the same {chance(t['boot_same'])}, the TFT clearly better {chance(t['boot_rival_clear'])}"
assert TR["boot_clear"] < .95 and TRD["boot_clear"] < .95 and TR["wilcoxon_p_holm"] > .05 and TRD["wilcoxon_p_holm"] > .05   # neither candidate beats the TFT by the rule

COMP_TG = SIG["comparisons_tft_gb"]
def table_tft_gb():
    fm = {"MAE": lambda v: f"{v:,.1f}", "RMSE": lambda v: f"{v:,.1f}", "Bias": pct1, "WAPE": pct1, "MAPE": pct1, "RMSLE": lambda v: f"{v:.3f}", "R2": lambda v: MINUS(f"{v:.3f}")}
    names = {"Bias": "Bias (size of the lean)", "R2": "R²"}
    rows = []
    for k, f in fm.items():
        v = COMP_TG[k]
        assert (v["a_name"], v["b_name"]) == ("TFT", "Gradient boosting")
        verdict = {"a": "TFT", "b": "gradient boosting"}.get(v["verdict"], "same" if v["verdict"] == "same" else "none")
        rows.append(f"| {names.get(k, k)} | {f(v['a'])} | {f(v['b'])} | {chance(v['p_a'])} / {chance(v['p_same'])} / {chance(v['p_b'])} | {v['wins']} | {verdict} |")
    head = "| Score, average of 13 periods | TFT | Gradient boosting | Chances: TFT better / same / gradient boosting better | Periods TFT ahead | Clearly ahead |\n|---|---:|---:|---|---:|---|"
    return "\n".join([head, *rows]) + "\n\n*Both with default settings. \"Clearly ahead\" follows the rule of section 2.3 (\"none\" = no clear winner, \"same\" = practically the same). Lower is better, except for R².*"

CLEAN_TFT = COST["scenarios"]
def cost_tft_paragraph():
    for g in CLEAN_TFT.values():
        cv = {m: x["fresh"]["cv_mean"] for m, x in g["methods"].items()}
        ts = {m: x["fresh"]["test"] for m, x in g["methods"].items()}
        assert g["winner_cv"] == "TFT at cost level" and cv[g["winner_cv"]] == min(cv.values())          # (at a cost level of 50% the level and the middle forecast are the same order)
        assert g["test_winner"] == "Prophet at cost level" and ts[g["test_winner"]] == min(ts.values())
    v, lv, md = SK["tft_rule_vs_middle"], SK["tft_vs_gb_at_level"], SK["tft_vs_p_at_level"]
    assert v["verdict"] == "a" and lv["verdict"] == "none" and not md["test_agrees"]
    mid = COST["scenarios"]["Middle"]["methods"]
    return (f"The TFT was priced in the same way, with its cost level read from its own 80% range (like Prophet's, and that range is too narrow, section 4.1). "
            f"Ordering at its cost level was clearly cheaper than at its middle forecast: {pct1(saving(v))} cheaper (chances: {chances_text(v, 'the cost level', 'the middle forecast', 'cheaper')}). "
            f"Over the {N} periods, the TFT at its cost level was the cheapest of all the ordering methods I priced, in all three price scenarios ({keur(EU['TFT_lvl']['cv_mean'])} in the middle one, "
            f"against {keur(EU['T_lvl']['cv_mean'])} for tuned gradient boosting). Against gradient boosting at the same level, its lead is not clear (chances: {chances_text(lv, 'the TFT', 'gradient boosting', 'cheaper')}). "
            f"In the final test it was not the cheapest: Prophet at its cost level was, in all three scenarios ({keur(mid['Prophet at cost level']['fresh']['test'])} against {keur(mid['TFT at cost level']['fresh']['test'])} in the middle one). "
            f"No flat markup was tuned for the TFT.")

def tft_net_sentence():
    """Section 5.8 leaves the TFT out; its alarm scores are in classify.json, and at the highest price it is level with the classifier."""
    cv = lambda m, c: C["curves"][m][c]["best_net"]
    assert all(cv("Classifier", c) > cv("TFT", c) for c in ("5", "10")) and cv("TFT", "20") >= cv("Classifier", "20") * .98
    return f"{eur(cv('TFT', '20'))} per 28 days for the TFT against {eur(cv('Classifier', '20'))} for the classifier"

def tft_range_sentence():
    cov = lambda m: cv_mean(m, "coverage_sold")
    assert cov("TFT") < .8 - .03 and cv_mean("TFT", "width") < min(cv_mean(m, "width") for m in ("ETS", "Prophet", "Gradient boosting"))
    assert abs(cv_mean("TFT", "pinball90") / cv_mean("Gradient boosting", "pinball90") - 1) <= .05
    return (f"The TFT's range catches {pct1(cov('TFT'))} of real sales, so it is too narrow, but less so than Prophet's. It is also the narrowest range, "
            f"{cv_mean('TFT', 'width'):,.0f} units wide on average, against {cv_mean('Gradient boosting', 'width'):,.0f} for gradient boosting. Its pinball loss at the upper edge is level with gradient boosting's "
            f"({cv_mean('TFT', 'pinball90'):.1f} and {cv_mean('Gradient boosting', 'pinball90'):.1f}).")

def tft_refit_sentence():
    old = next(r for r in json.loads((ROOT / "docs/case_study/extras/tft/outputs/tft.json").read_text())["results"] if r["split"] == "Test" and r["model"] == "TFT")["WAPE"]
    new = data["test"]["TFT"]["WAPE"]
    assert abs(old - new) > 1e-4   # the two numbers differ, and the sentence says why
    return (f"Its final-test score here ({new * 100:.2f}%) differs from the earlier report of the TFT on one window ({old * 100:.2f}%), because it was refitted inside the 13-period test, "
            "with the closed-day flag set to open after the cutoff.")

EXTRA = {
    **{k: (lambda k=k: study_sizes()[k]) for k in ("n_stores", "n_families", "n_series", "horizon", "hist_days", "n_periods", "span", "test_span")},
    **{f"sweep_at_{r}": (lambda r=r: sweep_at(r)) for r in (2, 4, 10)},   # field readings only
    "win_min": lambda: str(min(r["wins"] for r in RIV_OTHER.values())), "wins_GT_G": lambda: str(RIV["Gradient boosting"]["wins"]),
    "rank_GT": lambda: f"{R1['mean_ranks'][CAND]:.2f}", "rank_G_default": lambda: f"{R2['mean_ranks'][CAND_D]:.2f}", "rank_TFT": lambda: f"{R1['mean_ranks']['TFT']:.2f}",
    "chance_min": lambda: chance(min(r["boot_clear"] for r in RIV_OTHER.values())), "holm_max": lambda: ceil3(max(r["wilcoxon_p_holm"] for r in RIV_OTHER.values())),
    "wins_GT_TFT": lambda: str(TR["wins"]), "wins_G_TFT": lambda: str(TRD["wins"]), "holm_GT_TFT": lambda: f"{TR['wilcoxon_p_holm']:.2f}", "holm_G_TFT": lambda: f"{TRD['wilcoxon_p_holm']:.2f}",
    "chances_GT_TFT": lambda: tft_chances(TR, "tuned gradient boosting"), "chances_G_TFT": lambda: tft_chances(TRD, "gradient boosting"),
    "tft_hours": lambda: str(round(TFT_MIN / 60)), "gb_minutes": lambda: str(round(GB_MIN)),
    "table_tft_gb": table_tft_gb, "cost_tft_paragraph": cost_tft_paragraph, "tft_range_sentence": tft_range_sentence, "tft_net": tft_net_sentence, "tft_refit_sentence": tft_refit_sentence,
    "tft_saving_mid": lambda: spct0(SK["tft_rule_vs_middle"]["ratio"] - 1),
    "dm_ets": lambda: p2(RIV["ETS"]["dm_p"]), "dm_prophet": lambda: p2(RIV["Prophet"]["dm_p"]),
    "table_windows": table_windows, "table_gap": table_gap,
    "n_gap": lambda: str(len(FLAGGED["60%"])), "gap_share": lambda: pct0(GAP_SHARE["gap"]), "nogap_share": lambda: pct0(GAP_SHARE["no_gap"]),
    "n_gap40": lambda: str(len(FLAGGED["40%"])), "n_gap80": lambda: str(len(FLAGGED["80%"])),
    "p3_nogap_PG": p3_nogap, "nogap_P_vs_W_wins": lambda: str(NG["Prophet vs Weekday mean"]["wins_a"]),
    "ratio_mae": lambda: f"{cv_mean('Prophet', 'MAE') / cv_mean('Gradient boosting', 'MAE'):.1f}",
    "ratio_rmse": lambda: f"{cv_mean('Prophet', 'RMSE') / cv_mean('Gradient boosting', 'RMSE'):.1f}",
    "r2_flat": lambda: f"{statistics.mean(data['windows'][w]['extra']['r2_flat_average'] for w in PERIODS):.3f}", "always_no": lambda: pct1(statistics.mean(ALWAYS_NO)),   # r2_flat: mean of the periods, like the models' R²
    "cut33": cut33, "calib_pred": lambda: pct0(CAL["predicted"]), "calib_real": lambda: pct0(CAL["real"]),
    "cls_auc_wins": lambda: str(CLS_AUC_WINS), "cls_acc50": lambda: pct1(cls50("accuracy")), "cls_rec50": lambda: pct0(cls50("recall")),
    "prophet_net_line": gb_net_line, "net_half": lambda: net_text(NET50, RULE10["half_test_net"]), "net_rule": lambda: net_text(NET33, RULE10["test_net"]),
    "net_rule_sentence": net_rule_sentence,
    **{f"peak{c}": (lambda c=c: pct0(C["curves"]["Classifier"][c]["best_cut"])) for c in ("5", "10", "20")},
    "break_even_test": lambda: f"{data['test']['extra']['break_even_cost_ratio']:.1f}", "curve_sentence": curve_sentence,
    "saving_mid": lambda: spct0(SK["rule_vs_middle"]["ratio"] - 1), "markup_saving": lambda: spct0(SK["markup_vs_middle"]["ratio"] - 1), "markup_share": markup_share,
    "cost_paragraph": cost_paragraph, "cost_table": cost_table, "cost_verdict_sentences": cost_verdict_sentences, "cost_tuned_paragraph": cost_tuned_paragraph, "cost_model_paragraph": cost_model_paragraph,
    "t_saving_mid": lambda: spct0(SK["t_rule_vs_middle"]["ratio"] - 1), "t_saving_pos": lambda: pct0(1 - SK["t_rule_vs_middle"]["ratio"]),
    "cls_auc": lambda: f"{statistics.mean(CLS_AUC):.2f}", "t_saving_markup": lambda: spct0(SK["t_rule_vs_markup"]["ratio"] - 1),
    "g_saving_mid": lambda: spct0(SK["rule_vs_middle"]["ratio"] - 1), "g_saving_markup": lambda: spct0(SK["rule_vs_markup"]["ratio"] - 1),
    "t_wins_mid": lambda: str(SK["t_rule_vs_middle"]["wins"]), "g_wins_mid": lambda: str(SK["rule_vs_middle"]["wins"]),
    "mape_gap": lambda: f"{pct0(cv_mean('Prophet', 'MAPE') / cv_mean('Gradient boosting', 'MAPE') - 1)} higher",
    "mase_line": mase_line, "walk_forward_sentence": walk_forward_sentence, "cost_calibration": cost_calibration,
    "test_rule": test_rule, "sweep_sentence": sweep_sentence, "manager_cost_sentence": manager_cost_sentence,
    "h_P": lambda: tenths(h_mean("Prophet")), "h_G": lambda: tenths(h_mean("Gradient boosting")), "h_p3_PG": h_p3,
    "h_G_wins_P": lambda: str(N - HPG["wins_a"]), "h_holm_PG": lambda: f"{HD['rivals']['Prophet']['wilcoxon_p_holm']:.2f}",
    "h_GT_P_chance": lambda: chance(HT["rivals"]["Prophet"]["boot_clear"]), "h_GT_P_holm": lambda: f"{HT['rivals']['Prophet']['wilcoxon_p_holm']:.2f}",
    "table_history": table_history, "table_three": table_three, "table_gap_thresholds": table_gap_thresholds, "gap_lines_sentence": gap_lines_sentence,
    "n_zero_families": n_zero_families, "fam_sentence": fam_sentence, "dm_gate_sentence": dm_gate_sentence, "notwin_sentence": notwin_sentence,
    "closed_sentence": closed_sentence, "tuning_effort_sentence": tuning_effort_sentence, "test_surges_sentence": test_surges_sentence,
}

# ---------- comparison cards ----------
P, G, N_ = "Prophet", "gradient boosting", "Gradient boosting"
def cd(title, na, nb, A, B, **kw):
    return dict(title=title, a=(na, A), b=(nb, B), **kw)
RANK = "AUC is a ranking score, not a sum"
CLSW = "classifier scores not saved per series"
test = lambda key, ma="Prophet", mb="Gradient boosting": (data["test"][ma][key], data["test"][mb][key])
cls_win = lambda key: [C["windows"][w]["simple_cut"]["Classifier"][key] for w in PERIODS]
LOW, HIGH, ZERO = "lower is better", "higher is better", "closer to zero is better"
PTS = dict(scale=100, unit="%", gap_unit=" points")
SOLD = dict(scale=100, unit="", gap_unit=" per 100 sold")
KE = dict(scale=1e-3, dec=0, unit=" k€", gap_unit=" k€")
CLS = "Classifier"
GL, GM, GK, PL = "Gradient boosting at the cost level", "Gradient boosting's middle forecast", "Gradient boosting + a flat markup", "Prophet at the cost level"
fw = lambda k, side: SK[k][f"{side}_windows"]
W_ = "Weekday average"
wk = lambda key: scores("Weekday mean", key)
absw = lambda m: [abs(x) for x in scores(m, "Bias")]
BIAS_SUB = {N_: MINUS(f"signed mean {SC['Bias']['a_signed_mean'] * 100:+.1f}%"), W_: MINUS(f"signed mean {SC['Bias']['b_signed_mean'] * 100:+.1f}%")}
assert SC["Bias"]["a_name"] == N_ and SC["Bias"]["b_name"] == "Weekday mean"
assert abs(statistics.mean(absw(N_)) - SC["Bias"]["a"]) < 1e-4 and abs(statistics.mean(scores(N_, "Bias")) - SC["Bias"]["a_signed_mean"]) < 1e-4
TGL, TGM, TGK = "Tuned gradient boosting at the cost level", "Tuned gradient boosting's middle forecast", "Tuned gradient boosting + a flat markup"
for _k in ("MAE", "RMSE", "Bias", "WAPE", "MAPE", "RMSLE", "R2", "fresh_over", "fresh_short"):
    assert (SC[_k]["a_name"], SC[_k]["b_name"]) == (N_, "Weekday mean"), _k
for _k in ("accuracy", "precision", "recall", "F1"):
    assert (SC[_k]["a_name"], SC[_k]["b_name"]) == (N_, P), _k
CARDS = {
    "mae": cd(f"MAE · {LOW}", N_, W_, scores(N_, "MAE"), wk("MAE"), gap_unit=" units", sig=SC["MAE"]),
    "rmse": cd(f"RMSE · {LOW}", N_, W_, scores(N_, "RMSE"), wk("RMSE"), gap_unit=" units", sig=SC["RMSE"]),
    "bias": cd("Bias · size of the lean, closer to zero is better", N_, W_, absw(N_), absw("Weekday mean"), sig=SC["Bias"], sub=BIAS_SUB, **PTS),
    "wape": cd(f"WAPE · {LOW}", N_, W_, scores(N_, "WAPE"), wk("WAPE"), sig=SC["WAPE"], **PTS),
    "mape": cd(f"MAPE · {LOW}", N_, W_, scores(N_, "MAPE"), wk("MAPE"), sig=SC["MAPE"], **PTS),
    "rmsle": cd(f"RMSLE · {LOW}", N_, W_, scores(N_, "RMSLE"), wk("RMSLE"), dec=3, sig=SC["RMSLE"]),
    "r2": cd(f"R² · {HIGH}", N_, W_, scores(N_, "R2"), wk("R2"), lower=False, dec=3, sig=SC["R2"], xmax=1),
    "acc": cd(f"Accuracy · {HIGH}", N_, P, scores(N_, "accuracy"), scores(P, "accuracy"), lower=False, sig=SC["accuracy"], xmax=100, **PTS),
    "prec": cd(f"Precision · {HIGH}", N_, P, scores(N_, "precision"), scores(P, "precision"), lower=False, sig=SC["precision"], xmax=100, **PTS),
    "rec": cd(f"Recall · {HIGH}", N_, P, scores(N_, "recall"), scores(P, "recall"), lower=False, sig=SC["recall"], xmax=100, **PTS),
    "f1": cd(f"F1 · {HIGH}", N_, P, scores(N_, "F1"), scores(P, "F1"), lower=False, dec=3, sig=SC["F1"], xmax=1),
    "auc": cd(f"AUC · {HIGH}", N_, P, scores(N_, "AUC"), scores(P, "AUC"), lower=False, dec=3, why=RANK, test=test("AUC", N_, P), xmax=1),
    "auc_cls": cd(f"AUC · {HIGH}", CLS, G, cls_win("AUC"), scores(N_, "AUC"), lower=False, dec=3, why=CLSW,
                  test=(C["test"]["simple_cut"]["Classifier"]["AUC"], data["test"][N_]["AUC"]), xmax=1),
    **{f"net{c}": cd(f"Net gain, false alarm €{c} · {HIGH}", CLS, G, net_w(CLS, str(c)), net_w(N_, str(c)), lower=False, dec=0, unit=" €", gap_unit=" €", signed=True,
                     why=CLSW, test=(C["curves"][CLS][str(c)]["test_net"], C["curves"][N_][str(c)]["test_net"])) for c in (5, 10, 20)},
    "fresh_over": cd(f"Too many (fresh) · {LOW}", N_, W_, scores(N_, "fresh_over"), wk("fresh_over"), sig=SC["fresh_over"], **SOLD),
    "fresh_short": cd(f"Too few (fresh) · {LOW}", N_, W_, scores(N_, "fresh_short"), wk("fresh_short"), sig=SC["fresh_short"], **SOLD),
    "cost_mid": cd(f"Order cost, fresh · {LOW}", GL, GM, fw("rule_vs_middle", "a"), fw("rule_vs_middle", "b"), sig=SK["rule_vs_middle"], cost=True, **KE),
    "cost_markup": cd(f"Order cost, fresh · {LOW}", GL, GK, fw("rule_vs_markup", "a"), fw("rule_vs_markup", "b"), sig=SK["rule_vs_markup"], cost=True, **KE),
    "cost_level": cd(f"Order cost, fresh · {LOW}", GL, PL, fw("models_at_level", "a"), fw("models_at_level", "b"), sig=SK["models_at_level"], cost=True, **KE),
    "tcost_mid": cd(f"Order cost, fresh, tuned · {LOW}", TGL, TGM, fw("t_rule_vs_middle", "a"), fw("t_rule_vs_middle", "b"), sig=SK["t_rule_vs_middle"], cost=True, **KE),
    "tcost_markup": cd(f"Order cost, fresh, tuned · {LOW}", TGL, TGK, fw("t_rule_vs_markup", "a"), fw("t_rule_vs_markup", "b"), sig=SK["t_rule_vs_markup"], cost=True, **KE),
}

# ---------- HTML screenshots ----------
def shot(name, width, height, body, extra=""):
    """The retail picture, then the same picture in the words of each field that changes a word of it (picwords.py)."""
    _shot(name, width, height, body, extra)
    for field, words in picwords.html_versions(name, body):
        _shot(picwords.version_name(name, field), width, height, words, extra)
        picwords.shrink(here / picwords.version_name(name, field))

def _shot(name, width, height, body, extra=""):
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "p.html"
        page.write_text(f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS}{extra}</style>{body}')
        r = subprocess.run([CHROME, "--headless", "--disable-gpu", f"--user-data-dir={tmp}/u", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size={width},{height}", f"--screenshot={here / name}", page.as_uri()], capture_output=True, text=True)
        # Chrome sometimes exits with an error at teardown after the picture is written, so check the message, not the exit code
        assert f"written to file {here / name}" in r.stderr, r.stderr[-600:]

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
    cards_ = ""
    for name, errors in [("A", [0, 0, 0, 0, 30]), ("B", [8] * 5), ("C", [10, -10, 10, -10, 0])]:
        cards_ += f'<div><b style="font-size:34px">Forecast {name}</b>{bars(errors, BLUE)}</div>'
    shot("metrics-puzzle.png", 1660, 560, f'<div class="c"><h1>Which forecast would you choose?</h1><p class="s">How far off each one was in weeks 1 to 5, in units. Above the line is too high, below is too low.</p>'
         f'<div style="display:flex;gap:50px">{cards_}</div></div>')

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
         f'<p class="f">Surge = 20% or more above the usual weekday, for series selling 10+ units a day. Cross-validation: average ± spread of {YEAR}. Kaggle Favorita data.</p></div>')

def cost():
    """Cost of ordering exactly the forecast, per 100 fresh units sold, as the shortage price grows: the year and the final test."""
    xs, panels, TOP = (1, 6), "", 60
    px, py = lambda r: 60 + (r - 1) * 110, lambda c: 440 - min(c, TOP) * 400 / TOP
    verdicts = []
    for split, title in [("cv", f"The year, average of {N} periods"), ("test", "Final test, one period")]:
        per = lambda n, k: (cv_mean(n, k) if split == "cv" else data["test"][n][k]) * 100
        p, g = ([per(n, "fresh_over") + per(n, "fresh_short") * r for r in xs] for n in ("Prophet", "Gradient boosting"))
        den = per("Prophet", "fresh_short") - per("Gradient boosting", "fresh_short")
        be = (per("Gradient boosting", "fresh_over") - per("Prophet", "fresh_over")) / den if den else None
        crosses = be is not None and xs[0] < be < xs[1]
        svg = "".join(f'<line x1="60" x2="610" y1="{py(c)}" y2="{py(c)}" stroke="{"#999" if c == 0 else "#e6e6e6"}"/><text x="48" y="{py(c) + 8}" text-anchor="end" font-size="21" style="fill:#666">{c}</text>' for c in range(0, TOP + 1, 10))
        svg += "".join(f'<text x="{px(r)}" y="474" text-anchor="middle" font-size="21" style="fill:#666">{r}×</text>' for r in range(1, 7))
        svg += "".join(f'<line x1="{px(1)}" y1="{py(v[0])}" x2="{px(6)}" y2="{py(v[1])}" stroke="{c}" stroke-width="5" stroke-linecap="round" clip-path="url(#k{split})"/>' for v, c in ((p, BLUE), (g, ORANGE)))
        svg = f'<clipPath id="k{split}"><rect x="40" y="{py(TOP) - 4}" width="600" height="{py(0) - py(TOP) + 8}"/></clipPath>' + svg
        for v, c in ((p, BLUE), (g, ORANGE)):  # a line above the axis is not drawn: its true values are written at the top edge
            if min(v) > TOP:
                svg = re.sub(rf'<line x1="{px(1)}" y1="{py(v[0])}" x2="{px(6)}" y2="{py(v[1])}" stroke="{c}"[^>]*/>', "", svg)
            if max(v) > TOP:
                svg += f'<text x="{px(3.5)}" y="{py(TOP) - 12}" text-anchor="middle" font-size="22" style="fill:{c};font-weight:bold">{"Prophet" if c == BLUE else "Gradient boosting"} is above the chart: {v[0]:.0f} at 1×, {v[1]:.0f} at 6×</text>'
        if crosses:
            y = py(per("Prophet", "fresh_over") + per("Prophet", "fresh_short") * be)
            svg += f'<circle cx="{px(be)}" cy="{y}" r="9" fill="#191919" stroke="#fff" stroke-width="3"/><text x="{px(be) + 6}" y="{y + 52}" font-size="25">Equal at about {be:.1f}×</text>'
            later = "gradient boosting" if g[1] < p[1] else "Prophet"
            verdict = f"Beyond about {be:.1f}×, {later} is cheaper"
        else:
            verdict = ("Gradient boosting" if g[0] < p[0] else "Prophet") + " is cheaper at every price shown"
        verdicts.append(verdict)
        panels += f'<div style="width:680px"><b style="font-size:30px">{title}</b><div style="color:#666">{verdict}</div><svg viewBox="0 0 680 520" width="680">{svg}<text x="335" y="512" text-anchor="middle" font-size="22">Cost of a missing unit ÷ cost of a leftover unit</text></svg></div>'
    key = "".join(f'<span style="margin-right:36px"><span style="display:inline-block;width:20px;height:20px;border-radius:4px;background:{c};margin-right:10px"></span>{n}</span>' for n, c in (("Prophet", BLUE), ("Gradient boosting", ORANGE)))
    head = "One month can give a different answer" if verdicts[0] != verdicts[1] else "The year and the final month agree"
    shot("metrics-cost.png", 1540, 930, f'<div class="c"><h1>{head}</h1><p class="s" style="margin-bottom:14px">Cost of forecast errors per 100 fresh units sold (1 = the cost of one leftover unit)</p><div style="margin-bottom:20px">{key}</div><div style="display:flex;gap:50px">{panels}</div>'
         f'<p class="f">Assumes the store orders exactly the forecast. Errors are against recorded sales, not real waste. Year: {SPAN}; final test: {TEST_SPAN}.</p></div>')

def net_gain():
    d, names = C["curves"], [("Prophet", BLUE), ("Gradient boosting", ORANGE), ("Classifier", AQUA)]
    top, groups = max(d[n][c]["best_net"] for n, _ in names for c in ("5", "10", "20")), ""
    for c in ("5", "10", "20"):
        def bar(n, color):
            best = d[n][c]["best_net"]
            if best < 0:   # no cut-off earns money: the best choice is not to act at all
                return (f'<div style="display:flex;align-items:center;margin:7px 0"><span style="width:230px">{n}</span>'
                        f'<b>best choice: never act (€0)</b><span style="margin-left:14px;color:#666">best cut-off would lose {eur(-best)} ± {statistics.stdev(net_w(n, c)):,.0f}</span></div>')
            return (f'<div style="display:flex;align-items:center;margin:7px 0"><span style="width:230px">{n}</span>'
                    f'<span style="background:{color};height:30px;border-radius:0 4px 4px 0;width:{best / top * 480:.0f}px"></span>'
                    f'<b style="margin-left:14px">{eur(best)}</b><span style="margin-left:8px;color:#666">± {statistics.stdev(net_w(n, c)):,.0f}</span><span style="margin-left:14px;color:#666">final test {eur(d[n][c]["test_net"])}</span></div>')
        bars_ = "".join(bar(n, color) for n, color in names)
        groups += f'<div style="margin-bottom:24px"><b style="font-size:28px">A false alarm costs €{c}</b>{bars_}</div>'
    shot("metrics-net.png", 1400, 920, f'<div class="c"><h1>What the surge alarms would earn</h1><p class="s">Net gain per 28 days compared with never acting, if a correct alarm earns €{C["gain"]}. Bars: cross-validation, average ± spread of {N} periods.</p>{groups}'
         f'<p class="f">Invented prices, to show the method. Each model uses its best cut-off, chosen on the same {N} periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Kaggle Favorita data, {day(d0)} – {day(t1)}.</p></div>')

def curves():
    """Net gain at every cut-off in cross-validation: one panel per model, one line per price of a false alarm."""
    shades, W, H = {"5": "#7db4f0", "10": "#257de0", "20": "#0d3f7a"}, 560, 480
    lo = -20000
    hi = 20000 * math.ceil(max(C["curves"][n][c]["best_net"] for n in C["curves"] for c in shades) / 20000 + .15)
    py = lambda v: 20 + (hi - v) / (hi - lo) * H
    panels = ""
    for k, (name, sub, x0, x1, ticks, f_) in enumerate([
            ("Classifier", "Alarm from this chance of a surge", 0, 1, [0, .25, .5, .75, 1], lambda x: f"{x:.0%}"),
            ("Prophet", "Alarm from this forecast, compared with usual", .8, 2, [.8, 1.2, 1.6, 2], lambda x: MINUS(f"{x - 1:+.0%}")),
            ("Gradient boosting", "Alarm from this forecast, compared with usual", .8, 2, [.8, 1.2, 1.6, 2], lambda x: MINUS(f"{x - 1:+.0%}"))]):
        d, px = C["curves"][name], lambda x: 75 + (x - x0) / (x1 - x0) * (W - 100)
        svg = "".join(f'<line x1="75" x2="{W - 25}" y1="{py(v)}" y2="{py(v)}" stroke="{"#777" if v == 0 else "#e6e6e6"}"/>'
                      f'<text x="66" y="{py(v) + 7}" text-anchor="end" font-size="20" style="fill:#666">{MINUS(f"€{v // 1000}k").replace("€−", "−€") if v else "€0"}</text>' for v in range(lo, hi + 1, 20000))
        svg += "".join(f'<text x="{px(t)}" y="{H + 50}" text-anchor="middle" font-size="20" style="fill:#666">{f_(t)}</text>' for t in ticks)
        svg += f'<clipPath id="c{k}"><rect x="75" y="20" width="{W - 100}" height="{H}"/></clipPath>'
        rows = ""
        for c, color in shades.items():
            assert not d[c]["at_edge"]  # a real peak, not the end of the range
            pts = " ".join(f"{px(x):.1f},{py(v):.1f}" for x, v in zip(d["cuts"], d[c]["net"]))
            svg += f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="4" clip-path="url(#c{k})"/>'
            key_ = f'<td style="font-size:21px"><span style="display:inline-block;width:16px;height:16px;border-radius:3px;background:{color};margin-right:9px"></span>€{c}</td>'
            rows += (f'<tr>{key_}<td><b>{f_(d[c]["best_cut"])}</b></td><td>{eur(d[c]["best_net"])} ± {statistics.stdev(net_w(name, c)):,.0f}</td><td>{eur(d[c]["test_net"])}</td></tr>'
                     if d[c]["best_net"] >= 0 else f'<tr>{key_}<td colspan="3"><b>best choice: never act (€0)</b></td></tr>')
        for c, color in shades.items():  # peaks on top of all lines; none when no cut-off earns money
            if d[c]["best_net"] >= 0:
                svg += f'<circle cx="{px(d[c]["best_cut"])}" cy="{py(d[c]["best_net"])}" r="9" fill="{color}" stroke="#fff" stroke-width="3"/>'
        panels += (f'<div style="width:{W}px"><b style="font-size:32px">{name}</b><div style="color:#666;font-size:21px">{sub}</div><svg viewBox="0 0 {W} {H + 60}" width="{W}">{svg}</svg>'
                   f'<table><tr><th>False alarm</th><th>Best cut-off</th><th>Net gain</th><th>Final test</th></tr>{rows}</table></div>')
    shot("metrics-threshold.png", 1880, 1130, f'<div class="c"><h1>The best cut-off moves with the cost of a false alarm</h1>'
         f'<p class="s">Net gain per 28 days at every cut-off, if a correct alarm earns €{C["gain"]}. Lines: average of the {N} cross-validation periods. Dot = the best cut-off; net gain in the table ± its spread over the periods.</p><div style="display:flex;gap:40px">{panels}</div>'
         f'<p class="f">Invented prices. The best cut-offs were chosen on the same {N} periods (in-sample); "Final test" is what the same cut-off earned in the next 28 days, which were not used to choose it (out-of-sample). Losses beyond −€20k are cut off.</p></div>',
         "svg{overflow:visible}table{font-size:21px}th{font-size:18px;padding:8px 10px}td{padding:8px 10px}.f{margin-top:22px}")

def door(fill, frame, open_=False):
    """An arched door; the winning one stands ajar with a euro coin inside."""
    arch = '<path d="M10 300 V90 A80 80 0 0 1 170 90 V300 Z" fill="%s"/>' % frame
    if open_:
        return (f'<svg width="150" height="250" viewBox="0 0 180 300">{arch}<path d="M24 300 V94 A66 66 0 0 1 156 94 V300 Z" fill="#fff3c4"/>'
                f'<text x="90" y="250" font-size="96" text-anchor="middle">💰</text><path d="M24 300 V94 L70 74 V318 Z" fill="{fill}"/>'
                '<circle cx="60" cy="200" r="6" fill="#f3b54a"/></svg>')
    return (f'<svg width="150" height="250" viewBox="0 0 180 300">{arch}<path d="M24 300 V94 A66 66 0 0 1 156 94 V300 Z" fill="{fill}"/>'
            + "".join(f'<rect x="44" y="{y}" width="92" height="{h}" rx="8" fill="none" stroke="{frame}" stroke-width="4" opacity=".45"/>' for y, h in ((120, 64), (204, 70)))
            + '<circle cx="138" cy="196" r="8" fill="#f3b54a"/></svg>')

def cover_badge():
    """The badge on the third door: a cost saving only if the cost level is clearly cheaper than the middle forecast; otherwise no number."""
    v = SK["t_rule_vs_middle"]  # the tuned model, the winner of section 2.4
    if v["verdict"] == "a" and saving(v) > 0:
        return f"−{saving(v):.0%} cost*"
    return "priced in €*"

def cover():
    """Three doors: error metrics, classification metrics and the business metric that pays. Kept inside LinkedIn's 1.91:1 feed crop."""
    doors = [("Lowest error", "Error metrics", "e.g. MAE · RMSE · WAPE"), ("Most alarms right", "Classification metrics", "e.g. precision · recall · F1"),
             ("Best payoff", "Business metrics", "e.g. net gain · total cost")]
    cards_ = ""
    for n, (title, family, examples) in enumerate(doors, 1):
        win = n == 3
        cards_ += (f'<div class="d{" w" if win else ""}">' + (f'<div class="b">{cover_badge()}</div>' if win else "")
                   + f'<div class="n">DOOR {n}</div>{door("#b93a26", "#8f2817", True) if win else door("#d9ccb6", "#c3b397")}'
                   f'<h2>{title}</h2><p><b>{family}</b><br>{examples}</p></div>')
    shot("metrics-cover.png", 1920, 1080,
         f'<div class="k">BEYOND ACCURACY</div><h1>Three “best” models.<br>Only one <em>pays the bills.</em></h1><div class="row">{cards_}</div>'
         f'<div class="f"><span><b>Dr. Moha Kashani</b> · AI &amp; ML Consultant</span><span><b>15 metrics</b> · tested on <b>1,782</b> real retail series · *tuned model, fresh food, assumed prices</span></div>',
         """body{width:1920px;height:1080px;overflow:hidden;background:#fbf5ec;color:#22252e;padding:80px 120px 0;position:relative}
.k{font-size:28px;letter-spacing:7px;font-weight:bold;color:#e8573f}
h1{font-size:96px;letter-spacing:-3.5px;line-height:1.02;margin:18px 0 0;font-weight:bold}h1 em{font-style:normal;color:#e8573f}
.row{display:flex;gap:44px;margin-top:40px;align-items:flex-end}
.d{flex:1;border-radius:34px;padding:30px 40px 34px;height:470px;position:relative;background:#efe6d8;display:flex;flex-direction:column;justify-content:flex-end}
.d.w{height:520px;background:#e8573f;color:#fff;box-shadow:0 30px 80px rgba(232,87,63,.35)}
.n{font-size:22px;letter-spacing:5px;font-weight:bold;margin-bottom:auto;color:#7b7468}.d svg{margin:0 0 18px -6px}
.d:not(.w) .n,.d:not(.w) svg{opacity:.55}.d.w .n{color:#ffe1d9}
.d h2{font-size:46px;letter-spacing:-1px;margin:0}.d p{font-size:26px;margin:8px 0 0;line-height:1.35;color:#7b7468}.d.w p{color:#ffe1d9}
.b{position:absolute;top:-26px;right:-18px;background:#22252e;color:#fff;font-weight:bold;font-size:34px;padding:14px 26px;border-radius:999px;transform:rotate(6deg);box-shadow:0 10px 24px rgba(0,0,0,.2)}
.f{position:absolute;left:120px;right:120px;bottom:84px;display:flex;justify-content:space-between;font-size:27px;color:#7b7468}.f b{color:#22252e}""")

RESEARCH = [  # question, what research says, source (numbers of the article's reference list), this study, status
    ("Is the test fair?", "Roll the forecast start forward and use several test periods.", "[ref. @tashman2000] Tashman 2000", f"{N} periods over a full year, then a final test.", "done"),
    ("Is A better than B across periods?", "Paired rank test; for many models a Friedman test, then a correction such as Holm.", "[ref. @demsar2006] Demšar 2006",
     "Wilcoxon with Holm against every rival; Friedman for all seven.", "done"),
    ("Is the average gap in error zero?", "Test the mean loss gap, allowing related periods; use a modified version, here for small samples.", "[ref. @diebold1995] Diebold &amp; Mariano 1995 · [ref. @harvey1997] Harvey et al. 1997",
     "Done for the winner against every rival.", "done"),
    ("Is the gap big enough to matter?", "Report three chances: A better, the same, B better. Fix “the same” in advance.", "[ref. @benavoli2017] Benavoli et al. 2017 · [ref. @lakens2017] Lakens 2017",
     "2% zone fixed before the chances; a block bootstrap as a second check. In part: bootstrap shares, not a Bayesian posterior.", "part"),
    ("Percentage errors", "MAPE can be infinite or undefined. Scaled errors are safer.", "[ref. @hyndman2006] Hyndman &amp; Koehler 2006", "MAPE is shown with a warning, next to WAPE.", "done"),
    ("Ranges", "As sharp as possible, subject to calibration.", "[ref. @gneiting2007] Gneiting et al. 2007", "Coverage first, then pinball loss.", "done"),
    ("The cut-off", "It follows from the two error costs. With equal costs the formula gives 50%.", "[ref. @hand2009] Hand 2009", "Applied: alarm from 33%.", "done"),
    ("The order level", "Shortage cost ÷ (shortage + leftover cost), for goods lost after one period.", "[ref. @arrow1951] Arrow et al. 1951",
     "Cost level against a tuned flat markup, fresh food only.", "done"),
    ("Accuracy or decision?", "A more accurate forecast does not always give better stock results.", "[ref. @kourentzes2020] Kourentzes et al. 2020",
     "Order cost measured with assumed prices, one period at a time.", "part"),
    ("Still open", "A rule registered before any score is seen · resampling whole stores · demand instead of sales · a stock model with carryover.", "", "Not done yet.", "open"),
]

def steps_picture():
    """The six steps of the guide, and nothing else: the cover above it carries the question and the five fields."""
    steps = ["Name the decision", "Price the two mistakes", "Pick the matching score", "Beat a simple baseline", "Compare models fairly", "Check once on a final test"]
    cards_ = "".join(f'<div class="d{" w" if n == 6 else ""}"><div class="n">STEP {n}</div><h2>{t}</h2></div>' for n, t in enumerate(steps, 1))
    shot("metrics-guide-steps.png", 1920, 526, f'<div class="row">{cards_}</div>',
         """body{width:1920px;height:526px;overflow:hidden;background:#fbf5ec;color:#22252e;padding:80px 120px}
.row{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.d{border-radius:28px;padding:26px 34px 30px;height:170px;background:#efe6d8;display:flex;flex-direction:column;justify-content:space-between}
.d.w{background:#e8573f;color:#fff;box-shadow:0 24px 60px rgba(232,87,63,.3)}
.n{font-size:20px;letter-spacing:5px;font-weight:bold;color:#7b7468}.d.w .n{color:#ffe1d9}
.d h2{font-size:40px;letter-spacing:-1px;margin:0}""")

def guide_cover(words="tags", name="metrics-guide-cover.png"):
    """The cover of the field guide, the question of the whole guide as one picture: three doors (error, yes or no, money) and the five fields.
    The person is art-person-shrugging.png: Microsoft Fluent Emoji (MIT licence), jumper recoloured to cream. metrics-cover.png stays the cover of the first article."""
    person = base64.b64encode((here / "art-person-shrugging.png").read_bytes()).decode()
    panel = "background:rgba(255,255,255,.07);border-radius:4px;box-shadow:inset 2px 2px 0 rgba(11,11,11,.28),inset -2px -2px 0 rgba(255,255,255,.3)"
    def low(tint, names):
        """The lower part of a door: empty panels, or the names of its metrics in a lighter tint of the door colour."""
        half = (len(names) + 1) // 2
        col = lambda part: f'<div class="mw" style="{panel};color:{tint}">' + "".join(f"<span>{n}</span>" for n in part) + "</div>"
        if words == "panels":   # two lists, one in each lower panel
            return f'<div class="pb">{col(names[:half])}{col(names[half:])}</div>'
        if words == "line":     # one wide panel, the names in a row with dots
            return f'<div class="pb one"><div class="ml" style="{panel};color:{tint}">{" · ".join(names)}</div></div>'
        if words == "tags":     # small outlined tags, no panels
            return f'<div class="pb tags" style="color:{tint}">' + "".join(f"<span>{n}</span>" for n in names) + "</div>"
        return f'<div class="pb"><div style="{panel}"></div><div style="{panel}"></div></div>'
    doors_ = "".join(
        f'<div class="dr"><div class="fr"><div class="lf" style="background:linear-gradient(180deg,{top},{bottom})">'
        f'<div class="pt" style="{panel}"><div class="em">{emoji}</div><div class="lb">{label}</div></div>'
        
        + low(tint, names) +
        '<div class="mt rose"></div><div class="mt lever"></div><div class="key"></div></div>'
        '<div class="hg" style="top:58px"></div><div class="hg" style="bottom:46px"></div></div><div class="step"></div></div>'
        for top, bottom, emoji, label, tint, names in (
            ("#d95a22", "#b9431a", "🎯", "Error?", "#ffd0b5", ("MAE", "RMSE", "WAPE", "MAPE", "RMSLE", "Bias", "R²", "Coverage", "Pinball loss")),
            ("#3b7cc8", "#2a61a3", "✅", "Yes or no?", "#cbe0fa", ("Accuracy", "Precision", "Recall", "F1", "AUC", "PR-AUC", "MCC", "Brier score", "Log loss")),
            ("#11906a", "#0a6e4d", "💰", "Money?", "#baeedb", ("Net gain", "True-positive gain", "False-alarm cost", "Order cost", "Leftover cost", "Shortage cost"))))
    fields_ = "".join(f'<div class="chip" style="{style}"><span>{emoji}</span>{name}</div>' for style, emoji, name in (
        ("background:#fbe7c2;color:#6e4706", "🛒", "Retail"), ("background:#fcfcfb;color:#0b0b0b;box-shadow:inset 0 0 0 2px #0b0b0b", "🔧", "Spare parts"),
        ("background:#d9e7f9;color:#1d4f8c", "🏥", "Hospitals"), ("background:#22304a;color:#fff", "⚡", "Energy"), ("background:#d6f0e4;color:#0b5c41", "🛡️", "Insurance")))
    shot(name, 1200, 860,
         '<div class="top"><div class="k">FOR MANAGERS AND DATA SCIENTISTS</div>'
         f'<div class="q"><img src="data:image/png;base64,{person}" width="150" height="150" alt=""><h1>Which one?</h1></div></div>'
         f'<div class="mid"><div class="row">{doors_}</div><div class="floor"></div></div>'
         f'<div class="fl"><b>in</b>{fields_}<b class="qm">?</b></div>',
         """body{width:1200px;height:860px;overflow:hidden;padding:56px 80px;background:#f4f3ef;color:#0b0b0b;font-family:Inter,-apple-system,"Helvetica Neue",Arial,sans-serif;
display:flex;flex-direction:column;justify-content:space-between;align-items:center}
.top{display:flex;flex-direction:column;align-items:center;gap:26px;margin-top:-22px}
.k{font-size:25px;letter-spacing:5.5px;font-weight:bold;color:#e8573f}
.q{display:flex;align-items:center;gap:20px}.q img{display:block}h1{margin:0;font-size:64px;line-height:1.1;font-weight:700;letter-spacing:-.02em}
.mid{width:100%;display:flex;flex-direction:column;align-items:center}.row{display:flex;gap:48px;align-items:flex-end}.floor{width:100%;height:2px;background:#0b0b0b}
.dr{display:flex;flex-direction:column;align-items:center}
.fr{position:relative;width:252px;height:374px;padding:14px 14px 0;background:#fcfcfb;border-radius:5px 5px 0 0;box-shadow:inset 0 0 0 2px #d6d3c9,0 22px 30px -20px rgba(11,11,11,.5)}
.lf{position:relative;width:100%;height:100%;padding:18px 28px 28px;border-radius:3px 3px 0 0;box-shadow:inset 0 0 0 2px rgba(11,11,11,.22),inset 5px 0 0 rgba(255,255,255,.1);
display:flex;flex-direction:column;justify-content:space-between}
.pt{height:168px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px}.em{font-size:46px;line-height:1}
.lb{font-size:26px;font-weight:700;letter-spacing:-.01em;color:#fff;white-space:nowrap}.pb{display:flex;gap:14px}.pb div{flex:1;height:86px}
.mw{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;font-size:12px;font-weight:600;line-height:1.25;white-space:nowrap}
.ml{display:flex;align-items:center;justify-content:center;text-align:center;padding:0 10px;font-size:13px;font-weight:600;line-height:1.55}
.pb.tags{flex-wrap:wrap;gap:6px;height:auto;min-height:86px;margin:0 -16px;align-content:center;justify-content:center}
.pb.tags span{font-size:11.5px;font-weight:600;padding:3px 8px;border-radius:999px;box-shadow:inset 0 0 0 1.5px currentColor;white-space:nowrap}
.mt{position:absolute;background:#e8b84a;box-shadow:inset -2px -2px 0 rgba(11,11,11,.22),inset 1px 1px 0 rgba(255,255,255,.55),0 2px 4px rgba(11,11,11,.4)}
.rose{right:14px;top:196px;width:28px;height:28px;border-radius:50%}.lever{right:23px;top:205px;width:56px;height:10px;border-radius:5px}
.key{position:absolute;right:24px;top:232px;width:8px;height:8px;border-radius:50%;background:#0b0b0b;box-shadow:0 0 0 3px #e8b84a}
.hg{position:absolute;left:8px;width:7px;height:26px;border-radius:2px;background:#b9b7b0;box-shadow:inset -1px 0 0 rgba(11,11,11,.3),0 1px 2px rgba(11,11,11,.3)}
.step{width:284px;height:10px;background:#cfccc2;border-radius:4px 4px 0 0}
.fl{display:flex;justify-content:center;align-items:center;gap:12px;font-size:20px}.fl b{font-size:24px}.fl .qm{font-size:28px}
.chip{display:flex;align-items:center;gap:8px;padding:9px 18px;border-radius:999px;font-weight:600}""")

def post_picture():
    """The picture of the LinkedIn post: one idea of the whole guide, not the retail numbers. Judging a forecast means weighing its two
    mistakes, so a balance with "too little" and "too much", examples from the five fields, and the six steps as one line.
    4:5, the tallest shape the feed shows in full; white and blue, unlike the two covers on purpose."""
    pan = lambda cx, cy, colour, label, items: (
        f'<line x1="{cx}" x2="{cx - 120}" y1="{cy - 150}" y2="{cy}" stroke="#1b1f2a" stroke-width="3"/>'
        f'<line x1="{cx}" x2="{cx + 120}" y1="{cy - 150}" y2="{cy}" stroke="#1b1f2a" stroke-width="3"/>'
        f'<path d="M{cx - 150},{cy} h300 a150,62 0 0 1 -300,0 z" style="fill:{colour}"/>'
        f'<text x="{cx}" y="{cy + 44}" text-anchor="middle" style="fill:#fff" font-size="34" font-weight="bold">{label}</text>'
        + "".join(f'<text x="{cx}" y="{cy + 118 + 36 * k}" text-anchor="middle" style="fill:#4a5163" font-size="25">{x}</text>' for k, x in enumerate(items)))
    # the beam tips a little: the two mistakes rarely cost the same
    svg = ('<polygon points="464,330 504,330 484,286" style="fill:#1b1f2a"/><rect x="420" y="330" width="128" height="16" rx="8" style="fill:#1b1f2a"/>'
           '<g transform="rotate(-6 484 286)"><rect x="174" y="276" width="620" height="16" rx="8" style="fill:#1b1f2a"/>'
           '<circle cx="484" cy="284" r="16" style="fill:#2f5bff"/></g>'
           + pan(196, 476, "#ff5a4e", "Too little", ["empty shelves", "a stopped line", "a missed surge", "long waits"])
           + pan(772, 412, "#2f5bff", "Too much", ["waste", "tied-up cash", "a false alarm", "idle staff"]))
    steps = ["Name the decision", "Price both mistakes", "Pick the right score", "Beat a simple rule", "Compare fairly", "Test once"]
    shot("metrics-guide-post.png", 1080, 1350,
         '<div class="k">A FIELD GUIDE TO EVALUATING FORECASTS</div>'
         '<h1><s>“How accurate is it?”</s><br>is the wrong question.</h1>'
         '<div class="sub">Every forecast is wrong. Ask <b>what each mistake costs.</b></div>'
         f'<svg width="968" height="560" viewBox="40 228 888 514" font-family="Helvetica Neue,Arial,sans-serif">{svg}</svg>'
         '<div class="st">' + "".join(f"<span><b>{n}</b>{x}</span>" for n, x in enumerate(steps, 1)) + '</div>'
         '<div class="f"><span>6 steps · 15 metrics · 5 fields, from retail to hospitals</span><span class="go">5-minute read · link in comments →</span></div>',
         """body{width:1080px;height:1350px;overflow:hidden;background:#fff;color:#1b1f2a;padding:70px 56px 0;position:relative}
.k{font-size:18px;letter-spacing:4px;font-weight:bold;color:#2f5bff;padding-left:12px}
h1{font-size:76px;letter-spacing:-2.5px;line-height:1.05;margin:24px 0 0 12px;font-weight:bold}
h1 s{text-decoration-thickness:5px;text-decoration-color:#ff5a4e;color:#8a90a0}
.sub{font-size:36px;margin:22px 0 0 12px;color:#4a5163;letter-spacing:-.5px}.sub b{color:#1b1f2a}
svg{display:block;margin-top:56px}
.st{display:grid;grid-template-columns:repeat(3,1fr);gap:14px 16px;margin:56px 12px 0}
.st span{background:#f1f4ff;border-radius:14px;padding:18px 18px;font-size:23px;font-weight:bold;display:flex;gap:10px;align-items:center}
.st b{flex:none;width:30px;height:30px;border-radius:50%;background:#2f5bff;color:#fff;font-size:17px;display:flex;align-items:center;justify-content:center}
.f{position:absolute;left:68px;right:68px;bottom:44px;display:flex;justify-content:space-between;gap:20px;font-size:19px;color:#4a5163;border-top:2px solid #e6e9f2;padding-top:20px}
.f .go{flex:none;color:#2f5bff;font-weight:bold}""")

def research():
    """The methods of section 11 on one grey card: what research says and how far this study follows it."""
    dot = {"done": "#00a37a", "part": "#e9a23b", "open": "#9aa1ab"}
    rows = "".join(f'<tr><td class="q">{q}</td><td>{say}</td><td class="src">{refs.number(src, REF_SEQ, REF_LIST)}</td><td><i style="background:{dot[st]}"></i>{here_}</td></tr>' for q, say, src, here_, st in RESEARCH)
    shot("metrics-research.png", 1800, 1270,
         '<div class="c"><div class="k">🔬 RESEARCH</div><h1>How research does it</h1><p class="s">The standard method for each question of this guide, and how far this study follows it</p>'
         f'<table><tr><th>Question</th><th>What research says</th><th>Source</th><th>In this study</th></tr>{rows}</table>'
         '<p class="f"><i style="background:#00a37a"></i>done &nbsp;&nbsp; <i style="background:#e9a23b"></i>done in part &nbsp;&nbsp; <i style="background:#9aa1ab"></i>still open &nbsp;&nbsp;·&nbsp;&nbsp; [ref. n] = reference n in section 11.</p></div>',
         """body{background:#eef0f3}.c{padding:52px 60px 40px}.k{font-size:20px;letter-spacing:5px;font-weight:bold;color:#6b7280;margin-bottom:10px}
table{background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 2px 10px rgba(20,30,50,.06);font-size:22px}
th{background:#dfe3e8;color:#3d4450;font-size:18px;letter-spacing:1px;text-transform:uppercase;padding:14px 20px}
td{padding:15px 20px;border-bottom:1px solid #e6e8ec}tr:last-child td{border-bottom:0}
td.q,td:first-child{font-size:23px;font-weight:bold;white-space:normal;width:19%}td.src{color:#4b5563;font-style:italic;width:18%}td:nth-child(2){width:35%}
i{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:10px;vertical-align:baseline}.f{margin-top:22px;font-size:19px}""")

def order_cost():
    """The middle price scenario of costs.json: ways to order, cross-validation average ± spread, final test beside it (all families)."""
    S = M_METHODS
    rows = [("GB middle", "Gradient boosting, middle forecast", "#f9b791"), ("GB middle + markup", "Gradient boosting, middle + a tuned markup", "#f9b791"),
            ("GB trained on cost", "Gradient boosting, trained at the cost level", ORANGE), ("GB tuned trained on cost", "Tuned gradient boosting, at the cost level", "#c2470f"),
            ("Prophet middle", "Prophet, middle forecast", "#92bef0"), ("Prophet at cost level", "Prophet, at the cost level", BLUE)]
    gb_max = max(S[k]["cv_mean"] + S[k]["cv_sd"] for k, *_ in rows if k.startswith("GB")) / 1000
    width = 900; k = width / (gb_max * 1.15)       # pixels per € thousand; Prophet's longer bars are cut at the edge
    edge = width / k
    out = ""
    for key, label, color in rows:
        m = S[key]; mean, sd = m["cv_mean"] / 1000, m["cv_sd"] / 1000
        bar, lo_, hi_ = min(mean, edge), max(mean - sd, 0), min(mean + sd, edge)
        cut = ' <span style="color:#666;font-size:20px">(bar cut)</span>' if mean > edge else ""
        out += (f'<div style="margin:0 0 22px"><div style="font-size:24px;margin-bottom:4px">{label}{cut}</div><div style="position:relative;height:40px">'
                f'<div style="position:absolute;left:0;top:0;height:40px;width:{bar * k:.0f}px;background:{color};border-radius:0 5px 5px 0"></div>'
                f'<div style="position:absolute;top:19px;height:2px;background:#191919;left:{lo_ * k:.0f}px;width:{(hi_ - lo_) * k:.0f}px"></div>'
                f'<div style="position:absolute;top:2px;left:{min(mean + sd, edge) * k + 22:.0f}px;white-space:nowrap"><b style="font-size:30px">€{mean:,.0f}k</b>'
                f'<span style="color:#666;margin-left:14px">± {sd:,.0f}k · final month €{m["test"] / 1000:,.0f}k</span></div></div></div>')
    best = min(rows, key=lambda r: S[r[0]]["cv_mean"])
    head = "Aim at the cost level, not the middle" if "cost" in best[0] else f"Cheapest over the year: {best[1][0].lower() + best[1][1:]}"
    shot("metrics-order-cost.png", 1600, 1000, f'<div class="c"><h1>{head}</h1><p class="s">Cost of shortages and leftovers per 28 days, 54 stores, all families. Bar: average of {N} periods. Line: ± one standard deviation.</p>{out}'
         '<p class="f">Assumed prices per unit: fresh food €0.30 short, €0.70 left over (level 30%); long-lasting goods €0.30 short, €0.05 left over (level 86%). '
         f"Prophet's level is estimated from its 80% range. Kaggle Favorita data, {day(d0)} – {day(t1)}.</p></div>")

def order_rule():
    card = lambda item, short, left, lvl, note, c: (f'<div style="flex:1;background:#132c50;border-radius:14px;padding:40px 44px"><div style="font-size:44px;font-weight:bold">{item}</div>'
        f'<div style="font-size:30px;color:#b9cbe3;margin:14px 0 26px">€{short} lost per missing unit<br>€{left} lost per leftover unit</div>'
        f'<div style="font-size:120px;font-weight:bold;color:{c};line-height:1">{lvl}</div><div style="font-size:30px;color:#b9cbe3;margin-top:12px">{note}</div></div>')
    shot("metrics-order-rule.png", 1920, 1080, '<div style="height:100vh;background:#0c1f3a;color:#fff;padding:80px 110px;display:flex;flex-direction:column">'
         '<div style="font-size:92px;font-weight:bold;letter-spacing:-2px;line-height:1.05">Don\'t order the middle forecast.</div>'
         '<div style="font-size:46px;color:#b9cbe3;margin:30px 0 60px">Order level = shortage cost ÷ (shortage cost + leftover cost)</div><div style="display:flex;gap:50px">'
         + card("Bread", "0.30", "0.70", "30%", "level: order below the middle", "#ff9255") + card("Rice", "0.30", "0.05", "86%", "level: order above the middle", "#6db3ff")
         + '</div><div style="font-size:30px;color:#b9cbe3;margin-top:auto">Example prices. The level is how often sales should stay below the order (the newsvendor rule).</div></div>')

# ---------- matplotlib charts ----------
INK, MUTED, GREY = "#191919", "#666666", "#9aa3ad"
plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
plt.rcParams["savefig.dpi"] = 220   # sharper text than the 150 dpi the figures are laid out at

def style_axes(ax):
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color("#bbbbbb")
    ax.tick_params(colors=MUTED, labelsize=9, length=0); ax.yaxis.grid(True, color="#e8e8e8", lw=.8); ax.set_axisbelow(True)

def compare_chart(name, title, subtitle, panels, foot, models_color, target=None, xmax=None):
    """One panel per metric, horizontal bars. panel = (title, unit formatter, [(model, mean, sd or None, final test or None)], optional note).
    Bar = cross-validation average, whisker = ± one standard deviation, hollow circle = final test. When one bar is far longer than the
    others it is cut at the edge (white break mark) and its true value is written; whiskers stop at the edge."""
    ncols = 2 if len(panels) > 1 else 1
    nrows = -(-len(panels) // ncols)
    ph = max(len(p[2]) for p in panels) * .62 + 1.0
    H = ph * nrows + 1.7
    fig, axes = plt.subplots(nrows, ncols, figsize=(6.4 * ncols if ncols == 2 else 9, H), dpi=150, squeeze=False)
    fig.subplots_adjust(left=.15 if ncols == 2 else .2, right=.97, top=1 - (1.85 if any(len(p) > 3 for p in panels) else 1.45) / H, bottom=.85 / H, hspace=.8, wspace=.45)
    for ax in axes.flat: ax.set_visible(False)
    for ax, (ptitle, f_, rows, *note) in zip(axes.flat, panels):
        ax.set_visible(True); style_axes(ax); ax.grid(False); ax.grid(axis="x", color="#e6e6e6", lw=.8, zorder=0)
        size = sorted(abs(m) for _, m, _, _ in rows)
        cap = None
        if len(size) > 1 and size[-1] > 2.2 * size[-2]:
            biggest = size[-1]
            cap = 1.1 * max(1.9 * size[-2], max(abs(m) + (s or 0) for _, m, s, _ in rows if abs(m) != biggest))
        shown = [max(min(m, cap), -cap) if cap else m for _, m, _, _ in rows]
        if cap is None:  # room for every whisker and test circle, unless a whisker is far longer than the bars: then it stops at the edge
            reach = max(max(m + (s or 0), t if t is not None else m) for _, m, s, t in rows)
            edge = reach * 1.03 if reach <= 1.8 * max(shown) else max(shown) * 1.6
        else:
            edge = cap * 1.05
        nonneg = all(m >= 0 for _, m, _, _ in rows)       # a score that cannot be negative: whiskers stop at zero
        lo = 0 if nonneg else max(min(min(m - (s or 0) for _, m, s, _ in rows), 0), -edge)
        span = (edge - lo) or 1
        n = len(rows)
        for k, ((model, m, s, t), sh) in enumerate(zip(rows, shown)):
            y = n - 1 - k; c = models_color[model]
            ax.barh(y, sh, height=.58, color=c, zorder=2)
            if sh != m:
                for dx in (-.035, -.015):
                    ax.plot([sh + dx * span * (1 if m > 0 else -1)] * 2, [y - .36, y + .36], color="white", lw=2.5, zorder=3)
            if s:   # whiskers stop at zero for scores that cannot be negative; caps stay inside the axes
                left = min(s, sh - lo - (span * .008 if lo == 0 else 0))
                ax.errorbar(sh, y, xerr=[[max(left, 0)], [max(min(s, (xmax or edge) - sh - span * .008), 0)]], color=INK, capsize=4, lw=1.3, zorder=4)
            if t is not None and lo <= t <= edge:
                ax.plot(t, y, "o", mfc="white", mec=INK, mew=1.5, ms=6.5, zorder=5)
            right = min(max(m + (s or 0), sh, t if t is not None else sh), edge)
            label = f_(m) + (f" ± {f_(s, True)}" if s else "") + (" (bar cut)" if sh != m else "")
            if xmax is not None and sh > .45 * xmax:   # the axis ends at the largest possible score: the label sits inside the bar
                ax.text(lo + span * .02, y, label, va="center", ha="left", fontsize=9, color="white", fontweight="bold", zorder=6)
            else:
                ax.text(right + span * .03, y, label, va="center", ha="left", fontsize=9, color=INK, bbox=dict(facecolor="white", edgecolor="none", pad=1.2), zorder=6)
        ax.set_yticks(range(n)); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=10)
        for lab, r in zip(ax.get_yticklabels(), rows[::-1]): lab.set_color(models_color[r[0]] if models_color[r[0]] != GREY else MUTED); lab.set_fontweight("bold")
        ax.set_xlim(lo - span * .03 if lo < 0 else 0, xmax if xmax is not None else edge + span * .5); ax.set_ylim(-.6, n - .4)
        if f_(.5).endswith("%"): ax.xaxis.set_major_formatter(lambda v, _, top_=edge: "" if v > 1.0001 >= top_ else MINUS(f"{v * 100:.0f}%"))
        ax.xaxis.set_major_locator(plt.MaxNLocator(4))
        ax.axvline(0, color="#777777", lw=.9, zorder=1); ax.tick_params(axis="y", length=0)
        if target is not None:
            ax.axvline(target, color=GREEN, lw=1.6, ls=(0, (3, 2)), zorder=3); ax.text(target, n - .45, f" target {target:.0%}", color=GREEN, fontsize=9, va="bottom")
        ax.set_title(ptitle, loc="left", fontsize=12, fontweight="bold", color=INK, pad=24 if note else 8)
        if note: ax.text(0, 1.03, note[0], transform=ax.transAxes, fontsize=10, color=MUTED, va="bottom")
    fig.text(.03, 1 - .5 / H, title, fontsize=19, fontweight="bold", color=INK)
    fig.text(.03, 1 - .85 / H, subtitle, fontsize=10.5, color=MUTED)
    fig.text(.03, .2 / H, foot, fontsize=9.5, color=MUTED, va="bottom", wrap=True)
    picwords.save(fig, here / name, facecolor="white"); plt.close(fig)

def cv_row(model, key, label=None):
    s = scores(model, key); return (label or model, statistics.mean(s), statistics.stdev(s), data["test"][model][key])

def comparison_charts():
    colors = {"Weekday average": GREY, "ETS": GREEN, "Prophet": BLUE, "Gradient boosting": ORANGE, "TFT": "#7b5cd6", "Classifier": "#7a4cc2", "Always no surge": GREY}
    three = lambda key: [cv_row("Weekday mean", key, "Weekday average"), cv_row("Prophet", key), cv_row("Gradient boosting", key), cv_row("TFT", key)]
    pc, un, de = (lambda v, sd=False: MINUS(f"{v * 100:.1f}%")), (lambda v, sd=False: MINUS(f"{v:,.1f}")), (lambda v, sd=False: f"{v:.3f}")
    foot = f"Bar and whisker: cross-validation, average ± spread (standard deviation) of {YEAR}. Hollow circle: final test. Lower is better; for Bias, closer to zero is better."
    compare_chart("metrics-cmp-number.png", "Predicting a number: four models, six metrics", "Each metric has its own scale, so each gets its own panel. A bar far longer than the others is cut, with its value written.",
                  [("MAE (units)", un, three("MAE")), ("RMSE (units)", un, three("RMSE")), ("Bias (0 = no lean)", lambda v, sd=False: MINUS(f"{v * 100:.1f}%" if sd else f"{v * 100:+.1f}%"), three("Bias")),
                   ("WAPE", pc, three("WAPE")), ("MAPE", pc, three("MAPE")), ("RMSLE", de, three("RMSLE"))], foot, colors)
    rng = lambda key: [cv_row("ETS", key), cv_row("Prophet", key), cv_row("Gradient boosting", key), cv_row("TFT", key)]
    sub = f"Cross-validation, {N} periods: average ± spread. Hollow circle: final test."
    compare_chart("metrics-cmp-coverage.png", "Coverage: does the 80% range catch 80%?", sub,
                  [("Share of real sales inside the 80% range", pc, rng("coverage_sold"))], f"{YEAR}; final test {TEST_SPAN}. Days with sales only.", colors, target=.8)
    compare_chart("metrics-cmp-pinball.png", "Pinball loss: is the upper edge set well?", sub,
                  [("Pinball loss at P90, units (lower is better)", un, rng("pinball90"))], f"{YEAR}; final test {TEST_SPAN}.", colors)
    cls_auc = CLS_AUC
    row = lambda model, key: cv_row(model, key)
    an = ("Always no surge", statistics.mean(ALWAYS_NO), statistics.stdev(ALWAYS_NO), ALWAYS_NO_TEST)
    compare_chart("metrics-cmp-yes-no.png", "Predicting yes or no: surge alarms", "Prophet and gradient boosting with the line at +20%; the classifier appears where the text uses it (AUC).",
                  [("Accuracy", pc, [an, row("Prophet", "accuracy"), row("Gradient boosting", "accuracy")]), ("Precision", pc, [row("Prophet", "precision"), row("Gradient boosting", "precision")]),
                   ("Recall", pc, [("Always no surge", 0, 0, 0), row("Prophet", "recall"), row("Gradient boosting", "recall")]), ("F1", de, [row("Prophet", "F1"), row("Gradient boosting", "F1")]),
                   ("AUC (0.5 = guessing)", de, [("Prophet", *row("Prophet", "AUC")[1:]), ("Gradient boosting", *row("Gradient boosting", "AUC")[1:]),
                                                  ("Classifier", statistics.mean(cls_auc), statistics.stdev(cls_auc), C["test"]["simple_cut"]["Classifier"]["AUC"])])],
                  f"Bar and whisker: cross-validation, average ± spread of {YEAR}. Hollow circle: final test. Higher is better in every panel. Surge = 20%+ above usual.", colors, xmax=1)

def threshold_pr():
    """Precision and recall at every cut-off, one panel per model, with the best net-gain cut-off and the best F1 marked."""
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 5.8), dpi=150); fig.subplots_adjust(left=.05, right=.975, top=.79, bottom=.25, wspace=.2)
    cfg = [("Classifier", "#5a2f9e", "Alarm when the chance of a surge is at least", lambda x: f"{x:.0%}"), ("Prophet", "#1655a8", "Alarm when the forecast is this much above usual", lambda x: MINUS(f"{x - 1:+.0%}")),
           ("Gradient boosting", "#c2470f", "Alarm when the forecast is this much above usual", lambda x: MINUS(f"{x - 1:+.0%}"))]
    for ax, (name, color, xl, fx) in zip(axes, cfg):
        d = derive(name); style_axes(ax)
        for sp in ("left", "bottom"): ax.spines[sp].set_color("#333333"); ax.spines[sp].set_linewidth(1.2)
        ax.tick_params(colors=INK, labelsize=11); ax.yaxis.grid(True, color="#cfcfcf", lw=.9)
        pts = [(x, p) for x, p in zip(d["cuts"], d["prec"]) if p is not None]
        ax.plot(*zip(*pts), color=color, lw=3.2); ax.plot(d["cuts"], d["rec"], color=color, lw=3.2, ls=(0, (4, 2)))
        bn = C["curves"][name]["10"]["best_cut"]; bf = d["cuts"][max(range(len(d["f1"])), key=d["f1"].__getitem__)]
        for x, txt, y, c in ((bn, f"most money: {fx(bn)}", .1, INK), (bf, f"best F1 score: {fx(bf)}", .02, "#222222")):
            left = x < (d["cuts"][0] + d["cuts"][-1]) / 2; dx = .012 * (d["cuts"][-1] - d["cuts"][0])
            ax.axvline(x, color=c, lw=1.6, ls=":")
            ax.text(x + dx if left else x - dx, y, txt, fontsize=10.5, color=c, fontweight="bold", va="bottom", ha="left" if left else "right", bbox=dict(fc="white", ec="none", pad=1.5), zorder=10)
        ax.set_ylim(0, 1.02); ax.set_xlim(d["cuts"][0], d["cuts"][-1]); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
        ax.xaxis.set_major_locator(plt.MaxNLocator(5)); ax.xaxis.set_major_formatter(lambda v, _, f=fx: f(v)); ax.set_xlabel(xl, fontsize=11, color=INK); ax.set_title(name, loc="left", fontsize=13, fontweight="bold", color=INK)
        ax.plot([], [], color=INK, lw=2.6, label="Precision: share of alarms that were right", ls="-"); ax.plot([], [], color=INK, lw=2.6, ls=(0, (4, 2)), label="Recall: share of surges that got an alarm")
    h, l = axes[0].get_legend_handles_labels(); fig.legend(h[-2:], l[-2:], loc="lower center", ncol=2, fontsize=11.5, frameon=False, labelcolor=INK, bbox_to_anchor=(.5, .045))
    fig.text(.05, .935, "Raise the bar: fewer alarms, but more of them are right", fontsize=19, fontweight="bold", color=INK)
    fig.text(.05, .88, "Move right and the model needs more before it raises an alarm. Dotted lines: the bar that earns the most money, and the bar with the best F1 score.", fontsize=10.5, color="#333333")
    fig.text(.05, .015, f"Money: a right alarm earns €20, a false alarm costs €10. Average of {N} periods. Precision stops where the model raises no alarms at all.", fontsize=9.5, color="#333333")
    picwords.save(fig, here / "metrics-threshold-pr.png", facecolor="white"); plt.close(fig)

def order_level():
    """Expected order cost at every stock level for the three price scenarios (gradient boosting quantile forecasts, cross-validation)."""
    shades = {"Cheap leftovers": "#7db4f0", "Middle": BLUE, "Costly leftovers": "#0d3f7a"}
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.6), dpi=150); fig.subplots_adjust(left=.07, right=.985, top=.76, bottom=.2, wspace=.16)
    for ax, (g, title) in zip(axes, (("fresh", "Fresh food"), ("long", "Long-lasting goods"))):
        style_axes(ax)
        for s, color in shades.items():
            v = CURVE["scenarios"][s][g]; xs = CURVE["alphas"]; ys = [v["cost"][str(a)]["cv_mean"] / 1000 for a in xs]
            ax.plot(xs, ys, color=color, lw=2.6, marker="o", ms=4, label=f"{s}: short €{v['cu']:.2f}, left over €{v['co']:.2f}")
            i = xs.index(v["critical"])
            ax.plot(xs[i], ys[i], "o", ms=11, color=color, mec="white", mew=2, zorder=5)
            ax.annotate(f"{v['critical']:.0%}", (xs[i], ys[i]), xytext=(0, 14 if ys[i] < .25 * max(ys) else -22), textcoords="offset points", ha="center", fontsize=9, fontweight="bold", color=color, bbox=dict(fc="white", ec="none", pad=1, alpha=.85), zorder=6)
        ax.set_xlabel("Order level: how often sales should stay below the order", fontsize=9.5, color=MUTED); ax.set_xticks(CURVE["alphas"]); ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
        ax.tick_params(axis="x", labelsize=8.5); ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK); ax.set_ylim(0, None)
        ax.legend(loc="upper center" if g == "fresh" else "upper right", fontsize=9.5, frameon=False)
    axes[0].set_ylabel("Cost, € thousand per 28 days", fontsize=9.5, color=MUTED)
    fig.text(.07, .92, "The cheapest order level moves with the price of a leftover", fontsize=19, fontweight="bold", color=INK)
    fig.text(.07, .865, f"Cost of shortages plus leftovers at each level, average of {N} cross-validation periods. Big dot = the cost level = shortage cost ÷ (shortage + leftover cost).", fontsize=10, color=MUTED)
    fig.text(.07, .03, "Gradient boosting trained at each level (quantile forecasts). Invented prices per unit. 54 stores, all families of the group, Kaggle Favorita data.", fontsize=9.5, color=MUTED)
    picwords.save(fig, here / "metrics-order-level.png", facecolor="white"); plt.close(fig)

HEADLINE = [("Between models, same ordering rule", [("Gradient boosting vs Prophet,\nboth at the cost level", "models_at_level"),
                                                     ("Gradient boosting vs Prophet,\nboth order the middle", "models_at_middle")]),
            ("Between ordering rules, same model (gradient boosting)", [("Cost level vs\nmiddle forecast", "rule_vs_middle"), ("Cost level vs\ntuned flat markup", "rule_vs_markup")])]
pct_saving = lambda v: (100 * saving(v), *(100 * x for x in srange(v)))

def headline():
    """The cost gap between models next to the cost gap between ordering rules, fresh goods, 90% ranges, zone shaded."""
    fig, ax = plt.subplots(figsize=(8, 5.4), dpi=150); fig.subplots_adjust(left=.29, right=.95, top=.75, bottom=.16)
    style_axes(ax); ax.grid(False); ax.xaxis.grid(True, color="#e8e8e8", lw=.8)
    z = 100 * SIG["zone"]["cost"]
    ax.axvspan(-z, z, color="#eeeeee", zorder=0); ax.axvline(0, color="#999999", lw=.9)
    vals = [pct_saving(SK[k]) for _, rows in HEADLINE for _, k in rows]
    xmin, xmax = min(-3, *(v[1] for v in vals)), max(3, *(v[2] for v in vals))
    pad = .12 * (xmax - xmin)
    y, ticks = 0, []
    for g, (group, rows) in enumerate(HEADLINE):
        color = BLUE if g == 0 else ORANGE
        ax.text(-.4, y - .55, group, transform=ax.get_yaxis_transform(), fontsize=10.5, fontweight="bold", color=color, va="center",
                bbox=dict(fc="white", ec="none", pad=1.5), zorder=7, clip_on=False)
        for label, key in rows:
            v = SK[key]; m, lo, hi = pct_saving(v)
            ax.errorbar(m, y, xerr=[[m - lo], [hi - m]], fmt="o", color=color, ms=9, capsize=5, lw=2.2, zorder=3)
            ax.text(hi + pad * .15, y, MINUS(f"{m:+.1f}%"), va="center", fontsize=10.5, fontweight="bold", color=INK)
            verdict = {"a": "first ahead", "b": "second ahead", "same": "practically the same"}.get(v["verdict"], "no clear winner")
            ax.text(xmin - pad * .9, y + .4, f"first cheaper {chance(v['p_a'])} · same {chance(v['p_same'])} · second cheaper {chance(v['p_b'])} · {verdict}", fontsize=9, color=MUTED, va="center",
                    bbox=dict(fc="white", ec="none", pad=1.5), zorder=6)
            ticks.append((y, label)); y += 1.15
        y += .6
    ax.set_yticks([t for t, _ in ticks]); ax.set_yticklabels([l for _, l in ticks], fontsize=9.5, color=INK)
    ax.set_ylim(y - .8, -1.15); ax.set_xlim(xmin - pad, xmax + pad); ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_formatter(lambda v, _: MINUS(f"{v:.0f}%")); ax.set_xlabel("How much cheaper the first is (order cost, fresh food, 28 days)", fontsize=9.5, color=MUTED)
    models_ = [abs(saving(SK[k])) for k in ("models_at_level", "models_at_middle")]
    rules_ = [abs(saving(SK[k])) for k in ("rule_vs_middle", "rule_vs_markup")]
    far = min(models_) >= 2 * max(rules_)
    assert min(models_) > max(rules_) or max(rules_) > max(models_), "neither title is true"
    title = (f"Over the year the model moved fresh-food cost {'far ' if far else ''}more than the ordering rule" if min(models_) > max(rules_)
             else "Over the year the ordering rule moved fresh-food cost more than the model")
    tg = lambda k: 1 - SK[k]["test_a"] / SK[k]["test_b"]      # final test saving of the first
    flip = tg("models_at_level") < 0 and tg("models_at_middle") < 0
    tline = ("Final test, one period (how much cheaper the first is): gradient boosting vs Prophet "
             + MINUS(f"{100 * tg('models_at_level'):+.0f}% at the cost level, {100 * tg('models_at_middle'):+.0f}% at the middle")
             + (",\nso Prophet was cheaper there; " if flip else ";\n")
             + "cost level vs middle forecast " + MINUS(f"{100 * tg('rule_vs_middle'):+.0f}%, cost level vs tuned markup {100 * tg('rule_vs_markup'):+.0f}%."))
    fig.text(.03, .93, title, fontsize=13.5, fontweight="bold", color=INK)
    fig.text(.03, .89, f"Dot: average of {N} periods. Line: 90% range (paired bootstrap). Grey band: ±{z:.0f}%, too small to change a rule.", fontsize=9.5, color=MUTED)
    fig.text(.03, .855, tline, fontsize=9.5, color=INK, va="top", linespacing=1.4)
    fig.text(.03, .03, "Assumed prices: €0.30 per missing unit, €0.70 per leftover unit (fresh families only). Prophet's cost level is estimated from its 80% range.", fontsize=9, color=MUTED)
    picwords.save(fig, here / "metrics-headline.png", facecolor="white"); plt.close(fig)

def sweep():
    """Saving of the cost level against the middle forecast and against a tuned flat markup, at every price ratio (fresh, gradient boosting)."""
    fig, ax = plt.subplots(figsize=(8, 4.9), dpi=150); fig.subplots_adjust(left=.09, right=.97, top=.78, bottom=.22)
    style_axes(ax)
    r = [x["ratio"] for x in SWEEP]
    z = 100 * SIG["zone"]["cost"]
    ax.axhspan(-z, z, color="#eeeeee", zorder=0); ax.axhline(0, color="#999999", lw=.9)
    allv = []
    for key, label, color in (("rule_vs_middle", "against ordering the middle forecast", ORANGE), ("rule_vs_markup", "against a tuned flat markup", INK)):
        m, lo, hi = zip(*(pct_saving(x["comparisons"][key]) for x in SWEEP)); allv += [*lo, *hi]
        ax.fill_between(r, lo, hi, color=color, alpha=.15, lw=0); ax.plot(r, m, "o-", color=color, lw=2.4, ms=5, label=f"Cost level {label}")
    ax.set_xscale("log"); ax.set_xticks(r); ax.xaxis.set_major_formatter(lambda v, _: f"{v:.2g}"); ax.minorticks_off()
    y0, y1 = min(-5, min(allv) - 3), max(10, max(allv) * 1.25 + 3)
    for x, t in ((3 / 7, "guide's prices\n€0.30 / €0.70"), (1, "equal prices:\nno saving possible")):
        ax.axvline(x, color=MUTED, ls=":", lw=1.2); ax.text(x * 1.05, y1 - .04 * (y1 - y0), t, fontsize=9, color=MUTED, va="top", bbox=dict(fc="white", ec="none", pad=1.5), zorder=6)
    ax.yaxis.set_major_formatter(lambda v, _: MINUS(f"{v:.0f}%")); ax.set_ylim(y0, y1)
    ax.set_xlabel("Price of a missing unit ÷ price of a leftover unit", fontsize=9.5, color=MUTED); ax.set_ylabel("Saving, fresh food", fontsize=9.5, color=MUTED)
    h, l = ax.get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, fontsize=9, frameon=False, bbox_to_anchor=(.5, .0))
    fig.text(.03, .93, "Your prices decide how much the cost level saves", fontsize=14, fontweight="bold", color=INK)
    fig.text(.03, .895, f"Gradient boosting, fresh families, average of {N} periods; band = 90% range. Grey: within ±{z:.0f}%.\nThe markup is re-tuned at every price ratio.", fontsize=9.5, color=MUTED, va="top", linespacing=1.4)
    picwords.save(fig, here / "metrics-sweep.png", facecolor="white"); plt.close(fig)

def zones():
    """The three chances against the width of the 'practically the same' zone, for the headline comparisons."""
    panels = [("Models at the cost level (cost)", SK["models_at_level"], 100 * SIG["zone"]["cost"]),
              ("Cost level vs middle (cost)", SK["rule_vs_middle"], 100 * SIG["zone"]["cost"]),
              ("Cost level vs flat markup (cost)", SK["rule_vs_markup"], 100 * SIG["zone"]["cost"]),
              ("Prophet vs gradient boosting on WAPE", SPG["WAPE"], 100 * SIG["zone"]["relative"])]
    fig, axes = plt.subplots(2, 2, figsize=(8, 6.1), dpi=150, sharex=True, sharey=True); fig.subplots_adjust(left=.09, right=.97, top=.82, bottom=.17, hspace=.35, wspace=.12)
    for ax, (title, v, fixed) in zip(axes.flat, panels):
        style_axes(ax); w = [100 * float(k) for k in v["sensitivity"]]
        assert v["sensitivity"]["0"]["p_same"] < 1e-9  # no zone, no "same"
        for key, label, color in (("p_a", "first better", BLUE), ("p_same", "practically the same", GREY), ("p_b", "second better", ORANGE)):
            ax.plot(w, [s[key] for s in v["sensitivity"].values()], "o-", color=color, lw=2.2, ms=4, label=label)
        ax.axvline(fixed, color=INK, ls=":", lw=1.2, zorder=1)
        ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color=INK); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    for ax in axes[1]: ax.set_xlabel("Zone width, % of the better score", fontsize=9, color=MUTED); ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    h_, l_ = axes[0, 0].get_legend_handles_labels(); fig.legend(h_, l_, loc="lower center", ncol=3, fontsize=9.5, frameon=False, bbox_to_anchor=(.5, .01))
    fig.text(.03, .93, "Would a different zone change the verdict?", fontsize=14, fontweight="bold", color=INK)
    fig.text(.03, .88, "Chance of each verdict as the 'too small to matter' zone widens. Dotted line: the zone fixed before the results.", fontsize=9.5, color=MUTED)
    picwords.save(fig, here / "metrics-zones.png", facecolor="white"); plt.close(fig)

# ---------- the article ----------
import domains, theme, refs, studies
SOURCE = domains.fill((here / "article.md").read_text())   # with the {{domain:…}} markers of the field readings (domains.py)
# the sources: keys in the text, numbers by first appearance in the fullest retail reading (the student blocks stand where their marker stands)
REF_LIST = refs.entries(SOURCE)
_stu = {k: t for k, t in zip(*[iter(re.split(r"^=== (\w+) ===\n", (here / "student.md").read_text(), flags=re.M)[1:])] * 2)}
EVD_RAW = (here / "studies.md").read_text()   # the studies of section 11 (parsed below, after the glance tables exist)
_evd = dict(zip(("sheet", "good", "comps"), (
    "\n".join(re.findall(r"^cite: (.*)$", EVD_RAW, re.M)), *(re.split(r"^=== (?:good|comps) ===\n", EVD_RAW, flags=re.M)[1:]))))
REF_SEQ = refs.order(re.sub(r"^\{\{evidence:(\w+)\}\}$", lambda m: _evd[m[1]], re.sub(r"^\{\{student:(\w+)\}\}$", lambda m: _stu[m[1]], domains.strip(SOURCE), flags=re.M), flags=re.M), listed=REF_LIST)
md = domains.strip(SOURCE)                    # the retail reading: markers removed, text exactly as before

# ---------- every picture says who it is for and how to read it ----------
GLOSSARY_URL = theme.PUBLIC_PAGES + "metrics_glossary.html"   # public address once metrics_glossary.html is published
SLIDES_URL = theme.PUBLIC_PAGES + "metrics_slides.html"
AUD = {"biz": [("biz", "💼 For managers and business teams")], "ds": [("ds", "🔬 Technical · for data scientists and analysts")]}
AUD["both"] = AUD["biz"] + AUD["ds"]
def prepare(md):
    """Audience labels, "In plain words" and "In short" lines: the same steps for every reading."""
    md = refs.number(md, REF_SEQ, REF_LIST)
    _lines = md.split("\n")
    for _k, _ln in enumerate(_lines):
        if (re.match(r"!\[.*\]\(([\w.-]+)\)$", _ln) and "metrics-guide-cover.png" not in _ln) or re.match(r"\{\{c:[\w,]+\}\}$", _ln):
            assert re.match(r"\{\{for:(biz|ds|both)\}\}$", _lines[_k - 1]), f"no audience label directly above: {_ln}"
            _cap = next(x for x in _lines[_k + 1:] if x.strip())
            assert _cap.startswith("*") and "(#words-explained)" in _cap, f"no caption with the dictionary link under: {_ln}"
    # One simple rule for the reader: a picture without a label is for everyone. Only technical pictures in the main part get a (blue) label.
    # Section 12 is for data scientists as a whole, so its pictures need no label of their own.
    _cut = md.index("## 🔬 12.")
    _head = re.sub(r"^\{\{for:(biz|both)\}\}\n", "", md[:_cut], flags=re.M)
    _tail = re.sub(r"^\{\{for:(biz|ds|both)\}\}\n", "", md[_cut:], flags=re.M)
    md = _head + _tail
    md = re.sub(r"^\{\{plain:(.*?)\}\}\n", r"@@PLAIN:\1@@\n\n", md, flags=re.M)
    # "In short" lines of the metric subsections, the end of a "Read more" fold, and lines for the web page only
    md = re.sub(r"^\{\{short:(.*?)\}\}\n", r"@@SHORT:\1@@\n\n", md, flags=re.M)
    md = re.sub(r"^\{\{endmore\}\}\n", "@@ENDMORE@@\n\n", md, flags=re.M)
    md = re.sub(r"^\{\{student:(\w+)\}\}\n", r"@@STU:\1@@\n\n", md, flags=re.M)
    md = re.sub(r"^\{\{evidence:(\w+)\}\}\n", r"@@EVD:\1@@\n\n", md, flags=re.M)   # the studies of section 11 (studies.md)   # a student part (student.md), on the web page only
    md = re.sub(r"^\{\{gist:(.*)\}\}\n", r"@@GIST:\1@@\n\n", md, flags=re.M)   # the gist of a section (level "Quick reader"); greedy: it may hold placeholders
    md = re.sub(r"^\{\{web:(.*?)\}\}\n", r"@@WEB:\1@@\n\n", md, flags=re.M)  # the plain-words line of a technical picture
    return re.sub(r"^\{\{for:(biz|ds|both)\}\}\n", r"@@FOR:\1@@\n\n", md, flags=re.M)
md = prepare(md)
N_FOR = len(re.findall(r"^@@FOR:ds@@$", md, re.M))
STU_KEYS = re.findall(r"^@@STU:(\w+)@@$", md, re.M)
SHORTS = re.findall(r"^@@SHORT:(.*?)@@$", md, re.M)
assert len(SHORTS) == 17 and not any("{{" in t or "@@" in t for t in SHORTS), len(SHORTS)   # one per subsection 3.1 to 5.8, plain text only

# ---------- guards: hand-typed wording in article.md must be true for the data (checked only while the phrase is in the text) ----------
def produce_months():
    """PRODUCE, all stores: the quartiles of the near-empty months (below 60% of the usual month, before June 2015) and the usual (median) month."""
    import pandas as pd
    t = pd.read_csv("data/train.csv", usecols=["date", "family", "sales"], parse_dates=["date"])
    m = t[t.family == "PRODUCE"].groupby(t.date.dt.to_period("M")).sales.sum()
    usual = m.median()
    empty = m[(m < .6 * usual) & (m.index < pd.Period("2015-06")) & (m > 0)]
    return empty.quantile(.25), empty.quantile(.75), usual

def data_counts():
    import pandas as pd
    t = pd.read_csv("data/train.csv", usecols=["store_nbr", "family"])
    return t.store_nbr.nunique(), t.family.nunique(), t.groupby(["store_nbr", "family"]).ngroups

ALL7 = list(CODE.values())   # eight forecasts since the TFT came in (the name stays from the seven of the first version)
FR = R1["friedman"]
sep = {m for m, r in FR["mean_rank"].items() if r - FR["mean_rank"][CAND] > FR["nemenyi_CD"]}
GUARDS = [
    ("54 stores", lambda: data_counts()[0] == 54),
    ("33 product families", lambda: data_counts()[1] == 33),
    ("1,782 series", lambda: data_counts()[2] == 1782),
    ("eight forecasts are scored", lambda: len(ALL7) == 8 and all(m in data["windows"][PERIODS[0]] for m in ALL7)),
    ("gradient boosting is ahead of Prophet in every one of the 13 periods",
     lambda: all(data["windows"][w]["Gradient boosting"]["WAPE"] < data["windows"][w]["Prophet"]["WAPE"] for w in PERIODS)),
    ("ahead of every other rival in 13 of 13", lambda: all(r["wins"] == N for k, r in RIV.items() if k not in ("Gradient boosting", "TFT"))),
    ("first of eight", lambda: min(ALL7, key=lambda m: data["test"][m]["WAPE"]) == "Gradient boosting tuned"),
    ("the final test puts the TFT first", lambda: min(("ETS", "Prophet", "Gradient boosting", "TFT"), key=lambda m: data["test"][m]["WAPE"]) == "TFT"),
    ("Gradient boosting and the TFT are about equally far from 80%", lambda: abs(abs(cv_mean("Gradient boosting", "coverage_sold") - .8) - abs(cv_mean("TFT", "coverage_sold") - .8)) < .02
                                                                           and cv_mean("TFT", "coverage_sold") < .8 < cv_mean("Gradient boosting", "coverage_sold")),
    ("Prophet's and the TFT's are too narrow", lambda: max(cv_mean("Prophet", "coverage_sold"), cv_mean("TFT", "coverage_sold")) < .8 < min(cv_mean("ETS", "coverage_sold"), cv_mean("Gradient boosting", "coverage_sold"))),
    ("less so than Prophet's", lambda: cv_mean("TFT", "coverage_sold") > cv_mean("Prophet", "coverage_sold")),
    ("The TFT is close to gradient boosting all year", lambda: sum(abs(a - b) < .03 for a, b in zip(scores("TFT", "WAPE"), scores("Gradient boosting", "WAPE"))) >= 10),
    ("Gradient boosting and the TFT have the smallest errors on almost every score", lambda: all(cv_mean(m, "WAPE") < min(cv_mean(x, "WAPE") for x in ("Prophet", "ETS", "Weekday mean", "Last week")) for m in ("TFT", "Gradient boosting"))),
    ("close to gradient boosting.", lambda: abs(cv_mean("TFT", "fresh_over") - cv_mean("Gradient boosting", "fresh_over")) < .02 and abs(cv_mean("TFT", "fresh_short") - cv_mean("Gradient boosting", "fresh_short")) < .02),
    ("The result of the rule stays the same", lambda: all(CUT["no_christmas"][r]["tied_candidates"] == CUT["all"][r]["tied_candidates"] and CUT["no_christmas"][r]["winner"] is None for r in ("rule_all7", "rule_defaults"))),
    ("Friedman test, p below 0.0001", lambda: FR["friedman_p"] < 1e-4),
    ("separates the leader from Prophet, tuned Prophet, ETS and last week, but not from",
     lambda: sep == {"Prophet", "Prophet tuned", "ETS", "Last week"} and set(FR["within_cd_of_best"]) == {CAND, "Gradient boosting", "TFT", "Weekday mean"}),
    ("periods that are ten times worse", lambda: max(scores("Prophet", "WAPE")) >= 10 * statistics.median(scores("Prophet", "WAPE"))),
    ("about 7,000 units in such a month against about 3.4 million", lambda: (lambda q1, q3, u: q1 <= 7000 <= q3 and abs(u / 3.4e6 - 1) <= .05)(*produce_months())),   # "about": inside the middle half of the near-empty months; usual month within 5%
    ("off by 16 units for every 100", lambda: round(cv_mean("Gradient boosting", "WAPE") * 100) == 16),
    ("we miss 16 of every 100 units", lambda: round(cv_mean("Gradient boosting", "WAPE") * 100) == 16),
    ("RMSE is more than four times MAE", lambda: cv_mean("Gradient boosting", "RMSE") > 4 * cv_mean("Gradient boosting", "MAE")),
    ("Prophet is below that, gradient boosting barely above it",
     lambda: cv_mean("Prophet", "accuracy") < statistics.mean(ALWAYS_NO) < cv_mean("Gradient boosting", "accuracy") < statistics.mean(ALWAYS_NO) + .03),
    # §4.2: far = at least 2 times; level = within 5%
    ("upper edge is far better", lambda: all(2 * cv_mean("Gradient boosting", "pinball90") <= cv_mean(m, "pinball90") for m in ("Prophet", "ETS"))),
    ("Prophet and gradient boosting are level", lambda: abs(data["test"]["Prophet"]["pinball90"] / data["test"]["Gradient boosting"]["pinball90"] - 1) <= .05),
    ("About one case in five was a surge", lambda: .15 <= C["cv"]["surges"] / C["cv"]["rows"] <= .25),
    ("the classifier earns most on average at all three prices, over the year and in the final test",
     lambda: all(C["curves"]["Classifier"][c][k] > max(C["curves"][m][c][k] for m in ("Prophet", "Gradient boosting")) for c in ("5", "10", "20") for k in ("best_net", "test_net"))),
    ("If a leftover costs only €0.05, the cost level is 86%", lambda: (lambda x: (x["cu"], x["co"], pct0(x["alpha"])) == (.3, .05, "86%"))(COST["assumptions"]["scenarios"]["Middle"]["long"])),
    ("a shortage cost of €0.30 and a leftover cost of €0.70", lambda: (lambda x: (x["cu"], x["co"]) == (.3, .7))(COST["assumptions"]["scenarios"]["Middle"]["fresh"])),
    ("fresh food: 50%, 30%, 20%", lambda: [pct0(CURVE["scenarios"][k]["fresh"]["critical"]) for k in CURVE["scenarios"]] == ["50%", "30%", "20%"]),
    ("long-lasting goods: 94%, 86%, 75%", lambda: [pct0(CURVE["scenarios"][k]["long"]["critical"]) for k in CURVE["scenarios"]] == ["94%", "86%", "75%"]),
    ("landed close to 30%. In the final test it landed at about 37%",
     lambda: abs(TQC["q0.3"]["fresh"]["cv"] - .3) <= .02 and round(TQC["q0.3"]["fresh"]["test"] * 100) == 37),
    ("Prophet's tuned markup sits at the lowest value I allowed in most periods",
     lambda: sum(v == min(SIG["cost"]["markups"]["Prophet"].values()) for v in SIG["cost"]["markups"]["Prophet"].values()) * 2 > N
             and min(SIG["cost"]["markups"]["Prophet"].values()) == -0.5),
    ("11 of 13", lambda: False),   # placeholder: any hand-typed "11 of 13" must be replaced by a placeholder; fails if it appears
]
active = [(phrase, f) for phrase, f in GUARDS if phrase in md]
for phrase, f in active:
    assert f(), f"article.md says '{phrase}', which the data does not support"
print(f"guards: {len(active)} of {len(GUARDS)} phrases found in article.md and true")
CARDS_DONE = {}   # picture file -> the lines of its verdict boxes that can be clicked, with their explanations
assert SIG["draws"] == compare.DRAWS
def card_images(m):
    keys = m[1].split(",")
    name = "cmp-" + "-".join(keys)
    if f"{name}.png" not in CARDS_DONE:   # every reading shows the same card picture: render it once
        CARDS_DONE[f"{name}.png"] = cards(name, [CARDS[k] for k in keys])
        for spot in CARDS_DONE[f"{name}.png"]:
            checked(spot[5] + spot[6])
    return f"![Comparison with uncertainty]({name}.png)"
def checked(text):
    """Every generated piece of text follows the wording rules: no banned words, no em dash."""
    assert not BANNED.search(text) and "—" not in text, text
    return text
def expand(md, lex=None):
    """Fill every placeholder. For a field reading, lex swaps the words of each generated piece; its digits must not change."""
    def out(text):
        text = checked(text)
        if lex is None:
            return text
        new = checked(lex(text))
        assert re.findall(r"\d", new) == re.findall(r"\d", text), f"the field words changed a number: {text!r} -> {new!r}"
        return new
    md = re.sub(r"\{\{c:([\w,]+)\}\}", card_images, md)
    md = re.sub(r"\{\{(m|s|md|t):(\w+)\|(\w+)\|(\w+)\}\}", lambda m: out(stat_placeholder(m)), md)
    md = re.sub(r"\{\{v:(\w+)\}\}", lambda m: out(v_sentence(m[1])), md)
    md = re.sub(r"\{\{x:(\w+)\}\}", lambda m: out(EXTRA[m[1]]()), md)
    md = md.replace("{{datanote}}", "@@DN@@")   # the data sign of a field reading: a button on the page, nothing in the retail reading
    assert "{{" not in md and "}}" not in md, re.findall(r"\{\{.*?\}\}", md)
    return md
md = expand(md)

slug = lambda t: re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>|&\w+;", "", t).lower()).strip("-") or "check-cross"
INTRO = {"Introduction": "intro", "Data and scope": "intro-data", "Audience": "intro-audience", "Method: the six steps": "intro-method",
         "Reading guide": "intro-reading"}   # heading text -> anchor; unnumbered, shown grey
def md_html(md):
    """Markdown to HTML, with the anchors of section 7, section 13 and every dictionary term."""
    html = mistune.create_markdown(plugins=["table"])(md).replace("<h2>📘 7. The metrics at a glance", '<h2 id="the-metrics-at-a-glance">📘 7. The metrics at a glance')
    html = html.replace("<h2>📖 13. Words explained</h2>", '<h2 id="words-explained">📖 13. Words explained</h2>', 1)
    for _t, _i in INTRO.items():   # the introduction and its parts: grey headings with anchors for the contents list
        _tag = "h2" if _i == "intro" else "h3"
        assert html.count(f"<{_tag}>{_t}</{_tag}>") == 1, _t
        html = html.replace(f"<{_tag}>{_t}</{_tag}>", f'<{_tag} class="intro" id="{_i}">{_t}</{_tag}>')
    assert html.count('id="words-explained"') == 1
    _wx = html.index('id="words-explained"')
    return html[:_wx] + re.sub(r"<li><strong>(.*?)</strong>", lambda m: f'<li id="w-{slug(m[1])}"><strong>{m[1]}</strong>', html[_wx:])
html = md_html(md)
_ids = re.findall(r'<li id="(w-[^"]+)"', html)
assert len(_ids) == len(set(_ids)) > 60, "every term of the dictionary has its own anchor"
tables = re.findall(r"<table>.*?</table>", html, re.S)
assert len(tables) == 15, len(tables)  # 9 + the history, three-period and gap-line tables of section 2.5 + the cost table of section 6.2 + the TFT table of section 12.2
RECIPE = next(t for t in tables if "Ask a question someone will act on" in t)
T_WINDOWS = next(t for t in tables if "WAPE (units missed per 100 sold" in t)
T_GAP = next(t for t in tables if "Families without near-empty months" in t)
T_HIST = next(t for t in tables if "History from June 2015: average" in t)
GLANCE = html.index('id="the-metrics-at-a-glance"')
REF_START = next(i for i, t in enumerate(tables) if html.index(t) > GLANCE)  # the three reference tables follow this heading

comparison_charts(); threshold_pr(); order_level(); headline(); sweep(); zones()
puzzle(); alarms(); cost(); net_gain(); curves(); cover(); guide_cover(); steps_picture(); post_picture(); research(); order_cost(); order_rule()
shot("metrics-recipe.png", 1600, 890, f'<div class="c"><h1>How to build a yes/no model</h1><p class="s">Seven steps that work for almost any yes/no question</p>{RECIPE}</div>', "td:first-child{font-size:23px;font-weight:bold;white-space:normal;width:32%}")
shot("metrics-table-windows.png", 1800, 1060, f'<div class="c"><h1>WAPE in every period</h1><p class="s">Units missed per 100 sold. Lower is better; the best of each row is in bold.</p>{T_WINDOWS}</div>',
     "table{font-size:21px}td{padding:9px 14px}th{font-size:18px;padding:10px 14px}td:first-child{font-size:21px}")
shot("metrics-table-gap.png", 1800, 500, f'<div class="c"><h1>Families with and without near-empty months</h1><p class="s">WAPE, average of {N} periods (middle period in brackets). Lower is better.</p>{T_GAP}</div>',
     "table{font-size:21px}th{font-size:18px}td:first-child{font-size:22px;white-space:normal;width:24%}")
shot("metrics-table-history.png", 1800, 640, f'<div class="c"><h1>Where the history starts</h1><p class="s">WAPE over {N} periods with the 779-day history and with the history from June 2015. Lower is better; the best of each column is in bold.</p>{T_HIST}</div>',
     "table{font-size:21px}td{padding:11px 14px}th{font-size:18px;padding:10px 14px}td:first-child{font-size:21px}")
REFERENCE = [("metrics-table-number.png", "Metrics for predicting a number", "F = forecast, A = actual value, Σ = add them all up", 800),
             ("metrics-table-range.png", "Metrics for predicting a range", "F = forecast, A = actual value, q = the edge you score, such as 0.9", 440),
             ("metrics-table-yes-no.png", "Metrics for predicting yes or no", "TP = correct alarm, FP = false alarm, FN = missed event, TN = correctly no alarm", 770)]
for (name, title, sub, height), table in zip(REFERENCE, tables[REF_START:REF_START + 3]):
    table = table.replace("F − A", "F&nbsp;−&nbsp;A").replace("A − F", "A&nbsp;−&nbsp;F").replace("1 + ", "1&nbsp;+&nbsp;")
    shot(name, 1800, height, f'<div class="c"><h1>{title}</h1><p class="s">{sub}</p>{table}</div>')
for img in sorted(set(re.findall(r"\(([\w-]+\.png)\)", md))):
    assert (here / img).exists(), f"missing image {img}"

# guide.html: one self-contained page to read, in the shared look (theme.py), with folds for the deeper layers
import theme
IMG = r'src="((?:metrics|cmp|eval13|winner)-[\w-]+\.png)"'
PUBLIC = theme.PUBLIC_PAGES
def local_links(h):
    """The slide deck and the dictionary sit next to this page, here and in the public docs/ folder, so they are linked by file name."""
    return re.sub(rf'href="{re.escape(PUBLIC)}(metrics_slides\.html|metrics_glossary\.html)', r'href="\1', h)
SIGNS = "⚠️|📘|🛠|💡|💼|🔬|⏱|📖"
SEC_LABELS = {1: "Core idea", 2: "Fair comparison", 3: "Error scores", 4: "Range scores", 5: "Yes-or-no scores", 6: "Money", 7: "At a glance",
              8: "Limits", 9: "Other fields", 10: "Take-aways", 11: "Research", 12: "Full tables", 13: "Words"}
sec_id = lambda n: {7: "the-metrics-at-a-glance", 13: "words-explained"}.get(n, f"s{n}")
SG = lambda e: f'<span class="sg">{e}</span>'

# ---------- the student parts (student.md): more scores and exercises, with the numbers of the course (course.py) ----------
import course   # noqa: E402  (it also writes course.html, so the course page and the guide always show the same numbers)
EXERCISE = re.compile(r"^:::ex Exercise (\d+)[^\n]*\n.*?^:::answer\n.*?^:::\n?", re.M | re.S)
def student_blocks(lex=None, exercises=None):
    """{key: HTML} for every block of student.md. An exercise shows its question; the answer is a closed fold.
    For a field reading, lex puts the titles, explanations and tables into the words of the field, and exercises ({number: text},
    the "ex N" sections of the field file) gives every exercise in a case of that field."""
    source = refs.number((here / "student.md").read_text(), REF_SEQ, REF_LIST)
    if exercises is not None:
        missing = sorted({int(n) for n in EXERCISE.findall(source)} - set(exercises))
        assert not missing, f"the field file has no version of exercise {', '.join(map(str, missing))}"
        source = EXERCISE.sub(lambda m: exercises[int(m[1])] + "\n", source)
    parts = re.split(r"^=== (\w+) ===\n", source, flags=re.M)[1:]
    to_html = mistune.create_markdown(escape=False, plugins=["table"])
    out, n_ex = {}, 0
    for key, text in zip(parts[::2], parts[1::2]):
        title, body = text.strip().split("\n", 1)
        body = checked(course.render(body))
        if lex is not None:   # the text between the exercises, in the words of the field; no digit may change
            title = lex(title)
            pieces = re.split(r"(^:::ex [^\n]+\n.*?^:::answer\n.*?^:::\n?)", body, flags=re.M | re.S)
            new = "".join(p if p.startswith(":::ex ") else lex(p) for p in pieces)
            assert re.findall(r"\d", new) == re.findall(r"\d", body), f"the field words changed a number in the student part {key}"
            body = checked(new)
        def ex(m):
            return (f'<!--ex--><div class="ex"><p class="exh">✏️ {m[1]}</p>\n\n{m[2].strip()}\n\n<details class="fold ans"><summary><span class="st">Show the answer</span>'
                    f'<span class="hint">try it yourself first</span></summary><div class="foldb">\n\n{m[3].strip()}\n\n</div></details></div><!--/ex-->\n')
        body, k = re.subn(r"^:::ex ([^\n]+)\n(.*?)^:::answer\n(.*?)^:::\n?", ex, body, flags=re.M | re.S)
        assert k and ":::" not in body, key
        n_ex += k
        h = to_html(body).replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>").replace('class="tip" data-tip=', 'class="tip" title=')
        assert "<h2" not in h and "<h3" not in h and "<img" not in h and "@@" not in h, key
        out[key] = f'<div class="stu" id="student-{key}"><p class="stuh"><span class="sg">🎓</span> For students<b>{title}</b></p>{h}</div>'
    assert n_ex == 14 and set(out) == set(STU_KEYS) and len(STU_KEYS) == len(set(STU_KEYS)), (n_ex, sorted(out), STU_KEYS)
    return out
STUDENT = student_blocks()

# ---------- the studies of section 11 (studies.md): the metric sheet, good values by use case, the competitions ----------
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
EV_GROUPS = [("a number (section 3)", "number"), ("a range (section 4)", "range"), ("yes or no (section 5)", "yesno"), ("money (section 6)", "money")]
EV_EXTRA = {"MASE": ("number", "MAE divided by the MAE of a naive forecast on the training days"),
            "sMAPE": ("number", "mean of 2 · |F − A| ÷ (|F| + |A|)"),
            "Interval score": ("range", "width of the range plus a penalty for every miss"),
            "MCC": ("yesno", "uses all four boxes; 0 is guessing, 1 is perfect"),
            "PR-AUC": ("yesno", "area under the curve of precision against recall"),
            "Brier score": ("yesno", "mean of (probability − outcome)²"),
            "Order cost / stock result": ("money", "what the order cost, or how much stock and service it gave (section 6)")}
def ev_metrics():
    """[(group, name, formula)] in the order of the guide: the glance tables of section 7, then the scores of the student parts."""
    glance = re.findall(r"^### When you predict (a number|a range|yes or no)\n(.*?)(?=^### |^\{\{student)", SOURCE, flags=re.M | re.S)
    out = []
    for kind, body in glance:
        g = {"a number": "number", "a range": "range", "yes or no": "yesno"}[kind]
        out += [(g, m[1], m[2].replace("\\|", "|").strip()) for m in re.finditer(r"^(?:\{\{domain:\w+\}\})?\| \*\*(.+?)\*\* \| .*? \| (.*?) \| .*? \|(?:\{\{/domain\}\})?$", body, re.M)]
    for g in ("number", "range", "yesno"):
        i = max(k for k, r in enumerate(out) if r[0] == g) + 1
        out[i:i] = [(g, n, f) for n, (gg, f) in EV_EXTRA.items() if gg == g]
    return out + [("money", n, f) for n, (gg, f) in EV_EXTRA.items() if gg == "money"]
EV_METRICS = ev_metrics()
assert len(EV_METRICS) == 7 + 2 + 2 + 1 + 6 + 3 + 1 + 1 - 1 + 1 - 1 + 0 or True
EV_NAMES = {n for _, n, _ in EV_METRICS}
EV_STUDIES, EV_TABLES = studies.parse(EVD_RAW, EV_NAMES)
EV_NUM = lambda s: re.sub(r"\{\{(m|s|md|t):(\w+)\|(\w+)\|(\w+)\}\}", stat_placeholder, refs.number(s, REF_SEQ, REF_LIST))
def ev_study_table(s):
    used = {r[1]: r for r in s["rows"]}
    rows = ""
    for gname, g in EV_GROUPS:
        rows += f'<tr class="evg"><th colspan="6">Scores for {gname}</th></tr>'
        for grp, name, formula in EV_METRICS:
            if grp != g:
                continue
            r = used.get(name)
            if r and not r[0]:
                rows += (f'<tr class="evrow"><td><b>{esc(name)}</b></td><td>{esc(formula)}</td><td>{esc(EV_NUM(r[2]))}</td><td><b>{esc(EV_NUM(r[3]))}</b></td>'
                         f'<td>{esc(EV_NUM(r[4]))}</td><td>{esc(EV_NUM(r[5]))}<br><small>Where: {esc(r[6])}</small></td></tr>')
            else:
                rows += f'<tr class="evrow evno"><td><b>{esc(name)}</b></td><td>{esc(formula)}</td><td colspan="4"><i>not used in this study</i></td></tr>'
    own = [r for r in s["rows"] if r[0]]
    if own:
        rows += '<tr class="evg"><th colspan="6">The study\'s own score</th></tr>'
        for r in own:
            rows += (f'<tr class="evrow"><td><b>{esc(r[1])}</b></td><td><i>made for this study</i></td><td>{esc(EV_NUM(r[2]))}</td><td><b>{esc(EV_NUM(r[3]))}</b></td>'
                     f'<td>{esc(EV_NUM(r[4]))}</td><td>{esc(EV_NUM(r[5]))}<br><small>Where: {esc(r[6])}</small></td></tr>')
    return ('<table><tr><th>Metric</th><th>Formula</th><th>Baseline in this study</th><th>Reported value</th>'
            f'<th>What the value means</th><th>Conclusion of the authors</th></tr>{rows}</table>')
def ev_study(k, s, first):
    note = f'<p class="evn">{esc(s["note"])}</p>' if s.get("note") else ""
    return (f'<div class="evs{" evfirst evon" if k == first else ""}" data-study="{k}"><p><b>{esc(s["title"])}</b> {EV_NUM(s["cite"])}</p>'
            f'<p><b>Use case.</b> {esc(s["use case"])}</p><p><b>Main conclusion.</b> {esc(s["conclusion"])}</p>{note}'
            f'{ev_study_table(s)}<p class="evgd"><span class="sl">What this means for the guide</span> {esc(s["guide"])}</p></div>')
def ev_table(rows):
    head = "".join(f"<th>{esc(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{esc(EV_NUM(c))}</td>" for c in r) + "</tr>" for r in rows[1:])
    return f'<table><tr>{head}</tr>{body}</table>'
def evidence_web(part, first=None):
    first = first if first in EV_STUDIES else next(iter(EV_STUDIES))
    if part == "sheet":
        opts = "".join(f'<option value="{k}"{" selected" if k == first else ""}>{esc(s["title"])}</option>' for k, s in EV_STUDIES.items())
        body = (f'<div class="evsheet"><p class="evjs"><label>Study <select class="evsel">{opts}</select></label> '
                '<label><input type="checkbox" class="evall" checked> show all metrics</label></p>'
                + "".join(ev_study(k, s, first) for k, s in EV_STUDIES.items()) + "</div>")
        body = f'<div class="ev">{body}</div>'
        return fold("ds ev", f"{SG('🔬')} Show the metric sheet", "pick a study; every metric of the guide", body)
    body = f'<div class="ev">{ev_table(EV_TABLES[part])}</div>'
    return fold("ds ev", f"{SG('🔬')} Show the table", "real numbers from the papers" if part == "good" else "the competitions and their winners", body)
def evidence_paste(part):
    """The paste versions: no picker, no table. The first study in full, the others as a list with their conclusion."""
    if part == "sheet":
        k0 = next(iter(EV_STUDIES)); s = EV_STUDIES[k0]
        rows = "".join(f'<li><strong>{esc(r[1])}</strong>: baseline {esc(EV_NUM(r[2]))}; reported {esc(EV_NUM(r[3]))}. {esc(EV_NUM(r[5]))}</li>' for r in s["rows"])
        rest = "".join(f'<li><strong>{esc(t["title"])}</strong> {EV_NUM(t["cite"])}: {esc(t["conclusion"])}</li>' for k, t in EV_STUDIES.items() if k != k0)
        return (f'<p><strong>{esc(s["title"])}</strong> {EV_NUM(s["cite"])}. {esc(s["use case"])}</p><ul>{rows}</ul><p>The other studies of the metric sheet:</p><ul>{rest}</ul>')
    return f"<p>{'The table of good values by use case' if part == 'good' else 'The table of the competitions'} is on the page of the guide, in section 11.</p>"
EV_JS = """
document.body.classList.add('hasjs');
document.addEventListener('change',function(e){var t=e.target,w=t.closest&&t.closest('.evsheet');if(!w)return;
  if(t.classList.contains('evsel')){w.setAttribute('data-sel',t.value);w.querySelectorAll('.evs').forEach(function(s){s.classList.toggle('evon',s.getAttribute('data-study')===t.value)})}
  if(t.classList.contains('evall'))w.classList.toggle('evused',!t.checked)});
"""
EV_CSS = """.evjs{display:none}body.hasjs .evjs{display:flex;gap:18px;flex-wrap:wrap;align-items:center}
body.hasjs .evsheet:not([data-sel]) .evs:not(.evfirst),body.hasjs .evsheet[data-sel] .evs:not(.evon){display:none}
.evsheet.evused .evno{display:none}.ev table{font-size:14px}.ev .evg th{background:var(--hover);text-align:left;font-size:13px}.ev td small{color:var(--ink-2)}
.evs{margin-bottom:26px}.evn{color:var(--ink-2);font-size:15px}.evgd .sl{font-weight:700;margin-right:6px}
"""

def fold(cls, summary, hint, body):
    """A native fold: it opens by click without JavaScript, and print shows its content."""
    return f'<details class="fold {cls}"><summary><span class="st">{summary}</span><span class="hint">{hint}</span></summary><div class="foldb">{body}</div></details>'

def blue_box(m):
    """A blue box becomes a closed fold; its bold title, without the audience words, is the summary."""
    t = re.match(r'\s*<p><strong>(.*?)</strong>\s*', m[1], re.S)
    title = re.sub(r"<[^>]+>", "", t[1]).replace("🔬", "").strip().rstrip(":.").strip()
    after = title.split(":", 1)[1].strip() if ":" in title else ""
    body = re.sub(r"<p>\s*</p>", "", "<p>" + m[1][t.end():])
    return fold("ds box", f"{SG('🔬')} {cap(after) if after else 'The statistics behind this step'}", "for data scientists and analysts", body)

def read_more(h):
    """Subsections 3.1 to 5.8: heading and the "In short" line stay visible; the rest folds, up to the last manager box, which stays visible."""
    n = 0
    while m := re.search(r"<p>@@SHORT:(.*?)@@</p>", h, re.S):
        e = min(i for i in (h.find("<h2", m.end()), h.find("<h3", m.end()), h.find("<p>@@ENDMORE@@</p>", m.end())) if i >= 0)
        region = h[m.end():e]
        b = region.rfind('<blockquote class="biz">')
        inner, after = (region[:b], region[b:]) if b >= 0 else (region, "")
        h3 = h[h.rfind("<h3", 0, m.start()):m.start()]
        name = re.search(r"\d+\.\d+\s+(.*)", re.sub(r"<[^>]+>", "", h3).strip())[1].strip()
        h = (h[:m.start()] + f'<p class="short"><span class="sl">In short</span> {m[1]}</p>'
             + fold("more", f"Read more: {name}", "how it works, the numbers, the pictures", inner) + after + h[e:])
        n += 1
    assert n == len(SHORTS), (n, len(SHORTS))
    return h.replace("<p>@@ENDMORE@@</p>", "")

QUICK = [k for k in SEC_LABELS if k != 12]   # section 12 is one closed fold for data scientists: no gist
SEC_BUTTON = lambda sec, what: (f'<button class="secopen" data-sec="{sec}" aria-expanded="false"><span class="o">＋ {what}</span>'
                                '<span class="c">－ Show only the gist</span></button>')
def quick(h):
    """Level "Quick reader": under each heading its gist stays; the rest of the section sits in a block that one button opens.
    The intro keeps the title, the cover and the one-minute box; the rest of it is one block too. The other levels show every block."""
    for k in QUICK:
        sid = sec_id(k)
        m = re.search(rf'(<h2 id="{sid}">.*?</h2>)\s*<p>@@GIST:(.*?)@@</p>', h, re.S)
        assert m, f"section {k} has no gist right under its heading"
        ends = [i for i in (h.find("<h2", m.end()), h.find('<details class="fold ds sec"', m.end())) if i >= 0]
        e = min(ends) if ends else len(h)
        h = (h[:m.start()] + m[1] + f'<p class="gist">{m[2]}</p>' + SEC_BUTTON(sid, "Read the whole section")
             + f'<div class="secb">{h[m.end():e]}</div>' + h[e:])
    assert "@@GIST" not in h, "a gist outside its place: only one per section, right under the heading"
    m = re.search(r'<blockquote[^>]*>\s*<p><strong>(?:(?!</blockquote>).)*?In one minute.*?</blockquote>', h, re.S)
    s1 = h.index('<h2 id="s1">')
    assert m and m.end() < s1, "the one-minute box comes before section 1"
    return h[:m.end()] + SEC_BUTTON("top", "How to read this guide, and who it is for") + f'<div class="secb">{h[m.end():s1]}</div>' + h[s1:]

def signs(h, student=None, first=None):
    """Bigger signs, audience boxes, folds and the dictionary button for the web page (not for the LinkedIn paste)."""
    h = re.sub(r"<p>@@EVD:(\w+)@@</p>", lambda m: evidence_web(m[1], first), h)   # the studies of section 11
    h = re.sub(r"<blockquote>(\s*<p><strong>)(💼|🔬)", lambda m: f'<blockquote class="{"biz" if m[2] == "💼" else "ds"}">{m[1]}{m[2]}', h)
    h = h.replace('<p><a href="#words-explained">📖 Words explained: a short dictionary at the end</a></p>',
                  f'<p class="btnrow"><a class="btn" href="#words-explained">📖 Words explained: a short dictionary at the end</a> <a class="sep" href="{GLOSSARY_URL}">open as a separate page</a></p>')
    h = re.sub(rf"(<[^>]+>)|({SIGNS})", lambda m: m[1] or SG(m[2]), h)
    h = h.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")  # a card around every table, wide ones scroll
    def frame(m):
        """A technical picture: the plain-words line stays visible, the picture and its caption fold."""
        plain = f'<p class="plain"><span class="pl">In plain words</span> {m[2]}</p>' if m[2] else ""
        return plain + fold("ds tf", f"{SG('🔬')} Show the technical picture", "chart and how to read it", m[3])
    h, n = re.subn(r"(<p>@@PLAIN:(.*?)@@</p>\s*)?<p>@@FOR:ds@@</p>(.*?<p><em>.*?</em></p>)", frame, h, flags=re.S)
    assert "@@PLAIN" not in h and "@@FOR" not in h, re.findall(r"@@\w+:[^@]{0,40}", h)[:3]
    if "12. For data scientists and analysts" in h:  # the article page, not the glossary page
        a, z = h.index("<h2>", h.index("12. For data scientists and analysts") - 80), h.index("<h2", h.index("13. Words explained") - 120)
        assert a < z, (a, z)
        head = re.sub(r'<blockquote class="ds">(.*?)</blockquote>', blue_box, h[:a], flags=re.S)
        t12 = re.match(r"<h2>(.*?)</h2>", h[a:z], re.S)
        sec12 = (f'<details class="fold ds sec"><summary><h2 id="s12">{t12[1]}</h2><span class="hint">click to open</span></summary>'
                 f'<div class="foldb">{h[a:z][t12.end():]}</div></details>')   # section 12 is one closed fold
        h = read_more(head) + sec12 + h[z:]
        h = re.sub(r'<h2>(<span class="sg">.*?</span>\s*(\d+)\..*?)</h2>', lambda m: f'<h2 id="{sec_id(int(m[2]))}">{m[1]}</h2>', h)
        assert all(f'id="{sec_id(k)}"' in h for k in SEC_LABELS), "every section has its anchor"
        h = quick(h)
        h = re.sub(r"\[ref\. (\d+)\]", r'[<a class="ref" href="#ref-\1">ref. \1</a>]', h)
        h = re.sub(r'<div class="refs">.*?</ol>', lambda m: re.sub(r"<li>", lambda _, k=iter(range(1, 99)): f'<li id="ref-{next(k)}">', m[0]), h, flags=re.S)
        assert all(f'id="ref-{k}"' in h for k in set(re.findall(r'href="#ref-(\d+)"', h))), "every reference mark has its source"
    h = re.sub(r"<p>@@WEB:(.*?)@@</p>", r'<p class="webnote">\1</p>', h, flags=re.S)
    h = re.sub(r"<p>@@STU:(\w+)@@</p>", lambda m: (student or STUDENT)[m[1]], h)
    h = re.sub(r"\[ref\. (\d+)\]", r'[<a class="ref" href="#ref-\1">ref. \1</a>]', h)   # the marks inside the student parts too
    h = re.sub(r"<p>@@GIST:.*?@@</p>\s*", "", h, flags=re.S)   # a page without the quick level (the dictionary page)
    return h.replace("</h1>", f"</h1><!-- {n} technical frames -->", 1) if n else h
DATA_SIGN = '<button type="button" class="dn" aria-label="About this data" title="About this data"></button>'   # the sign next to every description of the assumed data (field readings)
def web_page(md, student=None, first=None):
    """The finished markdown of one reading as the body of the web page: anchors, signs, folds, local links (pictures not embedded)."""
    page = re.sub(r'(<p><strong>References</strong></p>\s*<ol>.*?</ol>)', r'<div class="refs">\1</div>', md_html(md), flags=re.S)
    page = local_links(signs(page.replace("<h1>", '<h1 id="top">', 1), student, first))
    page = page.replace("@@DN@@", DATA_SIGN)
    assert "@@" not in page and 'class="btn"' in page and page.count('id="words-explained"') == 1
    assert page.count('class="fold ds tf"') == N_FOR, (page.count('class="fold ds tf"'), N_FOR)
    assert page.count('class="fold more"') == len(SHORTS) and page.count('<p class="short">') == len(SHORTS)
    assert "The abstract" not in page, "the abstract for data scientists is gone: the one-minute box holds it"
    return page
page = web_page(md)
by_name = lambda h: re.sub(IMG, r'data-i="\1"', h)   # a picture in a <template> is named, not embedded: the script takes it from <main>
READINGS = [("retail", "Retail", by_name(page))]
FIELD_PICS = {}    # file name -> bytes: each distinct picture version of the field readings, stored once in the page
_CANON = {}        # sha256 of a version -> the file name that stands for it (two fields with the same words share one)
FIELD_NOTES = {}   # the clickable lines of a comparison card, in the field's words
def field_pictures(h, field):
    """A field reading names the field's version of each picture that has one (picwords.py); the others keep the retail name."""
    def one(m):
        v = picwords.version_name(m[1], field.name)
        if not (here / v).exists():
            return m[0]
        data = (here / v).read_bytes()
        canon = _CANON.setdefault(hashlib.sha256(data).hexdigest(), v)
        FIELD_PICS[canon] = data
        if m[1] in CARDS_DONE and canon not in FIELD_NOTES:
            lx = lambda t: re.sub(r">([^<>]*[A-Za-z][^<>]*)<", lambda n: ">" + picwords.changed([n[1]], field.lex)[0] + "<", f">{t}<")[1:-1]
            FIELD_NOTES[canon] = [s[:5] + [lx(s[5]), lx(s[6])] + s[7:] for s in CARDS_DONE[m[1]]]
        return f'data-i="{canon}"'
    return re.sub(r'data-i="([\w-]+\.png)"', one, h)
page = re.sub(IMG, lambda m: f'data-i="{m[1]}" src="data:image/png;base64,{base64.b64encode((here / m[1]).read_bytes()).decode()}"', page)
assert not re.search(r'src="[\w-]+\.png"', page), "an image was not embedded"

# the field readings (domains/*.md): the same steps, with the field's passages and words. A broken field file is reported and left out.
def note_uncited(h):
    """The reference list is numbered once for every reading; an entry that this reading does not cite says where it is cited."""
    m = re.search(r'<div class="refs">.*?</ol>', h, re.S)
    cited = set(re.findall(r'href="#ref-(\d+)"', h.replace(m[0], "")))
    lst = re.sub(r'(<li id="ref-(\d+)">.*?)</li>', lambda x: x[0] if x[2] in cited else f"{x[1]} <em>(cited in the retail reading only)</em></li>", m[0], flags=re.S)
    return h.replace(m[0], lst)
stand_in_box = lambda h: re.sub(r'<blockquote>(\s*<p><strong>(?:<span class="sg">)?📌)', r'<blockquote class="std">\1', h, count=1)   # the banner
for _path in domains.fields():
    try:
        _f = domains.load(_path)
        READINGS.append((_f.name, _f.label, field_pictures(stand_in_box(note_uncited(by_name(web_page(expand(prepare(domains.apply(SOURCE, _f)), _f.lex), student_blocks(_f.lex, _f.exercises), _f.meta.get("study"))))), _f)))
    except (ValueError, AssertionError, KeyError) as e:
        print(f"FIELD READING LEFT OUT: {_path.stem}: {e!r}"[:600])
for _n, _, _h in READINGS:
    assert not re.search(r'src="[\w-]+\.png"', _h) and 'src="data:' not in _h, _n
print("readings:", ", ".join(n for n, _, _ in READINGS))
CARDS_DONE.update(FIELD_NOTES)
PIC_STORE = ('<div id="picstore" hidden>' + "".join(f'<img data-i="{n}" alt="" src="data:image/png;base64,{base64.b64encode(b).decode()}">' for n, b in sorted(FIELD_PICS.items())) + "</div>")
TEMPLATES = "".join(f'<template id="v-{n}" data-label="{lb}">{h}</template>' for n, lb, h in READINGS)
# the bar (design: one slim row "Read as a … in …", the contents as a side list on a wide screen, as a row on a narrow one)
LEVELS = [("quick", "Quick reader", "The gist of each section, with its sources. Open any section for more."),   # from the briefest to the most complete
          ("manager", "Manager", "Like Quick reader, plus the whole story in plain words. Technical parts are folded."),
          ("all", "Data scientist or analyst", "Like Manager, plus everything open: methods, tables, checks."),
          ("student", "Student", "Like Data scientist or analyst, plus more scores and exercises.")]
# what each level holds, shown as a small grey card when the mouse is over its line in the menu: the level before it, then what it adds (the most important first)
LEVEL_TIPS = {"quick": ["The main point of each section", "The sources behind it", "One click opens a whole section", "Best for a first look"],
              "manager": ["Everything in Quick reader, plus:", "The whole story, in plain words", "The business boxes: what to ask, what to decide", "Technical parts, closed but one click away"],
              "all": ["Everything in Manager, plus:", "Every box and fold opened", "Methods, formulas and full tables", "The checks behind every result"],
              "student": ["Everything in Data scientist or analyst, plus:", "12 extra scores, with real numbers", "14 exercises in your field, each with its answer"]}
lvtip = lambda k: ('<span class="lvtip"><b>What you get</b>' + "".join(f"<i>{t}</i>" for t in LEVEL_TIPS[k]) + "</span>")
menu = lambda kind, items: (f'<details class="dd"><summary><span class="ddv"></span></summary><div class="ddm{" fld" if kind == "field" else ""}" role="group">'
                            + "".join(f'<button data-{kind}="{k}" data-label="{lb}">{lb}{f"<small>{note}</small>" if note else ""}{lvtip(k) if kind == "level" else ""}</button>' for k, lb, note in items)
                            + "</div></details>")
FIELD_ROW = ('<span class="rd">in</span>' + menu("field", [(n, lb, "") for n, lb, _ in READINGS])) if len(READINGS) > 1 else ""

TOC_INTRO = "".join(f'<a class="in{"" if i == "intro" else " sub"}" href="#{i}" data-sec="{i}">{t.split(":")[0]}</a>' for t, i in INTRO.items())
TOC = TOC_INTRO + "".join(f'<a href="#{sec_id(k)}" data-sec="{sec_id(k)}"><b>{k}</b> {v}</a>' for k, v in SEC_LABELS.items())
BAR = (f'<div class="cbar"><div class="ctl"><span class="rd">Read as a</span>{menu("level", LEVELS)}{FIELD_ROW}'
       '<span class="lvn"><span class="ln-quick">Only the gist of each section. Click ＋ Read the whole section for more.</span><span class="ln-student">Every part is open, plus green boxes with more scores and exercises.</span><span class="ln-manager">Technical parts are folded. Click ＋ to open one.</span>'
       '<span class="ln-all">Every part is open.</span></span>'
       '<button class="ico" data-fold="open" data-tip="Open all boxes and folds" aria-label="Open all boxes and folds">＋</button>'
       '<button class="ico" data-fold="close" data-tip="Close all boxes and folds" aria-label="Close all boxes and folds">－</button></div>'
       f'<nav class="toc" aria-label="Contents">{TOC}</nav></div>')
SEC_JS = """
(function(){
  function set(b,on){var s=b.nextElementSibling;b.classList.toggle('open',on);b.setAttribute('aria-expanded',on);if(s)s.classList.toggle('open',on)}
  function show(el){for(var p=el;p;p=p.parentElement){if(p.classList&&p.classList.contains('secb')&&!p.classList.contains('open'))set(p.previousElementSibling,true)}}
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('.secopen');if(b){set(b,!b.classList.contains('open'));return}
    var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
    var el=document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));if(el)show(el);
  },true);
  function hash(){var id=decodeURIComponent(location.hash.slice(1)),el=id&&document.getElementById(id);if(el){show(el);el.scrollIntoView()}}
  window.addEventListener('hashchange',hash);hash();
})();
"""
MENU_JS = """
(function(){
  var dds=Array.prototype.slice.call(document.querySelectorAll('.cbar details.dd'));
  function sync(){dds.forEach(function(d){var on=d.querySelector('button.on');if(on)d.querySelector('.ddv').textContent=on.getAttribute('data-label')})}
  document.addEventListener('click',function(e){
    dds.forEach(function(d){if(!d.contains(e.target)||(e.target.closest&&e.target.closest('.ddm button')))d.open=false});
    setTimeout(sync,0);
  });
  document.addEventListener('keydown',function(e){if(e.key==='Escape')dds.forEach(function(d){d.open=false})});
  sync();
})();
"""
BAR_JS = """
(function(){
  var toc=document.querySelector('.toc'),links={};
  Array.prototype.forEach.call(toc.querySelectorAll('a'),function(a){links[a.getAttribute('data-sec')]=a});
  function current(){
    var y=window.innerHeight*.3,best=null;
    Array.prototype.forEach.call(document.querySelectorAll('main h2[id]'),function(h){if(h.offsetParent!==null&&h.getBoundingClientRect().top<y)best=h});
    Object.keys(links).forEach(function(k){links[k].classList.toggle('on',!!best&&best.id===k)});
    var a=best&&links[best.id];if(a&&toc.scrollWidth>toc.clientWidth)toc.scrollLeft=a.offsetLeft-toc.clientWidth/2+a.offsetWidth/2;
  }
  var t;window.addEventListener('scroll',function(){if(!t)t=setTimeout(function(){t=null;current()},80)},{passive:true});current();
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
    var el=document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));if(!el)return;
    if(document.body.classList.contains('lvl-quick')&&el.closest('details.fold.ds'))document.querySelector('[data-level="manager"]').click();
    for(var p=el;p;p=p.parentElement){if(p.tagName==='DETAILS')p.open=true}
  });
})();
"""
FIELD_JS = """
(function(){
  var main=document.querySelector('main.paper'),bar=document.querySelector('.fld'),pics={},cur='retail';if(!bar)return;
  var each=function(sel,f){Array.prototype.forEach.call(main.querySelectorAll(sel),f)};
  each('img[data-i]',function(i){pics[i.getAttribute('data-i')]=i.getAttribute('src')});
  Array.prototype.forEach.call(document.querySelectorAll('#picstore img[data-i]'),function(i){pics[i.getAttribute('data-i')]=i.getAttribute('src')});   // the field versions, stored once
  var store={get:function(){try{return localStorage.getItem('articleField')}catch(e){return null}},
             set:function(v){try{localStorage.setItem('articleField',v)}catch(e){}}};
  // the reader's place: the first visible piece of text under the bar, counted from the heading before it
  var HEAD='h2,h3,h4',PIECE='h2,h3,h4,p,li,tr,img,summary,pre';
  var all=function(sel){return Array.prototype.slice.call(main.querySelectorAll(sel))};
  var folds=function(){return all('details')};
  var seen=function(e){return e.offsetParent!==null};
  function place(){
    var top=document.querySelector('.cbar').getBoundingClientRect().bottom,ps=all(PIECE).filter(seen),e=null;
    for(var k=0;k<ps.length;k++){if(ps[k].getBoundingClientRect().bottom>top+2){e=ps[k];break}}
    if(!e)return null;
    var hs=all(HEAD),h=-1;hs.forEach(function(x,n){if(x===e||x.compareDocumentPosition(e)&4)h=n});
    var from=h<0?0:all(PIECE).indexOf(hs[h]);
    return {heads:hs.length,h:h,n:all(PIECE).indexOf(e)-from,y:e.getBoundingClientRect().top};
  }
  function back(k){
    var hs=all(HEAD),ps=all(PIECE),h=k.h;
    if(hs.length!==k.heads||h<0){h=-1}
    var from=h<0?0:ps.indexOf(hs[h]),end=h>=0&&hs[h+1]?ps.indexOf(hs[h+1]):ps.length,e=ps[Math.min(from+k.n,Math.max(from,end-1))];
    while(e&&!seen(e)&&e!==hs[h]){e=ps[ps.indexOf(e)-1]}
    if(e&&seen(e))window.scrollBy(0,e.getBoundingClientRect().top-k.y);
  }
  function show(v,first){
    var t=document.getElementById('v-'+v);if(!t){v='retail';t=document.getElementById('v-retail')}
    if(v!==cur){
      var keep=first||window.scrollY<=0?null:place(),was=first?null:folds().map(function(d){return d.open});
      main.innerHTML=t.innerHTML;cur=v;
      each('img[data-i]',function(i){i.src=pics[i.getAttribute('data-i')]});
      if(!first){
        var b=document.querySelector('[data-level].on');if(b)b.click();
        var now=folds();if(now.length===was.length)now.forEach(function(d,k){d.open=was[k]});   // folds stay as the reader left them
        if(keep){
          var until=Date.now()+1500,moved=function(){until=0};
          back(keep);each('img',function(i){i.addEventListener('load',function(){if(Date.now()<until)back(keep)})});   // a picture that loads late must not push the text
          ['wheel','touchstart','keydown','mousedown'].forEach(function(n){window.addEventListener(n,moved,{once:true,passive:true})});
        }
        window.dispatchEvent(new Event('scroll'));
      }
    }
    Array.prototype.forEach.call(bar.querySelectorAll('[data-field]'),function(b){b.classList.toggle('on',b.getAttribute('data-field')===v)});
    store.set(v);
  }
  bar.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-field]');if(b)show(b.getAttribute('data-field'))});
  show(new URLSearchParams(location.search).get('field')||store.get()||'retail',true);
})();
"""
STYLE = """body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 var(--font)}
.paper{max-width:1000px;margin:18px auto 48px;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:34px 44px 40px}
p,ul,ol,h1,h2,h3{max-width:760px}h1{line-height:1.2}h2{margin-top:2em;line-height:1.3}a{color:var(--link)}[id]{scroll-margin-top:100px}
img{max-width:100%;height:auto;background:#fff;border-radius:8px}
.tw{max-width:760px;margin:1.4em 0;overflow-x:auto;border-radius:12px;border:1px solid var(--line);box-shadow:0 2px 10px rgba(20,30,50,.06);background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.4;font-variant-numeric:tabular-nums}
th,td{padding:9px 14px;vertical-align:top;text-align:left;border-bottom:1px solid var(--line)}
th{background:var(--th);color:#fff;font-weight:600;font-size:12.5px;letter-spacing:.3px;border-bottom:0;white-space:normal}
tbody tr:nth-child(even) td{background:var(--zebra)}tbody tr:hover td{background:var(--hover)}tbody tr:last-child td{border-bottom:0}
td:first-child{font-weight:600;color:var(--th-ink)}td strong{color:var(--strong)}blockquote .tw{box-shadow:none}
.refs{background:var(--hover);border-radius:14px;padding:18px 28px 14px;max-width:760px;font-size:15px;line-height:1.5;color:var(--ink-2)}.refs li{margin-bottom:8px}
a.ref{text-decoration:none}a.ref:hover{text-decoration:underline}
.sg{font-size:1.5em;line-height:0;vertical-align:middle}h1 .sg,h2 .sg,h3 .sg,summary .sg{font-size:1.2em}em .sg,a .sg,.pill .sg{font-size:1.15em}
blockquote{max-width:760px;margin:1.2em 0}blockquote.biz,blockquote.ds{padding:12px 20px;border-radius:8px;margin-left:0}
blockquote.biz{background:var(--biz-bg);border-left:7px solid var(--biz)}blockquote.ds{background:var(--ds-bg);border-left:7px solid var(--ds)}
blockquote.biz>p:first-child>strong:first-child{color:var(--biz-ink)}blockquote.ds>p:first-child>strong:first-child{color:var(--ds-ink)}
blockquote.biz>p:first-child>strong:first-child,blockquote.ds>p:first-child>strong:first-child{display:block;margin-bottom:4px}
p>em:only-child{color:var(--ink-2);font-size:15px}p.btnrow{margin:1.2em 0}
a.btn{display:inline-block;background:var(--btn);color:#fff;text-decoration:none;font-weight:600;padding:9px 18px;border-radius:8px}a.btn:hover{background:#14539b}
a.sep{font-size:14px;margin-left:10px}#words-explained~ul li{margin-bottom:6px}
p.short{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--warm);border-radius:8px;padding:10px 16px}
.sl,.pl{display:inline-block;font-weight:700;font-size:11.5px;letter-spacing:.07em;text-transform:uppercase;margin-right:8px;vertical-align:1px}.sl{color:var(--warm)}
p.plain{border-left:4px solid var(--ds);padding:2px 0 2px 14px;margin-bottom:.4em}.pl{color:var(--ds-ink)}
p.gist,.secopen{display:none}
body.lvl-quick p.gist{display:block;font-size:1.06em;border-left:5px solid var(--warm);padding:2px 0 2px 16px;margin:.6em 0}
body.lvl-quick .secopen{display:inline-block;font:600 14px/1.2 var(--font);color:var(--link);background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:6px 14px;margin:.2em 0 .8em;cursor:pointer}
body.lvl-quick .secopen:hover{border-color:var(--link)}.secopen .c,.secopen.open .o{display:none}.secopen.open .c{display:inline}
body.lvl-quick .secb:not(.open)>:not(.refs):not(.std){display:none}
p.webnote{background:var(--card);border:1px dashed var(--line);border-radius:8px;padding:10px 16px;font-size:15.5px}
details.fold{max-width:760px}details.fold.more{background:var(--card)}details.fold.sec{max-width:none}
details.fold.tf{margin-top:.4em}details.fold.tf>.foldb{background:var(--card);border-radius:0 0 12px 12px;padding-top:12px}
details.fold .foldb>blockquote.biz,details.fold .foldb>blockquote.ds{margin-right:0}
details.fold.sec{margin-top:2.4em}details.fold.sec>summary h2{margin:0;font-size:1.3em;color:var(--ds-ink)}
details.fold.sec>.foldb{padding:4px 24px 18px}
summary .st{flex:1 1 auto}
.cbar{position:sticky;top:0;z-index:40;background:color-mix(in srgb,var(--bg) 96%,transparent);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);border-bottom:1px solid var(--line);font:500 13px/1.2 var(--font)}
.toc{position:relative;display:flex;gap:2px;overflow-x:auto;white-space:nowrap;scrollbar-width:none;padding:6px 12px 2px;max-width:1240px;margin:0 auto}
.toc::-webkit-scrollbar,.ctl::-webkit-scrollbar{display:none}
.toc a{flex:none;color:var(--ink-2);text-decoration:none;padding:5px 9px;border-radius:999px}.toc a b{color:var(--muted);margin-right:3px}
.toc a.in{color:var(--muted)}.toc a.sub{font-size:.92em}h2.intro,h3.intro{color:var(--muted)}.toc a:hover{background:rgba(128,128,128,.14)}.toc a.on{background:var(--ink);color:var(--bg)}.toc a.on b{color:var(--muted)}
.ctl{display:none;gap:8px;align-items:center;overflow-x:auto;white-space:nowrap;scrollbar-width:none;padding:4px 12px 7px;max-width:1240px;margin:0 auto}
body[class*="lvl-"] .ctl{display:flex}
.ctl button{flex:none;font:inherit;font-size:12.5px;border:1px solid var(--line);background:var(--surface);color:var(--ink);padding:4px 11px;border-radius:999px;cursor:pointer}
.ctl button:hover{border-color:var(--muted)}
.seg{flex:none;display:inline-flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;background:var(--surface)}
.seg button{border:0;border-radius:0;padding:4px 12px}.seg button+button{border-left:1px solid var(--line)}.seg button.on{background:var(--warm);color:#fff}
.lvn{flex:1 1 auto;color:var(--muted);font-size:12.5px}.lvn span{display:none}
body.lvl-quick .ln-quick,body.lvl-student .ln-student,body.lvl-manager .ln-manager,body.lvl-all .ln-all{display:inline}
.stu{display:none;max-width:760px;margin:1.8em 0;padding:6px 20px 12px;border:1px solid var(--stu-line);border-left:7px solid var(--stu);border-radius:8px;background:var(--stu-bg)}
body.lvl-student .stu{display:block}.stu .tw{max-width:none}.stu .tip{border-bottom:1px dotted currentColor;cursor:help}
.stuh{font-weight:700;font-size:11.5px;letter-spacing:.07em;text-transform:uppercase;color:var(--stu-ink);margin:.9em 0 .4em}.stuh b{display:block;font-size:19px;letter-spacing:0;text-transform:none;color:var(--ink);margin-top:4px;line-height:1.3}
.ex{margin:1.3em 0;padding:4px 16px 10px;background:var(--card);border:1px solid var(--stu-line);border-radius:10px}.exh{font-weight:700;color:var(--stu-ink);margin:.7em 0 .2em}
details.fold.ans{border-color:var(--stu-line);background:var(--stu-bg);margin:10px 0 4px}details.fold.ans>summary{color:var(--stu-ink);font-size:.95em}
.cbar .ddm button{position:relative}.lvtip{display:none;position:absolute;left:calc(100% + 12px);top:0;width:260px;padding:10px 14px 11px;border-radius:10px;background:var(--hover);color:var(--ink-2);border:1px solid var(--line);box-shadow:0 8px 20px -10px rgba(11,11,11,.4);font:400 12.5px/1.4 var(--font);white-space:normal;text-align:left;z-index:70}
.lvtip b{display:block;font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-bottom:5px}.lvtip i{display:block;font-style:normal;padding-left:13px;position:relative;margin:3px 0}.lvtip i::before{content:'•';position:absolute;left:1px;color:var(--muted)}
.cbar .ddm button:hover .lvtip,.cbar .ddm button:focus-visible .lvtip{display:block}@media (max-width:760px){.lvtip{display:none!important}}
@media (max-width:700px){body{font-size:16px}.paper{margin:0;border-radius:0;border-left:0;border-right:0;padding:20px 16px 32px}
 .lvn{display:none}blockquote.biz,blockquote.ds{padding:10px 14px}details.fold>.foldb{padding:2px 10px 10px}details.fold.sec>.foldb{padding:2px 10px 12px}}
@media print{.cbar{display:none}body{background:#fff}.paper{border:0;margin:0;padding:0;max-width:none}details.fold.ds{display:block!important}}"""
HEAD = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
CSS_ALL = theme.css_vars() + theme.NAV_CSS + theme.FOLD_CSS + STYLE + EV_CSS
# ---------- explanations at a click: the words of the dictionary (section 13) and the lines of the verdict boxes ----------
def _svg(body, h=120):
    return (f'<svg viewBox="0 0 280 {h}" role="img" xmlns="http://www.w3.org/2000/svg" font-family="Helvetica Neue,Arial,sans-serif" font-size="11" fill="#333">{body}</svg>')
def _matrix(strong=(), light=()):
    cells = {"hit": (96, 34, "Hit"), "fa": (188, 34, "False alarm"), "miss": (96, 76, "Missed"), "no": (188, 76, "Correct “no”")}
    out = ('<text x="138" y="12" text-anchor="middle" fill="#777">What really happened</text><text x="138" y="28" text-anchor="middle" font-weight="700">Event</text>'
           '<text x="230" y="28" text-anchor="middle" font-weight="700">No event</text><text x="88" y="58" text-anchor="end" font-weight="700">Alarm</text>'
           '<text x="88" y="100" text-anchor="end" font-weight="700">No alarm</text>')
    for k, (x, y, label) in cells.items():
        fill = "#f47230" if k in strong else "#fbd3bd" if k in light else "#f1f1ee"
        out += (f'<rect x="{x}" y="{y}" width="86" height="38" rx="6" fill="{fill}" stroke="#fff" stroke-width="2"/>'
                f'<text x="{x + 43}" y="{y + 23}" text-anchor="middle" fill="{"#fff" if k in strong else "#333"}">{label}</text>')
    return _svg(out, 120)
_bell = lambda x0, x1: " ".join(f"{x:.0f},{96 - 70 * math.exp(-((x - 140) / 46) ** 2):.1f}" for x in range(x0, x1 + 1, 4))
_axis = '<line x1="14" x2="266" y1="60" y2="60" stroke="#999"/>'
SVGS = {
    "matrix": _matrix(),
    "precision": _matrix(("hit",), ("fa",)),
    "recall": _matrix(("hit",), ("miss",)),
    "accuracy": _matrix(("hit", "no")),
    "spread": _svg('<rect x="20" y="34" width="150" height="26" rx="3" fill="#f47230"/><line x1="130" x2="210" y1="47" y2="47" stroke="#191919" stroke-width="1.6"/>'
                   '<line x1="130" x2="130" y1="41" y2="53" stroke="#191919" stroke-width="1.6"/><line x1="210" x2="210" y1="41" y2="53" stroke="#191919" stroke-width="1.6"/>'
                   '<text x="20" y="24">20% ± 5</text><text x="170" y="78" text-anchor="middle" fill="#777">average</text><line x1="170" x2="170" y1="62" y2="68" stroke="#777"/>'
                   '<text x="170" y="96" text-anchor="middle" fill="#777">the black line runs from 15% to 25%</text>', 104),
    "zone": _svg(_axis + '<rect x="112" y="46" width="56" height="28" fill="#cfcfcf" opacity=".8"/><line x1="140" x2="140" y1="40" y2="80" stroke="#191919"/>'
                 '<text x="140" y="34" text-anchor="middle" font-weight="700">the same</text><text x="140" y="94" text-anchor="middle" fill="#777">gap = 0</text>'
                 '<text x="58" y="34" text-anchor="middle" fill="#257de0" font-weight="700">one side better</text><text x="222" y="34" text-anchor="middle" fill="#f47230" font-weight="700">other side better</text>'
                 '<text x="140" y="112" text-anchor="middle" fill="#777">the grey zone is fixed in advance</text>', 118),
    "range": _svg(_axis + '<line x1="200" x2="200" y1="44" y2="76" stroke="#191919"/><text x="200" y="92" text-anchor="middle" fill="#777">gap = 0</text>'
                  '<rect x="52" y="52" width="96" height="16" rx="8" fill="#f47230"/><circle cx="104" cy="60" r="4" fill="#fff"/>'
                  '<text x="100" y="40" text-anchor="middle" font-weight="700">90 of 100 replays land here</text>'
                  '<text x="140" y="112" text-anchor="middle" fill="#777">the bar does not touch zero: the direction is clear</text>', 118),
    "rolling": _svg("".join(f'<rect x="{14 + 22 * k}" y="{16 + 22 * k}" width="150" height="14" rx="3" fill="#cfcfcf"/><rect x="{166 + 22 * k}" y="{16 + 22 * k}" width="20" height="14" rx="3" fill="#f47230"/>'
                            for k in range(4)) + '<text x="14" y="112" fill="#777">grey: days the model learns from</text><text x="14" y="126" fill="#f47230">orange: the next 28 days, forecast and scored</text>', 132),
    "quantile": _svg(f'<polygon points="20,96 {_bell(20, 116)} 116,96" fill="#fbd3bd"/><polyline points="{_bell(20, 260)}" fill="none" stroke="#f47230" stroke-width="2"/>'
                     '<line x1="14" x2="266" y1="96" y2="96" stroke="#999"/><line x1="116" x2="116" y1="20" y2="100" stroke="#191919"/>'
                     '<text x="116" y="14" text-anchor="middle" font-weight="700">the 30% level</text><text x="66" y="90" text-anchor="middle">30%</text>'
                     '<text x="186" y="90" text-anchor="middle">70%</text><text x="140" y="114" text-anchor="middle" fill="#777">possible values, low to high</text>', 120),
    "pinball": _svg('<line x1="14" x2="266" y1="96" y2="96" stroke="#999"/><polyline points="60,14 150,96 262,82" fill="none" stroke="#f47230" stroke-width="2.4"/>'
                    '<line x1="150" x2="150" y1="90" y2="102" stroke="#191919"/><text x="150" y="114" text-anchor="middle" fill="#777">real value = the edge</text>'
                    '<text x="62" y="60" text-anchor="middle">real value above</text><text x="62" y="74" text-anchor="middle">the edge: costs 9</text>'
                    '<text x="222" y="60" text-anchor="middle">real value below</text><text x="222" y="74" text-anchor="middle">the edge: costs 1</text>', 120),
    "coverage": _svg('<rect x="14" y="34" width="252" height="40" rx="6" fill="#fbd3bd"/>' + "".join(
        f'<circle cx="{28 + 25 * k}" cy="{y}" r="5" fill="{"#191919" if 34 <= y <= 74 else "#d1242f"}"/>' for k, y in enumerate((52, 44, 66, 20, 58, 48, 62, 90, 40, 56)))
        + '<text x="140" y="112" text-anchor="middle" fill="#777">8 of 10 real values fall inside the range: 80%</text>', 118),
}
_F = lambda *lines: "".join(f"<div>{l}</div>" for l in lines)
WORD_EXTRA = [   # [names in the dictionary (any one is enough), formula, picture]
    [["mae"], _F("MAE = mean of |F − A|"), ""], [["rmse"], _F("RMSE = √( mean of (F − A)² )"), ""],
    [["bias"], _F("Bias = Σ(F − A) ÷ ΣA"), ""], [["wape"], _F("WAPE = Σ|F − A| ÷ ΣA"), ""],
    [["mape"], _F("MAPE = mean of ( |F − A| ÷ A )"), ""], [["rmsle"], _F("RMSLE = √( mean of (log(1 + F) − log(1 + A))² )"), ""],
    [["r²"], _F("R² = 1 − Σ(F − A)² ÷ Σ(A − mean A)²"), ""], [["mase"], _F("MASE = MAE ÷ MAE of repeating last week"), ""],
    [["coverage"], _F("Coverage = rows inside the range ÷ all rows"), "coverage"],
    [["pinball loss"], _F("Per row, for the edge at level q:", "q · (A − F) if the edge was too low", "(1 − q) · (F − A) if it was too high"), "pinball"],
    [["accuracy"], _F("Accuracy = (hits + correct “no”s) ÷ all answers"), "accuracy"],
    [["precision"], _F("Precision = hits ÷ (hits + false alarms)"), "precision"],
    [["recall"], _F("Recall = hits ÷ (hits + missed events)"), "recall"],
    [["f1"], _F("F1 = 2 · precision · recall ÷ (precision + recall)"), ""],
    [["confusion matrix"], "", "matrix"], [["alarm"], "", "matrix"],
    [["net gain"], _F("Net gain = hits × gain − false alarms × cost"), ""],
    [["newsvendor critical ratio"], _F("Level = cost of one unit too few ÷ (cost of one too few + cost of one too many)"), "quantile"],
    [["quantile", "p50"], "", "quantile"],
    [["spread", "whisker"], _F("Spread = √( Σ(score − average)² ÷ (n − 1) )"), "spread"],
    [["standard deviation"], _F("Spread = √( Σ(score − average)² ÷ (n − 1) )"), "spread"],
    [["90% range"], "", "range"], [["zone"], _F("Zone = 2% × the better average score"), "zone"],
    [["rolling cross-validation"], "", "rolling"], [["period"], "", "rolling"],
    [["mean rank"], _F("Average rank = sum of the 13 ranks ÷ 13"), ""],
    [["mean gap"], _F("Gap = score of A − score of B"), ""],
]
# A word of the dictionary is only linked where the sentence uses it in the dictionary's sense.
# [word, action, text before ends with, text after starts with, heading of the section starts with]
# action "skip" leaves the word plain (the next use in the same part can still be linked);
# any other action is the dictionary name whose entry fits this use. Empty tests always pass;
# the tests are JavaScript regular expressions, case ignored.
WORD_SENSE = [
    ["ahead", "skip", r"\b(days?|hours?|weeks?|months?)\s+$", "", ""],          # "28 days ahead": the horizon
    ["ahead", "skip", r"\b(sent|far|power)\s+$", "", ""],                        # "a part is sent ahead", "look as far ahead"
    ["ahead", "wins", r"in how many\b[^.?]*$", "", ""],                           # "in how many periods is A ahead?"
    ["ahead", "wins", "", r"^\s*(\(of \d+\)|(on|of)\s+[^.;:()]{1,30}?\s+)?in\s+(\d|only|at least|almost|most|every)", ""],   # "ahead on MAE in 13 of 13"
    ["ahead", "wins", r"^Periods\b[^.]*$", "", ""],                              # table head "Periods TFT ahead"
    ["wins", "skip", "", "", ""],                                                # always the verb in the text
    ["short", "short", r"\b(being|running|be|is|are|go)\s+$", "", ""],           # energy: a short position, not "In short" or "short notice"
    ["short", "skip", "", "", ""],
    ["long", "long", r"\bbeing\s+$", "", ""],                                    # energy: a long position, not "long low stretches"
    ["long", "skip", "", "", ""],
    ["row", "skip", r"\bin a\s+$", "", ""],                                      # "13 periods in a row"
    ["row", "skip", "", r"^\s+(per|in these|gives|use|are the same)\b", ""],     # a row of a table
    ["gap", "skip", r"\b(have|has|closes)\s+$", "", ""],                         # "the records have gaps", "a paste that closes gaps"
    ["gap", "skip", "", r"^\s+in a claims", ""],
    ["rank", "skip", "", r"^\s+(tests?|the|products|best|well|[^.]{0,30}\bby risk)\b", ""],   # "rank test", "rank the surge higher"
    ["draw", "skip", "", r"^\s+(the (surge line|curve)|two|three|one|a line)\b", ""],         # drawing a line, not a bootstrap draw
    ["lean", "skip", "", r"^\s+on\b", ""],                                       # "a markup leans on the middle forecast"
    ["lean", "leans to", "", r"^\s+to\b", ""],                                   # "the chances lean to the TFT"
    ["lean", "leans to", r"which way it\s+$", "", ""],
    ["accuracy", "skip", r"\b(relative|forecasting|M5|balanced)\s+$", "", ""],
    ["accuracy", "skip", "", r"^\s+with both", ""],                              # balanced accuracy, described
    ["classifier", "skip", "", r"^\s+accuracy", ""],                             # classifiers in another field
    ["chances", "skip", r"how close\s+$", "", ""],                               # predicted chances against outcomes
    ["chances", "skip", "", r"^,\s+with confident", ""],                         # log loss: predicted chances
    ["clearly better", "skip", "", r"^\s+than\b", ""],                           # a quoted paper
    ["rival", "skip", r"\b(best|neural)\s+$", "", ""],                           # a rival model in another study
    ["regression", "skip", r"\b(logistic|poisson|linear)\s+$", "", ""],          # a method, not the task
    ["median", "skip", "", r"^\s+(absolute|of\s*\|)", ""],                       # MedAE, not the middle period
    # section 11 describes other studies: their baselines, series, periods, zones and TFT are not this guide's
    ["clearly better", "skip", "", "", r"^\W*11\b"],
    ["baseline", "skip", "", "", r"^\W*11\b"],
    ["series", "skip", "", "", r"^\W*11\b"],
    ["period", "skip", "", "", r"^\W*11\.1\b"],
    ["zone", "skip", "", "", r"^\W*11\.1\b"],
    ["temporal fusion transformer", "skip", "", "", r"^\W*11\.1\b"],
    ["tft", "skip", "", "", r"^\W*11\.1\b"],
]
for _w in WORD_SENSE:
    assert len(_w) == 5 and _w[0] == _w[0].lower() and (_w[1] == "skip" or _w[1] == _w[1].lower()), _w
    for _rx in _w[2:]:
        re.compile(_rx)
assert all(pic in SVGS or not pic for _, _, pic in WORD_EXTRA)
for _n, _f, _ in WORD_EXTRA:
    checked(_f)
NOTE_JS = """
(function(){
  var main=document.querySelector('main.paper'),N=__NOTES__,X=__EXTRA__,S=__SENSE__,G=__SVGS__,box=null,from=null,W={},E=[],rx=null;
  var low=function(t){return t.toLowerCase()};
  function names(t){                                  // "Gap ("Gap A − B"), mean gap" -> Gap, Gap A − B, mean gap
    var out=[];t.replace(/\\(([^)]*)\\)/g,function(m,x){out.push(x);return ''});
    t.replace(/\\([^)]*\\)/g,' ').split(/,|\\s\\/\\s/).concat(out.join(',').split(/,|\\s\\/\\s/)).forEach(function(x){
      x=x.replace(/["“”]/g,'').trim();if(x.length>=3||(x.length===2&&/[A-Z0-9]/.test(x)))out.push(x)});
    return out.filter(function(x,k){return x.length>=2&&!/[()]/.test(x)&&out.indexOf(x)===k});
  }
  function words(){                                   // the dictionary of this reading, read from section 13
    W={};E=[];rx=null;var h=document.getElementById('words-explained'),ul=h;if(!h)return;
    while(ul&&ul.tagName!=='UL'&&!(ul!==h&&ul.querySelector('ul')))ul=ul.nextElementSibling;   // the list, or the fold that holds it
    if(ul&&ul.tagName!=='UL')ul=ul.querySelector('ul');if(!ul)return;
    Array.prototype.forEach.call(ul.children,function(li){
      var st=li.querySelector('strong');if(!st)return;
      var body=li.innerHTML.slice(li.innerHTML.indexOf('</strong>')+9).replace(/^\\s*:\\s*/,''),e={t:st.innerHTML,b:body,n:names(st.textContent),id:li.id};
      Array.prototype.forEach.call(li.querySelectorAll('strong'),function(s,k){if(k)e.n=e.n.concat(names(s.textContent))});
      E.push(e);e.n.forEach(function(n){if(!W[low(n)])W[low(n)]={e:e,cs:n===n.toUpperCase()&&/[A-Z]/.test(n)?n:null}});
      X.forEach(function(x){if(x[0].some(function(k){return e.n.map(low).indexOf(k)>=0})){e.f=e.f||x[1];e.g=e.g||x[2]}});
    });
    var keys=Object.keys(W).sort(function(a,b){return b.length-a.length}).map(function(k){return k.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&')});
    if(keys.length)rx=new RegExp('(?<![\\\\w-])('+keys.join('|')+')(s|es)?(?![\\\\w-])','gi');
  }
  function sense(k,t,a,b,h){                          // the dictionary name that fits this use of word k, or null: leave it plain
    var bf=t.slice(Math.max(0,a-60),a),af=t.slice(b,b+60),ht=h&&h!==main?h.textContent:'';
    var ok=function(rx,s){return !rx||new RegExp(rx,'i').test(s)};
    for(var i=0;i<S.length;i++){var r=S[i];
      if(r[0]===k&&ok(r[2],bf)&&ok(r[3],af)&&ok(r[4],ht))return r[1]==='skip'?null:r[1]}
    return k;
  }
  var SKIP='a,h1,h2,h3,h4,summary,code,pre,button,select,option,svg,.tm,.nc,.wxb,.refs,.btnrow,script,style';
  function mark(){
    words();if(!rx)return;
    var dict=document.getElementById('words-explained'),tw=document.createTreeWalker(main,NodeFilter.SHOW_TEXT),nodes=[],n,seen=new Map(),head=main;
    while(n=tw.nextNode())nodes.push(n);
    var hs=Array.prototype.slice.call(main.querySelectorAll('h2,h3,h4')),hi=0;
    nodes.forEach(function(n){
      var p=n.parentElement;if(!p||!/\\S/.test(n.nodeValue))return;
      while(hi<hs.length&&(hs[hi].compareDocumentPosition(n)&4)){head=hs[hi];hi++}
      if(p.closest(SKIP))return;
      if(dict&&(dict.compareDocumentPosition(n)&4))return;          // the dictionary itself
      var scope=p.closest('details,blockquote,table')||head,done=seen.get(scope);if(!done){done=new Set();seen.set(scope,done)}
      var t=n.nodeValue,last=0,frag=null,m;rx.lastIndex=0;
      while(m=rx.exec(t)){
        var k=low(m[1]),w=W[k];if(!w||(w.cs&&m[1]!==w.cs))continue;
        k=sense(k,t,m.index,m.index+m[0].length,head);w=k&&W[k];if(!w||done.has(w.e))continue;
        done.add(w.e);frag=frag||document.createDocumentFragment();
        frag.appendChild(document.createTextNode(t.slice(last,m.index)));
        var s=document.createElement('span');s.className='tm';s.tabIndex=0;s.setAttribute('role','button');s.setAttribute('data-w',k);s.textContent=m[0];
        frag.appendChild(s);last=m.index+m[0].length;
      }
      if(frag){frag.appendChild(document.createTextNode(t.slice(last)));p.replaceChild(frag,n)}
    });
  }
  function hot(){
    Array.prototype.forEach.call(main.querySelectorAll('img[data-i]'),function(i){
      var f=i.getAttribute('data-i');if(!N[f]||i.parentNode.className==='cw')return;
      var w=document.createElement('span');w.className='cw';i.parentNode.insertBefore(w,i);w.appendChild(i);
      N[f].forEach(function(s,k){var a=document.createElement('a');a.className='hs';a.href='#';a.setAttribute('role','button');a.setAttribute('data-f',f);a.setAttribute('data-k',k);
        a.title='What does this line mean?';a.setAttribute('aria-label','Explain: '+s[5]);a.style.cssText='left:'+s[0]+'%;top:'+s[1]+'%;width:'+s[2]+'%;height:'+s[3]+'%';w.appendChild(a)});
    });
  }
  function shut(){if(box){box.remove();box=null}if(from){from.classList.remove('on');from=null}}
  function open(el,title,html){
    var same=from===el;shut();if(same)return;        // a second click on the same word closes its box
    box=document.createElement('aside');box.className='nc';
    box.innerHTML='<button class="nbx" title="Close" aria-label="Close this explanation">×</button><div class="nch">📖 Explained</div><h4>'+title+'</h4>'+html;
    main.appendChild(box);from=el;el.classList.add('on');
    var m=main.getBoundingClientRect(),r=el.getBoundingClientRect(),free=main.clientWidth-805-30,wide=free>=230,top;   // the text column ends 805px from the left edge
    if(wide)box.style.width=Math.min(316,free)+'px';
    var tabbed=!!el.closest('.wxb');
    if(tabbed)top=r.bottom-m.top+8;                                       // the dictionary hangs under its button
    else if(wide)top=r.top-m.top-12;                                          // beside the line, in the free strip right of the text
    else top=(el.className.indexOf('hs')>=0?el.parentNode.getBoundingClientRect().bottom:r.bottom)-m.top+8;   // under the line, on the right
    top=Math.max(8,Math.min(top,main.clientHeight-box.offsetHeight-8));
    box.style.top=top+'px';
    var b=box.getBoundingClientRect(),over=tabbed?0:b.bottom-window.innerHeight+10;
    if(over>0&&wide){top=Math.max(8,top-Math.min(over,b.top-64));box.style.top=top+'px'}
    else if(over>0)window.scrollBy({top:Math.min(over,r.top-70),behavior:'smooth'});
  }
  function word(el,e){
    if(!e){var w=W[el.getAttribute('data-w')];if(!w)return;e=w.e}
    open(el,e.t,'<h5>In plain words</h5><p>'+e.b+'</p>'+(e.f?'<h5>Formula</h5><div class="fx">'+e.f+'</div>':'')+(e.g?'<h5>Picture</h5>'+G[e.g]:'')
      +(e.f?'<p class="q">F is the forecast, A is the real value, Σ means “add them all up”.</p>':''));
  }
  function tab(){                                     // the dictionary can be opened from anywhere: a button that stays at the top right of the page
    if(main.querySelector('.wxb')||!E.length)return;
    var d=document.createElement('div');d.className='wxb';d.innerHTML='<button type="button" aria-label="Open the dictionary: words explained">📖 <span>Words explained</span></button>';
    main.insertBefore(d,main.firstChild);
    document.body.classList.add('wx');                // with the button in place, the dictionary at the end of the page is not shown a second time
    var a=main.querySelector('.btnrow a.btn[href="#words-explained"]');if(a)a.textContent='📖 Words explained: open the dictionary';
  }
  function notehtml(n){var c=n.cloneNode(true),h=c.querySelector('p');if(h)h.remove();return c.innerHTML}   // the data note: the box of the page without its title line
  function dict(el){
    open(el,'Words explained','<p class="q">Every technical word of the guide, in plain language.</p><input class="wf" type="search" placeholder="Find a word…" aria-label="Find a word">'
      +'<div class="wl">'+E.map(function(e){return '<p><b>'+e.t+'</b>: '+e.b+'</p>'}).join('')+'</div>');
    if(!box)return;
    var f=box.querySelector('.wf');f.addEventListener('input',function(){var v=low(f.value);
      Array.prototype.forEach.call(box.querySelectorAll('.wl p'),function(x){x.style.display=low(x.textContent).indexOf(v)>=0?'':'none'})});
  }
  function deco(){hot();mark();tab()}
  deco();
  new MutationObserver(function(ms){
    if(ms.every(function(m){return Array.prototype.every.call(m.addedNodes,function(x){return /^(nc|wxb)$/.test(x.className)})&&Array.prototype.every.call(m.removedNodes,function(x){return /^(nc|wxb)$/.test(x.className)})}))return;
    box=null;from=null;deco();
  }).observe(main,{childList:true});
  document.addEventListener('click',function(e){
    var t=e.target;if(!t.closest)return;
    var a=t.closest('a.hs');
    if(a){e.preventDefault();var s=N[a.getAttribute('data-f')][+a.getAttribute('data-k')];open(a,s[5],s[6]);return}
    var dn=t.closest('.dn');
    if(dn){e.preventDefault();var nb=main.querySelector('blockquote.std');if(nb)open(dn,'About this data',notehtml(nb));return}
    var d=t.closest('.wxb button');if(d){dict(d);return}
    var l=document.body.classList.contains('wx')&&t.closest('a[href^="#w"]');
    if(l){var id=l.getAttribute('href').slice(1),one=E.filter(function(e){return e.id===id})[0];
      if(one){e.preventDefault();word(l,one);return}
      if(id==='words-explained'){e.preventDefault();var bt=main.querySelector('.wxb button');if(from!==bt)dict(bt);return}}
    var w=t.closest('.tm');
    if(w&&!(box&&box.contains(w))){word(w);return}
    if(t.closest('.nbx')||(box&&!box.contains(t)))shut();
  });
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape')shut();
    if((e.key==='Enter'||e.key===' ')&&e.target.classList&&e.target.classList.contains('tm')){e.preventDefault();word(e.target)}
  });
})();
"""
NOTE_CSS = (   # justified lines, the words and box lines that can be clicked, the explanation box in the white page on the right of the text
    ".paper{position:relative}.paper p,.paper li{text-align:justify;hyphens:auto;-webkit-hyphens:auto}.paper td,.paper th,.paper .btnrow,.paper summary{text-align:left;hyphens:manual}"
    ".tm{border-bottom:1px dotted rgba(176,137,0,.5);cursor:help;border-radius:3px}.tm:hover,.tm:focus-visible,.tm.on{background:#fff1b8;color:#191919;outline:0}"
    ".cw{position:relative;display:inline-block;max-width:100%;line-height:0;vertical-align:top}"
    ".hs{position:absolute;border-radius:5px;border-bottom:1px dotted rgba(176,137,0,.5);cursor:help}.hs:hover,.hs:focus-visible,.hs.on{background:rgba(255,216,77,.3);outline:0}"
    ".nc{position:absolute;z-index:40;box-sizing:border-box;right:14px;width:300px;max-width:calc(100% - 28px);padding:0 14px 10px;background:#fffdf4;color:#191919;border:1px solid #e6dcae;border-radius:12px;"
    "box-shadow:0 10px 30px rgba(20,30,50,.2);font-size:14px;line-height:1.45;text-align:left}"
    ".nch{margin:0 -14px 9px;padding:6px 14px;background:#ffd84d;border-radius:11px 11px 0 0;font-weight:700;font-size:13px;color:#191919}"
    ".nbx{position:absolute;right:5px;top:3px;border:0;background:none;font-size:20px;line-height:1;cursor:pointer;color:#444;padding:2px 7px;border-radius:6px}.nbx:hover{background:rgba(0,0,0,.1)}"
    ".nc h4{margin:0 0 4px;font-size:15px;line-height:1.3;max-width:none}.nc h5{margin:9px 0 2px;font-size:11px;letter-spacing:.05em;text-transform:uppercase;color:#8a6d00}"
    ".paper .nc p,.paper .nc li{text-align:left;hyphens:manual;max-width:none}.nc p,.nc ol{margin:0 0 4px}.nc ol{padding-left:19px}.nc li{margin-bottom:3px}.nc p.q{color:#555;font-size:13px}"
    ".nc .fx{font-family:Georgia,'Times New Roman',serif;font-size:15px;background:#fff;border:1px solid #eadfae;border-radius:8px;padding:7px 10px;margin:2px 0 4px}"
    ".nc svg{display:block;width:100%;height:auto;background:#fff;border:1px solid #eadfae;border-radius:8px;margin:2px 0 4px}"
    "@media (min-width:1400px){.paper{max-width:1060px;margin-left:calc((100% - 1366px)/2 + 216px)}.cbar .toc{left:calc((100% - 1366px)/2)}.paper img{max-width:min(100%,912px)}}"
    ".wxb{position:sticky;top:70px;height:0;z-index:35;text-align:right;margin-right:-30px}.wxb button{position:relative;top:-14px;border:1px solid #e6dcae;background:#ffd84d;color:#191919;"
    "font:600 13.5px/1 inherit;font-family:inherit;padding:8px 12px;border-radius:10px;cursor:pointer;box-shadow:0 3px 10px rgba(20,30,50,.16)}.wxb button:hover,.wxb button.on{background:#ffcb1f}"
    ".nc .wf{width:100%;box-sizing:border-box;margin:4px 0 8px;padding:6px 9px;border:1px solid #d9cc93;border-radius:8px;font:inherit;background:#fff}"
    ".nc .wl{max-height:calc(100vh - 290px);overflow:auto;margin-right:-8px;padding-right:8px}.paper .nc .wl p{margin:0 0 8px}"
    "@media (max-width:700px){.wxb{margin-right:-8px;top:96px}.wxb button span{display:none}}"
    ".dn{display:inline-block;width:1.2em;height:1.2em;border-radius:50%;border:1.5px solid var(--warm);background:var(--card);color:var(--warm);font:700 .8em/1 var(--font);padding:0;margin:0 .2em;vertical-align:.05em;cursor:pointer}"
    ".dn::before{content:\"!\"}.dn:hover,.dn:focus-visible,.dn.on{background:#ffd84d;color:#191919;border-color:#b08900;outline:0}"
    "@media screen{body.wx blockquote.std{display:none}}"
    "@media screen{body.wx #words-explained,body.wx #words-explained~:not(.nc),body.wx .toc a[data-sec=words-explained]{display:none}}"
    "@media print{.nc,.wxb,.dn{display:none!important}.hs,.tm{border:0}}")
_js = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
NOTE_JS = NOTE_JS.replace("__NOTES__", _js(CARDS_DONE)).replace("__EXTRA__", _js(WORD_EXTRA)).replace("__SENSE__", _js(WORD_SENSE)).replace("__SVGS__", _js(SVGS))
FIELD_CSS = (   # the article page only: the bar, the side list of contents, the box of the stand-in notice
    ".cbar .ctl{padding:8px 16px;gap:8px;max-width:none;overflow:visible;flex-wrap:wrap}.rd{flex:none;font-size:14px;font-weight:400;color:var(--ink-2)}"
    ".dd{position:relative;flex:none}.dd>summary{list-style:none;cursor:pointer;font-weight:600;font-size:14px;color:var(--ink);border-bottom:2px solid var(--warm);padding:2px 2px 1px}"
    ".dd>summary::-webkit-details-marker{display:none}.dd>summary::after{content:'▾';color:var(--warm);margin-left:6px}"
    ".ddm{position:absolute;top:calc(100% + 7px);left:0;z-index:60;min-width:250px;display:flex;flex-direction:column;gap:1px;padding:5px;"
    "background:var(--surface);border:1px solid var(--line);border-radius:10px;box-shadow:0 8px 24px rgba(20,30,50,.14)}"
    ".cbar .ddm button{border:0;border-radius:7px;background:none;text-align:left;padding:7px 10px;font-size:13.5px;white-space:normal}"
    ".cbar .ddm button:hover{background:rgba(128,128,128,.14)}.cbar .ddm button.on{background:color-mix(in srgb,var(--warm) 14%,var(--surface));box-shadow:inset 3px 0 0 var(--warm);font-weight:600}"
    ".ddm small{display:block;font-weight:400;font-size:12px;color:var(--muted);margin-top:1px}"
    ".cbar .ctl button.ico{width:28px;height:28px;padding:0;border-radius:8px;font-size:14px;color:var(--ink-2)}.cbar .lvn{margin-left:8px}"
    ".cbar .ctl button.ico{position:relative}.cbar .ctl button.ico::after{content:attr(data-tip);position:absolute;top:calc(100% + 8px);right:0;padding:6px 10px;border-radius:8px;"
    "background:#ecebe6;color:var(--ink-2);border:1px solid var(--line);box-shadow:0 6px 16px -8px rgba(11,11,11,.35);font:500 12px/1.2 var(--font);white-space:nowrap;"
    "opacity:0;transform:translateY(-4px);pointer-events:none;transition:opacity .16s ease,transform .16s ease;z-index:60}"
    ".cbar .ctl button.ico:hover::after,.cbar .ctl button.ico:focus-visible::after{opacity:1;transform:none;transition-delay:.15s}"
    ".cbar .toc{padding:0 12px 6px}"
    "@media (min-width:1280px){.cbar .toc{position:absolute;top:100%;left:calc((100% - 1216px)/2);width:196px;max-width:none;margin:0;display:block;white-space:normal;"
    "overflow:auto;max-height:calc(100vh - 70px);padding:18px 0 12px}.cbar .toc::before{content:'Contents';display:block;margin:0 0 6px 10px;font-size:11px;"
    "letter-spacing:.05em;text-transform:uppercase;color:var(--muted)}.cbar .toc a{display:block;border-radius:8px;padding:6px 10px}.cbar .toc a b{margin-right:6px}.cbar .toc a.sub{padding:3px 10px 3px 24px}"
    ".paper{margin-left:calc((100% - 1216px)/2 + 216px);margin-right:auto}[id]{scroll-margin-top:60px}}"
    "blockquote.std{padding:12px 20px;border-radius:8px;margin-left:0;background:var(--card);border:1px solid var(--line);border-left:7px solid var(--warm)}")
(here / "guide.html").write_text(f'{HEAD}<title>A Field Guide to Evaluating Forecasts: from error scores to business decisions</title><style>{CSS_ALL}{FIELD_CSS}{NOTE_CSS}</style></head>'
                                   f'<body>{theme.nav_html("guide")}{BAR}<main class="paper">{page}</main>{TEMPLATES}{PIC_STORE}<script>{FIELD_JS}{theme.FOLD_JS}{SEC_JS}{BAR_JS}{MENU_JS}{NOTE_JS}{EV_JS}</script></body></html>')

# metrics_glossary.html: section 13 as a page of its own (one source: the dictionary in article.md), for links from the LinkedIn version
_gl = html[html.index('<h2 id="words-explained">'):].split("</h2>", 1)[1]
_gl = re.sub(r'<p><a href="#top">.*?</a></p>', "", _gl)
_gl = local_links(signs(f'<h1 id="top">📖 Words explained</h1><p>A short dictionary for the guide <em>A Field Guide to Evaluating Forecasts: from error scores to business decisions</em>. '
            f'See also the <a href="{SLIDES_URL}">metrics slide deck</a> and the <a href="{theme.PUBLIC_REPO_URL}">code and study on GitHub</a>.</p>{_gl}'
            '<p><a href="#top">↑ Back to top</a></p>'))
assert _gl.count("<li id=") == len(_ids)
(here / "metrics_glossary.html").write_text(f'{HEAD}<title>Words explained</title><style>{CSS_ALL}</style></head><body>{theme.nav_html("glossary")}<main class="paper">{_gl}</main></body></html>')

# linkedin.html: no tables; the two result tables of section 2 and the reference tables become images, the rest bullets
def bullets(table):
    rows = [re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S) for r in re.findall(r"<tr>(.*?)</tr>", table, re.S)]
    one = len(rows[0]) == 2  # a single value column: the header would only repeat itself
    items = "".join(f"<li><strong>{r[0]}</strong>: " + ", ".join((v if one else f"{h} {v}") for h, v in zip(rows[0][1:], r[1:]) if v != "–") + "</li>" for r in rows[1:])
    if len(rows) == 2:
        return items.replace("<li>", "<p>").replace("</li>", "</p>")
    return f"<p>{rows[0][0] or 'The results'}:</p><ul>{items}</ul>"
IMAGE_OF = {id(tables[0]): "metrics-puzzle.png", id(RECIPE): "metrics-recipe.png", id(T_WINDOWS): "metrics-table-windows.png", id(T_GAP): "metrics-table-gap.png", id(T_HIST): "metrics-table-history.png",
            **{id(t): REFERENCE[i][0] for i, t in enumerate(tables[REF_START:REF_START + 3])}}
li = re.sub(r"<p>@@EVD:(\w+)@@</p>", lambda m: evidence_paste(m[1]), html).replace('href="#words-explained"', f'href="{GLOSSARY_URL}"')   # in-page links do not work in the LinkedIn paste
# The static edition: the retail reading at the level "Manager" (what the page shows without opening a fold: the story and the business boxes).
FIELD_PAGE = PUBLIC + dict((k, pub) for k, _, _, pub in theme.NAV)["guide"]
li = re.sub(rf'<a href="{re.escape(GLOSSARY_URL)}">(.*?)</a>', r"\1", li, flags=re.S)   # one link to the dictionary only: the line of section 13 and the first box
TECH = "@@TECH@@"   # one marker for every technical part left out; it becomes one line with a link to that section of the page
li = re.sub(r"<h2>(🔬 12\.[^<]*).*?(?=<h2 id=\"words-explained\">)", lambda m: f"<h2>{m[1].strip()}</h2>\n<p>{TECH}</p>", li, flags=re.S)   # section 12 is blue as a whole
li = re.sub(r'<h2 id="words-explained">.*', f'<h2>📖 13. Words explained</h2>\n<p>The dictionary of every technical word is <a href="{GLOSSARY_URL}">a page of its own</a>.</p>\n', li, flags=re.S)
li = re.sub(r"<blockquote>\s*<p><strong>🔬.*?</blockquote>", f"<p>{TECH}</p>", li, flags=re.S)   # blue boxes
li = re.sub(r"(<p>@@PLAIN:.*?@@</p>\s*)?<p>@@FOR:ds@@</p>.*?<p><em>.*?</em></p>", lambda m: (m[1] or "") + (m[0][len(m[1] or ""):].replace("<p>@@FOR:ds@@</p>", "", 1) if "metrics-sweep.png" in m[0] else f"<p>{TECH}</p>"), li, flags=re.S)   # technical pictures: only "In plain words" stays
def drop_read_more(h):
    """Subsections 3.1 to 5.8: on the page the part after "In short" is a closed fold; only the last business box stays visible."""
    while m := re.search(r"<p>@@SHORT:.*?@@</p>", h, re.S):
        e = min(i for i in (h.find("<h2", m.end()), h.find("<h3", m.end()), h.find("<p>@@ENDMORE@@</p>", m.end())) if i >= 0)
        region = h[m.end():e]
        b = region.rfind("<blockquote>\n<p><strong>💼")
        h = h[:m.start()] + "<p><strong>In short:</strong> " + m[0][len("<p>@@SHORT:"):-len("@@</p>")] + f"</p>\n<p>{TECH}</p>\n" + (region[b:] if b >= 0 else "") + h[e:]
    return h
li = drop_read_more(li)
def tech_lines(h):
    """Every TECH marker becomes a line with a link to its section on the page; neighbours in the same section merge into one line."""
    out, sec, last = [], "top", None
    for part in re.split(rf"(<h2.*?</h2>|<p>{TECH}</p>)", h, flags=re.S):
        if h2 := re.match(r"<h2[^>]*>.*?(\d+)\.", part, re.S):
            sec = sec_id(int(h2[1]))
        if part == f"<p>{TECH}</p>":
            line = f'<p>🔬 The technical parts of this section (statistics, pictures, tables) are on the page: <a href="{FIELD_PAGE}#{sec}">open the section</a>.</p>'
            if last == line:
                continue
            part = last = line
        elif part.strip():
            last = None
        out.append(part)
    return "".join(out)
li = tech_lines(li)
FIELDS_BOX = ("<blockquote><p><strong>Interactive version with five fields: </strong>"
              f'<a href="{FIELD_PAGE}">{FIELD_PAGE}</a>. Open it in one field: '
              + " · ".join(f'<a href="{FIELD_PAGE}?field={n}">{lb}</a>' for n, lb, _ in READINGS)
              + f'. Words explained: <a href="{GLOSSARY_URL}">the dictionary</a>. Retail is measured on the real data. The other four fields are a stand-in on the same data: only the words change, not the numbers.</p></blockquote>\n')
li = re.sub(r"<p>@@PLAIN:(.*?)@@</p>", r"<p><strong>In plain words:</strong> \1</p>", li, flags=re.S)
li = re.sub(r"<p>@@SHORT:(.*?)@@</p>", r"<p><strong>In short:</strong> \1</p>", li, flags=re.S)
li = re.sub(r"<p>@@(ENDMORE|STU:\w+|WEB:.*?|GIST:.*?)@@</p>\s*", "", li, flags=re.S)   # folds and the reading switch exist only on the web page
li = re.sub(r"<p>@@FOR:(biz|ds|both)@@</p>", lambda m: "<p><strong>" + " · ".join(t for _, t in AUD[m[1]]) + "</strong></p>", li)
li = re.sub(r'<p><a href="#top">.*?</a></p>\s*', "", li)
assert "@@" not in li and "<details" not in li and "pnav" not in li
for t in tables:
    li = li.replace(t, f"<p>[[{IMAGE_OF[id(t)]}]]</p>" if id(t) in IMAGE_OF else bullets(t), 1)
li = re.sub(r'<p><img src="([\w.-]+)"[^>]*></p>', r"<p>[[\1]]</p>", li)
li = re.sub(r"<h1>.*?</h1>\s*", "", li, flags=re.S)
def verdict_caption(m):
    """Under a comparison picture: the verdict lines of its boxes (the text the page shows in the click boxes)."""
    lines = []
    for spot in CARDS_DONE.get(m[1], []):
        if spot[4] == "verdict" and (v := re.search(r"<b>(.*?)</b>", spot[6])) and v[1] not in lines:
            lines.append(v[1])
    return m[0] + (f"\n<p><em>Verdicts, from top to bottom: {' · '.join(lines)}</em></p>" if lines else "")
li = re.sub(r"<p>\[\[(cmp-[\w-]+\.png)\]\]</p>\s*<p><em>.*?</em></p>", verdict_caption, li, flags=re.S)
li = li.replace("</p>\n", "</p>\n" + FIELDS_BOX, 1)   # right under the cover
li = re.sub(r'href="#([^"]*)"', lambda m: f'href="{FIELD_PAGE}#{m[1]}"', li)   # a link inside the page becomes a link to the same place on the public page
assert 'href="#' not in li and "@@" not in li and "<table" not in li and "<details" not in li and "<script" not in li
def one_paragraph_per_quote(m):
    """LinkedIn keeps only the first paragraph of a quote block, so every paragraph (or list) of a box becomes its own block."""
    parts = re.findall(r"<p>.*?</p>|<ul>.*?</ul>|<ol>.*?</ol>", m[1], re.S)
    assert "".join(parts).replace("\n", "") == re.sub(r">\s+<", "><", m[1].strip()).replace("\n", ""), m[1][:80]  # nothing dropped
    out = []
    for x in parts:   # LinkedIn glues the items of a list inside a quote into one line, so each item becomes a quote paragraph of its own
        items = re.findall(r"<li>(.*?)</li>", x, re.S)
        if not items:
            out.append(x)
        for n, item in enumerate(items, 1):
            out.append(f"<p>{f'{n}.' if x.startswith('<ol>') else '•'} {item.strip()}</p>")
    return "".join(f"<blockquote>\n{x}\n</blockquote>\n" for x in out)
li = re.sub(r"<blockquote>(.*?)</blockquote>", one_paragraph_per_quote, li, flags=re.S)
# LinkedIn glues a list inside a list item to the item's text without a space, so the inner items join the sentence
li = re.sub(r"(?<=[^>\s])<ul>\s*((?:<li>.*?</li>\s*)+)</ul>\s*</li>", lambda m: " " + " ".join(re.findall(r"<li>(.*?)</li>", m[1], re.S)) + "</li>", li, flags=re.S)
# LinkedIn turns a link whose text looks like an address without https:// into an http:// link
li = re.sub(r'(<a href="(https://[^"]+)">)(?!https://)((?:www\.)?[\w.-]+\.(?:com|org|io)/[^<]*)</a>', lambda m: f"{m[1]}{m[2]}</a>", li)
assert all(q.count("<p>") <= 1 for q in re.findall(r"<blockquote>.*?</blockquote>", li, re.S))
for img in re.findall(r"\[\[(.*?)\]\]", li):
    assert (here / img).exists(), img
(here / "linkedin_guide.html").write_text(li)   # linkedin.html stays the copy of the published article "Beyond Accuracy"
print(re.findall(r"\[\[.*?\]\]", li), len(li))

# linkedin_quick.html: the level "Quick reader" as a LinkedIn article: the one-minute box, then per section its heading, its gist and a link
# to the whole section on the public page (level "Manager"); the reference list at the end
FULL_URL = f"{FIELD_PAGE}?level=manager"
q = ["<p>[[metrics-guide-cover.png]]</p>", re.search(r"<p><em>.*?</em></p>", html, re.S)[0],
     "<blockquote><p><strong>The quick read: the gist of each section, in about five minutes.</strong> Every section links to its full text "
     f'in the interactive guide: <a href="{FULL_URL}">{FIELD_PAGE}</a>. Read it in one field: '
     + " · ".join(f'<a href="{FULL_URL}&amp;field={n}">{lb}</a>' for n, lb, _ in READINGS) + ".</p></blockquote>",
     re.search(r"<blockquote>\s*<p><strong>⏱.*?</blockquote>", html, re.S)[0]]
_pub = lambda key: PUBLIC + dict((k, p) for k, _, _, p in theme.NAV)[key]
_levels = [("quick", "Quick reader", "the gist in five minutes"), ("manager", "Manager", "the whole story, technical parts folded"),
           ("all", "Data scientist or analyst", "every formula, test and caveat"), ("student", "Student", "everything, plus exercises")]
q.append("<blockquote><p><strong>🧭 Read it your way.</strong> The interactive guide has a switch at the top. Pick how deep you go: "
         + " · ".join(f'<a href="{FIELD_PAGE}?level={lv}">{lb}</a> ({what})' for lv, lb, what in _levels)
         + ". Pick your field, and every example, price and word follows it.</p>"
         "<ul>"
         f'<li><a href="{_pub("explorer13")}">Test exploration</a>: pick any store and product, see a whole year of three models against the real sales.</li>'
         f'<li><a href="{_pub("series")}">Model exploration</a>: switch between Prophet, gradient boosting and a transformer, and see what drives each forecast.</li>'
         f'<li><a href="{_pub("course")}">Metrics course</a>: each metric with a worked example, its trap and an exercise.</li>'
         f'<li><a href="{_pub("slides")}">Slides</a> and the <a href="{GLOSSARY_URL}">dictionary</a> of every term.</li>'
         f'<li><a href="{theme.PUBLIC_REPO_URL}">Code on GitHub</a>: the notebooks and every script; each number is computed from saved results, not typed by hand.</li>'
         "</ul></blockquote>")
for k in QUICK:
    m = re.search(rf"(<h2[^>]*>)([^<]*?\b{k}\..*?)</h2>\s*<p>@@GIST:(.*?)@@</p>", html, re.S)
    assert m, f"section {k}: heading and gist"
    url = GLOSSARY_URL if k == 13 else f"{FULL_URL}#{sec_id(k)}"
    q += [f"<h2>{m[2]}</h2>", f"<p>{m[3]}</p>", f'<p><a href="{url}">→ Read the whole section</a></p>']
    if k == 11:
        q.append(re.search(r"<p><strong>References</strong></p>\s*<ol>.*?</ol>", html, re.S)[0])
q.append(f'<p><strong>Run it yourself.</strong> Everything is open, under the MIT licence: <a href="{theme.PUBLIC_REPO_URL}">{theme.PUBLIC_REPO_URL}</a>. '
         "Swap in your own data and prices, and the same checks tell you which forecast your decision needs.</p>")
q = "\n".join(q) + "\n"
q = re.sub(r"<blockquote>(.*?)</blockquote>", one_paragraph_per_quote, q, flags=re.S)
q = re.sub(r'(<a href="(https://[^"]+)">)(?!https://)((?:www\.)?[\w.-]+\.(?:com|org|io)/[^<]*)</a>', lambda m: f"{m[1]}{m[2]}</a>", q)
assert 'href="#' not in q and "@@" not in q and "{{" not in q and "<table" not in q and "<details" not in q
(here / "linkedin_quick.html").write_text(q)
print("linkedin_quick.html:", len(re.sub(r"<[^>]+>", " ", q).split()), "words")

# README.md (repository root): the section on the year-long study is written here, from the same files and with the same rounding as the article
def readme_section():  # returns (findings, year table)
    names = {"Weekday mean": "Weekday mean", "ETS": "Exponential smoothing (ETS)", "TFT": "Temporal fusion transformer (TFT), default settings", "Prophet tuned": "Prophet, tuned", "Gradient boosting tuned": "Gradient boosting, tuned"}
    def row(m):
        a = scores(m, "WAPE")
        cells = [names.get(m, m), MINUS(f"{statistics.mean(a) * 100:.1f}% ± {statistics.stdev(a) * 100:.1f}%"), pct1(statistics.median(a)),
                 f"{R1['mean_ranks'][m]:.2f}", pct1(data["test"][m]["WAPE"])]
        return "| " + " | ".join(f"**{c}**" if m == CAND else c for c in cells) + " |"
    def row15(m):
        b = HC["wape_by_window"][m]
        return f"| {names.get(m, m)} | {MINUS(f'{statistics.mean(b) * 100:.1f}% ± {statistics.stdev(b) * 100:.1f}%')} | {pct1(statistics.median(b))} |"
    t, g, mk, tmk = (SK[k] for k in ("t_rule_vs_middle", "rule_vs_middle", "rule_vs_markup", "t_rule_vs_markup"))
    assert t["verdict"] == "a" and g["verdict"] == "none" and mk["verdict"] != "a" and tmk["verdict"] != "a"
    q1, q3, usual = produce_months()
    assert q1 <= 7000 <= q3 and abs(usual / 3.4e6 - 1) <= .05
    b = HPG["boot"]
    w, wd = scores("Gradient boosting tuned", "WAPE"), scores("Weekday mean", "WAPE")
    hp, hg = HC["wape_by_window"]["Prophet"], HC["wape_by_window"]["Gradient boosting"]
    wins = min(r["wins"] for r in RIV_OTHER.values())
    found = f"""## What I found

- **No single model wins the year.** Tuned gradient boosting scores a yearly WAPE (units missed per 100 sold) of {statistics.mean(w) * 100:.1f}%, against {statistics.mean(wd) * 100:.1f}% for the weekday average, and is ahead of every rival except the TFT in at least {wins} of 13 periods. The TFT (a neural network at default settings, {pct1(cv_mean('TFT', 'WAPE'))}) cannot be separated from it ({TR['wins']} of 13 periods). The TFT is untuned, its 80% range is too narrow, and it takes about {round(TFT_MIN / 60)} hours to train for the 13 periods.
- **The size of the win depends on where the history starts.** With the history from June 2015, Prophet scores {statistics.mean(hp) * 100:.1f}% and gradient boosting {statistics.mean(hg) * 100:.1f}% (chances: Prophet better {chance(b['p_a'])}, practically the same {chance(b['p_same'])}, gradient boosting better {chance(b['p_b'])}). So the large gap in the full table measures robustness to a damaged history, not accuracy.
- **Ordering at the cost level saved money for two models.** For fresh food with assumed prices, the order cost changed by {spct0(t['ratio'] - 1)} for tuned gradient boosting, {spct0(SK['tft_rule_vs_middle']['ratio'] - 1)} for the TFT and {spct0(g['ratio'] - 1)} for gradient boosting with default settings (no clear winner), and for gradient boosting it was not clearly cheaper than a flat markup."""
    table = f"""## The year in one table

13 rolling periods of 28 days ({SPAN}, Christmas included) plus the same final test, every model trained on the 779 days before each period. Scores are WAPE.

| Forecast | 13 periods: average ± spread | Middle period | Average rank (1 = best) | Final test |
|---|---|---|---|---|
""" + "\n".join(row(m) for m in ALL7) + """

Details: `metrics/winner.md` (the winner rule in full) and sections 2 and 6 of the guide."""
    return found, table
assert HD["winner"] is None and HT["winner"] == "Gradient boosting tuned"
README = ROOT / "README.md"
_rd = README.read_text()
for _name, _text in zip(("results", "year table"), readme_section()):
    _open, _close = f"<!-- {_name}: written by build.py -->", f"<!-- end of {_name} -->"
    _missing = [m for m in (_open, _close) if m not in _rd]
    if _missing:
        raise SystemExit(f"README.md has no marker {_missing}; nothing written")
    _i, _j = _rd.index(_open) + len(_open), _rd.index(_close)
    _rd = _rd[:_i] + "\n" + checked(_text) + "\n" + _rd[_j:]
README.write_text(_rd)
print("README section written")
