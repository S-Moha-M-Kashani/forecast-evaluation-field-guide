# Evaluation metrics in data science: a complete course on one real retail study

*Twenty-seven metrics, each explained in plain words, computed on the same real data over a full year, and compared. With exercises.*

This course teaches the evaluation metrics of data science (the ways to score a model) with one real example from start to finish. You will learn what each metric asks, how it is calculated, what it said about real models, when to use it, and how it can fool you.

You need no maths beyond averages and percentages. Every number comes from code you can run yourself: [github.com/S-Moha-M-Kashani/{{name}}]({{repo}}). The companion [guide](guide.html) tells the same story in one piece.

**How to read it.** Each lesson starts with an **In short** line. White text is for everyone. Amber boxes marked 💼 are for managers. Blue boxes and folds marked 🔬 are for data scientists; you can skip them and lose nothing of the story. Click a fold to open it. The buttons at the top choose how much is open: *Simple* hides the technical parts, *Everything* opens all of them.

> **💼 The red thread: three things to aim for.** A forecast can be trained and judged by three targets:
>
> 1. **an error number** (how far the forecast is from sales), lessons 3 to 7;
> 2. **a yes/no score** (was the alarm right?), lessons 8 to 11;
> 3. **a business cost** (what the mistakes cost in euros), lessons 11 to 13.
>
> Most teams stop at the first. This course follows one data set through all three, and lesson 14 puts them side by side.

## The study

**The data.** Daily sales of a grocery chain in Ecuador (Corporación Favorita, published on Kaggle): {{x:stores}} stores and {{x:families}} product families, such as bread, dairy or cleaning products. Each store and family is one series (a time series), so there are {{x:series}} series. Each one is forecast 28 days ahead.

**The models.** Eight forecasts of the number of units sold:

- **Last week.** Next Monday will be like last Monday. The simplest possible rule.
- **Weekday mean.** The average of the last four Mondays. A rule a store manager could use, and the simple rule every model has to beat (the baseline).
- **ETS (exponential smoothing).** A classic method that gives recent days more weight than older ones. One model per series.
- **Prophet.** A forecasting tool from Meta that fits one curve per series: trend, weekly and yearly patterns, holidays and promotions.
- **Gradient boosting.** Many small decision trees added up, each correcting the last. One model shared by all series, so it learns from all of them at once.
- **TFT (temporal fusion transformer).** A neural network, one model shared by all series. I used its default settings and did not tune it. It takes about {{x:tft_hours}} hours to train for the {{x:N}} periods on a computer processor (CPU), against about {{x:gb_minutes}} minutes for gradient boosting.
- **Tuned Prophet** and **tuned gradient boosting.** The same two models with settings picked by a search (hyperparameter tuning).

Later one more model joins, of a different kind: a **classifier**, trained to answer one yes/no question.

**The test.** Every model is trained on the past only and scored on the next 28 days, {{x:N}} times in a row, from {{x:first_day}} to {{x:last_day}}: a full year, with Christmas in it. Then comes one more period, the **final test** ({{x:test_span}}).

![A year of forecasts, period by period](eval13-year.png)

*Each point is one model's WAPE (units missed per 100 sold, lesson 5) in one 28-day period, so lower is better. The shaded box on the right is the final test. Gradient boosting (orange) stays low all year; Prophet (blue) jumps off the scale in some periods. Lesson 2 explains why.*

## Lesson 1. One metric is never enough

**In short.** A metric is a question written as a formula. Different questions pick different winners, so choose the question first.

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

The same happens with the real models. The table names the best of the eight forecasts on each metric, over the year and in the final test alone. {{x:five_sentence}}.

{{tab:best_by_metric}}

Tuned gradient boosting wins most rows over the year. But the simplest rules lean least and score best on sMAPE, and Prophet catches the most surges. And one month on its own (the final test) often names someone else. We will come back to A, B and C in every lesson, to compute each metric by hand.

:::fold ex Exercise 1

A hospital forecasts how many beds it needs each night. Too few beds means sending patients away. Too many means paying for empty beds, which is much cheaper. Which of A, B and C is the worst forecaster for the hospital, and why?

**Answer.** A. Its one big miss is 30 beds in one night. Only the sign tells whether that night ran short, but if it did, 30 patients were sent away. B and C never miss by more than 10. For the hospital, the size of the worst night matters more than the average.

:::

## Lesson 2. How to test a model fairly

**In short.** Score only on days the model has not seen, over many periods, against a simple baseline. Compare models period by period, name a winner only by a rule, and then check what the win depends on.

A score only means something if it was measured fairly. Four rules.

**Rule 1: score only on days the model has not seen.** A model always looks good on the data it learned from. That is like marking a student on the exact questions they practised. This mistake has a name, **data leakage**, and it is easy to make. In an early version of this study, I tuned an alarm line on Prophet's fitted values, the days Prophet had trained on. On days it had not seen, it missed clearly more. The tuning looked better than it was.

**Rule 2: test on many periods, not one.** A model can be lucky in one month. With data over time you cannot shuffle the days, or the model would learn from the future. So you move forward through time (a rolling test, also called rolling cross-validation):

1. Train on the past only. Here every model learns from the {{x:hist}} days before the period starts (its training history).
2. Forecast the next 28 days and measure the error.
3. Move the start date 28 days forward and repeat.

Here that gives {{x:N}} periods, from {{x:first_day}} to {{x:last_day}}. Their scores decide which model is best. One more period, the **final test**, is used only at the end, to check that the choice still holds.

**Rule 3: compare with a simple baseline.** A score has no meaning on its own. A model that misses a certain share of sales is good only if the simple rules miss clearly more. Here the baselines are last week and the weekday mean.

**Rule 4: score only what a model could know.** One store opened shortly before the last periods. No model can learn a store from a few days of sales. So, by a rule set in advance: **a store counts in a period only once it has sold for at least 56 days before the period starts.** That store counts from the period of {{x:young_from}} on, for every model alike. Removing it only from the model that looked bad would be cheating.

