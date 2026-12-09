"""Build the interactive metrics slide deck: ../docs/metrics_slides.html

Reads metrics.json, classify.json and costs.json (this folder), embeds them in one
self-contained HTML page and draws every chart in the browser from that data.
Pure standard library. Run from anywhere:

    python3 metrics/slides.py
"""
import json
from pathlib import Path
AUTHOR = '<!-- author-footer --><style>#author-footer{position:fixed;right:24px;bottom:76px;z-index:50;display:flex;align-items:center;gap:10px;padding:6px 14px 6px 6px;border-radius:999px;border:1px solid rgba(128,128,128,.35);background:rgba(128,128,128,.14);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);font:13px/1.25 system-ui,-apple-system,"Segoe UI",sans-serif;color:inherit;text-decoration:none}#author-footer img{width:34px;height:34px;border-radius:50%;object-fit:cover}#author-footer b{font-weight:600}#author-footer span span{opacity:.75}#author-footer:hover{border-color:#0a66c2}@media print{#author-footer{display:none}}</style><a id="author-footer" href="https://www.linkedin.com/in/moha-kashani/" target="_blank" rel="noopener" title="Questions? Ask me on LinkedIn"><img src="data:image/jpeg;base64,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" alt="Dr. Moha Kashani"><span><span>Questions? Ask me on LinkedIn</span><br><b>Dr. Moha Kashani</b></span></a><!-- /author-footer -->'

here = Path(__file__).parent
OUT = here.parent / "docs" / "metrics_slides.html"
data = {name: json.loads((here / f"{name}.json").read_text()) for name in ("metrics", "classify", "costs", "costcurve")}
SERIES = data["metrics"]["test"]["extra"]["rows"] // 28  # test rows = series x 28 days
REPO = "https://github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide"
TITLE = "Beyond Accuracy: Evaluating Forecasting Models for Business Decisions"
NAV_TITLE = "Beyond Accuracy: every metric explained"
_w = data["metrics"]["windows"]
_cv = sorted(_w)[:3]
WP, WG = (sum(_w[k][m]["WAPE"] for k in _cv) / 3 for m in ("Prophet", "Gradient boosting"))
GAIN = data["classify"]["gain"]
_prices = sorted(int(k) for k in data["classify"]["curves"]["Classifier"] if k.isdigit())
_sc = data["costs"]["assumptions"]["scenarios"]["Middle"]
SUBTITLE = f"Data Science course, DHBW — worked on {SERIES:,} real store × product sales series"

# ------------------------------------------------------------------ glossary (one object, shown on hover)
GLOSSARY = {
    "MAE": "Mean absolute error. Drop the plus and minus signs of every miss and average them. In units; lower is better.",
    "MedAE": "Median absolute error. The middle miss when all misses are sorted without signs. Ignores rare large misses.",
    "RMSE": "Root mean squared error. Square every miss, average, take the root. Big misses count extra. In units; lower is better.",
    "RMSLE": "Root mean squared logarithmic error. RMSE on a log scale, so it compares proportions instead of units. Zeros are fine.",
    "WAPE": "Weighted absolute percentage error: all missed units divided by all sold units. 'Off by 13 units per 100 sold.'",
    "MAPE": "Mean absolute percentage error: the percentage miss of each row, averaged. Every row counts the same; undefined at zero sales.",
    "sMAPE": "Symmetric MAPE: divides by the average of forecast and actual. Stays between 0% and 200%; any forecast on a zero day scores 200%.",
    "MASE": "Mean absolute scaled error: the miss divided by the miss of 'same weekday last week'. Below 1 beats that rule.",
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
    "specificity": "Of all normal days, how many passed quietly? TN ÷ (TN + FP).",
    "balanced accuracy": "The average of recall and specificity, so the rare answer counts as much as the common one.",
    "F1": "Harmonic mean of precision and recall: high only when both are high.",
    "MCC": "Matthews correlation coefficient. Uses all four boxes of the confusion matrix; 0 is guessing, 1 is perfect.",
    "ROC-AUC": "Area under the ROC curve = the chance that a random surge is ranked above a random quiet case. 0.5 is guessing, 1 is perfect.",
    "AUC": "Area under the ROC curve = the chance that a random surge is ranked above a random quiet case. 0.5 is guessing, 1 is perfect.",
    "ROC curve": "Plots the share of surges caught (recall) against the share of quiet cases falsely alarmed, for every cut-off.",
    "PR-AUC": "Area under the precision-recall curve. Guessing scores the share of surges, so it is stricter than ROC-AUC for rare events.",
    "cut-off": "The chance of a surge from which the model raises an alarm. A decision you make, not a property of the model.",
    "threshold": "The chance of a surge from which the model raises an alarm. A decision you make, not a property of the model.",
    "calibration": "Do cases given 25% really happen about 25% of the time? Needed before a probability drives a decision.",
    "Brier score": "Average of (probability − outcome)². RMSE for probabilities, without the root. 0 is perfect.",
    "log loss": "Punishes confident mistakes hard: saying 99% for something that does not happen costs far more than 60%.",
    "net gain": "TP × gain − FP × cost: the money an alarm earns compared with never acting. Missed surges count as zero.",
    "cross-validation": "Test on several periods instead of one. For time data you move forward: train before a date, test after it, repeat.",
    "rolling-origin": "Cross-validation for time data: the training cut-off date rolls forward, and each test window comes after it.",
    "window": "One 28-day test period that starts at a cutoff date. All data before it may be used for training, nothing after.",
    "cutoff": "The date from which a window starts: models see only data before it.",
    "final test": "The last window, used once at the end to check that the choice made on cross-validation still holds.",
    "SD": "Standard deviation: how far a typical window lies from the average. Here the spread of the three window scores.",
    "standard deviation": "How far a typical value lies from the average. Here the spread of the three window scores.",
    "error propagation": "How the uncertainty of two numbers combines in their difference: σΔ = √(σA² + σB²).",
    "baseline": "A simple rule every model must beat before it earns trust.",
    "seasonal moving average": "Average of the same weekday over the last few weeks. The traditional baseline here ('Weekday mean').",
    "seasonal naive": "Forecast = the value of the same weekday last week. The simplest seasonal baseline ('Last week').",
    "Prophet": "A model that fits one curve per series: trend, weekly pattern, holidays and promotions.",
    "gradient boosting": "Many small decision trees, each correcting the last. One model shared by all series.",
    "classifier": "A model trained to answer one yes/no question; it returns a probability, not a number of units.",
    "regression": "Predicting a number, such as units sold.",
    "classification": "Predicting a yes/no answer, such as 'will this surge?'.",
    "data leakage": "Scoring a model on information it has already seen, or that it could not know at forecast time. Makes scores look better than they are.",
    "Kaggle": "An online platform for data-science competitions. This data comes from its Store Sales competition.",
}

# ------------------------------------------------------------------ slide helpers
SLIDES = []  # (id, title, html)


# Sources worth reading, by key: (short label, link). Every link was checked to resolve.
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
    "hk2006": ("Hyndman & Koehler 2006, Another look at forecast accuracy measures", "https://doi.org/10.1016/j.ijforecast.2006.03.001"),
    "gneiting": ("Gneiting & Raftery 2007, Strictly proper scoring rules", "https://doi.org/10.1198/016214506000001437"),
    "koenker": ("Koenker & Bassett 1978, Regression quantiles", "https://doi.org/10.2307/1913643"),
    "sk-eval": ("scikit-learn user guide: model evaluation", "https://scikit-learn.org/stable/modules/model_evaluation.html"),
    "sk-thresh": ("scikit-learn user guide: tuning the decision threshold", "https://scikit-learn.org/stable/modules/classification_threshold.html"),
    "fawcett": ("Fawcett 2006, An introduction to ROC analysis", "https://doi.org/10.1016/j.patrec.2005.10.010"),
    "saito": ("Saito & Rehmsmeier 2015, Precision-recall vs ROC on imbalanced data", "https://doi.org/10.1371/journal.pone.0118432"),
    "chicco": ("Chicco & Jurman 2020, MCC vs F1 and accuracy", "https://doi.org/10.1186/s12864-019-6413-7"),
    "arrow": ("Arrow, Harris & Marschak 1951, Optimal inventory policy (newsvendor)", "https://doi.org/10.2307/1906813"),
}
# Which sources each slide points to.
READ = {
    "study": ["kaggle", "prophet", "lightgbm", "m5"], "cv": ["fpp-tscv", "tashman", "bergmeir"], "error-propagation": ["tashman"],
    "baselines": ["fpp-simple", "hk2006"], "mae": ["fpp-acc", "hk2006"], "rmse": ["fpp-acc", "hk2006"], "rmsle": ["sk-eval"],
    "wape": ["hk2006"], "mape": ["hk2006", "fpp-acc"], "bias": ["fpp-acc"], "r2": ["sk-eval"],
    "coverage": ["fpp-dist", "gneiting"], "pinball": ["fpp-dist", "gneiting", "koenker"],
    "confusion": ["sk-eval", "fawcett"], "accuracy": ["sk-eval", "chicco"], "precision": ["sk-eval", "saito"], "recall": ["sk-eval", "saito"],
    "f1": ["chicco"], "auc": ["fawcett", "saito"], "threshold": ["sk-thresh", "saito"], "net-gain": ["sk-thresh"],
    "newsvendor": ["arrow", "koenker"], "strategies": ["arrow", "koenker"], "cost-matrix": ["sk-thresh", "arrow"], "other-fields": ["arrow", "sk-thresh"],
}


def src(keys):
    links = " · ".join(f'<a href="{REFS[k][1]}" target="_blank" rel="noopener">{REFS[k][0]}</a>' for k in keys)
    return f'<p class="src">Read more: {links}</p>' if keys else ""


def add(id, kicker, title, body, cls="", nav=None):
    SLIDES.append((id, nav or title, f'<section class="slide {cls}" id="{id}" data-title="{nav or title}" aria-hidden="true" tabindex="-1">'
                              f'<div class="inner"><p class="kicker">{kicker}</p><h2>{title}</h2>{body}{src(READ.get(id, []))}</div></section>'))


def viz(name, extra=""):
    return f'<div class="viz card" data-viz="{name}"{extra}></div>'


def qa(question, items, study=None):
    """Question first, then a hidden answer: list of (label, text)."""
    dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in items)
    st = f'<p class="study" data-study="{study}"></p>' if study else ""
    return (f'<div class="qbox"><p class="qlabel">Question</p><p class="q">{question}</p>'
            f'<button class="reveal" type="button">Show the answer</button></div>'
            f'<div class="answer" hidden>{st}<dl>{dl}</dl></div>')


def metric(id, title, question, formula, plain, use, watch, chart, kicker="Regression: predicting a number", extra=""):
    text = qa(question, [("In plain words", plain), ("Formula", f'<code>{formula}</code>'), ("Use it when", use), ("Watch out", watch)], study=id)
    add(id, kicker, title, f'<div class="two"><div class="txt">{text}</div><div class="viz-col">{chart}{extra}</div></div>')


def study_slide(id, title, table, teaches, general, watch, kicker="Study summary"):
    cards = (f'<div class="three"><div class="note"><h3>What this study teaches</h3>{teaches}</div>'
             f'<div class="note"><h3>What the metric teaches in general</h3>{general}</div>'
             f'<div class="note warn"><h3>Watch out</h3>{watch}</div></div>')
    add(id, kicker, title, f'<p class="how">Cross-validation average ± SD over three windows; final test in brackets. Best average in bold.</p>{viz(table)}{cards}', "wide")


# ------------------------------------------------------------------ the slides
add("title", "Data Science course, DHBW", TITLE,
    f'<p class="lead">{SUBTITLE}</p>'
    '<div class="tiles" data-viz="tiles"></div>'
    '<p class="small">Use ← → to move. Every number on these slides is read from the study’s result files and drawn in your browser.</p>', "cover", NAV_TITLE)

add("how-to", "Start here", "How to use this deck",
    '<ul class="big"><li><b>← →</b> (or the buttons) move between slides; the address bar always shows the slide, so you can share a link such as <code>#precision</code>.</li>'
    '<li>Every slide starts with a <b>question</b>. Answer it yourself, then press <b>Show the answer</b> (or key <b>R</b>).</li>'
    '<li>Hover any <span class="term" data-k="precision">dotted-underlined term</span> to read its definition. Metric names are explained wherever they appear.</li>'
    '<li>Sliders and selectors are live: they recompute the numbers from the study data.</li>'
    '<li>Charts: a bar is the average over three test windows, the whisker is ±1 SD, the ◆ is the final test.</li></ul>'
    + viz("contents"))

add("study", "The study", "The study in one slide",
    '<div class="two"><div class="txt"><p class="lead">Daily sales of a grocery chain in Ecuador (Corporación Favorita, published on Kaggle): 54 stores × 33 product families. Each store × family is one series, forecast 28 days ahead.</p>'
    '<ul class="big"><li><b>Last week</b>: next Monday will be like last Monday.</li>'
    '<li><b>Weekday mean</b>: average of the last four Mondays.</li>'
    '<li><b>Prophet</b>: one fitted curve per series, with holidays and promotions.</li>'
    '<li><b>Gradient boosting</b>: one shared model of many small trees.</li>'
    '<li>Later a <b>classifier</b> joins to answer one yes/no question.</li></ul></div>'
    '<div class="viz-col"><div class="tiles" data-viz="studytiles"></div><p class="small">Question this deck keeps asking: which model is best? The honest answer is: best at what? Each metric is a different question.</p></div></div>')

