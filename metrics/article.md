# A Field Guide to Evaluating Forecasts: from error scores to business decisions

![Cover: which one? Three doors: error, yes or no, money, in five fields](metrics-guide-cover.png)

## Introduction

> **⏱ 💼 In one minute**
>
{{domain:minute}}> - **Story.** A forecast can look good on its error score and still cost money. So I asked what changes when it is judged in two other ways.
> - **Aim.** (1) Evaluation: which forecast is best, and does the answer change with the way of judging? (2) Education: teach how to choose and read a score, at four levels.
> - **Method.** {{x:n_series}} series of daily grocery sales ({{x:n_stores}} stores times {{x:n_families}} product families), each forecast {{x:horizon}} days ahead from {{x:hist_days}} days of history. Six methods give eight forecasts. Tested on {{x:n_periods}} periods of {{x:horizon}} days over one year ({{x:span}}), plus one final test.
> - **Results.** By **error**, none wins: tuned gradient boosting (many small decision trees added up) and the untuned TFT (a neural network) are level. A later start lets Prophet (a forecasting tool from Meta) catch up. By **yes or no** ("will sales surge?"), a model trained on that question sorts surges better (AUC {{x:cls_auc}} against {{m:G|AUC|d2}}), but it sees newer sales, so I name no winner. By **money**, ordering by the price of each mistake saved {{x:t_saving_pos}} with the tuned model, and a flat markup did as well. The prices are assumed.
> - **Conclusion.** Judge a forecast by the decision it feeds, and try to break your own result before someone else does.{{/domain}}

### Data and scope

{{domain:subtitle}}*Measured on retail data, and readable in five fields.*{{/domain}}

{{domain:banner}}> **📌 The data: real grocery sales.** Every number in this guide is measured on one public data set.
>
> - **What it is:** daily sales of a grocery chain in Ecuador (Corporación Favorita), from the Kaggle competition [Store Sales – Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data).
> - **The prices are assumed.** The data has no prices, so every euro figure rests on my assumptions, not on measurements.{{/domain}}

### Audience

{{domain:who}}**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), supply-chain and category managers who act on forecasts, and students who are learning evaluation.{{/domain}}

{{domain:mgr_path}}{{/domain}}

### Method: the six steps