Here is the most common error metric, WAPE (lesson 5), summed up over the {{x:N}} periods. Bold is the best in each column. Hover over (or tap) a period's name to see what it covers.

{{tab:wape}}

Two things stand out. Tuned gradient boosting has the lowest average and the lowest middle period (the median). And Prophet's average ({{m:P|WAPE|pct1}}) is far above its median ({{md:P|WAPE|pct1}}): a few extreme periods pull it up. In the final test alone, Prophet ({{t:P|WAPE|pct1}}) is ahead of untuned gradient boosting ({{t:G|WAPE|pct1}}). One month can tell a different story from the year.

**How to read the tables in this course:** the first number is the average of the {{x:N}} periods ± their spread (the standard deviation: how far a typical period lies from the average). The number in brackets is the final test. Bold marks the best average.

### Is a difference real?

An average alone hides how much a score moves from period to period. And some months are simply harder for every model, so all scores rise and fall together. The fair test is the **gap per period** (a paired comparison): subtract one model's score from the other's in each period. A hard month then drops out, because it sits in both scores.

From the gaps come three numbers, which I call **chances**: the chance that A is clearly better, that the two are **practically the same** (the gap is under {{x:zone}} of the better score), and that B is clearly better. They come from replaying the year {{x:draws}} times with a slightly different mix of periods and series (a bootstrap) and counting each case.

**One rule for every comparison.** A side is called **ahead** only if its chance is at least 95% in this replay and again in a second replay that draws {{x:block}} neighbouring periods together (a block bootstrap), and the answer stays the same for any zone from 1% to 5%. Otherwise the verdict is **no clear winner**, with a note on which way it leans.

The table compares gradient boosting (GB, default settings) with the weekday mean, the rule it has to beat:

{{tab:pairs}}

How to read it:

- **Ahead in all or almost all periods, chances near 100%:** a consistent winner. Gradient boosting beats the weekday mean on MAE, WAPE and MAPE.
- **Chances spread over all three cases:** the winner depends on the month, or the gap is too small to matter. On bias the verdict is {{x:bias_v}}; on RMSLE it is {{x:rmsle_v}}.

:::fold ds 🔬 How the chances are computed

The gap is average A − average B over the {{x:N}} periods. Draw the {{x:N}} periods again at random with replacement, and inside each period draw the series again. Score both models on the same draw, note the gap, and repeat {{x:draws}} times. The middle 90% of the gaps is the 90% range, and the three chances are the shares of draws in each case. The zone for "practically the same" was fixed before the chances were computed. Neighbouring periods share most of their training days, and the stores of one product family often miss together, so these chances are probably a little too sure rather than too cautious.

:::

### The rule, and the winner

A winner should be named by a rule, on one main score; otherwise it is easy to pick afterwards the score that makes a favourite look good. The best rule is written down before anyone sees a result (pre-registered). Mine was not: I wrote it after a first look at the yearly scores (a post-hoc rule). The same rule is used, unchanged, for every check below.

**The rule in plain words.** The main score is WAPE. The candidate is the model with the best average rank over the periods (rank 1 = lowest WAPE in a period). It wins only if it is clearly better than **every** other model: a chance of at least 95%, a rank test that says the gaps are unlikely to be luck, and the same answer in the block replay. If one rival cannot be beaten that clearly, there is **no single winner**.

**The result.**

- **By this post-hoc rule there is no single winner.** The candidate is {{x:candidate}}, with the best average rank ({{x:rank_GT}}). But the rule cannot separate it from the TFT ({{x:rank_TFT}}). It is ahead of the TFT in only {{x:wins_GT_TFT}} of {{x:N}} periods (chances: {{x:chances_GT_TFT}}). It is ahead of every other rival in {{x:win_text}}, the untuned version included ({{x:wins_GT_G}} of {{x:N}}).
- **With default settings only, there is no single winner either.** Gradient boosting has the best average rank ({{x:rank_G}}) and is ahead of every rival except the TFT in {{x:def_win_text}}. Against the TFT it is ahead in {{x:wins_G_TFT}} of {{x:N}} periods (chances: {{x:chances_G_TFT}}).
- **The final test does not settle it.** Tuned gradient boosting ranks {{x:test_rank_GT}} of {{x:n_models}} there ({{t:GT|WAPE|pct1}}). Among the default models, the final test puts {{x:test_first_def}} first ({{t:T|WAPE|pct1}}), ahead of Prophet ({{t:P|WAPE|pct1}}) and gradient boosting ({{t:G|WAPE|pct1}}).
- **Another common test gives a wider tie.** With the Diebold–Mariano test as the gate instead of the Wilcoxon test, there is still **no single winner**: {{x:candidate}} cannot be separated from {{x:dm_group}}. The rule above was written after a first look (post-hoc), so read the result as "tuned gradient boosting and the TFT are first, and I cannot say which is better".
- **A caution on tuning.** The tuned settings were chosen on these same periods, so "tuned beats untuned" over the year says little. The TFT was not tuned at all, so a tuned TFT is future work. The fair number is the final test: {{t:GT|WAPE|pct1}} for the tuned model against {{t:G|WAPE|pct1}} for the untuned one and {{t:T|WAPE|pct1}} for the TFT.

:::fold ds 🔬 The rule in full, with every rival

The candidate would win only if, against every rival, (1) the bootstrap chance of "clearly better" is at least 95% with the {{x:zone}} zone, (2) the Wilcoxon signed-rank test with Holm's correction gives p below 0.05, and (3) the block bootstrap does not change the verdict. The lowest chance against any rival is {{x:chance_min}}, the highest Holm p is {{x:holm_max}}. Average rank of the candidate: {{x:rank_GT}}; of gradient boosting among the default models: {{x:rank_G}}. The lowest chance and the highest Holm p are taken over the rivals except the TFT. Against the TFT the Holm p is {{x:holm_GT_TFT}}, so the candidate does not pass.

All {{x:n_models}} forecasts:

