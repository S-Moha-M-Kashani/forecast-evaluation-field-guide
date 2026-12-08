# Verification and provenance

Checked on 8 December 2026.

- The full main notebook executed successfully in a separate working directory: 23 code cells, no error outputs. Its regenerated headline metrics match the saved results to the reported precision.
- Prophet metrics were also independently recomputed by joining the exported predictions to the source sales on date, store and family. The weekday-mean baseline was independently reconstructed from the preceding 28 days.
- The gradient-boosting core notebook, through training, evaluation and forecast export, also executed successfully in isolation. Its WAPE, RMSLE and aggregate coverage match the saved values. The costly Shapley and aggregate-explorer appendices were inspected from saved artifacts rather than rerun.
- Both 28-day future forecast files have 49,896 unique keys, finite nonnegative predictions and ordered P10/P50/P90 values.
- Each candidate Kaggle file has 28,512 rows, columns `id,sales`, exactly the sample-submission ID order, no missing predictions and no negative predictions. File hashes are recorded in `kaggle/manifest.json`.
- Browser checks confirmed slide navigation, charts and the Prophet explorer's 55 store options and 34 family options, including aggregate selections. Switching to Store 7 / PRODUCE renders seven charts.
- After publication, GitHub Pages returned HTTP 200. A live browser check confirmed the 16-slide deck, 15 chart canvases, navigation to slide 2 and the public explorer's Store 7 / PRODUCE view with seven charts. No console errors were reported for the live explorer.

These checks do not establish an untouched holdout, statistical significance, operational benefit or a Kaggle leaderboard result. The public edition explicitly discloses those limits.
