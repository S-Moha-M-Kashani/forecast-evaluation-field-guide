# Which forecast wins?

Plain words first. A *period* (also called a window) is one 28-day stretch of the backtest. We have 13 of them (the cross-validation periods, or cv) plus one test period kept apart. *WAPE* is the total miss divided by the total sales, so 0.15 means the forecast was off by 15% of sales. Lower is better.

## 1. The rule (a post-hoc rule)

- Unit of analysis: the period (a 28-day window). Score = WAPE of the period. 13 cv periods; the scores of two models are paired (same days, same series).
- Candidate = the model with the lowest mean rank over the cv periods (rank 1 = lowest WAPE in a period).
- THE WINNER only if, against every other model, all three hold on the cv periods: (1) bootstrap chance 'candidate clearly better' (2% zone) >= 0.95; (2) Holm-adjusted exact Wilcoxon p < 0.05 (family: the candidate against each other model); (3) the moving-block bootstrap (blocks of 3 periods) does not flip the verdict: its largest chance is still 'candidate clearly better'.
- Otherwise: 'no single winner', with the group of models that cannot be separated from the candidate. If several models share the lowest mean rank there is no single candidate and the verdict is 'no single winner' ('Tied on mean rank: ...').
- The test period never enters the rule; it is reported afterwards as a confirmation.
- The rule is run on (i) all 8 forecasts and (ii) the 6 default-setting forecasts (the tuned ones were tuned on the same cv periods).
- Honest status: this is a post-hoc rule. It was written after a first table of yearly scores had been seen (evaluation13). Only the 2% zone, the 2,000 draws and the seed were fixed before.

Fixed numbers: zone of 2.0%, 2,000 bootstrap draws, seed 0. Inputs: 687,456 forecast rows after dropping young stores (637,560 in the 13 cv periods, 49,896 in the test period).

## 2. The scores of the 13 periods

Mean +- SD is the average and the typical swing between periods. The median is the middle period, so two extreme periods cannot move it. Mean rank: in each period the 8 models are ranked (1 = best); this is the average of those ranks. Test is the one period never used for any choice.

| Model | Mean +- SD | Median | Min | Max | Mean rank | Test |
|---|---|---|---|---|---|---|
| Last week | 0.2349 +- 0.1215 | 0.1808 | 0.1477 | 0.5811 | 6.23 | 0.1724 |
| Weekday mean | 0.1877 +- 0.0758 | 0.1614 | 0.1416 | 0.3581 | 4.23 | 0.1651 |
| ETS | 0.2115 +- 0.1092 | 0.1627 | 0.1447 | 0.5155 | 5.15 | 0.1618 |
| Prophet | 0.5282 +- 0.7609 | 0.2695 | 0.1662 | 3.0138 | 7.15 | 0.1379 |
| Gradient boosting | 0.1574 +- 0.0460 | 0.1444 | 0.1117 | 0.2915 | 2.38 | 0.1430 |
| TFT | 0.1516 +- 0.0419 | 0.1420 | 0.1176 | 0.2796 | 2.54 | 0.1355 |
| Prophet tuned | 0.4398 +- 0.4364 | 0.2606 | 0.1708 | 1.4667 | 6.92 | 0.1441 |
| Gradient boosting tuned | 0.1493 +- 0.0423 | 0.1387 | 0.1039 | 0.2770 | 1.38 | 0.1221 |

The two tuned models were tuned on these same 13 periods, so their cv scores are a little optimistic. The test column is the honest one.

## 3a. The verdict, (i) all 8 forecasts

**No single winner. Cannot be separated from Gradient boosting tuned: TFT.** Candidate (lowest mean rank): Gradient boosting tuned, mean rank 1.38.

Columns: wins = periods (of 13) where the candidate scored lower. Median gap = candidate minus rival in WAPE points (negative = candidate better). Wilcoxon p = a rank test on the 13 paired gaps (exact, two-sided), then Holm-adjusted: Holm raises each p-value to pay for running several comparisons at once. DM p = Diebold-Mariano test, a forecast-comparison test that allows neighbouring periods to be related (Holm-adjusted too). Bootstrap by series = resample periods, then series, 2,000 times and count how often the candidate is clearly better (by more than 2% of the better score), practically the same, or clearly worse. Bootstrap by family = the same, but whole product families move together (all stores of a family are picked or dropped as one), which respects that the stores of a family are not independent. Block = resampling 3 neighbouring periods at a time, to respect dependence between periods.

| Rival | Wins | Median gap | Wilcoxon p (Holm) | DM p (Holm) | Bootstrap by series: better / same / worse | Bootstrap by family: better / same / worse | Block: better / same / worse | Passes? |
|---|---|---|---|---|---|---|---|---|
| Last week | 13 of 13 | -5.4 | 0.0017 | 0.0471 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Weekday mean | 13 of 13 | -2.3 | 0.0017 | 0.0661 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| ETS | 13 of 13 | -2.7 | 0.0017 | 0.110 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Prophet | 13 of 13 | -10.6 | 0.0017 | 0.218 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Gradient boosting | 12 of 13 | -0.8 | 0.0024 | 0.0091 | 100.0% / 0.0% / 0.0% | 99.8% / 0.2% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| TFT | 9 of 13 | -0.8 | 0.273 | 0.726 | 48.3% / 32.9% / 18.9% | 49.8% / 30.9% / 19.4% | 48.8% / 33.9% / 17.3% | NO |
| Prophet tuned | 13 of 13 | -9.6 | 0.0017 | 0.0905 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |

