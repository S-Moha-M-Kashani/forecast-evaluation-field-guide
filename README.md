# A field guide to evaluating forecasts: from error scores to business decisions

**A good fit is not enough: the best forecast depends on the business goal, and one test month can mislead.**

The focus is evaluation, not model tuning: the models are the test subjects, and the same checks work for any model.

An independent analysis by **Moha Kashani** of four-week grocery sales forecasts for 54 stores and 33 product families in Ecuador (1,782 daily series, [Corporación Favorita data on Kaggle](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data)). It started as a case study on one test month. It now also repeats the test over a full year: seven forecasts (simple rules, exponential smoothing, Prophet, gradient boosting, and two tuned models) on 13 rolling 28-day periods plus a final test. A third model that predicts sales surges is used to teach decision-based metrics. The guide explains the method and can be read in five fields; only retail was measured (see Cases below).

[Presentation](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/) · [Guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html) · [Metrics course](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_guide.html) · [Metrics slides](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html) · [Forecast explorer, 3 models](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/forecast_explorer.html) · [Series explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) · [Dictionary](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_glossary.html) · [Main notebook](case_study.ipynb) · [Gradient boosting notebook](extras/gradient_boosting.ipynb)

![A year of forecasts, period by period](metrics/eval13-year.png)

## Start here: read it your way

The [guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html) is one page with two switches at the top. No install, no sign-up.

**Pick how deep you go**

| Level | What you get |
|---|---|
| [Quick reader](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?level=quick) | The gist of every section, in about five minutes |
| [Story reader](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?level=simple) | The whole story in plain words |
| [Manager](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?level=manager) | Decisions and money; technical parts folded |
| [Data scientist or analyst](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?level=all) | Every formula, test and caveat |

**Pick your field.** The examples, prices and words follow it: [retail](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=retail) · [spare parts](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=spare_parts) · [hospitals](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=hospital) · [energy](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=energy) · [insurance](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=insurance). Only retail was measured; the other fields are stand-ins (see Cases below).

**Try it with your own hands**

- [Forecast explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/forecast_explorer.html): pick any store and product family, and see a whole year of three models against the real sales.
- [Series by model](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html): switch between Prophet, gradient boosting and a transformer, and see what drives each forecast.
- [Metrics course](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_guide.html): each metric with a worked example, its trap and an exercise.
- [Slides](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html) for a meeting, and the [dictionary](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_glossary.html) for any word.

**Use it on your own data.** The six steps work wherever a forecast drives a decision: name the decision, price both mistakes, pick the metric that weighs them the same way, beat a simple rule, compare models on many periods, and check once on a final test. The code is below (see Run), under the MIT licence.

## Key findings

- **Tuned gradient boosting wins the year**, by a rule that was written after a first look at the yearly scores (post hoc) and then applied unchanged. Its average WAPE (units missed per 100 sold) is in the table below.
- **The big gap to Prophet depends on where the history starts.** Starting the history in June 2015 removes it: the default Prophet and the default gradient boosting can then not be told apart.
- **One month can mislead.** On the final test month alone, default Prophet scores lower than default gradient boosting, but over the 13 periods the order is the other way round on average.
- **Order by the cost, not the middle.** For fresh food with example prices, ordering at the cost level (a newsvendor rule) was clearly cheaper than ordering at the middle forecast for the tuned model, and had no clear winner for the default model. See the cost paragraph below.

## The case study: one test month (28 days, 19 Jul – 15 Aug 2017)

| | Hand method (4-week weekday mean) | Prophet |
|---|---|---|
| WAPE, daily (fit → cross-validation → test) | – → 16.1% → 16.5% | 10.9% → 13.2% → 13.8% |
| WAPE, test, with the promotion plan a store really has (16 of 28 days) | 16.5% | 14.0% |
| Bias, test | +1.6% | −0.9% |
| MAPE, test | 40.4% | 37.0% |
| Fresh units left over / short when ordering at the forecast | 9.0% / 4.2% | 5.5% / 5.0% |
| 80% range holds the actual (days with sales) | – | 75% |

