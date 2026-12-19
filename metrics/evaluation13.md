# Evaluation of the 13-window backtest

Plain-language report, written by `evaluate13.py` from `evaluation13.json`. Numbers are the mean ± the spread (sample SD) over the 13 cross-validation windows (28 days each, 20 Jul 2016 to 21 Jun 2017). The last window (19 Jul 2017) is the test, shown in [brackets]. The test is never mixed into a mean or a verdict.

## 1. Main table (default settings)

WAPE = units missed per 100 sold (lower is better). Bias = forecast minus sales, as a share of sales (0 is best). MAE = units missed per row. RMSLE = relative miss. The last column drops the Christmas window (7 Dec 2016 to 3 Jan 2017).

| Model | WAPE cv ± SD [test] | Bias cv ± SD [test] | MAE cv ± SD [test] | RMSLE cv ± SD [test] | WAPE cv without Christmas |
|---|---|---|---|---|---|
| Last week | 23.5% ± 12.2% [17.2%] | -0.8% ± 5.2% [-1.7%] | 112.62 ± 62.94 [80.97] | 0.786 ± 0.408 [0.587] | 22.3% ± 11.8% |
| Weekday mean | 18.8% ± 7.6% [16.5%] | -0.7% ± 5.3% [+1.6%] | 89.87 ± 41.74 [77.54] | 0.632 ± 0.262 [0.510] | 17.4% ± 5.9% |
| ETS | 21.1% ± 10.9% [16.2%] | -6.1% ± 3.5% [-1.9%] | 101.48 ± 57.04 [75.99] | 0.638 ± 0.337 [0.486] | 19.9% ± 10.3% |
| Prophet | 52.8% ± 76.1% [13.8%] | +26.0% ± 78.9% [-0.9%] | 236.83 ± 313.86 [64.78] | 0.767 ± 0.260 [0.467] | 54.0% ± 79.3% |
| Gradient boosting | 15.7% ± 4.6% [14.3%] | -2.2% ± 3.5% [-0.6%] | 75.20 ± 27.13 [67.16] | 0.623 ± 0.262 [0.416] | 14.6% ± 2.3% |
| TFT | 15.2% ± 4.2% [13.6%] | -2.3% ± 5.0% [+0.4%] | 72.27 ± 24.71 [63.65] | 0.673 ± 0.263 [0.511] | 14.1% ± 1.7% |

## 2. Range quality (P10 to P90, target 80% of days with sales inside)

| Model | Coverage cv ± SD [test] | Width (units) cv ± SD [test] | Interval score cv ± SD [test] |
|---|---|---|---|
| ETS | 90.7% ± 3.4% [92.3%] | 1293.9 ± 333.7 [845.7] | 1419.7 ± 520.2 [881.0] |
| Prophet | 70.4% ± 4.5% [75.0%] | 1252.1 ± 2691.7 [182.9] | 1717.2 ± 2976.1 [336.3] |
| Gradient boosting | 86.1% ± 2.6% [86.8%] | 511.4 ± 105.2 [416.8] | 639.4 ± 138.2 [554.9] |
| TFT | 74.0% ± 2.8% [73.3%] | 176.0 ± 42.7 [184.0] | 388.7 ± 167.9 [325.0] |

A range is honest when its coverage sits near 80%. Lower width and interval score are better, but only at similar coverage.

## 3. Fresh families: waste and shortage

Waste = units forecast above sales, shortage = units forecast below sales, both as a share of fresh sales (cv mean ± SD [test]).

| Model | Waste | Shortage |
|---|---|---|
| Last week | 10.2% ± 6.4% [7.1%] | 10.4% ± 4.9% [5.7%] |
| Weekday mean | 7.6% ± 2.9% [9.0%] | 7.9% ± 3.7% [4.2%] |
| ETS | 7.1% ± 3.2% [7.5%] | 11.5% ± 7.7% [5.5%] |
| Prophet | 89.1% ± 215.9% [5.5%] | 20.8% ± 13.7% [5.0%] |
| Gradient boosting | 7.0% ± 2.9% [7.9%] | 7.6% ± 2.9% [4.1%] |
| TFT | 6.4% ± 3.5% [7.7%] | 7.7% ± 1.9% [4.0%] |
| Prophet tuned | 69.7% ± 130.8% [5.5%] | 16.2% ± 12.3% [5.2%] |
| Gradient boosting tuned | 7.0% ± 3.2% [6.2%] | 7.0% ± 2.4% [3.7%] |

