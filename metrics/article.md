# A good fit is not enough: the best forecast depends on your business goal

*A clear guide to evaluation metrics, using one real retail study*

Three people forecast the same product for five weeks. Here is how far off each one was, in units. Plus means too high, minus means too low.

| Forecast | Week 1 | Week 2 | Week 3 | Week 4 | Week 5 |
|---|---:|---:|---:|---:|---:|
| A | 0 | 0 | 0 | 0 | +30 |
| B | +8 | +8 | +8 | +8 | +8 |
| C | +10 | −10 | +10 | −10 | 0 |

Which one would you choose? Decide before you read on.

- If every unit of error costs the same, choose **A**. It misses 30 units in total; B and C miss 40.
- If one big miss stops a customer's production line, choose **B**. It is never off by more than 8.
- If the goods keep for years and only steady over-ordering hurts, choose **C**. Its misses cancel out.

All three answers are right, because each one answers a different question. A metric is a question written as a formula.

I use this example in my data science course. Below, the same idea is applied to real data: daily grocery sales in 54 stores in Ecuador, split into 33 product families. That makes 1,782 series, each forecast 28 days ahead. I compare two models, **Prophet** (one model per series) and **gradient boosting** (one model shared by all series), with a simple rule a store manager could use: take the average of the last four Mondays as the forecast for the coming Mondays.

The chart shows the result in one picture: the winner changes with the metric. The rest of the article explains why. Later, a third model joins them: one trained to answer yes or no.

![Which model wins on each metric](metrics-winners.png)

Every score in this article comes from days the model had not seen when it was trained. The next section explains how.