MAE, RMSE, RMSLE and R² are in the appendix of the notebook and the slides. This is the original single-window case study; the section below repeats the comparison over a full year.

## From a forecast to a decision

The [metrics course](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_guide.html) teaches the evaluation metrics step by step, each with a worked example, the real results, when to use it, its trap and an exercise. The [guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html) covers 15 metrics and the year-long comparison. The [dictionary](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_glossary.html) explains every term in plain words. Every number in them is computed from the saved result files, not typed by hand.

**Net gain = true positives × gain − false positives × cost**

![Net gain at every cut-off for the classifier, Prophet and gradient boosting](metrics/metrics-threshold.png)

The prices are invented to show the method. The best cut-off is a business decision, not a statistical one.

## Which model wins over a full year

The case study above tests on one month. The first edition of the metrics study tested on three periods in spring and summer 2017. The guide in `metrics/` repeats the test on **13 rolling periods of 28 days** (20 Jul 2016 – 18 Jul 2017, Christmas included) plus the same final test, with every model trained on the 779 days before each period. Scores are WAPE (units missed per 100 sold).

| Forecast | 13 periods: average ± spread | Middle period | Average rank (1 = best) | Final test |
|---|---|---|---|---|
| Last week | 23.5% ± 12.2% | 18.1% | 5.23 | 17.2% |
| Weekday mean | 18.8% ± 7.6% | 16.1% | 3.46 | 16.5% |
| Exponential smoothing (ETS) | 21.1% ± 10.9% | 16.3% | 4.23 | 16.2% |
| Prophet | 52.8% ± 76.1% | 26.9% | 6.15 | 13.8% |
| Gradient boosting | 15.7% ± 4.6% | 14.4% | 1.92 | 14.3% |
| Prophet, tuned | 44.0% ± 43.6% | 26.1% | 5.92 | 14.4% |
| **Gradient boosting, tuned** | **14.9% ± 4.2%** | **13.9%** | **1.08** | **12.2%** |

**Winner: tuned gradient boosting**, by a rule in `winner.py` that was written after a first look at the yearly scores (post hoc) and then applied unchanged to every run: best average rank, and against every rival a chance of at least 95% of being clearly better (paired bootstrap, 2% zone), a rank test (Wilcoxon, Holm-corrected) below 0.05, and no change under a block bootstrap. It is ahead of every rival in at least 12 of 13 periods and first in the final test. Among default settings only, gradient boosting wins the same way. With the Diebold–Mariano test in place of the Wilcoxon test, neither run names a single winner.

**What the win depends on: where the history starts.** For the early periods the 779 days reach back into 2014, where some product families have whole months with almost no recorded sales (fresh produce: about 7,000 units against 3.4 million in a normal month). Prophet fits a trend through the jump and overshoots; gradient boosting does not. Run again with the history starting on 1 June 2015 (`history2015.py`):

| Forecast | History from June 2015: average ± spread | Middle period |
|---|---|---|
| Weekday mean | 18.8% ± 7.6% | 16.1% |
| Prophet | 16.1% ± 5.6% | 15.2% |
| Gradient boosting | 15.7% ± 4.8% | 14.4% |
| Gradient boosting, tuned | 14.8% ± 4.4% | 13.9% |

- Default settings: Prophet and gradient boosting cannot be told apart (chances: Prophet better 8%, practically the same 36%, gradient boosting better 56%), so the rule names no single winner.
- Tuned gradient boosting passes the rule, narrowly: 96% against Prophet. Its settings were tuned on these periods (under the 779-day history), and Prophet was not tuned in this run.

So the large gap in the first table measures robustness to a damaged history, not accuracy.

