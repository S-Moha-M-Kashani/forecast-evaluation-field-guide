"""Build the interactive metrics slide deck: metrics_slides.html (this folder).

Reads the live study results in this folder (metrics, classify, costs, costcurve,
significance, winner and evaluation13 .json), embeds what the charts need in one
self-contained HTML page and draws every chart in the browser from that data.
No number on a slide is typed by hand. Pure standard library plus theme.py.

    uv run python metrics/slides.py
"""
import json
import re
import statistics
import sys
from datetime import date, timedelta
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import theme  # noqa: E402

AUTHOR = '<!-- author-footer --><style>#author-footer{position:fixed;right:24px;bottom:76px;z-index:50;display:flex;align-items:center;gap:10px;padding:6px 14px 6px 6px;border-radius:999px;border:1px solid rgba(128,128,128,.35);background:rgba(128,128,128,.14);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);font:13px/1.25 system-ui,-apple-system,"Segoe UI",sans-serif;color:inherit;text-decoration:none}#author-footer img{width:34px;height:34px;border-radius:50%;object-fit:cover}#author-footer b{font-weight:600}#author-footer span span{opacity:.75}#author-footer:hover{border-color:#0a66c2}@media print{#author-footer{display:none}}</style><a id="author-footer" href="https://www.linkedin.com/in/moha-kashani/" target="_blank" rel="noopener" title="Questions? Ask me on LinkedIn"><img src="data:image/jpeg;base64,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" alt="Dr. Moha Kashani"><span><span>Questions? Ask me on LinkedIn</span><br><b>Dr. Moha Kashani</b></span></a><!-- /author-footer -->'

OUT = here / "metrics_slides.html"
load = lambda n: json.loads((here / f"{n}.json").read_text())
M, C, COSTS, CC, SIG, WIN, EV = (load(n) for n in ("metrics", "classify", "costs", "costcurve", "significance", "winner", "evaluation13"))

WINS = list(M["windows"])
PERIODS, TEST = WINS[:-1], WINS[-1]
N = len(PERIODS)
assert PERIODS == SIG["periods"] and TEST == SIG["test"] and WIN["cuts"]["all"]["windows"] == PERIODS
SERIES = M["test"]["extra"]["rows"] // 28
MODELS = WIN["inputs"]["models"]
NMODELS = len(MODELS)
HIST_RULE = WIN["history_2015"]["history_rule"]
HIST_DAYS = int(re.search(r"cutoff - (\d+) days", HIST_RULE).group(1))
H_START = date.fromisoformat(re.search(r"\d{4}-\d{2}-\d{2}", HIST_RULE).group(0))
XMAS = EV["windows"]["_christmas_cutoff"]
REPO = "https://github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide"
TITLE = "Beyond Accuracy: Evaluating Forecasting Models for Business Decisions"
NAV_TITLE = "Beyond Accuracy: every metric explained"

# ---------- formatting helpers (numbers always come from the JSON) ----------
MINUS = lambda t: t.replace("-", "−")
pct1 = lambda x: MINUS(f"{x * 100:.1f}%")
pct0 = lambda x: MINUS(f"{x * 100:.0f}%")
spct1 = lambda x: MINUS(f"{x * 100:+.1f}%")
keur = lambda x: ("−" if x < 0 else "") + f"€{abs(x) / 1000:,.0f}k"
day = lambda d: f"{d.day} {d:%b %Y}"
dd = date.fromisoformat
wmean = lambda m, k: statistics.mean(M["windows"][w][m][k] for w in PERIODS)
SAY = {"Last week": "last week", "Weekday mean": "the weekday mean", "ETS": "ETS", "Prophet": "Prophet", "Gradient boosting": "gradient boosting",
       "Prophet tuned": "tuned Prophet", "Gradient boosting tuned": "tuned gradient boosting"}


def chance(x):
    if x in (0, 1):
        return f"{x:.0%}"
    return "under 1%" if x < .005 else "over 99%" if x >= .995 else f"{x:.0%}"


def rule1(v, a, b):
    side = {"a": a, "b": b}
    if v["verdict"] in side:
        return f"{side[v['verdict']]} is ahead"
    if v["verdict"] == "same":
        return "the two are practically the same"
    if v["lean"] == "same":
        return f"no clear winner (most likely practically the same, {chance(v['lean_share'])})"
    return f"no clear winner (leans to {({'a': a, 'b': b})[v['lean']]}, {chance(v['lean_share'])})"


def and_list(xs, last="and"):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {last} " + xs[-1]


SPAN = f"{day(dd(PERIODS[0]))} to {day(dd(TEST) - timedelta(days=1))}"
TEST_SPAN = f"{day(dd(TEST))} to {day(dd(TEST) + timedelta(days=27))}"

# winner.json
CUT = WIN["cuts"]["all"]
SC = CUT["scores"]
R1, R2 = CUT["rule_all7"], CUT["rule_defaults"]
assert R1["winner"] == "Gradient boosting tuned" and R2["winner"] == "Gradient boosting"
RIV = R1["rivals"]
WIN_GT_G = RIV["Gradient boosting"]["wins"]
WIN_OTHERS = min(r["wins"] for k, r in RIV.items() if k != "Gradient boosting")
WIN_DEF = min(r["wins"] for r in R2["rivals"].values())
of_n = lambda k: f"in all {N}" if k == N else f"in at least {k} of {N}"
TC = R1["test_confirmation"]
DM_A = [SAY[m] for m in R1["unseparated_group_dm_gate"] if m != R1["winner"]]
DM_B = [SAY[m] for m in R2["unseparated_group_dm_gate"] if m != R2["winner"]]
assert WIN["verdicts"]["all7_dm_gate"].startswith("No single winner")
HC = WIN["history_2015"]["cut"]
HD, HT = HC["rule_defaults"], HC["rule_defaults_plus_gbm_tuned"]
assert HD["winner"] is None and HT["winner"] == "Gradient boosting tuned"
HPG = HC["key_pairs"]["Prophet vs Gradient boosting"]
hmean = lambda m: HC["scores"][m]["mean"]

# significance.json, cost (fresh food, middle prices)
SK = SIG["cost"]["comparisons"]
PR = SIG["cost"]["prices"]
sav = lambda k: 1 - SK[k]["ratio"]
assert SK["t_rule_vs_middle"]["verdict"] == "a" and SK["rule_vs_middle"]["verdict"] == "none"

# classify.json
CLS_AUC_WINS = sum(C["auc_by_window"][w]["Classifier"] > max(C["auc_by_window"][w]["Prophet"], C["auc_by_window"][w]["Gradient boosting"]) for w in PERIODS)
PRICES = sorted(int(k) for k in C["curves"]["Classifier"] if k.isdigit())
GAIN = C["gain"]
CLS_BEST = all(max(("Classifier", "Prophet", "Gradient boosting"), key=lambda m: statistics.mean(C["curves"][m][str(p)]["net_by_window"][w] for w in PERIODS)) == "Classifier" for p in PRICES)
_sc = COSTS["assumptions"]["scenarios"]["Middle"]

# ------------------------------------------------------------------ glossary (shown on hover)
GLOSSARY = {
    "MAE": "Mean absolute error. Drop the plus and minus signs of every miss and average them. In units; lower is better.",
    "MedAE": "Median absolute error. The middle miss when all misses are sorted without signs. Ignores rare large misses.",
    "RMSE": "Root mean squared error. Square every miss, average, take the root. Big misses count extra. In units; lower is better.",
    "RMSLE": "Root mean squared logarithmic error. RMSE on a log scale, so it compares proportions instead of units. Zeros are fine.",
    "WAPE": "Weighted absolute percentage error: all missed units divided by all sold units. Reads as 'off by so many units per 100 sold'.",
    "MAPE": "Mean absolute percentage error: the percentage miss of each row, averaged. Every row counts the same; undefined at zero sales.",
    "sMAPE": "Symmetric MAPE: divides by the average of forecast and actual. Stays between 0% and 200%.",
    "MASE": "Mean absolute scaled error: the miss divided by the miss of 'same weekday last week' on the training days. Below 1 beats that rule.",
    "R²": "R squared: how much better than always predicting the overall average. 1 is perfect, 0 is no better, below 0 is worse.",
    "bias": "The signed miss, summed and divided by total sales. Plus = forecast too high, minus = too low.",
    "coverage": "How often the real value falls inside the promised range. For an 80% range it should be near 80%.",
    "interval score": "Scores a whole range at once: its width, plus 10 times every unit by which the real value falls outside. Lower is better.",
    "width": "How wide the P10 to P90 range is on average. Narrow is useful, as long as coverage holds.",
    "pinball loss": "Quantile loss. Scores one edge q of a range: a unit too low costs q, a unit too high costs 1 − q. Lower is better.",
    "quantile": "The level below which a share q of outcomes fall. P90 = sales stay below it 90% of the time.",
    "P10": "The lower edge of the 80% range: sales should be below it only 10% of the time.",
    "P50": "The middle forecast: sales are below it half of the time.",
    "P90": "The upper edge of the 80% range: sales should be below it 90% of the time.",
    "newsvendor": "The classic stocking problem: how many newspapers to order when unsold ones are worthless and a missed sale loses margin.",
    "critical ratio": "cu ÷ (cu + co): the best order is the level that demand stays below with exactly this probability.",
    "cu": "Cost of a shortage: the margin lost on one unit nobody could buy.",
    "co": "Cost of a leftover: what is lost on one unsold unit.",
    "confusion matrix": "The 2×2 table of every yes/no answer: alarm or quiet against surge or no surge. All yes/no metrics are built from it.",
    "TP": "True positive: we raised the alarm and the surge came. A surge we caught.",
    "FP": "False positive: we raised the alarm but no surge came. A false alarm.",
    "FN": "False negative: no alarm, but the surge came. A missed surge.",
    "TN": "True negative: no alarm and no surge. A quiet day correctly quiet.",
    "false alarm": "An alarm for a surge that did not come (false positive).",
    "missed surge": "A surge that came without an alarm (false negative).",
    "surge": "Here: a product group selling at least 20% more than its usual sales for that weekday.",
    "accuracy": "Share of all answers that are right: (TP + TN) ÷ all. Misleading when the event is rare.",
    "precision": "Of all alarms, how many were real? TP ÷ (TP + FP).",
    "recall": "Of all real surges, how many did we catch? TP ÷ (TP + FN). Also called sensitivity.",
    "F1": "Harmonic mean of precision and recall: high only when both are high.",
    "ROC-AUC": "Area under the ROC curve = the chance that a random surge is ranked above a random quiet case. 0.5 is guessing, 1 is perfect.",
    "AUC": "Area under the ROC curve = the chance that a random surge is ranked above a random quiet case. 0.5 is guessing, 1 is perfect.",
    "ROC curve": "Plots the share of surges caught (recall) against the share of quiet cases falsely alarmed, for every cut-off.",
    "cut-off": "The chance of a surge from which the model raises an alarm. A decision you make, not a property of the model.",
    "threshold": "The chance of a surge from which the model raises an alarm. A decision you make, not a property of the model.",
    "net gain": "TP × gain − FP × cost: the money an alarm earns compared with never acting. Missed surges count as zero.",
    "cross-validation": "Test on several periods instead of one. For time data you move forward: train before a date, test after it, repeat.",
    "rolling-origin": "Cross-validation for time data: the training cut-off date rolls forward, and each test period comes after it.",
    "period": "One 28-day test stretch that starts at a cutoff date. Models may use only the days before it.",
    "cutoff": "The date a test period starts: models see only data before it.",
    "final test": "One more period after the year, used once at the end to check the choice.",
    "SD": "Standard deviation: how far a typical period score lies from the average of all periods.",
    "standard deviation": "How far a typical period score lies from the average of all periods.",
    "paired comparison": "Compare two models period by period on the same days and series, so a hard month counts against both.",
    "bootstrap": "Replay the test many times with a random mix of periods and series, and count how often each answer comes out.",
    "block bootstrap": "A bootstrap that draws neighbouring periods together, because they share most of their training days.",
    "post-hoc": "Written after a first look at the results. Weaker than a rule written down in advance.",
    "Wilcoxon": "A test on paired gaps that uses only their order, so one wild period cannot decide it.",
    "Diebold–Mariano": "The classic test for two forecasts over time. It tests the average gap and allows neighbouring periods to be related.",
    "baseline": "A simple rule every model must beat before it earns trust.",
    "seasonal moving average": "Average of the same weekday over the last few weeks. The traditional baseline here ('Weekday mean').",
    "seasonal naive": "Forecast = the value of the same weekday last week. The simplest seasonal baseline ('Last week').",
    "ETS": "Exponential smoothing: a classic method that gives recent days more weight. One model per series.",
    "Prophet": "A forecasting tool from Meta that fits one curve per series: trend, weekly pattern, holidays and promotions.",
    "gradient boosting": "Many small decision trees, each correcting the last. One model shared by all series.",
    "tuned": "Settings picked by a search on the same periods (hyperparameter tuning).",
    "classifier": "A model trained to answer one yes/no question; it returns a probability, not a number of units.",
    "regression": "Predicting a number, such as units sold.",
    "classification": "Predicting a yes/no answer, such as 'will this surge?'.",
    "Kaggle": "An online platform for data-science competitions. This data comes from its Store Sales competition.",
}

# ------------------------------------------------------------------ references
REFS = {
    "kaggle": ("Kaggle: Store Sales, Corporación Favorita (the data)", "https://www.kaggle.com/competitions/store-sales-time-series-forecasting"),
    "prophet": ("Taylor & Letham 2018, Forecasting at scale (Prophet)", "https://doi.org/10.1080/00031305.2017.1380080"),
    "lightgbm": ("Ke et al. 2017, LightGBM (gradient boosting)", "https://papers.nips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree"),
    "m5": ("Makridakis et al. 2022, M5 accuracy competition (retail forecasting)", "https://doi.org/10.1016/j.ijforecast.2021.11.013"),
    "fpp-simple": ("Hyndman & Athanasopoulos, FPP3 §5.2: simple forecasting methods", "https://otexts.com/fpp3/simple-methods.html"),
    "fpp-acc": ("Hyndman & Athanasopoulos, FPP3 §5.8: point forecast accuracy", "https://otexts.com/fpp3/accuracy.html"),
    "fpp-dist": ("Hyndman & Athanasopoulos, FPP3 §5.9: distributional accuracy", "https://otexts.com/fpp3/distaccuracy.html"),
    "fpp-tscv": ("Hyndman & Athanasopoulos, FPP3 §5.10: time series cross-validation", "https://otexts.com/fpp3/tscv.html"),
    "tashman": ("Tashman 2000, Out-of-sample tests of forecasting accuracy", "https://doi.org/10.1016/S0169-2070(00)00065-0"),
    "bergmeir": ("Bergmeir, Hyndman & Koo 2018, Cross-validation for time series", "https://doi.org/10.1016/j.csda.2017.11.003"),
    "demsar": ("Demšar 2006, Statistical comparisons of classifiers over multiple data sets", "https://www.jmlr.org/papers/v7/demsar06a.html"),
    "dm": ("Diebold & Mariano 1995, Comparing predictive accuracy", "https://econpapers.repec.org/RePEc:bes:jnlbes:v:13:y:1995:i:3:p:253-63"),
    "benavoli": ("Benavoli et al. 2017, Time for a change: Bayesian comparison of classifiers", "https://www.jmlr.org/papers/v18/16-305.html"),
    "hk2006": ("Hyndman & Koehler 2006, Another look at forecast accuracy measures", "https://doi.org/10.1016/j.ijforecast.2006.03.001"),
    "gneiting": ("Gneiting & Raftery 2007, Strictly proper scoring rules", "https://doi.org/10.1198/016214506000001437"),
    "koenker": ("Koenker & Bassett 1978, Regression quantiles", "https://doi.org/10.2307/1913643"),
    "sk-eval": ("scikit-learn user guide: model evaluation", "https://scikit-learn.org/stable/modules/model_evaluation.html"),
    "sk-thresh": ("scikit-learn user guide: tuning the decision threshold", "https://scikit-learn.org/stable/modules/classification_threshold.html"),
    "fawcett": ("Fawcett 2006, An introduction to ROC analysis", "https://doi.org/10.1016/j.patrec.2005.10.010"),
    "saito": ("Saito & Rehmsmeier 2015, Precision-recall vs ROC on imbalanced data", "https://doi.org/10.1371/journal.pone.0118432"),
    "chicco": ("Chicco & Jurman 2020, MCC vs F1 and accuracy", "https://doi.org/10.1186/s12864-019-6413-7"),
    "arrow": ("Arrow, Harris & Marschak 1951, Optimal inventory policy (newsvendor)", "https://doi.org/10.2307/1906813"),
    "kourentzes": ("Kourentzes, Trapero & Barrow 2020, Optimising forecasting models for inventory planning", "https://doi.org/10.1016/j.ijpe.2019.107597"),
}
READ = {
    "study": ["kaggle", "prophet", "lightgbm", "m5"], "cv": ["fpp-tscv", "tashman", "bergmeir"], "year": ["tashman"],
    "paired": ["demsar", "benavoli"], "winner": ["demsar", "dm"], "history": ["tashman"],
    "baselines": ["fpp-simple", "hk2006"], "mae": ["fpp-acc", "hk2006"], "rmse": ["fpp-acc", "hk2006"], "rmsle": ["sk-eval"],
    "wape": ["hk2006"], "mape": ["hk2006", "fpp-acc"], "bias": ["fpp-acc"], "r2": ["sk-eval"],
    "coverage": ["fpp-dist", "gneiting"], "pinball": ["fpp-dist", "gneiting", "koenker"],
    "confusion": ["sk-eval", "fawcett"], "accuracy": ["sk-eval", "chicco"], "precision": ["sk-eval", "saito"], "recall": ["sk-eval", "saito"],
    "f1": ["chicco"], "auc": ["fawcett", "saito"], "threshold": ["sk-thresh", "saito"], "net-gain": ["sk-thresh"],
    "newsvendor": ["arrow", "koenker"], "strategies": ["arrow", "kourentzes"], "three-targets": ["kourentzes"],
    "cost-matrix": ["sk-thresh", "arrow"], "other-fields": ["arrow", "sk-thresh"],
}