{{tab:rule_all7}}

The {{x:n_default}} default forecasts:

{{tab:rule_defaults}}

**Why the Diebold–Mariano gate names no winner.** This classic test looks at the average gap between two forecasts. Prophet's extreme periods make the average gap very unsteady, and with {{x:N}} periods this test rarely gets below 0.05.

![Average rank of the eight forecasts](winner-ranks.png)

*Each dot is a model's average rank over the periods, so further left is better. Two models further apart than the black bar (the Nemenyi critical difference) differ by more than chance would explain.*

:::

### What the win depends on: where the history starts

For the first periods, the {{x:hist}} days of past sales reach back to 2014. In 2014 and early 2015 the data has months in which whole product families have very low recorded sales: {{x:n_gap}} of {{x:families}} families have at least one month below 60% of their usual month, and they make up {{x:gap_share}} of sales. The data cannot tell whether these months mean low demand or sales that were not recorded. I kept them as they are, because a model in a real company gets the data it gets.

Prophet reads the jump back to normal as strong growth and then forecasts far too much. Gradient boosting is not fooled. So I ran the whole year a second time with one change only: every history starts on 1 June 2015, after those months.

{{tab:history}}

- **Prophet recovers.** Its average error falls from {{m:P|WAPE|pct1}} to {{x:h_P}}. Gradient boosting hardly moves ({{m:G|WAPE|pct1}} to {{x:h_G}}).
- **With default settings there is now no single winner.** Prophet and gradient boosting cannot be told apart (chances: {{x:h_p3}}). Gradient boosting is ahead of Prophet in {{x:h_G_wins_P}} of {{x:N}} periods.
- **Tuned gradient boosting stays first, but only just** (chance {{x:h_GT_P}} against Prophet). Its settings were chosen on these periods, and Prophet was not tuned in this second run. So this is a lead, not a proof.

The large gap in the first run says how each model copes with these months in its history, not which one is more accurate in general. Gradient boosting held up, Prophet did not. On a history that starts after those months, Prophet matches gradient boosting.

> **💼 For managers and business teams:** Ask over how many periods a model was tested, whether those periods include your busiest season, and what happens to the model when the past data has gaps. A lead can come from the data rather than from the model.

:::fold ex Exercise 2

A colleague trains a model on 2015 to 2017, then reports its error on a random 20% of the same days. What is wrong, and how would you fix it?

**Answer.** Random days mix past and future: the model learns from a Wednesday and is tested on the Tuesday before it. Real forecasts never know the future. Train on days before a start date, test on the days after it, and repeat for many start dates.

:::

## Lesson 3. How big is the miss?

**In short.** MAE is the average miss, RMSE lets big misses count extra, MedAE is the typical miss. A big gap between RMSE and MAE means a few huge misses.

**MAE (mean absolute error).** Drop the plus and minus signs, then take the average miss. A: 30 ÷ 5 = **6**. B: **8**. C: **8**.

**MedAE (median absolute error).** Sort the misses without signs and take the middle one. A: 0, 0, 0, 0, 30, so **0**. B: **8**. C: 0, 10, 10, 10, 10, so **10**. The median ignores rare large misses completely.

**RMSE (root mean squared error).** Square each miss, take the average, then the square root. Squaring makes big misses count extra: 30 becomes 900, while 8 becomes only 64. A: √(900 ÷ 5) = **13.4**. B: **8**. C: √(400 ÷ 5) = **8.9**.

The same three forecasts, three different winners: A by MAE, A by MedAE, B by RMSE.

{{tab:size}}

Three things to notice:

- **Tuned gradient boosting has the lowest MAE over the year** ({{m:GT|MAE|u1}}, against {{m:T|MAE|u1}} for the TFT). The TFT is a little ahead on MedAE and RMSE, and the gaps are small. In the final test alone, Prophet has a smaller MAE ({{t:P|MAE|u1}}) than untuned gradient boosting ({{t:G|MAE|u1}}).
- **RMSE is far above MAE.** For gradient boosting it is {{x:ratio_rmse_G}} times MAE: a few very large misses, mostly on big sellers, sit among many small ones. For Prophet it is {{x:ratio_rmse_P}} times, because of its extreme periods.
- **MedAE is small, MAE is large.** Gradient boosting's typical series-day misses by {{m:G|MedAE|u1}} units, its average miss is {{m:G|MAE|u1}}. The average is pulled up by a few huge series.

- **Use MAE** when each unit of error costs about the same. **Use RMSE** when one large miss is much worse than several small ones. **Use MedAE** to describe a typical day, never alone.
- **Watch out:** all three are in units, so you cannot compare a product selling 5 a day with one selling 5,000.

:::fold ex Exercise 3

Forecast D misses by 0, 0, 0, 0 and 50 units. Compute its MAE, MedAE and RMSE. Which of A, B, C and D does each metric pick as worst?

**Answer.** MAE = 10, MedAE = 0, RMSE = √(2,500 ÷ 5) = 22.4. MAE: D is worst (10). MedAE: C is worst (10), and D looks perfect. RMSE: D is worst by far. Only RMSE warns you about D's disaster week.

:::

## Lesson 4. Do we lean too high or too low?

**In short.** Bias keeps the signs, so it shows a steady lean. Zero bias does not mean accurate.

**Bias.** Keep the plus and minus signs, add the misses, and divide by total sales. Positive means too much, negative means too little. A: +30. B: +40. C: **0**.

{{tab:bias}}

Over the year, {{x:bias_least}} leans least. Gradient boosting leans a little low ({{m:G|Bias|spct1}}), ETS leans low more ({{m:E|Bias|spct1}}), and Prophet leans far too high ({{m:P|Bias|spct1}}) because of its extreme periods. The bias also swings by several points from period to period: gradient boosting's spread is {{s:G|Bias|pct1}}. Compared on the size of the lean, gradient boosting against the weekday mean gives {{x:bias_v}}. One month is not enough to judge a lean.

