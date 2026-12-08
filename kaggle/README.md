# Candidate competition submissions

Competition: [Store Sales: Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data).

| File | Source | Status |
|---|---|---|
| `submission_gbm.csv` | P50 from the existing global gradient-boosting forecast | Prepared locally; not submitted |
| `submission_prophet.csv` | P50 from the existing Prophet forecast | Prepared locally; not submitted |

Each file contains 28,512 rows for 16–31 August 2017, with columns `id,sales`. Predictions were joined to `test.csv` on date, store and family, preserving the official sample ID order. They are existing-model benchmarks, not newly tuned competition solutions.

There is no leaderboard score yet. The local 28-day RMSLE comparison is 0.416 for gradient boosting and 0.467 for Prophet. It is not a score on Kaggle's hidden test labels.

After configuring your Kaggle account locally and accepting the competition rules yourself if required, the CLI submission command is:

```bash
kaggle competitions submit -c store-sales-time-series-forecasting \
  -f kaggle/submission_gbm.csv \
  -m "Global gradient boosting benchmark on Favorita grocery sales"
```

Keep API credentials out of Git. Publishing a runnable Kaggle notebook is a separate step: the existing notebooks expect a local `data/` folder or Colab secrets and have not yet been adapted to Kaggle's mounted input directory.