SLIDES = []


def src(keys):
    links = " · ".join(f'<a href="{REFS[k][1]}" target="_blank" rel="noopener">{REFS[k][0]}</a>' for k in keys)
    return f'<p class="src">Read more: {links}</p>' if keys else ""


def add(id, kicker, title, body, cls="", nav=None, sowhat=None):
    sw = f'<p class="sowhat"><b>So what?</b> {sowhat}</p>' if sowhat else ""
    SLIDES.append((id, nav or title, f'<section class="slide {cls}" id="{id}" data-title="{nav or title}" aria-hidden="true" tabindex="-1">'
                                     f'<div class="inner"><p class="kicker">{kicker}</p><h2>{title}</h2>{body}{sw}{src(READ.get(id, []))}</div></section>'))


def viz(name, extra=""):
    return f'<div class="viz card" data-viz="{name}"{extra}></div>'


def qa(question, items, study=None):
    dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in items)
    st = f'<p class="study" data-study="{study}"></p>' if study else ""
    return (f'<div class="qbox"><p class="qlabel">Question</p><p class="q">{question}</p>'
            f'<button class="reveal" type="button">Show the answer</button></div>'
            f'<div class="answer" hidden>{st}<dl>{dl}</dl></div>')


def metric(id, title, question, formula, plain, use, watch, chart, kicker="Regression: predicting a number", left="", sowhat=None):
    text = qa(question, [("In plain words", plain), ("Formula", f'<code>{formula}</code>'), ("Use it when", use), ("Watch out", watch)], study=id)
    add(id, kicker, title, f'<div class="two"><div class="txt">{text}{left}</div><div class="viz-col">{chart}</div></div>', sowhat=sowhat)


def study_slide(id, title, table, teaches, general, watch, kicker="Study summary", sowhat=None):
    cards = (f'<div class="three"><div class="note"><h3>What this study teaches</h3>{teaches}</div>'
             f'<div class="note"><h3>What the metric teaches in general</h3>{general}</div>'
             f'<div class="note warn"><h3>Watch out</h3>{watch}</div></div>')
    add(id, kicker, title, f'<p class="how">Average ± SD over the {N} periods; final test in brackets. Best average in bold.</p>{viz(table)}{cards}', "wide", sowhat=sowhat)


# ------------------------------------------------------------------ the slides
add("title", "Metrics course", TITLE,
    f'<p class="lead">Every forecast metric, worked on {SERIES:,} real store × product sales series, tested over a full year.</p>'
    '<div class="tiles" data-viz="tiles"></div>'
    '<p class="small">Use ← → to move. Every number on these slides is read from the study’s result files and drawn in your browser.</p>', "cover", NAV_TITLE)

add("how-to", "Start here", "How to use this deck",
    '<ul class="big"><li><b>← →</b> (or the buttons) move between slides; the address bar always shows the slide, so you can share a link such as <code>#precision</code>.</li>'
    '<li>Most slides start with a <b>question</b>. Answer it yourself, then press <b>Show the answer</b> (or key <b>R</b>).</li>'
    '<li>Hover any <span class="term" data-k="precision">dotted-underlined term</span> to read its definition.</li>'
    '<li>Sliders and selectors are live: they recompute the numbers from the study data.</li>'
    f'<li>Charts: a bar is the average over the {N} test periods, the whisker is ±1 SD, the ◇ is the final test. A ▲ marks a value off the scale; its true value is written.</li></ul>'
    + viz("contents"))

add("study", "The study", "The study in one slide",
    f'<div class="two"><div class="txt"><p class="lead">Daily sales of a grocery chain in Ecuador (Corporación Favorita, on Kaggle). Each store × product family is one series, {SERIES:,} in all, forecast 28 days ahead.</p>'
    '<ul class="big"><li><b>Last week</b>: next Monday will be like last Monday.</li>'
    '<li><b>Weekday mean</b>: the average of the last four Mondays.</li>'
    '<li><b>ETS</b>: exponential smoothing, one model per series.</li>'
    '<li><b>Prophet</b>: one fitted curve per series, with holidays and promotions.</li>'
    '<li><b>Gradient boosting (GB)</b>: one shared model of many small trees.</li>'
    f'<li>Prophet and GB also run with <b>tuned</b> settings: {NMODELS} forecasts in all. A <b>classifier</b> joins later for one yes/no question.</li></ul></div>'
    '<div class="viz-col"><div class="tiles" data-viz="studytiles"></div><p class="small">The question this deck keeps asking: which model is best? The honest answer: best at what? Each metric is a different question.</p></div></div>',
    sowhat="Seven forecasts, one data set, one fair test: the rest of the deck compares them question by question.")

add("types", "The study", "Three kinds of prediction",
    '<p class="lead">Before choosing a metric, ask what kind of answer the decision needs.</p>'
    '<div class="three"><div class="note"><h3>1. A number</h3><p>How many units will sell on Monday? (regression)</p><p class="small">Metrics: MAE, RMSE, RMSLE, WAPE, MAPE, bias, R².</p></div>'
    '<div class="note"><h3>2. A range</h3><p>Between which two numbers will sales fall, 8 days in 10? (P10 to P90)</p><p class="small">Metrics: coverage, width, pinball loss, interval score.</p></div>'
    '<div class="note"><h3>3. Yes or no</h3><p>Will this product sell at least 20% more than usual? (classification)</p><p class="small">Metrics: accuracy, precision, recall, F1, AUC, net gain.</p></div></div>'
    '<p class="small">The yes/no answer is made from the same sales: a surge is a day on or above 120% of the usual sales for that weekday.</p>',
    sowhat="Pick the kind of answer first; the metric follows from it.")

add("cost-decision", "The study", "A forecast is only worth what the decision earns",
    '<div class="two"><div class="txt"><p class="q">Is a missing unit as bad as a leftover one? Is a false alarm as bad as a missed surge?</p>'
    '<p>Almost never. A shortage loses margin; a leftover is thrown away. A caught surge earns money; a false alarm costs staff time. So the last metrics of this deck put a <b>price</b> on each mistake and let the money choose.</p>'
    '<p class="small">The data has no prices. All costs here are assumptions, shown openly in three cases, from cheap to costly.</p></div>'
    + '<div class="viz-col">' + viz("prices") + '</div></div>',
    sowhat="Three targets: an error number, a yes/no score, a business cost. You can train for each and judge by each.")

add("cv", "Testing fairly", "How do we test a forecast fairly?",
    '<div class="two"><div class="txt">' + qa(
        "A model looks great on one month. Is it a good model, or did it get a lucky month? And how do we test a forecast of the future without peeking at it?",
        [("Rolling-origin cross-validation", f"Train on the {HIST_DAYS} days before a cutoff date, forecast the next 28 days, measure the error. Move the cutoff forward 28 days and repeat: {N} periods, {SPAN}."),
         ("Final test", f"One more period ({TEST_SPAN}) is used once, at the end. No model was trained on its days, but it was seen in the first version of the study, so it is a last check, not an exam."),
         ("Why mean ± SD", f"An average alone hides how much a score moves from period to period. So every score is shown as the average ± the standard deviation of the {N} period scores."),
         ("Never shuffle", "With data over time, random days would let the model learn from the future.")])
    + '</div><div class="viz-col">' + viz("timeline") + '</div></div>',
    sowhat="Every score in this deck comes from days the model had not seen.")

add("year", "Testing fairly", "A year, not a month",
    '<div class="two"><div class="txt">'
    f'<ul class="big"><li>{N} test periods of 28 days in a row: a full year, Christmas included.</li>'
    f'<li>Each dot is one model’s WAPE (units missed per 100 sold) in one period. Lower is better.</li>'
    f'<li>{SAY[R1["winner"]].capitalize()} stays low all year. Prophet jumps far off the scale in a few periods.</li>'
    '<li>The first version of this study tested only the last months of this year and found Prophet and GB about level. The year shows more, and the history slide shows why.</li></ul>'
    '</div><div class="viz-col">' + viz("year") + '</div></div>',
    sowhat="A model tested on one month can just be lucky. Ask over how many periods it was tested, and whether the busy season is among them.")

add("paired", "Testing fairly", "Is a difference between two models real?",
    '<div class="two"><div class="txt">' + qa(
        f"Over the year, GB misses {pct1(wmean('Gradient boosting', 'WAPE'))} of units sold (WAPE) and the weekday mean {pct1(wmean('Weekday mean', 'WAPE'))}. Is GB really better? What would you need to know before saying so?",
        [("Compare in pairs", f"Take A’s score minus B’s in each period: {N} gaps. A hard month, such as Christmas, sits in both scores and drops out. Then count: in how many periods is A ahead? (paired comparison)"),
         ("Three chances", f"Replay the year {SIG['draws']:,} times with a random mix of periods and series (bootstrap). Count how often A is clearly better, the two are practically the same (gap under {pct0(SIG['zone']['relative'])} of the better score), or B is clearly better."),
         ("The decision rule", f"A side is called ahead only if its chance is at least 95% in this bootstrap <i>and</i> in a block bootstrap (blocks of {SIG['block_length']} periods in a row), and the answer stays the same for any zone from 1% to 5%. Otherwise: no clear winner."),
         ("Be humble", "Neighbouring periods share most of their training days and series of one family move together, so the chances are probably a little too sure.")], study="paired")
    + '</div><div class="viz-col">' + viz("paired") + '</div></div>',
    sowhat="Ask in how many periods a model was better and how sure that is, not only by how much on average.")

_ranks = R1["friedman"]
add("winner", "Testing fairly", "The winner and its rule",
    '<div class="two"><div class="txt">'
    '<p><b>The rule.</b> One main score: WAPE. A model wins only if it is clearly ahead of <b>every</b> rival: at least 95% in the bootstrap and the block bootstrap, and a paired rank test (Wilcoxon, made stricter for several rivals). Else: no single winner.</p>'
    '<p class="warnline"><b>Honest status:</b> the rule was written after a first look at the yearly scores (post-hoc), then used unchanged for every check.</p>'
    f'<ul class="big"><li><b>Winner: tuned GB</b>, {pct1(SC[R1["winner"]]["mean"])} WAPE on average. Ahead of untuned GB {of_n(WIN_GT_G).replace(' at least', '')} periods, of every other rival {of_n(WIN_OTHERS)}.</li>'
    f'<li><b>Default settings only: GB wins</b> ({pct1(SC["Gradient boosting"]["mean"])}), ahead of every rival {of_n(WIN_DEF)} periods.</li>'
    f'<li><b>Final test:</b> tuned GB is first of {TC["of"]} ({pct1(TC["candidate_test_wape"])}).</li>'
    f'<li><b>Another gate, another answer:</b> with the Diebold–Mariano test in place of Wilcoxon, no single winner; tuned GB ties with {and_list(DM_A)}.</li>'
    '</ul><p class="small">Tuning caveat: the tuned settings were picked on these same periods, so the final test is the fair number.</p>'
    '</div><div class="viz-col">' + viz("ranks") + '</div></div>',
    sowhat="Name a winner with one rule on one main score, and say when the rule was written.")

add("history", "Testing fairly", "What the win depends on: where the history starts",
    '<div class="two"><div class="txt">'
    f'<p>For the first periods, the {HIST_DAYS} days of history reach back into 2014. Some months there have almost no recorded sales in whole product families. That looks like sales that were not recorded, but the data cannot say, so the months stay as they are: a model in a company gets the data it gets.</p>'
    f'<p>Second run, one change only: every history starts on {day(H_START)}.</p>'
    f'<ul class="big"><li><b>Prophet recovers:</b> {pct1(SC["Prophet"]["mean"])} → {pct1(hmean("Prophet"))} average WAPE. GB hardly moves: {pct1(SC["Gradient boosting"]["mean"])} → {pct1(hmean("Gradient boosting"))}.</li>'
    f'<li><b>Default settings: no single winner.</b> Chances: Prophet better {chance(HPG["boot"]["p_a"])}, practically the same {chance(HPG["boot"]["p_same"])}, GB better {chance(HPG["boot"]["p_b"])}.</li>'
    f'<li><b>Tuned GB stays first, only just</b> (chance {chance(HT["rivals"]["Prophet"]["boot_clear"])} against Prophet; Prophet was not tuned in this run).</li></ul>'
    '<p class="small">Prophet reads the jump back to normal sales as strong growth and forecasts far too much. GB is not fooled. The big gap of the first run is a result about a damaged history, not about accuracy.</p>'
    '</div><div class="viz-col">' + viz("history") + '</div></div>',
    sowhat="A lead can come from the data rather than from the model. Ask what happens when the history has gaps.")

add("baselines", "Regression: predicting a number", "Better than what? The baseline",
    '<div class="two"><div class="txt">' + qa(
        f"A score has no meaning on its own. “{pct0(wmean('Gradient boosting', 'WAPE'))} wrong” is good only if the simple rules are clearly worse. What would you compare against?",
        [("Last week", "Next Monday = last Monday. This is the seasonal naive forecast."),
         ("Weekday mean", "Average of the last four same weekdays: a seasonal moving average, the traditional baseline of classical forecasting."),
         ("The rule", "A model earns trust only by beating both baselines on the metric that matters, over many periods.")], study="baselines")
    + '</div><div class="viz-col">' + viz("bars:WAPE") + '</div></div>',
    sowhat="Always show the simple rule next to the clever model.")

NUMCMP = f'<p class="small">Number metrics compare <b>GB</b> (default settings) with the <b>weekday mean</b>, a rule that fits in a spreadsheet.</p>'
metric("mae", "MAE: how big is the miss, in units?",
       "Every store, product and day, each forecast is off by some units. What single number tells us how far off we are on average?",
       "MAE = mean of |forecast − actual|",
       "Drop the plus and minus signs, then average the miss. It is in units: “off by so many units on an average row”.",
       "Each unit of error costs about the same, whichever side it falls.",
       "It is in units, so a miss of 5 on a product selling 5 a day looks the same as on one selling 5,000. Big sellers dominate.",
       viz("bars:MAE"), left=NUMCMP + viz("strip:MAE"), sowhat="The easiest error to say out loud. Use it within one product, not across sizes.")
metric("rmse", "RMSE: when big misses hurt most",
       "Forecast A misses by 30 units once and is perfect four times. Forecast B misses by 8 units every time. If one big miss stops a customer’s production line, which do you prefer?",
       "RMSE = √ mean of (forecast − actual)²",
       "Square each miss, average, take the square root. Squaring makes a big miss count much more: 30 becomes 900, 8 only 64.",
       "One large miss is worse than several small ones.",
       "A few big sellers can decide the score. RMSE is never below MAE; the wider the gap, the more a few huge misses dominate.",
       viz("bars:RMSE"), left=NUMCMP + viz("strip:RMSE"), sowhat="If RMSE is far above MAE, a few big misses hide among many small ones.")
metric("rmsle", "RMSLE: proportions, not units",
       "A product that sells 5 a day is missed by 5 units. A product that sells 5,000 a day is missed by 5 units. Should both count the same?",
       "RMSLE = √ mean of (log(1 + forecast) − log(1 + actual))²",
       "RMSE on a log scale: it compares proportions, so small products matter as much as big ones, and zero-sales days are fine.",
       "Slow and fast sellers are mixed. It is the official metric of the Kaggle competition this data comes from.",
       "Hard to turn into money, and it can make a big failure look small: the log shrinks huge misses.",
       viz("bars:RMSLE"), left=NUMCMP + viz("strip:RMSLE"), sowhat="Useful to the data team; report it next to WAPE, never alone.")
metric("wape", "WAPE: missed units per 100 sold",
       "For every 100 units we sell, how many units are we off?",
       "WAPE = Σ|forecast − actual| ÷ Σ actual",
       "All missed units divided by all sold units. Big sellers dominate, as they do in the stock room.",
       "A headline score for a store or a chain, when total volume matters. It is the main score of the winner rule.",
       "It hides poor forecasts of small products.",
       viz("bars:WAPE"), left=NUMCMP + viz("strip:WAPE"), sowhat="The best headline number for a business; check small products separately.")
metric("mape", "MAPE: the miss in percent, row by row",
       "You sell 1 unit and forecast 3. How wrong is that in percent? And what if you forecast 0 when 10 are sold?",
       "MAPE = mean of |forecast − actual| ÷ actual",
       "The percentage miss of each row, then averaged: every row counts the same. Sell 1 and forecast 3: 200% wrong; forecast 0 for 10 sold: 100%.",
       "Steady products far from zero, where each product matters equally.",
       "Undefined when sales are zero (only days with sales count here), and it favours forecasts that are too low.",
       viz("bars:MAPE"), left=NUMCMP + viz("strip:MAPE"), sowhat="When someone quotes a percentage error, ask which one.")
metric("bias", "Bias: do we lean high or low?",
       "Over four weeks, do we order too much or too little on average? Can a forecast that is wrong every single day have zero bias?",
       "Bias = Σ(forecast − actual) ÷ Σ actual",
       "Keep the plus and minus signs, add the misses, divide by total sales. Plus means too high, minus too low.",
       "Spotting a steady lean, which fills a warehouse or empties a shelf.",
       "Misses cancel out: +10 then −10 gives zero bias and is still wrong both times. Always read bias next to an error metric.",
       viz("bars:Bias"), left=NUMCMP + viz("strip:Bias") + '<p class="small">The per-period chart compares the size of the lean (sign ignored), with a ±0.5-point zone for “practically the same”.</p>',
       sowhat="Judge a lean over several months, never on one.")