- **Use it** to spot a steady lean, which fills a warehouse or empties a shelf.
- **Watch out:** zero bias does not mean an accurate forecast. C has zero bias and still misses by 10 in four weeks out of five. Always read bias next to an error metric.

:::fold ex Exercise 4

A model has a bias of −5% on fresh food. What will a store that orders exactly the forecast notice?

**Answer.** On average it orders 5% too little, so shelves run empty more often than they overflow. Bias does not say how often or by how much on a given day; an error metric does.

:::

## Lesson 5. The miss in percent

**In short.** Percent errors compare products of any size, but WAPE, MAPE, sMAPE and RMSLE weigh rows differently and can disagree. Always ask which one.

Percentages let you compare products of any size. But there are several ways to make one, and they disagree.

**WAPE (weighted absolute percentage error).** All missed units divided by all sold units: "we are off by so many units for every 100 we sell". Big sellers dominate.

**MAPE (mean absolute percentage error).** The percentage miss of each row (one store, family and day), averaged. Every row counts the same. Sell 1 and forecast 3: that row is 200% wrong. It cannot be computed when sales are zero, so here it uses only days with sales.

**sMAPE (symmetric MAPE).** Like MAPE, but divides by the average of forecast and actual. It is designed to stay between 0% and 200%. On a day with zero sales, any forecast above zero scores the maximum, 200%.

**RMSLE (root mean squared logarithmic error).** RMSE on a log scale, so it compares proportions instead of units. Small series matter much more than in RMSE, and zeros are fine. It is the official metric of the Kaggle competition this data comes from. These scores use other periods, so they are not leaderboard scores.

{{tab:percent}}

What the table shows:

- **WAPE and RMSLE:** tuned gradient boosting is best. On MAPE the TFT is best, by a small margin. On RMSLE the gaps are small: the logarithm shrinks Prophet's huge misses, and gradient boosting's lead over the weekday mean almost disappears. Verdict: {{x:rmsle_v}}.
- **sMAPE turns the order around:** {{x:smape_best}} is best and {{x:smape_last}} is worst. Why? Many rows have zero sales. A simple rule copies those zeros exactly and often scores 0% there. Gradient boosting almost always forecasts a small positive number, which sMAPE marks 200% wrong.

Notice also that the same gradient boosting forecast is {{m:G|WAPE|pct1}} wrong on WAPE and {{m:G|MAPE|pct1}} wrong on MAPE. When someone quotes a percentage error, ask which one.

- **Use WAPE** when total volume matters. **Use RMSLE** when small products should count too. **Use MAPE** only when no series is close to zero. **Avoid sMAPE** with many zero days.
- **Watch out:** MAPE favours forecasts that are too low. Forecast 0 for a sale of 10 and the row is 100% wrong. Forecast 30 and it is 200% wrong.

:::fold ex Exercise 5

A product sells 0 units on Monday and 100 on Tuesday. Forecast X says 1 and 100. Forecast Y says 0 and 90. Which one does sMAPE prefer, and which does WAPE prefer?

**Answer.** sMAPE: X scores 200% on Monday and 0% on Tuesday, an average of 100%. Y scores 0% and about 10.5%, an average of 5.3%. sMAPE prefers Y. WAPE: X misses 1 unit out of 100 (1%), Y misses 10 (10%). WAPE prefers X. One unit on a zero day decides sMAPE.

:::

## Lesson 6. Better than what?

**In short.** MASE and R² compare a model with a simple reference. A high R² can come from a forecast that does almost nothing.

Two metrics compare a model with a simple reference, so the score means something on its own.

**MASE (mean absolute scaled error).** Divide each series' MAE by the miss of a simple rule, "same weekday last week", measured on the 8 weeks before the forecast starts. Then average over the series. Below 1 means better than that rule; above 1, worse. Every series counts the same, whatever its size.

**R² (R squared).** How much better than always predicting the overall average? 1 is perfect, 0 is no better than the average, below 0 is worse.

{{tab:relative}}

**MASE:** {{x:mase_best}} is best, and untuned gradient boosting is also below 1 on average ({{m:G|MASE|d2}}). In the final test every model is above 1 (the lowest is {{x:mase_test_min}}). That is not a disaster: the reference rule forecasts 7 days ahead in calm weeks, while the models forecast up to 28 days ahead. Compare models within one period, not one period with another.

**R²:** gradient boosting scores {{m:G|R2|d3}}. That sounds excellent, until you check a forecast that does almost nothing: give each series one flat number, its average over the previous 28 days. No weekdays, no promotions, no model. It scores **{{x:flat_r2}}**. R² is high because stores and products differ hugely in size, and knowing the size already explains most of the variation. Prophet shows the other end: in its worst period R² falls to {{x:r2_P_min}}, far below zero, so its average over the year is {{m:P|R2|d1}}.

- **Use MASE** to compare across series of very different size. **Use R²** only as a quick check within one problem.
- **Watch out:** a high R² means little until you compare it with a simple baseline.

:::fold ex Exercise 6

A model's MASE is 0.75 for bread and 1.20 for seafood. What does that mean in plain words?

**Answer.** For bread, the model's average miss is 25% smaller than that of "same day last week". For seafood it is 20% larger, so for seafood the simple rule would have been better.

:::

## Lesson 7. Can we trust the range?

**In short.** A range is honest when an 80% range catches about 80% of the real values. Check that first (coverage), then compare ranges by pinball loss.

A good forecast also says how sure it is: "between 80 and 120 units". Five of the forecasts give a range that should contain the real value 80% of the time (an 80% prediction interval): the lower edge is **P10** (sales should be below it only 10% of the time) and the upper edge is **P90**.

**Coverage.** How often the real value really falls inside. Days with zero sales are left out, because a range starting at zero catches them too easily.

**Width.** How wide the range is on average. Narrow is useful, as long as coverage holds.

**Pinball loss (quantile loss).** Scores one edge. For P90, each unit of sales above the edge costs 9 times as much as each unit of empty space below it. That rewards an edge that is high enough, but not needlessly high.

