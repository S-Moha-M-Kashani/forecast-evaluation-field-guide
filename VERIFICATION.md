# Verification and provenance

Checked on 8 December 2026.

- The full main notebook executed successfully in a separate working directory: 23 code cells, no error outputs. Its regenerated headline metrics match the saved results to the reported precision.
- Prophet metrics were also independently recomputed by joining the exported predictions to the source sales on date, store and family. The weekday-mean baseline was independently reconstructed from the preceding 28 days.
- The gradient-boosting core notebook, through training, evaluation and forecast export, also executed successfully in isolation. Its WAPE, RMSLE and aggregate coverage match the saved values. The costly Shapley and aggregate-explorer appendices were inspected from saved artifacts rather than rerun.
- Both 28-day future forecast files have 49,896 unique keys, finite nonnegative predictions and ordered P10/P50/P90 values.
- Each candidate Kaggle file has 28,512 rows, columns `id,sales`, exactly the sample-submission ID order, no missing predictions and no negative predictions. File hashes are recorded in `kaggle/manifest.json`.
- Browser checks confirmed slide navigation, charts and the Prophet explorer's 55 store options and 34 family options, including aggregate selections. Switching to Store 7 / PRODUCE renders seven charts.
- After publication, GitHub Pages returned HTTP 200. A live browser check confirmed the 16-slide deck, 15 chart canvases, navigation to slide 2 and the public explorer's Store 7 / PRODUCE view with seven charts. No console errors were reported for the live explorer.

## Metrics guide

Checked on 9 December 2026.

- `metrics/backtest.py` refits both sales models for the three cross-validation windows and the final window. It stops if any window's WAPE differs from the published study.
- `metrics/metrics.py` recomputes the error metrics for cross-validation and the final window and stops if they differ from the published results.
- `metrics/classify.py` scores each window with a classifier trained only on earlier windows. Usual sales always come from the 28 days before each window.
- All cut-offs are chosen on the cross-validation windows, then applied unchanged to the final window.
- Corrected after version 0.2.1: the sales models' alarm lines had been tuned on fitted values of the month before the final window, not on real forecasts. The claim that gradient boosting is cheaper for fresh food above a cost ratio of 2.9 held only in the final window; the guide now says so.
- Corrected after version 0.2.2: store 52 opened on 20 April 2017, six days before the first window, and Prophet's upper forecast for it reached about 47 billion units. A store now counts in a window only once it has sold for 56 days before it starts, for every model and also for the classifier's training windows. `metrics/metrics.py` still checks the study's published numbers on the data before this rule. No winner changes.
- Every cross-validation score in the course is the average of the three windows ± their standard deviation, and models are also compared by the gap in each window.
- `metrics/course.py` builds the course page from `metrics.json`, `classify.json` and the charts, so no table number is typed by hand. A browser check confirmed 26 tables, 13 exercises, working contents links and the hover notes on each window's name.
- The euro amounts are invented. The classifier also sees the latest four weeks of sales, which the gradient-boosting sales model does not.

These checks do not establish an untouched holdout, statistical significance, operational benefit or a Kaggle leaderboard result. The public edition explicitly discloses those limits.