metric("r2", "R²: better than the average?",
       "Give every series one flat number, its recent average: no weekdays, no promotions, no model. What R² would that score?",
       "R² = 1 − Σ(forecast − actual)² ÷ Σ(actual − mean of actual)²",
       "How much better than always predicting the overall average: 1 is perfect, 0 is no better, below 0 is worse.",
       "A quick check within one problem.",
       "It looks high easily: stores and products differ hugely in size, so the size alone explains most of the variation.",
       viz("bars:R2"), left=NUMCMP + viz("strip:R2"), sowhat="A high score means little until you compare it with a simple rule.")

metric("coverage", "Coverage: can we trust the range?",
       "The forecast promises that 8 days in 10 sales land between P10 and P90. Do they?",
       "Coverage = rows with actual inside [P10, P90] ÷ all rows",
       "How often the real value really falls inside the range. An honest 80% range covers about 80%. Zero-sales days are left out, because a range starting at zero catches them too easily.",
       "Checking that a range is honest.",
       "Easy to cheat: “between zero and a million” is always right and never useful. Read it next to the width.",
       viz("coverage"), kicker="Range: predicting an interval", sowhat="Ask for this check before you set safety stock from a range.")
metric("pinball", "Pinball loss: scoring one edge of the range",
       f"A missing unit costs €{_sc['long']['cu']:.2f} and a leftover only €{_sc['long']['co']:.2f}. Which edge of the range would you order, and how would you score that edge?",
       "pinball(q) = q × (actual − F) if actual is above F, otherwise (1 − q) × (F − actual)",
       "Scores one edge q of the range. For q = 0.9 each unit of sales above the edge costs 9 times as much as each unit of empty space below it: the edge should be high enough, but not needlessly high.",
       "Shortage and leftover cost different amounts. This is exactly the order cost of the <a href='#newsvendor'>newsvendor</a> slide.",
       "Measured in units, so big sellers dominate. The right q is not 0.9 by habit: it comes from your costs.",
       viz("pinball"), kicker="Range: predicting an interval", left=viz("pinbars"), sowhat="Once a range is honest, pinball loss tells you which model sets the edge better.")

add("confusion", "Classification: predicting yes or no", "The confusion matrix: four ways to be right or wrong",
    '<div class="two"><div class="txt">' + qa(
        "The alarm says “surge tomorrow” when the chance is above a cut-off. Every case ends in one of four boxes. Move the cut-off and watch the boxes: which numbers rise and which fall?",
        [("TP", "Alarm, and the surge came: a surge we caught."), ("FP", "Alarm, but no surge: a false alarm."),
         ("FN", "No alarm, but the surge came: a missed surge."), ("TN", "No alarm, no surge: a quiet day correctly quiet."),
         ("The trade", "A lower cut-off catches more surges but rings more false alarms. Every yes/no metric is built from these four numbers.")])
    + '</div><div class="viz-col"><div class="viz card" data-viz="cm:all"></div></div></div>',
    sowhat="Count the four outcomes, then price a false alarm and a missed surge.")

YNCMP = '<p class="small">Yes/no metrics compare the two sales forecasts with a +20% surge line: <b>GB</b> and <b>Prophet</b>. The matrix on the right is the classifier.</p>'


def cm_slide(id, key, title, question, formula, plain, use, watch, sowhat):
    metric(id, title, question, formula, plain, use, watch, '<div class="viz card" data-viz="cm:%s"></div>' % id,
           kicker="Classification: predicting yes or no", left=YNCMP + viz("strip:" + key), sowhat=sowhat)


cm_slide("accuracy", "accuracy", "Accuracy: share of answers that are right",
         "Someone who always says “no surge” is right about four days in five. Is that a good alarm?",
         "accuracy = (TP + TN) ÷ all", "Share of all answers that are right.",
         "Both answers are equally common.",
         "When the event is rare, accuracy mostly rewards you for ignoring it.",
         "A high accuracy can be empty: compare with a rule that never raises the alarm.")
cm_slide("precision", "precision", "Precision: when the alarm rings, is it real?",
         "The alarm rings. How much would you bet that a surge really comes?",
         "precision = TP ÷ (TP + FP)", "Of all alarms, how many were real.",
         "Acting is expensive: a false alarm costs staff, stock or trust.",
         "Never quote precision without recall. Ring the alarm only once, on the surest case, and precision can be 100%.",
         "Precision answers “when the alarm rings, can I trust it?”.")
cm_slide("recall", "recall", "Recall: how many surges did we catch?",
         "Of all the surges that really came, how many did the alarm warn us about?",
         "recall = TP ÷ (TP + FN)", "Of all real surges, how many we caught (also called sensitivity).",
         "Missing an event is expensive.",
         "Ring the alarm every time and recall is 100%. It ignores false alarms, so it needs precision beside it.",
         "Ask for precision and recall together; each alone is easy to game.")
cm_slide("f1", "F1", "F1: one number for precision and recall",
         "Can we squeeze precision and recall into one number, so models can be ranked? What should it do if one of them is near zero?",
         "F1 = 2 × precision × recall ÷ (precision + recall)",
         "The harmonic mean of precision and recall: high only when both are high.",
         "One score for a rare event, before the prices are known.",
         "It weighs precision and recall equally, which is rarely true in money.",
         "Two very different alarms can get the same F1; the single number hides the choice.")

add("auc", "Classification: predicting yes or no", "ROC-AUC: ranking without a cut-off",
    '<div class="two"><div class="txt">' + qa(
        "Pick one surge day and one quiet day at random. How often does the model give the surge day the higher score? What number is that if the model is just guessing?",
        [("In plain words", "ROC-AUC is exactly that chance. 0.5 is guessing, 1 is a perfect ranking."),
         ("The curve", "The ROC curve plots recall against the share of quiet cases falsely alarmed, for every cut-off. The area under it is the AUC."),
         ("Use it when", "You compare models before the cut-off is chosen."),
         ("Watch out", "A good ranking does not say where to cut. AUC is a ranking score, not a sum, so no bootstrap chances are computed for it.")], study="auc")
    + viz("aucbars") + '</div><div class="viz-col"><div class="viz card" data-viz="cm:roc"></div></div></div>',
    sowhat="A model built for the yes/no question ranks surges better than both sales forecasts.")

add("threshold", "Classification: predicting yes or no", "The threshold: where do we draw the line?",
    '<div class="two"><div class="txt">' + qa(
        "Same classifier, different cut-off. Which cut-off is “best”? Does the answer change if you ask for the best F1, the best accuracy, or the most money?",
        [("Precision falls, recall rises", "As the cut-off drops the alarm catches more surges (recall up) but is wrong more often (precision down)."),
         ("The optimum depends on the question", "The marked point is the best F1 among the cut-offs on the slider. The best accuracy sits elsewhere, and the best money elsewhere again: see the next slide."),
         ("A decision, not a property", "The model gives a probability. The cut-off belongs to the business, because only the business knows what mistakes cost.")], study="threshold")
    + '</div><div class="viz-col"><div class="viz card" data-viz="cm:threshold"></div></div></div>',
    sowhat="Tell the data team what each mistake costs, and let the cut-off follow from it.")

add("net-gain", "Money", "Net gain: where does the alarm pay?",
    '<div class="two"><div class="txt">' + qa(
        f"A caught surge earns €{GAIN}. A false alarm costs " + ", ".join(f"€{p}" for p in PRICES[:-1]) + f" or €{PRICES[-1]}. A missed surge costs nothing extra. At which cut-off would you raise the alarm?",
        [("Formula", "<code>net gain = TP × gain − FP × cost</code>, per 28 days, compared with never acting."),
         ("When is an alarm worth it?", f"When the chance of a surge is above <code>cost ÷ (cost + gain)</code>. At €{PRICES[1]} and €{GAIN} that is {PRICES[1] / (PRICES[1] + GAIN):.0%}, not 50%."),
         ("Search or formula", "For calibrated probabilities (the classifier) the formula lands close to the peak. A sales forecast is not a probability, so its line has to be searched."),
         ("Watch out", f"The cut-offs were chosen on the same {N} periods, which flatters them a little. The prices are invented: try a low, a middle and a high one.")], study="netgain")
    + '</div><div class="viz-col"><div class="viz card" data-viz="net"></div></div></div>',
    sowhat="Judge an alarm by the money it earns, not by how often it is right.")

add("newsvendor", "Money", "The newsvendor: order the cost level, not the middle",
    '<div class="two"><div class="txt">' + qa(
        f"A missing unit costs €{_sc['fresh']['cu']:.2f} and a leftover €{_sc['fresh']['co']:.2f}. Is the best order the middle forecast? And what if a leftover costs only €{_sc['long']['co']:.2f}?",
        [("Critical ratio", f"<code>best level α = cu ÷ (cu + co)</code>: order the level that sales stay below with probability α. With €{_sc['fresh']['cu']:.2f} and €{_sc['fresh']['co']:.2f} that is {_sc['fresh']['alpha']:.0%}, below the middle; with €{_sc['long']['co']:.2f} it is {_sc['long']['alpha']:.0%}, well above."),
         ("Link to pinball loss", "The matching score is the <a href='#pinball'>pinball loss</a> with q set to α. A model can even be trained on it: quantile regression."),
         ("Reading the chart", f"GB was trained at {len(CC['alphas'])} order levels. Dotted line = the critical ratio of each price scenario; big dot = the cheapest level tried.")], study="newsvendor")
    + '</div><div class="viz-col"><div class="viz card" data-viz="nv"></div></div></div>',
    sowhat="When waste and empty shelves cost different amounts, the middle forecast is the wrong order.")

add("strategies", "Money", "Ways to order fresh food: which is cheapest?",
    '<div class="two"><div class="txt">' + qa(
        "Order the middle forecast, the middle plus one flat markup, or the cost level, each for Prophet, GB and tuned GB. Which costs least?",
        [("Middle", "Order the middle forecast (P50)."),
         ("Middle + markup", f"Add one percentage per period, tuned on the other {N - 1} periods (later ones included), as many planners do by hand."),
         ("Cost level", f"A model trained for the level α = {SIG['cost']['level']:.0%} (shortage €{PR['shortage']:.2f}, leftover €{PR['leftover']:.2f}). Prophet gives only P10, P50, P90, so its level is an approximation."),
         ("Careful", "Fresh food only: there a leftover is really lost. The prices are assumptions, and tuned figures are optimistic.")], study="strategies")
    + '</div><div class="viz-col"><div class="viz card" data-viz="strategies"></div></div></div>',
    sowhat="Test the textbook rule against the simple markup your planners already use, over a full year.")

add("three-targets", "Money", "Three targets, one answer",
    '<table class="tbl"><thead><tr><th>Target</th><th>Trained for the target</th><th>Trained for error, adjusted afterwards</th><th>What happened here</th></tr></thead><tbody>'
    f'<tr><td><b>Error</b></td><td>GB and Prophet, trained for a small error</td><td>The weekday mean, not trained at all</td><td>Tuned GB wins by the rule ({pct1(SC[R1["winner"]]["mean"])} WAPE). With a history from {day(H_START)}, Prophet ({pct1(hmean("Prophet"))}) matches GB ({pct1(hmean("Gradient boosting"))}) at default settings. The win depends on the data.</td></tr>'
    f'<tr><td><b>Yes or no</b></td><td>A classifier trained on “surge or not”</td><td>The two forecasts with a surge line searched afterwards</td><td>The classifier ranks surges better {of_n(CLS_AUC_WINS).replace(' at least', '')} periods{" and earns most at all " + str(len(PRICES)) + " prices" if CLS_BEST else ""}. It also sees newer sales, so the race is not fully fair.</td></tr>'
    f'<tr><td><b>Business cost</b></td><td>GB trained for the cost level</td><td>The middle forecast, alone or with one flat markup</td><td>Tuned GB: {pct1(sav("t_rule_vs_middle"))} cheaper than the middle forecast, {rule1(SK["t_rule_vs_middle"], "the cost level", "the middle")}. Default GB: {spct1(SK["rule_vs_middle"]["ratio"] - 1)} order cost, {rule1(SK["rule_vs_middle"], "the cost level", "the middle")}. Against the flat markup: {rule1(SK["t_rule_vs_markup"], "the cost level", "the markup")} (tuned).</td></tr>'
    '</tbody></table>'
    '<p class="lead">Three things you can train for and judge by: an error number, a yes/no score, a business cost.</p>'
    '<p class="small">Training for the decision helped for the alarm. For the order it helped only with a well-tuned model, and a simple correction of the error-trained forecast did about as well.</p>', "wide",
    sowhat="Choose the target from the decision, then test the direct way against the simple way.")

study_slide("study-number", "Study summary: predicting a number", "tbl-number",
            '<p>No model wins every metric. <span data-study="winners"></span></p>',
            '<p>A metric is a question written as a formula: size (MAE, WAPE), big misses (RMSE), proportions (RMSLE, MAPE), direction (bias), better than a reference (MASE, R²).</p>',
            '<p>Prophet’s averages are pulled up by a few extreme periods that come from the start of the history (see <a href="#history">the history slide</a>). Look at the spread, not only the average.</p>',
            sowhat="Pick the metric from the question, then compare models over the whole year.")
study_slide("study-range", "Study summary: predicting a range", "tbl-range",
            '<p data-study="range"></p>',
            '<p>A range is honest only if its coverage matches the promise, and useful only if it is narrow. Coverage first, pinball loss second.</p>',
            '<p>Coverage alone is easy to cheat: a very wide range covers the truth and helps nobody.</p>',
            sowhat="Check the promise of a range before stock is set from it.")
study_slide("study-yes-no", "Study summary: predicting yes or no", "tbl-yesno",
            '<p data-study="yesno"></p>',
            '<p>Use precision when a false alarm is expensive, recall when a miss is expensive, AUC to compare models before the cut-off.</p>',
            '<p>A cut-off is a decision, not a model property: the same classifier wins different metrics at different cut-offs.</p>',
            sowhat="A sales forecast on its own is not a great alarm.")
study_slide("study-alarm", "Study summary: is the alarm worth money?", "tbl-alarm",
            '<p data-study="alarm"></p>',
            '<p>Net gain = TP × gain − FP × cost turns the confusion matrix into money and picks the cut-off. Act when the chance of a surge exceeds cost ÷ (cost + gain).</p>',
            f'<p>The prices are invented. The cut-offs are chosen on the {N} periods and only checked on the final test.</p>',
            sowhat="The more accurate cut-off is not always the more profitable one.")
study_slide("study-cost", "Study summary: what does a wrong quantity cost?", "tbl-cost",
            '<p data-study="cost"></p>',
            '<p>Order the level α = cu ÷ (cu + co) of the range, not the middle, and score it with pinball loss.</p>',
            '<p>Costs are assumptions, Prophet’s level is an approximation, and the tuned settings were chosen on these periods. Money in thousands of euro per 28 days, fresh food, all stores.</p>',
            sowhat="The textbook rule pays off only with a model that gets the edge of the range right.")

add("cost-matrix", "Beyond retail", "One rule for numbers and alarms: price the two mistakes",
    '<div class="two"><div class="txt">' + qa(
        "A forecast feeds a yes/no decision. Which of the four outcomes cost money, and where should the cut-off sit?",
        [("The cost matrix", "Write a price into each cell. <b>TP</b>: the cost of acting on a real event. <b>FP</b>: acting for nothing (the overage). <b>FN</b>: missing the event (the underage). <b>TN</b>: usually 0."),
         ("General cut-off", "<code>act when p &gt; (c_FP − c_TN) ÷ ((c_FP − c_TN) + (c_FN − c_TP))</code>. With TP = TN = 0 this is <code>over ÷ (over + under)</code>."),
         ("Mirror of the newsvendor", "For a number, order the level <code>α = under ÷ (under + over)</code>. Same two prices, read from the other side.")])
    + '</div><div class="viz-col"><table class="tbl"><thead><tr><th></th><th>Event happens</th><th>No event</th></tr></thead><tbody>'
    '<tr><th>Alarm / act</th><td><b>TP</b>: cost of acting</td><td><b>FP</b>: overage (wasted action)</td></tr>'
    '<tr><th>No alarm</th><td><b>FN</b>: underage (missed event)</td><td><b>TN</b>: 0</td></tr></tbody></table>'
    '<p class="small">In this study: a false alarm is staff time or leftover stock (FP); a missed surge is lost sales (FN).</p></div></div>',
    sowhat="The alarm cut-off and the order level are one idea seen from two sides.")

add("other-fields", "Beyond retail", "Same recipe, other fields",
    '<div class="two"><div class="txt"><ol class="big">'
    '<li><b>Name the decision.</b> What will someone do with the forecast?</li>'
    '<li><b>Name the two mistakes and price both.</b> A rough guess beats none.</li>'
    '<li><b>Number or yes/no?</b> Number: plan at <code>α = under ÷ (under + over)</code>. Yes/no: act when <code>p &gt; over ÷ (over + under)</code>.</li>'
    '<li><b>Compare with a simple baseline</b>, then compare models in pairs over many periods.</li>'
    '<li><b>Write down the rule for a winner before you look</b>, and check the choice once on a final test.</li></ol>'
    '<div class="note"><h3>Worked example: nurse staffing (illustrative numbers)</h3><p>An idle nurse hour costs €40, an understaffed hour €120. α = 120 ÷ (120 + 40) = 75%: plan for the need that is met on 3 shifts in 4, not for the middle.</p></div></div>'
    '<div class="viz-col"><table class="tbl"><thead><tr><th>Field</th><th>Too little / missed costs</th><th>Too much / false alarm costs</th><th>Answer</th></tr></thead><tbody>'
    '<tr><td>Hospital, call-centre staffing</td><td>Long waits, overtime</td><td>Idle staff</td><td>Number</td></tr>'
    '<tr><td>Spare parts</td><td>A stopped line</td><td>Tied-up capital</td><td>Number</td></tr>'
    '<tr><td>Energy trading</td><td>Buying at the peak price</td><td>Selling surplus cheaply</td><td>Number</td></tr>'
    '<tr><td>Fashion, seasonal goods</td><td>Lost sales</td><td>Markdowns</td><td>Number</td></tr>'
    '<tr><td>Fraud alerts</td><td>Missed fraud</td><td>A blocked good customer</td><td>Yes/no</td></tr>'
    '<tr><td>Machine maintenance</td><td>A breakdown</td><td>An unneeded service</td><td>Yes/no</td></tr>'
    '</tbody></table></div></div>', "wide",
    sowhat="The method travels: only the prices change.")