**Interval score.** Scores the whole range at once: its width, plus a penalty of 10 times every unit by which the real value falls outside. Narrow and honest wins.

All ranges are scored on all {{x:N}} periods. Gradient boosting's range comes from two extra models, one trained for the lower edge and one for the upper edge.

{{tab:ranges}}

No range is exactly honest. Prophet's catches {{m:P|coverage_sold|pct1}} of real sales, so it is too narrow. Gradient boosting's catches {{m:G|coverage_sold|pct1}} and ETS's {{m:E|coverage_sold|pct1}}, so both are too wide. The TFT's range catches {{m:T|coverage_sold|pct1}}, so it is too narrow as well, though less than Prophet's. Among the four default models with a range, {{x:cov_closest_def}} is closest to 80%; among all {{x:n_ranges}} forecasts with a range, {{x:cov_closest}} is. Over the year gradient boosting's upper edge is far better ({{m:G|pinball90|u1}} against {{m:P|pinball90|u1}} for Prophet and {{m:E|pinball90|u1}} for ETS). In the final test alone, Prophet and gradient boosting are level on the upper edge ({{t:P|pinball90|u1}} and {{t:G|pinball90|u1}}). ETS has the highest coverage and still a poor pinball loss: it covers the truth only because its range is very wide.

- **Use coverage** to check whether a range is honest. **Use pinball loss or the interval score** to compare ranges.
- **Watch out:** coverage alone is easy to cheat. "Between zero and a million" is almost always right and never useful.

:::fold ex Exercise 7

The P90 edge is 120. Sales are 150 on one day and 100 on another. Compute the pinball loss of each day.

**Answer.** Sales above the edge: 0.9 × (150 − 120) = 27. Sales below: 0.1 × (120 − 100) = 2. Being 30 too low costs far more than being 20 too high, as a 90% edge should.

:::

## Lesson 8. From a number to yes or no

**In short.** The second target: a yes/no answer. Count the four outcomes (the confusion matrix); every yes/no metric is built from them. Accuracy is easy to fool when the event is rare.

The forecasts so far predict a number. That is called **regression**. But some decisions need a yes or no: *should we send extra staff and stock?* Predicting yes or no is called **classification**.

You can turn one into the other by drawing a line:

1. Take the usual sales for that weekday: 100 units.
2. Draw a line 20% higher: 120 units. Anything on or above it is a **surge**.
3. The model forecasts 130, above the line: "yes, expect a surge".
4. The store sells 125, also above the line: the alarm was right.

Here "usual" is the average of that weekday in the four weeks before the forecast starts, and only series selling at least 10 units a day count. About one case in five is a surge: {{x:surges}} of {{x:surge_rows}} cases over the {{x:N}} periods ({{x:surge_share}}), {{x:test_surges}} of {{x:test_surge_rows}} in the final test.

Every case ends in one of four ways. Together they form the **confusion matrix**:

{{tab:confusion}}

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

*Each square is 1 case in 100. Left: of 100 real surges, how many got an alarm (recall). Right: of 100 alarms, how many were real surges (precision). Average of the periods ± spread.*

The table compares five ways of answering. The classifier is explained in lesson 10. "At 50%" and "at 33%" are the chance from which it raises an alarm.

{{tab:yesno}}

Look at accuracy first. Someone who always says "no surge" scores {{x:lazy}}, about as much as Prophet, without catching a single surge. When the event you care about is uncommon, accuracy mostly rewards you for ignoring it. Balanced accuracy and MCC expose this: the lazy answer scores 50% and 0.

Then look at the classifier at 50%: the best accuracy and precision, but it catches only {{x:cls_rec50}} of the surges. Move its cut-off to 33% and it catches {{x:cls_rec33}}, with the best F1 and MCC. Same model, different cut-off, different winner.

- **Use precision** when a false alarm is expensive. **Use recall** when a missed event is expensive. **Use MCC or balanced accuracy** for one fair number when the event is rare.
- **Watch out:** never quote precision without recall. You can reach 100% recall by raising the alarm every time.

:::fold ex Exercise 8

From the confusion matrix above, compute Prophet's precision and recall yourself.

**Answer.** Precision = TP ÷ (TP + FP) and recall = TP ÷ (TP + FN). Averaged over the periods, about {{x:prec_P}} of Prophet's alarms are real, and it catches about {{x:rec_P}} of the surges. Your pooled numbers will be close to these.

:::

## Lesson 9. Ranking without a cut-off

**In short.** ROC-AUC and PR-AUC judge how well a model sorts surges above normal days, before any cut-off is chosen.

Every metric in lesson 8 depends on where you draw the line. Two metrics judge the model before you choose one, by how well it **ranks** cases: real surges should come out on top.

To rank, each model needs a score. For the sales models it is the forecast divided by usual sales. For the classifier it is its probability of a surge.

**ROC-AUC (area under the ROC curve).** Pick one surge and one normal case at random. How often does the model rank the surge higher? 0.5 is guessing, 1 is perfect.

**PR-AUC (area under the precision-recall curve, also called average precision).** The average precision you get as you lower the line step by step. Guessing scores the share of surges, here about {{x:pr_guess}}. It focuses on the rare cases you care about, so it is stricter than ROC-AUC when events are rare.

{{tab:ranking}}

The classifier ranks best by both. It also has the best ROC-AUC in {{x:cls_auc_wins}} of the {{x:N}} periods and in the final test:

{{tab:auc_periods}}

Note that both ranking metrics are the same for the classifier at 50% and at 33%: the cut-off does not change the ranking. And the classifier sees newer sales than the sales models (lesson 10), so this is not a fair race between model types.

- **Use ROC-AUC or PR-AUC** to compare models before the cut-off is chosen. Prefer PR-AUC when the event is rare.
- **Watch out:** a good ranking does not tell you where to cut. Lesson 11 does that with money.

:::fold ex Exercise 9

