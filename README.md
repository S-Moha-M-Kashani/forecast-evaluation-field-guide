# Retail forecasting: from evaluation to ordering decisions

**A good fit is not enough: the best forecast depends on the business goal.**

The focus is evaluation, not model tuning: the models are the test subjects, and the same checks work for any model.

An independent analysis by **Moha Kashani** of four-week grocery sales forecasts for 54 stores and 33 product families in Ecuador (1,782 daily series, [Corporación Favorita data on Kaggle](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data)). It compares two forecasting models with a simple rule, the average of the last four same weekdays, and adds a third model that predicts sales surges.

[Presentation](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/) · [Metrics course](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_guide.html) · [Metrics slides](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html) · [Series explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) · [Main notebook](case_study.ipynb) · [Gradient boosting notebook](extras/gradient_boosting.ipynb)

![Prophet wins on WAPE, RMSE and recall; gradient boosting wins on MAPE, RMSLE and precision](metrics/metrics-winners.png)

## Key findings

| Business question | Metric | Best model | Cross-validation, average ± spread | Better in | Final window |
|---|---|---|---|---|---|
| How many units do we miss overall? | WAPE | Prophet | **12.7% ± 1.0** vs 13.4% ± 1.9 for gradient boosting | 2 of 3 periods | **13.8%** vs 14.3% |
| Are small products forecast well too? | RMSLE | Gradient boosting | **0.421 ± 0.024** vs 0.442 ± 0.029 for Prophet | 2 of 3 periods | **0.416** vs 0.467 |
| Which days will bring a sales surge? | AUC | Surge classifier | **0.767 ± 0.018** vs 0.705 ± 0.014 for Prophet | all 3 periods | **0.767** vs 0.686 |

- **The cut-off is a business decision.** With example prices of €20 for a correct alarm and €10 for a false one, acting from a 33% chance of a surge earns over 60% more than acting from 50%, although it is right less often.
- **One month can mislead.** For fresh food, the final window alone suggests that gradient boosting is cheaper once a missing unit costs about 2.9 times a leftover one. In cross-validation, Prophet has fewer leftovers and fewer shortages.
- **Most model gaps are noise.** Between Prophet and gradient boosting, only the recall lead is reliable. The other gaps are smaller than the usual swing from window to window.
- **Order by the cost, not the middle.** With example prices, ordering at the level that shortage and leftover costs call for (the newsvendor rule) cut order cost by about 17% for Prophet and 24% for gradient boosting in cross-validation: more than the choice of model saves. A real ordering policy still needs stock, shelf life, margins and the true costs.

## How the models are compared

**Rolling-origin cross-validation** decides which model is better. There are three 28-day windows from 26 April to 18 July 2017. For each one, the models are fitted only on earlier days and forecast the next 28 days in one go. The **final window**, 19 July to 15 August 2017, checks whether the result holds.

A store counts in a window only once it has sold for 56 days before the window starts. This removes store 52, which opened on 20 April 2017, from the April and May windows, for every model alike. The main notebook and the presentation keep it; that raises every model's error there (Prophet's cross-validation WAPE: 13.22%) and changes no winner.

### Cross-validation grades

Average of the three windows ± their standard deviation, then the final window. Bold marks the best average.

| Model | WAPE, cross-validation | WAPE, final | RMSLE, cross-validation | RMSLE, final | Bias, cross-validation | Bias, final | MASE, cross-validation | MASE, final |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Repeat last week | 17.12% ± 0.23 | 17.24% | 0.547 ± 0.026 | 0.587 | −2.92% ± 2.47 | −1.65% | 0.970 ± 0.071 | 1.386 |
| Four-week weekday mean | 15.54% ± 1.29 | 16.51% | 0.484 ± 0.044 | 0.510 | +0.80% ± 2.24 | +1.56% | 0.840 ± 0.093 | 1.289 |
| Prophet | **12.74% ± 0.99** | **13.79%** | 0.442 ± 0.029 | 0.467 | **−0.13% ± 2.01** | −0.90% | 0.781 ± 0.083 | 1.222 |
| Global gradient boosting | 13.44% ± 1.87 | 14.31% | **0.421 ± 0.024** | **0.416** | −1.93% ± 2.52 | **−0.60%** | **0.746 ± 0.098** | **1.121** |

### The models compared window by window

Each model's spread is larger than the gap between them, because some months are harder for every model. The fair comparison is the gap in each window.

| Metric | Comparison | 26 Apr window | 24 May window | 21 Jun window | Average gap ± spread | Who was better |
|---|---|---:|---:|---:|---:|---|
| WAPE | Prophet − Gradient boosting | −1.4 pts | −1.1 pts | +0.4 pts | −0.7 pts ± 0.9 pts | Prophet, 2 of 3 |
| RMSE (units) | Prophet − Gradient boosting | −43.7 | −42.1 | −8.6 | −31.5 ± 19.8 | Prophet, all three |
| MAPE (days with sales) | Prophet − Gradient boosting | +1.5 pts | −0.8 pts | +1.8 pts | +0.8 pts ± 1.5 pts | Gradient boosting, 2 of 3 |
| RMSLE | Prophet − Gradient boosting | +0.036 | −0.002 | +0.030 | +0.021 ± 0.021 | Gradient boosting, 2 of 3 |
| MASE | Prophet − Gradient boosting | +0.025 | +0.008 | +0.073 | +0.035 ± 0.034 | Gradient boosting, all three |
| ROC-AUC | Classifier − Prophet | +0.043 | +0.045 | +0.096 | +0.061 ± 0.030 | Classifier, all three |
| PR-AUC | Classifier − Prophet | +0.053 | +0.019 | +0.120 | +0.064 ± 0.052 | Classifier, all three |
| Net gain, false alarm €10 | Classifier − Prophet | −530 € | −3,690 € | +6,400 € | +727 € ± 5,161 € | Prophet, 2 of 3 |