add("types", "The study", "Three kinds of prediction",
    '<p class="lead">Before choosing a metric, ask what kind of answer the decision needs.</p>'
    '<div class="three"><div class="note"><h3>1. A number</h3><p>How many units will sell on Monday? (regression)</p><p class="small">Metrics: MAE, RMSE, RMSLE, WAPE, MAPE, bias, R².</p></div>'
    '<div class="note"><h3>2. A range</h3><p>Between which two numbers will sales fall, 8 days in 10? (P10 to P90)</p><p class="small">Metrics: coverage, width, pinball loss, interval score.</p></div>'
    '<div class="note"><h3>3. Yes or no</h3><p>Will this product sell at least 20% more than usual? (classification)</p><p class="small">Metrics: accuracy, precision, recall, F1, AUC, net gain.</p></div></div>'
    '<p class="small">The yes/no answer is made from the same sales: a surge is a day on or above 120% of the usual sales for that weekday.</p>')

add("cost-decision", "The study", "A forecast is only worth what the decision earns",
    '<div class="two"><div class="txt"><p class="q">Is a missing unit as bad as a leftover one? Is a false alarm as bad as a missed surge?</p>'
    '<p>Almost never. A shortage loses margin; a leftover is thrown away. A caught surge earns money; a false alarm costs staff time. So the last metrics of this deck put a <b>price</b> on each mistake and let the money choose.</p>'
    '<p class="small">The data has no prices. All costs here are assumptions, shown openly in three cases, from cheap to costly.</p></div>'
    + '<div class="viz-col">' + viz("prices") + '</div></div>')

add("cv", "Testing fairly", "How do we test a forecast fairly?",
    '<div class="two"><div class="txt">' + qa(
        "A model looks great on one month. Is it a good model, or did it get a lucky month? And how do we test a forecast of the future without peeking at it?",
        [("Rolling-origin cross-validation", "Train on everything before a cutoff date, forecast the next 28 days, measure the error. Move the cutoff forward and repeat. Three windows decide which model is best."),
         ("Final test", "One more window is kept back and used once, at the end, to check that the choice still holds."),
         ("Why mean ± SD", "An average alone hides how much a score moves from window to window. So every score is shown as the average ± the standard deviation of the three window scores."),
         ("Never shuffle", "With data over time, random days would let the model learn from the future.")])
    + '</div><div class="viz-col">' + viz("timeline") + viz("cvtable") + '</div></div>')

add("error-propagation", "Testing fairly", "Is a difference between two models real?",
    '<div class="two"><div class="txt">' + qa(
        f"Prophet scores {WP:.1%} WAPE, gradient boosting {WG:.1%}. Prophet wins, right? What would you need to know before saying so?",
        [("Difference of two models", "Δ = mA − mB. Each average has its own spread, so the difference has one too: <code>σΔ = √(σA² + σB²)</code> (error propagation)."),
         ("Rule of thumb", "|Δ| ≥ 2σΔ: reliable. |Δ| ≥ 1σΔ: a hint. Below that: noise."),
         ("Paired check", "Both models face the same windows, so also subtract per window and count the signs. The same sign in all windows is stronger evidence than a gap."),
         ("Be humble", "Three windows are too few for a formal test, and neighbouring months are not independent. Treat the verdict as a guide, never a proof.")])
    + '</div><div class="viz-col">' + viz("errprop") + '</div></div>')

add("baselines", "Regression: predicting a number", "Better than what? The baseline",
    '<div class="two"><div class="txt">' + qa(
        "A score has no meaning on its own. “13% wrong” is good only if the simple rules are clearly worse. What would you compare against?",
        [("Last week", "Next Monday = last Monday. This is the seasonal naive forecast."),
         ("Weekday mean", "Average of the last four same weekdays. This is a seasonal moving average: the traditional baseline of classical forecasting, a cousin of seasonal naive that smooths away one odd week."),
         ("The rule", "A model earns trust only by beating both baselines on the metric that matters, on several windows.")], study="baselines")
    + '</div><div class="viz-col">' + viz("bars:WAPE") + '</div></div>')

metric("mae", "MAE: how big is the miss, in units?",
       "Every store, product and day, each forecast is off by some units. What single number tells us how far off we are on average?",
       "MAE = mean of |forecast − actual|",
       "Drop the plus and minus signs, then average the miss. It is in units: 60 means “off by 60 units on an average row”.",
       "Each unit of error costs about the same, whichever side it falls.",
       "It is in units, so a miss of 5 on a product selling 5 a day looks the same as on one selling 5,000. Big sellers dominate the average.",
       viz("bars:MAE"))
metric("rmse", "RMSE: when big misses hurt most",
       "Forecast A misses by 30 units once and is perfect four times. Forecast B misses by 8 units every time. If one big miss stops a customer’s production line, which do you prefer?",
       "RMSE = √ mean of (forecast − actual)²",
       "Square each miss, average, take the square root. Squaring makes a big miss count much more: 30 becomes 900, while 8 becomes only 64.",
       "One large miss is worse than several small ones.",
       "A few big sellers can decide the score. RMSE is never below MAE; the wider the gap, the more a few huge misses dominate.",
       viz("bars:RMSE"))
metric("rmsle", "RMSLE: proportions, not units",
       "A product that sells 5 a day is missed by 5 units. A product that sells 5,000 a day is missed by 5 units. Should both count the same?",
       "RMSLE = √ mean of (log(1 + forecast) − log(1 + actual))²",
       "RMSE on a log scale: it compares proportions, so small products matter as much as big ones, and days with zero sales are fine.",
       "Slow and fast sellers are mixed. It is the official metric of the Kaggle competition this data comes from.",
       "Hard to turn into money, and a forecast that is too low is punished more than one that is too high by the same number of units.",
       viz("bars:RMSLE"))
metric("wape", "WAPE: missed units per 100 sold",
       "For every 100 units we sell, how many units are we off?",
       "WAPE = Σ|forecast − actual| ÷ Σ actual",
       "All missed units divided by all sold units. “Off by 13 units for every 100 we sell.” Big sellers dominate, as they do in the stock room.",
       "A headline score for a store or a chain, when total volume matters.",
       "It hides poor forecasts of small products.",
       viz("bars:WAPE"))
metric("mape", "MAPE: the miss in percent, row by row",
       "You sell 1 unit and forecast 3. How wrong is that in percent? And what if you forecast 0 when 10 are sold?",
       "MAPE = mean of |forecast − actual| ÷ actual",
       "The percentage miss of each row, then averaged: every row counts the same, small seller or big. Sell 1 and forecast 3: that row is 200% wrong; forecast 0 for 10 sold: 100%.",
       "Steady products far from zero, where each product matters equally.",
       "Undefined when sales are zero (only days with sales count here), and it favours forecasts that are too low: 0 for a sale of 10 is 100% wrong, 30 is 200% wrong.",
       viz("bars:MAPE"))
metric("bias", "Bias: do we lean high or low?",
       "Over four weeks, do we order too much or too little on average? Can a forecast that is wrong every single day have zero bias?",
       "Bias = Σ(forecast − actual) ÷ Σ actual",
       "Keep the plus and minus signs, add the misses, divide by total sales. Plus means too high, minus too low.",
       "Spotting a steady lean, which fills a warehouse or empties a shelf.",
       "Misses cancel out. +10 then −10 gives zero bias and is still wrong both times. Always read bias next to an error metric.",
       viz("bars:Bias"))
metric("r2", "R²: better than the average?",
       "Give every series one flat number, its recent average: no weekdays, no promotions, no model. What R² would that score?",
       "R² = 1 − Σ(forecast − actual)² ÷ Σ(actual − mean of actual)²",
       "How much better than always predicting the overall average: 1 is perfect, 0 is no better than the average, below 0 is worse.",
       "A quick check within one problem.",
       "It looks high easily. Stores and products differ hugely in size, so knowing the size already explains most of the variation: compare with a baseline before you are impressed.",
       viz("bars:R2"))

metric("coverage", "Coverage: can we trust the range?",
       "The forecast promises that 8 days in 10 sales land between P10 and P90. Do they?",
       "Coverage = rows with actual inside [P10, P90] ÷ all rows",
       "How often the real value really falls inside the range. An honest 80% range covers about 80%. Days with zero sales are left out, because a range starting at zero catches them too easily.",
       "Checking that a range is honest.",
       "Easy to cheat: “between zero and a million” is always right and never useful. Read it next to the width.",
       viz("coverage"), kicker="Range: predicting an interval",
       extra='<p class="small">Only Prophet’s range is stored in the study’s result file, so the chart shows Prophet.</p>')
metric("pinball", "Pinball loss: scoring one edge of the range",
       f"A missing unit costs €{_sc['long']['cu']:.2f} and a leftover only €{_sc['long']['co']:.2f}. Which edge of the range would you order, and how would you score that edge?",
       "pinball(q) = q × (actual − F) if actual is above F, otherwise (1 − q) × (F − actual)",
       "Scores one edge q of the range. For q = 0.9 each unit of sales above the edge costs 9 times as much as each unit of empty space below it: the edge should be high enough, but not needlessly high. The interval score scores the whole range: width plus 10 × every unit outside.",
       "Shortage and leftover cost different amounts, and to train or compare forecasts of a chosen level. This is exactly the order cost of the <a href='#newsvendor'>newsvendor</a> slide.",
       "Measured in units, so big sellers dominate. The right q is not 0.9 by habit: it comes from your costs.",
       viz("pinball") + viz("pinbars"), kicker="Range: predicting an interval")

add("confusion", "Classification: predicting yes or no", "The confusion matrix: four ways to be right or wrong",
    '<div class="two"><div class="txt">' + qa(
        "The alarm says “surge tomorrow” when the chance is above a cut-off. Every case ends in one of four boxes. Move the cut-off and watch the boxes: which numbers rise and which fall?",
        [("TP", "Alarm, and the surge came: a surge we caught."), ("FP", "Alarm, but no surge: a false alarm."),
         ("FN", "No alarm, but the surge came: a missed surge."), ("TN", "No alarm, no surge: a quiet day correctly quiet."),
         ("The trade", "A lower cut-off catches more surges but rings more false alarms. Every yes/no metric is built from these four numbers.")])
    + '</div><div class="viz-col"><div class="viz card" data-viz="cm:all"></div></div></div>')


def cm_slide(id, title, question, formula, plain, use, watch):
    metric(id, title, question, formula, plain, use, watch, '<div class="viz card" data-viz="cm:%s"></div>' % id,
           kicker="Classification: predicting yes or no")


cm_slide("accuracy", "Accuracy: share of answers that are right",
         "Someone who always says “no surge” is right about four days in five. Is that a good alarm?",
         "accuracy = (TP + TN) ÷ all", "Share of all answers that are right.",
         "Both answers are equally common.",
         "When the event is rare, accuracy mostly rewards you for ignoring it. Always saying “no” scores about as much as a real model while catching nothing.")
cm_slide("precision", "Precision: when the alarm rings, is it real?",
         "The alarm rings. How much would you bet that a surge really comes?",
         "precision = TP ÷ (TP + FP)", "Of all alarms, how many were real.",
         "Acting is expensive: a false alarm costs staff, stock or trust.",
         "Never quote precision without recall. Ring the alarm only once, on the surest case, and precision can be 100%.")
cm_slide("recall", "Recall: how many surges did we catch?",
         "Of all the surges that really came, how many did the alarm warn us about?",
         "recall = TP ÷ (TP + FN)", "Of all real surges, how many we caught (also called sensitivity).",
         "Missing an event is expensive.",
         "Ring the alarm every time and recall is 100%. It ignores false alarms, so it needs precision beside it.")
cm_slide("f1", "F1: one number for precision and recall",
         "Can we squeeze precision and recall into one number, so models can be ranked? What should it do if one of them is near zero?",
         "F1 = 2 × precision × recall ÷ (precision + recall)",
         "The harmonic mean of precision and recall: high only when both are high, and pulled down hard by the weaker one.",
         "One score for a rare event, before the prices are known.",
         "It weighs precision and recall equally, which is rarely true in money. A missed surge and a false alarm seldom cost the same.")

add("auc", "Classification: predicting yes or no", "ROC-AUC: ranking without a cut-off",
    '<div class="two"><div class="txt">' + qa(
        "Pick one surge day and one quiet day at random. How often does the model give the surge day the higher score? What number is that if the model is just guessing?",
        [("In plain words", "ROC-AUC is exactly that chance. 0.5 is guessing, 1 is a perfect ranking."),
         ("The curve", "The ROC curve plots recall against the share of quiet cases falsely alarmed, for every cut-off. The area under it is the AUC."),
         ("Use it when", "You compare models before the cut-off is chosen. Moving the cut-off slides along the curve; it does not change the AUC."),
         ("Watch out", "A good ranking does not say where to cut. And when events are rare, ROC-AUC flatters; PR-AUC is stricter.")], study="auc")
    + '</div><div class="viz-col"><div class="viz card" data-viz="cm:roc"></div>' + viz("aucbars") + '</div></div>')