Test period, afterwards (it was not part of the rule): the candidate ranks 1 of 8 with WAPE 0.1221. Test WAPE of every model, best first: Gradient boosting tuned 0.1221, TFT 0.1355, Prophet 0.1379, Gradient boosting 0.1430, Prophet tuned 0.1441, ETS 0.1618, Weekday mean 0.1651, Last week 0.1724.

Would the by-family bootstrap change this verdict? No.

## 3b. The verdict, (ii) the 6 default-setting forecasts

**No single winner. Cannot be separated from Gradient boosting: TFT.** Candidate (lowest mean rank): Gradient boosting, mean rank 1.46.

| Rival | Wins | Median gap | Wilcoxon p (Holm) | DM p (Holm) | Bootstrap by series: better / same / worse | Bootstrap by family: better / same / worse | Block: better / same / worse | Passes? |
|---|---|---|---|---|---|---|---|---|
| Last week | 13 of 13 | -4.8 | 0.0012 | 0.0489 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Weekday mean | 13 of 13 | -1.8 | 0.0012 | 0.0894 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| ETS | 13 of 13 | -2.6 | 0.0012 | 0.149 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Prophet | 13 of 13 | -10.2 | 0.0012 | 0.234 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| TFT | 7 of 13 | -0.1 | 0.839 | 0.476 | 10.5% / 28.9% / 60.6% | 11.1% / 29.4% / 59.5% | 11.5% / 26.6% / 61.9% | NO |

Test period, afterwards (it was not part of the rule): the candidate ranks 3 of 6 with WAPE 0.1430. Test WAPE of every model, best first: TFT 0.1355, Prophet 0.1379, Gradient boosting 0.1430, ETS 0.1618, Weekday mean 0.1651, Last week 0.1724.

Would the by-family bootstrap change this verdict? No.

## 4. All models at once: Friedman and Nemenyi

The Friedman test asks one question for all models together: are the mean ranks different at all? The Iman-Davenport F is a sharper version of the same test. Kendall's W says how much the periods agree on the order (0 = no agreement, 1 = perfect). The Nemenyi critical difference (CD) is how far apart two mean ranks must be to count as different at 5%.

**All 8 models** (13 periods): Friedman chi-square 74.62, p < 0.0001; Iman-Davenport F(7, 84) = 54.65, p < 0.0001; Kendall's W 0.82. Nemenyi q = 3.031, CD = 2.91. Within one CD of the best mean rank: Weekday mean, Gradient boosting, TFT, Gradient boosting tuned.

Mean ranks: Gradient boosting tuned 1.38, Gradient boosting 2.38, TFT 2.54, Weekday mean 4.23, ETS 5.15, Last week 6.23, Prophet tuned 6.92, Prophet 7.15.

**6 default models** (13 periods): Friedman chi-square 50.76, p < 0.0001; Iman-Davenport F(5, 60) = 42.77, p < 0.0001; Kendall's W 0.78. Nemenyi q = 2.85, CD = 2.09. Within one CD of the best mean rank: Weekday mean, Gradient boosting, TFT.

Mean ranks: Gradient boosting 1.46, TFT 1.85, Weekday mean 3.15, ETS 4.00, Last week 5.00, Prophet 5.54.

![mean ranks](winner-ranks.png)

![paired gaps](winner-gaps.png)

## 5. Robustness cuts

Each cut repeats the whole rule (both runs) on different data. Same rule, same draws, same seed.

**Cut 1: without the Christmas period** (7 Dec 2016 to 3 Jan 2017). 12 periods left. The block bootstrap treats the 12 as a circle, so two periods that were not neighbours now touch.

**Cut 2: families with and without recording gaps.** In the raw data some product families have whole months with almost no recorded sales before mid 2015, and those months sit inside the training history. The split uses raw sales only: sum sales per family and month for 2014-06 to 2017-06; a family is a *gap family* if one month is below 60% of that family's median month.