## 4. Order cost on fresh families

Prices are assumptions (the data has none). The stock level is an approximation: a normal shape on the log scale through the saved P10/P50/P90, the same rule for every model. Cost is euros per 28-day window, summed over fresh series: shortage price × units short + leftover price × units left. "Middle" = ordering the P50 forecast. "At level" = ordering at the cost-optimal stock level. "Achieved" = share of days with sales at or below the order, next to the target. **OFF TARGET** = more than 10 points from the target, so that cost row is unreliable.

### Cheap leftovers (shortage 0.50, leftover 0.50, target level 50%)

| Model | Cost, middle (cv ± SD [test]) | Cost, at level (cv ± SD [test]) | Achieved vs target (cv) | Flag |
|---|---|---|---|---|
| Last week | 801,674 ± 436,000 [488,029] | n/a (no range) | n/a | n/a |
| Weekday mean | 605,351 ± 239,158 [501,713] | n/a (no range) | n/a | n/a |
| ETS | 728,597 ± 422,427 [497,093] | 728,597 ± 422,427 [497,093] | 47.9% vs 50% | ok |
| Prophet | 4,037,925 ± 7,373,637 [399,285] | 4,037,925 ± 7,373,637 [399,285] | 49.7% vs 50% | ok |
| Gradient boosting | 567,258 ± 193,081 [459,692] | 567,258 ± 193,081 [459,692] | 51.6% vs 50% | ok |
| TFT | 545,381 ± 151,718 [445,195] | 545,381 ± 151,718 [445,195] | 49.4% vs 50% | **OFF TARGET** |
| Prophet tuned | 3,301,537 ± 4,840,349 [407,518] | 3,301,537 ± 4,840,349 [407,518] | 50.0% vs 50% | ok |
| Gradient boosting tuned | 545,989 ± 187,118 [378,068] | 545,989 ± 187,118 [378,068] | 51.7% vs 50% | ok |

### Middle (shortage 0.30, leftover 0.70, target level 30%)

| Model | Cost, middle (cv ± SD [test]) | Cost, at level (cv ± SD [test]) | Achieved vs target (cv) | Flag |
|---|---|---|---|---|
| Last week | 797,992 ± 465,461 [508,111] | n/a (no range) | n/a | n/a |
| Weekday mean | 599,777 ± 228,724 [574,803] | n/a (no range) | n/a | n/a |
| ETS | 657,955 ± 346,390 [527,217] | 975,199 ± 206,827 [580,130] | 12.4% vs 30% | **OFF TARGET** |
| Prophet | 5,002,168 ± 10,521,623 [406,899] | 2,503,205 ± 4,159,927 [339,036] | 32.8% vs 30% | ok |
| Gradient boosting | 557,244 ± 198,445 [517,531] | 1,392,949 ± 403,916 [1,434,618] | 7.1% vs 30% | **OFF TARGET** |
| TFT | 524,233 ± 195,959 [502,600] | 478,357 ± 167,201 [385,139] | 31.5% vs 30% | **OFF TARGET** |
| Prophet tuned | 4,124,171 ± 6,938,684 [410,833] | 2,938,179 ± 4,860,486 [346,873] | 33.1% vs 30% | ok |
| Gradient boosting tuned | 545,274 ± 205,391 [417,044] | 1,364,744 ± 399,323 [1,375,829] | 7.4% vs 30% | **OFF TARGET** |

### Costly leftovers (shortage 0.20, leftover 0.80, target level 20%)