{{domain:use_guide}}> **🧭 How to use this guide.** Six steps, each shown on real data in sections 2 to 6 and put together in [section 9](#s9):
>
> 1. Name the decision the forecast feeds.
> 2. Name the two mistakes, and put a price on both.
> 3. Pick a score (metric) that treats the two mistakes as the decision does.
> 4. Compare with a simple baseline first.
> 5. Only then compare models, on several periods and not on one.
> 6. Check the choice once on a final test.{{/domain}}

{{for:both}}
![The six steps of the guide](metrics-guide-steps.png)

*The six steps in one picture. [📖 Words explained](#words-explained)*

{{domain:not_fit}}> **⚠️ When this guide does not fit.** It covers one case in depth: daily forecasts, 28 days ahead, measured on one data set. It does not cover:
>
> - series that are zero on most days (intermittent demand), which need their own scores;
> - forecasts that must add up across levels, such as region and country (hierarchical forecasting);
> - watching a forecast after it went live, to see if it gets worse (monitoring and drift).
>
> The way of thinking still helps there. But the scores and the numbers here were not tested for those cases.{{/domain}}

### Reading guide

Three kinds of text, three colours:

- **White background: for everyone.** This is the main story, in plain words.
- **Amber boxes, marked 💼: for managers and business teams.** One or two sentences with the business take-away.
- **Blue boxes, marked 🔬: for data scientists and analysts.** The statistics behind the story. You can skip them and lose nothing of the story.

Pictures follow the same rule. A picture without a mark is for everyone. A technical picture is marked 🔬, and a line "In plain words" above it says what it shows. Every picture has a caption that says how to read it. Section 13 explains every technical word in plain language.

{{web:**On this page, you choose how much to read.** The switch at the top has four levels, from the briefest to the most complete. Each one holds the level before it and adds something. **Quick reader** shows only the gist of each section, with its sources: click ＋ Read the whole section to open one. **Manager** adds the whole story, with the technical parts as closed folds: click a line with ＋ to open one. **Data scientist or analyst** opens everything. **Student** comes last: everything, plus green boxes with twelve more scores and fourteen exercises. Each metric has a line "In short" and a fold "Read more".}}

[📖 Words explained: a short dictionary at the end](#words-explained)

**Small signs on the headings** say what kind of text follows: 📘 an idea explained · 🛠 what this study found · 💡 a tip · ⚠️ a warning. A mark such as [ref. n] means source number n in the reference list (section 11).

Parts: the fair test and the winner (1–2) · metrics from numbers to decisions (3–6) · summary and recipe (7–10) · references (11) · full tables, checks and limits for data scientists and analysts (12) · words explained (13).

{{domain:first_edition}}> **📘 The first edition.** This guide grows out of an earlier, shorter article: [Beyond Accuracy, on LinkedIn](https://www.linkedin.com/pulse/beyond-accuracy-evaluating-forecasting-models-business-kashani-ovy5f/). Its slides and pages stay online as the [retail edition]({{public}}retail-edition/).{{/domain}}

## 📘 1. The core idea: three forecasts, three winners

{{gist:Which forecast is best depends on the question you ask it [ref. @gneiting2011]. A way to score a forecast (a metric) is that question written as a formula. The guide compares eight forecasts, from simple rules of thumb to machine learning.}}

Which forecast is best? That depends on the score you use [ref. @gneiting2011]. Try it on a tiny example. Three people forecast the same product for five weeks. Here is how far off each one was, in units. Plus means too high, minus means too low.

{{for:biz}}
| Forecast | Week 1 | Week 2 | Week 3 | Week 4 | Week 5 |
|---|---:|---:|---:|---:|---:|
| A | 0 | 0 | 0 | 0 | +30 |
| B | +8 | +8 | +8 | +8 | +8 |
| C | +10 | −10 | +10 | −10 | 0 |

Which one would you choose? Decide before you read on.

- If every unit of error costs the same, choose **A**. It misses 30 units in total. B and C miss 40.
- If one big miss stops a customer's production line, choose **B**. It is never off by more than 8.
- If the goods keep for years and only steady over-ordering hurts, choose **C**. Its misses cancel out.

All three answers are right, because each one answers a different question. A way to score a forecast (a metric) is a question written as a formula.

{{domain:data}}I used this example with my data science students. Here the same idea is applied to real data, described in the box "In one minute" at the top: every store and product family has its own sales history (a time series), and each one is forecast 28 days ahead.{{/domain}}

I compare six ways to forecast:

- **Last week**: repeat the last seven days. A rule a store manager could apply.
- **Weekday average** (Weekday mean in the tables): the forecast for the coming Mondays is the average of the last four Mondays. Also a manager's rule, and the simple rule every model has to beat (the baseline).
- **Exponential smoothing (ETS)**: a classic method that gives recent days more weight than older ones. One model per series.
- **Prophet**: one model per series, with trend, weekly and yearly patterns, holidays and promotions.
- **Gradient boosting**: one model shared by all series.
- **TFT** (temporal fusion transformer): a neural network, one model shared by all series. I used its default settings and did not tune it. It takes about {{x:tft_hours}} hours to train for the 13 periods on a computer processor (CPU), against about {{x:gb_minutes}} minutes for gradient boosting.

Prophet and gradient boosting also run a second time with settings picked by a search (**tuned settings**, or hyperparameter tuning). So eight forecasts are scored in all.

> **💡 Focus: evaluation, not model building.** This guide is about how to judge forecasts. The models are the test subjects. Tuning is included only to show how to judge it fairly. The same checks work for any model.

> **📘 The question of this guide: what do you train for, and what do you judge by?**
>
> | Target | The model is trained to… | It is judged by… | Where |
> |---|---|---|---|
> | **Error** | be close to the sales number | MAE, RMSE, bias, WAPE and others | sections 2 to 4 |
> | **Yes or no** | answer a question, such as "will sales surge?" | accuracy, precision, recall, F1, AUC | section 5 |
> | **Business result** | lose the least money | net gain and order cost, in euros | sections 5.8 and 6 |
>
> Most projects train for error and judge by error, because it is easy. But the business decides something else: to raise an alarm or not, to order 90 units or 110. The guide follows one data set through all three targets. Each time it compares two models: one trained for the target, and one trained for error and adjusted afterwards.

The chart shows the whole test in one picture: every forecast, scored on 13 periods in a row and then on a final test.

{{for:both}}
![A year of forecasts, period by period](eval13-year.png)

*Each point is one model's WAPE (units missed per 100 sold) in one 28-day period, so lower is better. The diamonds in the shaded box are the final test. A triangle at the top means the value is off the scale: above the top of the chart, with the true number written in the box. Gradient boosting (orange) and the TFT (purple) stay low all year, while Prophet (blue) jumps off the scale in some periods. [📖 Words explained](#words-explained)*

Every score in this guide comes from days the model had not seen when it was trained. The next section explains how.

In a hurry? Jump to [the metrics at a glance](#the-metrics-at-a-glance), one reference table for each type of prediction.

> **💼 For managers and business teams:** There is no best metric in general, only the best one for your decision. Before you compare models, ask the data team which mistake costs your business more: too much or too little.

{{student:s1}}

## 📘 2. Comparing models fairly

{{gist:Test on many periods, not one lucky month: 13 rolling periods cover a year [ref. @tashman2000]. Compare models on the same periods, with the chances of each gap [ref. @demsar2006] [ref. @benavoli2017]. My rule names no winner: tuned gradient boosting and the TFT cannot be separated [ref. @diebold1995]. Prophet catches up on a cleaner history.}}

How do we know one model is really better than another? This section gives the answer in five short steps.

### 📘 2.1 Test on a full year, not on one month

This step shows how to test a forecast fairly. A model can look good in one lucky month, so test it in many. With sales over time you cannot shuffle the days, or the model would learn from the future. So you move forward in time, step by step (a rolling test, also called rolling cross-validation) [ref. @tashman2000] [ref. @hewamalage2023]:

1. Train on the past only. Here every model learns from the 779 days before the period starts (its training history).
2. Forecast the next 28 days and measure the error.
3. Move forward 28 days and repeat.

I did this 13 times in a row, from 20 July 2016 to 18 July 2017. That is a full year, with Christmas in it. These 13 scores decide **which model is better**.

After that comes one more period, 19 July to 15 August 2017: the **final test**. No model was trained on its days. But I had seen this month before, in the first version of this study, so it is a check, not a fair exam.

The chart in section 1 shows the result. Gradient boosting is ahead of Prophet in every one of the 13 periods, and Prophet has a few periods that are far off the scale. The TFT is close to gradient boosting all year.

> **⚠️ Do not stop here.** The first version of this study tested on the last three of these periods and found Prophet and gradient boosting practically level. The change does not come from testing longer. It comes from where the past data starts (section 2.5).

> **🔬 For data scientists and analysts:** This is rolling-origin evaluation [ref. @tashman2000] with a sliding history of 779 days, which is the history length of the final test. One store opened on 20 April 2017; a store counts only once it has sold for 56 days before a period starts, so this store counts only in the last of the 13 periods and in the final test. The score of every period is in section 12.1.

> **💼 For managers and business teams:** A model tested on one month can just be lucky. Ask over how many periods it was tested, and whether those periods include your busiest season.

### 📘 2.2 Compare on the same months

This step shows the fair way to compare two models: month by month. Each model now has 13 scores. It is tempting to compare the two averages. But that is a weak method. A hard month, such as Christmas, hurts every model. That shared up and down hides the real gap.

The better way is to compare in pairs (a paired comparison). In each period, take model A's score minus model B's score. That gives 13 **gaps**. A hard month drops out, because it sits in both scores. Then count: in how many of the 13 periods is A ahead?

{{plain:Tuned gradient boosting beat every other forecast in almost every month, except the TFT, which it beat in only some of them (section 2.4).}}
{{for:ds}}
![The winner against each rival, period by period](winner-gaps.png)

*One row per rival, one dot per period: the candidate's WAPE minus the rival's, so left of the line means tuned gradient boosting (the candidate) was better in that period. Diamond = mean gap (the average over the 13 periods), short bar = median gap (the middle period). Dots beyond 10 points are off the scale: they sit at the edge with an arrow, and their true values are written above. Holm p is the Wilcoxon test made stricter because there are several rivals; below 0.05 counts as a real difference. The candidate is ahead of every rival except the TFT in at least {{x:win_min}} of 13 periods, and ahead of the TFT in {{x:wins_GT_TFT}}. [📖 Words explained](#words-explained)*

> **🔬 For data scientists and analysts:** Do not use a test for separate groups here (a two-sample t-test, a Mann–Whitney test or a Kolmogorov–Smirnov test): the scores are paired. For two models scored on the same data sets, a standard reference recommends the Wilcoxon signed-rank test, which uses only the order of the gaps, so one wild period cannot decide it. For more than two models it recommends the Friedman test on the ranks, followed by pairwise tests with a correction such as Holm's [ref. @demsar2006]. That reference is about independent data sets. My 13 periods come from one data set and share most of their training days, so the p-values in this guide are rough guides, not exact error rates. For two forecasts over time the classic choice is the Diebold–Mariano test, which tests the average gap in error and allows neighbouring periods to be related [ref. @diebold1995], with a modified version made to fix shortcomings of the original [ref. @harvey1997], which this guide uses as its correction for small samples. Both are reported in section 2.4.

> **💼 For managers and business teams:** When someone says "model A is better", ask in how many periods it was better, not only by how much on average. "Ahead in almost every month" is a much stronger claim than one good average.

### 📘 2.3 How sure is a gap? Three chances

This step shows how sure we can be about a gap. A gap can be real or luck. And a real gap can still be too small to matter. So every comparison in this guide gets three numbers, which I call **chances**:

- the chance that A is clearly better,
- the chance that the two are **practically the same**,
- the chance that B is clearly better.

If two models differ by less than 2%, I call it a tie (practically the same). A planner would not change a model or an ordering rule for less.

Where do the chances come from? I replay the year 2,000 times, each time with a slightly different mix of periods and series (a bootstrap). Then I count how often each of the three cases happens.

**One rule for every comparison.** A side is called "ahead" only if its chance is at least 95%. That must hold twice: when I replay single series, and when I replay blocks of neighbouring periods. And the verdict must stay the same for any tie zone from 1% to 5%. Otherwise the verdict is "no clear winner", with a note on which way it leans.

> **🛠 How to read the numbers:** the first number is the average over the 13 periods, ± how much it moves from period to period (the standard deviation). In the charts, the bar is the average, the thin line (the whisker) is ± one standard deviation, and a hollow circle is the final test. The grey box on each comparison card gives the gap, the range that holds it in 90% of the replays (its 90% range), and the three chances.

> **🔬 For data scientists and analysts: the paired bootstrap.** The gap is average A − average B over the 13 periods. Draw the 13 periods again at random with replacement, and inside each period draw the series again. Score both models on the same draw, note the gap, and repeat 2,000 times. The middle 90% of the gaps is the range, and the three chances are the shares of draws in each case [ref. @benavoli2017]. They are shares of bootstrap draws, not the Bayesian probabilities of [ref. @benavoli2017], which are computed in another way. The zone of 2% (for bias, half a point) was fixed before the chances were computed [ref. @lakens2017].
>
> "Ahead" needs three things: a chance of at least 95%, at least 95% again in a second bootstrap on blocks of three periods in a row, and the same largest chance for any zone from 1% to 5%. The blocks are there because neighbouring periods share most of their training data. Series are not independent either: all stores of one product family often miss together. So for the model ranking I ran the bootstrap a third time, drawing whole families. {{x:fam_sentence}} All these chances are probably still too sure rather than too cautious.
>
> [How cross-validation works, on the slides]({{public}}metrics_slides.html#cv)

> **💼 For managers and business teams:** A small gap between two models can be luck, and even a real gap can be too small to matter. Ask the data team for the chance that the new model is clearly better, not only for its score.

### 🛠 2.4 The rule, and the winner

This step looks for a winner with one rule. A winner should be named by a rule, on one main score. Otherwise it is easy to pick, afterwards, the score that makes a favourite look good. The best rule is written down before anyone sees a result (pre-registered). Mine was not: I wrote it after a first look at the yearly scores. What I can offer is this: the same rule is used, unchanged, for every check below.

**The rule, in plain words.** The main score is the number of units missed per 100 sold (WAPE, section 3.4). A model wins only if it beats **every** other model clearly: a chance of at least 95% of being better, and ahead in most of the 13 periods, enough that a rank test (Wilcoxon) agrees. If one rival cannot be beaten that clearly, there is **no single winner**.

**The result.**

{{plain:Sorted from best to worst over the whole year, tuned gradient boosting comes first, with gradient boosting and the TFT right behind it. The simple weekday rule beats several of the more complex models.}}
{{for:ds}}
![Average rank of the eight forecasts](winner-ranks.png)

*Each dot is a model's average rank over the 13 periods (rank 1 = lowest WAPE in a period), so further left is better. The black bar is the Nemenyi critical difference: two models further apart than this bar differ by more than chance would explain (at the 5% level). [📖 Words explained](#words-explained)*

- **No single winner.** Tuned gradient boosting has the best average rank ({{x:rank_GT}}), but the rule cannot separate it from the TFT ({{x:rank_TFT}}). It is ahead of the TFT in only {{x:wins_GT_TFT}} of 13 periods (chances: {{x:chances_GT_TFT}}). It is ahead of every other forecast in at least {{x:win_min}} of 13 periods, untuned gradient boosting included ({{x:wins_GT_G}}).
- **With default settings only, there is no single winner either.** Gradient boosting has the best average rank ({{x:rank_G_default}}) and is ahead of every rival except the TFT in 13 of 13 periods. Against the TFT it is ahead in {{x:wins_G_TFT}} of 13 (chances: {{x:chances_G_TFT}}). So the chances lean to the TFT, but not enough to call it.
- **The final test does not settle it.** Tuned gradient boosting is first of eight there ({{t:GT|WAPE|pct1}}). Among the default models the final test puts the TFT first ({{t:T|WAPE|pct1}}), ahead of Prophet ({{t:P|WAPE|pct1}}) and gradient boosting ({{t:G|WAPE|pct1}}). Section 2.5 explains why Prophet does so well in this one period.
- **A stricter test widens the tie.** With the Diebold–Mariano test in place of the rank test, more forecasts cannot be told apart from the leaders (see the box below). Read the result as "gradient boosting and the TFT are first, and I cannot say which is better".
- **A caution on tuning.** The tuned settings were chosen because they did best on these same 13 periods, and the TFT was not tuned at all. So "tuned beats untuned" over the year says little, and a tuned TFT is future work. The fair number is the final test: {{t:GT|WAPE|pct1}} for the tuned gradient boosting model against {{t:G|WAPE|pct1}} for the untuned one and {{t:T|WAPE|pct1}} for the TFT.

> **🔬 For data scientists and analysts:** The rule in full: the candidate is the model with the best average rank. It wins only if, against every rival, (1) the chance of "clearly better" is at least 95% with the 2% zone, (2) the Wilcoxon test with Holm's correction gives p below 0.05, and (3) the block bootstrap does not change the verdict. It is a post-hoc rule. For tuned gradient boosting the average rank is {{x:rank_GT}}; against every rival except the TFT the chance is at least {{x:chance_min}} and p is at most {{x:holm_max}}. Against the TFT the chances are {{x:chances_GT_TFT}}, and Holm p is {{x:holm_GT_TFT}}. Among the default models, gradient boosting has the best average rank ({{x:rank_G_default}}), and against the TFT Holm p is {{x:holm_G_TFT}}.
>
> - **All models together.** The ranks differ far more than chance allows (Friedman test, p below 0.0001). The strictest all-pairs check (Nemenyi [ref. @demsar2006]) separates the best average rank from Prophet, tuned Prophet, ETS and last week, but not from untuned gradient boosting, the TFT or the weekday average.
> - **Another test as the gate gives a wider tie.** {{x:dm_gate_sentence}} The Diebold–Mariano test [ref. @diebold1995] works on the average gap, and Prophet's extreme periods make that average very unsteady; with 13 periods it rarely gets below 0.05. A reader who prefers this classic test should read the result as "gradient boosting and the TFT are first, but nothing is proven".
> - **Where the leader does not lead.** {{x:notwin_sentence}} On the scaled error MASE [ref. @hyndman2006], lower is better and 1 means "as good as repeating last week on the training days": {{x:mase_line}}.

> **💼 For managers and business teams:** Agree on the main score and the rule for a winner before the results come in. Otherwise it is too easy to pick the score that favours the model someone already likes.

### ⚠️ 2.5 What the win depends on

This step asks what the win depends on. One check changes the conclusion: where the training history starts.

{{domain:gaps}}**Where the history starts.** For the first of the 13 periods, the 779 days of past sales reach back to June 2014. In 2014 and early 2015 the data has months in which whole product families have almost no recorded sales. Fresh produce shows about 7,000 units in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} families show exactly zero in every one of the 54 stores in their lowest month. This looks like sales that were not recorded, not like low demand. But the data cannot tell me which. I left these months as they are. A model in a real company gets the data it gets.{{/domain}}

Prophet reads the jump back to normal as strong growth and then forecasts far too much. Gradient boosting is not fooled.

The first version of this study started every history on 1 June 2015, after those months. So I ran the whole year a second time with one change only: the history starts on 1 June 2015.

{{plain:When the past data starts after the months with missing sales, Prophet's errors drop sharply and it catches up with gradient boosting.}}
{{for:ds}}
{{x:table_history}}

- **Prophet recovers.** Its average error falls from {{m:P|WAPE|pct1}} to {{x:h_P}}. Gradient boosting hardly moves ({{m:G|WAPE|pct1}} to {{x:h_G}}).
- **With default settings, Prophet and gradient boosting can no longer be told apart** (chances: {{x:h_p3_PG}}). Both are clearly ahead of the weekday average.
- **Tuned gradient boosting stays first, but only just** (chance {{x:h_GT_P_chance}} against Prophet). Its settings were chosen on these periods, and Prophet was not tuned in this second run. So this is a lead, not a proof.
- **The TFT is not in this second run.** One run of the TFT takes about {{x:tft_hours}} hours on a computer processor (CPU). So this check has seven forecasts, and it cannot say whether the TFT would also gain or lose with the later start.

**What I conclude.**

1. **Without the TFT, tuned gradient boosting passes the rule with the later start of the history, only just.** With the 779-day history and the TFT, no forecast passes it. Tuned gradient boosting is first in the final test, but part of its lead comes from being tuned on the periods it is judged on.
2. **With default settings, gradient boosting is never clearly behind.** It cannot be told apart from the TFT with the 779-day history, and not from Prophet when the history starts after the near-empty months.
3. **Prophet looked bad because its past data had long low stretches, not because it forecasts badly.** Gradient boosting held up against those months, and Prophet did not. Prophet is not a weak model: on a history without those months it matches gradient boosting.

> **🔬 For data scientists and analysts:** With the history from June 2015, gradient boosting is ahead of Prophet in {{x:h_G_wins_P}} of 13 periods (p = {{x:h_holm_PG}}); tuned gradient boosting passes the rule against Prophet with p = {{x:h_GT_P_holm}}. Prophet's scores in the last three periods, scored on all stores as in the first version of the study, match that version exactly. Section 12.2 has four more checks: the same three periods side by side, a split by product family at three different lines, the year without Christmas, and the scores without closed days. A Bayesian method for comparing models reports three probabilities of this kind, and its authors call a 1% zone "reasonable" for classifier accuracy while other fields may need another value [ref. @benavoli2017]. A primer on equivalence tests expects the zone to be fixed in advance [ref. @lakens2017].

> **💼 For managers and business teams:** A model's lead can come from the data rather than from the model. Ask what happens to the model when the past data has gaps or errors, because real company data almost always has some.

{{student:s2}}

## 📘 3. Error scores: when you predict a number

{{gist:Seven error scores answer seven questions: MAE the average miss in units, RMSE the big misses, bias the lean too high or too low, WAPE the units missed per 100 sold (the main score here), and MAPE, RMSLE and R² three more [ref. @hyndman2006]. Pick the one that weighs your mistakes the way your business does.}}

So far we compared models with one metric (WAPE). This section shows seven ways to score a number forecast. Each one asks a slightly different question:

- How far off are we?
- In which direction?
- In which kind of unit: pieces, or percent?

The three forecasts from the start serve as the example.

From here on, each metric gets a card:

- **Metrics on numbers:** is **gradient boosting** (default settings) worth it over the **weekday average**, a rule that fits in a spreadsheet?
- **Yes/no metrics (section 5):** gradient boosting against Prophet.

All cards use the 13 periods with the 779-day history. Prophet's very bad months here come from where its past data starts (section 2.5). They are still useful here. They show how differently the metrics react to a few very bad periods: some shout, some barely notice.

Slides: [this part on the slide deck]({{public}}metrics_slides.html#study-number)

### 📘 3.1 MAE

{{short:MAE answers "by how many units are we off, on average?". Use it when every unit of error costs about the same, within one product.}}

MAE is the average miss, with the plus and minus signs ignored (the mean absolute error). For forecast A that is 30 ÷ 5 = 6 units.

{{plain:Gradient boosting misses by fewer units than the simple weekday rule, month after month.}}
{{for:ds}}
{{c:mae}}

***How to read a card.** Left: one bar per model, the average over the 13 periods, with a black line for its spread from period to period; the title says whether lower or higher is better. Right, the grey box: the gap (first model minus second model, GB = gradient boosting), its 90% range from the 2,000 replays, and the three chances: first better, practically the same (the gap is within ±2% of the better score), second better. "Check in 3-period blocks" gives the same three chances when neighbouring periods are drawn together. The bold line is the verdict. The last line counts the periods won, with ✓ if the final test agrees on who is better (✗ if not). [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** gradient boosting misses by about {{m:G|MAE|u0}} units per store, product family and day, the weekday average by {{m:W|MAE|u0}}, Prophet by {{m:P|MAE|u0}}. {{v:MAE}}
>
> **📘 What this metric teaches in general:** use MAE when each unit of error costs about the same. It is easy to say out loud: "on average we miss by {{m:G|MAE|u0}} units".
>
> **⚠️ Watch out:** MAE is in units, so you cannot compare a product selling 5 a day with one selling 5,000.

> **💼 For managers and business teams:** MAE is the easiest error to say out loud: "on average we are off by so many units". Use it within one product, not to compare small products with big ones.

### 📘 3.2 RMSE

{{short:RMSE asks the same question but counts big misses extra. Use it when one large miss hurts much more than several small ones.}}

RMSE squares each miss, takes the average, then takes the square root (the root mean squared error). Squaring makes big misses count extra: 30 becomes 900, while 8 becomes only 64. So A scores 13.4 and B scores 8.

{{plain:Gradient boosting also makes fewer big misses than the simple weekday rule.}}
{{for:ds}}
{{c:rmse}}

*Same card layout as in section 3.1. Lower is better. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** gradient boosting scores {{m:G|RMSE|u0}}, the weekday average {{m:W|RMSE|u0}}, Prophet {{m:P|RMSE|u0}}. {{v:RMSE}} On MAE Prophet was about {{x:ratio_mae}} times worse than gradient boosting, on RMSE about {{x:ratio_rmse}} times: squaring makes its few huge misses count even more. Even for gradient boosting, RMSE is more than four times MAE: a few very large misses, mostly on big sellers, sit among many small ones.
>
> **📘 What this metric teaches in general:** use RMSE when one large miss is much worse than several small ones. A big gap between RMSE and MAE means a few extreme misses.
>
> **⚠️ Watch out:** RMSE is in units too, and a handful of big sellers can decide it on their own.

> **💼 For managers and business teams:** If RMSE is far above MAE, a few big misses are hiding among many small ones. Ask where those big misses happen, for example on promotions or on best-sellers.

### 📘 3.3 Bias

{{short:Bias answers "do we lean too high or too low?". Read it next to an error number, to spot steady waste or steady empty shelves.}}

Do we lean too high or too low? Bias keeps the plus and minus signs, adds up the misses and divides by total sales. Positive means you forecast too much. Negative means too little.

{{plain:Neither forecast clearly leans more too high or too low than the other. The difference is too unsure to call.}}
{{for:ds}}
{{c:bias}}

*Same card layout as in section 3.1. Here the bars show the size of the lean, ignoring its sign, and the signed average is written under each name. The zone for "practically the same" is ±0.5 points. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** gradient boosting leans a little low ({{m:G|Bias|spct1}}), the weekday average sits at {{m:W|Bias|spct1}}, ETS leans low more ({{m:E|Bias|spct1}}), and Prophet leans far too high ({{m:P|Bias|spct1}}) because of its extreme periods. {{v:Bias}} The bias also swings by several points from period to period, so one month is not enough to judge a lean.
>
> **📘 What this metric teaches in general:** bias spots a steady lean, which fills a warehouse or empties a shelf. The paired check here compares the size of the lean, ignoring the sign.
>
> **⚠️ Watch out:** a bias of zero does not mean an accurate forecast. C has zero bias and still misses by 10 in four weeks out of five. Always read bias next to an error metric.

> **💼 For managers and business teams:** Bias tells you whether the forecast leans high (full warehouses, waste) or low (empty shelves). Ask for it next to the error every month, and judge a lean over several months, not one.

### 📘 3.4 WAPE

{{short:WAPE answers "how many units do we miss for every 100 we sell?". It is the best headline number for a store or a chain, and the main score of this study.}}

WAPE divides all missed units by all sold units (the weighted absolute percentage error). "We are off by 16 units for every 100 we sell." Products that sell a lot count the most.

{{plain:Out of every 100 units sold, gradient boosting misses fewer than the simple weekday rule, month after month.}}
{{for:ds}}
{{c:wape}}

*Same card layout as in section 3.1. Lower is better. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** gradient boosting is off by about {{m:G|WAPE|pct1}} of sales, the weekday average by {{m:W|WAPE|pct1}}, Prophet by {{m:P|WAPE|pct1}}, the TFT by {{m:T|WAPE|pct1}}. {{v:WAPE}} The TFT's yearly WAPE is a little lower than gradient boosting's, but the two cannot be told apart (section 2.4 and the table in section 12.2). This is the main metric of the winner rule in section 2.4.
>
> **📘 What this metric teaches in general:** use WAPE when total volume matters. It reads like plain business language: "we miss 16 of every 100 units".
>
> **⚠️ Watch out:** big sellers dominate it. A small product can be badly wrong without moving WAPE.

> **💼 For managers and business teams:** WAPE is the best headline number for a store or a chain, because it reads like business language. But check the small products on their own, because WAPE hardly sees them.

### 📘 3.5 MAPE

{{short:MAPE answers "how many percent off is a typical row?", where small products count as much as big ones. Use it only when sales are never close to zero.}}

MAPE works out the percentage miss for each store, product family and day (each row of the data), then averages them (the mean absolute percentage error). Every row counts the same, however small. Sell 1 and forecast 3, and that row is 200% wrong.

{{plain:Even when every small product counts as much as a big one, gradient boosting stays ahead of the simple rule.}}
{{for:ds}}
{{c:mape}}

*Same card layout as in section 3.1. Lower is better. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** the same gradient boosting forecast is {{m:G|WAPE|pct0}} wrong on WAPE and {{m:G|MAPE|pct0}} wrong on MAPE, because small rows now count as much as big ones. {{v:MAPE}} Outside the card, Prophet's gap to gradient boosting is much smaller here (its MAPE is {{x:mape_gap}}) than on WAPE: its worst misses sit on a few big sellers, and MAPE gives those rows no extra weight.
>
> **📘 What this metric teaches in general:** use MAPE only when no series is close to zero. Percentage errors can be infinite or undefined when sales are zero [ref. @hewamalage2023], and an error measured against a simple rule's error (a scaled error, MASE) was proposed as the standard for comparing many series [ref. @hyndman2006]. This study keeps MAPE only on days with sales, for that reason.
>
> **⚠️ Watch out:** when someone quotes a percentage error, ask which one.

> **💼 For managers and business teams:** When someone says "the forecast is so many percent wrong", ask which percentage they mean. The same forecast can look much worse on one than on another.

### 📘 3.6 RMSLE

{{short:RMSLE compares proportions instead of units, so small products count too. Report it next to WAPE, never alone, because it can make a big failure look small.}}

RMSLE is like RMSE, but it compares proportions instead of units (it works on a log scale, and its full name is root mean squared logarithmic error). Small sellers matter much more than in RMSE. It also handles days with zero sales, which MAPE cannot. Judging the log of forecast divided by actual, instead of a percentage, comes from work on relative accuracy: it treats a miss too high and a miss too low alike, while a percentage error favours forecasts that are too low [ref. @tofallis2015]. RMSLE is the official metric of the online competition this data comes from (on Kaggle). My scores use other test periods, so they are not leaderboard scores.

{{plain:When small and big products count the same, gradient boosting and the simple rule are almost level.}}
{{for:ds}}
{{c:rmsle}}

*Same card layout as in section 3.1. Lower is better. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** gradient boosting scores {{m:G|RMSLE|d3}}, Prophet {{m:P|RMSLE|d3}}, and the weekday average {{m:W|RMSLE|d3}}. {{v:RMSLE}} On this metric the gap between all models is small: the logarithm shrinks Prophet's huge misses, and gradient boosting's lead over the simple weekday average almost disappears. A metric can hide a disaster as well as show one.
>
> **📘 What this metric teaches in general:** use RMSLE when small products should count too, or when many days have zero sales.
>
> **⚠️ Watch out:** {{m:G|RMSLE|d2}} has no everyday meaning, so it is hard to explain to a manager. Report it next to WAPE.

> **💼 For managers and business teams:** RMSLE is useful to the data team but hard to explain. Ask for it next to WAPE, never alone.

### 📘 3.7 R²

{{short:R² answers "how much better is the model than always guessing the average?". It almost always looks good, so compare it with a simple rule before you trust it.}}

R² (said "R squared") asks: how much better is the model than always predicting the overall average? 1 is perfect, 0 is no better than the average, and below 0 is worse.

Gradient boosting scores about {{m:G|R2|d2}}. That sounds excellent, until you check a forecast that does almost nothing: give each series one flat number, its average over the previous 28 days. No weekdays, no promotions, no model. It scores **{{x:r2_flat}}**.

{{plain:Both forecasts look excellent on this score. But a forecast that does almost nothing also scores high, so the score says little.}}
{{for:ds}}
{{c:r2}}

*Same card layout as in section 3.1. For R², higher is better, and 1 is perfect. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** R² is high because stores and products differ hugely in size, and knowing the size already explains most of the variation. Prophet shows the other end: in its worst period R² falls far below zero, so its average over the year is {{m:P|R2|d1}}. The card compares gradient boosting with the weekday average: {{v:R2}}
>
> **📘 What this metric teaches in general:** it is a quick check within one problem, nothing more.
>
> **⚠️ Watch out:** a high score means little until you compare it with a simple baseline. This holds for every metric in this guide.

> **💼 For managers and business teams:** A high score such as R² means little on its own. Always ask: how much better is this than a simple rule, such as last month's average?

{{plain:Gradient boosting and the TFT have the smallest errors on almost every score, and they are close to each other. Prophet is far worse on most of them, because of a few very bad months.}}
{{for:ds}}
![Predicting a number: four models, six metrics](metrics-cmp-number.png)

*Each panel is one metric for four models. Bar = average of the 13 periods, whisker = ± spread, hollow circle = final test. A bar far longer than the others is cut (white strokes), with its true value written. Lower is better, and for bias closer to zero is better. [📖 Words explained](#words-explained)*

{{student:s3}}

## 📘 4. Range scores: when you predict a range

{{gist:A range is only useful if it is honest: an 80% range should catch the truth about 8 times in 10 (coverage). Once it is honest, pinball loss tells which model sets the edge you would plan up to [ref. @gneiting2007].}}

So far each forecast was a single number. Section 4 asks: can we trust the range around it? A good forecast also says how sure it is: "between 80 and 120 units". Four of the models come with a range that should contain the real value 80% of the time (an 80% prediction interval).

Slides: [this part on the slide deck]({{public}}metrics_slides.html#study-range)

### 📘 4.1 Coverage

{{short:Coverage answers "does an 80% range really catch the truth 8 times in 10?". Check it before you set safety stock from a range.}}

Coverage counts how often the range really contains the actual value. I leave out days with zero sales here, because a range that starts at zero catches them too easily.

The ranges are scored on all 13 periods, like every other metric. Gradient boosting's range comes from two extra models, one trained for the lower edge and one for the upper edge.

{{plain:None of the four ranges is exactly right. Prophet's and the TFT's are too narrow, the other two are too wide. Gradient boosting's and the TFT's are about equally far from the target.}}
{{for:ds}}
![Coverage: does the 80% range catch 80%?](metrics-cmp-coverage.png)

*Bar = share of real sales inside the model's 80% range (average of 13 periods), whisker = ± spread, hollow circle = final test. The target is 80%: closer to it is better, above means the range is too wide, below means too narrow. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** no range is exactly honest. Prophet's catches {{m:P|coverage_sold|pct1}} of real sales, so it is too narrow. Gradient boosting's catches {{m:G|coverage_sold|pct1}} and ETS's {{m:E|coverage_sold|pct1}}, so both are too wide. {{x:tft_range_sentence}} Gradient boosting and the TFT are about equally far from 80%, one on each side, and gradient boosting's result is steady from period to period (± {{s:G|coverage_sold|pct1}}).
>
> **📘 What this metric teaches in general:** use coverage to check whether a range is honest: an 80% range should catch about 80%. The standard aim is to make a range as narrow as possible, on the condition that it is honest [ref. @gneiting2007]. That is the order used here, coverage first and pinball loss second.
>
> **⚠️ Watch out:** coverage alone is easy to cheat. "Between zero and a million" is almost always right and never useful.

> **💼 For managers and business teams:** A range is only useful if it is honest: an 80% range should be right about 8 times in 10. Ask for this check before you set safety stock from a range.

### 📘 4.2 Pinball loss

{{short:Pinball loss answers "how well is one edge of the range set?". Use it to compare ranges once you know they are honest.}}

Pinball loss scores one edge of the range [ref. @hong2016]. Take the upper edge: the level sales should stay below 90% of the time (P90, the 90% quantile). Here each unit of sales above the edge costs nine times as much as each unit of empty space below it. That rewards an edge that is high enough, but not needlessly high.

{{plain:Over the year, gradient boosting sets the top of its range much better than the other two.}}
{{for:ds}}
![Pinball loss: is the upper edge set well?](metrics-cmp-pinball.png)

*Bar = pinball loss of the upper edge (P90, the 90% quantile), in units, average of 13 periods. Whisker = ± spread, hollow circle = final test. Lower is better. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** over the year gradient boosting's upper edge is far better ({{m:G|pinball90|u1}} against {{m:P|pinball90|u1}} for Prophet and {{m:E|pinball90|u1}} for ETS). In the final test alone, Prophet and gradient boosting are level ({{t:P|pinball90|u1}} and {{t:G|pinball90|u1}}). ETS has the highest coverage and still a poor pinball loss: it covers the truth only because its range is very wide.
>
> **📘 What this metric teaches in general:** use pinball loss to compare ranges once you know they are honest.
>
> **⚠️ Watch out:** like MAE, it is in units, so it cannot compare a small product with a big one.

> **💼 For managers and business teams:** Once a range is honest, pinball loss tells you which model sets the edge better. That edge is what you would order up to when running out is expensive.

{{student:s4}}

## 📘 5. Yes-or-no scores: when you predict an event

{{gist:Many decisions are a yes or a no, such as an alarm for a surge. Count the four outcomes, read precision and recall together, and let the prices of a false alarm and a missed surge set the cut-off [ref. @hand2009]. Judge the alarm by the money it earns (net gain), not by how often it is right.}}

So far the models predicted numbers and ranges. Section 5 asks: can we also answer a yes or no question, such as "will demand surge?"

Slides: [this part on the slide deck]({{public}}metrics_slides.html#study-yes-no)

### 📘 5.1 Confusion matrix

{{short:A yes/no forecast ends in one of four ways: a right alarm, a false alarm, a missed surge, or rightly no alarm. The confusion matrix counts them, and every metric below reads it.}}

How do we score a yes/no answer? Both models predict a number. In data science, predicting a number is called **regression**. But some decisions need a yes or a no: *should we send extra staff and stock?* Predicting yes or no is called **classification**.

You can turn a number forecast into a yes/no answer by drawing a **surge line**:

1. Take the usual sales for that weekday: 100 units (the weekday average from the start of the guide).
2. Draw the surge line 20% higher: 120 units. Anything on or above it is a **surge**.
3. The model forecasts 130. That is above the surge line, so the answer is "yes, expect a surge".
4. The store really sells 125. Also above the surge line, so the alarm was right.

Every case now ends in one of four ways. The table that counts them is called the **confusion matrix**:

- **True positive (TP):** alarm, and the surge came.
- **False positive (FP):** alarm, but no surge. A false alarm.
- **False negative (FN):** no alarm, but the surge came. A missed surge.
- **True negative (TN):** no alarm, no surge.

**📘 Each of the four cells can carry a price.** A missed surge costs money just like a false alarm. Section 5.8 puts those prices in a table.

**What you gain.** The answer leads straight to an action. Errors that do not change the decision stop counting: 130 instead of 125 is fine.

**What you lose.** Size. A forecast of 121 and one of 300 both become "yes". So keep the sales forecast for deciding *how much* to order, and use the yes/no answer for deciding *whether to act*.

**💡 More than yes or no: levels that start different processes.** {{domain:levels}}A small surge and a big one often start different work in a store. So draw two or three lines instead of one, each where a new process starts: under +20% the normal order; from +20% to +50% a little extra stock; from +50% a second delivery, extra staff and more shelf space. A dip below −20% can start a smaller order or a markdown.{{/domain}} To score this, put every case into a level twice, once by the real value and once by the forecast, and count the pairs in a table with one row and one column per level (a multi-class confusion matrix). The diagonal holds the right calls. One level off is a mild mistake; two levels off is the worst, such as no action before a big surge, or the biggest action for a normal day. So give every cell a price, add up count × price, and choose the model with the lowest total (a cost matrix). Read recall and precision per level too, starting with the level that costs most when it is missed. The lines and the prices must come from the people who run the processes, and the top level is rare, so count it over many periods before you trust it. This study scores only the single +20% line.

In this study, "usual" is the average for that weekday in the four weeks before the forecast starts. I only looked at series selling at least 10 units a day. About one case in five was a surge.

{{for:biz}}
![Alarms and surges, per 100](metrics-alarms.png)

*Each square is 1 case in 100, and coloured squares are the good ones. Left: of 100 real surges, how many got an alarm (recall). Right: of 100 alarms, how many were real surges (precision). The number under each grid is the average of the 13 periods ± spread. [📖 Words explained](#words-explained)*

> **💼 For managers and business teams:** {{domain:mgr_alarm}}Many decisions are a yes or a no: call in extra staff or not, order extra stock or not. For those, ask the data team to count the four outcomes and to put a price on a false alarm and on a missed surge.{{/domain}}

Each of the next five metrics reads these four outcomes in a different way.

### 📘 5.2 Accuracy

{{short:Accuracy answers "how often is the answer right?". It misleads when the event you care about is rare.}}

Accuracy is the share of all answers that are right, alarms and non-alarms together. When one answer is rare, accuracy and the F1 score can give misleading results [ref. @chicco2020], and the curve of precision against recall tells more than the ROC curve [ref. @saito2015].

{{plain:Gradient boosting gives more right answers than Prophet, but barely more than a rule that always says "no surge".}}
{{for:ds}}
{{c:acc}}

*Same card layout as in section 3.1. Higher is better. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** gradient boosting is right {{m:G|accuracy|pct1}} of the time, Prophet {{m:P|accuracy|pct1}}. But someone who always says "no surge" scores {{x:always_no}}, without catching a single surge. Prophet is below that, gradient boosting barely above it. {{v:accuracy}}
>
> **📘 What this metric teaches in general:** accuracy works when both answers are about equally common.
>
> **⚠️ Watch out:** when the event you care about is uncommon, accuracy mostly rewards you for ignoring it.

> **💼 For managers and business teams:** A high accuracy can be empty. When the event is rare, always compare with a model that never raises the alarm.

### 📘 5.3 Precision

{{short:Precision answers "when the alarm rings, can I trust it?". Use it when a false alarm is expensive.}}

Precision answers one question: of all alarms, how many were real surges? TP ÷ (TP + FP).

{{plain:When gradient boosting raises an alarm, it is right more often than Prophet.}}
{{for:ds}}
{{c:prec}}

*Same card layout as in section 3.1. Higher is better. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** gradient boosting's alarms are right {{m:G|precision|pct0}} of the time, Prophet's {{m:P|precision|pct0}}. {{v:precision}}
>
> **📘 What this metric teaches in general:** use precision when a false alarm is expensive, such as extra staff called in for nothing.
>
> **⚠️ Watch out:** never quote precision without recall. A model that raises one safe alarm a month can score 100%.

> **💼 For managers and business teams:** Precision matters most when acting on an alarm is costly. Ask for it whenever a false alarm costs real money.

### 📘 5.4 Recall

{{short:Recall answers "how many real surges did we catch?". Use it when a missed surge is expensive, and always read it next to precision.}}

Recall answers the opposite question: of all real surges, how many did we catch? TP ÷ (TP + FN).

{{plain:Prophet catches more of the real surges, but only because it raises more alarms overall.}}
{{for:ds}}
{{c:rec}}

*Same card layout as in section 3.1. Higher is better. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** Prophet catches {{m:P|recall|pct0}} of the surges, gradient boosting {{m:G|recall|pct0}}. {{v:recall}} Prophet is ahead here, and the reason is not a good one: it forecasts too high, so it raises more alarms, catches more surges and also raises more false ones.
>
> **📘 What this metric teaches in general:** use recall when a missed event is expensive, such as an empty shelf on a busy day.
>
> **⚠️ Watch out:** you can reach 100% recall by raising the alarm every time. Always read it next to precision.

> **💼 For managers and business teams:** Ask for recall and precision together, because each one alone is easy to game.

### 📘 5.5 F1

{{short:F1 puts precision and recall into one number. Use it only when a false alarm and a missed surge cost about the same.}}

F1 is one number that combines precision and recall (their harmonic mean). It is high only when both are.

{{plain:Put into one number, the two alarm systems come out about the same. That hides how different they are.}}
{{for:ds}}
{{c:f1}}

*Same card layout as in section 3.1. For F1, higher is better, and 1 is perfect. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** Prophet scores {{m:P|F1|d3}}, gradient boosting {{m:G|F1|d3}}. {{v:F1}} Two very different alarm systems, one with better alarms and one with more catches, get almost the same F1. The single number hides the choice you have to make.
>
> **📘 What this metric teaches in general:** use F1 when you need one number and both mistakes cost about the same.
>
> **⚠️ Watch out:** F1 treats a false alarm and a missed surge as equally bad. When they cost different amounts, use net gain (section 5.8).

### 📘 5.6 AUC

{{short:AUC answers "how well does the model sort surge days above normal days?", before any cut-off is chosen. Use it to compare models, then choose the cut-off separately.}}

AUC (the area under the ROC curve) answers this: pick one surge and one normal case at random. How often does the model rank the surge higher? 0.5 is guessing, 1 is perfect.

{{plain:Both sales forecasts are only moderately good at telling a surge day from a normal day.}}
{{for:ds}}
{{c:auc}}

*Same card layout as in section 3.1. Higher is better. AUC is a ranking score, not a sum, so no chances are computed and the box gives only the gap. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** both models sort surges only moderately well: {{m:G|AUC|d2}} for gradient boosting and {{m:P|AUC|d2}} for Prophet. {{v:AUC}} The four metrics above change when the surge line moves. AUC does not, because it judges the ranking before any line is drawn.
>
> **📘 What this metric teaches in general:** use AUC to compare how well models sort cases, before you choose a cut-off.
>
> **⚠️ Watch out:** a good AUC does not mean good alarms. You still have to choose the cut-off (next section).

{{endmore}}
{{plain:A sales forecast on its own is not a great alarm. Each model is good at one thing and weak at another.}}
{{for:ds}}
![Predicting yes or no: surge alarms](metrics-cmp-yes-no.png)

*Same reading as the number panels: bar = average of the 13 periods, whisker = ± spread, hollow circle = final test. Higher is better in every panel. "Always no surge" is a lazy rule that never raises an alarm, shown for comparison. [📖 Words explained](#words-explained)*

These yes/no metrics are an extra view of a sales forecast. They do not replace WAPE, bias or RMSLE.

### 📘 5.7 The cut-off (threshold)

{{short:The cut-off is how sure the model must be before the alarm rings. It is a business choice that follows from the prices of the two mistakes, not a fixed 50%.}}

How sure must the model be before we raise the alarm? Drawing a surge line through a sales forecast is the quick way to get a yes/no answer. The direct way is a **classifier**: a model that learns from past cases marked "surge" or "no surge".

It does not answer yes or no straight away. For every store, product family and day, it gives a **chance of a surge** (a probability), such as 35%. We raise the alarm when that chance is above the **cut-off** (also called the threshold). Say the cut-off is 33%. A product family with 41% in one store on one Friday gets an alarm. One with 28% does not. {{x:cut33}}

The recipe is the same for almost any yes/no problem:

{{for:both}}
| Step | In general | In this study |
|---|---|---|
| 1. Ask a question someone will act on | Will this customer leave? Will this machine fail? | Will this product group surge in this store on this day? |
| 2. Mark past cases yes or no | Use one clear rule | Yes = at least 20% above usual sales |
| 3. Collect the inputs | Only what you know at decision time | Past sales, weekday, payday, holidays, promotion plan |
| 4. Train a model that gives a probability | Start simple (logistic regression), then try trees | Gradient boosting classifier, trained again for every period on the 779 days before it |
| 5. Test on cases it has not seen | For data over time: train on the past, test on later days | The same 13 periods and the same final test |
| 6. Check the probabilities | Of the cases given 25%, about 25% should happen | Given {{x:calib_pred}} on average: {{x:calib_real}} happened |
| 7. Choose the cut-off from the costs | Act when the expected gain is above the expected cost | With the example prices in the next section: raise the alarm from 33% |

The classifier's AUC is higher than both sales forecasts' in {{x:cls_auc_wins}} of the 13 periods and in the final test. That does not make it the better model. It also sees the latest four weeks of sales, which the gradient boosting sales model does not. So the race is not fair, and I name no winner.

{{plain:A model built directly for the question "surge or not" spots surge days better than both sales forecasts, in {{x:cls_auc_wins}} of the 13 periods.}}
{{for:ds}}
{{c:auc_cls}}

*Same card layout as in section 3.1. The classifier against the gradient boosting sales forecast, higher is better. No chances are computed, because the classifier's scores were not saved per series. [📖 Words explained](#words-explained)*

The cut-off is a dial. Raise it and the alarms get safer (precision goes up) but fewer (recall goes down). The chart shows both curves for each model, with the cut-off that earns the most money and the one with the best F1:

{{plain:The more certain the model must be, the fewer alarms it raises. They are right more often, but more surges are missed.}}
{{for:ds}}
![Precision and recall at every cut-off](metrics-threshold-pr.png)

*Solid line = precision, dashed line = recall, at every cut-off. Moving right, the model needs more before it raises an alarm. For the classifier the cut-off is a chance of a surge, for the sales forecasts it is how far the forecast is above usual sales. The dotted lines mark the cut-off that earns the most money and the one with the best F1. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** the best cut-off for money is not the best for F1, and neither is 50%. At 50% this classifier is more accurate ({{x:cls_acc50}}) than both sales forecasts, but it catches only {{x:cls_rec50}} of the surges.
>
> **📘 What this metric teaches in general:** the cut-off is a business choice, not a statistical constant: the best one depends on the ratio of the two error costs [ref. @hand2009]. AUC judges the ranking before any cut-off is chosen.
>
> **💡 Tip:** use a sales forecast plus a surge line when you need the quantity anyway, or when the surge line changes often (you can move it without training again). Use a classifier when the yes/no decision matters most and you have many past examples.

> **💼 For managers and business teams:** {{domain:mgr_cutoff}}The cut-off for an alarm is a business choice, not a technical default. Tell the data team what a false alarm and a missed surge cost, and let the cut-off follow from those prices.{{/domain}}

### 📘 5.8 Net gain

{{short:Net gain answers "how much money does the alarm earn compared with never acting?". Use it to choose the cut-off and to decide whether an alarm is worth having at all.}}

Is the alarm worth the money? This section puts a price on every outcome. Two words come back later, in section 6:

- **shortage**: the cost of having too little,
- **leftover**: the cost of having too much.

Textbooks call them underage and overage. Here is the surge alarm, with the invented prices used in this guide:

| Outcome | Counted as, against never acting |
|---|---|
| Alarm, surge came (true positive) | A **gain of €20**: the lost sales you avoid, minus the cost of acting |
| Alarm, no surge (false positive) | A **cost of €10**: leftovers and waste |
| No alarm, surge came (false negative) | 0: the €20 gain is missed |
| No alarm, no surge (true negative) | 0 |

The data has no prices, so the €20 and €10 are invented. The **€10** is the cost of a false alarm. The **€20 gain** of a caught surge is the shortage cost you avoid, minus the cost of acting.

Net gain = true positives × €20 − false positives × €10, measured against never acting. Counting all costs instead gives the same ranking, because every surge is either caught or missed.

{{x:prophet_net_line}}

**When is an alarm worth it?** Raise the alarm when the chance of a surge is above

**false-alarm cost ÷ (false-alarm cost + gain of a caught surge)**

Here a false alarm costs €10 and a caught surge gains €20, so that is 10 ÷ 30 = **33%**. This is a known result. Once the two prices are set, and the model's percentages match reality (it is calibrated [ref. @vancalster2019]), the best cut-off follows from the prices alone [ref. @hand2009].

**💡 One idea, seen from both sides.** The alarm cut-off is false-alarm cost ÷ (false-alarm cost + gain of a caught surge). The gain you miss without an alarm plays the part of the shortage cost. The cost level in section 6.2 is shortage cost ÷ (shortage cost + leftover cost). The two add up to 100%.

So the classifier should raise the alarm from 33%, not from 50%. Per 28 days, average of the 13 periods:

- Cut-off 50%: {{x:net_half}}
- Cut-off 33%: **{{x:net_rule}}**

{{x:net_rule_sentence}} The more accurate cut-off was not the more profitable one. This is a check, not a discovery. With these prices the 33% cut-off has to win, and the size of the gain comes from the invented prices.

**Why the best cut-off moves.** Try every cut-off on the 13 periods, work out the net gain each time, and draw the curve. The peak is the best cut-off for that price.

Read each curve from left to right. On the left, the alarm rings too often and false alarms eat the gain. On the right, it hardly rings and you miss surges worth acting on. The peak is in between.

When a false alarm gets cheaper (€5), the peak moves left, because more alarms are worth the risk. When it gets dearer (€20), the peak moves right, because only the safest alarms pay. Then use that cut-off on the final test, to see what it earns on days that did not help to choose it.

{{plain:The cheaper a false alarm, the more alarms are worth raising. So the best setting moves with your prices.}}
{{for:ds}}
![Net gain at every cut-off, with the best one marked](metrics-threshold.png)

*Each curve is the net gain per 28 days at every cut-off, for one price of a false alarm, and the dot marks the best cut-off (the peak). The table gives that cut-off, its net gain ± spread over the 13 periods, and what it earned in the final test. In-sample means chosen on the same periods it is scored on. Out-of-sample means scored on days that were not used to choose it. [📖 Words explained](#words-explained)*

For the classifier, the simple formula lands close to the peak each time:

- **False alarm €5:** the formula says 20%, the peak is at {{x:peak5}}.
- **False alarm €10:** the formula says 33%, the peak is at {{x:peak10}}.
- **False alarm €20:** the formula says 50%, the peak is at {{x:peak20}}.

The formula works because this classifier's percentages are close to reality (step 6 of the recipe). A forecast such as "20% above usual" is not a probability, so for the sales models you have to search for the best surge line.

Now compare the three models, each with its best cut-off, which for the sales models means the best surge line. The chart uses these best choices, so its numbers differ slightly from the ones above:

{{for:biz}}
![Net gain for three prices of a false alarm](metrics-net.png)

*Bar = net gain per 28 days compared with never acting, average of 13 periods ± spread, with the final test written next to it. Longer is better. "Best choice: never act" means no cut-off earned money on average. [📖 Words explained](#words-explained)*

{{for:both}}
{{c:net5,net10,net20}}

*Same card layout as in section 3.1. Net gain in euros per 28 days, higher is better. No chances are computed here, as in section 5.6. [📖 Words explained](#words-explained)*

> **🛠 What this study teaches:** among the three models shown, the classifier earns most on average at all three prices, over the year and in the final test. It also sees newer sales than the sales models (section 5.7), so this is not a fair race between model types, and I name no winner. The TFT is not drawn here. In the result files, its best average net gain at the highest price is level with the classifier's ({{x:tft_net}}), so the classifier's lead is not safe there. The cut-offs were chosen on the same 13 periods, which flatters them a little. {{x:walk_forward_sentence}} In the final test the classifier and gradient boosting earned less than their yearly average at every price. {{x:test_surges_sentence}}
>
> When false alarms are cheap, raise many alarms. When they are expensive, raise only the safest ones. The same models, with a different cut-off.
>
> **📘 What this metric teaches in general:** use net gain to choose the cut-off and to decide whether an alarm is worth having at all.
>
> **⚠️ Watch out:** surges differ in size, and a yes/no alarm treats a small and a big surge alike, so a fixed €20 is a simplification. {{domain:shelf_life}}The leftover cost also depends on shelf life: bread is thrown away, rice is only stored.{{/domain}}
>
> **⚠️ Watch out:** never choose the cut-off on the final test. Use the formula or earlier data, then check it on new days. And net gain is only as good as your prices. Try a low, a middle and a high guess before you trust the answer.

Further reading: [cost-sensitive classification and decision thresholds](https://scikit-learn.org/stable/modules/classification_threshold.html) (scikit-learn).

> **💼 For managers and business teams:** {{domain:mgr_netgain}}Judge an alarm by the money it earns, not by how often it is right. So give the data team your best guess of the prices, even a rough one.{{/domain}}

{{student:s5}}

## 📘 6. Money: what the mistakes cost

{{gist:When a shortage and a leftover cost different amounts, do not plan for the middle forecast. Plan up to the cost level: shortage cost ÷ (shortage cost + leftover cost) [ref. @arrow1951] [ref. @kourentzes2020]. The saving appeared with the tuned model and the TFT; a fixed top-up did as well. The prices are assumed.}}

So far the forecasts led to a yes or no. Section 6 asks: what does a wrong quantity cost, and where should we aim when we order?

Slides: [this part on the slide deck]({{public}}metrics_slides.html#study-cost)

### 🛠 6.1 What a wrong quantity costs

{{domain:cost_intro}}This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take fresh food. A forecast that is too high means leftovers, and one that is too low means empty shelves. Suppose a store orders exactly what the model forecasts:{{/domain}}

{{for:both}}
{{c:fresh_over,fresh_short}}

*Same card layout as in section 3.1. Fresh units ordered too many and too few, per 100 fresh units sold. Lower is better. [📖 Words explained](#words-explained)*

Over the year gradient boosting has {{m:G|fresh_over|pct1}} too many and {{m:G|fresh_short|pct1}} too few, per 100 fresh units sold. The weekday average is close behind ({{m:W|fresh_over|pct1}} and {{m:W|fresh_short|pct1}}). Prophet is far worse on both sides, because fresh produce is one of the families with near-empty months in its history (section 2.5). So over the year, with this history, gradient boosting is cheaper than Prophet whatever the prices are. The TFT has {{m:T|fresh_over|pct1}} too many and {{m:T|fresh_short|pct1}} too few, close to gradient boosting.

The final test alone tells a different story. There the answer depends on the prices. In that one month Prophet was cheaper, unless a missing unit costs about **{{x:break_even_test}} times** a leftover or more.

{{for:biz}}
![The cost comparison over the year and in the final test](metrics-cost.png)

*Each line is the cost of a model's forecast errors per 100 fresh units sold (1 = the cost of one leftover unit). Moving right, a missing unit costs more and more compared with a leftover. Lower is cheaper. Left: the year. Right: the final test, where the two lines cross at about {{x:break_even_test}} times. [📖 Words explained](#words-explained)*

Read this together with section 2.5. The final test is the only period here whose history starts after the near-empty months. So the careful reading is:

- **With a clean history**, the cheaper model depends on your prices.
- **With a damaged history**, gradient boosting is cheaper at any price.

The order-cost numbers were not run a second time with the history from June 2015. So I cannot show that split for the whole year.

> **💼 For managers and business teams:** {{domain:mgr_cost}}Which model is cheaper can depend on your prices for waste and for empty shelves. Give the data team those two prices, and ask how the answer changes if the prices are wrong.{{/domain}}

### 📘 6.2 {{domain:rule_title}}The newsvendor rule{{/domain}}

This section shows where to aim when you order. When a shortage and a leftover cost different amounts, the best order is not the middle of the range but another level in it, higher or lower. I call it the **cost level** (the newsvendor critical ratio; the principle goes back to [ref. @arrow1951], and [ref. @qin2011] reviews the problem):

**cost level = shortage cost ÷ (shortage cost + leftover cost)**

If a shortage costs €0.30 and a leftover €0.70, the cost level is 0.30 ÷ 1.00 = 30%: order what sales stay below 30% of the time. If a leftover costs only €0.05, the cost level is 86%: order generously. Training a model for this level is exactly what pinball loss (section 4.2) does.

The chart checks this rule on the data. For each price scenario I trained gradient boosting at six levels and priced every one. {{x:curve_sentence}}

{{plain:When leftovers are expensive, order less than the middle forecast. But in practice the textbook level was not the cheapest one.}}
{{for:ds}}
![Expected order cost at every order level, three price scenarios](metrics-order-level.png)

*Each line is one price scenario. Each point is the cost when gradient boosting is trained to order at that level (a quantile forecast, section 4.2). The big dot is the cost level from the formula, and the lowest point is the cheapest level. Lower is better. [📖 Words explained](#words-explained)*

{{domain:cost_levels}}Why it moves: when leftovers get dearer, ordering extra hurts more, so the cost level slides down (fresh food: 50%, 30%, 20%). When a shortage costs far more than a leftover, it slides up (long-lasting goods: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, fresh food has a shortage cost of €0.30 and a leftover cost of €0.70 per unit (level 30%).

The cost claim covers **fresh food only**. There a leftover really is lost after one period, which is what the rule assumes. Long-lasting goods are left out of the claim: their leftovers are sold on later days, so a one-period cost overstates both their cost and the saving.{{/domain}}

The cost question is asked twice: for **gradient boosting with default settings**, and for the **tuned** version, the one with the best average rank in section 2.4. The TFT is added after the tables. The cost level gets two opponents:

- **The middle forecast**, a weak opponent: few planners order exactly the middle.
- **A flat markup**, the fair opponent: the middle forecast plus or minus one fixed percentage, as many planners do by hand.

The markup was picked with hindsight: for each period it was tuned on the other twelve periods, later ones too. That flatters it a little compared with a planner who knows only the past.

{{for:biz}}
![The cost gap between models and between ordering rules](metrics-headline.png)

*Dot = how much cheaper the first option is (average of 13 periods), line = its 90% range from the paired bootstrap. Right of zero means the first option is cheaper. The grey band is ±2%, too small to change a rule. Under each line: the three chances and the verdict. [📖 Words explained](#words-explained)*

{{for:both}}
{{c:cost_mid,cost_markup,cost_level}}

*Same card layout as in section 3.1. Order cost in thousand euros (k€) per 28 days, lower is better. The box gives how much cheaper the first option is, the 90% range of that saving, and the three chances with a ±2% zone. [📖 Words explained](#words-explained)*

{{for:both}}
{{c:tcost_mid,tcost_markup}}

*Same card layout as in section 3.1. The same comparison for tuned gradient boosting. Its settings were chosen on these periods, so its figures are optimistic. [📖 Words explained](#words-explained)*

**🛠 What this study found.** Fresh food, middle prices. Average order cost per 28 days over the 13 periods, and how much cheaper the cost level was:

{{x:cost_table}}

{{x:cost_verdict_sentences}} The tuned settings were chosen on these same 13 periods, so the tuned figures are optimistic.

**The TFT.** {{x:cost_tft_paragraph}}

**Why the textbook rule did not clearly win.** In theory the cost level is the best order [ref. @arrow1951]. In practice it needs a model that is right about one edge of the range, and published work learns the order level directly from data with machine learning [ref. @huber2019]. An edge is harder to learn than the middle. With default settings, the model trained for the 30% level went badly wrong in the period after Christmas, and that one period decides the average. The tuned model's 30% level was steadier, and there the cost level clearly beat the middle forecast. Against the flat markup the cost level was never clearly ahead: a markup leans on the steadier middle forecast and only shifts it. A fairer "clever" opponent would be a cost level that is corrected on past periods, the way the markup is. I did not build one.

> **🔬 For data scientists and analysts: the cost comparison in detail.**
>
> {{x:cost_paragraph}}
>
> {{x:cost_tuned_paragraph}}
>
> {{x:cost_model_paragraph}} The final test is the period whose history starts after the near-empty months (section 2.5).
>
> **Does "order at the 30% level" really land at 30%?** {{x:cost_calibration}}

> **📘 What this metric teaches in general:** when errors cost different amounts, the middle forecast is the wrong order. But test the textbook rule against the simple rule your planners already use, over a full year, before you replace it. A more accurate forecast does not always give better stock results, because forecast errors do not translate into stock results in a straight line [ref. @kourentzes2020].
>
> **⚠️ Watch out:** the prices are my assumptions, not measurements. Prophet gives only three levels (P10, P50 and P90). So its cost level is an estimate from that range, and that range is too narrow (section 4.1). I chose on the 13 periods only. As a check, {{x:test_rule}}.

How much the cost level saves depends on your prices. When a shortage and a leftover cost the same, the cost level is the middle forecast, so it saves nothing. {{x:sweep_sentence}} Read off the saving for your own price ratio:

{{plain:The more a missing unit costs compared with a leftover, the more the textbook ordering rule saves. At this guide's prices the untuned model shows no clear saving.}}
{{for:ds}}
![The saving at every price ratio](metrics-sweep.png)

*Each point is the saving of the cost level at one price ratio (price of a missing unit ÷ price of a leftover unit), average of 13 periods. The band around each line is its 90% range, and the grey strip is ±2%. Above zero means the cost level is cheaper. The dotted lines mark this guide's prices and equal prices. [📖 Words explained](#words-explained)*

{{domain:your_ratio}}{{/domain}}


> **💼 For managers and business teams:** {{domain:mgr_rule}}When waste and empty shelves cost different amounts, do not simply order the middle forecast. But before you switch to the textbook rule, test it for a full year against the simple markup your planners already use.{{/domain}}

### 💡 6.3 Three targets, one answer

Back to the question from the start: train for error, for a yes or no, or for the business result?

| Target | Trained for the target | Trained for error, adjusted afterwards | What happened here |
|---|---|---|---|
| **Error** (sections 2 to 4) | gradient boosting, the TFT and Prophet, all trained for a small error | the weekday average, not trained at all | No single winner: tuned gradient boosting and the TFT cannot be separated. With a history without near-empty months, Prophet matches gradient boosting at default settings. The result depends on the data. |
| **Yes or no** (section 5) | a classifier trained on "surge or not" | the two forecasts, with a surge line searched afterwards | The classifier sorts surges better in every period and earns most at all three prices. It also sees newer sales, so the race is not fully fair. |
| **Business result** (section 6) | gradient boosting trained for the cost level | the middle forecast, alone or with one flat markup | Clearly cheaper than the middle forecast for the tuned model ({{x:t_saving_mid}}) and for the TFT ({{x:tft_saving_mid}}), no clear winner for the untuned gradient boosting ({{x:g_saving_mid}}). Never clearly cheaper than the flat markup (not tested for the TFT). |

Training for the decision helped for the alarm. For the order it helped with a well-tuned model and with the TFT. For gradient boosting, a simple correction of the error-trained forecast did as well. So choose the target from the decision, and then test the direct way against the simple way.

> **💼 For managers and business teams:** {{domain:mgr_decision}}Start from the decision, not from the model. Ask the data team to show that the clever way beats the simple way on your own data before you invest in it.{{/domain}}

{{student:s6}}

## 📘 7. The metrics at a glance

{{gist:One lookup table for each kind of prediction: a number, a range, a yes or no. Each row gives the question a metric answers, its formula and when to use it.}}

Need a quick lookup? Here is one table for each type of prediction. F is the forecast, A is the actual value. "Mean" is the average over all rows, and Σ means "add them all up".

### When you predict a number

{{for:both}}
{{domain:glance_number}}| Metric | What it tells you | Formula | Use in retail |
|---|---|---|---|
| **MAE** | Average miss, in units | mean of \|F − A\| | Typical miss for one product, in pieces or kilos |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a failed promotion |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-ordering or under-ordering |
| **WAPE** | Missed units per 100 units sold | Σ\|F − A\| ÷ ΣA | Headline score for a store, category or chain |
| **MAPE** | Average percentage miss per row | mean of (\|F − A\| ÷ A) | Steady, fast-selling products |
| **RMSLE** | Proportional miss, on a log scale | √(mean of (log(1 + F) − log(1 + A))²) | Ranges that mix slow and fast sellers |
| **R²** | Improvement over always predicting the average | 1 − Σ(F − A)² ÷ Σ(A − mean A)² | Quick check only. Differences in store size inflate it |{{/domain}}

### When you predict a range

{{for:both}}
{{domain:glance_range}}| Metric | What it tells you | Formula | Use in retail |
|---|---|---|---|
| **Coverage** | How often the real value falls inside the range | rows inside the range ÷ all rows | Check a range before using it for safety stock |
| **Pinball loss** | How good one edge (quantile q) of the range is | mean of q·(A − F) if too low, (1 − q)·(F − A) if too high | Order levels where a shortage and a leftover cost different amounts |{{/domain}}

### When you predict yes or no

TP = correct alarm, FP = false alarm, FN = missed event, TN = correctly no alarm.

{{for:both}}
{{domain:glance_yesno}}| Metric | What it tells you | Formula | Use in retail |
|---|---|---|---|
| **Accuracy** | Share of all answers that are right | (TP + TN) ÷ all | Only when both answers are about equally common |
| **Precision** | Share of alarms that are real | TP ÷ (TP + FP) | When acting on an alarm is expensive: extra staff, extra stock |
| **Recall** | Share of real events you catch | TP ÷ (TP + FN) | When missing the event is expensive: empty shelves during a surge |
| **F1** | Balance of precision and recall | 2 · precision · recall ÷ (precision + recall) | One score to compare surge alarms |
| **Net gain** | Money earned compared with never acting | TP × gain − FP × cost | Decide whether a surge alarm is worth acting on |
| **AUC** | How often a real event is ranked above a non-event | area under the ROC curve | Rank products or days by risk before choosing a cut-off |{{/domain}}

No row in these tables is "the best metric". A good set is often small: one for size, one for direction, and one for cost. For a store that could be WAPE, bias and pinball loss.

{{student:s7}}

## ⚠️ 8. Limits: what these numbers do not prove

{{gist:Treat the results as a tested method, not as a promise: one data set, a winner rule written after a first look, 13 overlapping periods and invented prices. Redo the money part with your own prices and data.}}

How far can you trust these results? Not blindly. The main reasons, in plain words:

- **The data decides part of the result.** With one start of the training history Prophet breaks down, with another it matches gradient boosting (section 2.5).
- **The rule for the winner was written after a first look at the scores.** A rule written in advance would be stronger. Here it names no single winner, and another common test (Diebold–Mariano) would widen the tie.
- **The TFT was not tuned, and it did not get the second run.** It ran with default settings only, so a tuned TFT is future work. It was run with the 779-day history only, not with the history from June 2015, and it takes far longer to train (about {{x:tft_hours}} hours for the 13 periods, against about {{x:gb_minutes}} minutes for gradient boosting).
- **Thirteen periods are still few**, and they overlap. The chances in this guide are probably a little too sure.
- **Tuning was judged on the same periods that chose the settings**, and the two tuned models did not get equal tuning effort. The TFT got none.
- **All prices are invented.** The €20 and €10 for the alarms and the shortage and leftover costs are my assumptions. The euro results show the method, not real profit.
- {{domain:limit_demand8}}**Sales are not demand.** If a shelf was empty, we do not see what customers wanted, so shortages are under-counted [ref. @fildes2022].{{/domain}}
- **The final test is one period, and I had seen it before.** Treat all scores as practice tests, not as a final exam.

{{domain:not_transfer}}{{/domain}}

> **🔬 For data scientists and analysts:** The full list, with the details behind each point and nine more, is in section 12.3.

> **💼 For managers and business teams:** {{domain:mgr_limits}}Treat these results as a tested method, not as a promise of profit. The prices are invented and sales are not demand, so redo the money part with your own prices and data.{{/domain}}

## 💡 9. How to use this in other fields

{{gist:The recipe works wherever a forecast drives a decision: name the decision, price the two mistakes, pick the metric that weighs them the same way, beat a simple baseline, compare models on many periods, and check once on a final test.}}

{{domain:other_q}}Does this only work in retail? No.{{/domain}} The same thinking applies wherever a forecast drives a decision. Here is the recipe, in the order that works:

1. **Name the decision.** What will someone do with the forecast?
2. **Name the two mistakes and price both.** Too little, and too much (or a missed event, and a false alarm). A rough guess is better than none.
3. **Pick the metric that weighs the mistakes the same way.** "RMSE, because it is the standard" is not a reason.
   - For a number: plan at the cost level = shortage cost ÷ (shortage cost + leftover cost), and score it with pinball loss.
   - For a yes/no: alarm when the chance is above false-alarm cost ÷ (false-alarm cost + missed-event cost), and score it with net gain.
4. **Compare with a simple baseline.**
5. **Only then compare models.** Use rolling cross-validation on several periods, report the gap with its range, and fix in advance how small a gap is "practically the same".
6. **Judge the choice once, on the final test.**

{{domain:other_fields}}| Field | Running short or missing costs… | Too much or a false alarm costs… | Number or yes/no? |
|---|---|---|---|
| Hospital and call-centre staffing | Long waits, overtime | Idle staff | Number (staff per hour) |
| Spare parts | A stopped production line | Tied-up capital | Number (parts in stock) |
| Energy trading | Buying at the peak price | Selling the surplus cheaply | Number (energy to buy) |
| Fraud alerts | Missed fraud | A blocked good customer | Yes/no |
| Machine maintenance | A breakdown | An unnecessary service | Yes/no |
| Fashion and seasonal goods | Lost sales | Markdowns | Number (units to buy) |

**Mini example (illustrative numbers, not from the study).** A ward plans nurses per shift. An idle nurse hour costs €40. An understaffed hour costs €120. The cost level is 120 ÷ (120 + 40) = 75%, so plan for the staffing need that is met on 3 shifts in 4, not for the middle.{{/domain}}

{{domain:pricing}}> **💶 And pricing?** Partly. Three things carry over, one does not.
>
> - **Carries over: the fair test.** Rolling periods, a simple baseline and a final test work for any forecast, also for a forecast of how many units people buy at a given price.
> - **Carries over: the error scores.** WAPE, bias and pinball loss judge such a forecast in the same way.
> - **Carries over: thinking in costs.** A price that is too high loses buyers. A price that is too low gives away margin. Putting a number on both mistakes is the same habit as in section 6.
> - **Does not carry over: the proof.** In this guide the decision does not change what people want. A price does: change the price, and the amount people buy changes too (price elasticity). So a good score on past data does not prove that a new price is better. For that, two prices must be tried side by side (an A/B test).
>
> The data in this study has no prices, so nothing here was measured for pricing.{{/domain}}

Slides: [this part on the slide deck]({{public}}metrics_slides.html#other-fields)

## 💡 10. Take-aways by role

{{gist:For data scientists: judge a model by the decision it feeds, report every gap with its chances, and attack your own result. For managers: ask what each kind of mistake costs before you ask which model is best.}}

**🔬 Message to data scientists and analysts:**

- Decide first what the model is for: a number, a yes or no, or a cost. Judge it by that.
- Try training for it directly. But keep the error-trained model with a simple correction as the opponent to beat.
- Test on many rolling periods that cover a full year, and compare models in pairs on the same periods.
- Report every gap with its range and three chances (better, practically the same, worse).
- Write down before you look how small a gap is "the same" and what makes a winner. I wrote my rule too late. Do better.
- Then attack your own result. Here one design choice, where the training history starts, changed the picture: on the full history gradient boosting wins by the rule, but from a later start Prophet is level with it at default settings. A longer test alone would not have shown why.

**💼 Message to managers and business teams:** {{domain:mgr_message}}ask "what does each kind of mistake cost us?" before asking "which model is best?". And ask your data scientists two more questions: over how many months was this tested, and what happens to the model when the history is not clean? {{x:manager_cost_sentence}}{{/domain}}

**Interactive slides:** every metric explained, hover for definitions: [metrics slide deck]({{public}}metrics_slides.html).

The study, all the code (models, metrics, classifier and charts) and an interactive explorer: [github.com/S-Moha-M-Kashani/{{name}}]({{repo}})

Data: [Kaggle, Store Sales – Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting/data) (Corporación Favorita).

## 🔬 11. How research does it: methods and references

{{gist:Most standard checks from forecasting research were done here: rolling tests [ref. @tashman2000], paired comparisons [ref. @demsar2006] [ref. @diebold1995] [ref. @harvey1997], chances instead of a plain yes or no [ref. @benavoli2017] [ref. @lakens2017], and scores matched to costs [ref. @hand2009]. Sections 11.1 to 11.3 show what published studies report. Still open: a rule fixed before any score is seen.}}

How does published research answer the questions of this guide? Here are the standard methods, what each one says, and how far this study follows it.

{{plain:Most standard checks from research were done here. The few that are still open are listed at the bottom.}}
{{for:ds}}
![How research does it](metrics-research.png)

*One row per question: what research recommends, the source, and how far this study follows it. Green: done. Amber: done in part. Grey: still open. [📖 Words explained](#words-explained)*

**Added in this version:** 13 periods over a full year instead of three; exponential smoothing as a third model, a neural network (the TFT) as a fourth, and tuned settings for two; a winner rule with a rank test, a correction for many comparisons and a block bootstrap; the Diebold–Mariano test; a split by families with near-empty months. **Still open:** a rule registered before any score is seen, resampling whole stores instead of series, demand instead of sales, and a stock model with carryover.

### 🔬 11.1 The metric sheet: what published studies did with these metrics

Pick a published study. The table lists every metric of this guide and shows, for that study, the baseline it was compared with, the value it reported, what the value means and what the authors concluded. A metric the study did not use says so. Each study is a paper in a journal; the values come from the paper itself, with the table or page where they stand.

{{evidence:sheet}}

### 🔬 11.2 What is a good value? It depends on the use case

There is no good value in general. The table shows real numbers from the studies above, next to this study's own result. The rows use different scores, horizons and levels of detail, so they are not sorted, and one row cannot be set against another.

{{evidence:good}}

### 🔬 11.3 The competitions: judged by which metric, and what did the winners reach?

Forecasting competitions show which score decides who wins. The table covers the competitions whose journal paper could be read in full; M4 is taken from a review (Petropoulos 2022), because its own paper could not be read in full; the M5 uncertainty competition is left out for the same reason. None of the judging scores says what a miss costs a business, which is what section 6 adds.

{{evidence:comps}}

**References**

1. @tashman2000 Tashman, L. J. (2000). [Out-of-sample tests of forecasting accuracy: an analysis and review](https://doi.org/10.1016/S0169-2070(00)00065-0). *International Journal of Forecasting*, 16(4), 437–450.
2. @gneiting2011 Gneiting, T. (2011). [Making and evaluating point forecasts](https://doi.org/10.1198/jasa.2011.r10138). *Journal of the American Statistical Association*, 106(494), 746–762.
3. @hewamalage2023 Hewamalage, H., Ackermann, K., and Bergmeir, C. (2023). [Forecast evaluation for data scientists: common pitfalls and best practices](https://doi.org/10.1007/s10618-022-00894-5). *Data Mining and Knowledge Discovery*, 37(2), 788–832.
4. @demsar2006 Demšar, J. (2006). [Statistical comparisons of classifiers over multiple data sets](https://www.jmlr.org/papers/v7/demsar06a.html). *Journal of Machine Learning Research*, 7, 1–30.
5. @diebold1995 Diebold, F. X., and Mariano, R. S. (1995). [Comparing predictive accuracy](https://econpapers.repec.org/RePEc:bes:jnlbes:v:13:y:1995:i:3:p:253-63). *Journal of Business & Economic Statistics*, 13(3), 253–263.
6. @harvey1997 Harvey, D., Leybourne, S., and Newbold, P. (1997). [Testing the equality of prediction mean squared errors](https://doi.org/10.1016/S0169-2070(96)00719-4). *International Journal of Forecasting*, 13(2), 281–291.
7. @benavoli2017 Benavoli, A., Corani, G., Demšar, J., and Zaffalon, M. (2017). [Time for a change: a tutorial for comparing multiple classifiers through Bayesian analysis](https://www.jmlr.org/papers/v18/16-305.html). *Journal of Machine Learning Research*, 18(77).
8. @lakens2017 Lakens, D. (2017). [Equivalence tests: a practical primer for t tests, correlations, and meta-analyses](https://doi.org/10.1177/1948550617697177). *Social Psychological and Personality Science*, 8(4), 355–362.
9. @hyndman2006 Hyndman, R. J., and Koehler, A. B. (2006). [Another look at measures of forecast accuracy](https://doi.org/10.1016/j.ijforecast.2006.03.001). *International Journal of Forecasting*, 22(4), 679–688.
10. @gneiting2007 Gneiting, T., Balabdaoui, F., and Raftery, A. E. (2007). [Probabilistic forecasts, calibration and sharpness](https://ideas.repec.org/a/bla/jorssb/v69y2007i2p243-268.html). *Journal of the Royal Statistical Society: Series B*, 69(2), 243–268.
11. @hong2016 Hong, T., Pinson, P., Fan, S., Zareipour, H., Troccoli, A., and Hyndman, R. J. (2016). [Probabilistic energy forecasting: Global Energy Forecasting Competition 2014 and beyond](https://doi.org/10.1016/j.ijforecast.2016.02.001). *International Journal of Forecasting*, 32(3), 896–913.
12. @chicco2020 Chicco, D., and Jurman, G. (2020). [The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation](https://doi.org/10.1186/s12864-019-6413-7). *BMC Genomics*, 21, 6.
13. @saito2015 Saito, T., and Rehmsmeier, M. (2015). [The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets](https://doi.org/10.1371/journal.pone.0118432). *PLoS ONE*, 10(3), e0118432.
14. @vancalster2019 Van Calster, B., McLernon, D. J., van Smeden, M., Wynants, L., and Steyerberg, E. W. (2019). [Calibration: the Achilles heel of predictive analytics](https://doi.org/10.1186/s12916-019-1466-7). *BMC Medicine*, 17, 230.
15. @hand2009 Hand, D. J. (2009). [Measuring classifier performance: a coherent alternative to the area under the ROC curve](https://doi.org/10.1007/s10994-009-5119-5). *Machine Learning*, 77(1), 103–123.
16. @arrow1951 Arrow, K. J., Harris, T., and Marschak, J. (1951). [Optimal inventory policy](https://www.jstor.org/stable/1906813). *Econometrica*, 19(3), 250–272.
17. @qin2011 Qin, Y., Wang, R., Vakharia, A. J., Chen, Y., and Seref, M. M. H. (2011). [The newsvendor problem: review and directions for future research](https://doi.org/10.1016/j.ejor.2010.11.024). *European Journal of Operational Research*, 213(2), 361–374.
18. @huber2019 Huber, J., Müller, S., Fleischmann, M., and Stuckenschmidt, H. (2019). [A data-driven newsvendor problem: from data to decision](https://doi.org/10.1016/j.ejor.2019.04.043). *European Journal of Operational Research*, 278(3), 904–915.
19. @kourentzes2020 Kourentzes, N., Trapero, J. R., and Barrow, D. K. (2020). [Optimising forecasting models for inventory planning](https://doi.org/10.1016/j.ijpe.2019.107597). *International Journal of Production Economics*, 225, 107597.
20. @fildes2022 Fildes, R., Ma, S., and Kolassa, S. (2022). [Retail forecasting: research and practice](https://doi.org/10.1016/j.ijforecast.2019.06.004). *International Journal of Forecasting*, 38(4), 1283–1318.
21. @lim2021 Lim, B., Arık, S. Ö., Loeff, N., and Pfister, T. (2021). [Temporal Fusion Transformers for interpretable multi-horizon time series forecasting](https://doi.org/10.1016/j.ijforecast.2021.03.012). *International Journal of Forecasting*, 37(4), 1748–1764.
22. @m5 Makridakis, S., Spiliotis, E., and Assimakopoulos, V. (2022). [M5 accuracy competition: results, findings, and conclusions](https://doi.org/10.1016/j.ijforecast.2021.11.013). *International Journal of Forecasting*, 38(4), 1346–1364.
23. @ban2019 Ban, G.-Y., and Rudin, C. (2019). [The big data newsvendor: practical insights from machine learning](https://doi.org/10.1287/opre.2018.1757). *Operations Research*, 67(1), 90–108.
24. @syntetos2015 Syntetos, A. A., Babai, M. Z., and Gardner, E. S. (2015). [Forecasting intermittent inventory demands: simple parametric methods vs. bootstrapping](https://doi.org/10.1016/j.jbusres.2015.03.034). *Journal of Business Research*, 68(8), 1746–1752.
25. @asheim2019 Asheim, A., Bache-Wiig Bjørnsen, L. P., Næss-Pleym, L. E., Uleberg, O., Dale, J., and Nilsen, S. M. (2019). [Real-time forecasting of emergency department arrivals using prehospital data](https://doi.org/10.1186/s12873-019-0256-z). *BMC Emergency Medicine*, 19, 42.
26. @tofallis2015 Tofallis, C. (2015). [A better measure of relative prediction accuracy for model selection and model estimation](https://doi.org/10.1057/jors.2014.103). *Journal of the Operational Research Society*, 66(8), 1352–1362.
27. @gneiting2007s Gneiting, T., and Raftery, A. E. (2007). [Strictly proper scoring rules, prediction, and estimation](https://doi.org/10.1198/016214506000001437). *Journal of the American Statistical Association*, 102(477), 359–378.
28. @brier1950 Brier, G. W. (1950). [Verification of forecasts expressed in terms of probability](https://doi.org/10.1175/1520-0493%281950%29078%3C0001%3AVOFEIT%3E2.0.CO%3B2). *Monthly Weather Review*, 78(1), 1–3.
29. @petropoulos2022 Petropoulos, F., Apiletti, D., Assimakopoulos, V., et al. (2022). [Forecasting: theory and practice](https://doi.org/10.1016/j.ijforecast.2021.11.001). *International Journal of Forecasting*, 38(3), 705–871.

## 🔬 12. For data scientists and analysts: full tables, more checks, all limits

This part is for readers who want to check the work. It adds nothing new to the story.

### 🔬 12.1 The score of every period

WAPE of every forecast in each of the 13 periods (779-day history) and in the final test. Prophet's average is pulled up by a few extreme periods, so its middle period (the median, {{md:P|WAPE|pct1}}) says more than its average ({{m:P|WAPE|pct1}}). Even the median is worse than the weekday average ({{md:W|WAPE|pct1}}).

{{for:ds}}
{{x:table_windows}}

### 🔬 12.2 More checks on the winner

**The same three periods.** The three periods that the first version of this study used show the effect of the history most directly. Only the start of the history differs between the columns:

{{for:ds}}
{{x:table_three}}

**Which families.** A second way to look at the history: split the families, using the raw sales only and never the forecasts, into {{x:n_gap}} families with at least one month below 60% of their usual month ({{x:gap_share}} of sales) and the rest ({{x:nogap_share}} of sales). This uses the 779-day history.

{{for:ds}}
{{x:table_gap}}

On the families without such months, Prophet and gradient boosting cannot be told apart at this line (chances for default settings: {{x:p3_nogap_PG}}). But the line is my choice, and the answer moves with it:

{{for:ds}}
{{x:table_gap_thresholds}}

The split by families is a rough tool. {{x:gap_lines_sentence}} The second run in section 2.5 is the cleaner check, because it changes one thing only.

**Without Christmas.** Leave out the period that starts on 7 December. The result of the rule stays the same under the same rule: no single winner.

**Closed days.** {{x:closed_sentence}}

**Tuning.** Tuned gradient boosting improved from {{m:G|WAPE|pct1}} to {{m:GT|WAPE|pct1}} over the year, and from {{t:G|WAPE|pct1}} to {{t:GT|WAPE|pct1}} in the final test. Tuned Prophet looked better over the year ({{m:P|WAPE|pct1}} to {{m:PT|WAPE|pct1}}) but was worse in the final test ({{t:P|WAPE|pct1}} to {{t:PT|WAPE|pct1}}). A gain measured on the periods that chose the settings is not proof.

**The TFT against gradient boosting.** Both with default settings, scored on the 13 periods:

{{for:ds}}
{{x:table_tft_gb}}

### 🔬 12.3 All limits

- **The start of the history decides how big Prophet's loss is.** With the 779-day history Prophet breaks down; with a history from June 2015 it matches gradient boosting with default settings (section 2.5). The months that cause this look like sales that were not recorded. I kept them as data and show both runs. The line for "near-empty" in the family split (a month below 60% of the usual month) is my choice, and the split's answer moves with it.
- **The winner rule is post-hoc.** I wrote it after I had seen a first table of yearly scores. The zone (2%), the number of draws and the random seed were fixed earlier, and the rule uses one main metric. With the Diebold–Mariano test as the gate, even more forecasts could not be told apart from the leaders (section 2.4).
- **Thirteen periods are more than three, and still few.** Neighbouring periods share most of their training days, and series of one product family move together. The block bootstrap and the family bootstrap cover part of that. The chances are shares of bootstrap draws, and they are probably too sure. The rank tests come from a reference about independent data sets [ref. @demsar2006], which these periods are not, and the candidate is picked on the same data that then tests it.
- **Tuning used the same 13 periods, and the effort was not equal.** {{x:tuning_effort_sentence}} The yearly scores of the tuned models are too good by an unknown amount. The final test is the fair number for them, and it is one period.
- **The final test was not unseen.** It is one period, its history length gave the 779 days, and the default settings of both main models come from the first version of this study, which looked at it. No model was trained on the days it was scored on. Treat all scores as development backtests, not as a final exam.
- **The TFT is untuned, and it was run in one setting only.** {{x:tft_refit_sentence}} It is not in the alarm scores of section 5. It was not run with the history from June 2015 (section 2.5), and its 80% range is too narrow (coverage {{m:T|coverage_sold|pct1}} against a target of 80%), which weakens its cost level in section 6.2. A tuned TFT is future work.
- **The models do not get the same treatment in every detail.** Around the earthquake of April 2016 each model handles the unusual weeks in its own way, as in the first version of the study. ETS chooses its own form and gets no holidays and no promotions.
- **Closed days are scored as zero sales.** Section 12.2 gives the size of this. Dropping those days does not change the result of the rule, but it lowers every model's error.
- **The cost sections use the 779-day history only.** The models trained for single order levels were not run a second time with the history from June 2015. So the year-long cost gap between Prophet and gradient boosting in section 6 is a result about that history, and the final test points the other way.
- {{domain:limit_promo}}**Promotions known in advance.** All models that use promotions were given the real promotion calendar for all 28 days, while a store would usually know only part of it. They probably look more accurate than they would in a store.{{/domain}}
- {{domain:limit_demand12}}**Sales, not demand.** If a shelf was empty, we do not see what customers wanted. "Too many" and "too few" are errors against sales, so shortages are under-counted, and the cost of ordering low (as the 30% cost level does) is probably understated.{{/domain}}
- The €20, €10 and other prices are invented, and equal for every product, as are the shortage and leftover costs in section 6. The 20% surge line, the 10-unit minimum and the 56-day rule for new stores are my choices too. "Usual sales" for a surge are the four weeks before the period starts, also for its last days, so late surges include some seasonal drift. The net gains show the method, not real profit.
- **Cut-offs and markups were chosen with hindsight.** The alarm cut-offs were chosen on all 13 periods, and each period's flat markup was tuned on the other twelve, later ones included. For the cut-off I checked the size of this, and the result is in section 5.8.
- The classifier sees the most recent four weeks of sales for every day ahead. The gradient boosting sales model uses, for each day, only sales that are at least 28 days old. Part of the classifier's lead may come from that, not from being a classifier.
- **The order levels drift, and they cross.** Over the year the model trained for the 30% level landed close to 30%. In the final test it landed at about 37%. The levels are trained one by one, so on some rows a lower level lies above a higher one. And Prophet's tuned markup sits at the lowest value I allowed in most periods, so a wider search could change its cost.
- **No carryover model.** The order costs treat every period on its own: what is left over is counted as lost. That is why the cost claim covers fresh food only; for long-lasting goods a stock model with carryover would give smaller costs and smaller savings.
- {{domain:limit_units}}**Family-level units.** A product family mixes many products and units (pieces, kilos, bottles), and stores order single products, not families. One price per unit for a whole family makes the euro totals an illustration, not a cost estimate, and real savings per product could be larger or smaller.{{/domain}}

## 📖 13. Words explained

{{gist:Every technical word of the guide in plain language, with its formula where it has one.}}

The technical words, labels and short names used in the text, the pictures and the cards, in plain language. In alphabetical order. The brackets say where each word is used most.

- **✓ / ✗**: on a card, ✓ means the final test agrees with the 13 periods on which model is better, and ✗ means it points the other way. (cards, from section 3.1)
- **± (spread)**: how much a score moves from period to period, measured as one standard deviation. "20% ± 5" means an average of 20% that typically moves about 5 points up or down. (everywhere)
- **90% range**: the range that holds the gap, or the saving, in 90 of every 100 bootstrap replays. A range that stays on one side of zero points to a real difference. (section 2.3, cards)
- **Accuracy**: the share of all yes/no answers that are right, alarms and non-alarms together. (section 5.2)
- **Ahead (clearly better)**: one side is called ahead only if its chance is at least 95% in the bootstrap, at least 95% again in the 3-period block check, and stays the largest of the three chances when the zone is set anywhere from 1% to 5%. To win overall, the winner rule also needs Holm p below 0.05 against every rival. (sections 2.3, 2.4, cards)
- **Alarm**: a yes answer: "expect a surge". A **hit** (true positive) is an alarm followed by a surge, a **false alarm** (false positive) is an alarm without a surge, and a **missed surge** (false negative) is a surge without an alarm. (section 5.1)
- **Always no surge**: a lazy rule that never raises an alarm. It shows how high accuracy can be without catching a single surge. (section 5.2)
- **AUC (area under the ROC curve)**: pick one surge and one normal case at random. AUC is how often the model ranks the surge higher. 0.5 is guessing, 1 is perfect. (section 5.6)
- **Average rank (mean rank)**: in every period the eight forecasts are ranked by WAPE, 1 for the best. The average rank is the mean of these 13 ranks, so lower is better. (section 2.4)
- **Bar cut**: a bar far longer than the others is cut at the edge of the chart and marked with white strokes. Its true value is written next to it. (charts in sections 3 to 5)
- **Baseline**: the simple rule every model has to beat. Here it is the weekday average. (section 1)
- **Bias (lean)**: whether the forecast leans too high (positive) or too low (negative), as a share of total sales. (section 3.3)
- **Block bootstrap ("Check in 3-period blocks")**: the bootstrap repeated while drawing three neighbouring periods together, because neighbouring periods share most of their training days. The card shows its three chances: first better / practically the same / second better. (section 2.3, cards)
- **Bootstrap (paired bootstrap, draw, replay)**: replaying the year many times with reshuffled data. Each draw picks 13 periods at random, where the same period can be picked twice (with replacement), and the series inside each period again. Both models are scored on the same draw, and this is repeated 2,000 times. (section 2.3)
- **Calibrated**: a model whose percentages match reality. Of the cases it gives 25%, about 25% really happen. (sections 5.7, 5.8)
- **Candidate**: the model with the best average rank. The winner rule then tests it against every rival. (section 2.4)
- **Chances (three chances)**: the shares of bootstrap replays in which A is clearly better, the two are practically the same, or B is clearly better. They add up to 100%. (section 2.3)
- **Classification, regression**: predicting a yes or no is classification. Predicting a number is regression. (section 5.1)
- **Classifier**: a model trained directly on a yes/no question. Here it gives the chance of a surge for every store, product family and day. (section 5.7)
- **Closed day**: a day on which a store sold nothing in any product family. Such days are scored as zero sales. (section 12.2)
- **Confusion matrix**: the table that counts the four outcomes of a yes/no answer: hits, false alarms, missed surges and correct "no"s. (section 5.1)
- **Cost level (newsvendor critical ratio)**: the textbook best order level when a shortage and a leftover cost different amounts: shortage cost ÷ (shortage cost + leftover cost). With a shortage at €0.30 and a leftover at €0.70 it is 30%. (section 6.2)
- **Coverage**: how often the real value falls inside the forecast's range. An 80% range should catch about 80%. (section 4.1)
- **Critical difference (Nemenyi)**: on the average-rank chart, two models whose average ranks are further apart than this bar differ by more than chance would explain (at the 5% level). (section 2.4)
- **Cut-off (threshold)**: how sure the model must be before it raises an alarm, for example a 33% chance of a surge. (section 5.7)
- **Default settings**: a model run with its usual settings, without a search for better ones. (section 1)
- **Diebold–Mariano test**: a classic test of whether the average gap in error between two forecasts is zero. It allows neighbouring periods to be related, and here it uses a correction for small samples. (section 2.4)
- **ETS (exponential smoothing)**: a classic forecasting method that gives recent days more weight than older ones. One model per series. (section 1)
- **F, A, Σ**: in the formulas, F is the forecast, A is the actual value (sales), and Σ means "add them all up". (section 7)
- **F1**: one number that combines precision and recall (their harmonic mean). It is high only when both are high. (section 5.5)
- **Family bootstrap**: the bootstrap run a third time, drawing whole product families, because the stores of one family often miss together. (section 2.3)
- **Final test**: one more 28-day period after the 13 periods, 19 July to 15 August 2017. No model was trained on its days. It is a last check, not an exam. (section 2.1)
- **Flat markup**: the middle forecast plus or minus one fixed percentage, as many planners do by hand. Here the percentage is tuned on the other twelve periods. (section 6.2)
- **Friedman test**: a test of whether the ranks of all models differ more than chance allows. (section 2.4)
- **Gap ("Gap A − B"), mean gap, median gap**: the gap is the first model's score minus the second model's score. The mean gap is the average of A minus the average of B over the 13 periods. The median gap is the middle one of the 13 period gaps. With "lower is better", a negative gap means the first model is better. (sections 2.2, 2.4, cards)
- **GB**: short for gradient boosting on the cards. (cards)
- **Gradient boosting**: a machine-learning method that adds up many small decision trees. Here one model is shared by all series. (section 1)
- **History (training history)**: the past days a model learns from. The **779-day history** is the 779 days before each period. The **history from June 2015** starts every run on 1 June 2015, after the near-empty months. (sections 2.1, 2.5)
- **Holm correction, Holm p**: when one model is tested against several rivals, some small p-values appear by luck alone. The Holm correction makes each p-value stricter, more so the more rivals there are. A Holm p below 0.05 counts as a real difference. (section 2.4)
- **In-sample, out-of-sample**: in-sample means chosen and scored on the same periods, which flatters the result. Out-of-sample means scored on days that were not used to choose it. (sections 5.8, 12.3)
- **k€ (thousand euros)**: a cost written in thousands of euros, so €500k is €500,000. (cost cards)
- {{domain:gl_leftover}}**Leftover, shortage**: a leftover is a unit ordered but not sold (too much). A shortage is a unit wanted but missing (too little). Textbooks call their costs overage and underage. (sections 5.8, 6){{/domain}}
- **MAE (mean absolute error)**: the average miss in units, with the plus and minus signs ignored. (section 3.1)
- **MAPE (mean absolute percentage error)**: the average percentage miss per row, where every row counts the same, however small. (section 3.5)
- **MASE (mean absolute scaled error)**: the error divided by the error of repeating last week on the training days. 1 means "as good as repeating last week", lower is better. (section 2.4)
- **Median (middle period)**: the middle value when the 13 scores are sorted. One wild period moves it less than the average. (section 12.1)
- **Middle forecast (P50)**: the forecast in the middle of the range: sales should fall below it half of the time. (section 6)
- **Near-empty months**: months in 2014 and early 2015 in which whole product families show almost no recorded sales. (section 2.5)
- **Net gain**: the money an alarm earns compared with never acting: hits × €20 − false alarms × €10, with the invented prices of this guide. (section 5.8)
- **No clear winner, leans to**: neither side reached the bar for "ahead". "Leans to X, n%" names the side with the largest chance and that chance. (cards, sections 3 to 6)
- **Off the scale**: a value above the top (or beyond the edge) of the chart's axis. It is drawn at the edge with a triangle or an arrow, and its true value is written in the box. (section 1, section 2.4)
- **Order level, quantile, P10 / P50 / P90**: an order level of 30% is the amount that sales should stay below 30% of the time. That amount is the 30% quantile. P10, P50 and P90 are the 10%, 50% and 90% levels. (sections 4.2, 6.2)
- **p, p-value**: the chance of seeing a gap at least this large if the two models were really equal. Below 0.05 is usually called a real difference. Here it is a rough guide only, because the periods overlap. (section 2.4)
- **Paired comparison**: comparing two models period by period, on the same days, so a hard month drops out of the gap. (section 2.2)
- **Period**: one 28-day stretch that is forecast and scored. The test uses 13 periods in a row, from 20 July 2016 to 18 July 2017, plus the final test. (section 2.1)
- **Pinball loss**: a score for one edge of a range. For the upper edge (P90), a unit of sales above the edge costs nine times as much as a unit of empty space below it. Lower is better. (section 4.2)
- **Practically the same (zone)**: the gap is too small to matter: under 2% of the better score. For bias the zone is 0.5 points, for order cost ±2% of the cost. The zone was fixed before the chances were computed. (section 2.3)
- **Precision**: of all alarms, the share that were real surges. (section 5.3)
- **Price ratio**: the price of a missing unit ÷ the price of a leftover unit. (section 6.2)
- **Prophet**: a forecasting tool from Meta. One model per series, with trend, weekly and yearly patterns, holidays and promotions. (section 1)
- **R² (R squared)**: how much better the model is than always predicting the overall average. 1 is perfect, 0 is no better, below 0 is worse. (section 3.7)
- **Rank**: a model's place in one period, 1 for the lowest WAPE. (section 2.4)
- **Recall**: of all real surges, the share that got an alarm. (section 5.4)
- **Rival**: every other model the candidate is compared with. (section 2.4)
- **RMSE (root mean squared error)**: squares each miss, takes the average, then the square root. Big misses count extra. (section 3.2)
- **RMSLE (root mean squared logarithmic error)**: like RMSE, but on a log scale, so it compares proportions instead of units. (section 3.6)
- **Rolling test (rolling cross-validation)**: train on the past only, forecast the next 28 days, move forward 28 days and repeat. Also called cross-validation in the charts. (section 2.1)
- **Row**: one store, one product family and one day. (section 3.5)
- **Series (time series)**: the daily sales of one product family in one store. There are 1,782 of them. (section 1)
- **Standard deviation**: see ± (spread). (section 2.3)
- **Surge, surge line**: a surge is a day with sales at least 20% above the usual sales for that weekday. The surge line is that 20% mark. (section 5.1)
- **TFT (temporal fusion transformer)**: a neural network for forecasting, one model shared by all series. Here it runs with default settings, untuned, and it takes far longer to train than gradient boosting. (sections 1, 2.4)
- **Tuned settings (hyperparameter tuning)**: the model's settings chosen by a search on the 13 periods. "Tuned" models were run with these settings. (sections 1, 2.4)
- **WAPE (weighted absolute percentage error)**: all missed units divided by all units sold: units missed per 100 sold. The main score of this guide. (section 3.4)
- **Weekday average (weekday mean)**: the forecast for each coming Monday is the average of the last four Mondays, and the same for every weekday. The baseline. (section 1)
- **Whisker**: the thin black line through a bar. It shows ± one spread around the average. (section 2.3)
- **Wilcoxon test (signed-rank test)**: a test on the 13 paired gaps. It sorts the gaps by size, ignores how big each one is, and looks at which model each gap favours. So one wild period cannot decide it. (section 2.2)
- **Wins ("ahead in k of 13")**: the number of the 13 periods in which a model had the better score. (section 2.2)
- **Young-store rule**: a store counts only once it has sold for 56 days before a period starts. (section 2.1)

[↑ Back to top](#top)