add("cheat-sheet", "Close", "Cheat-sheet: which metric for which question?",
    '<table class="tbl cheat"><thead><tr><th>Your question</th><th>Use</th><th>Beware</th></tr></thead><tbody>'
    '<tr><td>How big is the miss, in units?</td><td>MAE (RMSE if one big miss is worse)</td><td>Big sellers dominate</td></tr>'
    '<tr><td>How big in percent of what we sell?</td><td>WAPE</td><td>Hides small products</td></tr>'
    '<tr><td>Do small products count as much as big ones?</td><td>RMSLE, MAPE</td><td>MAPE fails at zero; RMSLE can hide a disaster</td></tr>'
    '<tr><td>Do we lean high or low?</td><td>Bias</td><td>Misses cancel out</td></tr>'
    '<tr><td>Is it better than a simple rule?</td><td>MASE, R², baseline</td><td>R² is high almost always</td></tr>'
    '<tr><td>Can we trust the range?</td><td>Coverage + width, interval score</td><td>Coverage alone is cheated by wide ranges</td></tr>'
    '<tr><td>Shortage and leftover cost differently?</td><td>Pinball loss at α = cu ÷ (cu + co)</td><td>The costs must be real</td></tr>'
    '<tr><td>Is the alarm right when it rings? Do we catch the events?</td><td>Precision; recall</td><td>Each alone is easy to game</td></tr>'
    '<tr><td>Which model ranks events best?</td><td>ROC-AUC</td><td>Does not choose the cut-off</td></tr>'
    '<tr><td>Where do we draw the line, and is it worth it?</td><td>Net gain vs cut-off</td><td>Choose on the test periods, check once on the final test</td></tr>'
    '<tr><td>Is a difference real?</td><td>Paired gaps per period, three chances, block bootstrap</td><td>Periods overlap, so chances are a little too sure</td></tr>'
    '<tr><td>Which model wins?</td><td>One main score and one rule, applied to every rival</td><td>Write the rule before you look; another test can give another answer</td></tr>'
    '</tbody></table><p class="small">Recipe: write down the decision, price each mistake, pick the metric that weighs mistakes the same way, compare with a baseline over a full year, check once on the final test, then try to break your own result.</p>', "wide")

add("references", "Close", "References: where to read further",
    '<div class="refs">' + "".join(f'<div><h3>{h}</h3><ul>' + "".join(f'<li><a href="{REFS[k][1]}" target="_blank" rel="noopener">{REFS[k][0]}</a></li>' for k in ks) + '</ul></div>'
                                   for h, ks in [('The data and the models', ['kaggle', 'prophet', 'lightgbm', 'm5']), ('Testing fairly', ['fpp-tscv', 'tashman', 'bergmeir', 'demsar', 'dm', 'benavoli']), ('Predicting a number', ['fpp-simple', 'fpp-acc', 'hk2006']), ('Predicting a range', ['fpp-dist', 'gneiting', 'koenker']), ('Predicting yes or no', ['sk-eval', 'fawcett', 'saito', 'chicco', 'sk-thresh']), ('From forecast to decision', ['arrow', 'kourentzes'])]) + '</div>'
    '<p class="small">Start with the free textbook <a href="https://otexts.com/fpp3/" target="_blank" rel="noopener">Forecasting: Principles and Practice (3rd ed.)</a>; read the papers for the proofs.</p>', "wide")

add("repo", "Close", "Run it yourself",
    '<p class="lead">All code and the results behind these numbers are open.</p>'
    f'<p><a class="btn" href="{REPO}">{REPO}</a></p>'
    '<p>The bar at the top links the article, the course, the forecast explorer and the case study.</p>'
    f'<p class="small">The data has no prices and no stock records: every euro figure is an assumption, and sales are not demand. The winner rule was written after a first look (post-hoc). The {N} periods and the final test are development backtests, not a final exam.</p>')

# ------------------------------------------------------------------ embedded data (only what the charts need)
_keep = ("a_name", "b_name", "a", "b", "a_windows", "b_windows", "p_a", "p_same", "p_b", "p_a_block", "p_same_block", "p_b_block", "wins", "n_windows",
         "test_a", "test_b", "test_agrees", "lower_is_better", "verdict", "lean", "lean_share", "ratio", "ratio_interval90", "a_rule", "b_rule", "a_signed_mean", "b_signed_mean")
trim = lambda v: {k: v[k] for k in _keep if k in v}
EMBED = {
    "metrics": M, "classify": C, "costcurve": CC, "costs": {"assumptions": COSTS["assumptions"]},
    "sig": {"comparisons": {k: trim(v) for k, v in SIG["comparisons"].items()},
            "cost": {"comparisons": {k: trim(v) for k, v in SK.items()}, "euros": SIG["cost"]["euros"], "prices": PR, "level": SIG["cost"]["level"]}},
    "win": {"scores": SC, "ranks": R1["mean_ranks"], "cd": _ranks["nemenyi_CD"],
            "pairs": {k: {"a": v["a"], "b": v["b"], "wins_a": v["wins_a"], "boot": v["boot"], "block": v.get("block")} for k, v in WIN["pairs_all"].items()},
            "h_scores": HC["scores"]},
    "xmas": XMAS,
}
COL = {m: theme.MODEL_COLOURS["GB tuned" if m == "Gradient boosting tuned" else m] for m in (*MODELS, "Classifier")}

CSS = r"""
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--surface);color:var(--ink);font-family:var(--font)}
body{display:grid;grid-template-rows:auto minmax(0,1fr) auto;overflow:hidden;height:100dvh}
.pnav{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding:5px 12px}.pnav::-webkit-scrollbar{display:none}
main{position:relative;min-height:0}
[hidden]{display:none!important}
.slide{position:absolute;inset:0;display:none;overflow:auto;padding:clamp(.8rem,2.4vh,1.8rem) clamp(1.2rem,4.4vw,4.5rem) 1.2rem;border-top:3px solid var(--warm)}
.slide[aria-hidden="false"]{display:block;animation:arrive .3s ease-out}
@keyframes arrive{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.inner{max-width:1280px;margin:0 auto}
.kicker{margin:.1rem 0 .25rem;text-transform:uppercase;font-size:.76rem;font-weight:800;letter-spacing:.14em;color:var(--warm)}
h2{font-size:clamp(1.4rem,2.8vw,2.3rem);line-height:1.1;letter-spacing:-.02em;margin:.1rem 0 .7rem;max-width:40ch;text-wrap:balance}
.cover h2{font-size:clamp(1.9rem,4.4vw,3.6rem);max-width:24ch}
h3{margin:0 0 .35rem;font-size:.98rem}
p{font-size:clamp(.95rem,1.3vw,1.12rem);line-height:1.42;margin:.35rem 0;max-width:64ch}
.lead{font-size:clamp(1.02rem,1.6vw,1.4rem);font-weight:500;max-width:56ch}
.small{font-size:.86rem;color:var(--ink-2);max-width:80ch}
.sowhat{margin-top:.5rem;padding:.35rem .8rem;background:var(--biz-bg);border-left:4px solid var(--biz);color:var(--biz-ink);max-width:none;font-size:.98rem}
.warnline{padding:.35rem .7rem;background:var(--ds-bg);border-left:3px solid var(--ds);color:var(--ds-ink);font-size:.95rem}
.src{font-size:.78rem;color:var(--muted);max-width:none;margin-top:.45rem;padding-top:.3rem;border-top:1px solid var(--line);padding-right:290px}
.src a{color:var(--ink-2)}
.refs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.4rem 1.4rem}.refs ul{margin:.2rem 0 .6rem;padding-left:1.1rem}.refs li{font-size:.9rem;line-height:1.35;margin:.2rem 0}
@media(min-width:901px) and (max-height:760px){h2{font-size:2rem;margin-bottom:.45rem}.slide{padding-bottom:.3rem}}
@media(max-width:900px){.refs{grid-template-columns:1fr}.src{padding-right:0}}
.how{font-size:.88rem;color:var(--ink-2);max-width:none;margin:0 0 .4rem}
ul.big,ol.big{padding-left:1.2em;font-size:clamp(.93rem,1.3vw,1.08rem);line-height:1.42;max-width:72ch}ul.big li,ol.big li{margin:.28rem 0}ul.big li::marker{color:var(--warm)}
code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.86em;background:var(--bg);padding:.05em .3em;border-radius:4px}
a{color:var(--link)}
.two{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:clamp(1rem,2.4vw,2.4rem);align-items:start}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem;margin-top:.8rem}
@media(max-width:900px){.two,.three{grid-template-columns:1fr}}
.card{border:1px solid var(--line);background:#fff;padding:.6rem .75rem;margin-bottom:.7rem;min-width:0;border-radius:10px}
.note{border-left:3px solid var(--muted);background:var(--bg);padding:.6rem .85rem;border-radius:0 8px 8px 0}.note p{font-size:.93rem}.note.warn{border-left-color:var(--biz);background:var(--biz-bg)}
.qbox{border-left:4px solid var(--warm);background:var(--bg);padding:.7rem 1rem;margin-bottom:.7rem;border-radius:0 10px 10px 0}
.qlabel{margin:0;text-transform:uppercase;font-size:.7rem;font-weight:800;letter-spacing:.12em;color:var(--warm)}
.q{font-size:clamp(1.02rem,1.5vw,1.25rem);font-weight:600;margin:.3rem 0 .55rem}
button,.btn,select{font:inherit}
button.reveal,.seg button,.pick button{min-height:36px;padding:.3rem .8rem;border:1px solid var(--th);background:var(--th);color:#fff;font-weight:700;font-size:.84rem;cursor:pointer;border-radius:999px}
.seg,.pick{display:flex;flex-wrap:wrap;gap:.35rem;margin:.35rem 0}
.seg button,.pick button{background:#fff;color:var(--ink);border-color:var(--line)}
.seg button[aria-pressed="true"],.pick button[aria-pressed="true"]{background:var(--warm);border-color:var(--warm);color:#fff}
a.btn{display:inline-block;padding:.6rem .9rem;border:1px solid var(--link);text-decoration:none;font-weight:700;word-break:break-all;border-radius:8px}
.answer{animation:arrive .25s ease-out}
dl{margin:.2rem 0}dt{margin-top:.55rem;text-transform:uppercase;font-size:.7rem;font-weight:800;letter-spacing:.1em;color:var(--ink-2)}
dd{margin:.1rem 0 0;font-size:clamp(.93rem,1.25vw,1.06rem);line-height:1.42;max-width:64ch}
.study:empty{display:none}.study{border-left:3px solid var(--ds);padding:.4rem .8rem;background:var(--ds-bg);font-size:.95rem;max-width:64ch}
.term{border-bottom:1px dotted var(--ink-2);cursor:help}.term:hover,.term:focus{background:var(--biz-bg);outline:none}
#tip{position:fixed;z-index:60;max-width:340px;padding:.55rem .75rem;background:var(--th);color:#fff;font-size:.85rem;line-height:1.4;box-shadow:0 4px 14px rgba(0,0,0,.3);pointer-events:none;white-space:pre-line;border-radius:8px}
#tip b{color:var(--biz-bg)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:.6rem;margin:.7rem 0}
.tile{border:1px solid var(--line);background:var(--bg);padding:.5rem .7rem;border-radius:10px}.tile b{display:block;font-size:1.45rem;color:var(--warm)}.tile span{font-size:.8rem;color:var(--ink-2)}
svg{display:block;width:100%;height:auto}
svg text{font-family:var(--font);fill:var(--ink)}svg .tick{font-size:11px;fill:var(--ink-2)}svg .axl{font-size:11.5px;fill:var(--ink-2)}svg .val{font-size:11.5px;font-weight:700}
svg .grid{stroke:var(--line);stroke-width:1}svg .axis{stroke:var(--muted);stroke-width:1.2}svg .zero{stroke:var(--ink);stroke-width:1.2}
svg .hit{cursor:help}svg .hit:hover{opacity:.82}
.viz h3{font-size:.92rem;margin-bottom:.15rem}
.viz{overflow-x:auto}
.cmnote{margin:0 0 .3rem;padding:.25rem .6rem;background:var(--ds-bg);color:var(--ds-ink);font-size:.82rem;font-weight:600;border-radius:6px;max-width:none}
.legend{display:flex;flex-wrap:wrap;gap:.15rem .8rem;font-size:.76rem;color:var(--ink-2);margin:.2rem 0;max-width:none}.legend i{display:inline-block;width:.75rem;height:.75rem;margin-right:.3rem;vertical-align:-1px;border-radius:2px}
.ctrl{display:grid;gap:.35rem;margin-bottom:.4rem}.ctrl label{font-size:.88rem}
input[type=range]{width:100%;accent-color:var(--warm)}
.ticks{display:flex;justify-content:space-between;font-size:.72rem;color:var(--ink-2)}
select{padding:.25rem .4rem;border:1px solid var(--line);background:#fff;max-width:100%;border-radius:6px}
.cm{display:grid;grid-template-columns:5.5rem 1fr 1fr;gap:.35rem;align-items:stretch;margin:.4rem 0}
.cm .hd{font-size:.75rem;color:var(--ink-2);display:flex;align-items:center;justify-content:center;text-align:center;font-weight:700}
.cell{border:2px solid var(--line);padding:.4rem .6rem;text-align:center;cursor:help;transition:opacity .15s;border-radius:8px}
.cell b{display:block;font-size:clamp(1.05rem,2vw,1.6rem)}.cell span{font-size:.76rem;color:var(--ink-2)}
.cell.ok{background:var(--ds-bg)}.cell.bad{background:var(--biz-bg)}.cell.dim{opacity:.3}.cell.hl{border-color:var(--warm)}
.big-num{font-size:1.8rem;font-weight:700;color:var(--warm);margin:.2rem 0}.sum{font-size:.93rem;max-width:none}
.mrow{display:grid;grid-template-columns:repeat(4,1fr);gap:.4rem}.mrow .tile b{font-size:1.1rem}
table.tbl{border-collapse:collapse;width:100%;font-size:clamp(.72rem,.95vw,.92rem);margin:.4rem 0;background:#fff}
.tbl th,.tbl td{border:1px solid var(--line);padding:.28rem .5rem;text-align:left;vertical-align:top}.tbl th{background:var(--th);color:#fff;font-weight:600}
.tbl tbody th{background:var(--bg);color:var(--ink)}
.tbl td small{display:block;color:var(--ink-2);font-size:.8em}.tbl td.best{font-weight:800;color:var(--warm)}.tbl td.num{white-space:nowrap}
.tbl.cheat td:first-child{font-weight:700}
.wide .tbl th,.wide .tbl td{padding:.2rem .45rem}.wide .note p{font-size:.84rem;margin:.2rem 0}.wide .note{padding:.45rem .75rem}.wide .tbl td small{display:inline;margin-left:.35em;font-size:.78em}.wide .three{margin-top:.5rem}
#author-footer{bottom:7px!important;right:215px!important;padding:3px 12px 3px 3px!important}#author-footer img{width:30px!important;height:30px!important}
@media(max-width:1180px){#author-footer>span{display:none}#author-footer{padding:3px!important}}
.wide .inner{max-width:1400px}
.toc{columns:3;font-size:.86rem;margin:.5rem 0;padding-left:1.4em}.toc li{margin:.1rem 0}
#ctrl{min-height:52px;display:flex;align-items:center;gap:.7rem;padding:.35rem 1rem;border-top:1px solid var(--line);background:var(--surface)}
#ctrl button{min-width:44px;min-height:42px;border:1px solid var(--ink-2);background:transparent;font-size:1.2rem;cursor:pointer;border-radius:8px;color:var(--ink)}
#ctrl button:focus-visible,.seg button:focus-visible,.reveal:focus-visible{outline:3px solid var(--warm);outline-offset:2px}
#deck-title{font-size:.92rem;color:var(--ink-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
#jump{max-width:18rem}
#progress{margin-left:auto;font-family:ui-monospace,Menlo,monospace;font-size:.84rem;white-space:nowrap}
@media(max-width:720px){#deck-title,#jump{display:none}.toc{columns:1}#author-footer{display:none!important}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media print{html,body{display:block;height:auto;overflow:visible}main{position:static}.slide{display:block!important;position:static;page-break-after:always}.answer[hidden]{display:block!important}#ctrl,.reveal{display:none}}
"""

def build():
    js = SCRIPT
    body = "\n".join(h for _, _, h in SLIDES)
    blob = json.dumps(EMBED, separators=(",", ":")).replace("</", "<\\/")
    gl = json.dumps(GLOSSARY, ensure_ascii=False).replace("</", "<\\/")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,">
<title>{TITLE}</title>
<style>{theme.css_vars()}{theme.NAV_CSS}{CSS}</style>
</head>
<body>
{theme.nav_html("slides")}
<main aria-label="{TITLE}">
{body}
</main>
<div id="tip" role="tooltip" hidden></div>
<div id="ctrl" role="navigation" aria-label="Slide controls">
  <button id="prev" type="button" aria-label="Previous slide">←</button>
  <button id="next" type="button" aria-label="Next slide">→</button>
  <span id="deck-title">Every forecast metric, explained</span>
  <select id="jump" aria-label="Jump to slide"></select>
  <span id="progress" aria-live="polite"></span>