A fraud model has ROC-AUC 0.95, but only 1 transaction in 1,000 is fraud. Why can PR-AUC still be low?

**Answer.** ROC-AUC compares fraud with the huge number of normal cases, and ranking 95% of those below the fraud sounds good. But 5% of a million normal cases is 50,000 false alarms around 1,000 frauds, so precision is low at every line. PR-AUC shows that; ROC-AUC hides it.

:::

## Lesson 10. Can we trust the probability?

**In short.** A classifier gives a chance, not a yes or no. Check that its chances match reality (calibration) before you use them to decide.

Drawing a line through a sales forecast is the quick way to answer yes or no. The direct way is a **classifier**: a model that learns from past cases marked "surge" or "no surge". Here it is a gradient boosting classifier trained on {{x:train_rows}} past cases. For each period it is trained again, only on earlier days. It does not answer yes or no. It gives a probability, such as "35% chance of a surge".

The recipe is the same for almost any yes/no problem:

| Step | In general | In this study |
|---|---|---|
| 1. Ask a question someone will act on | Will this customer leave? Will this machine fail? | Will this product family surge in this store on this day? |
| 2. Mark past cases yes or no | Use one clear rule | Yes = at least 20% above usual sales |
| 3. Collect the inputs | Only what you know at decision time | Past sales, weekday, payday, holidays, promotion plan |
| 4. Train a model that gives a probability | Start simple (logistic regression), then try trees | Gradient boosting classifier |
| 5. Test on cases it has not seen | For data over time: train on the past, test on later days | The same rolling periods and the same final test |
| 6. Check the probabilities | Of the cases given 25%, about 25% should happen | See the calibration table below |
| 7. Choose the cut-off from the costs | Act when the expected gain is above the expected cost | Lesson 11 |

A probability is only useful if it is honest. Three ways to check:

**Calibration.** Group the cases by the chance the model gave them. In each group, compare the average chance with how often the event really happened.

{{tab:calibration}}

Close in every group: when the classifier says about a quarter, about a quarter of those cases really surge.

**Brier score.** The average of (probability − outcome)², where the outcome is 1 for a surge and 0 otherwise. 0 is perfect. It is RMSE for probabilities, without the root.

**Log loss (cross-entropy).** Punishes confident mistakes hard: saying 99% for something that does not happen costs far more than saying 60%. 0 is perfect. Most classifiers are trained to make this small.

Both need a reference. The honest lazy answer is to give every case the same chance, the share of surges (the base rate):

{{tab:probability}}

The classifier beats the lazy answer on both, over the year and in the final test.

- **Use calibration** before you turn a probability into a decision. **Use Brier score** to compare probability models in plain terms. **Use log loss** when confident mistakes are especially costly.
- **Watch out:** a model can rank well (high AUC) and still give wrong probabilities. Then the cost rule in the next lesson picks the wrong cut-off.

:::fold ex Exercise 10

Model P says 90% for an event that does not happen. Model Q says 60%. Compute each one's Brier score for that case.

**Answer.** P: (0.9 − 0)² = 0.81. Q: (0.6 − 0)² = 0.36. The overconfident model pays more than twice as much.

:::

## Lesson 11. Is the alarm worth money?

**In short.** The third target enters: give each outcome a price, and net gain compares every model and every cut-off. The best cut-off follows from the prices, not from accuracy.

Give each outcome a price, and one formula compares every model and every cut-off:

**Net gain = true positives × gain − false positives × cost**

The data has no prices, so these are invented: acting on a real surge earns **€20** (extra profit, after paying for the action). Acting on a false alarm costs **€5, €10 or €20**, three guesses from cheap to expensive. Missed surges and correct "no" answers count as zero, because never acting is the starting point: net gain = caught surges × €20 − false alarms × the false-alarm price. If you give them a cost, do not also count that avoided loss as a gain, or you count the same money twice.

**When is an alarm worth it?** When the chance of a surge is higher than

**cost ÷ (cost + gain)**

With €10 and €20 that is 10 ÷ 30 = **33%**, not 50%. Per 28 days, average of the {{x:N}} periods, final test in brackets:

- Cut-off 50%: {{x:net50}} ({{x:net50_t}})
- Cut-off 33%: **{{x:net33}}** ({{x:net33_t}})

At 33%, about {{x:false33}} of the alarms are false, and it still earns about {{x:gain33}} more. The more accurate cut-off was not the more profitable one. This is a check, not a discovery: with these prices the 33% cut-off has to win.

**Finding the best cut-off by search.** Try every cut-off on the periods, compute the net gain each time, and draw the curve. The peak is the best cut-off for that price. Then use it on the final test, to see what it earns on days that did not help choose it.

![Net gain at every cut-off, with the best one marked](metrics-threshold.png)

For the classifier, the formula lands close to the peak: the peaks are at {{x:cut5}}, {{x:cut10}} and {{x:cut20}}, against 20%, 33% and 50% from the formula. The formula works because the probabilities are calibrated (lesson 10). A sales forecast is not a probability, so for the sales models you have to search for the line.

Each model with its best cut-off found by search, per 28 days, final test in brackets. For the classifier this search lands near, not exactly on, the 33% formula, so its €10 figure differs slightly from the one above:

{{tab:money}}

![Net gain for three prices of a false alarm](metrics-net.png)

The classifier earns the most on average at the two lower prices. At the highest price the TFT is slightly ahead ({{x:tft_net}}), so the classifier's lead is not safe there. Its lead at the €10 price holds in most periods, not all:

{{tab:net_periods}}

:::fold ds 🔬 How much does choosing the cut-off on the same periods flatter it?

The best cut-offs above were chosen on the same periods they are scored on (in-sample). Choosing the cut-off for each period only from the periods before it (walk-forward) earned {{x:wf_net}} per 28 days at the €10 price, against {{x:wf_in}} for the in-sample choice over the same periods. So the flattery here is small.

:::