add("threshold", "Classification: predicting yes or no", "The threshold: where do we draw the line?",
    '<div class="two"><div class="txt">' + qa(
        "Same classifier, different cut-off. Which cut-off is “best”? Does the answer change if you ask for the best F1, the best accuracy, or the most money?",
        [("Precision falls, recall rises", "As the cut-off drops the alarm catches more surges (recall up) but is wrong more often (precision down)."),
         ("The optimum depends on the question", "The marked point is the best F1 among the cut-offs on the slider. The best accuracy sits elsewhere (high cut-off), and the best money elsewhere again: see the next slide."),
         ("A decision, not a property", "The model gives a probability. The cut-off belongs to the business, because only the business knows what mistakes cost.")], study="threshold")
    + '</div><div class="viz-col"><div class="viz card" data-viz="cm:threshold"></div></div></div>')

add("net-gain", "Money", "Net gain: where does the alarm pay?",
    '<div class="two"><div class="txt">' + qa(
        f"A caught surge earns €{GAIN}. A false alarm costs €{_prices[0]}, €{_prices[1]} or €{_prices[2]}. A missed surge costs nothing extra. At which cut-off would you raise the alarm?",
        [("Formula", "<code>net gain = TP × gain − FP × cost</code>, per 28 days, compared with never acting."),
         ("When is an alarm worth it?", f"When the chance of a surge is above <code>cost ÷ (cost + gain)</code>. At €{_prices[1]} and €{GAIN} that is {_prices[1] / (_prices[1] + GAIN):.0%}, not 50%."),
         ("Search or formula", "For calibrated probabilities (the classifier) the formula lands close to the peak. A sales forecast is not a probability, so you have to search for its line."),
         ("Watch out", "Choose the cut-off on cross-validation, never on the final test. And the prices are guesses: try a low, a middle and a high one.")], study="netgain")
    + '</div><div class="viz-col"><div class="viz card" data-viz="net"></div></div></div>')

add("newsvendor", "Money", "The newsvendor: order the cost level, not the middle",
    '<div class="two"><div class="txt">' + qa(
        f"A missing unit costs €{_sc['fresh']['cu']:.2f} and a leftover €{_sc['fresh']['co']:.2f}. Is the best order the middle forecast? And what if a leftover costs only €{_sc['long']['co']:.2f}?",
        [("Critical ratio", f"<code>best level α = cu ÷ (cu + co)</code>: order the level that sales stay below with probability α. With €{_sc['fresh']['cu']:.2f} and €{_sc['fresh']['co']:.2f} that is {_sc['fresh']['alpha']:.0%}, below the middle; with €{_sc['long']['co']:.2f} it is {_sc['long']['alpha']:.0%}, well above."),
         ("Link to pinball loss", "The matching score is the <a href='#pinball'>pinball loss</a> with q set to α. A model can even be trained on it: that is quantile regression."),
         ("Reading the chart", "Gradient boosting was trained at six ordering levels. For each scenario the real cost curve bottoms out at or next to the critical ratio α (dotted line); the order level is on the x-axis.")], study="newsvendor")
    + '</div><div class="viz-col"><div class="viz card" data-viz="nv"></div></div></div>')

add("strategies", "Money", "Five ways to order: which is cheapest?",
    '<div class="two"><div class="txt">' + qa(
        "Order the middle forecast of Prophet, the middle of gradient boosting, gradient boosting plus a markup, Prophet at the cost level, or a gradient-boosting model trained on the cost. Which costs least?",
        [("Prophet / GB middle", "Order the middle forecast."), ("GB middle + markup", "Add one percentage markup per group, chosen on the other windows, never on the window being scored."),
         ("Prophet at cost level", "Prophet gives only P10, P50, P90, so the level is an approximation (a bell shape on the log scale)."),
         ("GB trained on cost", "Gradient boosting retrained with quantile loss at the cost level."),
         ("Careful", "A better middle forecast does not mean a cheaper order. The prices are assumptions.")], study="strategies")
    + '</div><div class="viz-col"><div class="viz card" data-viz="strategies"></div></div></div>')

study_slide("study-number", "Study summary: predicting a number", "tbl-number",
            '<p>No model wins every metric. <span data-study="winners"></span></p>',
            '<p>A metric is a question written as a formula. Choose the question first: size (MAE, WAPE), big misses (RMSE), proportions (RMSLE, MAPE), direction (bias), better than a reference (MASE, R²).</p>',
            '<p>When the SD is as large as the gap between two models, the gap may be noise (see <a href="#error-propagation">error propagation</a>). Three windows are few.</p>')
study_slide("study-range", "Study summary: predicting a range", "tbl-range",
            '<p data-study="range"></p>',
            '<p>A range is honest only if its coverage matches the promise, and useful only if it is narrow. The interval score and the pinball loss reward both.</p>',
            '<p>Coverage alone is easy to cheat. Only Prophet’s range is in the study file; ranges of other models were not scored here.</p>', "Study summary")
study_slide("study-yes-no", "Study summary: predicting yes or no", "tbl-yesno",
            '<p data-study="yesno"></p>',
            '<p>Use precision when a false alarm is expensive, recall when a miss is expensive, AUC to compare models before the cut-off, and a balanced metric when the event is rare.</p>',
            '<p>A cut-off is a decision, not a model property: the same classifier wins different metrics at different cut-offs.</p>')
study_slide("study-alarm", "Study summary: is the alarm worth money?", "tbl-alarm",
            '<p data-study="alarm"></p>',
            '<p>Net gain = TP × gain − FP × cost turns the confusion matrix into money and picks the cut-off. Act when the chance of a surge exceeds cost ÷ (cost + gain).</p>',
            '<p>The prices are invented. The cut-off is chosen on cross-validation and only checked on the final test.</p>')
study_slide("study-cost", "Study summary: what does a wrong quantity cost?", "tbl-cost",
            '<p data-study="cost"></p>',
            '<p>Order the level α = cu ÷ (cu + co) of the range, not the middle, and score it with pinball loss.</p>',
            '<p>Costs are assumptions, Prophet’s level is an approximation, and a better middle forecast is not a cheaper order. Money is in thousands of euro per 28 days for all stores and families.</p>')

add("cost-matrix", "Beyond retail", "One rule for numbers and alarms: price the two mistakes",
    '<div class="two"><div class="txt">' + qa(
        "A forecast feeds a yes/no decision. Which of the four outcomes cost money, and where should the cut-off sit?",
        [("The cost matrix", "Write a price into each cell. <b>TP</b>: the cost of acting on a real event. <b>FP</b>: acting for nothing (the overage). <b>FN</b>: missing the event (the underage). <b>TN</b>: usually 0."),
         ("General cut-off", "<code>act when p &gt; (c_FP − c_TN) ÷ ((c_FP − c_TN) + (c_FN − c_TP))</code>. With TP = TN = 0 this is <code>over ÷ (over + under)</code>."),
         ("Mirror of the newsvendor", "For a number, order the level <code>α = under ÷ (under + over)</code>. Same two prices, read from the other side."),
         ("Gain or cost view?", "Counting money earned (net gain) or money lost (cost) differs only by a constant: both pick the same cut-off and the same model.")])
    + '</div><div class="viz-col"><table class="tbl"><thead><tr><th></th><th>Event happens</th><th>No event</th></tr></thead><tbody>'
    '<tr><th>Alarm / act</th><td><b>TP</b>: cost of acting</td><td><b>FP</b>: overage (wasted action)</td></tr>'
    '<tr><th>No alarm</th><td><b>FN</b>: underage (missed event)</td><td><b>TN</b>: 0</td></tr></tbody></table>'
    '<p class="small">In this study: a false alarm is staff time or leftover stock (FP); a missed surge is lost sales (FN). The <a href="#net-gain">net-gain slide</a> uses the simplest version: gain per caught surge, cost per false alarm.</p></div></div>')

add("other-fields", "Beyond retail", "Same recipe, other fields",
    '<div class="two"><div class="txt"><ol class="big">'
    '<li><b>Name the decision.</b> What will someone do with the forecast?</li>'
    '<li><b>Name the two mistakes.</b> Too little and too much, or a missed event and a false alarm.</li>'
    '<li><b>Price both.</b> A rough guess beats none; try a low, middle and high price.</li>'
    '<li><b>Number or yes/no?</b> Number: plan at <code>α = under ÷ (under + over)</code>. Yes/no: act when <code>p &gt; over ÷ (over + under)</code>.</li>'
    '<li><b>Score with the matching metric.</b> Pinball loss at α, or net gain. Validate on rolling windows and check σΔ.</li></ol>'
    '<div class="note"><h3>Worked example: nurse staffing (illustrative numbers)</h3><p>An idle nurse hour costs €40, an understaffed hour €120. α = 120 ÷ (120 + 40) = 75%: plan for the need that is met on 3 shifts in 4, not for the middle.</p></div></div>'
    '<div class="viz-col"><table class="tbl"><thead><tr><th>Field</th><th>Too little / missed costs</th><th>Too much / false alarm costs</th><th>Answer</th></tr></thead><tbody>'
    '<tr><td>Hospital, call-centre staffing</td><td>Long waits, overtime</td><td>Idle staff</td><td>Number</td></tr>'
    '<tr><td>Spare parts</td><td>A stopped line</td><td>Tied-up capital</td><td>Number</td></tr>'
    '<tr><td>Energy trading</td><td>Buying at the peak price</td><td>Selling surplus cheaply</td><td>Number</td></tr>'
    '<tr><td>Fashion, seasonal goods</td><td>Lost sales</td><td>Markdowns</td><td>Number</td></tr>'
    '<tr><td>Fraud alerts</td><td>Missed fraud</td><td>A blocked good customer</td><td>Yes/no</td></tr>'
    '<tr><td>Machine maintenance</td><td>A breakdown</td><td>An unneeded service</td><td>Yes/no</td></tr>'
    '</tbody></table><p class="small">The retail study is one instance: a shortage is the underage, a leftover the overage.</p></div></div>', "wide")

add("cheat-sheet", "Close", "Cheat-sheet: which metric for which question?",
    '<table class="tbl cheat"><thead><tr><th>Your question</th><th>Use</th><th>Beware</th></tr></thead><tbody>'
    '<tr><td>How big is the miss, in units?</td><td>MAE (RMSE if one big miss is worse)</td><td>Big sellers dominate</td></tr>'
    '<tr><td>How big in percent of what we sell?</td><td>WAPE</td><td>Hides small products</td></tr>'
    '<tr><td>Do small products count as much as big ones?</td><td>RMSLE, MAPE</td><td>MAPE fails at zero and favours low forecasts</td></tr>'
    '<tr><td>Do we lean high or low?</td><td>Bias</td><td>Misses cancel out</td></tr>'
    '<tr><td>Is it better than a simple rule?</td><td>MASE, R², baseline</td><td>R² is high almost always</td></tr>'
    '<tr><td>Can we trust the range?</td><td>Coverage + width, interval score</td><td>Coverage alone is cheated by wide ranges</td></tr>'
    '<tr><td>Shortage and leftover cost differently?</td><td>Pinball loss at α = cu ÷ (cu + co)</td><td>The costs must be real</td></tr>'
    '<tr><td>Is the alarm right when it rings?</td><td>Precision</td><td>Ignores missed surges</td></tr>'
    '<tr><td>Do we catch the events?</td><td>Recall</td><td>Ignores false alarms</td></tr>'
    '<tr><td>One number for a rare event?</td><td>F1, MCC, balanced accuracy</td><td>Equal weights are rarely true in money</td></tr>'
    '<tr><td>Which model ranks events best?</td><td>ROC-AUC, PR-AUC</td><td>Does not choose the cut-off</td></tr>'
    '<tr><td>Can we trust the probability?</td><td>Calibration, Brier score, log loss</td><td>Good ranking can hide bad probabilities</td></tr>'
    '<tr><td>Where do we draw the line, and is it worth it?</td><td>Net gain vs cut-off</td><td>Choose on cross-validation, check once on the final test</td></tr>'
    '<tr><td>Is a difference real?</td><td>mean ± SD, σΔ, per-window signs</td><td>Three windows are few</td></tr>'
    '</tbody></table><p class="small">Recipe: write down the decision, price each mistake, pick the metric that weighs mistakes the same way, compare with a baseline, choose on cross-validation, check once on the final test.</p>', "wide")

add("references", "Close", "References: where to read further",
    '<div class="refs">' + "".join(f'<div><h3>{h}</h3><ul>' + "".join(f'<li><a href="{REFS[k][1]}" target="_blank" rel="noopener">{REFS[k][0]}</a></li>' for k in ks) + '</ul></div>'
                                   for h, ks in [('The data and the models', ['kaggle', 'prophet', 'lightgbm', 'm5']), ('Testing fairly', ['fpp-tscv', 'tashman', 'bergmeir']), ('Predicting a number', ['fpp-simple', 'fpp-acc', 'hk2006']), ('Predicting a range', ['fpp-dist', 'gneiting', 'koenker']), ('Predicting yes or no', ['sk-eval', 'fawcett', 'saito', 'chicco', 'sk-thresh']), ('From forecast to decision', ['arrow'])]) + '</div>'
    '<p class="small">Start with the free textbook <a href="https://otexts.com/fpp3/" target="_blank" rel="noopener">Forecasting: Principles and Practice (3rd ed.)</a>; read the papers for the proofs.</p>', "wide")

