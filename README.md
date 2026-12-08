# Retail forecasting: from evaluation to ordering decisions

An independent analysis by **Moha Kashani** of four-week grocery sales forecasts across 54 stores in Ecuador. Using public sales records from Corporación Favorita, I compared two forecasting models with a simple rule: estimate next Monday’s sales from the last four Mondays. [Kaggle dataset](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data)

Prophet had the lowest error measured in units. Gradient boosting scored better when errors were measured relative to sales on a logarithmic scale. For a store placing an order, another question matters: how costly is an overestimate compared with an underestimate? The study examines that trade-off and identifies the stock and cost data needed to measure it.

[View the presentation](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/) · [Explore any series](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) · [Read the main notebook](case_study.ipynb) · [Compare gradient boosting](extras/gradient_boosting.ipynb)

## The result depends on the decision

The evaluation window is **19 July–15 August 2017**, with 49,896 store × family × day observations. Three preceding 28-day rolling-origin windows provide earlier comparisons.

| Model | Daily WAPE | RMSLE | Bias | 80% interval coverage, days with positive sales |
|---|---:|---:|---:|---:|
| Repeat last week | 17.24% | 0.587 | −1.65% | — |
| Four-week weekday mean | 16.51% | 0.510 | +1.56% | — |
| Prophet | **13.79%** | 0.467 | −0.90% | 74.96% |
| Global gradient boosting | 14.31% | **0.416** | −0.60% | 80.19% |

Prophet reduces WAPE by **2.72 percentage points**, about **16.4% relative**, against the weekday mean. Gradient boosting has lower RMSLE. Neither result alone establishes the best inventory policy: that needs stock, shelf life, margins and the costs of shortages and leftovers.

The main backtests use recorded promotions throughout the forecast window. When Prophet receives only the first 16 days of the promotion plan and estimates the remaining 12, its 28-day WAPE is **14.02%**.

**Evaluation disclosure:** the final window was excluded from model fitting, but the month-start feature was developed after inspecting data that includes that window. Treat these numbers as development backtests, not an untouched final holdout or evidence of production performance. Confirm improvements on new chronological windows before deployment.

## Explore results by store and product family

The [Prophet explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer.html) shows individual series and totals, model components, evaluation errors and the next four weeks. The [gradient-boosting explorer](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/series_explorer_gradient_boosting.html) provides a companion view with grouped Shapley contributions. These contributions describe the fitted model; they are not causal effects.

## What the numbers do not prove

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

The main notebook must run first: the companion reads its forecast exports. The notebooks write generated files into `outputs/`. Training and explaining all series may take several minutes or longer, depending on hardware. The saved notebook outputs can be read without execution.

The HTML pages in `docs/` are presentation snapshots. The slide deck is best viewed on a desktop; its navigation is cramped at phone width. Charts use Chart.js from a CDN, so interactive charts need internet access. Explorers contain derived series extracts from the competition data; the raw training CSVs are excluded.

## Kaggle is a separate accuracy task

This study evaluates a 28-day business forecasting problem. Kaggle evaluates its own 16-day test period with RMSLE. The [Kaggle folder](kaggle/) contains two candidate submission files generated from the existing forecasts, aligned to the official test IDs. **They have not been submitted and have no leaderboard score.**

Gradient boosting is the stronger starting candidate on the local RMSLE comparison. A competition-focused extension should use 16-day chronological validation, RMSLE-based model selection and a fresh final holdout. It should report its own results separately.

## Scope and rights

The [verification notes](VERIFICATION.md) describe how the results were checked. The [licence](LICENSE) covers the original analysis and presentation materials.