| Model | Cost, middle (cv ± SD [test]) | Cost, at level (cv ± SD [test]) | Achieved vs target (cv) | Flag |
|---|---|---|---|---|
| Last week | 796,151 ± 483,083 [518,152] | n/a (no range) | n/a | n/a |
| Weekday mean | 596,990 ± 227,429 [611,348] | n/a (no range) | n/a | n/a |
| ETS | 622,633 ± 312,631 [542,279] | 847,257 ± 143,878 [557,530] | 6.5% vs 20% | **OFF TARGET** |
| Prophet | 5,484,290 ± 12,098,990 [410,706] | 1,709,278 ± 2,668,017 [273,659] | 24.2% vs 20% | ok |
| Gradient boosting | 552,237 ± 206,467 [546,450] | 1,105,886 ± 312,546 [1,168,892] | 5.1% vs 20% | **OFF TARGET** |
| TFT | 513,659 ± 222,195 [531,302] | 397,787 ± 169,374 [306,162] | 22.9% vs 20% | **OFF TARGET** |
| Prophet tuned | 4,535,487 ± 7,991,613 [412,490] | 2,539,727 ± 4,587,153 [279,346] | 24.8% vs 20% | ok |
| Gradient boosting tuned | 544,916 ± 218,292 [436,532] | 1,088,867 ± 310,172 [1,128,802] | 5.4% vs 20% | **OFF TARGET** |

## 5. Verdicts (paired resampling of windows, then series)

2,000 draws, seed 0, the 13 cv windows only. Zone of "practically the same": 2% of the better score (bias: 0.5 points). Each cell names the more likely winner, or "same". A star (*) means the verdict flips between zone widths of 1% and 5% (depends on the zone). Bias is compared as its size, ignoring sign.

| A vs B | WAPE: chances A / same / B | WAPE verdict | Bias | MAE | RMSLE |
|---|---|---|---|---|---|
| Last week vs Weekday mean | 0.00 / 0.00 / 1.00 | Weekday mean | Weekday mean* | Weekday mean | Weekday mean |
| ETS vs Weekday mean | 0.00 / 0.03 / 0.97 | Weekday mean | Weekday mean | Weekday mean | ETS* |
| Prophet vs Weekday mean | 0.00 / 0.00 / 1.00 | Weekday mean | Weekday mean | Weekday mean | Weekday mean |
| Gradient boosting vs Weekday mean | 1.00 / 0.00 / 0.00 | Gradient boosting | Gradient boosting* | Gradient boosting | Gradient boosting* |
| TFT vs Weekday mean | 1.00 / 0.00 / 0.00 | TFT | Weekday mean* | TFT | Weekday mean |
| Prophet tuned vs Weekday mean | 0.00 / 0.00 / 1.00 | Weekday mean | Weekday mean | Weekday mean | Weekday mean |
| Gradient boosting tuned vs Weekday mean | 1.00 / 0.00 / 0.00 | Gradient boosting tuned | Gradient boosting tuned* | Gradient boosting tuned | Gradient boosting tuned* |
| ETS vs Prophet | 0.99 / 0.00 / 0.01 | ETS | ETS | ETS | ETS |
| ETS vs Gradient boosting | 0.00 / 0.00 / 1.00 | Gradient boosting | Gradient boosting | Gradient boosting | Gradient boosting |
| Prophet vs Gradient boosting | 0.00 / 0.00 / 1.00 | Gradient boosting | Gradient boosting | Gradient boosting | Gradient boosting |
| TFT vs ETS | 1.00 / 0.00 / 0.00 | TFT | TFT | TFT | ETS |
| TFT vs Prophet | 1.00 / 0.00 / 0.00 | TFT | TFT | TFT | TFT |
| TFT vs Gradient boosting | 0.61 / 0.29 / 0.10 | TFT* | Gradient boosting | TFT* | Gradient boosting |
| Prophet tuned vs Prophet | 0.61 / 0.03 / 0.36 | Prophet tuned | Prophet tuned | Prophet tuned | Prophet tuned* |
| Gradient boosting tuned vs Gradient boosting | 1.00 / 0.00 / 0.00 | Gradient boosting tuned | same* | Gradient boosting tuned | same |

