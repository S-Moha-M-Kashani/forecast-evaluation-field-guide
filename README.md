# Retail forecasting: from evaluation to ordering decisions

**A good fit is not enough: the best forecast depends on the business goal.**

An independent analysis by **Moha Kashani** of four-week grocery sales forecasts for 54 stores and 33 product families in Ecuador (1,782 daily series, [Corporación Favorita data on Kaggle](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data)). It compares two forecasting models with a simple rule, the average of the last four same weekdays, and adds a third model that predicts sales surges.

[Presentation](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/) · [Metrics guide](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_guide.html) · [Series explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) · [Main notebook](case_study.ipynb) · [Gradient boosting notebook](extras/gradient_boosting.ipynb)

![Prophet wins on WAPE, RMSE and recall; gradient boosting wins on MAPE, RMSLE and precision](metrics/metrics-winners.png)

## Key findings

| Business question | Metric | Best model | Cross-validation | Final window |
|---|---|---|---|---|
| How many units do we miss overall? | WAPE | Prophet | **13.2%** vs 13.9% for gradient boosting | **13.8%** vs 14.3% |
| Are small products forecast well too? | RMSLE | Gradient boosting | **0.426** vs 0.458 for Prophet | **0.416** vs 0.467 |
| Which days will bring a sales surge? | AUC | Surge classifier | **0.770** vs 0.706 for Prophet | **0.767** vs 0.686 |

- **The cut-off is a business decision.** With example prices of €20 for a correct alarm and €10 for a false one, acting from a 33% chance of a surge earns over 50% more than acting from 50%, although it is right less often.
- **One month can mislead.** For fresh food, the final window alone suggests that gradient boosting is cheaper once a missing unit costs about 2.9 times a leftover one. In cross-validation, Prophet has fewer leftovers and fewer shortages.
- **No score settles the inventory policy.** That needs stock, shelf life, margins and the real costs of shortages and leftovers.

## How the models are compared

**Rolling-origin cross-validation** decides which model is better: three 28-day windows from 26 April to 18 July 2017, each forecast by models fitted only on earlier days. The **final window**, 19 July to 15 August 2017, checks whether the result holds.

| Model | WAPE, cross-validation | WAPE, final | RMSLE, cross-validation | RMSLE, final | Bias, cross-validation | Bias, final |
|---|---:|---:|---:|---:|---:|---:|
| Repeat last week | 17.22% | 17.24% | 0.566 | 0.587 | −2.90% | −1.65% |
| Four-week weekday mean | 16.07% | 16.51% | 0.512 | 0.510 | **+0.16%** | +1.56% |
| Prophet | **13.22%** | **13.79%** | 0.458 | 0.467 | −0.76% | −0.90% |
| Global gradient boosting | 13.88% | 14.31% | **0.426** | **0.416** | −2.49% | **−0.60%** |

Prophet has the lower WAPE in two of the three cross-validation windows and in the final one. Gradient boosting wins the window from 21 June. On days with sales in the final window, the 80% ranges contain the actual value 75.0% of the time for Prophet and 80.2% for gradient boosting.

## From a forecast to a decision

The [metrics guide](metrics/article.md) explains 15 metrics in plain language, with formula, retail use, general use, advantage and weakness. It then turns the forecast into a yes/no question, "will this product group sell at least 20% more than usual?", and prices every alarm:

**Net gain = true positives × gain − false positives × cost**

![Net gain at every cut-off for the classifier, Prophet and gradient boosting](metrics/metrics-threshold.png)

The prices are invented to show the method. The best cut-offs are chosen on the cross-validation windows. "Final test" shows what the same cut-offs earned in the final window.

## Repository contents

| Path | Contents |
|---|---|
| [`case_study.ipynb`](case_study.ipynb) | Data exploration, baselines, Prophet, evaluation, ordering example |
| [`extras/gradient_boosting.ipynb`](extras/gradient_boosting.ipynb) | Global gradient boosting, calibrated ranges, comparison with Prophet |
| [`metrics/`](metrics/) | Metrics guide, surge classifier, net gain, charts and the code behind them |
| [`docs/`](docs/) | Web pages: presentation, metrics guide and interactive explorers |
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
- The rolling windows cover spring and summer 2017. Annual robustness and differences between models have not been established by a statistical significance test.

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

To recompute the metrics guide after both notebooks have run:

```bash
uv run python metrics/backtest.py   # saves the forecasts of both models for all four windows
uv run python metrics/metrics.py    # scores them: cross-validation and final window
uv run python metrics/classify.py   # trains the classifier, prices every cut-off
uv run python metrics/build.py      # redraws the images and pages (macOS with Google Chrome)
```

The main notebook must run first: the companion reads its forecast exports. The notebooks write generated files into `outputs/`. Training and explaining all series may take several minutes or longer, depending on hardware. The saved notebook outputs can be read without execution.

The HTML pages in `docs/` are presentation snapshots. The slide deck is best viewed on a desktop; its navigation is cramped at phone width. Charts use Chart.js from a CDN, so interactive charts need internet access. Explorers contain derived series extracts from the competition data; the raw training CSVs are excluded.

## Kaggle is a separate accuracy task

This study evaluates a 28-day business forecasting problem. Kaggle evaluates its own 16-day test period with RMSLE. The [Kaggle folder](kaggle/) contains two candidate submission files generated from the existing forecasts, aligned to the official test IDs. **They have not been submitted and have no leaderboard score.**

Gradient boosting is the stronger starting candidate on the local RMSLE comparison. A competition-focused extension should use 16-day chronological validation, RMSLE-based model selection and a fresh final holdout. It should report its own results separately.

## Scope and rights

The [verification notes](VERIFICATION.md) describe how the results were checked. The [licence](LICENSE) covers the original analysis and presentation materials.