- **Use net gain** to choose the cut-off and to decide whether an alarm is worth having at all.
- **Watch out:** never choose the cut-off on the final test. And net gain is only as good as your prices. Try a low, a middle and a high guess before you trust the answer.

> **💼 For managers and business teams:** Judge an alarm by the money it earns, not by how often it is right. Give the data team your best guess of the two prices, even a rough one, and let the cut-off follow from them.

:::fold ex Exercise 11

A false alarm costs €30 and a correct alarm gains €10. From what probability should you act? What does that tell you about the alarm?

**Answer.** 30 ÷ (30 + 10) = 75%. Act only when a surge is very likely. Few cases will pass, so the alarm will rarely ring, and it may not be worth building at all.

:::

## Lesson 12. What does a wrong quantity cost?

**In short.** For an order, a forecast that is too high means leftovers and one that is too low means empty shelves. Over the year one model is cheaper at any price; one month alone can say the opposite.

The same thinking works for the quantity itself. For fresh food, a forecast that is too high means leftovers, and one that is too low means empty shelves. Suppose a store orders exactly what the model forecasts:

{{tab:fresh}}

Over the year, gradient boosting has {{m:G|fresh_over|per100}} too many and {{m:G|fresh_short|per100}} too few per 100 fresh units sold. The weekday mean is close behind ({{m:W|fresh_over|per100}} and {{m:W|fresh_short|per100}}). Prophet is far worse on both sides, because fresh produce is one of the families with very low months in its history (lesson 2). So over the year, with this history, gradient boosting is cheaper than Prophet whatever the prices are. The TFT has {{m:T|fresh_over|per100}} too many and {{m:T|fresh_short|per100}} too few, close to gradient boosting.

The final test alone tells a different story. There Prophet is cheaper until a missing unit costs more than about **{{x:break_even}} times** a leftover one, and gradient boosting is cheaper beyond that.

![The cost comparison over the year and in the final test](metrics-cost.png)

The final test is the only period here whose history starts after the low months. So the careful reading is: with that kind of history, the cheaper model depends on your prices; with the full {{x:hist}}-day history, gradient boosting is cheaper at any price. That is why you compare on many periods, and why you check what the history contains.

The next step goes further: **do not order the middle forecast at all.** If a missing unit costs 4 times a leftover one, order the level that sales stay below 4 ÷ (4 + 1) = 80% of the time. That level is the P80 of a range, and pinball loss at 80% (lesson 7) is exactly this money cost. A model can even be trained on that loss directly. That is the next lesson.

:::fold ex Exercise 12

A missing unit of bread costs €1 in lost profit; a leftover loaf costs €3, because it is thrown away. Which level should the bakery order?

**Answer.** 1 ÷ (1 + 3) = 25%: the level sales stay below only a quarter of the time, well under the middle forecast. Leftovers are the expensive mistake, so order low.

:::

## Lesson 13. Order by the cost, not the middle

**In short.** The textbook order level (the newsvendor rule) beat ordering the middle forecast clearly only for the well-tuned model. It never clearly beat the simple correction planners already use: one flat markup.

Lesson 12 ended with an idea: if a shortage and a leftover cost different amounts, the best order is not the middle forecast. It is one level of the range, the **cost level**:

**cost level = shortage cost ÷ (shortage cost + leftover cost)**

This is the **critical ratio** of the classic *newsvendor problem* (how many newspapers to stock when unsold ones are worthless). The level is the share of days on which sales stay below your order. Worked numbers: a shortage costs €0.30 and a leftover €0.70, so the level is 0.30 ÷ 1.00 = **30%**, an order below the middle. A leftover costs only €0.05, so the level is 0.30 ÷ 0.35 = **86%**, an order well above it.

The matching score is the **pinball loss** of lesson 7, with the level as its edge. So a model can be **trained on cost**: gradient boosting with quantile loss at 30% learns to forecast that level directly, instead of the middle.

The data has no prices, so the costs per unit are assumptions, in three scenarios:

{{tab:cost_prices}}

The cost claim covers **fresh food only**, at the middle prices ({{x:shortage}} per missing unit, {{x:leftover}} per leftover, cost level {{x:level}}). There a leftover really is lost after one period, which is what the rule assumes. Long-lasting goods are sold on later days, so a one-period cost would overstate both their cost and the saving.

The cost level gets two opponents:

- **The middle forecast**, a weak opponent: few planners order exactly the middle.
- **A flat markup**, the fair opponent: the middle forecast plus or minus one fixed percentage, as many planners do by hand. For each period the markup is tuned on the other periods, later ones included, which gives it a small advantage.

Order cost per 28 days for all stores and fresh families, best in bold:

{{tab:cost_table}}

And the paired comparisons, with the same rule as everywhere in this course:

{{tab:cost_pairs}}

What the tables show:

- **Tuned gradient boosting:** the cost level is {{x:t_saving}} cheaper than the middle forecast, cheaper in {{x:t_wins}} of {{x:N}} periods. Verdict: {{x:t_mid_v}}. Against the markup: {{x:t_mk_v}}.
- **Untuned gradient boosting:** the cost level is {{x:g_dearer}} dearer than the middle forecast on average. Verdict: {{x:g_mid_v}}. Against the markup: {{x:g_mk_v}}. The markup itself is {{x:g_markup_saving}} cheaper than the middle forecast. Verdict: {{x:g_markup_v}}.
- **The TFT:** {{x:cost_tft}}.
- **The model matters more than the rule over this year:** at the cost level, gradient boosting is {{x:models_level}} cheaper than Prophet. But the final test points the other way, as in lesson 12.

**Why the textbook rule did not clearly win.** In theory the cost level is the best order. In practice it needs a model that is right about one edge of the range, and an edge is harder to learn than the middle. Over the year, sales stayed at or below the untuned 30% order on {{x:level_cv}} of fresh days with sales, close to the aim; in the final test on {{x:level_test}}. {{x:curve_sentence}}. The tuned model's edge was steadier, and there the cost level clearly beat the middle forecast.

:::fold plain Order cost in each of the periods