### Winner per series

Lowest 13-window WAPE per series among ETS, Prophet, gradient boosting, the TFT and the weekday mean. 1782 series scored, 64 had no sales in the year. A finding, not used to pick models.

| Model | Series won | Share of sales |
|---|---|---|
| ETS | 257 | 1.4% |
| Prophet | 360 | 28.9% |
| Gradient boosting | 436 | 6.8% |
| TFT | 623 | 60.1% |
| Weekday mean | 42 | 2.8% |

## 6. Tuning

Settings were chosen on the same 13 cv windows, so the cv gain is optimistic. The test window was not used, so the test gain is the honest one.

| Model | Winning settings | WAPE cv default → tuned | cv gain (optimistic) | WAPE test default → tuned | test gain (honest) |
|---|---|---|---|---|---|
| Prophet tuned | changepoint_prior_scale 0.5, seasonality_prior_scale 0.1, holidays_prior_scale 10 | 52.8% ± 76.1% → 44.0% ± 43.6% | +8.8% | 13.8% → 14.4% | -0.6% |
| Gradient boosting tuned | learning_rate 0.1, max_iter 600, max_leaf_nodes 127, min_samples_leaf 50 | 15.7% ± 4.6% → 14.9% ± 4.2% | +0.8% | 14.3% → 12.2% | +2.1% |

- Prophet tuned vs default on WAPE: chances tuned better / same / default better = 0.61 / 0.03 / 0.36.
- Gradient boosting tuned vs default on WAPE: chances tuned better / same / default better = 1.00 / 0.00 / 0.00.

Tuned rows over the same windows (WAPE cv ± SD [test]):

| Model | WAPE | Bias |
|---|---|---|
| Prophet tuned | 44.0% ± 43.6% [14.4%] | +19.9% ± 49.9% [-2.5%] |
| Gradient boosting tuned | 14.9% ± 4.2% [12.2%] | -1.9% ± 4.0% [-2.7%] |

## 7. Limits

- **Prophet has extreme windows.** 2016-07-20 (WAPE 3.01) and 2016-09-14 (WAPE 0.72): each is more than 2× the median window. The family with the largest error contribution is PRODUCE in each of them. Mean WAPE over the 13 windows is 52.8%; without these windows it is 28.5%; the median is 26.9%. The mean and the SD of Prophet are driven by these windows, so read its median next to the mean.
- **Prophet tuned has extreme windows.** 2016-08-17 (WAPE 1.34) and 2017-05-24 (WAPE 1.47): each is more than 2× the median window. The family with the largest error contribution is PRODUCE in each of them. Mean WAPE over the 13 windows is 44.0%; without these windows it is 26.5%; the median is 26.1%. The mean and the SD of Prophet tuned are driven by these windows, so read its median next to the mean.
- **Tuning's cv gain is optimistic.** The same windows chose the settings. Prophet: cv gain +8.8%, test gain -0.6% (the gain does not carry to the test). Gradient boosting: cv gain +0.8%, test gain +2.1%.
- **Cost rows are partly unreliable.** The stock level is approximated from P10/P50/P90 and is off target (by more than 10 points) for: TFT: Cheap leftovers, Middle, Costly leftovers; ETS: Middle, Costly leftovers; Gradient boosting: Middle, Costly leftovers; Gradient boosting tuned: Middle, Costly leftovers. Those rows are flagged OFF TARGET in section 4 and should not be quoted as exact euros. Prices are assumptions in any case.
- **One test window is one sample.** It was already studied with default settings. Verdicts come from cross-validation; the test is a check.
- **Windows are not independent.** A bad month carries into the next, so the resampling is somewhat too sure of itself. Look at the per-window chart for streaks.
- **Zone of 2% is a judgement,** fixed before the numbers were computed; stars in section 5 show where it matters.
- **Young stores** (fewer than 56 days of sales before the cutoff) are left out alike for every model, so the series count is 1,749 in 12 windows and 1,782 in the last two.