**Cost of fresh food** (assumed prices). Ordering at the cost level instead of the middle forecast changed the order cost by −8% for tuned gradient boosting (a clear gain) and by +2% for gradient boosting with default settings (no clear winner).
Against one flat tuned markup, the cost level was not clearly cheaper for either model.

Details: `metrics/winner.md` and sections 2 and 6 of the guide.

<!-- cases: written by sync_public.py -->
## Cases

Only retail was measured. For every other field the guide shows the same retail results as a stand-in, with the field's own words, prices and examples. A stand-in shows how the method reads in that field. It is not a result for that field.

| Field | Status | Where |
|---|---|---|
| Retail (grocery sales, Ecuador) | Measured on real data | [the guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html), notebooks, `metrics/` |
| Energy | Stand-in on the same retail data (not measured) | [the guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=energy) |
| Hospitals | Stand-in on the same retail data (not measured) | [the guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=hospital) |
| Insurance | Stand-in on the same retail data (not measured) | [the guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=insurance) |
| Spare parts | Stand-in on the same retail data (not measured) | [the guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html?field=spare_parts) |

## Adding a case

- Make one folder per case under `cases/<name>/` on `main`: a data note, a run script and the result files.
- Add one row to the table above.
- In the guide, replace the stand-in for that field with the real numbers.

## The first edition