Prophet's WAPE lead holds in two of three windows; gradient boosting's MASE lead holds in all three. The classifier ranks surges better than Prophet in every window, but its lead in net gain holds in only one. Three windows are too few for a formal significance test.

On days with sales in the final window, the 80% ranges contain the actual value 75.0% of the time for Prophet and 80.2% for gradient boosting.

## From a forecast to a decision

The [metrics course](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_guide.html) teaches 27 evaluation metrics in 14 lessons, each with a worked example, the real results, when to use it, its trap and an exercise. Every cross-validation score is shown with its spread, and every table is generated from the results files. A shorter [article](metrics/article.md) covers 15 of them. Both turn the forecast into a yes/no question, "will this product group sell at least 20% more than usual?", and prices every alarm:

**Net gain = true positives × gain − false positives × cost**

![Net gain at every cut-off for the classifier, Prophet and gradient boosting](metrics/metrics-threshold.png)

The prices are invented to show the method. The best cut-offs are chosen on the cross-validation windows. "Final test" shows what the same cut-offs earned in the final window.

## Repository contents

| Path | Contents |
|---|---|
| [`case_study.ipynb`](case_study.ipynb) | Data exploration, baselines, Prophet, evaluation, ordering example |
| [`extras/gradient_boosting.ipynb`](extras/gradient_boosting.ipynb) | Global gradient boosting, calibrated ranges, comparison with Prophet |
| [`metrics/`](metrics/) | Metrics course and article, surge classifier, net gain, charts and the code behind them |
| [`docs/`](docs/) | Web pages: presentation, metrics course and interactive explorers |
| [`kaggle/`](kaggle/) | Candidate submission files, not submitted |
| [`VERIFICATION.md`](VERIFICATION.md) | How the results were checked |

## Explore results by store and product family

The [Prophet explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) shows individual series and totals, model components, evaluation errors and the next four weeks. The [gradient-boosting explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer_gradient_boosting.html) provides a companion view with grouped Shapley contributions. These contributions describe the fitted model; they are not causal effects.

## Limits

- **These are development backtests.** No model was fitted on the days it was scored on, but the month-start feature was developed after inspecting data that includes all windows. Confirm the results on new data before deployment.
- The main backtests use the recorded promotions for all 28 days. When Prophet receives only the first 16 days of the promotion plan and estimates the remaining 12, its final-window WAPE rises from 13.79% to **14.02%**.
- The surge-alarm prices are invented, and equal for every product. The classifier also sees the latest four weeks of sales, which the gradient-boosting sales model does not.
- Sales are observed purchases, not uncensored demand. There are no inventory or stock-out records.
- The data is at product-family level. Real replenishment happens at SKU level.
- The example leftover/shortage calculations are positive and negative forecast errors against observed sales. They are **not measured food waste, recovered revenue or an inventory simulation**.
- Aggregate coverage can hide failures. For series below one unit per day, coverage on positive-sales days is only about 47% for Prophet and 44% for gradient boosting.
- Gradient-boosting ranges use empirical residual percentiles from earlier backtests. This is a useful calibration check, without an established finite-sample coverage guarantee for dependent time series.
- The rolling windows cover spring and summer 2017. Annual robustness has not been tested. Differences between models are shown window by window with their spread, but three windows are too few for a statistical significance test.

## Reproduce the analysis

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

To recompute the metrics course and article after both notebooks have run:

```bash
uv run python metrics/backtest.py   # saves the forecasts of both models for all four windows
uv run python metrics/metrics.py    # scores them: cross-validation and final window
uv run python metrics/classify.py   # trains the classifier, prices every cut-off
uv run python metrics/build.py      # redraws the images and the article (macOS with Google Chrome)
uv run python metrics/course.py     # builds the course page; copy metrics/course.html to docs/metrics_guide.html
python3 metrics/slides.py           # builds docs/metrics_slides.html from the three result files (metrics, classify, costs)
```

The main notebook must run first: the companion reads its forecast exports. The notebooks write generated files into `outputs/`. Training and explaining all series may take several minutes or longer, depending on hardware. The saved notebook outputs can be read without execution.

The HTML pages in `docs/` are presentation snapshots. The slide deck is best viewed on a desktop; its navigation is cramped at phone width. Charts use Chart.js from a CDN, so interactive charts need internet access. Explorers contain derived series extracts from the competition data; the raw training CSVs are excluded.

## Kaggle is a separate accuracy task

This study evaluates a 28-day business forecasting problem. Kaggle evaluates its own 16-day test period with RMSLE. The [Kaggle folder](kaggle/) contains two candidate submission files generated from the existing forecasts, aligned to the official test IDs. **They have not been submitted and have no leaderboard score.**

Gradient boosting is the stronger starting candidate on the local RMSLE comparison. A competition-focused extension should use 16-day chronological validation, RMSLE-based model selection and a fresh final holdout. It should report its own results separately.

## Scope and rights

The [verification notes](VERIFICATION.md) describe how the results were checked. The [licence](LICENSE) covers the original analysis and presentation materials.
