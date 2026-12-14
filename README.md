# A field guide to evaluating forecasts: from error scores to business decisions

**A good fit is not enough: the best forecast depends on the business goal, and one test month can mislead.**

The focus is evaluation, not model tuning: the models are the test subjects, and the same checks work for any model.

An independent analysis by **Moha Kashani** of four-week grocery sales forecasts for 54 stores and 33 product families in Ecuador (1,782 daily series, [Corporación Favorita data on Kaggle](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data)). It started as a case study on one test month. It now also repeats the test over a full year: seven forecasts (simple rules, exponential smoothing, Prophet, gradient boosting, and two tuned models) on 13 rolling 28-day periods plus a final test. A third model that predicts sales surges is used to teach decision-based metrics. The guide explains the method and can be read in five fields; only retail was measured (see Cases below).

[Presentation](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/) · [Guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html) · [Metrics course](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_guide.html) · [Metrics slides](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html) · [Forecast explorer, 3 models](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/forecast_explorer.html) · [Series explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) · [Dictionary](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_glossary.html) · [Main notebook](case_study.ipynb) · [Gradient boosting notebook](extras/gradient_boosting.ipynb)

![A year of forecasts, period by period](metrics/eval13-year.png)

<!-- results: written by build.py -->
## What I found

- **One model wins the year.** Tuned gradient boosting scores a yearly WAPE (units missed per 100 sold) of 14.9%, against 18.8% for the weekday average, and is ahead of every rival in at least 12 of 13 periods.
- **The size of the win depends on where the history starts.** With the history from June 2015, Prophet scores 16.1% and gradient boosting 15.7% (chances: Prophet better 8%, practically the same 36%, gradient boosting better 56%). So the large gap in the full table measures robustness to a damaged history, not accuracy.
- **Ordering at the cost level saved money for one model.** For fresh food with assumed prices, the order cost changed by −8% for tuned gradient boosting and by +2% for the default model, and it was not clearly cheaper than a flat markup.
<!-- end of results -->

## How far to trust this

- The results come from one data set: one chain of grocery stores in Ecuador, and one Christmas.
- All prices are assumed. The cost results show the method, not real money.
- The rule for the winner was written after a first look at the scores, and the tuned models were tuned on the same periods they are scored on.

## The lesson

The best forecast depends on the business goal, and one test month can mislead.

<!-- year table: written by build.py -->
## The year in one table

13 rolling periods of 28 days (20 Jul 2016 – 18 Jul 2017, Christmas included) plus the same final test, every model trained on the 779 days before each period. Scores are WAPE.

| Forecast | 13 periods: average ± spread | Middle period | Average rank (1 = best) | Final test |
|---|---|---|---|---|
| Last week | 23.5% ± 12.2% | 18.1% | 5.23 | 17.2% |
| Weekday mean | 18.8% ± 7.6% | 16.1% | 3.46 | 16.5% |
| Exponential smoothing (ETS) | 21.1% ± 10.9% | 16.3% | 4.23 | 16.2% |
| Prophet | 52.8% ± 76.1% | 26.9% | 6.15 | 13.8% |
| Gradient boosting | 15.7% ± 4.6% | 14.4% | 1.92 | 14.3% |
| Prophet, tuned | 44.0% ± 43.6% | 26.1% | 5.92 | 14.4% |
| **Gradient boosting, tuned** | **14.9% ± 4.2%** | **13.9%** | **1.08** | **12.2%** |

Details: `metrics/winner.md` (the winner rule in full) and sections 2 and 6 of the guide.
<!-- end of year table -->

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

**Explore by store and product family.** The [forecast explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/forecast_explorer.html) shows any store × family, or a total, over the year with three models side by side (Prophet, gradient boosting, tuned gradient boosting), with per-period WAPE. The [series explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) shows one series or a total for one model at a time, with a switch between three models: [Prophet](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html?model=prophet) (model components), [gradient boosting](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html?model=gradient-boosting) (grouped Shapley contributions) and a [Temporal Fusion Transformer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html?model=tft) (factor weights and attention; scored on this one test month only, not in the year-long study). The layout, colours and axes stay the same when the model changes, and one table shows all scores side by side. These contributions describe the fitted model; they are not causal effects.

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

The run order of the year-long study (backtest, tuning, evaluation, guide, course, slides, explorers) is in [`metrics/README.md`](metrics/README.md). The built pages are written into `metrics/`; the published copies in `docs/` have the project navigation bar added.

The main notebook must run first: the companion reads its forecast exports. The notebooks write generated files into `outputs/`. Training and explaining all series may take several minutes or longer, depending on hardware. The saved notebook outputs can be read without execution.

The HTML pages in `docs/` are presentation snapshots. The slide deck is best viewed on a desktop; its navigation is cramped at phone width. Charts use Chart.js from a CDN, so interactive charts need internet access. Explorers contain derived series extracts from the competition data; the raw training CSVs are excluded.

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


## The first case study: one test month (28 days, 19 Jul – 15 Aug 2017)

| | Hand method (4-week weekday mean) | Prophet |
|---|---|---|
| WAPE, daily (fit → cross-validation → test) | – → 16.1% → 16.5% | 10.9% → 13.2% → 13.8% |
| WAPE, test, with the promotion plan a store really has (16 of 28 days) | 16.5% | 14.0% |
| Bias, test | +1.6% | −0.9% |
| MAPE, test | 40.4% | 37.0% |
| Fresh units left over / short when ordering at the forecast | 9.0% / 4.2% | 5.5% / 5.0% |
| 80% range holds the actual (days with sales) | – | 75% |

MAE, RMSE, RMSLE and R² are in the appendix of the notebook and the slides. This is the original single-window case study; the year table above repeats the comparison over a full year.

## From a forecast to a decision

The [metrics course](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_guide.html) teaches the evaluation metrics step by step, each with a worked example, the real results, when to use it, its trap and an exercise. The [guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/field_guide.html) covers 15 metrics and the year-long comparison. The [dictionary](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_glossary.html) explains every term in plain words. Every number in them is computed from the saved result files, not typed by hand.

**Net gain = true positives × gain − false positives × cost**

![Net gain at every cut-off for the classifier, Prophet and gradient boosting](metrics/metrics-threshold.png)

The prices are invented to show the method. The best cut-off is a business decision, not a statistical one.

## Repository contents

| Path | Contents |
|---|---|
| [`case_study.ipynb`](case_study.ipynb) | Data exploration, baselines, Prophet, evaluation, ordering example |
| [`extras/gradient_boosting.ipynb`](extras/gradient_boosting.ipynb) | Global gradient boosting, calibrated ranges, comparison with Prophet |
| [`metrics/`](metrics/) | The year-long study, the guide and the metrics course, the surge classifier, charts and the code behind them |
| [`docs/`](docs/) | Web pages: presentation, guide, metrics course, slides, dictionary and interactive explorers |
| [`kaggle/`](kaggle/) | Candidate submission files, not submitted |
| [`VERIFICATION.md`](VERIFICATION.md) | How the results were checked |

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
