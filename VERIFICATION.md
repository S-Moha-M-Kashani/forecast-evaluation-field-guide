# Verification and provenance

Checked on 8 December 2026.

- The full main notebook executed successfully in a separate working directory: 23 code cells, no error outputs. Its regenerated headline metrics match the saved results to the reported precision.
- Prophet metrics were also independently recomputed by joining the exported predictions to the source sales on date, store and family. The weekday-mean baseline was independently reconstructed from the preceding 28 days.
- The gradient-boosting core notebook, through training, evaluation and forecast export, also executed successfully in isolation. Its WAPE, RMSLE and aggregate coverage match the saved values. The costly Shapley and aggregate-explorer appendices were inspected from saved artifacts rather than rerun.
- Both 28-day future forecast files have 49,896 unique keys, finite nonnegative predictions and ordered P10/P50/P90 values.
- Each candidate Kaggle file has 28,512 rows, columns `id,sales`, exactly the sample-submission ID order, no missing predictions and no negative predictions. File hashes are recorded in `kaggle/manifest.json`.
- Browser checks confirmed slide navigation, charts and the Prophet explorer's 55 store options and 34 family options, including aggregate selections. Switching to Store 7 / PRODUCE renders seven charts.
- After publication, GitHub Pages returned HTTP 200. A live browser check confirmed the 16-slide deck, 15 chart canvases, navigation to slide 2 and the public explorer's Store 7 / PRODUCE view with seven charts. No console errors were reported for the live explorer.

## Metrics guide (earlier version)

Checked on 9 December 2026. This section describes the first version of the guide, which scored two sales models on a handful of 28-day periods in spring and summer 2017. The year-long study below replaces it; the scripts have since been rewritten.

- `metrics/backtest.py` (still in the repository for the earlier study) refits both sales models for the first cross-validation windows and the final window. It stops if any window's WAPE differs from the published study.
- `metrics/metrics.py` recomputes the error metrics for cross-validation and the final window and stops if they differ from the published results.
- `metrics/classify.py` scores each window with a classifier trained only on earlier windows. Usual sales always come from the 28 days before each window.
- All cut-offs are chosen on the cross-validation windows, then applied unchanged to the final window.
- Corrected after version 0.2.1: the sales models' alarm lines had been tuned on fitted values of the month before the final window, not on real forecasts. The claim that gradient boosting is cheaper for fresh food above a cost ratio of 2.9 held only in the final window; the guide now says so.
- Corrected after version 0.2.2: store 52 opened on 20 April 2017, six days before the first window, and Prophet's upper forecast for it reached about 47 billion units. A store now counts in a window only once it has sold for 56 days before it starts, for every model and also for the classifier's training windows. `metrics/metrics.py` still checks the study's published numbers on the data before this rule. No winner changes.
- In that version, every cross-validation score in the course was an average over its few windows ± their standard deviation, and models were also compared by the gap in each window.
- `metrics/course.py` builds the course page from `metrics.json`, `classify.json` and the charts, so no table number is typed by hand. A browser check confirmed 26 tables, 13 exercises, working contents links and the hover notes on each window's name.
- The euro amounts are invented. The classifier also sees the latest four weeks of sales, which the gradient-boosting sales model does not.

## Year-long study, checked on 11 December 2026

The study now has eight forecasts (last week, weekday mean, exponential smoothing, Prophet, gradient boosting, the TFT, and tuned Prophet and tuned gradient boosting) on 13 rolling 28-day periods plus a final test. These are the checks in the scripts; each stops with an error when it fails.

- `metrics/assemble13.py` stops unless the combined forecast table has 698,544 rows (648,648 in the 13 periods, 49,896 in the final test), no duplicate store, family and day keys, and no missing value. It also stops if the final-test WAPE of Prophet or of gradient boosting differs from the published case-study value by 0.0005 or more.
- `metrics/metrics.py` and `metrics/significance.py` recompute the weekday-mean WAPE for the last periods and the final-test WAPE of both default models against the earlier published results, and stop on a gap of 0.0005 or more. `significance.py` also stops if its settings (the 2% zone, the number of bootstrap draws, the seed) differ from `evaluate13.py`, and if any bootstrap draw is not a finite number.
- `metrics/build.py` (guide and dictionary) and `metrics/slides.py` (slides) stop unless the winner file names no single winner among all eight forecasts (tuned gradient boosting and the TFT cannot be separated) and among the default ones, unless the run with the history from June 2015 (which has no TFT) has the verdict the text states, and unless the cost verdicts are the ones the text states. Every number in the prose comes from a placeholder filled from the result files; a wording check stops the build on banned words or an em dash.
- `metrics/course.py` stops unless there are 13 periods and 8 models, unless its averages match `evaluation13.json`, and unless every claim a lesson makes (for example which model leans high or low, or which forecast catches the most surges) holds in the data. It also stops on any bare percentage typed in the lesson text and on any placeholder left unfilled.
- `metrics/explorer13.py` stops unless the axis has 392 days and 14 cut-off dates, unless every per-period WAPE in the four-model explorer matches `metrics.json` within 0.0005, and if the page is 30 MB or larger. `metrics/test_explorer.py` and `metrics/test_markup.py` repeat these checks and test that a young store is dropped and that every cost markup uses only the other periods.
- The winner rule in `metrics/winner.py` was written after a first look at the yearly scores. It is a post-hoc rule: it was applied unchanged to every later run, but it was not fixed in advance. The test period is not used by the rule; it is reported afterwards.
- The cost results use assumed prices, and the tuned models were tuned on the same 13 periods they are scored on.
- The web pages in `docs/` are built from the private project by a sync script; it checks that every link in the navigation bar points to a file in `docs/` and that every link from the guide to a slide exists in the slide deck.
- A text check looks for phrases from the earlier version in the README, this file and the built pages, and reports each hit.

These checks do not establish an untouched holdout, operational benefit or a Kaggle leaderboard result. They do not show that the order of the models would hold in another year or another chain of stores.
