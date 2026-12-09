# Beyond Accuracy: Evaluating Forecasting Models for Business Decisions

*15 metrics, rolling cross-validation and the cost of each mistake, tested on 1,782 real retail series*

**Abstract.** A forecast that fits the data well is not automatically the forecast that helps a business. This article takes daily grocery sales from 54 stores in Ecuador (1,782 series, each forecast 28 days ahead) and judges two models with 15 metrics: for predicting a number, a range, a yes or no, and finally a cost in euros. The winner changes with the metric. For every comparison it also asks a question most reports skip: is the gap larger than the noise? The result, with a reliability verdict for each comparison: the model choice matters less than choosing the metric that matches the decision.

Parts: the fair test (1–2) · metrics from numbers to decisions (3–6) · summary and recipe (7–10).

**Who this is for.** Data scientists who pick metrics, analytics and BI people who report them, supply-chain and category managers who act on forecasts, and students who are learning evaluation.

**Signs used in this article.** 📘 Theory · 🛠 Practice (this study) · 💡 Tip · ⚠️ Watch out

## 📘 1. Start here: three forecasts

Which forecast is best? Try it on a tiny example. Three people forecast the same product for five weeks. Here is how far off each one was, in units. Plus means too high, minus means too low.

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

I used this example with my data science students. Here the same idea is applied to real data: daily grocery sales in 54 stores in Ecuador, split into 33 product families. That makes 1,782 series (one per store and family), each forecast 28 days ahead.

I compare two models: **Prophet** (one model per series) and **gradient boosting** (one model shared by all series). As a baseline I use a rule a store manager could apply, the **weekday average**: the forecast for the coming Mondays is the average of the last four Mondays.

> **💡 Focus: evaluation, not model tuning.** This article is about how to judge forecasts, not how to make the models better. Prophet and gradient boosting are the test subjects. The same checks work for any model, including a better-tuned one.

The chart shows the result in one picture: the winner changes with the metric. The rest of the article explains why. A third model, a yes/no classifier, comes in section 5.

![Which model wins on each metric](metrics-winners.png)

*Only the recall lead is reliable. All other gaps are within the noise, so in another period the order could flip.*

Every score in this article comes from days the model had not seen when it was trained. The next section explains how.