</div>
<script id="data" type="application/json">{blob}</script>
<script id="gloss" type="application/json">{gl}</script>
<script>const COL={json.dumps(COL)},TOK={json.dumps(theme.TOKENS)};
{js}</script>
{AUTHOR}</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT} ({len(page) // 1024} KB, {len(SLIDES)} slides)")


SCRIPT = r"""
const D=JSON.parse(document.getElementById('data').textContent);
const M=D.metrics,C=D.classify,K=D.costs,SG=D.sig,WN=D.win,GLOSS=JSON.parse(document.getElementById('gloss').textContent);
const WINS=Object.keys(M.windows).sort(),PER=WINS.slice(0,-1),TW=WINS[WINS.length-1],NP=PER.length;
const MODELS=Object.keys(M.cv).filter(k=>k!=='extra');
const SHORT={'Gradient boosting':'GB','Gradient boosting tuned':'GB tuned'};
const sh=m=>SHORT[m]||m;
const NAMES={R2:'R²'};
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const sd=a=>{const m=mean(a);return Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/(a.length-1))};
const median=a=>{const s=[...a].sort((x,y)=>x-y),n=s.length;return n%2?s[(n-1)/2]:(s[n/2-1]+s[n/2])/2};
const agg=f=>{const v=PER.map(f);return{vals:v,mean:mean(v),sd:sd(v),test:f(TW)}};
const mw=(model,k)=>agg(w=>M.windows[w][model][k]);
const MINUS='−';
const num=(v,d=0)=>{const s=Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});return (v<0&&+s.replace(/,/g,'')!==0?MINUS:'')+s};
const f1=v=>num(v,1),f2=v=>num(v,2),f3=v=>num(v,3),f0=v=>num(v,0);
const pct=(v,d=1)=>num(v*100,d)+'%';
const spct=v=>(v>0?'+':'')+pct(v);
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const MET={MAE:{f:f1},RMSE:{f:f0},MedAE:{f:f1},RMSLE:{f:f3},WAPE:{f:v=>pct(v)},MAPE:{f:v=>pct(v)},sMAPE:{f:v=>pct(v)},
 MASE:{f:f2},Bias:{f:spct,sd:v=>pct(v),zero:1},R2:{f:f3,high:1},accuracy:{f:v=>pct(v),high:1},precision:{f:v=>pct(v),high:1},recall:{f:v=>pct(v),high:1},F1:{f:f3,high:1},AUC:{f:f3,high:1}};
const lab=k=>NAMES[k]||k;
const scale=(d0,d1,r0,r1)=>v=>r0+(v-d0)*(r1-r0)/(d1-d0);
function ticks(lo,hi,n=5){const raw=(hi-lo)/n,mag=Math.pow(10,Math.floor(Math.log10(raw))),nr=raw/mag,st=(nr<1.5?1:nr<3?2:nr<7?5:10)*mag,out=[];
 for(let t=Math.ceil(lo/st-1e-9)*st;t<=hi+st*1e-9;t+=st)out.push(+t.toFixed(10));return out}
const el$=(sel,root=document)=>root.querySelector(sel);
const mon=w=>new Date(w+'T00:00:00Z').toLocaleString('en-US',{month:'short',timeZone:'UTC'});
const chance=x=>x===0||x===1?pct(x,0):x<.005?'under 1%':x>=.995?'over 99%':pct(x,0);
const cap=t=>t[0].toUpperCase()+t.slice(1);
function rule1(v,a,b){const side={a,b};if(side[v.verdict])return `${side[v.verdict]} is ahead`;if(v.verdict==='same')return 'the two are practically the same';
 if(v.lean==='same')return `no clear winner (most likely practically the same, ${chance(v.lean_share)})`;return `no clear winner (leans to ${{a,b}[v.lean]}, ${chance(v.lean_share)})`}
function sigLine(v,a,b){const k=Math.max(v.wins,v.n_windows-v.wins),who=2*v.wins>v.n_windows?a:b;
 return `Chances: ${a} better ${chance(v.p_a)}, practically the same ${chance(v.p_same)}, ${b} better ${chance(v.p_b)}. ${cap(who)} is ahead in ${k} of ${v.n_windows} periods; the final test ${v.test_agrees?'agrees':'points the other way'}. <b>Verdict: ${rule1(v,a,b)}.</b>`}

/* ---------- glossary tooltips ---------- */
const tip=document.getElementById('tip');
const gkeys=Object.keys(GLOSS),glow={};gkeys.forEach(k=>glow[k.toLowerCase()]=k);
const greg=new RegExp('(?<![A-Za-z0-9])('+gkeys.sort((a,b)=>b.length-a.length).map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![A-Za-z0-9])','gi');
function gloss(root){if(!root)return;
 const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){
  if(!n.nodeValue.trim())return NodeFilter.FILTER_REJECT;
  return n.parentElement.closest('svg,script,style,button,select,option,textarea,code,a,h2,.term,.nogloss,#tip')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}});
 const nodes=[];while(w.nextNode())nodes.push(w.currentNode);
 nodes.forEach(n=>{const t=n.nodeValue;greg.lastIndex=0;if(!greg.test(t))return;greg.lastIndex=0;
  const f=document.createDocumentFragment();let last=0,m;
  while((m=greg.exec(t))){f.append(t.slice(last,m.index));const s=document.createElement('span');s.className='term';s.tabIndex=0;s.dataset.k=glow[m[1].toLowerCase()];s.textContent=m[1];f.append(s);last=m.index+m[0].length}
  f.append(t.slice(last));n.replaceWith(f)});
}
function place(t){const r=t.getBoundingClientRect(),tr=tip.getBoundingClientRect();
 let x=Math.min(Math.max(8,r.left+r.width/2-tr.width/2),innerWidth-tr.width-8),y=r.bottom+8;if(y+tr.height>innerHeight-8)y=Math.max(8,r.top-tr.height-8);
 tip.style.left=x+'px';tip.style.top=y+'px'}
function showTip(t){let h;if(t.classList.contains('term')){const k=t.dataset.k;h='<b>'+esc(k)+'</b>: '+esc(GLOSS[k]||'')}else h=esc(t.dataset.tip);
 tip.innerHTML=h;tip.hidden=false;place(t)}
const hideTip=()=>{tip.hidden=true};
document.addEventListener('mouseover',e=>{const t=e.target.closest&&e.target.closest('.term,[data-tip]');if(t)showTip(t)});
document.addEventListener('mouseout',e=>{if(e.target.closest&&e.target.closest('.term,[data-tip]'))hideTip()});
document.addEventListener('focusin',e=>{if(e.target.matches&&e.target.matches('.term'))showTip(e.target)});
document.addEventListener('focusout',hideTip);
document.addEventListener('click',e=>{const t=e.target.closest&&e.target.closest('.term,[data-tip]');if(t&&!t.matches(':hover'))showTip(t);else if(!t)hideTip()});

/* ---------- chart helpers ---------- */
function svgWrap(w,h,inner){return `<svg viewBox="0 0 ${w} ${h}" role="img">${inner}</svg>`}
const LEG=()=>`<p class="legend nogloss"><span>bar = average of ${NP} periods</span><span>whisker = ±1 SD</span><span>◇ = final test</span><span>▲ = off the scale, value written</span></p>`;
function barErr(o){ // items:{label,mean,sd,test,color,tip}
 const W=560,H=o.h||250,L=58,R=14,T=24,B=o.lb||44,it=o.items,fmt=o.fmt;
 const off=new Set();
 if(o.clip!==false&&it.length>=5&&o.min==null){const s=it.map((x,i)=>[Math.abs(x.mean),i]).sort((a,b)=>b[0]-a[0]);
  for(let j=0;j<Math.floor(it.length/3);j++){if(s[j][0]>2.5*s[j+1][0]){for(let q=0;q<=j;q++)off.add(s[q][1]);break}}}
 const reg=it.filter((x,i)=>!off.has(i)),rmax=Math.max(...reg.map(i=>Math.abs(i.mean))),lim=1.6*rmax;
 const pos=v=>Math.min(v,lim);
 let hi=o.max!=null?o.max:Math.max(...reg.map(i=>Math.max(pos(i.mean+(i.sd||0)),i.test==null?-1e9:pos(i.test))))*1.1;
 let lo=o.min!=null?o.min:o.signed?Math.min(0,...reg.map(i=>Math.max(i.mean-(i.sd||0),-lim)),...reg.map(i=>i.test==null?0:Math.max(i.test,-lim)))*1.1:0;
 if(o.signed&&hi<=0)hi=0;
 const y=scale(lo,hi,H-B,T),c=v=>Math.max(lo,Math.min(hi,v)),band=(W-L-R)/it.length,bw=Math.min(62,band*.58);let s='';
 ticks(lo,hi,5).forEach(t=>{s+=`<line class="grid" x1="${L}" x2="${W-R}" y1="${y(t)}" y2="${y(t)}"/><text class="tick" x="${L-6}" y="${y(t)+4}" text-anchor="end">${fmt(t)}</text>`});
 const base=y(Math.max(lo,Math.min(0,hi)));s+=`<line class="${lo<0?'zero':'axis'}" x1="${L}" x2="${W-R}" y1="${base}" y2="${base}"/>`;
 if(o.ref&&o.ref.v>lo){s+=`<line x1="${L}" x2="${W-R}" y1="${y(o.ref.v)}" y2="${y(o.ref.v)}" stroke="${TOK.warm}" stroke-dasharray="5 4"/><text class="tick" x="${W-R}" y="${y(o.ref.v)-4}" text-anchor="end" style="fill:${TOK.warm}">${esc(o.ref.label)}</text>`}
 it.forEach((i,k)=>{const cx=L+band*(k+.5),y1=y(c(i.mean)),top=Math.min(base,y1),h=Math.abs(base-y1),out=i.mean>hi||i.mean<lo;
  s+=`<g class="hit" data-tip="${esc(i.tip||'')}"><rect x="${cx-bw/2}" y="${top}" width="${bw}" height="${Math.max(h,1)}" fill="${i.color}" rx="2"/>`;
  if(out){const yb=i.mean>hi?y1+10:y1-10;s+=`<line x1="${cx-bw/2-2}" x2="${cx+bw/2+2}" y1="${yb+3}" y2="${yb-3}" stroke="#fff" stroke-width="3"/><line x1="${cx-bw/2-2}" x2="${cx+bw/2+2}" y1="${yb+8}" y2="${yb+2}" stroke="#fff" stroke-width="3"/>`}
  if(i.sd!=null&&!out){const a=y(c(i.mean+i.sd)),b=y(c(i.mean-i.sd));s+=`<line x1="${cx}" x2="${cx}" y1="${a}" y2="${b}" stroke="${TOK.ink}" stroke-width="1.5"/>`;
   if(i.mean+i.sd<=hi)s+=`<line x1="${cx-6}" x2="${cx+6}" y1="${a}" y2="${a}" stroke="${TOK.ink}" stroke-width="1.5"/>`;if(i.mean-i.sd>=lo)s+=`<line x1="${cx-6}" x2="${cx+6}" y1="${b}" y2="${b}" stroke="${TOK.ink}" stroke-width="1.5"/>`}
  if(i.test!=null){const ty=y(c(i.test));s+=`<path d="M${cx} ${ty-6}L${cx+6} ${ty}L${cx} ${ty+6}L${cx-6} ${ty}Z" fill="#fff" stroke="${TOK.ink}" stroke-width="1.5"/>`}
  const vy=out?(i.mean>hi?T-8:H-B-4):(i.mean>=0?(y(c(i.mean+(i.sd||0)))-6):(y(c(i.mean-(i.sd||0)))+14));
  if(out&&i.mean>hi)s+=`<text class="val" x="${cx}" y="${T+30}" text-anchor="middle" style="fill:#fff;font-size:10px">▲</text><text class="val" x="${cx}" y="${T+42}" text-anchor="middle" style="fill:#fff;font-size:${bw<44?9:10.5}px">${fmt(i.mean)}</text></g>`;
  else s+=`<text class="val" x="${cx}" y="${Math.max(12,Math.min(H-B-4,vy))}" text-anchor="middle">${out?'▼ ':''}${fmt(i.mean)}</text></g>`;
  const words=String(i.label).split(' ');words.forEach((wd,j)=>{s+=`<text class="tick" x="${cx}" y="${H-B+15+j*12}" text-anchor="middle">${esc(wd)}</text>`})});
 const note=o.min!=null&&o.min>0?`<p class="legend nogloss" style="color:${TOK.warm}">axis starts at ${fmt(o.min)}</p>`:'';
 return (o.noleg?'':LEG())+note+svgWrap(W,H,s)}
function lineChart(o){
 const W=o.w||560,H=o.h||270,L=58,R=18,T=18,B=46,x=scale(o.xmin,o.xmax,L,W-R),y=scale(o.ymin,o.ymax,H-B,T),id='c'+Math.random().toString(36).slice(2,7);let s='';
 ticks(o.ymin,o.ymax,5).forEach(t=>{s+=`<line class="${t===0?'zero':'grid'}" x1="${L}" x2="${W-R}" y1="${y(t)}" y2="${y(t)}"/><text class="tick" x="${L-6}" y="${y(t)+4}" text-anchor="end">${o.yfmt(t)}</text>`});
 ticks(o.xmin,o.xmax,6).forEach(t=>{s+=`<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="${T}" y2="${H-B}"/><text class="tick" x="${x(t)}" y="${H-B+15}" text-anchor="middle">${o.xfmt(t)}</text>`});
 s+=`<line class="axis" x1="${L}" x2="${L}" y1="${T}" y2="${H-B}"/><line class="axis" x1="${L}" x2="${W-R}" y1="${H-B}" y2="${H-B}"/>`;
 s+=`<text class="axl" x="${(L+W-R)/2}" y="${H-6}" text-anchor="middle">${esc(o.xlab||'')}</text><text class="axl" transform="translate(13 ${(T+H-B)/2}) rotate(-90)" text-anchor="middle">${esc(o.ylab||'')}</text>`;
 s+=`<clipPath id="${id}"><rect x="${L}" y="${T}" width="${W-L-R}" height="${H-B-T}"/></clipPath><g clip-path="url(#${id})">`;
 if(o.diag)s+=`<line x1="${x(0)}" y1="${y(0)}" x2="${x(1)}" y2="${y(1)}" stroke="${TOK.muted}" stroke-dasharray="5 4"/>`;
 (o.vlines||[]).forEach(v=>{s+=`<line x1="${x(v.x)}" x2="${x(v.x)}" y1="${T}" y2="${H-B}" stroke="${v.color||TOK['ink-2']}" stroke-dasharray="${v.dash||'5 4'}" stroke-width="${v.w||1.4}"/>`});
 o.series.forEach(se=>{const pts=se.pts.filter(p=>p[1]!=null);s+=`<path d="${pts.map((p,i)=>(i?'L':'M')+x(p[0]).toFixed(1)+' '+y(p[1]).toFixed(1)).join('')}" fill="none" stroke="${se.color}" stroke-width="${se.w||2.4}"${se.dash?` stroke-dasharray="${se.dash}"`:''}/>`;
  if(se.dots){const many=pts.length>30;pts.forEach(p=>{s+=`<circle class="hit" cx="${x(p[0])}" cy="${y(p[1])}" r="${many?4:4.5}" fill="${many?'transparent':se.color}" data-tip="${esc(se.name+' at '+o.xfmt(p[0])+': '+o.yfmt(p[1]))}"/>`})}});
 s+='</g>';
 (o.marks||[]).forEach(m=>{const px=x(m.x),py=y(m.y);s+=`<circle cx="${px}" cy="${py}" r="6.5" fill="${m.hollow?'#fff':m.color}" stroke="${m.color}" stroke-width="2.4"/>`;
  if(m.label)s+=`<text class="val" x="${Math.min(W-R-4,Math.max(L+4,px))}" y="${py+(m.dy||-11)}" text-anchor="${px>W-110?'end':px<L+110?'start':'middle'}">${esc(m.label)}</text>`});
 const lg=`<p class="legend nogloss">${o.series.map(se=>`<span><i style="background:${se.color}"></i>${esc(se.name)}</span>`).join('')}</p>`;
 return lg+svgWrap(W,H,s)}
function bestIdx(vals,mode){let b=0;vals.forEach((v,i)=>{if(v==null)return;const a=mode==='high'?-v:mode==='zero'?Math.abs(v):v,c=vals[b]==null?Infinity:(mode==='high'?-vals[b]:mode==='zero'?Math.abs(vals[b]):vals[b]);if(a<c)b=i});return b}
function table(head,rows,cls=''){return `<table class="tbl ${cls}"><thead><tr>${head.map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map((c,i)=>`<td class="${i?'num':''}${c&&c.best?' best':''}">${c&&c.html!=null?c.html:c}</td>`).join('')}</tr>`).join('')}</tbody></table>`}
function cell(p,f,best,fsd){return{html:`${f(p.mean)} ± ${(fsd||f)(p.sd)}<small>(${f(p.test)})</small>`,best}}

/* ---------- per-period gap strip: A − B in each period, then the final test ---------- */
function stripSVG(o){ // o: d (gaps, NP+1 with test last), aBetter(i), ca, cb, fmt
 const W=560,H=o.h||108,L=50,R=10,T=10,B=24,n=o.d.length;
 const ab=o.d.map(Math.abs).sort((a,b)=>b-a);let ext=ab[0];if(ab[0]>3*ab[1])ext=ab[1]*1.3;ext=ext*1.12||1;
 const y=scale(-ext,ext,H-B,T),band=(W-L-R)/(n+.6),bw=band*.62;let s='';
 [-ext/1.12,0,ext/1.12].forEach(t=>{s+=`<line class="${t===0?'zero':'grid'}" x1="${L}" x2="${W-R}" y1="${y(t)}" y2="${y(t)}"/><text class="tick" x="${L-5}" y="${y(t)+4}" text-anchor="end">${o.fmt(t)}</text>`});
 o.d.forEach((v,i)=>{const isT=i===n-1,cx=L+band*(i+.5+(isT?.6:0)),cv=Math.max(-ext,Math.min(ext,v)),y0=y(0),y1=y(cv),col=o.aBetter(v)?o.ca:o.cb;
  s+=`<rect class="hit" data-tip="${esc((isT?'Final test':'Period from '+PER[i])+': '+o.na+' − '+o.nb+' = '+o.fmt(v))}" x="${cx-bw/2}" y="${Math.min(y0,y1)}" width="${bw}" height="${Math.max(1,Math.abs(y1-y0))}" fill="${col}"${isT?` stroke="${TOK.ink}" stroke-width="1.2"`:''} rx="1.5"/>`;
  if(cv!==v)s+=`<text class="val" x="${cx}" y="${v>0?T+9:H-B-2}" text-anchor="middle" style="font-size:9.5px">${v>0?'▲':'▼'}${o.fmt(v)}</text>`;
  s+=`<text class="tick" x="${cx}" y="${H-8}" text-anchor="middle" style="font-size:9.5px">${isT?'test':mon(PER[i])}</text>`});
 return svgWrap(W,H,s)}
function stripViz(el,k){const v=SG.comparisons[k];if(!v){el.remove();return}
 const low=v.lower_is_better,mt=MET[k]||{f:f3},d=v.a_windows.map((x,i)=>x-v.b_windows[i]).concat([v.test_a-v.test_b]);
 const PTS=['Bias','WAPE','MAPE','accuracy','precision','recall'].includes(k),fmt=t=>(t>0?'+':'')+(PTS?num(t*100,1)+' pt':mt.f(t));
 const wins=v.wins,na=sh(v.a_name),nb=sh(v.b_name);
 el.innerHTML=`<h3 class="nogloss">${na} − ${nb}, period by period${k==='Bias'?' (size of the lean)':''}</h3><p class="legend nogloss"><span><i style="background:${COL[v.a_name]}"></i>${na} better</span><span><i style="background:${COL[v.b_name]}"></i>${nb} better</span><span>${na} ahead in ${wins} of ${v.n_windows}; framed bar = final test</span></p>`+
  stripSVG({d,aBetter:x=>low?x<0:x>0,ca:COL[v.a_name],cb:COL[v.b_name],fmt,na,nb})}

/* ---------- viz: regression bars ---------- */
function metricStats(k,ms){const o={};(ms||MODELS).forEach(m=>{if(M.cv[m][k]!=null)o[m]=mw(m,k)});return o}
function barsViz(el,k){const mt=MET[k],st=metricStats(k),ms=Object.keys(st),items=ms.map(m=>({label:sh(m),mean:st[m].mean,sd:st[m].sd,test:st[m].test,color:COL[m],
  tip:`${m}: ${mt.f(st[m].mean)} ± ${(mt.sd||mt.f)(st[m].sd)} over ${NP} periods; final test ${mt.f(st[m].test)}`}));
 const o={items,fmt:mt.f,h:215};
 if(k==='Bias')o.signed=1;
 if(k==='R2'){const fl=agg(w=>M.windows[w].extra.r2_flat_average);o.max=1;o.min=Math.floor(Math.min(fl.mean,...items.filter(i=>i.mean>0).map(i=>i.mean))*10-1)/10;o.ref={v:fl.mean,label:'flat average of each series: '+f3(fl.mean)}}
 el.innerHTML=`<h3 class="nogloss">${lab(k)} per model (${mt.high?'higher':mt.zero?'closer to zero':'lower'} is better)</h3>`+barErr(o)}
function winner(k,ms){const st=metricStats(k,ms),mt=MET[k],names=Object.keys(st),vals=names.map(m=>st[m].mean),b=bestIdx(vals,mt.high?'high':mt.zero?'zero':'low');return{m:names[b],st,mt}}
function line(k,m){const st=mw(m,k),mt=MET[k];return `${sh(m)} ${mt.f(st.mean)} ± ${(mt.sd||mt.f)(st.sd)} (${mt.f(st.test)})`}
const NUMS='GB',WKD='the weekday mean',PRO='Prophet';
const num_=k=>sigLine(SG.comparisons[k],NUMS,WKD), yn_=k=>sigLine(SG.comparisons[k],NUMS,PRO);
const STUDY={
 mae(){return `<b>This study:</b> ${line('MAE','Gradient boosting')}; weekday mean ${line('MAE','Weekday mean').split(' ').slice(2).join(' ')}; Prophet ${line('MAE','Prophet').split(' ').slice(1).join(' ')}. ${num_('MAE')}`},
 rmse(){const g=mw('Gradient boosting','MAE').mean,r=mw('Gradient boosting','RMSE').mean;return `<b>This study:</b> ${line('RMSE','Gradient boosting')}; weekday mean ${line('RMSE','Weekday mean').split(' ').slice(2).join(' ')}. For GB, RMSE is ${f1(r/g)} times its MAE: a few very large misses sit among many small ones. ${num_('RMSE')}`},
 rmsle(){return `<b>This study:</b> ${line('RMSLE','Gradient boosting')}; weekday mean ${line('RMSLE','Weekday mean').split(' ').slice(2).join(' ')}; Prophet ${line('RMSLE','Prophet').split(' ').slice(1).join(' ')}. The log shrinks Prophet’s huge misses. ${num_('RMSLE')}`},
 wape(){return `<b>This study:</b> ${line('WAPE','Gradient boosting')}; weekday mean ${line('WAPE','Weekday mean').split(' ').slice(2).join(' ')}; Prophet ${line('WAPE','Prophet').split(' ').slice(1).join(' ')}. ${num_('WAPE')}`},
 mape(){return `<b>This study:</b> the same GB forecast is ${pct(mw('Gradient boosting','WAPE').mean,0)} wrong on WAPE and ${pct(mw('Gradient boosting','MAPE').mean,0)} on MAPE, because small rows now count as much as big ones. ${num_('MAPE')}`},
 bias(){const v=SG.comparisons.Bias;return `<b>This study:</b> signed average: GB ${spct(v.a_signed_mean)}, weekday mean ${spct(v.b_signed_mean)}, Prophet ${spct(mw('Prophet','Bias').mean)} (its extreme periods). On the size of the lean: ${num_('Bias')}`},
 r2(){const fl=agg(x=>M.windows[x].extra.r2_flat_average);return `<b>This study:</b> ${line('R2','Gradient boosting')}. A flat average per series, with no model at all, already scores ${f3(fl.mean)}. Prophet’s worst period drags its average to ${f1(mw('Prophet','R2').mean)}. ${num_('R2')}`},
 baselines(){const a=mw('Weekday mean','WAPE').mean,l=mw('Last week','WAPE').mean,g=mw('Gradient boosting','WAPE').mean,t=mw('Gradient boosting tuned','WAPE').mean;
  return `<b>This study (WAPE, average of ${NP} periods):</b> Last week ${pct(l)}, weekday mean ${pct(a)} (the better baseline), GB ${pct(g)}, tuned GB ${pct(t)}. GB misses ${f0((1-g/a)*100)}% fewer units than the weekday mean.`},
 coverage(){const r=['ETS','Prophet','Gradient boosting'].map(m=>{const c=mw(m,'coverage_sold');return `${sh(m)} ${pct(c.mean)} ± ${pct(c.sd)} (${pct(c.test)})`});return `<b>This study:</b> ${r.join('; ')}. No range is exactly honest: Prophet’s is too narrow, the other two too wide; GB is closest to 80%.`},
 pinball(){const r=['ETS','Prophet','Gradient boosting'].map(m=>`${sh(m)} ${f1(mw(m,'pinball90').mean)}`);return `<b>This study (P90 edge, units):</b> ${r.join('; ')}. In the final test alone Prophet ${f1(mw('Prophet','pinball90').test)} and GB ${f1(mw('Gradient boosting','pinball90').test)}.`},
 auc(){const m=['Classifier','Prophet','Gradient boosting'].map(n=>{const a=agg(w=>C.auc_by_window[w][n]);return `${sh(n)} ${f3(a.mean)} ± ${f3(a.sd)} (${f3(a.test)})`});
  const wins=PER.filter(w=>C.auc_by_window[w].Classifier>Math.max(C.auc_by_window[w].Prophet,C.auc_by_window[w]['Gradient boosting'])).length;
  return `<b>This study:</b> ${m.join('; ')}. The classifier ranks surges best in ${wins===NP?'all '+NP:wins+' of '+NP} periods. It also sees newer sales, so the race is not fully fair.`},
 accuracy(){const lz=agg(w=>M.windows[w].extra.lazy_accuracy);return `<b>This study:</b> always saying “no surge” scores ${pct(lz.mean)}. GB ${pct(mw('Gradient boosting','accuracy').mean)}, Prophet ${pct(mw('Prophet','accuracy').mean)}. ${yn_('accuracy')}`},
 precision(){return `<b>This study:</b> GB’s alarms are right ${pct(mw('Gradient boosting','precision').mean,0)} of the time, Prophet’s ${pct(mw('Prophet','precision').mean,0)}. ${yn_('precision')}`},
 recall(){return `<b>This study:</b> Prophet catches ${pct(mw('Prophet','recall').mean,0)} of surges, GB ${pct(mw('Gradient boosting','recall').mean,0)}: Prophet forecasts too high, so it raises more alarms of every kind. ${yn_('recall')}`},
 f1(){return `<b>This study:</b> Prophet ${f3(mw('Prophet','F1').mean)}, GB ${f3(mw('Gradient boosting','F1').mean)}: two very different alarms, almost the same F1. ${yn_('F1')}`},
 threshold(){const P=cmPoints(CM.split),b=P.map(p=>p.f1);const i=bestIdx(b,'high'),ia=bestIdx(P.map(p=>p.acc),'high');return `<b>This study (classifier):</b> among the cut-offs on the slider the best F1 is ${f3(P[i].f1)} at ${P[i].label}; the best accuracy is ${pct(P[ia].acc)} at ${P[ia].label}, where recall is only ${pct(P[ia].rec)}.`},
 netgain(){const wf=C.walk_forward.Classifier['10'];return `<b>This study:</b> pick a model and a price. Choosing the cut-off only from earlier periods earned €${f0(wf.walk_forward_net)} per 28 days, against €${f0(wf.in_sample_net)} when chosen on all ${NP} (periods 2 to ${NP}).`},
 newsvendor(){const s=K.assumptions.scenarios;return `<b>This study:</b> α for fresh food is ${Object.keys(s).map(n=>`${f2(s[n].fresh.alpha)} (${n})`).join(', ')}; for long-lasting goods ${Object.keys(s).map(n=>`${f2(s[n].long.alpha)}`).join(', ')}.`},
 strategies(){return '<b>This study:</b> '+STUDY.cost()},
 paired(){return '<b>This study:</b> '+sigLine(SG.comparisons.WAPE,'GB','the weekday mean')},
};
function studyLines(root){root.querySelectorAll('[data-study]').forEach(e=>{const f=STUDY[e.dataset.study];if(f){e.innerHTML=f();gloss(e)}})}

/* ---------- range viz ---------- */
const RANGE=MODELS.filter(m=>M.cv[m].coverage_sold!=null);
function coverageViz(el){const it=RANGE.map(m=>{const c=mw(m,'coverage_sold');return{label:sh(m),mean:c.mean,sd:c.sd,test:c.test,color:COL[m],tip:`${m}: ${pct(c.mean)} ± ${pct(c.sd)}; final test ${pct(c.test)}`}});
 el.innerHTML=`<h3>Share of days inside the 80% range</h3>`+barErr({items:it,fmt:v=>pct(v,0),min:0,max:1,ref:{v:.8,label:'promise 80%'},clip:false})}
function pinbarsViz(el){const ms=['ETS','Prophet','Gradient boosting'],it=ms.map(m=>{const a=mw(m,'pinball90');return{label:sh(m),mean:a.mean,sd:a.sd,test:a.test,color:COL[m],tip:`${m}: ${f1(a.mean)} ± ${f1(a.sd)}; final test ${f1(a.test)}`}});
 el.innerHTML='<h3>Pinball loss of the P90 edge, units (lower is better)</h3>'+barErr({items:it,fmt:f0,h:165,clip:false})}
function pinballViz(el){const al=K.assumptions.alphas;
 el.innerHTML=`<h3>The shape of the pinball loss</h3><div class="ctrl"><label>Edge level q: <b data-q></b> <span class="small" data-r></span></label><input type="range" min="0" max="${al.length-1}" step="1" value="${al.length-2}"><div class="ticks">${al.map(a=>`<span>${a}</span>`).join('')}</div></div><div data-ch></div>`;
 const draw=()=>{const qq=al[+el$('input',el).value];el$('[data-q]',el).textContent=qq;el$('[data-r]',el).textContent=`above the edge costs ${f2(qq/(1-qq))}× as much as below it`;
  el$('[data-ch]',el).innerHTML=lineChart({h:150,series:[{name:'loss per unit',color:TOK.warm,pts:[[-1,1-qq],[0,0],[1,qq]]}],xmin:-1,xmax:1,ymin:0,ymax:1,xfmt:v=>v===0?'F':f1(v),yfmt:v=>f2(v),xlab:'actual sales relative to the edge F',ylab:'loss',vlines:[{x:0,color:TOK.ink}]})};
 el$('input',el).addEventListener('input',draw);draw()}

/* ---------- title, contents, prices ---------- */
function tilesViz(el){const t=M.test.extra,w=WN.scores['Gradient boosting tuned'];
 el.innerHTML=[[f0(t.rows/28),'store × product series'],[MODELS.length,'forecasts compared'],[NP+' + 1','28-day periods + final test'],[pct(w.mean),'average WAPE of the winner (tuned GB)']].map(a=>`<div class="tile"><b>${a[0]}</b><span>${a[1]}</span></div>`).join('')}
function studyTiles(el){const t=M.test.extra;el.innerHTML=[[f0(t.rows/28),'series (store × family)'],['28 days','forecast horizon'],[PER[0]+' → '+TW,'first cutoff → final test'],[pct(t.surges/t.surge_rows,0),'of cases are surges (final test)']].map(a=>`<div class="tile"><b>${a[0]}</b><span>${a[1]}</span></div>`).join('')}
function pricesViz(el){const s=K.assumptions.scenarios;
 el.innerHTML='<h3>Assumed prices (€ per unit)</h3>'+table(['Scenario','Group','cu (shortage)','co (leftover)','Level α = cu ÷ (cu + co)'],Object.keys(s).flatMap(n=>['fresh','long'].map(g=>[n,g==='fresh'?'fresh food':'long-lasting',f2(s[n][g].cu),f2(s[n][g].co),f3(s[n][g].alpha)])))
  +`<h3>Alarm prices</h3><p>A caught surge earns €${C.gain}; a false alarm costs €${Object.keys(C.curves.Classifier).filter(k=>/^\d+$/.test(k)).join(', €')}.</p><p class="small">${esc(K.assumptions.note)}.</p>`}
function contentsViz(el){const slides=[...document.querySelectorAll('.slide')];
 el.innerHTML='<h3>Jump to</h3><ol class="toc nogloss">'+slides.map(s=>`<li><a href="#${s.id}">${s.dataset.title}</a></li>`).join('')+'</ol>'}

/* ---------- timeline (rolling origin) ---------- */
function timelineViz(el){const d=s=>Date.parse(s+'T00:00:00Z')/864e5,W=560,H=236,L=96,R=14,T=12;
 const rows=[[PER[0],'Period 1'],[PER[1],'Period 2'],null,[PER[NP-1],'Period '+NP],[TW,'Final test']];
 const t0=d(PER[0])-200,t1=d(TW)+28,x=scale(t0,t1,L,W-R);let s='';
 rows.forEach((r,i)=>{const yy=T+i*42;if(!r){s+=`<text class="tick" x="${(L+W)/2}" y="${yy+20}" text-anchor="middle">… ${NP-3} more periods, one every 28 days …</text>`;return}
  const [w,lb]=r,c=d(w),test=w===TW;
  s+=`<text class="tick" x="${L-8}" y="${yy+19}" text-anchor="end">${lb}</text><rect x="${x(t0)}" y="${yy+8}" width="${x(c)-x(t0)}" height="16" fill="${TOK.line}"/><text class="tick" x="${x(c)-5}" y="${yy+20}" text-anchor="end">training days</text>`
  +`<rect class="hit" data-tip="${w}: forecast the next 28 days" x="${x(c)}" y="${yy+4}" width="${Math.max(4,x(c+28)-x(c))}" height="24" fill="${test?TOK.th:TOK.warm}"/><text class="tick" x="${Math.min(W-R-30,x(c))}" y="${yy+40}" text-anchor="middle">${w}</text>`});
 el.innerHTML=`<h3>${NP} test periods of 28 days, then a final test</h3>`+svgWrap(W,H,s)}

/* ---------- a year, period by period ---------- */
function yearViz(el){const W=560,H=300,L=46,R=10,T=14,B=34,ws=WINS,n=ws.length,x=i=>L+(W-L-R)*(i+.5+(i===n-1?.4:0))/(n+.4);
 const wk=ws.map(w=>M.windows[w]['Weekday mean'].WAPE),hi=Math.ceil(Math.max(...wk)*2*10)/10,y=scale(0,hi,H-B,T);let s='';
 const xi=ws.indexOf(D.xmas);if(xi>=0)s+=`<rect x="${x(xi)-(x(1)-x(0))/2}" y="${T}" width="${x(1)-x(0)}" height="${H-B-T}" fill="${TOK['biz-bg']}"/><text class="tick" x="${x(xi)}" y="${T+10}" text-anchor="middle">Christmas</text>`;
 s+=`<rect x="${x(n-1)-14}" y="${T}" width="28" height="${H-B-T}" fill="${TOK.bg}" stroke="${TOK.line}"/>`;
 ticks(0,hi,5).forEach(t=>{s+=`<line class="grid" x1="${L}" x2="${W-R}" y1="${y(t)}" y2="${y(t)}"/><text class="tick" x="${L-5}" y="${y(t)+4}" text-anchor="end">${pct(t,0)}</text>`});
 MODELS.forEach(m=>{const v=ws.map(w=>M.windows[w][m].WAPE),pts=v.slice(0,-1).map((z,i)=>`${i?'L':'M'}${x(i).toFixed(1)} ${y(Math.min(z,hi)).toFixed(1)}`).join('');
  const strong=m==='Gradient boosting tuned'||m==='Prophet'||m==='Gradient boosting';
  s+=`<path d="${pts}" fill="none" stroke="${COL[m]}" stroke-width="${strong?2.4:1.3}" opacity="${strong?1:.75}"/>`;
  v.forEach((z,i)=>{const isT=i===n-1,cy=y(Math.min(z,hi)),tp=esc(`${m}, ${isT?'final test':'period from '+ws[i]}: ${pct(z)}`);
   if(z>hi)s+=`<path class="hit" data-tip="${tp}" d="M${x(i)} ${cy-2}l5 9h-10z" fill="${COL[m]}"/><text class="val" x="${x(i)+7}" y="${cy+9}" style="font-size:10px">${pct(z,0)}</text>`;
   else s+=isT?`<path class="hit" data-tip="${tp}" d="M${x(i)} ${cy-5}l5 5l-5 5l-5-5z" fill="${COL[m]}"/>`:`<circle class="hit" data-tip="${tp}" cx="${x(i)}" cy="${cy}" r="${strong?3.4:2.6}" fill="${COL[m]}"/>`})});
 ws.forEach((w,i)=>{s+=`<text class="tick" x="${x(i)}" y="${H-B+14}" text-anchor="middle" style="font-size:9.5px">${i===n-1?'test':mon(w)}</text>`});
 s+=`<text class="tick" x="${x(0)}" y="${H-4}" style="font-size:9.5px">${ws[0].slice(0,4)}</text><text class="tick" x="${x(n-1)}" y="${H-4}" text-anchor="middle" style="font-size:9.5px">${TW.slice(0,4)}</text>`;
 el.innerHTML=`<h3>WAPE in each period (lower is better)</h3><p class="legend nogloss">${MODELS.map(m=>`<span><i style="background:${COL[m]}"></i>${sh(m)}</span>`).join('')}<span>▲ = off the scale</span></p>`+svgWrap(W,H,s)}

/* ---------- paired comparison ---------- */
function pairedViz(el){const mets=['WAPE','MAE','RMSE','RMSLE','MAPE','R2'],opt=(sel)=>MODELS.map(m=>`<option value="${m}"${m===sel?' selected':''}>${sh(m)}</option>`).join('');
 el.innerHTML=`<div class="ctrl"><label>Metric <select data-m>${mets.map(m=>`<option value="${m}">${lab(m)}</option>`).join('')}</select> &nbsp; A <select data-a>${opt('Gradient boosting')}</select> &nbsp; B <select data-b>${opt('Weekday mean')}</select></label></div><div data-o></div>`;
 const draw=()=>{const k=el$('[data-m]',el).value,A=el$('[data-a]',el).value,B=el$('[data-b]',el).value,mt=MET[k],o=el$('[data-o]',el);
  if(A===B){o.innerHTML='<p>Choose two different models.</p>';return}
  const d=PER.map(w=>M.windows[w][A][k]-M.windows[w][B][k]).concat([M.windows[TW][A][k]-M.windows[TW][B][k]]),better=x=>mt.high?x>0:x<0;
  const aw=d.slice(0,-1).filter(better).length,md=median(d.slice(0,-1)),PTS=['WAPE','MAPE'].includes(k),fm=t=>(t>0?'+':'')+(PTS?num(t*100,1)+' points':mt.f(t));
  let ch='';const P=WN.pairs[A+' vs '+B]||WN.pairs[B+' vs '+A];
  if(k==='WAPE'&&P){const sw=P.a!==A,g=(b,x)=>sw?{a:b.p_b,b:b.p_a,s:b.p_same}:{a:b.p_a,b:b.p_b,s:b.p_same},bo=g(P.boot),bl=P.block?g(P.block):null;
   ch=`<p class="sum">Chances (${sh(A)} better / practically the same / ${sh(B)} better): ${chance(bo.a)} / ${chance(bo.s)} / ${chance(bo.b)}${bl?`; block bootstrap ${chance(bl.a)} / ${chance(bl.s)} / ${chance(bl.b)}`:''}.</p>`}
  else ch=`<p class="small">Bootstrap chances are stored for WAPE (any pair) and for the pairs on the metric slides.</p>`;
  o.innerHTML=`<p class="sum">${sh(A)} − ${sh(B)}: <b>${sh(A)} is better in ${aw===NP?'all '+NP:aw+' of '+NP} periods</b>. Middle gap (median) ${fm(md)}; average gap ${fm(mean(d.slice(0,-1)))}; final test ${fm(d[NP])}.</p>`+
   `<p class="legend nogloss"><span><i style="background:${COL[A]}"></i>${sh(A)} better</span><span><i style="background:${COL[B]}"></i>${sh(B)} better</span><span>framed bar = final test</span></p>`+
   stripSVG({d,aBetter:better,ca:COL[A],cb:COL[B],fmt:t=>fm(t).replace(' points',' pt'),na:sh(A),nb:sh(B),h:170})+ch;gloss(o)};
 el.querySelectorAll('select').forEach(s=>s.addEventListener('change',()=>{draw();s.blur()}));draw()}

/* ---------- the winner: mean ranks ---------- */
function ranksViz(el){const R=WN.ranks,ms=Object.keys(R).sort((a,b)=>R[a]-R[b]),W=600,H=34+ms.length*20,L=104,Rr=16,x=scale(1,MODELS.length,L,W-Rr);let s='';
 for(let r=1;r<=MODELS.length;r++)s+=`<line class="grid" x1="${x(r)}" x2="${x(r)}" y1="22" y2="${H-8}"/><text class="tick" x="${x(r)}" y="14" text-anchor="middle">${r}</text>`;
 const b=R[ms[0]];s+=`<line x1="${x(b)}" x2="${x(Math.min(MODELS.length,b+WN.cd))}" y1="26" y2="26" stroke="${TOK.ink}" stroke-width="3"/><text class="tick" x="${x(Math.min(MODELS.length,b+WN.cd))+4}" y="30">critical difference</text>`;
 ms.forEach((m,i)=>{const yy=46+i*21;s+=`<text class="tick" x="${L-8}" y="${yy+4}" text-anchor="end">${sh(m)}</text><circle class="hit" data-tip="${esc(m+': average rank '+f2(R[m]))}" cx="${x(R[m])}" cy="${yy}" r="7" fill="${COL[m]}"/><text class="val" x="${x(R[m])+11}" y="${yy+4}">${f2(R[m])}</text>`});
 const S=WN.scores,best=k=>Math.min(...ms.map(m=>S[m][k]));
 el.innerHTML=`<h3>Average rank over ${NP} periods (1 = lowest WAPE in a period)</h3>`+svgWrap(W,H,s)+
  '<h3>WAPE per model</h3>'+table(['Model','Average ± SD','Median','Final test'],ms.map(m=>[sh(m),{html:`${pct(S[m].mean)} ± ${pct(S[m].sd)}`,best:S[m].mean===best('mean')},{html:pct(S[m].median),best:S[m].median===best('median')},{html:pct(S[m].test),best:S[m].test===best('test')}]))}

/* ---------- history start ---------- */
function historyViz(el){const A=WN.scores,B=WN.h_scores,ms=MODELS.filter(m=>A[m]),W=560,rowH=34,H=20+ms.length*rowH,L=104,R=58,mx=Math.max(...ms.map(m=>Math.max(A[m].mean,B[m]?B[m].mean:0)))*1.05,x=scale(0,mx,L,W-R);let s='';
 ticks(0,mx,5).forEach(t=>{s+=`<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="4" y2="${H-14}"/><text class="tick" x="${x(t)}" y="${H-2}" text-anchor="middle">${pct(t,0)}</text>`});
 ms.forEach((m,i)=>{const yy=6+i*rowH;s+=`<text class="tick" x="${L-8}" y="${yy+16}" text-anchor="end">${sh(m)}</text>`;
  s+=`<rect class="hit" data-tip="${esc(m+', full history: '+pct(A[m].mean))}" x="${L}" y="${yy}" width="${x(A[m].mean)-L}" height="13" fill="${COL[m]}"/><text class="val" x="${x(A[m].mean)+4}" y="${yy+11}" style="font-size:10.5px">${pct(A[m].mean)}</text>`;
  if(B[m])s+=`<rect class="hit" data-tip="${esc(m+', history from June 2015: '+pct(B[m].mean))}" x="${L}" y="${yy+15}" width="${x(B[m].mean)-L}" height="13" fill="${COL[m]}" opacity=".45" stroke="${COL[m]}"/><text class="tick" x="${x(B[m].mean)+4}" y="${yy+26}">${pct(B[m].mean)}</text>`;
  else s+=`<text class="tick" x="${L+4}" y="${yy+26}">not run</text>`});
 el.innerHTML=`<h3>Average WAPE over ${NP} periods, two starts of the history</h3><p class="legend nogloss"><span><i style="background:${TOK['ink-2']}"></i>full sliding history</span><span><i style="background:${TOK['ink-2']};opacity:.45"></i>history from June 2015</span></p>`+svgWrap(W,H,s)}

/* ---------- classification: the shared cut-off ---------- */
const CM={idx:null,split:'cv',views:[]};
function cmPoints(sp){const S=C[sp],N=S.rows,P=S.surges,cal=S.calibration,pts=[];
 const mk=(cut,label,TP,FP)=>{const AL=TP+FP,FN=P-TP,TN=N-P-FP;return{cut,label,TP,FP,FN,TN,AL,acc:(TP+TN)/N,prec:AL?TP/AL:null,rec:TP/P,f1:AL&&TP?2*TP/(AL+P):0,fpr:FP/(N-P)}};
 pts.push(mk(0,'0% (alarm every time)',P,N-P));
 const cum=k=>({TP:Math.round(cal.slice(k).reduce((s,b)=>s+b.rows*b.real,0)),FP:Math.round(cal.slice(k).reduce((s,b)=>s+b.rows*(1-b.real),0))});
 for(let k=1;k<=5;k++){if(k===4){const r=C.rule['10'][sp];pts.push(mk(1/3,'33% (the €10 cut-off)',r.TP,r.FP))}const c=cum(k);pts.push(mk(k/10,k*10+'%',c.TP,c.FP))}
 pts.push(mk(1,'100% (never alarm)',0,0));return pts}
function cmHTML(){return `<div class="ctrl"><label>Raise the alarm when the chance of a surge is at least <b data-cut></b></label><input type="range" min="0" max="7" step="1" aria-label="cut-off"><div class="ticks" data-ticks></div>
 <div class="seg" role="group"><button type="button" data-sp="cv" aria-pressed="true">${NP} periods pooled</button><button type="button" data-sp="test" aria-pressed="false">Final test</button></div></div>`}
const TIPS={TP:'TP, true positive: alarm, and the surge came. A surge we caught.',FP:'FP, false positive: alarm, but no surge. A false alarm.',FN:'FN, false negative: no alarm, but the surge came. A missed surge.',TN:'TN, true negative: no alarm and no surge. A quiet day correctly quiet.'};
const HL={all:['TP','FP','FN','TN'],accuracy:['TP','TN'],precision:['TP','FP'],recall:['TP','FN'],f1:['TP','FP','FN']};
function cmInit(el,mode){const v={el,mode};el.innerHTML=(HL[mode]&&mode!=='all'?'<p class="cmnote nogloss">Example: the classifier at the cut-off below, not GB or Prophet</p>':'')+cmHTML()+'<div data-body></div>';
 const body=el$('[data-body]',el);
 if(HL[mode]){body.innerHTML=`<div class="cm"><div></div><div class="hd"><span>alarm</span></div><div class="hd"><span>quiet</span></div><div class="hd"><span>really a surge</span></div><div class="cell ok" data-c="TP" data-tip="${TIPS.TP}"><b></b><span>TP · surge we caught</span></div><div class="cell bad" data-c="FN" data-tip="${TIPS.FN}"><b></b><span>FN · missed surge</span></div><div class="hd"><span>no surge</span></div><div class="cell bad" data-c="FP" data-tip="${TIPS.FP}"><b></b><span>FP · false alarm</span></div><div class="cell ok" data-c="TN" data-tip="${TIPS.TN}"><b></b><span>TN · quiet day, correctly quiet</span></div></div><div data-sum></div>`}
 else body.innerHTML='<div data-ch></div><div data-sum></div>';
 v.range=el$('input',el);v.ticks=el$('[data-ticks]',el);
 v.range.addEventListener('input',()=>{CM.idx=+v.range.value;cmUpdate()});v.range.addEventListener('pointerup',()=>v.range.blur());
 el.querySelectorAll('[data-sp]').forEach(b=>b.addEventListener('click',()=>{CM.split=b.dataset.sp;cmUpdate();b.blur()}));
 CM.views.push(v)}
function cmUpdate(){const P=cmPoints(CM.split);if(CM.idx==null)CM.idx=P.findIndex(p=>p.cut===0.5);const p=P[CM.idx],S=C[CM.split],N=S.rows;
 CM.views.forEach(v=>{const el=v.el,mode=v.mode;v.range.value=CM.idx;
  v.ticks.innerHTML=P.map(q=>`<span>${q.cut===0?'0':q.cut===1?'1':f2(q.cut).replace(/^0/,'')}</span>`).join('');
  el$('[data-cut]',el).textContent=p.label;
  el.querySelectorAll('[data-sp]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.sp===CM.split)));
  const sum=el$('[data-sum]',el),A=(a)=>a==null?'undefined (no alarm)':pct(a);
  if(HL[mode]){const hl=HL[mode];el.querySelectorAll('[data-c]').forEach(c=>{const k=c.dataset.c;el$('b',c).textContent=f0(p[k]);c.classList.toggle('dim',!hl.includes(k)&&mode!=='all');c.classList.toggle('hl',hl.includes(k)&&mode!=='all')});
   const m={accuracy:[`(TP + TN) ÷ all = (${f0(p.TP)} + ${f0(p.TN)}) ÷ ${f0(N)}`,p.acc],precision:[`TP ÷ (TP + FP) = ${f0(p.TP)} ÷ (${f0(p.TP)} + ${f0(p.FP)})`,p.prec],recall:[`TP ÷ (TP + FN) = ${f0(p.TP)} ÷ (${f0(p.TP)} + ${f0(p.FN)})`,p.rec],f1:[`2TP ÷ (2TP + FP + FN) = ${f0(2*p.TP)} ÷ (${f0(2*p.TP)} + ${f0(p.FP)} + ${f0(p.FN)})`,p.f1]};
   if(mode==='all'){sum.innerHTML=`<div class="mrow"><div class="tile"><b>${pct(p.acc)}</b><span>accuracy</span></div><div class="tile"><b>${p.prec==null?'–':pct(p.prec)}</b><span>precision</span></div><div class="tile"><b>${pct(p.rec)}</b><span>recall</span></div><div class="tile"><b>${pct(p.f1)}</b><span>F1</span></div></div><p class="small">${f0(p.AL)} alarms among ${f0(N)} cases, of which ${f0(S.surges)} are surges (${pct(S.surges/N)}). Hover a box for its meaning.</p>`}
   else{sum.innerHTML=`<p class="big-num">${mode==='accuracy'?pct(m[mode][1]):A(m[mode][1])}</p><p class="sum">${m[mode][0]} (framed boxes)</p>`+
    (mode==='accuracy'?`<p class="small">Always saying “no surge” scores ${pct(M.test.extra.lazy_accuracy)} in the final test and catches nothing.</p>`:mode==='precision'?`<p class="small">Slide left: alarm every time and precision falls to the share of surges, ${pct(S.surges/N)}.</p>`:mode==='recall'?`<p class="small">Slide left and recall rises to 100%, because alarming every time catches every surge.</p>`:`<p class="small">F1 is high only when precision and recall are both decent: ${A(p.prec)} and ${pct(p.rec)} here.</p>`)}
  }else if(mode==='threshold'){const pts=P.filter(q=>q.prec!=null),bi=bestIdx(pts.map(q=>q.f1),'high'),b=pts[bi];
   el$('[data-ch]',el).innerHTML=lineChart({h:220,series:[{name:'precision',color:TOK.th,pts:pts.map(q=>[q.cut,q.prec]),dots:1},{name:'recall',color:TOK.warm,pts:P.map(q=>[q.cut,q.rec]),dots:1},{name:'F1',color:TOK.muted,pts:P.map(q=>[q.cut,q.f1]),dots:1,dash:'6 4'}],
    xmin:0,xmax:1,ymin:0,ymax:1,xfmt:v=>f1(v*100)+'%',yfmt:v=>f1(v*100)+'%',xlab:'cut-off (alarm from this chance of a surge)',ylab:'metric',vlines:[{x:p.cut,color:TOK.biz,dash:'',w:2}],marks:[{x:b.cut,y:b.f1,color:TOK.ds,label:'best F1 '+f3(b.f1)}]});
   sum.innerHTML=`<p class="sum">At ${p.label}: precision ${A(p.prec)}, recall ${pct(p.rec)}, F1 ${pct(p.f1)}, accuracy ${pct(p.acc)}.</p>`}
  else if(mode==='roc'){const pts=P.map(q=>[q.fpr,q.rec]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
   el$('[data-ch]',el).innerHTML=lineChart({h:175,series:[{name:'classifier',color:COL.Classifier,pts,dots:1}],xmin:0,xmax:1,ymin:0,ymax:1,xfmt:v=>f1(v*100)+'%',yfmt:v=>f1(v*100)+'%',xlab:'quiet cases falsely alarmed',ylab:'surges caught',diag:1,marks:[{x:p.fpr,y:p.rec,color:TOK.ink,label:p.label}]});
   sum.innerHTML=`<p class="sum">At this cut-off: ${pct(p.rec)} of surges caught, ${pct(p.fpr)} of quiet cases falsely alarmed. Classifier ROC-AUC, all ${CM.split==='cv'?NP+' periods pooled':'final test'}: <b>${f3(S.simple_cut.Classifier.AUC)}</b>. Dashed line = guessing.</p>`}
 });
 document.querySelectorAll('[data-study="threshold"]').forEach(e=>{e.innerHTML=STUDY.threshold();gloss(e)});
 gloss(document.querySelector('.slide[aria-hidden="false"]')||document.body)}
function cmViz(el,mode){cmInit(el,mode);cmUpdate()}
function aucbarsViz(el){const items=['Classifier','Prophet','Gradient boosting'].map(n=>{const a=agg(w=>C.auc_by_window[w][n]);return{label:sh(n),mean:a.mean,sd:a.sd,test:a.test,color:COL[n],tip:`${n}: ${f3(a.mean)} ± ${f3(a.sd)}; final test ${f3(a.test)}`}});
 el.innerHTML=`<h3>ROC-AUC per model, average of the ${NP} period scores</h3>`+barErr({items,fmt:f2,min:0.5,max:0.85,ref:{v:.5,label:'guessing 0.5'},h:150,clip:false})}

/* ---------- money ---------- */
const netAgg=(m,c)=>{const bw=C.curves[m][c].net_by_window;return{vals:PER.map(w=>bw[w]),mean:mean(PER.map(w=>bw[w])),sd:sd(PER.map(w=>bw[w])),test:bw[TW]}};
function netViz(el){const cases=Object.keys(C.curves.Classifier).filter(k=>/^\d+$/.test(k)),models=['Classifier','Prophet','Gradient boosting'];let cs=cases[1],mo='Classifier';
 el.innerHTML=`<div class="ctrl"><label>Model</label><div class="pick" data-mo>${models.map(m=>`<button type="button" data-v="${m}" aria-pressed="${m===mo}">${sh(m)}</button>`).join('')}</div><label>A false alarm costs (a caught surge earns €${C.gain})</label><div class="pick" data-cs>${cases.map(c=>`<button type="button" data-v="${c}" aria-pressed="${c===cs}">€${c}</button>`).join('')}</div></div><div data-ch></div><div data-sum></div>`;
 const draw=()=>{const cur=C.curves[mo],d=cur[cs],cuts=cur.cuts,best=d.best_net,pts=cuts.map((c,i)=>[c,d.net[i]]),a=netAgg(mo,cs);
  const vl=mo==='Classifier'?[{x:+cs/(+cs+C.gain),color:TOK.ds,dash:'5 4'}]:[];
  el$('[data-ch]',el).innerHTML=lineChart({h:165,series:[{name:`net gain, average of ${NP} periods`,color:COL[mo],pts,dots:1}],xmin:cuts[0],xmax:cuts[cuts.length-1],ymin:-Math.abs(best)*.7,ymax:Math.abs(best)*1.2,xfmt:v=>mo==='Classifier'?f0(v*100)+'%':f2(v),yfmt:v=>f0(v/1000)+'k',xlab:mo==='Classifier'?'cut-off (chance of a surge)':'cut-off (forecast ÷ usual sales)',ylab:'€ per 28 days',vlines:vl,
   marks:[{x:d.best_cut,y:d.best_net,color:TOK.warm,label:'best '+(mo==='Classifier'?f0(d.best_cut*100)+'%':f2(d.best_cut))},{x:d.test_peak_cut,y:d.test_peak_net,color:TOK.ink,hollow:1}]});
  const pos=a.vals.filter(v=>v>0).length;
  el$('[data-sum]',el).innerHTML=`<p class="sum"><b>Best cut-off ${mo==='Classifier'?pct(d.best_cut,0):f2(d.best_cut)}</b>: €${f0(a.mean)} ± ${f0(a.sd)} per 28 days over ${NP} periods (positive in ${pos} of ${NP}), €${f0(d.test_net)} in the final test.${mo==='Classifier'?` Formula cost ÷ (cost + gain) = ${pct(+cs/(+cs+C.gain),0)} (dashed).`:' A sales forecast is not a probability, so its cut-off is searched.'} Hollow dot = the peak of the final test alone.</p>`;gloss(el)};
 el.querySelectorAll('[data-mo] button').forEach(b=>b.addEventListener('click',()=>{mo=b.dataset.v;el.querySelectorAll('[data-mo] button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));draw();b.blur()}));
 el.querySelectorAll('[data-cs] button').forEach(b=>b.addEventListener('click',()=>{cs=b.dataset.v;el.querySelectorAll('[data-cs] button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));draw();b.blur()}));draw()}
function nvViz(el){const CC=D.costcurve,names=Object.keys(CC.scenarios),cols={[names[0]]:TOK.muted,[names[1]]:TOK.warm,[names[2]]:TOK.th};let g='fresh';
 el.innerHTML=`<div class="ctrl"><label>Product group</label><div class="pick"><button type="button" data-v="fresh" aria-pressed="true">Fresh food</button><button type="button" data-v="long" aria-pressed="false">Long-lasting goods</button></div></div><div data-ch></div><div data-sum></div>`;
 const draw=()=>{const series=[],marks=[],vl=[];let ymax=0,ymin=1e12;
  names.forEach(n=>{const sc=CC.scenarios[n][g],lv=Object.keys(sc.cost).map(Number).sort((a,b)=>a-b),pts=lv.map(l=>[l,sc.cost[l].cv_mean/1000]);pts.forEach(p=>{ymax=Math.max(ymax,p[1]);ymin=Math.min(ymin,p[1])});
   series.push({name:`${n}: cu ${f2(sc.cu)}, co ${f2(sc.co)}`,color:cols[n],pts,dots:1});vl.push({x:sc.critical,color:cols[n],dash:'3 4',w:1.6});
   const b=pts.reduce((a,p)=>p[1]<a[1]?p:a);marks.push({x:b[0],y:b[1],color:cols[n]})});
  el$('[data-ch]',el).innerHTML=lineChart({h:205,series,xmin:.1,xmax:1,ymin:Math.max(0,ymin*.8),ymax:ymax*1.05,xfmt:v=>f0(v*100)+'%',yfmt:v=>f0(v)+'k',xlab:'order level α (GB trained at this quantile)',ylab:'k€ per 28 days',marks,vlines:vl});
  el$('[data-sum]',el).innerHTML=`<p class="sum">Average of the ${NP} periods. ${names.map(n=>{const sc=CC.scenarios[n][g],b=Object.keys(sc.cost).reduce((a,l)=>sc.cost[l].cv_mean<sc.cost[a].cv_mean?l:a);return `${n}: critical ${f3(sc.critical)}, cheapest ${b}`}).join('; ')}.</p>`;gloss(el)};
 el.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{g=b.dataset.v;el.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));draw();b.blur()}));draw()}
const EUR=SG.cost.euros,ORD=[['P_mid','Prophet middle','Prophet'],['P_mk','Prophet + markup','Prophet'],['P_lvl','Prophet cost level','Prophet'],['G_mid','GB middle','Gradient boosting'],['G_mk','GB + markup','Gradient boosting'],['G_lvl','GB cost level','Gradient boosting'],['T_mid','GB tuned middle','Gradient boosting tuned'],['T_mk','GB tuned + markup','Gradient boosting tuned'],['T_lvl','GB tuned cost level','Gradient boosting tuned']];
function strategiesViz(el){const items=ORD.map(([k,l,m])=>{const x=EUR[k];return{label:l,mean:x.cv_mean/1000,sd:x.cv_sd/1000,test:x.test/1000,color:COL[m],tip:`${l}: €${f0(x.cv_mean)} ± ${f0(x.cv_sd)} per 28 days over ${NP} periods; final test €${f0(x.test)}`}});
 el.innerHTML=`<h3>Fresh food order cost, k€ per 28 days, middle prices (lower is better)</h3>`+barErr({items,fmt:v=>f0(v)+'k',lb:52});
 }
function costVerdicts(){const S=SG.cost.comparisons,sv=k=>1-S[k].ratio,w=(k,a,b)=>`${pct(Math.abs(sv(k)))} ${sv(k)>0?'cheaper':'dearer'}; ${rule1(S[k],a,b)}`;
 return `Tuned GB at the cost level against its middle forecast: ${w('t_rule_vs_middle','the cost level','the middle')}. Default GB: ${w('rule_vs_middle','the cost level','the middle')}. Cost level against a flat markup: tuned ${w('t_rule_vs_markup','the cost level','the markup')}; default ${w('rule_vs_markup','the cost level','the markup')}.`}

/* ---------- study tables ---------- */
function tblNumber(el){const ks=['MAE','RMSE','RMSLE','WAPE','MAPE','MASE','Bias','R2'],st={};ks.forEach(k=>st[k]=metricStats(k));
 const rows=MODELS.map(m=>[sh(m)].concat(ks.map(k=>{const mt=MET[k],b=bestIdx(MODELS.map(x=>st[k][x].mean),mt.high?'high':mt.zero?'zero':'low');return cell(st[k][m],mt.f,MODELS[b]===m,mt.sd)})));
 el.innerHTML=table(['Model'].concat(ks.map(lab)),rows)}
STUDY.winners=()=>{const ks=['MAE','RMSE','RMSLE','WAPE','MAPE','MASE','Bias','R2'];const by={};ks.forEach(k=>{const w=winner(k).m;(by[w]=by[w]||[]).push(lab(k))});return 'Best average: '+Object.keys(by).map(m=>`${sh(m)} on ${by[m].join(', ')}`).join('; ')+'.'};
function tblRange(el){const ks=[['coverage_sold','Coverage',v=>pct(v)],['width','Width',f0],['pinball10','Pinball P10',f1],['pinball90','Pinball P90',f1],['interval_score','Interval score',f0]];
 el.innerHTML=table(['Model'].concat(ks.map(k=>k[1])),RANGE.map(m=>[sh(m)].concat(ks.map(k=>cell(mw(m,k[0]),k[2],false)))))+`<p class="small">Promise: 80% coverage.</p>`}
STUDY.range=()=>{const g=mw('Gradient boosting','coverage_sold'),p=mw('Prophet','coverage_sold');return `Promised 80%: GB delivered ${pct(g.mean)} ± ${pct(g.sd)} (too wide, but closest), Prophet ${pct(p.mean)} ± ${pct(p.sd)} (too narrow). GB also sets the upper edge far better over the year.`};
const YN=MODELS.filter(m=>M.cv[m].accuracy!=null);
function yesnoRows(){const r={},g=f=>({acc:agg(w=>f(w).accuracy),prec:agg(w=>f(w).precision),rec:agg(w=>f(w).recall),f1:agg(w=>f(w).F1),auc:agg(w=>f(w).AUC)});
 YN.forEach(m=>r[sh(m)+' (+20% line)']=g(w=>M.windows[w][m]));
 r['Classifier at 50%']=g(w=>C.windows[w].simple_cut.Classifier);r['Classifier at 33%']=g(w=>Object.assign({},C.windows[w].rule['10'],{AUC:C.windows[w].simple_cut.Classifier.AUC}));return r}
function tblYesno(el){const r=yesnoRows(),ks=[['acc','accuracy'],['prec','precision'],['rec','recall'],['f1','F1'],['auc','AUC']],names=Object.keys(r);
 const rows=names.map(n=>[n].concat(ks.map(k=>{const b=bestIdx(names.map(x=>r[x][k[0]].mean),'high');return cell(r[n][k[0]],f3,names[b]===n)})));
 const lz=agg(w=>M.windows[w].extra.lazy_accuracy);rows.push(['Always “no surge”',cell(lz,f3,false),'–','0','0','–']);
 el.innerHTML=table(['Answer'].concat(ks.map(k=>k[1])),rows)}
STUDY.yesno=()=>{const r=yesnoRows(),lz=agg(w=>M.windows[w].extra.lazy_accuracy);return `Always saying “no surge” scores ${pct(lz.mean)} accuracy and catches nothing. The classifier at 50% has precision ${pct(r['Classifier at 50%'].prec.mean)} but recall of only ${pct(r['Classifier at 50%'].rec.mean)}; at 33% recall is ${pct(r['Classifier at 33%'].rec.mean)}. Same model, different cut-off, different winner.`};
function alarmRows(){const cases=Object.keys(C.curves.Classifier).filter(k=>/^\d+$/.test(k)),out={cases,rows:{}};
 ['Classifier','Prophet','Gradient boosting'].forEach(m=>out.rows[sh(m)+' (best cut-off)']=cases.map(c=>netAgg(m,c)));
 out.rows['Classifier at cost ÷ (cost + gain)']=cases.map(c=>agg(w=>{const r=C.windows[w].rule[c];return r.TP*C.gain-r.FP*+c}));return out}
function tblAlarm(el){const o=alarmRows(),names=Object.keys(o.rows);
 const rows=names.map(n=>[n].concat(o.cases.map((c,i)=>{const b=bestIdx(names.map(x=>o.rows[x][i].mean),'high');return cell(o.rows[n][i],f0,names[b]===n)})));
 el.innerHTML=table(['€ per 28 days'].concat(o.cases.map(c=>`false alarm costs €${c}`)),rows)+`<p class="small">A caught surge earns €${C.gain}. Best cut-offs are searched on the ${NP} periods; the final test is in brackets.</p>`}
STUDY.alarm=()=>{const o=alarmRows(),names=Object.keys(o.rows);const win=o.cases.map((c,i)=>names[bestIdx(names.map(n=>o.rows[n][i].mean),'high')]);
 return `Best earner at €${o.cases.join(', €')}: ${[...new Set(win)].join(' / ')}. The formula cut-off lands close to the searched best, because the classifier’s probabilities are calibrated.`};
function tblCost(el){const b=bestIdx(ORD.map(o=>EUR[o[0]].cv_mean),'low');
 el.innerHTML=table(['Ordering rule (fresh food, middle prices)','k€ per 28 days: average ± SD','Final test'],ORD.map(([k,l],i)=>[l,{html:`${f0(EUR[k].cv_mean/1000)} ± ${f0(EUR[k].cv_sd/1000)}`,best:i===b},f0(EUR[k].test/1000)]))}
STUDY.cost=()=>costVerdicts();

const VIZ={bars:barsViz,strip:stripViz,coverage:coverageViz,pinball:pinballViz,pinbars:pinbarsViz,tiles:tilesViz,studytiles:studyTiles,prices:pricesViz,contents:contentsViz,timeline:timelineViz,year:yearViz,paired:pairedViz,ranks:ranksViz,history:historyViz,
 cm:cmViz,aucbars:aucbarsViz,net:netViz,nv:nvViz,strategies:strategiesViz,'tbl-number':tblNumber,'tbl-range':tblRange,'tbl-yesno':tblYesno,'tbl-alarm':tblAlarm,'tbl-cost':tblCost};
document.querySelectorAll('[data-viz]').forEach(e=>{const [n,a]=e.dataset.viz.split(':');try{VIZ[n](e,a)}catch(err){e.textContent='chart error: '+err.message;console.error(n,err)}});
studyLines(document);

/* ---------- navigation ---------- */
const slides=[...document.querySelectorAll('.slide')];let cur=0;
const jump=document.getElementById('jump');jump.innerHTML=slides.map((s,i)=>`<option value="${i}">${i+1}. ${s.dataset.title}</option>`).join('');
function show(i,hash=true){cur=Math.max(0,Math.min(slides.length-1,i));slides.forEach((s,k)=>s.setAttribute('aria-hidden',String(k!==cur)));
 document.getElementById('progress').textContent=`${cur+1} / ${slides.length} · #${slides[cur].id}`;jump.value=cur;
 if(hash)history.replaceState(null,'','#'+slides[cur].id);slides[cur].scrollTop=0;hideTip();
 if(CM.views.length)cmUpdate()}
function fromHash(){const id=location.hash.slice(1),i=slides.findIndex(s=>s.id===id);show(i<0?0:i,false)}
document.getElementById('prev').onclick=()=>show(cur-1);document.getElementById('next').onclick=()=>show(cur+1);jump.onchange=()=>{show(+jump.value);jump.blur()};
function reveal(s){const a=s.querySelector('.answer'),b=s.querySelector('.reveal');if(a){a.hidden=!a.hidden;if(b)b.textContent=a.hidden?'Show the answer':'Hide the answer'}}
document.querySelectorAll('.reveal').forEach(b=>b.addEventListener('click',()=>reveal(b.closest('.slide'))));
document.addEventListener('keydown',e=>{const t=e.target;if(t.matches&&t.matches('select,textarea'))return;if(t.matches&&t.matches('input[type=range]')&&(e.key==='ArrowLeft'||e.key==='ArrowRight'))return;
 if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();show(cur+1)}else if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();show(cur-1)}
 else if(e.key==='Home'){show(0)}else if(e.key==='End'){show(slides.length-1)}else if(e.key==='r'||e.key==='R'){reveal(slides[cur])}});
if(new URLSearchParams(location.search).get('answers')==='1')document.querySelectorAll('.answer').forEach(a=>a.hidden=false);
addEventListener('hashchange',fromHash);
gloss(document.querySelector('main'));
fromHash();
"""

if __name__ == "__main__":
    build()