The first edition studied three test periods. Its pages are kept as they were, under [retail-edition/](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/retail-edition/index.html). Its code is on the branch [`forecast-retail`](https://github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide/tree/forecast-retail). It matches the LinkedIn article "Beyond Accuracy".
<!-- end of cases -->

## Run

The notebooks include the model code, evaluation steps and saved results.

1. Download the competition data from Kaggle using your own account and access permissions.
2. Create `data/` at the repository root and place `train.csv`, `test.csv`, `stores.csv`, `oil.csv`, `holidays_events.csv` and `transactions.csv` inside it.
3. Use Python 3.13 and [uv](https://docs.astral.sh/uv/).
4. Run from the repository root:

```bash
uv sync --locked
uv run jupyter nbconvert --to notebook --execute \
  --ExecutePreprocessor.timeout=1800 \
  --output case-study-executed.ipynb case_study.ipynb
uv run jupyter nbconvert --to notebook --execute \
  --ExecutePreprocessor.timeout=1800 \
  --output gradient-boosting-executed.ipynb extras/gradient_boosting.ipynb
```

To recompute the year-long study, guide, course, slides and explorer after both notebooks have run (the first steps are slow; results are cached per period in `outputs/backtest13/`):

```bash
uv run python metrics/backtest13.py     # five forecasters on 13 rolling periods plus the final test
uv run python metrics/tune.py sample    # then: gbm, prophet, choose, tuned, recheck (tuning on the 13 periods)
uv run python metrics/assemble13.py     # writes outputs/backtest13.csv.gz
uv run python metrics/evaluate13.py     # first evaluation of the yearly scores
uv run python metrics/history2015.py    # the 13 periods again with the history starting on 1 June 2015 (about 1 hour, cached)
uv run python metrics/winner.py         # the winner rule and its stress tests
uv run python metrics/metrics.py        # error metrics per period
uv run python metrics/classify.py       # the surge classifier, prices every cut-off
uv run python metrics/quantiles13.py    # gradient boosting at each order level (about 45 minutes, cached)
uv run python metrics/costs.py
uv run python metrics/costcurve.py
uv run python metrics/significance.py   # three chances per comparison
uv run python metrics/build.py          # images, guide and dictionary (macOS with Google Chrome); also rewrites the results section above
uv run python metrics/course.py         # the course page
uv run python metrics/slides.py         # the slide deck
uv run python metrics/explorer13.py     # the three-model forecast explorer
```

The built pages are written into `metrics/`; the published copies in `docs/` have the project navigation bar added. `metrics/backtest.py` keeps the earlier three-period study.

The main notebook must run first: the companion reads its forecast exports. The notebooks write generated files into `outputs/`. Training and explaining all series may take several minutes or longer, depending on hardware. The saved notebook outputs can be read without execution.

The HTML pages in `docs/` are presentation snapshots. The slide deck is best viewed on a desktop; its navigation is cramped at phone width. Charts use Chart.js from a CDN, so interactive charts need internet access. Explorers contain derived series extracts from the competition data; the raw training CSVs are excluded.

## Repository contents

| Path | Contents |
|---|---|
| [`case_study.ipynb`](case_study.ipynb) | Data exploration, baselines, Prophet, evaluation, ordering example |
| [`extras/gradient_boosting.ipynb`](extras/gradient_boosting.ipynb) | Global gradient boosting, calibrated ranges, comparison with Prophet |
| [`metrics/`](metrics/) | The year-long study, the guide and the metrics course, the surge classifier, charts and the code behind them |
| [`docs/`](docs/) | Web pages: presentation, guide, metrics course, slides, dictionary and interactive explorers |
| [`kaggle/`](kaggle/) | Candidate submission files, not submitted |
| [`VERIFICATION.md`](VERIFICATION.md) | How the results were checked |

## Explore results by store and product family

The [forecast explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/forecast_explorer.html) shows any store × family, or a total, over the year with three models side by side (Prophet, gradient boosting, tuned gradient boosting), with per-period WAPE. The [series explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) shows one series or a total for one model at a time, with a switch between three models: [Prophet](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html?model=prophet) (model components), [gradient boosting](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html?model=gradient-boosting) (grouped Shapley contributions) and a [Temporal Fusion Transformer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html?model=tft) (factor weights and attention; scored on this one test month only, not in the year-long study). The layout, colours and axes stay the same when the model changes, and one table shows all scores side by side. These contributions describe the fitted model; they are not causal effects.

## Limits

- **These are development backtests.** No model was fitted on the days it was scored on, but the month-start feature was developed after inspecting data that includes all windows. Confirm the results on new data before deployment.
- The case-study month uses the recorded promotions for all 28 days. When Prophet receives only the first 16 days of the promotion plan and estimates the remaining 12, its WAPE on that month rises (see the notebook).
- The surge-alarm prices are invented, and equal for every product. The classifier also sees the latest four weeks of sales, which the gradient-boosting sales model does not.
- Sales are observed purchases, not uncensored demand. There are no inventory or stock-out records.
- The data is at product-family level. Real replenishment happens at SKU level.
- The example leftover/shortage calculations are positive and negative forecast errors against observed sales. They are **not measured food waste, recovered revenue or an inventory simulation**.
- Aggregate coverage can hide failures. For series below one unit per day, coverage on positive-sales days is only about 47% for Prophet and 44% for gradient boosting.
- Gradient-boosting ranges use empirical residual percentiles from earlier backtests. This is a useful calibration check, without an established finite-sample coverage guarantee for dependent time series.
- The year-long study covers 13 periods between July 2016 and July 2017, so it holds one Christmas and one year of the same chain. The winner rule is post hoc (written after a first look at the scores). Tuned models were tuned on the same periods they are scored on; the final test period is kept apart.
- The yearly ranking depends on where the history starts (see above), and the cost results use assumed prices.

## Kaggle is a separate accuracy task

This study evaluates a 28-day business forecasting problem. Kaggle evaluates its own 16-day test period with RMSLE. The [Kaggle folder](kaggle/) contains two candidate submission files generated from the existing forecasts, aligned to the official test IDs. **They have not been submitted and have no leaderboard score.**

Gradient boosting is the stronger starting candidate on the local RMSLE comparison. A competition-focused extension should use 16-day chronological validation, RMSLE-based model selection and a fresh final holdout. It should report its own results separately.

## Scope and rights

The [verification notes](VERIFICATION.md) describe how the results were checked. The code, text and pages are under the [MIT licence](LICENSE); the data keeps the terms of its source.