In a hurry? Jump to [the metrics at a glance](#the-metrics-at-a-glance), one reference table for each type of prediction.

## 📘 2. How to compare models fairly

How do we know one model is really better than another? A model can look good on one lucky month, so test it on several. This is called **cross-validation**.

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
| Cross-validation, average ± spread | 15.5% ± 1.3% | **12.7% ± 1.0%** | 13.4% ± 1.9% |
| Final test, from 19 July | 16.5% | **13.8%** | 14.3% |

Prophet wins overall, but not every time. If I had looked only at the June period, I would have picked the other model. Each model's score moves by one to two points from period to period, so a gap of under a point is not worth much. The next box turns that feeling into a rule.

> **📘 Theory: how to read a difference**
>
> Compare two models A and B on the three cross-validation periods. Each has an average and a spread (±, one standard deviation) over the periods. The **gap** is average A − average B, and its **±** is √((± of A)² + (± of B)²). Example (WAPE): 13.4 ± 1.9 against 12.7 ± 1.0 gives a gap of 0.7 ± 2.1. This is error propagation. (Treating the two scores as independent is cautious, because a hard month hurts both models.)
>
> - Gap at least twice its ±: **reliable**.
> - Gap between one and two times its ±: **a hint, not proof**.
> - Gap smaller than its ±: **not reliable (within the noise)**, meaning no bigger than the usual swing from period to period.
>
> The **paired check** looks at the gap in each period and counts how many of the 3 periods the winner wins. With only 3 periods, even 3 of 3 is suggestive, not proof.
>
> [How cross-validation and error propagation work, on the slides](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html#error-propagation) · [Cross-validation](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html#cv)

One store opened on 20 April 2017, just before the first period. No model can learn a store from a few days, so a store only counts once it has sold for 56 days before a period starts. That rule is the same for every model.

> **🛠 How to read the numbers:** the first number is the cross-validation average over the three periods, ± how much it moves from period to period (the standard deviation). In the charts, the bar is the average, the whisker is ± one standard deviation, and a hollow circle is the final test.

## 📘 3. Predicting a number

So far we compared models with one metric (WAPE). Section 3 asks: when we forecast a number, how far off are we, in which direction, and in which kind of unit? Seven metrics answer different versions of this question. The three forecasts from the start serve as the example.

Slides: [this part on the slide deck](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html#study-number)

### 📘 3.1 MAE

MAE (mean absolute error) ignores the plus and minus signs, then takes the average miss. For forecast A that is 30 ÷ 5 = 6 units.

{{c:mae}}

> **🛠 What this study teaches:** Prophet misses by about 62 units per store, product family and day, gradient boosting by 65. Prophet wins 2 of 3 periods, but the gap is within the noise.
>
> **📘 What this metric teaches in general:** use MAE when each unit of error costs about the same. It is easy to say out loud: "on average we miss by 62 units".
>
> **⚠️ Watch out:** MAE is in units, so you cannot compare a product selling 5 a day with one selling 5,000.

### 📘 3.2 RMSE

RMSE (root mean squared error) squares each miss, takes the average, then the square root. Squaring makes big misses count extra: 30 becomes 900, while 8 becomes only 64. So A scores 13.4 and B scores 8.

{{c:rmse}}

> **🛠 What this study teaches:** Prophet wins all 3 periods (240 against 271), but the gap is within the noise. RMSE is almost four times MAE: a few very large misses, mostly on big sellers, sit among many small ones.
>
> **📘 What this metric teaches in general:** use RMSE when one large miss is much worse than several small ones. A big gap between RMSE and MAE means a few extreme misses.
>
> **⚠️ Watch out:** RMSE is in units too, and a handful of big sellers can decide it on their own.

### 📘 3.3 Bias

Do we lean too high or too low? Bias keeps the plus and minus signs, adds up the misses and divides by total sales. Positive means you forecast too much. Negative means too little.

{{c:bias}}

> **🛠 What this study teaches:** one month is not enough to judge a lean: gradient boosting has the smallest bias in the final test but the largest in cross-validation.
>
> **📘 What this metric teaches in general:** bias spots a steady lean, which fills a warehouse or empties a shelf. The paired check here compares the size of the lean, ignoring the sign.
>
> **⚠️ Watch out:** a bias of zero does not mean an accurate forecast. C has zero bias and still misses by 10 in four weeks out of five. Always read bias next to an error metric.

### 📘 3.4 WAPE

WAPE (weighted absolute percentage error) divides all missed units by all sold units. "We are off by 14 units for every 100 we sell." Big sellers dominate.

{{c:wape}}

> **🛠 What this study teaches:** Prophet is off by about 13 units for every 100 sold, gradient boosting by 13.4. Prophet wins 2 of 3 periods, within the noise.
>
> **📘 What this metric teaches in general:** use WAPE when total volume matters. It reads like plain business language: "we miss 13 of every 100 units".
>
> **⚠️ Watch out:** big sellers dominate it. A small product can be badly wrong without moving WAPE.

### 📘 3.5 MAPE

MAPE (mean absolute percentage error) works out the percentage miss for each row, then averages them. Every row counts the same, however small. Sell 1 and forecast 3, and that row is 200% wrong.

{{c:mape}}

> **🛠 What this study teaches:** the same Prophet forecast is 13% wrong on WAPE and 37% wrong on MAPE, because small rows now count as much as big ones. The ranking even flips: gradient boosting is slightly better here, within the noise.
>
> **📘 What this metric teaches in general:** use MAPE only when no series is close to zero.
>
> **⚠️ Watch out:** when someone quotes a percentage error, ask which one.

### 📘 3.6 RMSLE

RMSLE (root mean squared logarithmic error) is like RMSE, but on a logarithmic scale, so it compares proportions instead of units. Small sellers matter much more than in RMSE. It also handles days with zero sales, which MAPE cannot. RMSLE is the official metric of the Kaggle competition this data comes from. My scores use a different test period, so they are not leaderboard scores.

{{c:rmsle}}

> **🛠 What this study teaches:** gradient boosting is slightly better (0.421 against 0.442), just as on MAPE: once small sellers count, the ranking flips. The gap is within the noise.
>
> **📘 What this metric teaches in general:** use RMSLE when small products should count too, or when many days have zero sales.
>
> **⚠️ Watch out:** 0.42 has no everyday meaning, so it is hard to explain to a manager. Report it next to WAPE.

### 📘 3.7 R²

R² (R squared) asks: how much better is the model than always predicting the overall average? 1 is perfect, 0 is no better than the average, and below 0 is worse.

Both models score about 0.97. That sounds excellent, until you check a forecast that does almost nothing: give each series one flat number, its average over the previous 28 days. No weekdays, no promotions, no model. It scores **0.902**.

{{c:r2}}

> **🛠 What this study teaches:** R² is high because stores and products differ hugely in size, and knowing the size already explains most of the variation.
>
> **📘 What this metric teaches in general:** it is a quick check within one problem, nothing more.
>
> **⚠️ Watch out:** a high score means little until you compare it with a simple baseline. This holds for every metric in this article.

![Predicting a number: three models, six metrics](metrics-cmp-number.png)

> **🛠 A deep-learning challenger.** I also tried a Temporal Fusion Transformer (a neural network built for forecasting many series). It did not add value over Prophet, so I set it aside.

## 📘 4. Predicting a range

So far each forecast was a single number. Section 4 asks: can we trust the range around it? A good forecast also says how sure it is: "between 80 and 120 units". Both models come with a range that should contain the real value 80% of the time.

Slides: [this part on the slide deck](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html#study-range)

### 📘 4.1 Coverage

Coverage counts how often the range really contains the actual value. I leave out days with zero sales here, because a range that starts at zero catches them too easily.

These scores are from the final test only, so they carry no ± and no verdict is possible. Gradient boosting's ranges are built from its own cross-validation errors, so scoring them on those same days would not be fair.

![Coverage: final test only](metrics-cmp-coverage.png)

> **🛠 What this study teaches:** gradient boosting's range catches 80.2% of real sales, almost exactly the 80% it promises. Prophet's catches 75.0%, so its range is a little too narrow.
>
> **📘 What this metric teaches in general:** use coverage to check whether a range is honest: an 80% range should catch about 80%.
>
> **⚠️ Watch out:** coverage alone is easy to cheat. "Between zero and a million" is almost always right and never useful.

### 📘 4.2 Pinball loss

Pinball loss scores one edge of the range. For the upper edge (P90, the 90% quantile: the level sales should stay below 90% of the time), each unit of sales above the edge costs nine times as much as each unit of empty space below it. That rewards an edge that is high enough, but not needlessly high.

![Pinball loss: final test only](metrics-cmp-pinball.png)

> **🛠 What this study teaches:** here Prophet wins (20.6 against 23.1), even though its coverage was worse. Pinball loss is in units, so big sellers dominate it, and for those Prophet's ranges are narrower and its forecasts closer. The two range scores can disagree.
>
> **📘 What this metric teaches in general:** use pinball loss to compare ranges once you know they are honest.
>
> **⚠️ Watch out:** like MAE, it is in units, so it cannot compare a small product with a big one.

## 📘 5. Predicting yes or no

So far the models predicted numbers and ranges. Section 5 asks: can we also answer a yes or no question, such as "will demand surge?"

Slides: [this part on the slide deck](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html#study-yes-no)

### 📘 5.1 Confusion matrix

How do we score a yes/no answer? Both models predict a number. In data science that is called **regression**. But some decisions need a yes or a no: *should we send extra staff and stock?* Predicting yes or no is called **classification**.

You can turn a number forecast into a yes/no answer by drawing a **surge line**:

1. Take the usual sales for that weekday: 100 units (the weekday average from the start of the article).
2. Draw the surge line 20% higher: 120 units. Anything on or above it is a **surge**.
3. The model forecasts 130. That is above the surge line, so the answer is "yes, expect a surge".
4. The store really sells 125. Also above the surge line, so the alarm was right.

Every case now ends in one of four ways. Counting them is the **confusion matrix**:

- **True positive (TP):** alarm, and the surge came.
- **False positive (FP):** alarm, but no surge. A false alarm.
- **False negative (FN):** no alarm, but the surge came. A missed surge.
- **True negative (TN):** no alarm, no surge.

**📘 Each of the four cells can carry a price.** A missed surge costs money just like a false alarm. Section 5.8 puts those prices in a table.

**What you gain.** The answer leads straight to an action. Errors that do not change the decision stop counting: 130 instead of 125 is fine. And you can put a price on each of the four outcomes.

**What you lose.** Size. A forecast of 121 and one of 300 both become "yes". So keep the sales forecast for deciding *how much* to order, and use the yes/no answer for deciding *whether to act*.

In this study, "usual" is the average for that weekday in the four weeks before the forecast starts. I only looked at series selling at least 10 units a day. About one case in five was a surge.

![Alarms and surges, per 100](metrics-alarms.png)

Each of the next five metrics reads these four outcomes in a different way.

### 📘 5.2 Accuracy

The share of all answers that are right, alarms and non-alarms together.

{{c:acc}}

> **🛠 What this study teaches:** gradient boosting is right 80.7% of the time, Prophet 79.4%. But someone who always says "no surge" also scores 79.4%, without catching a single surge.
>
> **📘 What this metric teaches in general:** accuracy works when both answers are about equally common.
>
> **⚠️ Watch out:** when the event you care about is uncommon, accuracy mostly rewards you for ignoring it.

### 📘 5.3 Precision

Of all alarms, how many were real surges? TP ÷ (TP + FP).

{{c:prec}}

> **🛠 What this study teaches:** gradient boosting's alarms are right 56% of the time, Prophet's 50%. Gradient boosting wins all 3 periods: a hint, not proof.
>
> **📘 What this metric teaches in general:** use precision when a false alarm is expensive, such as extra staff called in for nothing.
>
> **⚠️ Watch out:** never quote precision without recall. A model that raises one safe alarm a month can score 100%.

### 📘 5.4 Recall

Of all real surges, how many did we catch? TP ÷ (TP + FN).

{{c:rec}}

> **🛠 What this study teaches:** Prophet catches 39% of the surges, gradient boosting only 27%. This is the only reliable gap among the yes/no metrics. Prophet raises more alarms, so it catches more surges and also raises more false ones.
>
> **📘 What this metric teaches in general:** use recall when a missed event is expensive, such as an empty shelf on a busy day.
>
> **⚠️ Watch out:** you can reach 100% recall by raising the alarm every time. Always read it next to precision.

### 📘 5.5 F1

One number that combines precision and recall. It is high only when both are.

{{c:f1}}

> **🛠 What this study teaches:** Prophet scores 0.435, gradient boosting 0.368. Prophet wins all 3 periods, a hint, not proof: its higher recall outweighs its lower precision.
>
> **📘 What this metric teaches in general:** use F1 when you need one number and both mistakes cost about the same.
>
> **⚠️ Watch out:** F1 treats a false alarm and a missed surge as equally bad. When they cost different amounts, use net gain (section 5.8).

### 📘 5.6 AUC

Pick one surge and one normal case at random. How often does the model rank the surge higher? 0.5 is guessing, 1 is perfect.

{{c:auc}}

> **🛠 What this study teaches:** both models sort surges only moderately well: 0.71 and 0.69, with no reliable gap. The four metrics above change when the surge line moves. AUC does not, because it judges the ranking before any line is drawn.
>
> **📘 What this metric teaches in general:** use AUC to compare how well models sort cases, before you choose a cut-off.
>
> **⚠️ Watch out:** a good AUC does not mean good alarms. You still have to choose the cut-off (next section).

![Predicting yes or no: surge alarms](metrics-cmp-yes-no.png)

These yes/no metrics are an extra view of a sales forecast. They do not replace WAPE, bias or RMSLE.

### 📘 5.7 The cut-off (threshold)

How sure must the model be before we raise the alarm? Drawing a surge line through a sales forecast is the quick way to get a yes/no answer. The direct way is a **classifier**: a model that learns from past cases marked "surge" or "no surge".

It does not answer yes or no straight away. For every store × product family × day it outputs a **probability of a surge**, such as 35%. We raise the alarm when that probability is above the **cut-off** (also called the threshold). Say the cut-off is 33%. A product family with 41% in one store on one Friday gets an alarm. One with 28% does not. {{x:cut33}}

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

The classifier ranks surges better than both sales forecasts, in each of the three periods and in the final test.

{{c:auc_cls}}

The cut-off is a dial. Raise it and the alarms get safer (precision goes up) but fewer (recall goes down). The chart shows both curves for each model, with the cut-off that earns the most money and the one with the best F1:

![Precision and recall at every cut-off](metrics-threshold-pr.png)

> **🛠 What this study teaches:** the best cut-off for money is not the best for F1, and neither is 50%. At 50% this classifier is more accurate (81.0%) than both sales forecasts, but it catches only 17% of the surges.
>
> **📘 What this metric teaches in general:** the cut-off is a business choice, not a statistical constant. AUC judges the ranking before any cut-off is chosen.
>
> **💡 Tip:** use a sales forecast plus a surge line when you need the quantity anyway, or when the surge line changes often (you can move it without training again). Use a classifier when the yes/no decision matters most and you have many past examples.

### 📘 5.8 Net gain

Is the alarm worth the money? Every cell of the confusion matrix has a cost, including the missed surges. Two words come back later: **shortage** is the cost of having too little, **leftover** the cost of having too much (in textbooks: underage and overage). Here is the surge alarm, with the invented prices used in this article:

| Outcome | What it costs |
|---|---|
| Alarm, surge came (true positive) | A small cost of acting. The shortage is avoided. |
| Alarm, no surge (false positive) | Leftovers and waste: the **leftover cost** (€10 here) |
| No alarm, surge came (false negative) | Lost sales: the **shortage cost** |
| No alarm, no surge (true negative) | 0 |

The data has no prices, so the €20 and €10 are invented. The **€10** is the cost of a false alarm. The **€20 gain** of a caught surge is the shortage cost you avoid, minus the cost of acting.

Net gain = true positives × €20 − false positives × €10, measured against never acting. Counting all costs instead gives the same ranking, because every surge is either caught or missed.

For Prophet, with the surge line at 20% above usual, the three cross-validation periods give 7,782 × €20 − 7,803 × €10 = €77,610. That is **€25,870 per 28 days** (± €10,697 from period to period), compared with never acting.

**When is an alarm worth it?** Raise the alarm when the chance of a surge is above

**false-alarm cost ÷ (false-alarm cost + missed-surge cost)**

Here a false alarm costs €10 and a missed surge €20, so that is 10 ÷ 30 = **33%**.

**💡 One idea, seen from both sides.** The alarm cut-off is false-alarm cost ÷ (false-alarm cost + missed-surge cost). The cost level in section 6.2 is shortage cost ÷ (shortage cost + leftover cost). The two add up to 100%.

So the classifier should raise the alarm from 33%, not from 50%. Per 28 days, average of the three periods ± spread:

- Cut-off 50%: €16,777 ± 6,289, final test €17,880
- Cut-off 33%: **€27,353 ± 8,806**, final test €29,590

At 33%, about half of the alarms are false, and it still earns over 60% more. The more accurate cut-off was not the more profitable one.

**Why the best cut-off moves.** Try every cut-off on the cross-validation periods, work out the net gain each time, and draw the curve. The peak is the best cut-off for that price.

Read each curve from left to right. On the left, the alarm rings too often and false alarms eat the gain. On the right, it hardly rings and you miss surges worth acting on. The peak is in between.

When a false alarm gets cheaper (€5), the peak moves left, because more alarms are worth the risk. When it gets dearer (€20), the peak moves right, because only the safest alarms pay. Then use that cut-off on the final test, to see what it earns on days that did not help to choose it.

![Net gain at every cut-off, with the best one marked](metrics-threshold.png)

For the classifier, the simple formula lands close to the peak each time:

- **False alarm €5:** the formula says 20%, the peak is at 19%.
- **False alarm €10:** the formula says 33%, the peak is at 34%.
- **False alarm €20:** the formula says 50%, the peak is at 47%.

The formula works because this classifier's probabilities are close to reality (step 6 of the recipe). A forecast such as "20% above usual" is not a probability, so for the sales models you have to search for the best surge line.

Now compare the three models, each with its best cut-off (Prophet: its best surge line). The chart uses these best choices, so its numbers differ slightly from the ones above:

![Net gain for three prices of a false alarm](metrics-net.png)

{{c:net5,net10,net20}}

> **🛠 What this study teaches:** the classifier earns most at all three prices, but no gap is reliable, and it does not win every period.
>
> When false alarms are cheap, raise many alarms. When they are expensive, raise only the safest ones. The same models, with a different cut-off.
>
> **📘 What this metric teaches in general:** use net gain to choose the cut-off and to decide whether an alarm is worth having at all.
>
> **⚠️ Watch out:** surges differ in size, and a yes/no alarm treats a small and a big surge alike, so a fixed €20 is a simplification. The leftover cost also depends on shelf life: bread is thrown away, rice is only stored.
>
> **⚠️ Watch out:** never choose the cut-off on the final test. Use the formula or earlier data, then check it on new days. And net gain is only as good as your prices. Try a low, a middle and a high guess before you trust the answer.

Further reading: [cost-sensitive classification and decision thresholds](https://scikit-learn.org/stable/modules/classification_threshold.html) (scikit-learn).

## 📘 6. From forecast to decision: what mistakes cost

So far the forecasts led to a yes or no. Section 6 asks: what does a wrong quantity cost, and where should we aim when we order?

Slides: [this part on the slide deck](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html#study-cost)

### 🛠 6.1 What a wrong quantity costs

What do a forecast's misses cost when you need the quantity, not a yes or no? Take fresh food. A forecast that is too high means leftovers, and one that is too low means empty shelves. Suppose a store orders exactly what the model forecasts:

{{c:fresh_over,fresh_short}}

Now put a price on each side. In cross-validation, Prophet is better on both, so it is cheaper whatever the prices are, though neither gap is reliable. In the final test the answer depends on the prices: gradient boosting becomes cheaper once a shortage costs more than about **2.9 times** as much as a leftover.

![The cost comparison in cross-validation and in the final test](metrics-cost.png)

The final month alone would have told a neat story: "the cheaper model depends on your costs". The earlier months do not back it up. That is why you compare models on several periods.

### 📘 6.2 The newsvendor rule

Where should you aim when you order? When a shortage and a leftover cost different amounts, the best order is not the middle of the range but one level of it. I call it the **cost level** (the newsvendor critical ratio):

**cost level = shortage cost ÷ (shortage cost + leftover cost)**

If a shortage costs €0.30 and a leftover €0.70, the cost level is 0.30 ÷ 1.00 = 30%: order what sales stay below 30% of the time. If a leftover costs only €0.05, the cost level is 86%: order generously. Training a model for this level is exactly what pinball loss (section 4.2) does.

The chart checks this rule on the data. For each price scenario I trained gradient boosting at six levels and priced every one. The cheapest level is, every time, the cost level.

![Expected order cost at every order level, three price scenarios](metrics-order-level.png)

Why it moves: when leftovers get dearer, ordering extra hurts more, so the cost level slides down (fresh food: 50%, 30%, 20%). When a shortage costs far more than a leftover, it slides up (long-lasting goods: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, fresh food has a shortage cost of €0.30 and a leftover cost of €0.70 per unit (level 30%). Long-lasting goods have €0.30 and €0.05 (level 86%). I compared five ways to order. Cost is per 28 days, for all stores and families.

![Five ways to order and what each costs](metrics-order-cost.png)

{{c:cost_mid,cost_level}}

> **🛠 What this study teaches:** aiming at the cost level beats the middle forecast: about 17% cheaper for Prophet and 24% for gradient boosting in cross-validation, and about 22% and 27% in the final test.
>
> Gradient boosting has the better middle forecast on several metrics, yet ordering its middle costs the most. A single flat markup on its middle forecast gets about 85% of the gain.
>
> In the cheap-leftover and costly-leftover scenarios the order is the same: Prophet at the cost level costs €609k and €704k in cross-validation, and €613k and €738k in the final test, against €766k and €840k for its middle forecast.
>
> **📘 What this metric teaches in general:** when errors cost different amounts, do not ask for the most likely value. Ask for the level that balances the two costs.
>
> **⚠️ Watch out:** the prices are my assumptions, not measurements. Prophet gives no level except P10, P50 and P90, so its cost level is an approximation from that range. And I chose the winner on cross-validation only, using the final test just to check it.

Further reading: [the newsvendor model](https://en.wikipedia.org/wiki/Newsvendor_model).

## 📘 7. The metrics at a glance

Need a quick lookup? Here is one table for each type of prediction. F is the forecast, A is the actual value. "Mean" is the average over all rows, and Σ means "add them all up".

### When you predict a number

| Metric | What it tells you | Formula | Use in retail |
|---|---|---|---|
| **MAE** | Average miss, in units | mean of \|F − A\| | Typical miss for one product, in pieces or kilos |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a failed promotion |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-ordering or under-ordering |
| **WAPE** | Missed units per 100 units sold | Σ\|F − A\| ÷ ΣA | Headline score for a store, category or chain |
| **MAPE** | Average percentage miss per row | mean of (\|F − A\| ÷ A) | Steady, fast-selling products |
| **RMSLE** | Proportional miss, on a log scale | √(mean of (log(1 + F) − log(1 + A))²) | Ranges that mix slow and fast sellers |
| **R²** | Improvement over always predicting the average | 1 − Σ(F − A)² ÷ Σ(A − mean A)² | Quick check only; differences in store size inflate it |

### When you predict a range

| Metric | What it tells you | Formula | Use in retail |
|---|---|---|---|
| **Coverage** | How often the real value falls inside the range | rows inside the range ÷ all rows | Check a range before using it for safety stock |
| **Pinball loss** | How good one edge (quantile q) of the range is | mean of q·(A − F) if too low, (1 − q)·(F − A) if too high | Order levels where a shortage and a leftover cost different amounts |

### When you predict yes or no

TP = correct alarm, FP = false alarm, FN = missed event, TN = correctly no alarm.

| Metric | What it tells you | Formula | Use in retail |
|---|---|---|---|
| **Accuracy** | Share of all answers that are right | (TP + TN) ÷ all | Only when both answers are about equally common |
| **Precision** | Share of alarms that are real | TP ÷ (TP + FP) | When acting on an alarm is expensive: extra staff, extra stock |
| **Recall** | Share of real events you catch | TP ÷ (TP + FN) | When missing the event is expensive: empty shelves during a surge |
| **F1** | Balance of precision and recall | 2 · precision · recall ÷ (precision + recall) | One score to compare surge alarms |
| **Net gain** | Money earned compared with never acting | TP × gain − FP × cost | Decide whether a surge alarm is worth acting on |
| **AUC** | How often a real event is ranked above a non-event | area under the ROC curve | Rank products or days by risk before choosing a cut-off |

No row in these tables is "the best metric". A good set is often small: one for size, one for direction, and one for cost. For a store that could be WAPE, bias and pinball loss.

## ⚠️ 8. What these numbers do not prove

How far can you trust these results? Not blindly, for these reasons:

- No model was trained on the days it was scored on. But I had looked at the whole data set, including the final test, while developing a feature, and I chose the best cut-offs on the cross-validation periods. That may flatter the scores a little, so treat them as development backtests, not as a final exam.
- Three cross-validation periods are few, and all four periods lie between late April and mid-August. Christmas, for example, is untested. The reliability verdicts rest on these three periods and treat the two models' scores as independent, which is cautious. They are a rough guide, not a formal significance test.
- The data records sales, not demand. If a shelf was empty, we do not see what customers wanted. "Too many" and "too few" are forecast errors against sales, not measured waste or lost revenue.
- Both models were given the real promotion calendar for all 28 days. A store would usually know only part of it in advance.
- The €20, €10 and other prices are invented, and equal for every product, as are the shortage and leftover costs in section 6. The 20% surge line, the 10-unit minimum and the 56-day rule for new stores are my choices too. The net gains show the method, not real profit.
- The classifier also sees the latest four weeks of sales, which the gradient boosting sales model does not. Part of its lead may come from that, not from being a classifier.

## 💡 9. How to use this in other fields

Does this only work in retail? No. The same thinking applies wherever a forecast drives a decision. Here is the recipe, in the order that works:

1. **Name the decision.** What will someone do with the forecast?
2. **Name the two mistakes and price both.** Too little, and too much (or a missed event, and a false alarm). A rough guess is better than none.
3. **Pick the metric that weighs the mistakes the same way.** For a number, plan at the cost level = shortage cost ÷ (shortage cost + leftover cost), and score it with pinball loss. For a yes/no, alarm when the chance is above false-alarm cost ÷ (false-alarm cost + missed-event cost), and score it with net gain. "RMSE, because it is the standard" is not a reason.
4. **Compare with a simple baseline.**
5. **Only then compare models.** Use rolling cross-validation on several periods, and check whether the gap is bigger than the noise.
6. **Check the choice once on a final test.**

| Field | Running short or missing costs… | Too much or a false alarm costs… | Number or yes/no? |
|---|---|---|---|
| Hospital and call-centre staffing | Long waits, overtime | Idle staff | Number (staff per hour) |
| Spare parts | A stopped production line | Tied-up capital | Number (parts in stock) |
| Energy trading | Buying at the peak price | Selling the surplus cheaply | Number (energy to buy) |
| Fraud alerts | Missed fraud | A blocked good customer | Yes/no |
| Machine maintenance | A breakdown | An unnecessary service | Yes/no |
| Fashion and seasonal goods | Lost sales | Markdowns | Number (units to buy) |

**Mini example (illustrative numbers, not from the study).** A ward plans nurses per shift. An idle nurse hour costs €40. An understaffed hour costs €120. The cost level is 120 ÷ (120 + 40) = 75%, so plan for the staffing need that is met on 3 shifts in 4, not for the middle.

Slides: [this part on the slide deck](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html#other-fields)

## 💡 10. Take-aways by role

**Message to data scientists:** report every comparison as a mean ± spread over several rolling windows, and compute the gap and its ± before you declare a winner. Choose the cut-off and the quantile from the costs, on cross-validation, and use the final test only once.

**Message to managers and planners:** ask "what does each kind of mistake cost us?" before asking "which model is best?". Do not order the middle forecast when a shortage and a leftover cost different amounts: ordering at the cost level cut order cost by about 17% to 24%, more than the choice of model did.

**Interactive slides:** every metric explained, hover for definitions: [metrics slide deck](https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/metrics_slides.html).

The study, all the code (models, metrics, classifier and charts) and an interactive explorer: [github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide](https://github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide)

Data: [Kaggle, Store Sales – Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data) (Corporación Favorita).