{{tab:cost_periods}}

:::

:::fold ds 🔬 The whole cost picture in one chart

![The cost gap between models and between ordering rules](metrics-headline.png)

*Dot = how much cheaper the first option is (average of the periods), line = its 90% range from the paired bootstrap. The grey band is ±2%, too small to change a rule.*

:::

> **💼 For managers and business teams:** When waste and empty shelves cost different amounts, do not simply order the middle forecast. But before you switch to the textbook rule, test it for a full year against the simple markup your planners already use.

:::fold ex Exercise 13

A shop loses €2 profit on each missing unit, and a leftover unit costs €6. Which level should it order, and would the middle forecast be too high or too low for it?

**Answer.** 2 ÷ (2 + 6) = 25%. The middle forecast (50%) is too high: leftovers are the expensive mistake, so order lower.

:::

## Lesson 14. How to choose your metrics

**In short.** Start from the decision. Pick an error number, a yes/no score or a business cost to match it, then test the direct way against the simple way.

Back to the red thread: train and judge by an error number, a yes/no score, or a business cost?

| Target | Trained for the target | Simple opponent | What happened here |
|---|---|---|---|
| **An error number** (lessons 3 to 7) | gradient boosting, the TFT and Prophet, trained for a small error | the weekday mean, not trained at all | No single winner: tuned gradient boosting ({{m:GT|WAPE|pct1}}) and the untuned TFT ({{m:T|WAPE|pct1}}) cannot be separated, and both beat the weekday mean ({{m:W|WAPE|pct1}}). With a history that starts after the low months, Prophet ({{x:h_P}}) matches gradient boosting ({{x:h_G}}) at default settings. The result depends on the data. |
| **A yes/no score** (lessons 8 to 11) | a classifier trained on "surge or not" | the two sales forecasts with a surge line | The classifier sorts surges best in {{x:cls_auc_wins}} of {{x:N}} periods and earns most at the two lower prices, with the TFT level at the highest ({{x:net33}} per 28 days at the €10 price with the 33% cut-off from the formula). It also sees newer sales, so the race is not fully fair. |
| **A business cost** (lessons 12 and 13) | gradient boosting trained for the cost level | the middle forecast, alone or with one flat markup | Clearly cheaper than the middle forecast only for the tuned model ({{x:t_saving}} cheaper; untuned: {{x:g_dearer}} dearer, no clear winner). Never clearly cheaper than the flat markup. |

Training for the decision helped for the alarm. For the order it helped only with a well-tuned model, and a simple correction of the error-trained forecast did as well. So choose the target from the decision, and then test the direct way against the simple way.

The order that works:

1. Write down the decision.
2. Write down what each kind of mistake costs.
3. Pick the metric that weighs mistakes the same way.
4. Compare with a simple baseline.
5. Compare models on many rolling periods, in pairs, with a rule for the winner written before you look.
6. Check the choice once on a final test.
7. Then try to break your own result: change one design choice, such as where the history starts, and see if the answer holds.

"RMSE, because it is the standard" is not a reason. A good set is often small: one for size, one for direction, one for cost. For a store, that could be WAPE, bias and pinball loss at the cost level.

> **💼 For managers and business teams:** Ask "what does each kind of mistake cost us?" before asking "which model is best?". Then ask over how many months the model was tested, and what happens when the past data is not clean.

:::fold ex Exercise 14

You forecast calls to a support centre, to plan staff. Too few staff means long waits and lost customers. Too many means paid idle time. Pick three metrics and say why.

**Answer.** One possible set. WAPE, for the overall size of the miss in calls. Bias, to see whether you lean towards under-staffing. Pinball loss at a high level such as P80, because a shortage costs more than idle time. Then check them on many past periods, not one.

:::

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

- **The data decides part of the result.** With one start of the training history Prophet breaks down, with another it matches gradient boosting (lesson 2). The low months are part of the data; I kept them and show both runs.
- **The rule for the winner was written after a first look at the scores** (post-hoc). A rule written in advance would be stronger. With the rule as it stands, no single winner is named: tuned gradient boosting and the TFT cannot be separated. A rule written in advance, and a tuned TFT, are still open.
- **{{x:N}} periods are still few**, and neighbouring periods share most of their training days. The chances in this course are probably a little too sure.
- **The TFT was not tuned, and it did not get the second run.** It ran with default settings only, and with the {{x:hist}}-day history only, not the history from June 2015. It takes far longer to train (about {{x:tft_hours}} hours for the {{x:N}} periods, against about {{x:gb_minutes}} minutes for gradient boosting). Its 80% range is too narrow (lesson 7).
- **Tuning was judged on the same periods that chose the settings**, and the two models did not get equal tuning effort. The final test is the fair number for the tuned models, and it is one period.
- **The final test is one period, and I had seen it before** while developing the first version of this study. No model was trained on the days it was scored on. Treat all scores as practice tests, not a final exam.
- **Sales are not demand.** If a shelf was empty, we do not see what customers wanted, so shortages are under-counted.
- **All models were given the real promotion calendar** for all 28 days. A store would usually know only part of it in advance.
- **All prices are invented** and equal for every product. The euro results show the method, not real profit. The order costs treat every period on its own (no carryover), which is why the cost claim covers fresh food only.
- **The 20% surge line, the 10-unit minimum and the 56-day rule for new stores are my choices.** Other limits would give other numbers.
- **The classifier sees the latest four weeks of sales**, which the gradient boosting sales model does not. Part of its lead may come from that.
- **The cut-offs and markups were chosen with hindsight**, on the same periods they are scored on. Lesson 11 shows the size of this for the cut-off.

## Appendix: every number, period by period

Each model's metrics in each period, then the average ± spread, then the final test. Yes/no metrics of the sales models use the line at +20%.

{{tab:appendix}}

The study, all the code and an interactive explorer: [github.com/S-Moha-M-Kashani/{{name}}]({{repo}}). Data: [Kaggle, Store Sales – Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data) (Corporación Favorita).