add("repo", "Close", "Run it yourself",
    f'<p class="lead">All code, the notebooks and the results behind these numbers are open.</p>'
    f'<p><a class="btn" href="{REPO}">{REPO}</a></p>'
    '<ul class="big"><li><a href="metrics_guide.html">Metrics course</a>: the long version with exercises.</li>'
    '<li><a href="index.html">Presentation</a> and <a href="series_explorer.html">series explorer</a>.</li></ul>'
    '<p class="small">The data has no prices and no stock records: every euro figure is an assumption, and the three windows plus one final test are a development backtest, not a final exam. Christmas is untested.</p>')

# ------------------------------------------------------------------ page shell (look of the course decks: DHBW red, grey, controls)
CSS = r"""
:root{--ink:#1a1a1a;--paper:#fff;--signal:#e2001a;--notice:#f2f1ef;--important:#9c4f4a;--important-tint:#f8ede9;--line:#5c6971;--soft:#c9cfd2}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--paper);color:var(--ink);font-family:Arial,"Helvetica Neue",sans-serif}
body{display:grid;grid-template-rows:minmax(0,1fr) auto;overflow:hidden;height:100dvh}
main{position:relative;min-height:0}
[hidden]{display:none!important}
.slide{position:absolute;inset:0;display:none;overflow:auto;padding:clamp(1rem,3vh,2.2rem) clamp(1.2rem,4.4vw,4.5rem) 1.5rem;border-top:3px solid var(--signal)}
.slide[aria-hidden="false"]{display:block;animation:arrive .3s ease-out}
@keyframes arrive{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.inner{max-width:1280px;margin:0 auto}
.kicker{margin:.2rem 0 .3rem;text-transform:uppercase;font-size:.78rem;font-weight:800;letter-spacing:.14em;color:var(--signal)}
h2{font-size:clamp(1.5rem,3.2vw,2.6rem);line-height:1.1;letter-spacing:-.02em;margin:.1rem 0 .9rem;max-width:36ch;text-wrap:balance}
.cover h2{font-size:clamp(1.9rem,4.4vw,3.6rem);max-width:24ch}
h3{margin:0 0 .4rem;font-size:1rem}
p{font-size:clamp(.98rem,1.4vw,1.2rem);line-height:1.45;margin:.4rem 0;max-width:62ch}
.lead{font-size:clamp(1.05rem,1.7vw,1.5rem);font-weight:500;max-width:52ch}
.small{font-size:.88rem;color:var(--line);max-width:78ch}
.src{font-size:.8rem;color:var(--line);max-width:none;margin-top:1.1rem;padding-top:.5rem;border-top:1px solid var(--soft);padding-right:290px}
.refs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.4rem 1.4rem}.refs ul{margin:.2rem 0 .6rem;padding-left:1.1rem}.refs li{font-size:.92rem;line-height:1.35;margin:.2rem 0}
@media(max-width:900px){.refs{grid-template-columns:1fr}.src{padding-right:0}}
.how{font-size:.9rem;color:var(--line);max-width:none;margin:0 0 .5rem}
ul.big{padding-left:1.2em;font-size:clamp(.95rem,1.35vw,1.15rem);line-height:1.45;max-width:70ch}ul.big li{margin:.3rem 0}ul.big li::marker{color:var(--signal)}
code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.88em;background:var(--notice);padding:.05em .3em}
a{color:var(--signal)}
.two{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:clamp(1rem,2.6vw,2.6rem);align-items:start}
.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem;margin-top:1rem}
@media(max-width:900px){.two,.three{grid-template-columns:1fr}}
.card{border:1px solid var(--soft);background:#fff;padding:.7rem .8rem;margin-bottom:.9rem;min-width:0}
.note{border-left:3px solid var(--line);background:var(--notice);padding:.7rem .9rem}.note p{font-size:.95rem}.note.warn{border-left-color:var(--important);background:var(--important-tint)}
.qbox{border-left:4px solid var(--signal);background:var(--notice);padding:.8rem 1rem;margin-bottom:.8rem}
.qlabel{margin:0;text-transform:uppercase;font-size:.72rem;font-weight:800;letter-spacing:.12em;color:var(--signal)}
.q{font-size:clamp(1.05rem,1.6vw,1.35rem);font-weight:600;margin:.3rem 0 .6rem}
button,.btn,select{font:inherit}
button.reveal,.seg button,.pick button{min-height:38px;padding:.35rem .8rem;border:1px solid var(--important);background:var(--important);color:#fff;font-weight:700;font-size:.85rem;cursor:pointer}
.seg,.pick{display:flex;flex-wrap:wrap;gap:.35rem;margin:.4rem 0}
.seg button,.pick button{background:#fff;color:var(--ink);border-color:var(--line)}
.seg button[aria-pressed="true"],.pick button[aria-pressed="true"]{background:var(--signal);border-color:var(--signal);color:#fff}
a.btn{display:inline-block;padding:.6rem .9rem;border:1px solid var(--signal);color:var(--signal);text-decoration:none;font-weight:700;word-break:break-all}
.answer{animation:arrive .25s ease-out}
dl{margin:.2rem 0}dt{margin-top:.6rem;text-transform:uppercase;font-size:.72rem;font-weight:800;letter-spacing:.1em;color:var(--line)}
dd{margin:.1rem 0 0;font-size:clamp(.95rem,1.3vw,1.12rem);line-height:1.45;max-width:62ch}
.study:empty{display:none}.study{border-left:3px solid var(--signal);padding:.4rem .8rem;background:var(--important-tint);font-size:.98rem;max-width:62ch}
.term{border-bottom:1px dotted var(--line);cursor:help}.term:hover,.term:focus{background:#fbe3e6;outline:none}
#tip{position:fixed;z-index:50;max-width:340px;padding:.55rem .75rem;background:#1a1a1a;color:#fff;font-size:.85rem;line-height:1.4;box-shadow:0 4px 14px rgba(0,0,0,.3);pointer-events:none;white-space:pre-line}
#tip b{color:#ff8a98}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:.6rem;margin:.8rem 0}
.tile{border:1px solid var(--soft);background:var(--notice);padding:.55rem .7rem}.tile b{display:block;font-size:1.5rem;color:var(--signal)}.tile span{font-size:.8rem;color:var(--line)}
svg{display:block;width:100%;height:auto}
svg text{font-family:Arial,sans-serif;fill:var(--ink)}svg .tick{font-size:11px;fill:var(--line)}svg .axl{font-size:11.5px;fill:var(--line)}svg .val{font-size:11.5px;font-weight:700}
svg .grid{stroke:#e6e8e9;stroke-width:1}svg .axis{stroke:var(--line);stroke-width:1.2}svg .zero{stroke:var(--ink);stroke-width:1.2}
svg .hit{cursor:help}svg .hit:hover{opacity:.82}
.legend{display:flex;flex-wrap:wrap;gap:.2rem .9rem;font-size:.8rem;color:var(--line);margin:.3rem 0}.legend i{display:inline-block;width:.8rem;height:.8rem;margin-right:.3rem;vertical-align:-1px}
.ctrl{display:grid;gap:.4rem;margin-bottom:.5rem}.ctrl label{font-size:.9rem}
input[type=range]{width:100%;accent-color:var(--signal)}
.ticks{display:flex;justify-content:space-between;font-size:.72rem;color:var(--line)}
select{padding:.3rem .4rem;border:1px solid var(--line);background:#fff;max-width:100%}
.cm{display:grid;grid-template-columns:5.5rem 1fr 1fr;gap:.35rem;align-items:stretch;margin:.5rem 0}
.cm .hd{font-size:.75rem;color:var(--line);display:flex;align-items:center;justify-content:center;text-align:center;font-weight:700}
.cell{border:2px solid var(--soft);padding:.5rem .6rem;text-align:center;cursor:help;transition:opacity .15s}
.cell b{display:block;font-size:clamp(1.1rem,2.2vw,1.8rem)}.cell span{font-size:.78rem;color:var(--line)}
.cell.ok{background:#eef1f2}.cell.bad{background:var(--important-tint)}.cell.dim{opacity:.3}.cell.hl{border-color:var(--signal)}
.big-num{font-size:2rem;font-weight:700;color:var(--signal);margin:.2rem 0}.sum{font-size:.95rem;max-width:none}
.mrow{display:grid;grid-template-columns:repeat(4,1fr);gap:.4rem}.mrow .tile b{font-size:1.15rem}
table.tbl{border-collapse:collapse;width:100%;font-size:clamp(.74rem,1vw,.95rem);margin:.4rem 0}
.tbl th,.tbl td{border:1px solid var(--soft);padding:.3rem .5rem;text-align:left;vertical-align:top}.tbl th{background:var(--notice)}
.tbl td small{display:block;color:var(--line);font-size:.8em}.tbl td.best{font-weight:800;color:var(--signal)}.tbl td.num{white-space:nowrap}
.tbl.cheat td:first-child{font-weight:700}
.verdict{display:inline-block;padding:.2rem .6rem;font-weight:800;color:#fff;background:var(--line)}.verdict.v2{background:#2f7d4f}.verdict.v1{background:#b7791f}.verdict.v0{background:var(--line)}
.wide .inner{max-width:1400px}
.toc{columns:2;font-size:.95rem;margin:.6rem 0;padding-left:1.1em}.toc li{margin:.15rem 0}
nav{min-height:56px;display:flex;align-items:center;gap:.7rem;padding:.4rem 1rem;border-top:1px solid var(--line);background:#fff}
nav button{min-width:44px;min-height:44px;border:1px solid currentColor;background:transparent;font-size:1.2rem;cursor:pointer}
nav button:focus-visible,.seg button:focus-visible,.reveal:focus-visible{outline:3px solid var(--signal);outline-offset:2px}
#deck-title{font-size:.95rem;color:var(--line);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
#jump{max-width:18rem}
#progress{margin-left:auto;font-family:ui-monospace,Menlo,monospace;font-size:.85rem;white-space:nowrap}
@media(max-width:720px){#deck-title,#jump{display:none}.toc{columns:1}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media print{html,body{display:block;height:auto;overflow:visible}main{position:static}.slide{display:block!important;position:static;page-break-after:always}.answer[hidden]{display:block!important}nav,.reveal{display:none}}
"""