In a hurry? Jump to [the metrics at a glance](#the-metrics-at-a-glance), one reference table for each type of prediction.

## First: how to compare models fairly

A model can look good on one lucky month. So test it on several. This is called **cross-validation**.

With sales over time, you cannot shuffle the days, or the model would learn from the future. Instead:

1. Train on the past only.
2. Forecast the next 28 days and measure the error.
3. Move forward 28 days and repeat.

I did this for three periods, from 26 April to 18 July 2017. Those scores decide **which model is better**. After that comes one more period, 19 July to 15 August: the **final test**. It checks whether the result still holds.

| WAPE (units missed per 100 sold, explained below) | Weekday average | Prophet | Gradient boosting |
|---|---:|---:|---:|
| Period from 26 April | 16.7% | **13.8%** | 15.1% |
| Period from 24 May | 15.8% | **12.6%** | 13.7% |
| Period from 21 June | 14.2% | 11.8% | **11.4%** |
| Cross-validation, all three | 15.5% | **12.7%** | 13.4% |
| Final test, from 19 July | 16.5% | **13.8%** | 14.3% |

Prophet wins overall, but not every time. If I had looked only at the June period, I would have picked the other model. Each model's score moves by one to two points from period to period, so compare the gap in each period: Prophet is ahead in two of the three.

One store opened on 20 April 2017, just before the first period. No model can learn a store from a few days, so a store only counts once it has sold for 56 days before a period starts. That rule is the same for every model.

**How to read the other tables:** the first number is the cross-validation score, and the number in brackets is the final test. Bold marks the best score in cross-validation.

## 1. How many units are we off?

**MAE (mean absolute error).** Ignore the plus and minus signs, then take the average miss. For A that is 30 ÷ 5 = 6 units.

**RMSE (root mean squared error).** Square each miss, take the average, then the square root. Squaring makes big misses count extra: 30 becomes 900, while 8 becomes only 64. So A scores 13.4 and B scores 8.

| | Weekday average | Prophet | Gradient boosting |
|---|---:|---:|---:|
| MAE (units) | 75.3 (77.5) | **61.7** (64.8) | 65.1 (67.2) |
| RMSE (units) | 301.7 (278.6) | **240.3** (232.4) | 273.1 (237.8) |

RMSE is more than three times as large as MAE. That gap tells you something: a few very large misses, mostly on big sellers, sit among many small ones.

- **Use MAE** when each unit of error costs about the same. **Use RMSE** when one large miss is much worse than several small ones.
- **Watch out:** both are in units, so you cannot compare a product selling 5 a day with one selling 5,000.

## 2. Do we lean too high or too low?

**Bias.** Keep the plus and minus signs, add up the misses, and divide by total sales. Positive means you forecast too much. Negative means too little.

| | Weekday average | Prophet | Gradient boosting |
|---|---:|---:|---:|
| Bias | +0.8% (+1.6%) | **−0.1%** (−0.9%) | −1.9% (−0.6%) |

In cross-validation, Prophet leans least. Gradient boosting has the smallest bias in the final test and the largest in cross-validation, so one month is not enough to judge a lean.

- **Use it** to spot a steady lean, which fills a warehouse or empties a shelf.
- **Watch out:** a bias of zero does not mean an accurate forecast. C has zero bias and still misses by 10 in four weeks out of five. Always read bias next to an error metric.

## 3. How big is the miss, in percent?

There are several ways to turn a miss into a percentage, and they disagree.

**WAPE (weighted absolute percentage error).** All missed units divided by all sold units. "We are off by 14 units for every 100 we sell." Big sellers dominate.

**MAPE (mean absolute percentage error).** Work out the percentage miss for each row, then average them. Every row counts the same, however small. Sell 1 and forecast 3, and that row is 200% wrong.

**RMSLE (root mean squared logarithmic error).** Like RMSE, but on a logarithmic scale, so it compares proportions instead of units. Small sellers matter much more than in RMSE. It also handles days with zero sales, which MAPE cannot. RMSLE is the official metric of the Kaggle competition this data comes from. My scores use a different test period, so they are not leaderboard scores.

| | Weekday average | Prophet | Gradient boosting |
|---|---:|---:|---:|
| WAPE | 15.5% (16.5%) | **12.7%** (13.8%) | 13.4% (14.3%) |
| MAPE (days with sales) | 45.1% (40.4%) | 37.1% (37.0%) | **36.2%** (35.4%) |
| RMSLE | 0.485 (0.510) | 0.443 (0.467) | **0.421** (0.416) |

Here the winner changes. Prophet is better where most of the units are. Gradient boosting is better on the many small series.

Notice also that the same Prophet forecast is "13% wrong" or "37% wrong". When someone quotes a percentage error, ask which one.

- **Use WAPE** when total volume matters. **Use RMSLE** when small products should count too. **Use MAPE** only when no series is close to zero.

## 4. Is the score actually good?

**R² (R squared).** How much better is the model than always predicting the overall average? 1 is perfect, 0 is no better than the average, and below 0 is worse.

Prophet scores 0.969 in cross-validation and gradient boosting 0.960. That sounds excellent, until you check a forecast that does almost nothing: give each series one flat number, its average over the previous 28 days. No weekdays, no promotions, no model. It scores **0.902**.

R² is high because stores and products differ hugely in size, and knowing the size already explains most of the variation.

- **Use it** as a quick check within one problem.
- **Watch out:** a high score means little until you compare it with a simple baseline. This holds for every metric in this article.

## 5. Can we trust the range?

A good forecast also says how sure it is: "between 80 and 120 units". Both models come with a range that should contain the real value 80% of the time.

**Coverage.** Count how often it really does. I leave out days with zero sales here, because a range that starts at zero catches them too easily.

**Pinball loss.** Scores one edge of the range. For the upper edge (P90, the level sales should stay below 90% of the time), each unit of sales above the edge costs nine times as much as each unit of empty space below it. That rewards an edge that is high enough, but not needlessly high.

These scores are from the final test only. Gradient boosting's ranges are built from its own cross-validation errors, so scoring them on those same days would not be fair.

| | Prophet | Gradient boosting |
|---|---:|---:|
| Coverage on days with sales (target 80%) | 75.0% | **80.2%** |
| Pinball loss at P90 (lower is better) | **20.6** | 23.1 |

They disagree again. Gradient boosting's ranges keep their 80% promise better. But pinball loss is measured in units, so big sellers dominate it. For those, Prophet's ranges are narrower and its forecasts are closer, and that earns the better score.

- **Use coverage** to check whether a range is honest. **Use pinball loss** to compare ranges.
- **Watch out:** coverage alone is easy to cheat. "Between zero and a million" is almost always right and never useful.

## 6. Can a sales forecast answer yes or no?

Both models predict a number. In data science that is called **regression**. But some decisions need a yes or a no: *should we send extra staff and stock?* Predicting yes or no is called **classification**.

You can turn the first into the second by drawing a line:

1. Take the usual sales for that weekday: 100 units.
2. Draw a line 20% higher: 120 units. Anything on or above it is a **surge**.
3. The model forecasts 130. That is above the line, so the answer is "yes, expect a surge".
4. The store really sells 125. Also above the line, so the alarm was right.

Every case now ends in one of four ways:

- **True positive (TP):** alarm, and the surge came.
- **False positive (FP):** alarm, but no surge. A false alarm.
- **False negative (FN):** no alarm, but the surge came. A missed surge.
- **True negative (TN):** no alarm, no surge.

**What you gain.** The answer leads straight to an action. Errors that do not change the decision stop counting: 130 instead of 125 is fine. And you can put a price on each of the four outcomes.

**What you lose.** Size. A forecast of 121 and one of 300 both become "yes". So keep the sales forecast for deciding *how much* to order, and use the yes/no answer for deciding *whether to act*.

In this study, "usual" is the average for that weekday in the four weeks before the forecast starts. I only looked at series selling at least 10 units a day. About one case in five was a surge: 19,822 of 96,376 in cross-validation, and 6,552 of 31,948 in the final test.

![Alarms and surges, per 100](metrics-alarms.png)

These are the metrics for yes/no answers:

- **Accuracy.** The share of all answers that are right.
- **Precision.** Of all alarms, how many were real surges? TP ÷ (TP + FP).
- **Recall.** Of all real surges, how many did we catch? TP ÷ (TP + FN).
- **F1.** One number that combines precision and recall. It is high only when both are.
- **AUC.** Pick one surge and one normal case at random. How often does the model rank the surge higher? 0.5 is guessing.

| | Always say "no surge" | Prophet | Gradient boosting |
|---|---:|---:|---:|
| Accuracy | 79.4% (79.5%) | 79.4% (79.4%) | **80.7%** (80.3%) |
| Precision | – | 49.9% (49.7%) | **56.1%** (54.1%) |
| Recall | 0% (0%) | **39.3%** (36.0%) | 27.5% (27.2%) |
| F1 | – | **0.440** (0.417) | 0.369 (0.362) |
| AUC | 0.5 (0.5) | **0.708** (0.686) | 0.691 (0.671) |

Look at accuracy first. Someone who always says "no surge" scores 79.4%, the same as Prophet, without catching a single surge. In the final test they even narrowly beat it. When the event you care about is uncommon, accuracy mostly rewards you for ignoring it.

Precision and recall tell you more. Gradient boosting raises fewer alarms, and more of them are right. Prophet raises more alarms and catches more surges.

- **Use precision** when a false alarm is expensive. **Use recall** when a missed event is expensive.
- **Watch out:** never quote one without the other. You can reach 100% recall by raising the alarm every time.

These metrics are an extra view of a sales forecast. They do not replace WAPE, bias or RMSLE.

## 7. Or train a model for the yes/no question

Drawing a line through a sales forecast is the quick way. The direct way is a **classifier**: a model that learns from past cases marked "surge" or "no surge". It does not answer yes or no straight away. It gives a probability, such as "35% chance of a surge", and you choose the cut-off.

The recipe is the same for almost any yes/no problem:

| Step | In general | In this study |
|---|---|---|
| 1. Ask a question someone will act on | Will this customer leave? Will this machine fail? | Will this product group surge in this store on this day? |
| 2. Mark past cases yes or no | Use one clear rule | Yes = at least 20% above usual sales |
| 3. Collect the inputs | Only what you know at decision time | Past sales, weekday, payday, holidays, promotion plan |
| 4. Train a model that gives a probability | Start simple (logistic regression), then try trees | Gradient boosting classifier, about 700,000 past cases |
| 5. Test on cases it has not seen | For data over time: train on the past, test on later days | The same three cross-validation periods and the same final test, each time trained only on earlier days |
| 6. Check the probabilities | Of the cases given 25%, about 25% should happen | Given 25% on average: 25% happened |
| 7. Choose the cut-off from the costs | Act when the expected gain is above the expected cost | With the example prices in the next section: raise the alarm from 33% |

The classifier ranks surges better than both sales forecasts: its AUC in cross-validation is **0.766**, against 0.708 for Prophet and 0.691 for gradient boosting. It also wins in each of the three periods and in the final test (0.767, against 0.686 and 0.671).

- **Use a sales forecast plus a line** when you need the quantity anyway, or when the line changes often. You can move it without training again.
- **Use a classifier** when the yes/no decision matters most and you have many past examples.
- **Watch out:** 50% is only a default cut-off. At 50% this classifier is more accurate (81.0%) than both sales forecasts, but it catches only 18% of the surges.

## 8. Is the alarm worth money?

Give each outcome a price. Then one formula compares every model and every cut-off:

**Net gain = true positives × gain − false positives × cost**

The data has no prices, so here are invented ones. Acting on a real surge earns **€20**: the extra profit, after paying for the action. Acting on a false alarm costs **€10**: wasted work and leftovers.

For Prophet, with the line at 20% above usual, the three cross-validation periods give 7,782 × €20 − 7,803 × €10 = €77,610. That is **€25,870 per 28 days**, compared with never acting.

What about missed surges? Here they count as zero, because doing nothing is the starting point. If you prefer to give them a cost, do not also count that avoided loss as a gain. That would count the same money twice.

**When is an alarm worth it?** When the chance of a surge is higher than

**cost ÷ (cost + gain)**

With €10 and €20 that is 10 ÷ 30 = **33%**. So the classifier should raise the alarm from 33%, not from 50%. Per 28 days, with the final test in brackets:

- Cut-off 50%: €16,777 (€17,880)
- Cut-off 33%: **€27,353** (€29,590)

At 33%, about half of the alarms are false, and it still earns over 60% more. The more accurate cut-off was not the more profitable one.

**Finding the best cut-off.** Try every cut-off on the cross-validation periods, work out the net gain each time, and draw the curve. The peak is the best cut-off for that price. Then use that cut-off on the final test, to see what it earns on days that did not help to choose it.

![Net gain at every cut-off, with the best one marked](metrics-threshold.png)

Read each curve from left to right. On the left, the alarm rings too often and false alarms eat the gain. On the right, it hardly rings and you miss the surges worth acting on. The peak is in between, and it moves right when false alarms get more expensive.

For the classifier, the simple formula lands close to the peak each time:

- **False alarm €5:** the formula says 20%, the peak is at 19%.
- **False alarm €10:** the formula says 33%, the peak is at 34%.
- **False alarm €20:** the formula says 50%, the peak is at 47%.

The formula works because this classifier's probabilities are close to reality (step 6 of the recipe). A forecast such as "20% above usual" is not a probability, so for the sales models you have to search for the line.

Now compare the three models, each with its best cut-off:

![Net gain for three prices of a false alarm](metrics-net.png)

The classifier earns the most at all three prices, in cross-validation and in the final test. But the lead is not always large, and it does not hold in every single period. At €10, Prophet's alarms earned more in the periods from 26 April and 24 May; at €20, in the period from 24 May. Period by period, the classifier won only one of the three at €10.

When false alarms are cheap, raise many alarms. When they are expensive, raise only the safest ones. The same models, with a different cut-off.

- **Use net gain** to choose the cut-off and to decide whether an alarm is worth having at all.
- **Watch out:** never choose the cut-off on the final test. Use the formula or earlier data, then check it on new days. And net gain is only as good as your prices. Try a low, a middle and a high guess before you trust the answer.

## 9. What does a wrong quantity cost?

The same thinking works for the sales forecast itself, when you need the quantity and not a yes or no. For fresh food, a forecast that is too high means leftovers, and one that is too low means empty shelves. Suppose a store orders exactly what the model forecasts:

| Fresh families, per 100 units sold | Prophet | Gradient boosting |
|---|---:|---:|
| Too many | **4.9** (5.5) | 5.1 (7.9) |
| Too few | **5.5** (5.0) | 6.3 (4.1) |

Now put a price on each side. In cross-validation, Prophet is better on both, so it is cheaper whatever the prices are. In the final test the answer depends on the prices: gradient boosting becomes cheaper once a missing unit costs more than about **2.9 times** as much as a leftover one.

![The cost comparison in cross-validation and in the final test](metrics-cost.png)

The final month alone would have told a neat story: "the cheaper model depends on your costs". The earlier months do not back it up. That is why you compare models on several periods.

In practice you would go one step further: choose the order level from the costs, instead of ordering the middle forecast. But you need to know the costs first.

## The metrics at a glance

F is the forecast, A is the actual value. "Mean" is the average over all rows, and Σ means "add them all up".

### When you predict a number

| Metric | What it tells you | Formula | Use in retail | Use elsewhere | Advantage | Weakness |
|---|---|---|---|---|---|---|
| **MAE** | Average miss, in units | mean of \|F − A\| | Typical miss for one product, in pieces or kilos | Delivery times, house prices | Easy to explain; one extreme miss does not take over | Cannot compare small and large products |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a failed promotion | Energy load, engineering tolerances | Exposes large misses; same unit as the data | A few rows can decide the score |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-ordering or under-ordering | Budgets, project durations | Shows the direction of the miss | Misses cancel out, so zero does not mean accurate |
| **WAPE** | Missed units per 100 units sold | Σ\|F − A\| ÷ ΣA | Headline score for a store, category or chain | Any total volume: calls, parcels, energy | Copes with zero days; big sellers count most | Hides poor forecasts for small products |
| **MAPE** | Average percentage miss per row | mean of (\|F − A\| ÷ A) | Steady, fast-selling products | Revenue or demand far above zero | Everyone understands a percentage | Impossible at zero, explodes near it; favours low forecasts |
| **RMSLE** | Proportional miss, on a log scale | √(mean of (log(1 + F) − log(1 + A))²) | Ranges that mix slow and fast sellers | Prices, web traffic, other values of very different size | Small and large products both count; zeros are fine | Hard to turn into money; for the same miss in units, too low costs more than too high |
| **R²** | Improvement over always predicting the average | 1 − Σ(F − A)² ÷ Σ(A − mean A)² | Quick check only; differences in store size inflate it | Comparing regression models on the same data | No unit; 1 is perfect | Looks high easily; says nothing about cost |

### When you predict a range

| Metric | What it tells you | Formula | Use in retail | Use elsewhere | Advantage | Weakness |
|---|---|---|---|---|---|---|
| **Coverage** | How often the real value falls inside the range | rows inside the range ÷ all rows | Check a range before using it for safety stock | Weather, finance, medical estimates | Simple test of whether "80%" means 80% | A very wide range passes easily |
| **Pinball loss** | How good one edge (quantile q) of the range is | mean of q·(A − F) if too low, (1 − q)·(F − A) if too high | Order levels where a shortage and a leftover cost different amounts | Energy supply, staffing, financial risk | Weighs the two kinds of mistake differently | Harder to explain; big sellers dominate |

### When you predict yes or no

TP = correct alarm, FP = false alarm, FN = missed event, TN = correctly no alarm.

| Metric | What it tells you | Formula | Use in retail | Use elsewhere | Advantage | Weakness |
|---|---|---|---|---|---|---|
| **Accuracy** | Share of all answers that are right | (TP + TN) ÷ all | Only when both answers are about equally common | Sorting balanced groups, such as images | Easiest to understand | Misleading when the event is rare |
| **Precision** | Share of alarms that are real | TP ÷ (TP + FP) | When acting on an alarm is expensive: extra staff, extra stock | Spam filters | Shows whether alarms can be trusted | Ignores missed events |
| **Recall** | Share of real events you catch | TP ÷ (TP + FN) | When missing the event is expensive: empty shelves during a surge | Disease screening, fraud | Shows how much you miss | Ignores false alarms |
| **F1** | Balance of precision and recall | 2 · precision · recall ÷ (precision + recall) | One score to compare surge alarms | Text search, rare-event detection | High only when both are high | Treats both as equally important, which is rarely true in money |
| **Net gain** | Money earned compared with never acting | TP × gain − FP × cost | Decide whether a surge alarm is worth acting on | Marketing campaigns, fraud checks, machine repairs | Speaks in money; helps choose the cut-off | Only as good as your prices |
| **AUC** | How often a real event is ranked above a non-event | area under the ROC curve | Rank products or days by risk before choosing a cut-off | Credit risk, customers about to leave | Compares models without a cut-off | Does not choose the cut-off; can look good when events are rare |

No row in these tables is "the best metric". A good set is often small: one for size, one for direction, and one for cost. For a store that could be WAPE, bias and pinball loss.

## The order that works

1. Write down the decision.
2. Write down what each kind of mistake costs.
3. Pick the metric that weighs mistakes the same way.
4. Compare with a simple baseline.
5. Only then compare models, with cross-validation on several periods.
6. Check the choice once on a final test.

"RMSE, because it is the standard" is not a reason.

## What these numbers do not prove

- No model was trained on the days it was scored on. But I had looked at the whole data set, including the final test, while developing a feature. That may flatter all the scores a little. Treat them as development backtests, not as a final exam.
- Three cross-validation periods are few, and all four periods lie between late April and mid-August. Christmas, for example, is untested.
- The best cut-offs were chosen on the cross-validation periods, so their net gains there are slightly too good. The final test is the fairer check of those.
- The data records sales, not demand. If a shelf was empty, we do not see what customers wanted. "Too many" and "too few" are forecast errors against sales, not measured waste or lost revenue.
- Both models were given the real promotion calendar for all 28 days. A store would usually know only part of it in advance.
- Some gaps between the two models are small, and I have not tested whether they are statistically significant.
- The 20% surge line, the 10-unit minimum and the 56-day rule for new stores are my choices. Other limits would give other numbers.
- The €20, €10 and other prices are invented, and equal for every product. The net gains show the method, not real profit.
- The classifier also sees the latest four weeks of sales, which the gradient boosting sales model does not. Part of its lead may come from that, not from being a classifier.

The study, all the code (models, metrics, classifier and charts) and an interactive explorer: [github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide](https://github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide)

Data: [Kaggle, Store Sales – Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data) (Corporación Favorita).
