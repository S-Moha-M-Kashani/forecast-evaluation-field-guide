# Evaluation metrics in data science: a complete course on one real retail study

*Twenty-seven metrics, each explained in plain words, computed on the same real data, and compared. With exercises.*

This course teaches the evaluation metrics of data science with one real example from start to finish. You will learn what each metric asks, how it is calculated, what it said about real models, when to use it, and how it can fool you.

You need no maths beyond averages and percentages. Every number in the tables comes from code you can run yourself: [github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide](https://github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide).

<div class="toc">

**Contents**

1. [The study](#the-study)
2. [Lesson 1. One metric is never enough](#lesson-1-one-metric-is-never-enough)
3. [Lesson 2. How to test a model fairly](#lesson-2-how-to-test-a-model-fairly)
4. [Lesson 3. How big is the miss?](#lesson-3-how-big-is-the-miss)
5. [Lesson 4. Do we lean too high or too low?](#lesson-4-do-we-lean-too-high-or-too-low)
6. [Lesson 5. The miss in percent](#lesson-5-the-miss-in-percent)
7. [Lesson 6. Better than what?](#lesson-6-better-than-what)
8. [Lesson 7. Can we trust the range?](#lesson-7-can-we-trust-the-range)
9. [Lesson 8. From a number to yes or no](#lesson-8-from-a-number-to-yes-or-no)
10. [Lesson 9. Ranking without a cut-off](#lesson-9-ranking-without-a-cut-off)
11. [Lesson 10. Can we trust the probability?](#lesson-10-can-we-trust-the-probability)
12. [Lesson 11. Is the alarm worth money?](#lesson-11-is-the-alarm-worth-money)
13. [Lesson 12. What does a wrong quantity cost?](#lesson-12-what-does-a-wrong-quantity-cost)
14. [Lesson 13. Order by the cost, not the middle](#lesson-13-order-by-the-cost-not-the-middle)
15. [Lesson 14. How to choose your metrics](#lesson-14-how-to-choose-your-metrics)
16. [The metrics at a glance](#the-metrics-at-a-glance)
17. [What these numbers do not prove](#what-these-numbers-do-not-prove)
18. [Appendix: every number, period by period](#appendix-every-number-period-by-period)

</div>

## The study

**The data.** Daily sales of a grocery chain in Ecuador (Corporación Favorita, published on Kaggle): 54 stores and 33 product families, such as bread, dairy or cleaning products. Each store and family is one series, so there are 1,782 series. Each one is forecast 28 days ahead.

**The models.** Four forecasts of the number of units sold:

- **Last week.** Next Monday will be like last Monday. The simplest possible rule.
- **Weekday mean.** The average of the last four Mondays. A rule a store manager could use.
- **Prophet.** A model that fits one curve per series: trend, weekly pattern, holidays and promotions. One model per series.
- **Gradient boosting.** Many small decision trees, each correcting the last. One model shared by all series, so it learns from all of them at once.

Later a fifth model joins: a **classifier**, trained to answer one yes/no question.

**The question this course keeps asking.** Which model is best? The honest answer is: best at what? Each metric below is a different question. The chart shows that the winner changes with the question.

![Which model wins on each metric](metrics-winners.png)

## Lesson 1. One metric is never enough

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

All three answers are right, because each answers a different question. **A metric is a question written as a formula.** Choose the question first, then the formula.

We will come back to A, B and C in every lesson, to compute each metric by hand.

<details><summary>Exercise 1</summary>

A hospital forecasts how many beds it needs each night. Too few beds means sending patients away. Too many means paying for empty beds, which is much cheaper. Which of A, B and C is the worst forecaster for the hospital, and why?

**Answer.** A. Its one big miss is 30 beds in one night. Only the sign tells whether that night ran short, but if it did, 30 patients were sent away. B and C never miss by more than 10. For the hospital, the size of the worst night matters more than the average.
</details>

## Lesson 2. How to test a model fairly

A score only means something if it was measured fairly. Four rules.

**Rule 1: score only on days the model has not seen.** A model always looks good on the data it learned from. That is like marking a student on the exact questions they practised. This mistake has a name, **data leakage**, and it is easy to make. In an early version of this study, I tuned an alarm line on Prophet's fitted values, the days Prophet had trained on. There Prophet missed 9.7% of the units. On days it had not seen, it missed 11.8%. The tuning looked better than it was.

**Rule 2: test on several periods, not one.** A model can be lucky in one month. Testing on several is called **cross-validation**. With data over time, you cannot shuffle the days, or the model would learn from the future. So you move forward through time:

1. Train on everything before a start date.
2. Forecast the next 28 days and measure the error.
3. Move the start date 28 days forward and repeat.

Here the three cross-validation periods start on 26 April, 24 May and 21 June 2017. Their scores decide which model is best. One more period, 19 July to 15 August, is the **final test**: it is used only once, at the end, to check that the choice still holds.

**Rule 3: compare with a simple baseline.** A score has no meaning on its own. "14% wrong" is good only if the simple rules are clearly worse. Here the baselines are last week and the weekday mean.

**Rule 4: score only what a model could know.** Store 52 opened on 20 April 2017, six days before the first test period. No model can learn a store from six days. Prophet tried, and its upper forecast for that store reached about 47 billion units. So, by a rule set in advance: **a store counts in a period only once it has sold for at least 56 days before the period starts.** This removes store 52 from the April and May periods, for every model alike. Removing it only from the model that looked bad would be cheating.

Here is the most common error metric, period by period. It is explained in Lesson 5. Bold is the best in each row.

{{wape_by_window}}

Prophet wins on average, but not every time. If I had looked only at the June period, I would have picked gradient boosting.

### Is a difference real?

An average alone hides how much a score moves from period to period. So every cross-validation score in this course is shown as **average ± spread**. The spread is the standard deviation of the three period scores: how far a typical period lies from the average.

Above, Prophet's WAPE spread is about 1 point and gradient boosting's about 2, larger than the 0.7-point gap between them. Does that make the gap noise? Not necessarily. Some months are simply harder for every model, so both scores rise and fall together. The fair test is the **gap per period**: subtract one model's score from the other's in each period, then look at those gaps.

{{gaps}}

How to read it:

- **Same sign in all three periods:** a consistent winner. The classifier ranks surges better than Prophet every time.
- **Mixed signs:** the winner depends on the month. Prophet's WAPE lead holds in two periods out of three; the classifier's money lead is not reliable.
- **Three periods are few.** That is too few for a formal significance test, and neighbouring months are not independent. The gap table is still far more honest than one number.

**How to read the tables in this course:** the first number is the cross-validation average ± spread over the three periods. The number in brackets is the final test. Bold marks the best average. Hover over a period's name to see what it covers.

<details><summary>Exercise 2</summary>

A colleague trains a model on 2015 to 2017, then reports its error on a random 20% of the same days. What is wrong, and how would you fix it?

**Answer.** Random days mix past and future: the model learns from a Wednesday and is tested on the Tuesday before it. Real forecasts never know the future. Train on days before a start date, test on the days after it, and repeat for several start dates.
</details>

## Lesson 3. How big is the miss?

**MAE (mean absolute error).** Drop the plus and minus signs, then take the average miss. A: 30 ÷ 5 = **6**. B: **8**. C: **8**.

**MedAE (median absolute error).** Sort the misses without signs and take the middle one. A: 0, 0, 0, 0, 30, so **0**. B: **8**. C: 0, 10, 10, 10, 10, so **10**. The median ignores rare large misses completely.

**RMSE (root mean squared error).** Square each miss, take the average, then the square root. Squaring makes big misses count extra: 30 becomes 900, while 8 becomes only 64. A: √(900 ÷ 5) = **13.4**. B: **8**. C: √(400 ÷ 5) = **8.9**.

The same three forecasts, three different winners: A by MAE, A by MedAE, B by RMSE.

{{size}}

Three things to notice:

- **RMSE is about four times MAE.** A few very large misses, mostly on big sellers, sit among many small ones.
- **MedAE is about 6.5 units, while MAE is about 62.** The typical series-day is small; the average is pulled up by a few huge series.
- **The order changes.** Prophet has the smallest MAE and RMSE. Gradient boosting has the smallest MedAE: it is better on the typical small series-day, Prophet on the big ones.

- **Use MAE** when each unit of error costs about the same. **Use RMSE** when one large miss is much worse than several small ones. **Use MedAE** to describe a typical day, never alone.
- **Watch out:** all three are in units, so you cannot compare a product selling 5 a day with one selling 5,000.

<details><summary>Exercise 3</summary>

Forecast D misses by 0, 0, 0, 0 and 50 units. Compute its MAE, MedAE and RMSE. Which of A, B, C and D does each metric pick as worst?

**Answer.** MAE = 10, MedAE = 0, RMSE = √(2,500 ÷ 5) = 22.4. MAE: D is worst (10). MedAE: C is worst (10), and D looks perfect. RMSE: D is worst by far. Only RMSE warns you about D's disaster week.
</details>

## Lesson 4. Do we lean too high or too low?

**Bias.** Keep the plus and minus signs, add the misses, and divide by total sales. Positive means too much, negative means too little. A: +30. B: +40. C: **0**.

{{bias}}

In cross-validation, Prophet leans least. Gradient boosting leans low in cross-validation but almost not at all in the final test. One period is not enough to judge a lean.

- **Use it** to spot a steady lean, which fills a warehouse or empties a shelf.
- **Watch out:** zero bias does not mean an accurate forecast. C has zero bias and still misses by 10 in four weeks out of five. Always read bias next to an error metric.

<details><summary>Exercise 4</summary>

A model has a bias of −5% on fresh food. What will a store that orders exactly the forecast notice?

**Answer.** On average it orders 5% too little, so shelves run empty more often than they overflow. Bias does not say how often or by how much on a given day; an error metric does.
</details>

## Lesson 5. The miss in percent

Percentages let you compare products of any size. But there are several ways to make one, and they disagree.

**WAPE (weighted absolute percentage error).** All missed units divided by all sold units: "we are off by 13 units for every 100 we sell". Big sellers dominate.

**MAPE (mean absolute percentage error).** The percentage miss of each row, averaged. Every row counts the same. Sell 1 and forecast 3: that row is 200% wrong. It cannot be computed when sales are zero, so here it uses only days with sales.

**sMAPE (symmetric MAPE).** Like MAPE, but divides by the average of forecast and actual. It is designed to stay between 0% and 200%. On a day with zero sales, any forecast above zero scores the maximum, 200%.

**RMSLE (root mean squared logarithmic error).** RMSE on a log scale, so it compares proportions instead of units. Small series matter much more than in RMSE, and zeros are fine. It is the official metric of the Kaggle competition this data comes from. These scores use different periods, so they are not leaderboard scores.

{{percent}}

The winner changes three times in one table:

- **WAPE:** Prophet, which is best where most of the units are.
- **MAPE and RMSLE:** gradient boosting, which is best on the many small series.
- **sMAPE:** the simple weekday mean and last week. Why? About 14% of the rows have zero sales. Last week copies those zeros exactly, so it often scores 0% there. Gradient boosting almost always forecasts a small positive number, which sMAPE marks 200% wrong. On days with sales, gradient boosting is actually the best of all four.

Notice also that the same Prophet forecast is "13% wrong" or "37% wrong". When someone quotes a percentage error, ask which one.

- **Use WAPE** when total volume matters. **Use RMSLE** when small products should count too. **Use MAPE** only when no series is close to zero. **Avoid sMAPE** with many zero days.
- **Watch out:** MAPE favours forecasts that are too low. Forecast 0 for a sale of 10 and the row is 100% wrong. Forecast 30 and it is 200% wrong.

<details><summary>Exercise 5</summary>

A product sells 0 units on Monday and 100 on Tuesday. Forecast X says 1 and 100. Forecast Y says 0 and 90. Which one does sMAPE prefer, and which does WAPE prefer?

**Answer.** sMAPE: X scores 200% on Monday and 0% on Tuesday, an average of 100%. Y scores 0% and about 10.5%, an average of 5.3%. sMAPE prefers Y. WAPE: X misses 1 unit out of 100 (1%), Y misses 10 (10%). WAPE prefers X. One unit on a zero day decides sMAPE.
</details>

## Lesson 6. Better than what?

Two metrics compare a model with a simple reference, so the score means something on its own.

**MASE (mean absolute scaled error).** Divide each series' MAE by the miss of a simple rule, "same weekday last week", measured on the 8 weeks before the forecast starts. Then average over the series. Below 1 means better than that rule; above 1, worse. Every series counts the same, whatever its size.

**R² (R squared).** How much better than always predicting the overall average? 1 is perfect, 0 is no better than the average, below 0 is worse.

{{relative}}

**MASE:** gradient boosting is best, in cross-validation and in the final test. All models are above 1 in the final test. That is not a disaster: the reference rule forecasts 7 days ahead in calm weeks, while the models forecast up to 28 days ahead. Compare models within one period, not one period with another.

**R²:** both models score about 0.96. That sounds excellent, until you check a forecast that does almost nothing: give each series one flat number, its average over the previous 28 days. No weekdays, no promotions, no model. It scores **{{flat_r2}}**. R² is high because stores and products differ hugely in size, and knowing the size already explains most of the variation.

- **Use MASE** to compare across series of very different size. **Use R²** only as a quick check within one problem.
- **Watch out:** a high R² means little until you compare it with a simple baseline.

<details><summary>Exercise 6</summary>

A model's MASE is 0.75 for bread and 1.20 for seafood. What does that mean in plain words?

**Answer.** For bread, the model's average miss is 25% smaller than that of "same day last week". For seafood it is 20% larger, so for seafood the simple rule would have been better.
</details>

## Lesson 7. Can we trust the range?

A good forecast also says how sure it is: "between 80 and 120 units". Both models give a range that should contain the real value 80% of the time: the lower edge is **P10** (sales should be below it only 10% of the time) and the upper edge is **P90**.

**Coverage.** How often the real value really falls inside. Days with zero sales are left out, because a range starting at zero catches them too easily.

**Width.** How wide the range is on average. Narrow is useful, as long as coverage holds.

**Pinball loss (quantile loss).** Scores one edge. For P90, each unit of sales above the edge costs 9 times as much as each unit of empty space below it. That rewards an edge that is high enough, but not needlessly high.

**Interval score.** Scores the whole range at once: its width, plus a penalty of 10 times every unit by which the real value falls outside. Narrow and honest wins.

Gradient boosting's ranges are built from its own cross-validation errors, so they are scored on the final test only.

{{ranges}}

They disagree again. Gradient boosting keeps its 80% promise. Prophet's ranges are too narrow: they catch 78% in cross-validation and 75% in the final test. But Prophet's ranges are narrower and its forecasts closer on big sellers, so it wins on pinball loss and the interval score, which are measured in units.

- **Use coverage** to check whether a range is honest. **Use pinball loss or the interval score** to compare ranges.
- **Watch out:** coverage alone is easy to cheat. "Between zero and a million" is almost always right and never useful.

<details><summary>Exercise 7</summary>

The P90 edge is 120. Sales are 150 on one day and 100 on another. Compute the pinball loss of each day.

**Answer.** Sales above the edge: 0.9 × (150 − 120) = 27. Sales below: 0.1 × (120 − 100) = 2. Being 30 too low costs far more than being 20 too high, as a 90% edge should.
</details>

## Lesson 8. From a number to yes or no

The forecasts so far predict a number. That is called **regression**. But some decisions need a yes or no: *should we send extra staff and stock?* Predicting yes or no is called **classification**.

You can turn one into the other by drawing a line:

1. Take the usual sales for that weekday: 100 units.
2. Draw a line 20% higher: 120 units. Anything on or above it is a **surge**.
3. The model forecasts 130, above the line: "yes, expect a surge".
4. The store sells 125, also above the line: the alarm was right.

Here "usual" is the average of that weekday in the four weeks before the forecast starts, and only series selling at least 10 units a day count. About one case in five is a surge: {{surges}} of {{surge_rows}} in cross-validation, {{test_surges}} of {{test_surge_rows}} in the final test.

Every case ends in one of four ways. Together they form the **confusion matrix**:

{{confusion}}

- **True positive (TP):** alarm, and the surge came.
- **False positive (FP):** alarm, but no surge. A false alarm.
- **False negative (FN):** no alarm, but the surge came. A missed surge.
- **True negative (TN):** no alarm, no surge.

Every yes/no metric is built from these four numbers:

- **Accuracy.** Share of all answers that are right. (TP + TN) ÷ all.
- **Precision.** Of all alarms, how many were real? TP ÷ (TP + FP).
- **Recall** (also called sensitivity). Of all real surges, how many did we catch? TP ÷ (TP + FN).
- **Specificity.** Of all normal days, how many passed quietly? TN ÷ (TN + FP).
- **Balanced accuracy.** The average of recall and specificity, so the rare answer counts as much as the common one.
- **F1.** Combines precision and recall. High only when both are high.
- **MCC (Matthews correlation coefficient).** Uses all four boxes. 0 is guessing, 1 is perfect. Hard to fool when one answer is rare.

![Alarms and surges, per 100](metrics-alarms.png)

The table compares five ways of answering. The classifier is explained in the next lesson. "At 50%" and "at 33%" are the chance from which it raises an alarm.

{{yesno}}

Look at accuracy first. Someone who always says "no surge" scores {{lazy}}, about as much as Prophet, without catching a single surge. When the event you care about is uncommon, accuracy mostly rewards you for ignoring it. Balanced accuracy and MCC expose this: the lazy answer scores 50% and 0.

Then look at the classifier at 50%: the best accuracy, precision and specificity, but it catches fewer than one surge in five. Move its cut-off to 33% and it catches over 40%, with the best F1 and MCC. Same model, different cut-off, different winner.

- **Use precision** when a false alarm is expensive. **Use recall** when a missed event is expensive. **Use MCC or balanced accuracy** for one fair number when the event is rare.
- **Watch out:** never quote precision without recall. You can reach 100% recall by raising the alarm every time.

<details><summary>Exercise 8</summary>

From the confusion matrix above, compute Prophet's precision and recall yourself.

**Answer.** Precision = TP ÷ (TP + FP): about half of Prophet's alarms are real. Recall = TP ÷ (TP + FN): it catches about 4 surges in 10. The results match the table.
</details>

## Lesson 9. Ranking without a cut-off

Every metric in Lesson 8 depends on where you draw the line. Two metrics judge the model before you choose one, by how well it **ranks** cases: real surges should come out on top.

To rank, each model needs a score. For the sales models it is the forecast divided by usual sales. For the classifier it is its probability of a surge.

**ROC-AUC (area under the ROC curve).** Pick one surge and one normal case at random. How often does the model rank the surge higher? 0.5 is guessing, 1 is perfect.

**PR-AUC (area under the precision-recall curve, also called average precision).** The average precision you get as you lower the line step by step. Guessing scores the share of surges, here about 0.21. It focuses on the rare cases you care about, so it is stricter than ROC-AUC when events are rare.

{{ranking}}

The classifier ranks best by both. It also wins ROC-AUC in every single period:

{{auc_by_window}}

Note that both ranking metrics are the same for the classifier at 50% and at 33%: the cut-off does not change the ranking.

- **Use ROC-AUC or PR-AUC** to compare models before the cut-off is chosen. Prefer PR-AUC when the event is rare.
- **Watch out:** a good ranking does not tell you where to cut. Lesson 11 does that with money.

<details><summary>Exercise 9</summary>

A fraud model has ROC-AUC 0.95, but only 1 transaction in 1,000 is fraud. Why can PR-AUC still be low?

**Answer.** ROC-AUC compares fraud with the huge number of normal cases, and ranking 95% of those below the fraud sounds good. But 5% of a million normal cases is 50,000 false alarms around 1,000 frauds, so precision is low at every line. PR-AUC shows that; ROC-AUC hides it.
</details>

## Lesson 10. Can we trust the probability?

Drawing a line through a sales forecast is the quick way to answer yes or no. The direct way is a **classifier**: a model that learns from past cases marked "surge" or "no surge". Here it is a gradient boosting classifier trained on {{train_rows}} past cases. For each test period it is trained only on earlier days. It does not answer yes or no. It gives a probability, such as "35% chance of a surge".

The recipe is the same for almost any yes/no problem:

| Step | In general | In this study |
|---|---|---|
| 1. Ask a question someone will act on | Will this customer leave? Will this machine fail? | Will this product family surge in this store on this day? |
| 2. Mark past cases yes or no | Use one clear rule | Yes = at least 20% above usual sales |
| 3. Collect the inputs | Only what you know at decision time | Past sales, weekday, payday, holidays, promotion plan |
| 4. Train a model that gives a probability | Start simple (logistic regression), then try trees | Gradient boosting classifier |
| 5. Test on cases it has not seen | For data over time: train on the past, test on later days | The same three cross-validation periods and the same final test |
| 6. Check the probabilities | Of the cases given 25%, about 25% should happen | See the calibration table below |
| 7. Choose the cut-off from the costs | Act when the expected gain is above the expected cost | Lesson 11 |

A probability is only useful if it is honest. Three ways to check:

**Calibration.** Group the cases by the chance the model gave them. In each group, compare the average chance with how often the event really happened.

{{calibration}}

Close in every group: when the classifier says 25%, about a quarter of those cases really surge. It is slightly too cautious at the top.

**Brier score.** The average of (probability − outcome)², where the outcome is 1 for a surge and 0 otherwise. 0 is perfect. It is RMSE for probabilities, without the root.

**Log loss (cross-entropy).** Punishes confident mistakes hard: saying 99% for something that does not happen costs far more than saying 60%. 0 is perfect. Most classifiers are trained to make this small.

Both need a reference. The honest lazy answer is to give every case the same chance, the share of surges:

{{probability}}

The classifier beats the lazy answer on both, in both splits.

- **Use calibration** before you turn a probability into a decision. **Use Brier score** to compare probability models in plain terms. **Use log loss** when confident mistakes are especially costly.
- **Watch out:** a model can rank well (high AUC) and still give wrong probabilities. Then the cost rule in the next lesson picks the wrong cut-off.

<details><summary>Exercise 10</summary>

Model P says 90% for an event that does not happen. Model Q says 60%. Compute each one's Brier score for that case.

**Answer.** P: (0.9 − 0)² = 0.81. Q: (0.6 − 0)² = 0.36. The overconfident model pays more than twice as much.
</details>

## Lesson 11. Is the alarm worth money?

Give each outcome a price, and one formula compares every model and every cut-off:

**Net gain = true positives × gain − false positives × cost**

The data has no prices, so these are invented: acting on a real surge earns **€20** (extra profit, after paying for the action). Acting on a false alarm costs **€5, €10 or €20**, three guesses from cheap to expensive. Missed surges count as zero, because doing nothing is the starting point. If you give them a cost, do not also count that avoided loss as a gain, or you count the same money twice.

**When is an alarm worth it?** When the chance of a surge is higher than

**cost ÷ (cost + gain)**

With €10 and €20 that is 10 ÷ 30 = **33%**, not 50%. Per 28 days, average of the three cross-validation periods, final test in brackets:

- Cut-off 50%: {{half_cv}} ({{half_test}})
- Cut-off 33%: **{{rule_cv}}** ({{rule_test}})

At 33%, about half of the alarms are false, and it still earns over 60% more. The more accurate cut-off was not the more profitable one.

**Finding the best cut-off by search.** Try every cut-off on the cross-validation periods, compute the net gain each time, and draw the curve. The peak is the best cut-off for that price. Then use it on the final test, to see what it earns on days that did not help choose it.

![Net gain at every cut-off, with the best one marked](metrics-threshold.png)

For the classifier, the formula lands close to the peak: the peaks are at {{cut5}}, {{cut10}} and {{cut20}}, against 20%, 33% and 50% from the formula. The formula works because the probabilities are calibrated (Lesson 10). A sales forecast is not a probability, so for the sales models you have to search for the line.

Each model with its best cut-off, per 28 days, final test in brackets:

{{money}}

![Net gain for three prices of a false alarm](metrics-net.png)

The classifier earns the most on average at all three prices, and in the final test. But not in every single period:

{{money_by_window}}

- **Use net gain** to choose the cut-off and to decide whether an alarm is worth having at all.
- **Watch out:** never choose the cut-off on the final test. And net gain is only as good as your prices. Try a low, a middle and a high guess before you trust the answer.

<details><summary>Exercise 11</summary>

A false alarm costs €30 and a correct alarm gains €10. From what probability should you act? What does that tell you about the alarm?

**Answer.** 30 ÷ (30 + 10) = 75%. Act only when a surge is very likely. Few cases will pass, so the alarm will rarely ring, and it may not be worth building at all.
</details>

## Lesson 12. What does a wrong quantity cost?

The same thinking works for the quantity itself. For fresh food, a forecast that is too high means leftovers, and one that is too low means empty shelves. Suppose a store orders exactly what the model forecasts:

{{fresh}}

Put a price on each side. In cross-validation, Prophet has fewer leftovers and fewer shortages, so it is cheaper whatever the prices. In the final test, gradient boosting becomes cheaper once a missing unit costs more than about **{{break_even}} times** a leftover one.

![The cost comparison in cross-validation and in the final test](metrics-cost.png)

The final month alone would have told a neat story: "the cheaper model depends on your costs". The earlier months do not back it up. That is why you compare on several periods.

The next step goes further: **do not order the middle forecast at all.** If a missing unit costs 4 times a leftover one, order the level that sales stay below 4 ÷ (4 + 1) = 80% of the time. That level is the P80 of a range, and pinball loss at 80% (Lesson 7) is exactly this money cost. A model can even be trained on that loss directly. That is the next lesson.

<details><summary>Exercise 12</summary>

A missing unit of bread costs €1 in lost profit; a leftover loaf costs €3, because it is thrown away. Which level should the bakery order?

**Answer.** 1 ÷ (1 + 3) = 25%: the level sales stay below only a quarter of the time, well under the middle forecast. Leftovers are the expensive mistake, so order low.
</details>

## Lesson 13. Order by the cost, not the middle

Lesson 12 ended with an idea: if a shortage and a leftover cost different amounts, the best order is not the middle forecast. It is one level of the range:

**best level = shortage cost ÷ (shortage cost + leftover cost)**

This is the **critical ratio** of the classic *newsvendor problem* (how many newspapers to stock when unsold ones are worthless). The level is the share of days on which sales stay below your order. Worked numbers: a shortage costs €0.30 and a leftover €0.70, so the level is 0.30 ÷ 1.00 = **30%**, an order below the middle. A leftover costs only €0.05, so the level is 0.30 ÷ 0.35 = **86%**, an order well above it.

The matching score is the **pinball loss** of Lesson 7, with q set to that level. So a model can be **trained on cost**: gradient boosting with quantile loss at 30% or 86% learns to forecast that level directly, instead of the middle.

The data has no prices, so the costs per unit are assumptions, in three scenarios. The level is set per group: fresh food and long-lasting goods.

{{cost_prices}}

Five ways to order, in thousands of euros per 28 days for all stores and families. Cross-validation average ± spread, final test in brackets, best in bold:

- **Prophet, middle** and **gradient boosting, middle**: order the middle forecast.
- **Gradient boosting, middle + markup**: add one percentage markup per group to the middle. For each validation period, the other two validation periods determine the markup. All three determine the final-test markup.
- **Prophet, at the cost level**: Prophet only gives P10, P50 and P90, so the level is an approximation from that range (a bell shape on the log scale).
- **Gradient boosting, trained on cost**: retrained with quantile loss at the level.

{{costs}}

What the table shows:

- Aiming at the cost level cuts the cost by about a sixth to a quarter against the same model's middle forecast, in every scenario.
- Prophet at the cost level wins in cross-validation in all three scenarios, and the final test agrees. Gradient boosting trained on cost is second.
- A single markup on gradient boosting's middle already gets most of the gain, so a cheap fix is possible without retraining.
- Gradient boosting is the better middle forecaster on some metrics (Lessons 5 and 7), yet its middle forecast costs the most. A better middle does not mean a cheaper order.
- Prophet at the cost level also has the smallest spread between periods.

**Caveats.** The prices are assumptions, one guess per group. Prophet's level is an approximation. And the winner is chosen on cross-validation only; the final test checks it once.

<details><summary>Exercise 13</summary>

A shop loses €2 profit on each missing unit, and a leftover unit costs €6. Which level should it order, and would the middle forecast be too high or too low for it?

**Answer.** 2 ÷ (2 + 6) = 25%. The middle forecast (50%) is too high: leftovers are the expensive mistake, so order lower.
</details>

## Lesson 14. How to choose your metrics

The order that works:

1. Write down the decision.
2. Write down what each kind of mistake costs.
3. Pick the metric that weighs mistakes the same way.
4. Compare with a simple baseline.
5. Compare models with cross-validation on several periods, and choose there.
6. Check the choice once on a final test.

"RMSE, because it is the standard" is not a reason. A good set is often small: one for size, one for direction, one for cost. For a store, that could be WAPE, bias and pinball loss at the cost-based level.

<details><summary>Exercise 14</summary>

You forecast calls to a support centre, to plan staff. Too few staff means long waits and lost customers. Too many means paid idle time. Pick three metrics and say why.

**Answer.** One possible set. WAPE, for the overall size of the miss in calls. Bias, to see whether you lean towards under-staffing. Pinball loss at a high level such as P80, because a shortage costs more than idle time. Then check them on several past periods, not one.
</details>

## The metrics at a glance

F is the forecast, A is the actual value. "Mean" is the average over all rows, and Σ means "add them all up".

### When you predict a number

| Metric | Question it answers | Formula | Best | Use it when | Weakness |
|---|---|---|---|---|---|
| **MAE** | Average miss, in units | mean of \|F − A\| | 0 | Each unit of error costs the same | Cannot compare small and large products |
| **MedAE** | Typical miss, in units | median of \|F − A\| | 0 | Describing a typical day | Blind to rare large misses |
| **RMSE** | Typical miss, big misses counting extra | √(mean of (F − A)²) | 0 | One large miss hurts most | A few rows decide the score |
| **Bias** | Leaning high or low | Σ(F − A) ÷ ΣA | 0 | Spotting steady over- or under-ordering | Misses cancel out |
| **WAPE** | Missed units per 100 sold | Σ\|F − A\| ÷ ΣA | 0% | Headline score for a store or chain | Hides poor small products |
| **MAPE** | Average percentage miss per row | mean of \|F − A\| ÷ A | 0% | Steady products far above zero | Fails at zero; favours low forecasts |
| **sMAPE** | Percentage miss, divided by the average of F and A | mean of 2\|F − A\| ÷ (\|F\| + \|A\|) | 0% | Comparisons with published results | Any forecast on a zero day scores 200% |
| **RMSLE** | Proportional miss | √(mean of (log(1 + F) − log(1 + A))²) | 0 | Mixing slow and fast sellers | Hard to turn into money |
| **MASE** | Miss compared with "same day last week" | mean of MAE ÷ that rule's in-sample MAE, per series | below 1 | Comparing series of different size | Depends on how calm the reference weeks were |
| **R²** | Improvement over always predicting the average | 1 − Σ(F − A)² ÷ Σ(A − mean A)² | 1 | Quick check within one problem | Looks high easily |

### When you predict a range

| Metric | Question it answers | Formula | Best | Use it when | Weakness |
|---|---|---|---|---|---|
| **Coverage** | How often the value falls inside | rows inside ÷ all rows | the promise, e.g. 80% | Checking a range is honest | A huge range passes easily |
| **Width** | How wide the range is | mean of (P90 − P10) | narrow, if coverage holds | Judging usefulness | Meaningless without coverage |
| **Pinball loss** | How good one edge q is | q·(A − F) if too low, (1 − q)·(F − A) if too high | 0 | Shortage and leftover cost differently | Big sellers dominate |
| **Interval score** | Width plus misses outside | (P90 − P10) + 10 × distance outside | 0 | Comparing whole 80% ranges | Hard to explain |

### When you predict yes or no

TP = correct alarm, FP = false alarm, FN = missed event, TN = correctly no alarm.

| Metric | Question it answers | Formula | Best | Use it when | Weakness |
|---|---|---|---|---|---|
| **Accuracy** | Share of answers right | (TP + TN) ÷ all | 1 | Both answers are equally common | Misleading when the event is rare |
| **Balanced accuracy** | Accuracy with both answers weighted equally | (recall + specificity) ÷ 2 | 1 | The event is rare | Ignores precision |
| **Precision** | Share of alarms that are real | TP ÷ (TP + FP) | 1 | Acting is expensive | Ignores missed events |
| **Recall** | Share of events caught | TP ÷ (TP + FN) | 1 | Missing is expensive | Ignores false alarms |
| **Specificity** | Share of normal cases left alone | TN ÷ (TN + FP) | 1 | False alarms annoy people | Ignores missed events |
| **F1** | Balance of precision and recall | 2PR ÷ (P + R) | 1 | One score for a rare event | Weighs both equally, rarely true in money |
| **MCC** | Agreement using all four boxes | (TP·TN − FP·FN) ÷ √((TP+FP)(TP+FN)(TN+FP)(TN+FN)) | 1 | One fair number for a rare event | Hard to explain |
| **ROC-AUC** | How often an event is ranked above a non-event | area under the ROC curve | 1 | Comparing models before the cut-off | Flattering when events are rare |
| **PR-AUC** | Average precision as the line is lowered | area under the precision-recall curve | 1 | Ranking rare events | Harder to explain; guessing = event share |
| **Brier score** | How close probabilities are to outcomes | mean of (p − outcome)² | 0 | Comparing probability models | Rare events make it look small |
| **Log loss** | Probabilities, punishing confident mistakes | −mean of log(p of what happened) | 0 | Confident mistakes are costly | One sure mistake can dominate |
| **Calibration** | Do X% predictions happen X% of the time? | compare per group | equal | Before using a probability to decide | Says nothing about ranking |
| **Net gain** | Money earned compared with never acting | TP × gain − FP × cost | highest | Choosing the cut-off | Only as good as the prices |

## What these numbers do not prove

- No model was trained on the days it was scored on. But I had looked at the whole data set, including the final test, while developing a feature. That may flatter all the scores a little. Treat them as development backtests, not a final exam.
- Three cross-validation periods are few, and all four periods lie between late April and mid-August. Christmas is untested.
- The best cut-offs were chosen on the cross-validation periods, so their net gains there are slightly too good. The final test is the fairer check.
- The data records sales, not demand. If a shelf was empty, we do not see what customers wanted.
- Both models were given the real promotion calendar for all 28 days. A store would usually know only part of it in advance.
- Some gaps between models are small, and I have not tested whether they are statistically significant.
- The 20% surge line, the 10-unit minimum and the 56-day rule for new stores are my choices. Other limits would give other numbers.
- All prices are invented and equal for every product. The net gains show the method, not real profit.
- The classifier also sees the latest four weeks of sales, which the gradient boosting sales model does not. Part of its lead may come from that.

## Appendix: every number, period by period

Each model's metrics in each period, then the cross-validation average ± spread, then the final test. Yes/no metrics of the sales models use the line at +20%.

{{appendix}}

The study, all the code and an interactive explorer: [github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide](https://github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide). Data: [Kaggle, Store Sales – Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data) (Corporación Favorita).