JS = r"""
const D=JSON.parse(document.getElementById('data').textContent);
const M=D.metrics,C=D.classify,K=D.costs,GLOSS=JSON.parse(document.getElementById('gloss').textContent);
const NS='http://www.w3.org/2000/svg';
const WINS=Object.keys(M.windows).sort(),CVW=WINS.slice(0,3),TW=WINS[3];
const MODELS=['Last week','Weekday mean','Prophet','Gradient boosting'];
const COL={'Last week':'#c9cfd2','Weekday mean':'#8b979d','Prophet':'#e2001a','Gradient boosting':'#1a1a1a','Classifier':'#9c4f4a'};
const NAMES={R2:'R²'};
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const sd=a=>{const m=mean(a);return Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/(a.length-1))};
const agg=f=>{const v=CVW.map(f);return{vals:v,mean:mean(v),sd:sd(v),test:f(TW)}};
const mw=(model,k)=>agg(w=>M.windows[w][model][k]);
const MINUS='−';
const num=(v,d=0)=>{const s=Math.abs(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});return (v<0&&+s!==0?MINUS:'')+s};
const f1=v=>num(v,1),f2=v=>num(v,2),f3=v=>num(v,3),f0=v=>num(v,0);
const pct=(v,d=1)=>num(v*100,d)+'%';
const spct=v=>(v>0?'+':'')+pct(v);
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const MET={MAE:{f:f1,low:1},RMSE:{f:f1,low:1},MedAE:{f:f1,low:1},RMSLE:{f:f3,low:1},WAPE:{f:v=>pct(v),low:1},MAPE:{f:v=>pct(v),low:1},sMAPE:{f:v=>pct(v),low:1},
 MASE:{f:f2,low:1},Bias:{f:spct,sd:v=>pct(v),zero:1},R2:{f:f3,high:1,min:0.8,max:1}};
const lab=k=>NAMES[k]||k;
const scale=(d0,d1,r0,r1)=>v=>r0+(v-d0)*(r1-r0)/(d1-d0);
function ticks(lo,hi,n=5){const raw=(hi-lo)/n,mag=Math.pow(10,Math.floor(Math.log10(raw))),nr=raw/mag,st=(nr<1.5?1:nr<3?2:nr<7?5:10)*mag,out=[];
 for(let t=Math.ceil(lo/st-1e-9)*st;t<=hi+st*1e-9;t+=st)out.push(+t.toFixed(10));return out}
const el$=(sel,root=document)=>root.querySelector(sel);

/* ---------- glossary tooltips ---------- */
const tip=document.getElementById('tip');
const gkeys=Object.keys(GLOSS),glow={};gkeys.forEach(k=>glow[k.toLowerCase()]=k);
const greg=new RegExp('(?<![A-Za-z0-9])('+gkeys.sort((a,b)=>b.length-a.length).map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![A-Za-z0-9])','gi');
function gloss(root){
 const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){
  if(!n.nodeValue.trim())return NodeFilter.FILTER_REJECT;
  return n.parentElement.closest('svg,script,style,button,select,option,textarea,code,a,.term,.nogloss,#tip')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}});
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
function barErr(o){ // items:{label,mean,sd,test,color,tip}
 const W=560,H=320,L=58,R=14,T=22,B=74,it=o.items,fmt=o.fmt;
 let lo=o.min!=null?o.min:Math.min(0,...it.map(i=>i.mean-(i.sd||0))),hi=o.max!=null?o.max:Math.max(...it.map(i=>Math.max(i.mean+(i.sd||0),i.test==null?-1e9:i.test)))*1.12;
 if(o.min==null&&hi<=0)hi=0;
 const y=scale(lo,hi,H-B,T),band=(W-L-R)/it.length,bw=Math.min(70,band*.56);let s='';
 ticks(lo,hi,5).forEach(t=>{s+=`<line class="grid" x1="${L}" x2="${W-R}" y1="${y(t)}" y2="${y(t)}"/><text class="tick" x="${L-6}" y="${y(t)+4}" text-anchor="end">${fmt(t)}</text>`});
 const base=y(Math.max(lo,Math.min(0,hi)));s+=`<line class="${lo<0?'zero':'axis'}" x1="${L}" x2="${W-R}" y1="${lo<0?y(0):H-B}" y2="${lo<0?y(0):H-B}"/>`;
 if(o.ref){s+=`<line x1="${L}" x2="${W-R}" y1="${y(o.ref.v)}" y2="${y(o.ref.v)}" stroke="#e2001a" stroke-dasharray="5 4"/><text class="tick" x="${W-R}" y="${y(o.ref.v)-4}" text-anchor="end" style="fill:#e2001a">${esc(o.ref.label)}</text>`}
 it.forEach((i,k)=>{const cx=L+band*(k+.5),y0=y(Math.max(lo,Math.min(0,hi))),y1=y(i.mean),top=Math.min(y0,y1),h=Math.abs(y0-y1);
  s+=`<g class="hit" data-tip="${esc(i.tip||'')}"><rect x="${cx-bw/2}" y="${top}" width="${bw}" height="${Math.max(h,1)}" fill="${i.color}"/>`;
  if(i.sd!=null){const a=y(i.mean+i.sd),b=y(i.mean-i.sd);s+=`<line x1="${cx}" x2="${cx}" y1="${a}" y2="${b}" stroke="#1a1a1a" stroke-width="1.6"/><line x1="${cx-6}" x2="${cx+6}" y1="${a}" y2="${a}" stroke="#1a1a1a" stroke-width="1.6"/><line x1="${cx-6}" x2="${cx+6}" y1="${b}" y2="${b}" stroke="#1a1a1a" stroke-width="1.6"/>`}
  if(i.test!=null){const ty=y(i.test);s+=`<path d="M${cx} ${ty-6}L${cx+6} ${ty}L${cx} ${ty+6}L${cx-6} ${ty}Z" fill="#fff" stroke="#1a1a1a" stroke-width="1.6"/>`}
  const vy=(i.mean>=0?(y(i.mean+(i.sd||0))-6):(y(i.mean-(i.sd||0))+14));
  s+=`<text class="val" x="${cx}" y="${Math.max(12,Math.min(H-B-4,vy))}" text-anchor="middle">${fmt(i.mean)}</text></g>`;
  const words=String(i.label).split(' ');words.forEach((wd,j)=>{s+=`<text class="tick" x="${cx}" y="${H-B+16+j*13}" text-anchor="middle">${esc(wd)}</text>`})});
 const note=o.min!=null&&o.min>0?`<text class="tick" x="${L}" y="12" style="fill:#e2001a">axis starts at ${fmt(o.min)}</text>`:'';
 return `<p class="legend nogloss"><span>bar = average of 3 windows</span><span>whisker = ±1 SD</span><span>◇ = final test</span></p>`+svgWrap(W,H,s+note)}
function lineChart(o){
 const W=o.w||560,H=o.h||300,L=58,R=18,T=18,B=46,x=scale(o.xmin,o.xmax,L,W-R),y=scale(o.ymin,o.ymax,H-B,T),id='c'+Math.random().toString(36).slice(2,7);let s='';
 ticks(o.ymin,o.ymax,5).forEach(t=>{s+=`<line class="${t===0?'zero':'grid'}" x1="${L}" x2="${W-R}" y1="${y(t)}" y2="${y(t)}"/><text class="tick" x="${L-6}" y="${y(t)+4}" text-anchor="end">${o.yfmt(t)}</text>`});
 ticks(o.xmin,o.xmax,6).forEach(t=>{s+=`<line class="grid" x1="${x(t)}" x2="${x(t)}" y1="${T}" y2="${H-B}"/><text class="tick" x="${x(t)}" y="${H-B+15}" text-anchor="middle">${o.xfmt(t)}</text>`});
 s+=`<line class="axis" x1="${L}" x2="${L}" y1="${T}" y2="${H-B}"/><line class="axis" x1="${L}" x2="${W-R}" y1="${H-B}" y2="${H-B}"/>`;
 s+=`<text class="axl" x="${(L+W-R)/2}" y="${H-6}" text-anchor="middle">${esc(o.xlab||'')}</text><text class="axl" transform="translate(13 ${(T+H-B)/2}) rotate(-90)" text-anchor="middle">${esc(o.ylab||'')}</text>`;
 s+=`<clipPath id="${id}"><rect x="${L}" y="${T}" width="${W-L-R}" height="${H-B-T}"/></clipPath><g clip-path="url(#${id})">`;
 if(o.diag)s+=`<line x1="${x(0)}" y1="${y(0)}" x2="${x(1)}" y2="${y(1)}" stroke="#9aa5ab" stroke-dasharray="5 4"/>`;
 (o.vlines||[]).forEach(v=>{s+=`<line x1="${x(v.x)}" x2="${x(v.x)}" y1="${T}" y2="${H-B}" stroke="${v.color||'#5c6971'}" stroke-dasharray="${v.dash||'5 4'}" stroke-width="${v.w||1.4}"/>`});
 o.series.forEach(se=>{const pts=se.pts.filter(p=>p[1]!=null);s+=`<path d="${pts.map((p,i)=>(i?'L':'M')+x(p[0]).toFixed(1)+' '+y(p[1]).toFixed(1)).join('')}" fill="none" stroke="${se.color}" stroke-width="${se.w||2.4}"${se.dash?` stroke-dasharray="${se.dash}"`:''}/>`;
  if(se.dots){const many=pts.length>30;pts.forEach(p=>{s+=`<circle class="hit" cx="${x(p[0])}" cy="${y(p[1])}" r="${many?4:4.5}" fill="${many?'transparent':se.color}" data-tip="${esc(se.name+' at '+o.xfmt(p[0])+': '+o.yfmt(p[1]))}"/>`})}});
 s+='</g>';
 (o.marks||[]).forEach(m=>{const px=x(m.x),py=y(m.y);s+=`<circle cx="${px}" cy="${py}" r="6.5" fill="${m.hollow?'#fff':m.color}" stroke="${m.color}" stroke-width="2.4"/>`;
  if(m.label)s+=`<text class="val" x="${Math.min(W-R-4,Math.max(L+4,px))}" y="${py+(m.dy||-11)}" text-anchor="${px>W-110?'end':px<L+110?'start':'middle'}">${esc(m.label)}</text>`});
 const lg=`<p class="legend nogloss">${o.series.map(se=>`<span><i style="background:${se.color}"></i>${esc(se.name)}</span>`).join('')}</p>`;
 return lg+svgWrap(W,H,s)}
const ci=(p)=>p.mean==null?'':`${p.f(p.mean)} ± ${p.f(p.sd)} <small>(${p.f(p.test)})</small>`;
function bestIdx(vals,mode){let b=0;vals.forEach((v,i)=>{if(v==null)return;const a=mode==='high'?-v:mode==='zero'?Math.abs(v):v,c=vals[b]==null?Infinity:(mode==='high'?-vals[b]:mode==='zero'?Math.abs(vals[b]):vals[b]);if(a<c)b=i});return b}
function table(head,rows,cls=''){return `<table class="tbl ${cls}"><thead><tr>${head.map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map((c,i)=>`<td class="${i?'num':''}${c&&c.best?' best':''}">${c&&c.html!=null?c.html:c}</td>`).join('')}</tr>`).join('')}</tbody></table>`}
function cell(p,f,best,fsd){return{html:`${f(p.mean)} ± ${(fsd||f)(p.sd)}<small>(${f(p.test)})</small>`,best}}

/* ---------- viz: regression bars ---------- */
function metricStats(k){const o={};MODELS.forEach(m=>o[m]=mw(m,k));return o}
function barsViz(el,k){const mt=MET[k],st=metricStats(k),items=MODELS.map(m=>({label:m,mean:st[m].mean,sd:st[m].sd,test:st[m].test,color:COL[m],
  tip:`${m}: ${mt.f(st[m].mean)} ± ${(mt.sd||mt.f)(st[m].sd)} over the three windows (${CVW.map((w,i)=>mt.f(st[m].vals[i])).join(', ')}); final test ${mt.f(st[m].test)}`}));
 const o={items,fmt:mt.f};
 if(k==='R2'){o.min=mt.min;o.max=mt.max;const fl=agg(w=>M.windows[w].extra.r2_flat_average);o.ref={v:fl.mean,label:'flat average of each series: '+f3(fl.mean)}}
 el.innerHTML=`<h3>${lab(k)} per model</h3>`+barErr(o)}
function winner(k){const st=metricStats(k),mt=MET[k],vals=MODELS.map(m=>st[m].mean),b=bestIdx(vals,mt.high?'high':mt.zero?'zero':'low');return{m:MODELS[b],st,mt}}
function line(k,m){const {st,mt}=winner(k);return `${m} ${mt.f(st[m].mean)} ± ${(mt.sd||mt.f)(st[m].sd)} (${mt.f(st[m].test)})`}
const STUDY={
 mae(){const w=winner('MAE');return `<b>This study:</b> best average MAE is ${line('MAE',w.m)}; Last week ${line('MAE','Last week')}. Final test in brackets.`},
 rmse(){const w=winner('RMSE'),p=mw('Prophet','MAE').mean,r=mw('Prophet','RMSE').mean;return `<b>This study:</b> best is ${line('RMSE',w.m)}. For Prophet RMSE is ${f1(r/p)} times its MAE, so a few very large misses (mostly big sellers) sit among many small ones.`},
 rmsle(){const w=winner('RMSLE');return `<b>This study:</b> best is ${line('RMSLE',w.m)}, ahead of Prophet at ${line('RMSLE','Prophet').split(' ').slice(1).join(' ')}. Small products weigh more here than in RMSE, so the winner can change.`},
 wape(){const w=winner('WAPE'),a=mw('Prophet','WAPE').mean;return `<b>This study:</b> best is ${line('WAPE',w.m)}: about ${f0(a*100)} missed units per 100 sold.`},
 mape(){const w=winner('MAPE');return `<b>This study:</b> best is ${line('MAPE',w.m)}. The same Prophet forecast is ${pct(mw('Prophet','WAPE').mean)} wrong by WAPE but ${pct(mw('Prophet','MAPE').mean)} by MAPE: when someone quotes a percentage, ask which one.`},
 bias(){const w=winner('Bias');return `<b>This study:</b> closest to zero is ${line('Bias',w.m)}. One window is not enough to judge a lean: compare each model’s sign across the three windows (hover the bars).`},
 r2(){const w=winner('R2'),fl=agg(x=>M.windows[x].extra.r2_flat_average);return `<b>This study:</b> best is ${line('R2',w.m)}. But a flat average per series, with no model at all, already scores ${f3(fl.mean)} ± ${f3(fl.sd)}. R² is high because stores differ hugely in size.`},
 baselines(){const a=mw('Weekday mean','WAPE').mean,l=mw('Last week','WAPE').mean,p=mw('Prophet','WAPE').mean,g=mw('Gradient boosting','WAPE').mean;
  return `<b>This study (WAPE):</b> Last week ${pct(l)}, Weekday mean ${pct(a)} (the better baseline), Prophet ${pct(p)} and gradient boosting ${pct(g)}. Prophet misses ${f0((1-p/a)*100)}% fewer units than the weekday mean; gradient boosting ${f0((1-g/a)*100)}% fewer.`},
 coverage(){const c=agg(w=>M.windows[w].Prophet.coverage_sold);return `<b>This study:</b> Prophet’s 80% range caught ${pct(c.mean)} ± ${pct(c.sd)} in cross-validation and ${pct(c.test)} in the final test: a little too narrow, so it over-promises.`},
 pinball(){const a=mw('Prophet','pinball10'),b=mw('Prophet','pinball90'),w=mw('Prophet','width'),i=mw('Prophet','interval_score');return `<b>This study (Prophet):</b> pinball loss of the P10 edge ${f1(a.mean)} ± ${f1(a.sd)}, of the P90 edge ${f1(b.mean)} ± ${f1(b.sd)}; average width ${f1(w.mean)} units; interval score ${f1(i.mean)} ± ${f1(i.sd)} (final test ${f1(i.test)}).`},
 auc(){const m=['Classifier','Prophet','Gradient boosting'].map(n=>{const a=agg(w=>C.auc_by_window[w][n]);return `${n} ${f3(a.mean)} ± ${f3(a.sd)} (${f3(a.test)})`});return `<b>This study:</b> ${m.join('; ')}. The classifier ranks surges best, and it wins in every single window.`},
 accuracy(){const r=yesnoRows(),lz=agg(w=>M.windows[w].extra.lazy_accuracy);return `<b>This study:</b> always saying “no surge” scores ${pct(lz.mean)} ± ${pct(lz.sd)}. Prophet ${pct(r['Prophet (+20% line)'].acc.mean)}, gradient boosting ${pct(r['Gradient boosting (+20% line)'].acc.mean)}, classifier at 50% ${pct(r['Classifier at 50%'].acc.mean)}: only a few points above doing nothing.`},
 precision(){const r=yesnoRows();return `<b>This study:</b> classifier at 50% ${pct(r['Classifier at 50%'].prec.mean)} ± ${pct(r['Classifier at 50%'].prec.sd)}; at 33% ${pct(r['Classifier at 33%'].prec.mean)}; Prophet ${pct(r['Prophet (+20% line)'].prec.mean)}; gradient boosting ${pct(r['Gradient boosting (+20% line)'].prec.mean)}; Last week ${pct(r['Last week'].prec.mean)}.`},
 recall(){const r=yesnoRows();return `<b>This study:</b> classifier at 50% ${pct(r['Classifier at 50%'].rec.mean)} ± ${pct(r['Classifier at 50%'].rec.sd)}, at 33% ${pct(r['Classifier at 33%'].rec.mean)}; Prophet ${pct(r['Prophet (+20% line)'].rec.mean)}; gradient boosting ${pct(r['Gradient boosting (+20% line)'].rec.mean)}; Last week ${pct(r['Last week'].rec.mean)}.`},
 f1(){const r=yesnoRows();return `<b>This study:</b> classifier at 33% ${f3(r['Classifier at 33%'].f1.mean)} ± ${f3(r['Classifier at 33%'].f1.sd)}, at 50% ${f3(r['Classifier at 50%'].f1.mean)}; Prophet ${f3(r['Prophet (+20% line)'].f1.mean)}; gradient boosting ${f3(r['Gradient boosting (+20% line)'].f1.mean)}; Last week ${f3(r['Last week'].f1.mean)}.`},
 threshold(){const P=cmPoints(CM.split),b=P.map(p=>p.f1);const i=bestIdx(b,'high'),ia=bestIdx(P.map(p=>p.acc),'high');return `<b>This study (classifier):</b> among the cut-offs on the slider the best F1 is ${f3(P[i].f1)} at ${P[i].label}; best accuracy is ${pct(P[ia].acc)} at ${P[ia].label}, where recall is only ${pct(P[ia].rec)}.`},
 netgain(){return `<b>This study:</b> pick a model and a price of a false alarm; the dashed line is the formula, the dot the best cut-off found on cross-validation.`},
 newsvendor(){const s=K.assumptions.scenarios;return `<b>This study:</b> α for fresh food is ${Object.keys(s).map(n=>`${f2(s[n].fresh.alpha)} (${n})`).join(', ')}; for long-lasting goods ${Object.keys(s).map(n=>`${f2(s[n].long.alpha)}`).join(', ')}.`},
 strategies(){return '<b>This study:</b> '+STUDY.cost()},
};
function studyLines(root){root.querySelectorAll('[data-study]').forEach(e=>{const f=STUDY[e.dataset.study];if(f){e.innerHTML=f();gloss(e)}})}

/* ---------- other regression-side viz ---------- */
function coverageViz(el){const it=WINS.map((w,i)=>({label:i<3?'Window '+(i+1):'Final test',mean:M.windows[w].Prophet.coverage_sold,color:i<3?COL.Prophet:'#1a1a1a',tip:`${w}: coverage ${pct(M.windows[w].Prophet.coverage_sold)}`}));
 el.innerHTML=`<h3>Prophet: share of days inside the 80% range</h3><p class="legend nogloss"><span style="color:#e2001a">dashed line = the promise, 80%</span></p>`+barErr({items:it,fmt:v=>pct(v,0),min:0,max:1,ref:{v:.8,label:'promise 80%'}})}
function pinbarsViz(el){const g=(k)=>CVW.concat([TW]).map(w=>M.windows[w].Prophet[k]);const ws=CVW.concat([TW]);
 el.innerHTML='<h3>Prophet: pinball loss per window</h3>'+table(['Window','P10 edge','P90 edge','Width','Interval score'],ws.map((w,i)=>[i<3?'Window '+(i+1)+' ('+w+')':'Final test ('+w+')',f1(M.windows[w].Prophet.pinball10),f1(M.windows[w].Prophet.pinball90),f1(M.windows[w].Prophet.width),f1(M.windows[w].Prophet.interval_score)]))}
function pinballViz(el){const al=K.assumptions.alphas;let q=al[al.length-2];
 el.innerHTML=`<h3>The shape of the pinball loss</h3><div class="ctrl"><label>Edge level q: <b data-q></b> <span class="small" data-r></span></label><input type="range" min="0" max="${al.length-1}" step="1" value="${al.length-2}"><div class="ticks">${al.map(a=>`<span>${a}</span>`).join('')}</div></div><div data-ch></div>`;
 const draw=()=>{const qq=al[+el$('input',el).value];el$('[data-q]',el).textContent=qq;el$('[data-r]',el).textContent=`above the edge costs ${f2(qq/(1-qq))}× as much as below it (cu ÷ co)`;
  el$('[data-ch]',el).innerHTML=lineChart({series:[{name:'loss per unit',color:'#e2001a',pts:[[-1,1-qq],[0,0],[1,qq]]}],xmin:-1,xmax:1,ymin:0,ymax:1,xfmt:v=>v===0?'F':f1(v),yfmt:v=>f2(v),xlab:'actual sales relative to the edge F',ylab:'loss',vlines:[{x:0,color:'#1a1a1a'}]})};
 el$('input',el).addEventListener('input',draw);draw()}

/* ---------- title, contents, prices ---------- */
function tilesViz(el){const t=M.test.extra,cv=M.cv.extra;
 el.innerHTML=[[f0(t.rows/28),'store × product series'],[f0(cv.rows+t.rows),'series-days scored'],[CVW.length+' + 1','windows + final test'],[f0(M.cv.extra.surges+t.surges),'surge cases in the yes/no study']].map(a=>`<div class="tile"><b>${a[0]}</b><span>${a[1]}</span></div>`).join('')}
function studyTiles(el){const t=M.test.extra;el.innerHTML=[[f0(t.rows/28),'series (store × family)'],['28 days','forecast horizon'],[WINS[0]+' → '+WINS[3],'window cutoffs'],[pct(M.test.extra.surges/M.test.extra.surge_rows,0),'of cases are surges (final test)']].map(a=>`<div class="tile"><b>${a[0]}</b><span>${a[1]}</span></div>`).join('')}
function pricesViz(el){const s=K.assumptions.scenarios;
 el.innerHTML='<h3>Assumed prices (€ per unit)</h3>'+table(['Scenario','Group','cu (shortage)','co (leftover)','Level α = cu ÷ (cu + co)'],Object.keys(s).flatMap(n=>['fresh','long'].map(g=>[n,g==='fresh'?'fresh food':'long-lasting',f2(s[n][g].cu),f2(s[n][g].co),f3(s[n][g].alpha)])))
  +`<h3>Alarm prices</h3><p>A caught surge earns €${C.gain}; a false alarm costs €${Object.keys(C.curves.Classifier).filter(k=>/^\d+$/.test(k)).join(', €')}.</p><p class="small">${esc(K.assumptions.note)}.</p>`}
function contentsViz(el){const slides=[...document.querySelectorAll('.slide')];
 el.innerHTML='<h3>Jump to</h3><ol class="toc nogloss">'+slides.map(s=>`<li><a href="#${s.id}">${s.dataset.title}</a></li>`).join('')+'</ol>'}

/* ---------- timeline + cv table ---------- */
function timelineViz(el){const d=s=>Date.parse(s+'T00:00:00Z')/864e5,W=560,H=210,L=96,R=14,T=14;
 const t0=d(WINS[0])-100,t1=d(WINS[3])+28,x=scale(t0,t1,L,W-R);let s='';
 WINS.forEach((w,i)=>{const yy=T+i*44,c=d(w),test=i===3;
  s+=`<text class="tick" x="${L-8}" y="${yy+19}" text-anchor="end">${test?'Final test':'Window '+(i+1)}</text><rect x="${x(t0)}" y="${yy+8}" width="${x(c)-x(t0)}" height="16" fill="#c9cfd2"/><text class="tick" x="${x(t0)+6}" y="${yy+20}">train: everything before the cutoff</text>`
  +`<rect class="hit" data-tip="${w}: forecast the next 28 days (${w} to ${new Date((c+27)*864e5).toISOString().slice(0,10)})" x="${x(c)}" y="${yy+4}" width="${x(c+28)-x(c)}" height="24" fill="${test?'#1a1a1a':'#e2001a'}"/><text class="tick" x="${x(c)}" y="${yy+42}" text-anchor="middle">${w}</text>`});
 el.innerHTML='<h3>Four windows, each 28 days</h3>'+svgWrap(W,H,s)}
function cvtableViz(el){const rows=['Prophet','Gradient boosting'].map(m=>[m].concat(CVW.map(w=>pct(M.windows[w][m].WAPE))).concat([cell(mw(m,'WAPE'),MET.WAPE.f),pct(M.windows[TW][m].WAPE)]));
 el.innerHTML='<h3>WAPE per window</h3>'+table(['Model'].concat(CVW.map((w,i)=>'Window '+(i+1))).concat(['Average ± SD','Final test']),rows)+'<p class="small">Same models, three windows, three different gaps: the winner is not the same every time.</p>'}

/* ---------- error propagation ---------- */
function errpropViz(el){const mets=['WAPE','MAE','RMSE','RMSLE','MAPE','MASE','R2'];
 el.innerHTML=`<div class="ctrl"><label>Metric <select data-m>${mets.map(m=>`<option value="${m}">${lab(m)}</option>`).join('')}</select> &nbsp; Model A <select data-a>${MODELS.map(m=>`<option${m==='Prophet'?' selected':''}>${m}</option>`).join('')}</select> &nbsp; Model B <select data-b>${MODELS.map(m=>`<option${m==='Gradient boosting'?' selected':''}>${m}</option>`).join('')}</select></label></div><div data-o></div>`;
 const draw=()=>{const k=el$('[data-m]',el).value,A=el$('[data-a]',el).value,B=el$('[data-b]',el).value,mt=MET[k],a=mw(A,k),b=mw(B,k),o=el$('[data-o]',el);
  if(A===B){o.innerHTML='<p>Choose two different models.</p>';return}
  const dl=a.mean-b.mean,sg=Math.hypot(a.sd,b.sd),r=Math.abs(dl)/sg,per=a.vals.map((v,i)=>v-b.vals[i]),ad=mt.high?1:-1; // A better when ad*dl>0
  const abet=per.filter(v=>ad*v>0).length,vd=r>=2?['reliable','v2']:r>=1?['a hint','v1']:['noise','v0'];
  const better=ad*dl>0?A:B,sgnTxt=abet===3||abet===0?`${abet===3?A:B} is better in all 3 windows`:`${abet>=2?A:B} is better in ${Math.max(abet,3-abet)} of 3 windows`;
  const w=520,h=120,L=20,ext=Math.max(Math.abs(dl)+2*sg,2.4*sg),x=scale(-ext,ext,L,w-L);let s=`<line class="axis" x1="${x(-ext)}" x2="${x(ext)}" y1="70" y2="70"/><line class="zero" x1="${x(0)}" x2="${x(0)}" y1="22" y2="98"/><text class="tick" x="${x(0)}" y="112" text-anchor="middle">0 = no difference</text>`;
  s+=`<rect x="${x(-2*sg)}" y="30" width="${x(2*sg)-x(-2*sg)}" height="18" fill="#f2f1ef" stroke="#c9cfd2"/><rect x="${x(-sg)}" y="30" width="${x(sg)-x(-sg)}" height="18" fill="#e3e7e8"/><text class="tick" x="${x(2*sg)}" y="26" text-anchor="end">noise band ±2σΔ around 0</text>`;
  per.forEach((v,i)=>{s+=`<circle class="hit" data-tip="Window ${i+1}: A − B = ${mt.f(v)}" cx="${x(v)}" cy="62" r="5" fill="#9c4f4a"/>`});
  s+=`<path d="M${x(dl)} 78L${x(dl)+7} 86L${x(dl)} 94L${x(dl)-7} 86Z" fill="#e2001a"/><text class="val" x="${x(dl)}" y="75" text-anchor="middle" style="fill:#e2001a">Δ</text>`;
  o.innerHTML=`<p>A = ${A}: ${mt.f(a.mean)} ± ${(mt.sd||mt.f)(a.sd)} &nbsp; B = ${B}: ${mt.f(b.mean)} ± ${(mt.sd||mt.f)(b.sd)}</p>
  <p>Δ = mA − mB = <b>${mt.f(dl).replace(/^(?=\d)/,'')}</b> &nbsp; σΔ = √(${mt.f(a.sd)}² + ${mt.f(b.sd)}²) = <b>${mt.f(sg)}</b> &nbsp; |Δ| ÷ σΔ = <b>${f2(r)}</b></p>
  <p><span class="verdict ${vd[1]}">${vd[0]}</span> &nbsp; ${better} has the ${mt.high?'higher':'lower'} average. Per-window check: ${sgnTxt} (differences ${per.map(v=>mt.f(v)).join(' / ')}).</p>`+svgWrap(w,h,s)
  +`<p class="small">Dots: A − B in each window. With only 3 windows, treat this as a guide: even “reliable” is not a proof.</p>`;gloss(o)};
 el.querySelectorAll('select').forEach(s=>s.addEventListener('change',()=>{draw();s.blur()}));draw()}

/* ---------- classification: the shared cut-off ---------- */
const CM={idx:null,split:'cv',views:[]};
function cmPoints(sp){const S=C[sp],N=S.rows,P=S.surges,cal=S.calibration,pts=[];
 const mk=(cut,label,TP,FP)=>{const AL=TP+FP,FN=P-TP,TN=N-P-FP;return{cut,label,TP,FP,FN,TN,AL,acc:(TP+TN)/N,prec:AL?TP/AL:null,rec:TP/P,f1:AL&&TP?2*TP/(AL+P):0,fpr:FP/(N-P)}};
 pts.push(mk(0,'0% (alarm every time)',P,N-P));
 const cum=k=>({TP:Math.round(cal.slice(k).reduce((s,b)=>s+b.rows*b.real,0)),FP:Math.round(cal.slice(k).reduce((s,b)=>s+b.rows*(1-b.real),0))});
 for(let k=1;k<=5;k++){if(k===4){const r=C.rule['10'][sp];pts.push(mk(1/3,'33% (the 10 € cut-off)',r.TP,r.FP))}const c=cum(k);pts.push(mk(k/10,k*10+'%',c.TP,c.FP))}
 pts.push(mk(1,'100% (never alarm)',0,0));return pts}
function cmHTML(mode){return `<div class="ctrl"><label>Raise the alarm when the chance of a surge is at least <b data-cut></b></label><input type="range" min="0" max="7" step="1" aria-label="cut-off"><div class="ticks" data-ticks></div>
 <div class="seg" role="group"><button type="button" data-sp="cv" aria-pressed="true">Cross-validation (3 windows pooled)</button><button type="button" data-sp="test" aria-pressed="false">Final test</button></div></div>`}
const TIPS={TP:'TP, true positive: alarm, and the surge came. A surge we caught.',FP:'FP, false positive: alarm, but no surge. A false alarm.',FN:'FN, false negative: no alarm, but the surge came. A missed surge.',TN:'TN, true negative: no alarm and no surge. A quiet day correctly quiet.'};
const HL={all:['TP','FP','FN','TN'],accuracy:['TP','TN'],precision:['TP','FP'],recall:['TP','FN'],f1:['TP','FP','FN']};
function cmInit(el,mode){const v={el,mode};el.innerHTML=cmHTML(mode)+'<div data-body></div>';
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
   if(mode==='all'){sum.innerHTML=`<div class="mrow"><div class="tile"><b>${pct(p.acc)}</b><span>accuracy</span></div><div class="tile"><b>${p.prec==null?'–':pct(p.prec)}</b><span>precision</span></div><div class="tile"><b>${pct(p.rec)}</b><span>recall</span></div><div class="tile"><b>${pct(p.f1)}</b><span>F1</span></div></div><p class="small">${f0(p.AL)} alarms among ${f0(N)} cases, of which ${f0(S.surges)} are surges (${pct(S.surges/N)}). Hover a box for its meaning. Counts: pooled windows; derived exactly from the classifier’s calibration table and its rule at 33%.</p>`}
   else{sum.innerHTML=`<p class="big-num">${mode==='accuracy'?pct(m[mode][1]):A(m[mode][1])}</p><p class="sum">${m[mode][0]} (red-framed boxes)</p>`+
    (mode==='accuracy'?`<p class="small">Always saying “no surge” would score ${pct(M.test.extra.lazy_accuracy)} in the final test (${pct(M.cv.extra.lazy_accuracy)} in cross-validation) while catching nothing: slide to “never alarm” (100%) to see it.</p>`:mode==='precision'?`<p class="small">Slide right: fewer alarms, mostly real ones, so precision climbs. Slide left: alarm every time and precision falls to the share of surges, ${pct(S.surges/N)}.</p>`:mode==='recall'?`<p class="small">Slide left and recall rises to 100%, because alarming every time catches every surge. Slide right and it collapses.</p>`:`<p class="small">F1 is high only when precision and recall are both decent: ${A(p.prec)} and ${pct(p.rec)} here.</p>`)}
  }else if(mode==='threshold'){const pts=P.filter(q=>q.prec!=null),bi=bestIdx(pts.map(q=>q.f1),'high'),b=pts[bi];
   el$('[data-ch]',el).innerHTML=lineChart({series:[{name:'precision',color:'#1a1a1a',pts:pts.map(q=>[q.cut,q.prec]),dots:1},{name:'recall',color:'#e2001a',pts:P.map(q=>[q.cut,q.rec]),dots:1},{name:'F1',color:'#9aa5ab',pts:P.map(q=>[q.cut,q.f1]),dots:1,dash:'6 4'}],
    xmin:0,xmax:1,ymin:0,ymax:1,xfmt:v=>f1(v*100)+'%',yfmt:v=>f1(v*100)+'%',xlab:'cut-off (alarm from this chance of a surge)',ylab:'metric',vlines:[{x:p.cut,color:'#9c4f4a',dash:'',w:2}],marks:[{x:b.cut,y:b.f1,color:'#2f7d4f',label:'best F1 '+f3(b.f1)}]});
   sum.innerHTML=`<p class="sum">At ${p.label}: precision ${A(p.prec)}, recall ${pct(p.rec)}, F1 ${pct(p.f1)}, accuracy ${pct(p.acc)}.</p>`}
  else if(mode==='roc'){const pts=P.map(q=>[q.fpr,q.rec]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);let area=0;for(let i=1;i<pts.length;i++)area+=(pts[i][0]-pts[i-1][0])*(pts[i][1]+pts[i-1][1])/2;
   el$('[data-ch]',el).innerHTML=lineChart({series:[{name:'classifier',color:'#e2001a',pts,dots:1}],xmin:0,xmax:1,ymin:0,ymax:1,xfmt:v=>f1(v*100)+'%',yfmt:v=>f1(v*100)+'%',xlab:'quiet cases falsely alarmed',ylab:'surges caught (recall)',diag:1,marks:[{x:p.fpr,y:p.rec,color:'#1a1a1a',label:p.label}]});
   sum.innerHTML=`<p class="sum">At this cut-off: ${pct(p.rec)} of surges caught, ${pct(p.fpr)} of quiet cases falsely alarmed. Reported ROC-AUC of the classifier: <b>${f3(S.simple_cut.Classifier.AUC)}</b> (the straight lines between these ${P.length} points give a lower bound of ${f3(area)}). Dashed line = guessing, AUC 0.5.</p>`}
 });
 document.querySelectorAll('[data-study="threshold"]').forEach(e=>{e.innerHTML=STUDY.threshold();gloss(e)});
 gloss(document.querySelector('.slide[aria-hidden="false"]')||document.body)}
function cmViz(el,mode){cmInit(el,mode);if(!CM.ready){CM.ready=1}cmUpdate()}
function aucbarsViz(el){const items=['Classifier','Prophet','Gradient boosting'].map(n=>{const a=agg(w=>C.auc_by_window[w][n]);return{label:n,mean:a.mean,sd:a.sd,test:a.test,color:COL[n],tip:`${n}: ${f3(a.mean)} ± ${f3(a.sd)}; windows ${a.vals.map(f3).join(', ')}; final test ${f3(a.test)}`}});
 el.innerHTML='<h3>ROC-AUC per model</h3>'+barErr({items,fmt:f3,min:0.5,max:0.85,ref:{v:.5,label:'guessing 0.5'}})}

/* ---------- money ---------- */
function netViz(el){const cases=Object.keys(C.curves.Classifier).filter(k=>/^\d+$/.test(k)),models=['Classifier','Prophet','Gradient boosting'];let cs=cases[1],mo='Classifier';
 el.innerHTML=`<div class="ctrl"><label>Model</label><div class="pick" data-mo>${models.map(m=>`<button type="button" data-v="${m}" aria-pressed="${m===mo}">${m}</button>`).join('')}</div><label>A false alarm costs (a caught surge earns €${C.gain})</label><div class="pick" data-cs>${cases.map(c=>`<button type="button" data-v="${c}" aria-pressed="${c===cs}">€${c}</button>`).join('')}</div></div><div data-ch></div><div data-sum></div>`;
 const draw=()=>{const cur=C.curves[mo],d=cur[cs],cuts=cur.cuts,best=d.best_net,pts=cuts.map((c,i)=>[c,d.net[i]]);
  const vl=mo==='Classifier'?[{x:+cs/(+cs+C.gain),color:'#2f7d4f',dash:'5 4'}]:[];
  el$('[data-ch]',el).innerHTML=lineChart({series:[{name:'net gain, cross-validation average',color:COL[mo]==='#c9cfd2'?'#5c6971':COL[mo],pts,dots:1}],xmin:cuts[0],xmax:cuts[cuts.length-1],ymin:-best*.7,ymax:best*1.2,xfmt:v=>mo==='Classifier'?f0(v*100)+'%':f2(v),yfmt:v=>f0(v/1000)+'k',xlab:mo==='Classifier'?'cut-off (chance of a surge)':'cut-off (forecast ÷ usual sales)',ylab:'net gain € per 28 days',vlines:vl,
   marks:[{x:d.best_cut,y:d.best_net,color:'#e2001a',label:'best cut-off '+(mo==='Classifier'?f0(d.best_cut*100)+'%':f2(d.best_cut))},{x:d.test_peak_cut,y:d.test_peak_net,color:'#1a1a1a',hollow:1}]});
  const bw=C.curves[mo][cs].net_by_window,ws=Object.keys(bw).sort();
  el$('[data-sum]',el).innerHTML=`<p class="sum"><b>Best cut-off ${mo==='Classifier'?pct(d.best_cut,0):f2(d.best_cut)}</b>: €${f0(d.best_net)} per 28 days (cross-validation average), €${f0(d.test_net)} in the final test at the same cut-off. Per window: ${ws.slice(0,3).map(w=>f0(bw[w])).join(' / ')}; final test ${f0(bw[ws[3]])}.${mo==='Classifier'?` Formula cut-off cost ÷ (cost + gain) = ${pct(+cs/(+cs+C.gain),0)} (dashed green): ${C.rule[cs].cv_net>=d.best_net*.98?'within a hair of':'close to'} the peak.`:' The sales forecasts are not probabilities, so the cut-off has to be searched.'} Hollow dot = the peak of the final test alone.</p>`;gloss(el)};
 el.querySelectorAll('[data-mo] button').forEach(b=>b.addEventListener('click',()=>{mo=b.dataset.v;el.querySelectorAll('[data-mo] button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));draw();b.blur()}));
 el.querySelectorAll('[data-cs] button').forEach(b=>b.addEventListener('click',()=>{cs=b.dataset.v;el.querySelectorAll('[data-cs] button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));draw();b.blur()}));draw()}
const phi=z=>Math.exp(-z*z/2)/Math.sqrt(2*Math.PI);
function erf(x){const s=x<0?-1:1;x=Math.abs(x);const t=1/(1+.3275911*x);return s*(1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-x*x))}
const Phi=z=>.5*(1+erf(z/Math.SQRT2));
function Pinv(p){let a=-8,b=8;for(let i=0;i<50;i++){const m=(a+b)/2;if(Phi(m)<p)a=m;else b=m}return(a+b)/2}
function nvViz(el){const CC=D.costcurve,names=Object.keys(CC.scenarios),cols={'Cheap leftovers':'#8b979d','Middle':'#e2001a','Costly leftovers':'#1a1a1a'};let g='fresh';
 el.innerHTML=`<div class="ctrl"><label>Product group</label><div class="pick"><button type="button" data-v="fresh" aria-pressed="true">Fresh food</button><button type="button" data-v="long" aria-pressed="false">Long-lasting goods</button></div></div><div data-ch></div><div data-sum></div>`;
 const draw=()=>{const series=[],marks=[],vl=[];let ymax=0,ymin=1e12;
  names.forEach((n,k)=>{const sc=CC.scenarios[n][g],lv=Object.keys(sc.cost).map(Number).sort((a,b)=>a-b),pts=lv.map(l=>[l,sc.cost[l].cv_mean/1000]);pts.forEach(p=>{ymax=Math.max(ymax,p[1]);ymin=Math.min(ymin,p[1])});
   series.push({name:`${n}: cu ${f2(sc.cu)}, co ${f2(sc.co)}`,color:cols[n],pts,dots:1});vl.push({x:sc.critical,color:cols[n],dash:'3 4',w:1.6});
   const b=pts.reduce((a,p)=>p[1]<a[1]?p:a);marks.push({x:b[0],y:b[1],color:cols[n],hollow:0})});
  el$('[data-ch]',el).innerHTML=lineChart({series,xmin:.1,xmax:1,ymin:Math.max(0,ymin*.8),ymax:ymax*1.05,xfmt:v=>f0(v*100)+'%',yfmt:v=>f0(v)+'k',xlab:'ordering level α (gradient boosting trained at this quantile)',ylab:'order cost, thousand € per 28 days',marks,vlines:vl});
  el$('[data-sum]',el).innerHTML=`<p class="sum">Dots are real results (average of the 3 windows). Dotted vertical line = critical ratio cu ÷ (cu + co) of each scenario, big dot = cheapest level tried: ${names.map(n=>{const sc=CC.scenarios[n][g],b=Object.keys(sc.cost).reduce((a,l)=>sc.cost[l].cv_mean<sc.cost[a].cv_mean?l:a);return `${n} critical ${f3(sc.critical)}, cheapest ${b}`}).join('; ')}.</p><p class="small">Only the six levels in costcurve.json were trained, so the true minimum can lie between two dots.</p>`;gloss(el)};
 el.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{g=b.dataset.v;el.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));draw();b.blur()}));draw()}
const SC=Object.keys(K.scenarios),METH=Object.keys(K.scenarios[SC[0]].methods);
function strategiesViz(el){let sc=SC[1];
 el.innerHTML=`<div class="ctrl"><label>Scenario</label><div class="pick">${SC.map(s=>`<button type="button" data-v="${s}" aria-pressed="${s===sc}">${s}</button>`).join('')}</div></div><div data-ch></div><div data-sum></div>`;
 const draw=()=>{const S=K.scenarios[sc],items=METH.map((m,i)=>{const x=S.methods[m];return{label:m.replace('Gradient boosting','GB'),mean:x.cv_mean/1000,sd:x.cv_sd/1000,test:x.test/1000,color:['#8b979d','#1a1a1a','#5c6971','#e2001a','#9c4f4a'][i],tip:`${m}: ${f0(x.cv_mean)} ± ${f0(x.cv_sd)} per 28 days over 3 windows; final test ${f0(x.test)}`}});
  el$('[data-ch]',el).innerHTML='<h3>Order cost, thousand € per 28 days (lower is better)</h3>'+barErr({items,fmt:v=>f0(v)+'k'});
  const mid=S.methods['Prophet middle'].cv_mean,w=S.methods[S.winner_cv].cv_mean;
  el$('[data-sum]',el).innerHTML=`<p class="sum">Cheapest on cross-validation: <b>${S.winner_cv}</b> (final-test winner: ${S.test_winner}). It costs ${f0((1-w/mid)*100)}% less than Prophet’s middle forecast.</p>`;gloss(el)};
 el.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{sc=b.dataset.v;el.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));draw();b.blur()}));draw()}

/* ---------- study tables ---------- */
function tblNumber(el){const ks=['MAE','MedAE','RMSE','RMSLE','WAPE','MAPE','sMAPE','MASE','Bias','R2'],st={};ks.forEach(k=>st[k]=metricStats(k));
 const rows=MODELS.map(m=>[m].concat(ks.map(k=>{const mt=MET[k],b=bestIdx(MODELS.map(x=>st[k][x].mean),mt.high?'high':mt.zero?'zero':'low');return cell(st[k][m],mt.f,MODELS[b]===m,mt.sd)})));
 el.innerHTML=table(['Model'].concat(ks.map(lab)),rows)}
STUDY.winners=()=>{const ks=['MAE','RMSE','RMSLE','WAPE','MAPE','sMAPE','MASE','Bias','R2'];const by={};ks.forEach(k=>{const w=winner(k).m;(by[w]=by[w]||[]).push(lab(k))});return 'Best average: '+Object.keys(by).map(m=>`${m} on ${by[m].join(', ')}`).join('; ')+'. The winner changes with the question.'};
function tblRange(el){const ks=[['coverage_sold','Coverage',v=>pct(v)],['width','Width',f1],['pinball10','Pinball P10',f1],['pinball90','Pinball P90',f1],['interval_score','Interval score',f1]];
 el.innerHTML=table(['Model'].concat(ks.map(k=>k[1])),[['Prophet'].concat(ks.map(k=>cell(mw('Prophet',k[0]),k[2])))])+`<p class="small">Promise: ${pct(.8,0)} coverage. Windows: ${CVW.join(', ')}; final test ${TW}.</p>`}
STUDY.range=()=>{const c=agg(w=>M.windows[w].Prophet.coverage_sold);return `Prophet promised 80% and delivered ${pct(c.mean)} ± ${pct(c.sd)} (final test ${pct(c.test)}): its ranges are too narrow, but narrow ranges also win the unit-based scores.`};
function yesnoRows(){const r={};
 const g=(f)=>({acc:agg(w=>f(w).accuracy),prec:agg(w=>f(w).precision),rec:agg(w=>f(w).recall),f1:agg(w=>f(w).F1),auc:agg(w=>f(w).AUC)});
 r['Last week']=g(w=>M.windows[w]['Last week']);r['Prophet (+20% line)']=g(w=>C.windows[w].simple_cut.Prophet);r['Gradient boosting (+20% line)']=g(w=>C.windows[w].simple_cut['Gradient boosting']);
 r['Classifier at 50%']=g(w=>C.windows[w].simple_cut.Classifier);r['Classifier at 33%']=g(w=>C.windows[w].rule['10']);return r}
function tblYesno(el){const r=yesnoRows(),ks=[['acc','accuracy'],['prec','precision'],['rec','recall'],['f1','F1'],['auc','AUC']],names=Object.keys(r);
 const rows=names.map(n=>[n].concat(ks.map(k=>{const b=bestIdx(names.map(x=>r[x][k[0]].mean),'high');return cell(r[n][k[0]],f3,names[b]===n)})));
 const lz=agg(w=>M.windows[w].extra.lazy_accuracy);rows.push(['Always “no surge”',cell(lz,f3,false),'0','0','0','–']);
 el.innerHTML=table(['Answer'].concat(ks.map(k=>k[1])),rows)}
STUDY.yesno=()=>{const r=yesnoRows(),lz=agg(w=>M.windows[w].extra.lazy_accuracy);return `Always saying “no surge” scores ${pct(lz.mean)} accuracy and catches nothing. The classifier at 50% has the best accuracy and precision (${pct(r['Classifier at 50%'].prec.mean)}) but recall of only ${pct(r['Classifier at 50%'].rec.mean)}; at 33% recall is ${pct(r['Classifier at 33%'].rec.mean)} and F1 ${f3(r['Classifier at 33%'].f1.mean)}. Same model, different cut-off, different winner.`};
function alarmRows(){const cases=Object.keys(C.curves.Classifier).filter(k=>/^\d+$/.test(k)),out={cases,rows:{}};
 ['Classifier','Prophet','Gradient boosting'].forEach(m=>out.rows[m+' (best cut-off)']=cases.map(c=>{const bw=C.curves[m][c].net_by_window,ws=Object.keys(bw).sort();const v=ws.slice(0,3).map(w=>bw[w]);return{mean:mean(v),sd:sd(v),test:bw[ws[3]]}}));
 out.rows['Classifier at cost ÷ (cost + gain)']=cases.map(c=>agg(w=>{const r=C.windows[w].rule[c];return r.TP*C.gain-r.FP*+c}));return out}
function tblAlarm(el){const o=alarmRows(),names=Object.keys(o.rows);
 const rows=names.map(n=>[n].concat(o.cases.map((c,i)=>{const b=bestIdx(names.map(x=>o.rows[x][i].mean),'high');return cell(o.rows[n][i],f0,names[b]===n)})));
 el.innerHTML=table(['€ per 28 days'].concat(o.cases.map(c=>`false alarm costs €${c}`)),rows)+`<p class="small">A caught surge earns €${C.gain}. Best cut-offs are searched on the three cross-validation windows; the figure in brackets is the final test.</p>`}
STUDY.alarm=()=>{const o=alarmRows(),names=Object.keys(o.rows);const win=o.cases.map((c,i)=>names[bestIdx(names.map(n=>o.rows[n][i].mean),'high')]);const cl=o.rows['Classifier (best cut-off)'][1],fm=o.rows['Classifier at cost ÷ (cost + gain)'][1];
 return `The best earner at €${o.cases.join(', €')} is: ${[...new Set(win)].join(' / ')}. At €${o.cases[1]} the formula cut-off earns ${f0(fm.mean)} ± ${f0(fm.sd)} (${f0(fm.test)}) against ${f0(cl.mean)} for the searched best: the formula lands close, because the probabilities are calibrated. The per-window spread shows the lead is not equally large every month.`};
function tblCost(el){const rows=METH.map(m=>[m].concat(SC.map(s=>{const x=K.scenarios[s].methods[m],b=bestIdx(METH.map(n=>K.scenarios[s].methods[n].cv_mean),'low');
  return{html:`${f0(x.cv_mean/1000)} ± ${f0(x.cv_sd/1000)}<small>(${f0(x.test/1000)})</small>`,best:METH[b]===m}})));
 el.innerHTML=table(['Ordering strategy'].concat(SC),rows)}
STUDY.cost=()=>{const parts=SC.map(s=>{const S=K.scenarios[s],mid=S.methods['Prophet middle'].cv_mean,w=S.methods[S.winner_cv].cv_mean;return `${s}: ${S.winner_cv} (${f0((1-w/mid)*100)}% below Prophet middle; final-test winner ${S.test_winner})`});return 'Cheapest on cross-validation — '+parts.join('; ')+'. Aiming at the cost level beats ordering the middle, and a single markup on gradient boosting already gets part of the gain.'};

const VIZ={bars:barsViz,coverage:coverageViz,pinball:pinballViz,pinbars:pinbarsViz,tiles:tilesViz,studytiles:studyTiles,prices:pricesViz,contents:contentsViz,timeline:timelineViz,cvtable:cvtableViz,errprop:errpropViz,
 cm:cmViz,aucbars:aucbarsViz,net:netViz,nv:nvViz,strategies:strategiesViz,'tbl-number':tblNumber,'tbl-range':tblRange,'tbl-yesno':tblYesno,'tbl-alarm':tblAlarm,'tbl-cost':tblCost};
document.querySelectorAll('[data-viz]').forEach(e=>{const [n,a]=e.dataset.viz.split(':');try{VIZ[n](e,a)}catch(err){e.textContent='chart error: '+err.message;console.error(n,err)}});
studyLines(document);

/* ---------- navigation ---------- */
const slides=[...document.querySelectorAll('.slide')];let cur=0;
const jump=document.getElementById('jump');jump.innerHTML=slides.map((s,i)=>`<option value="${i}">${i+1}. ${s.dataset.title}</option>`).join('');
function show(i,hash=true){cur=Math.max(0,Math.min(slides.length-1,i));slides.forEach((s,k)=>s.setAttribute('aria-hidden',String(k!==cur)));
 document.getElementById('progress').textContent=`${cur+1} / ${slides.length} · #${slides[cur].id}`;jump.value=cur;
 if(hash)history.replaceState(null,'','#'+slides[cur].id);slides[cur].scrollTop=0;hideTip();
 if(typeof cmUpdate==='function'&&CM.views.length)cmUpdate()}
function fromHash(){const id=location.hash.slice(1),i=slides.findIndex(s=>s.id===id);show(i<0?0:i,false)}
document.getElementById('prev').onclick=()=>show(cur-1);document.getElementById('next').onclick=()=>show(cur+1);jump.onchange=()=>{show(+jump.value);jump.blur()};
function reveal(s){const a=s.querySelector('.answer'),b=s.querySelector('.reveal');if(a){a.hidden=!a.hidden;if(b)b.textContent=a.hidden?'Show the answer':'Hide the answer'}}
document.querySelectorAll('.reveal').forEach(b=>b.addEventListener('click',()=>reveal(b.closest('.slide'))));
document.addEventListener('keydown',e=>{const t=e.target;if(t.matches&&t.matches('select,textarea'))return;if(t.matches&&t.matches('input[type=range]')&&e.key.startsWith('Arrow')&&(e.key==='ArrowLeft'||e.key==='ArrowRight'))return;
 if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();show(cur+1)}else if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();show(cur-1)}
 else if(e.key==='Home'){show(0)}else if(e.key==='End'){show(slides.length-1)}else if(e.key==='r'||e.key==='R'){reveal(slides[cur])}});
if(new URLSearchParams(location.search).get('answers')==='1')document.querySelectorAll('.answer').forEach(a=>a.hidden=false);
addEventListener('hashchange',fromHash);
gloss(document.querySelector('main'));
document.querySelectorAll('.term[data-k]').forEach(t=>{t.tabIndex=0});
fromHash();
"""


def build():
    body = "\n".join(h for _, _, h in SLIDES)
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    gl = json.dumps(GLOSSARY, ensure_ascii=False).replace("</", "<\\/")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,">
<title>{TITLE}</title>
<style>{CSS}</style>
</head>
<body>
<main aria-label="{TITLE}">
{body}
</main>
<div id="tip" role="tooltip" hidden></div>
<nav aria-label="Slide controls">
  <button id="prev" type="button" aria-label="Previous slide">←</button>
  <button id="next" type="button" aria-label="Next slide">→</button>
  <span id="deck-title">Every forecast metric, explained</span>
  <select id="jump" aria-label="Jump to slide"></select>
  <span id="progress" aria-live="polite"></span>
</nav>
<script id="data" type="application/json">{blob}</script>
<script id="gloss" type="application/json">{gl}</script>
<script>{JS}</script>
{AUTHOR}</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT} ({len(page) // 1024} KB, {len(SLIDES)} slides)")


if __name__ == "__main__":
    build()