Gap families at 60% (lowest month as a share of the family's median month):

| Family | Lowest month | Share of median |
|---|---|---|
| BABY CARE | 2014-06 | 0.0% |
| BEAUTY | 2014-06 | 50.3% |
| BEVERAGES | 2014-06 | 43.2% |
| CELEBRATION | 2014-06 | 0.0% |
| HARDWARE | 2015-01 | 49.2% |
| HOME AND KITCHEN I | 2014-06 | 0.0% |
| HOME AND KITCHEN II | 2014-06 | 0.0% |
| HOME APPLIANCES | 2015-07 | 3.4% |
| HOME CARE | 2014-06 | 0.0% |
| LADIESWEAR | 2014-06 | 0.0% |
| MAGAZINES | 2014-06 | 0.0% |
| PET SUPPLIES | 2014-06 | 0.0% |
| PLAYERS AND ELECTRONICS | 2014-06 | 0.0% |
| PRODUCE | 2015-03 | 0.2% |
| SCHOOL AND OFFICE SUPPLIES | 2014-06 | 0.0% |

How the list changes with the threshold: at 40%: 12 families; at 60%: 15 families; at 80%: 26 families. Added when going from 40% to 60%: BEAUTY, BEVERAGES, HARDWARE. Added when going from 60% to 80%: AUTOMOTIVE, BREAD/BAKERY, CLEANING, DAIRY, DELI, GROCERY I, GROCERY II, LAWN AND GARDEN, LINGERIE, LIQUOR,WINE,BEER, PERSONAL CARE.

Not scored for gaps (median month is zero, so no ratio exists): BOOKS. They count as families without a gap.

Share of cv sales: families without a gap 60.1%, gap families 39.9%.

**Cut 3: median instead of mean** is the Median column of the table below.

| Cut | Model | Mean | Median | Mean rank (8) |
|---|---|---|---|---|
| All 13 cv periods | Last week | 0.2349 | 0.1808 | 6.23 |
| All 13 cv periods | Weekday mean | 0.1877 | 0.1614 | 4.23 |
| All 13 cv periods | ETS | 0.2115 | 0.1627 | 5.15 |
| All 13 cv periods | Prophet | 0.5282 | 0.2695 | 7.15 |
| All 13 cv periods | Gradient boosting | 0.1574 | 0.1444 | 2.38 |
| All 13 cv periods | TFT | 0.1516 | 0.1420 | 2.54 |
| All 13 cv periods | Prophet tuned | 0.4398 | 0.2606 | 6.92 |
| All 13 cv periods | Gradient boosting tuned | 0.1493 | 0.1387 | 1.38 |
| Without the Christmas period (12 periods) | Last week | 0.2228 | 0.1794 | 6.25 |
| Without the Christmas period (12 periods) | Weekday mean | 0.1736 | 0.1595 | 4.25 |
| Without the Christmas period (12 periods) | ETS | 0.1986 | 0.1623 | 5.17 |
| Without the Christmas period (12 periods) | Prophet | 0.5403 | 0.2687 | 7.17 |
| Without the Christmas period (12 periods) | Gradient boosting | 0.1463 | 0.1430 | 2.33 |
| Without the Christmas period (12 periods) | TFT | 0.1409 | 0.1396 | 2.58 |
| Without the Christmas period (12 periods) | Prophet tuned | 0.4442 | 0.2483 | 6.83 |
| Without the Christmas period (12 periods) | Gradient boosting tuned | 0.1387 | 0.1375 | 1.42 |
| Families without a recording gap (threshold 60%) | Last week | 0.2466 | 0.1919 | 7.69 |
| Families without a recording gap (threshold 60%) | Weekday mean | 0.1989 | 0.1664 | 6.00 |
| Families without a recording gap (threshold 60%) | ETS | 0.2178 | 0.1703 | 6.46 |
| Families without a recording gap (threshold 60%) | Prophet | 0.1580 | 0.1441 | 3.46 |
| Families without a recording gap (threshold 60%) | Gradient boosting | 0.1571 | 0.1444 | 3.08 |
| Families without a recording gap (threshold 60%) | TFT | 0.1523 | 0.1391 | 2.77 |
| Families without a recording gap (threshold 60%) | Prophet tuned | 0.1663 | 0.1460 | 4.62 |
| Families without a recording gap (threshold 60%) | Gradient boosting tuned | 0.1480 | 0.1400 | 1.92 |
| Families with a recording gap (threshold 60%) | Last week | 0.2170 | 0.1669 | 5.38 |
| Families with a recording gap (threshold 60%) | Weekday mean | 0.1709 | 0.1494 | 4.00 |
| Families with a recording gap (threshold 60%) | ETS | 0.2013 | 0.1511 | 4.54 |
| Families with a recording gap (threshold 60%) | Prophet | 1.0939 | 0.4531 | 7.54 |
| Families with a recording gap (threshold 60%) | Gradient boosting | 0.1576 | 0.1417 | 3.00 |
| Families with a recording gap (threshold 60%) | TFT | 0.1502 | 0.1401 | 2.69 |
| Families with a recording gap (threshold 60%) | Prophet tuned | 0.8481 | 0.4353 | 7.08 |
| Families with a recording gap (threshold 60%) | Gradient boosting tuned | 0.1511 | 0.1356 | 1.77 |

Verdicts by cut:

| Cut | Rule | Verdict |
|---|---|---|
| All 13 cv periods | (i) all 8 forecasts | No single winner. Cannot be separated from Gradient boosting tuned: TFT |
| All 13 cv periods | (ii) 6 default-setting forecasts | No single winner. Cannot be separated from Gradient boosting: TFT |
| Without the Christmas period (12 periods) | (i) all 8 forecasts | No single winner. Cannot be separated from Gradient boosting tuned: TFT |
| Without the Christmas period (12 periods) | (ii) 6 default-setting forecasts | No single winner. Cannot be separated from Gradient boosting: TFT |
| Families without a recording gap (threshold 60%) | (i) all 8 forecasts | No single winner. Cannot be separated from Gradient boosting tuned: Prophet, TFT |
| Families without a recording gap (threshold 60%) | (ii) 6 default-setting forecasts | No single winner. Cannot be separated from Gradient boosting: Prophet, TFT |
| Families with a recording gap (threshold 60%) | (i) all 8 forecasts | No single winner. Cannot be separated from Gradient boosting tuned: TFT |
| Families with a recording gap (threshold 60%) | (ii) 6 default-setting forecasts | No single winner. Tied on mean rank: TFT, Gradient boosting. Also cannot be separated from TFT: Weekday mean, ETS |

A verdict that starts with 'Tied on mean rank' means two or more models have exactly the same mean rank in that cut (an integer-rank coincidence; their WAPE differs). There is then no single candidate, the verdict is 'no single winner', and the tied models are never counted as separated from each other.


Two pairs the discussion keeps returning to, in each cut (A = first model; gaps in WAPE points; wins = periods where A is lower):

| Cut | Pair | Wins of A | Median gap | Wilcoxon p | Bootstrap: A better / same / B better | Block: A better / same / B better |
|---|---|---|---|---|---|---|
| All 13 cv periods | Prophet vs Gradient boosting | 0 of 13 | +10.2 | 0.0002 | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |
| All 13 cv periods | Prophet vs Weekday mean | 1 of 13 | +9.8 | 0.0034 | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |
| Without the Christmas period (12 periods) | Prophet vs Gradient boosting | 0 of 12 | +10.2 | 0.0005 | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |
| Without the Christmas period (12 periods) | Prophet vs Weekday mean | 1 of 12 | +10.0 | 0.0049 | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |
| Families without a recording gap (threshold 60%) | Prophet vs Gradient boosting | 5 of 13 | +1.0 | 0.588 | 25.9% / 35.4% / 38.6% | 23.8% / 37.1% / 39.1% |
| Families without a recording gap (threshold 60%) | Prophet vs Weekday mean | 11 of 13 | -2.4 | 0.0012 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% |
| Families with a recording gap (threshold 60%) | Prophet vs Gradient boosting | 0 of 13 | +24.2 | 0.0002 | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |
| Families with a recording gap (threshold 60%) | Prophet vs Weekday mean | 0 of 13 | +24.5 | 0.0002 | 0.0% / 0.0% / 100.0% | 0.0% / 0.0% / 100.0% |

**Cut 4: other metrics** for the candidate of run (i) against each rival (wins of 13 and the exact Wilcoxon p only). Bias is compared as its size, ignoring the sign. RMSLE is the error on a log scale, which punishes missing small sales more than WAPE does.

Candidate: Gradient boosting tuned.

| Rival | Bias: wins / p | MAE: wins / p | RMSLE: wins / p |
|---|---|---|---|
| Last week | 6 of 13 / 0.455 | 13 of 13 / 0.0002 | 11 of 13 / 0.0327 |
| Weekday mean | 9 of 13 / 0.305 | 13 of 13 / 0.0002 | 10 of 13 / 0.542 |
| ETS | 11 of 13 / 0.0215 | 13 of 13 / 0.0002 | 9 of 13 / 0.839 |
| Prophet | 12 of 13 / 0.0007 | 13 of 13 / 0.0002 | 13 of 13 / 0.0002 |
| Gradient boosting | 4 of 13 / 0.191 | 12 of 13 / 0.0012 | 10 of 13 / 0.168 |
| TFT | 8 of 13 / 0.191 | 9 of 13 / 0.273 | 11 of 13 / 0.0681 |
| Prophet tuned | 12 of 13 / 0.0017 | 13 of 13 / 0.0002 | 13 of 13 / 0.0002 |

## 6. Same test, history from June 2015

The sliding 779-day history pulls months before June 2015 (with whole months of near-zero recorded sales in some families) into every cv period, but not into the test period. So the 13 cv periods were fitted again with a history that starts on 2015-06-01, the start date of the published case study (an expanding history). The test period is unchanged. The tuned gradient boosting keeps the settings tuned under the sliding history. There is no tuned Prophet in this run.

Check that the history rule is the published one: WAPE over all rows of the three published periods against the published numbers.

| Model | Period | Here | Published | Difference |
|---|---|---|---|---|
| prophet | 2017-04-26 | 0.1494 | 0.1494 | -0.0000 |
| gbm | 2017-04-26 | 0.1618 | 0.1621 | -0.0003 |
| prophet | 2017-05-24 | 0.1288 | 0.1288 | -0.0000 |
| gbm | 2017-05-24 | 0.1390 | 0.1394 | -0.0004 |
| prophet | 2017-06-21 | 0.1182 | 0.1182 | -0.0000 |
| gbm | 2017-06-21 | 0.1143 | 0.1144 | -0.0001 |

WAPE per period, history from June 2015:

| Period | Last week | Weekday mean | ETS | Prophet | Gradient boosting | Gradient boosting tuned |
|---|---|---|---|---|---|---|
| 2016-07-20 | 0.1507 | 0.1482 | 0.1669 | 0.1368 | 0.1239 | 0.1170 |
| 2016-08-17 | 0.2145 | 0.1661 | 0.1560 | 0.1510 | 0.1368 | 0.1283 |
| 2016-09-14 | 0.1477 | 0.1476 | 0.1519 | 0.1556 | 0.1310 | 0.1250 |
| 2016-10-12 | 0.1961 | 0.1647 | 0.1673 | 0.1578 | 0.1483 | 0.1388 |
| 2016-11-09 | 0.2428 | 0.1550 | 0.1778 | 0.1604 | 0.1547 | 0.1456 |
| 2016-12-07 | 0.3805 | 0.3570 | 0.3686 | 0.3387 | 0.3035 | 0.2817 |
| 2017-01-04 | 0.5811 | 0.3581 | 0.5157 | 0.1597 | 0.1953 | 0.1776 |
| 2017-02-01 | 0.1808 | 0.1657 | 0.2030 | 0.1722 | 0.1624 | 0.1618 |
| 2017-03-01 | 0.2681 | 0.1499 | 0.1973 | 0.1208 | 0.1362 | 0.1332 |
| 2017-03-29 | 0.1780 | 0.1614 | 0.1836 | 0.1520 | 0.1435 | 0.1392 |
| 2017-04-26 | 0.1717 | 0.1672 | 0.1658 | 0.1378 | 0.1512 | 0.1433 |
| 2017-05-24 | 0.1687 | 0.1575 | 0.1649 | 0.1262 | 0.1372 | 0.1324 |
| 2017-06-21 | 0.1732 | 0.1416 | 0.1460 | 0.1182 | 0.1143 | 0.1038 |

Summary:

| Model | Mean +- SD | Median | Min | Max | Mean rank (6) | Test |
|---|---|---|---|---|---|---|
| Last week | 0.2349 +- 0.1215 | 0.1808 | 0.1477 | 0.5811 | 5.62 | 0.1724 |
| Weekday mean | 0.1877 +- 0.0758 | 0.1614 | 0.1416 | 0.3581 | 3.92 | 0.1651 |
| ETS | 0.2127 +- 0.1074 | 0.1673 | 0.1460 | 0.5157 | 5.08 | 0.1618 |
| Prophet | 0.1606 +- 0.0561 | 0.1520 | 0.1182 | 0.3387 | 2.77 | 0.1379 |
| Gradient boosting | 0.1568 +- 0.0484 | 0.1435 | 0.1143 | 0.3035 | 2.31 | 0.1430 |
| Gradient boosting tuned | 0.1483 +- 0.0442 | 0.1388 | 0.1038 | 0.2817 | 1.31 | 0.1221 |

**(ii) the 5 default forecasts: No single winner. Cannot be separated from Gradient boosting: Prophet.** Mean rank of the candidate Gradient boosting: 1.31. DM-gate verdict: No single winner. Cannot be separated from Gradient boosting: Weekday mean, ETS, Prophet.

| Rival | Wins | Median gap | Wilcoxon p (Holm) | DM p (Holm) | Bootstrap by series: better / same / worse | Bootstrap by family: better / same / worse | Block: better / same / worse | Passes? |
|---|---|---|---|---|---|---|---|---|
| Last week | 13 of 13 | -4.8 | 0.0010 | 0.0375 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Weekday mean | 13 of 13 | -1.8 | 0.0010 | 0.0643 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| ETS | 13 of 13 | -3.2 | 0.0010 | 0.0652 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Prophet | 9 of 13 | -0.8 | 0.588 | 0.418 | 56.0% / 35.8% / 8.2% | 62.4% / 29.8% / 7.8% | 55.9% / 36.7% / 7.3% | NO |

**(i') the 5 defaults plus tuned gradient boosting: THE WINNER: Gradient boosting tuned.** Mean rank of the candidate Gradient boosting tuned: 1.31. DM-gate verdict: THE WINNER: Gradient boosting tuned.

| Rival | Wins | Median gap | Wilcoxon p (Holm) | DM p (Holm) | Bootstrap by series: better / same / worse | Bootstrap by family: better / same / worse | Block: better / same / worse | Passes? |
|---|---|---|---|---|---|---|---|---|
| Last week | 13 of 13 | -5.7 | 0.0012 | 0.0265 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Weekday mean | 13 of 13 | -2.5 | 0.0012 | 0.0319 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| ETS | 13 of 13 | -4.1 | 0.0012 | 0.0415 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |
| Prophet | 9 of 13 | -1.4 | 0.0327 | 0.0415 | 96.2% / 3.8% / 0.1% | 95.3% / 4.1% / 0.5% | 95.3% / 4.6% / 0.1% | yes |
| Gradient boosting | 13 of 13 | -0.8 | 0.0012 | 0.0028 | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | 100.0% / 0.0% / 0.0% | yes |

Two pairs, history from June 2015 (A = first model; gaps in WAPE points):

| Pair | Wins of A | Median gap | Mean of A / B | Wilcoxon p | Bootstrap: A better / same / B better | Block |
|---|---|---|---|---|---|---|
| Prophet vs Gradient boosting | 4 of 13 | +0.8 | 0.1606 / 0.1568 | 0.588 | 8.2% / 35.8% / 56.0% | 7.3% / 36.7% / 55.9% |
| Prophet vs Weekday mean | 10 of 13 | -1.5 | 0.1606 / 0.1877 | 0.0046 | 99.8% / 0.2% / 0.0% | 99.8% / 0.2% / 0.0% |

## 7. The same three periods under both histories

WAPE after the young-store rule, for the three periods of the published study that are inside the cv set. (a) sliding 779-day history, (b) history from 2015-06-01.

| Period | Model | (a) sliding | (b) from 2015-06-01 | Difference (b - a) |
|---|---|---|---|---|
| 2017-04-26 | Weekday mean | 0.1672 | 0.1672 | +0.0000 |
| 2017-04-26 | Prophet | 0.2824 | 0.1378 | -0.1447 |
| 2017-04-26 | Gradient boosting | 0.1541 | 0.1512 | -0.0029 |
| 2017-05-24 | Weekday mean | 0.1575 | 0.1575 | +0.0000 |
| 2017-05-24 | Prophet | 0.3988 | 0.1262 | -0.2726 |
| 2017-05-24 | Gradient boosting | 0.1331 | 0.1372 | +0.0041 |
| 2017-06-21 | Weekday mean | 0.1416 | 0.1416 | +0.0000 |
| 2017-06-21 | Prophet | 0.1662 | 0.1182 | -0.0480 |
| 2017-06-21 | Gradient boosting | 0.1117 | 0.1143 | +0.0026 |

## 8. Bootstrap by family

The ordinary bootstrap picks series (store x family) one by one. But the stores of one family move together (a family with a recording gap has it in every store). So this version picks whole families inside each period. It does not enter the rule. Below: the largest changes in the chance of 'A clearly better' for the pairs of the main table, and whether any verdict changes.

Largest change in a chance (series-level against family-level): 6.4%, for Prophet vs Prophet tuned (all) (A better 35.8% against 41.9%).

Would the family-level bootstrap change a verdict of the rule? Run (i): no. Run (ii): no. Any cut or run in this file: YES: gap:rule_all7.

Pairs with the largest movement:

| Pair | A better: series / family | Same: series / family | B better: series / family |
|---|---|---|---|
| Prophet vs Prophet tuned | 35.8% / 41.9% | 2.8% / 3.0% | 61.5% / 55.1% |
| Prophet vs Gradient boosting | 8.2% / 7.8% | 35.8% / 29.8% | 56.0% / 62.4% |
| Last week vs Prophet tuned | 96.1% / 91.0% | 1.1% / 2.2% | 2.9% / 6.9% |
| Last week vs Prophet | 96.5% / 93.5% | 1.0% / 1.4% | 2.5% / 5.1% |
| TFT vs Gradient boosting tuned | 18.9% / 19.4% | 32.9% / 30.9% | 48.3% / 49.8% |
| ETS vs Prophet tuned | 98.5% / 96.7% | 0.6% / 1.0% | 0.9% / 2.4% |
| Weekday mean vs ETS | 96.7% / 95.3% | 3.2% / 4.4% | 0.1% / 0.3% |
| Gradient boosting vs TFT | 10.5% / 11.1% | 28.9% / 29.4% | 60.6% / 59.5% |

## 9. Verdict if the Diebold-Mariano test replaces the Wilcoxon test

Condition (2) becomes: Holm-adjusted DM p < 0.05. The DM test uses the Harvey-Leybourne-Newbold small-sample correction with h = 1 (the periods do not overlap) and a Newey-West variance with lag 1 (neighbouring periods share training history).

- (i) all 8: No single winner. Cannot be separated from Gradient boosting tuned: Weekday mean, ETS, Prophet, TFT, Prophet tuned. Last week DM p 0.0078, Holm 0.0471; Weekday mean DM p 0.0132, Holm 0.0661; ETS DM p 0.0368, Holm 0.110; Prophet DM p 0.109, Holm 0.218; Gradient boosting DM p 0.0013, Holm 0.0091; TFT DM p 0.726, Holm 0.726; Prophet tuned DM p 0.0226, Holm 0.0905.
- (ii) 6 defaults: No single winner. Cannot be separated from Gradient boosting: Weekday mean, ETS, Prophet, TFT. Last week DM p 0.0098, Holm 0.0489; Weekday mean DM p 0.0223, Holm 0.0894; ETS DM p 0.0498, Holm 0.149; Prophet DM p 0.117, Holm 0.234; TFT DM p 0.476, Holm 0.476.

## 10. Gap families at other thresholds, and PRODUCE alone

For each way of defining gap families, the rule is run on the families WITHOUT such months. Wins are of 13 periods.

| Definition | Families flagged | Sales share without them | Verdict (i) | Verdict (ii) | Prophet vs gradient boosting: means / median gap / wins / chances |
|---|---|---|---|---|---|
| threshold 40% | 12 | 82.3% | No single winner. Cannot be separated from Gradient boosting tuned: Prophet, TFT | No single winner. Cannot be separated from TFT: Prophet, Gradient boosting | 0.1709 / 0.1593; +0.8; 4; 3.9% / 10.8% / 85.4% |
| threshold 60% | 15 | 60.1% | No single winner. Cannot be separated from Gradient boosting tuned: Prophet, TFT | No single winner. Cannot be separated from Gradient boosting: Prophet, TFT | 0.1580 / 0.1571; +1.0; 5; 25.9% / 35.4% / 38.6% |
| threshold 80% | 26 | 8.1% | No single winner. Cannot be separated from Gradient boosting tuned: Prophet, TFT, Prophet tuned | No single winner. Tied on mean rank: Prophet, Gradient boosting. Also cannot be separated from Prophet: ETS, TFT | 0.1922 / 0.1962; +0.1; 5; 47.8% / 48.4% / 3.8% |
| only PRODUCE removed | 1 | 85.0% | No single winner. Cannot be separated from Gradient boosting tuned: TFT | No single winner. Cannot be separated from Gradient boosting: TFT | 0.2131 / 0.1619; +2.3; 2; 0.0% / 0.1% / 99.9% |

Facts per flagged family (60%): the lowest month, and whether the low months are exactly zero in every store.

| Family | Lowest month | Share of median | Units in it | Stores selling in it | Low months (below 60%) | All low months exactly zero? |
|---|---|---|---|---|---|---|
| BABY CARE | 2014-06 | 0.0% | 0 | 0 | 14 | no |
| BEAUTY | 2014-06 | 50.3% | 3,545 | 47 | 3 | no |
| BEVERAGES | 2014-06 | 43.2% | 2,100,878 | 47 | 6 | no |
| CELEBRATION | 2014-06 | 0.0% | 0 | 0 | 7 | yes |
| HARDWARE | 2015-01 | 49.2% | 992 | 47 | 1 | no |
| HOME AND KITCHEN I | 2014-06 | 0.0% | 0 | 0 | 2 | yes |
| HOME AND KITCHEN II | 2014-06 | 0.0% | 0 | 0 | 7 | no |
| HOME APPLIANCES | 2015-07 | 3.4% | 26 | 10 | 10 | no |
| HOME CARE | 2014-06 | 0.0% | 0 | 0 | 6 | yes |
| LADIESWEAR | 2014-06 | 0.0% | 0 | 0 | 7 | yes |
| MAGAZINES | 2014-06 | 0.0% | 0 | 0 | 16 | no |
| PET SUPPLIES | 2014-06 | 0.0% | 0 | 0 | 7 | no |
| PLAYERS AND ELECTRONICS | 2014-06 | 0.0% | 0 | 0 | 7 | yes |
| PRODUCE | 2015-03 | 0.2% | 6,905 | 25 | 7 | no |
| SCHOOL AND OFFICE SUPPLIES | 2014-06 | 0.0% | 0 | 0 | 7 | yes |

## 11. Closed store-days dropped from scoring

A store-day on which the store sold nothing in any of the 33 families is treated as a closure (the data records closed days as zero sales). There are 285 such store-days in the cv periods, 9,405 scored rows (1.5% of cv rows), and 0 in the test period.

Share of each model's total absolute error (cv) that sits on those rows:

| Model | Share of absolute error on closed days |
|---|---|
| Last week | 4.2% |
| Weekday mean | 5.0% |
| ETS | 3.8% |
| Prophet | 3.1% |
| Gradient boosting | 6.9% |
| TFT | 8.6% |
| Prophet tuned | 3.2% |
| Gradient boosting tuned | 7.7% |

13-period WAPE with those rows dropped:

| Model | Mean +- SD | Median | Mean rank (8) | Test |
|---|---|---|---|---|
| Last week | 0.2257 +- 0.1149 | 0.1808 | 6.23 | 0.1724 |
| Weekday mean | 0.1790 +- 0.0630 | 0.1575 | 4.31 | 0.1651 |
| ETS | 0.2040 +- 0.1021 | 0.1625 | 5.23 | 0.1618 |
| Prophet | 0.5130 +- 0.7623 | 0.2695 | 7.15 | 0.1379 |
| Gradient boosting | 0.1471 +- 0.0295 | 0.1383 | 2.46 | 0.1430 |
| TFT | 0.1391 +- 0.0204 | 0.1363 | 2.15 | 0.1355 |
| Prophet tuned | 0.4264 +- 0.4352 | 0.2606 | 6.92 | 0.1441 |
| Gradient boosting tuned | 0.1383 +- 0.0241 | 0.1362 | 1.54 | 0.1221 |

Verdict (i): No single winner. Cannot be separated from Gradient boosting tuned: TFT. Verdict (ii): No single winner. Cannot be separated from Gradient boosting: TFT.

## 12. Where the winner does not win

Candidate of run (i): Gradient boosting tuned. Listed: every comparison (metric, rival) where it is not ahead at Holm p < 0.05 (Holm within each metric, over the 7 rivals) or wins fewer than 10 of 13 periods. Bias is compared as its size. MASE is the error scaled by the error of a one-week-ago naive forecast.

| Metric | Rival | Wins of 13 | Wilcoxon p | Holm p | Mean candidate | Mean rival |
|---|---|---|---|---|---|---|
| Bias | Last week | 6 | 0.455 | 0.764 | 0.0334 | 0.0416 |
| Bias | Weekday mean | 9 | 0.305 | 0.764 | 0.0334 | 0.0387 |
| Bias | ETS | 11 | 0.0215 | 0.107 | 0.0334 | 0.0611 |
| Bias | Gradient boosting | 4 | 0.191 | 0.764 | 0.0334 | 0.0286 |
| Bias | TFT | 8 | 0.191 | 0.764 | 0.0334 | 0.0444 |
| MAE | TFT | 9 | 0.273 | 0.273 | 71.3337 | 72.2679 |
| RMSLE | Last week | 11 | 0.0327 | 0.164 | 0.6213 | 0.7859 |
| RMSLE | Weekday mean | 10 | 0.542 | 1.000 | 0.6213 | 0.6323 |
| RMSLE | ETS | 9 | 0.839 | 1.000 | 0.6213 | 0.6375 |
| RMSLE | Gradient boosting | 10 | 0.168 | 0.503 | 0.6213 | 0.6233 |
| RMSLE | TFT | 11 | 0.0681 | 0.272 | 0.6213 | 0.6729 |

Of 28 comparisons, 11 are not clearly ahead.

## 13. Why these tests and not others

The periods are the unit. Both models in a pair are scored on the same periods, the same days and the same series, so the data are paired. Tests that treat the two score lists as unrelated groups (a two-sample t-test, Mann-Whitney, Kolmogorov-Smirnov) throw that pairing away and lose power, so they are not used. Prophet has two extreme periods that drag its mean far above its median, so a test that works on ranks (sign test, Wilcoxon) is safer than the paired t-test; the t-test is only computed as a labelled reference, and the Shapiro-Wilk p of the gaps shows when the bell-curve assumption fails. Neighbouring periods share history, so they are not fully independent: the Diebold-Mariano test with a Newey-West variance and the block bootstrap check that this does not change the answer. With 8 models, many pairs could look good by luck, so the all-models Friedman test comes first and Holm corrects the p-values. Finally, a tiny gap can be statistically real and still useless in a shop, so the bootstrap uses a 2% zone of practical sameness.

## 14. Limits

- 13 periods is few. Exact tests have a floor: with 13 periods the smallest possible two-sided Wilcoxon p is 2/8192, about 0.0002, before Holm.
- The periods overlap in their training history and cover one year, one country and one chain.
- The two tuned models were tuned on the same 13 periods. Their cv advantage over their default versions is optimistic. That is why the rule is also run on the 6 default models, and why the test period is reported. In the history-from-June-2015 run the tuned gradient boosting keeps settings tuned under the sliding history.
- The rule is post-hoc: it was written after the first table of yearly scores (evaluation13) had been seen. The 2% zone, the 2,000 draws and the seed were fixed earlier.
- The test period is a single period, so it can confirm or contradict but cannot decide.

## Checks that ran

- 13 cv periods, none of them the test period
- zone 2%, 2000 draws, seed 0 (imported from evaluate13)
- Nemenyi q table agrees with scipy for k=2..8
- 13x8 WAPE table equals evaluation13.json (cv periods and test) within 0.0005
- bootstrap chances equal the 15 saved WAPE pairs of evaluation13.json (tolerance 1e-9, same draws; interval ends within 1e-5 because the saved ones are rounded)
- ranks sum to k(k+1)/2 in every period; chances sum to 1; A-vs-B mirrors B-vs-A for all pairs (on every cut, for all three bootstraps)
- Christmas cut keeps 12 periods
- sales shares of the two family groups sum to 1
- gap family lists are nested: 40% subset of 60% subset of 80%
- gap split threshold 40%: sales shares sum to 1
- gap split threshold 60%: sales shares sum to 1
- gap split threshold 80%: sales shares sum to 1
- gap split only PRODUCE removed: sales shares sum to 1
- every kept store-day has all 33 families
- closed rows = 33 x closed store-days
- history-2015 file: 14 cutoffs, same row count
- history-2015 file has the same keys in the same row order as backtest13.csv.gz
- history-2015 file: test period and baselines equal the sliding-history file
- history-2015 validation: 6 numbers equal the published per-period WAPE of prophet.json / gbm.json
- MASE per period of evaluation13.json agrees with metrics.json within 0.0005
- winner.json, winner.md and both charts are written from one dictionary; every number in winner.md is read back from winner.json
