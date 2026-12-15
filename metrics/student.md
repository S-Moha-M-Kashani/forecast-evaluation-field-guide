The student parts of the guide: more scores and exercises, shown at the levels "Student" and "Data scientist or analyst".
build.py puts each block where article.md has a line {{student:KEY}}. The numbers use the placeholders of course.py
({{m:…}}, {{t:…}}, {{x:…}}, {{tab:…}}). An exercise is ':::ex Title', the question, ':::answer', the answer, ':::'.
The first line of a block is its title. The exercises here are the retail versions; every field file (domains/<field>.md)
gives each exercise again as a case of its field, in a section '=== ex N ==='.

=== s1 ===
Practice: choose the question first

:::ex Exercise 1

**In plain words.** A *tray* is the flat box in which the fruit arrives, and the unit a supermarket orders. *Sold at a discount* means sold at a lower price so that it goes before it spoils.

A supermarket forecasts how many trays of strawberries to order each week. A few trays too many are sold at a discount on the last day. A large surplus cannot be sold in time and is thrown away. Which of A, B and C is the worst forecaster for the supermarket, and why?

:::answer

A. Its one big miss is 30 trays too many in week 5. A discount cannot clear that many, so most of them are thrown away. B and C are never off by more than 10, which the discount can absorb. For the supermarket, the size of the worst week matters more than the average.

:::

=== s2 ===
Practice: a fair test

:::ex Exercise 2

A colleague trains a sales model on 2015 to 2017, then reports its error on a random 20% of the same days. What is wrong, and how would you fix it?

:::answer

Random days mix past and future: the model learns from a Wednesday's sales and is tested on the Tuesday before it. Real forecasts never know the future. Train on days before a start date, test on the days after it, and repeat for many start dates.

:::

=== s3 ===
Three more error scores, all seven forecasts, and practice

The comparison cards in sections 3 to 5 compare two or three models. Here every score is shown for all seven forecasts, with three scores the cards leave out. Each cell is the average of the {{x:N}} periods ± its spread, with the final test in brackets. The best average of a column is in bold.

**MedAE: the typical miss.** Sort the misses without their signs and take the middle one (the median absolute error). A: 0, 0, 0, 0, 30, so **0**. B: **8**. C: 0, 10, 10, 10, 10, so **10**. The middle value ignores rare large misses completely.

{{tab:size}}

- **MedAE is small, MAE is large.** Gradient boosting's typical series-day misses by {{m:G|MedAE|u1}} units, its average miss is {{m:G|MAE|u1}}. A few huge series pull the average up.
- **Use MedAE** to describe a typical day, never alone: it is blind to the rare disaster.

**sMAPE: a percent error that stays between 0% and 200%.** It works like MAPE, but divides each miss by the average of forecast and actual (the symmetric mean absolute percentage error). On a day with zero sales, any forecast above zero scores the maximum, 200%.

{{tab:percent}}

- **sMAPE reverses the ranking:** {{x:smape_best}} is best and {{x:smape_last}} is worst. Many rows have zero sales. A simple rule copies those zeros exactly and scores 0% there. Gradient boosting almost always forecasts a small positive number, which sMAPE marks 200% wrong.
- **Avoid sMAPE** when many days have zero sales: it still divides by a number close to zero when the actual is near zero [ref. @hyndman2006].

**MASE: better than "same weekday last week"?** Divide each series' MAE by the miss of that simple rule, measured on the 8 weeks before the forecast starts. Then average over the series (the mean absolute scaled error). Below 1 means better than the rule; above 1, worse. Every series counts the same, whatever its size [ref. @hyndman2006].

{{tab:relative}}

- **Over the year,** {{x:mase_best}} is best, and untuned gradient boosting is also below 1 on average ({{m:G|MASE|d2}}).
- **In the final test every model is above 1** (the lowest is {{x:mase_test_min}}). That is not a disaster: the simple rule looks 7 days ahead in calm weeks, while the models look up to 28 days ahead. Compare models within one period, not one period with another.
- **R² looks high too easily.** The flat forecast of section 3.7 shows it: stores and products differ hugely in size.
- **Use MASE** to compare series of very different size.

:::ex Exercise 3: the size of the miss

Forecast D misses by 0, 0, 0, 0 and 50 units. Compute its MAE, MedAE and RMSE. Which of A, B, C and D does each score pick as worst?

:::answer

MAE = 10, MedAE = 0, RMSE = √(2,500 ÷ 5) = 22.4. MAE: D is worst (10). MedAE: C is worst (10), and D looks perfect. RMSE: D is worst by far. Only RMSE warns you about D's disaster week.

:::

:::ex Exercise 4: the lean

**In plain words.** *Fresh food* is food that spoils within days, such as fruit, bread and fish.

A model has a bias of −5% on fresh food. What will a store that orders exactly the forecast notice?

:::answer

On average it orders 5% too little, so shelves run empty more often than they overflow. Bias does not say how often or by how much on a given day; an error score does.

:::

:::ex Exercise 5: two percentages

A product sells 0 units on Monday and 100 on Tuesday. Forecast X says 1 and 100. Forecast Y says 0 and 90. Which one does sMAPE prefer, and which does WAPE prefer?

:::answer

sMAPE: X scores 200% on Monday and 0% on Tuesday, an average of 100%. Y scores 0% and about 10.5%, an average of 5.3%. sMAPE prefers Y. WAPE: X misses 1 unit out of 100 (1%), Y misses 10 (10%). WAPE prefers X. One unit on a zero day decides sMAPE.

:::

:::ex Exercise 6: better than what?

A model's MASE is 0.75 for bread and 1.20 for seafood. What does that mean in plain words?

:::answer

For bread, the model's average miss is 25% smaller than that of "same day last week". For seafood it is 20% larger, so for seafood the simple rule would have been better.

:::

=== s4 ===
Two more range scores, and practice

A range has a lower edge, **P10** (sales should be below it only 10% of the time), and an upper edge, **P90**. Together they should catch the real value 80% of the time.

**Width: how wide the range is on average.** Narrow is useful, as long as coverage holds.

**Interval score: the whole range in one number.** It is the width, plus a penalty of 10 times every unit by which the real value falls outside (the penalty is 2 divided by the 20% of cases that may miss) [ref. @gneiting2007s]. Narrow and honest wins.

{{tab:ranges}}

- **No range is exactly honest.** Prophet's is too narrow, and those of gradient boosting and ETS are too wide (section 4.1).
- **ETS has the highest coverage and still a poor pinball loss.** It covers the truth only because its range is very wide.
- **Use width** only next to coverage. **Use the interval score** to compare whole 80% ranges.

:::ex Exercise 7: one edge

The P90 edge of a product is 120 units. Sales are 150 on one day and 100 on another. Compute the pinball loss of each day.

:::answer

Sales above the edge: 0.9 × (150 − 120) = 27. Sales below: 0.1 × (120 − 100) = 2. Being 30 too low costs far more than being 20 too high, as a 90% edge should.

:::

=== s5 ===
Seven more yes-or-no scores, and practice

The tables below compare five ways of answering "surge or not?": always saying no, a line through each sales forecast, and a model trained on the yes/no question itself (a classifier, section 5.7). "At 50%" and "at 33%" are the chance from which the classifier raises an alarm.

**Three more scores from the four boxes**

- **Specificity.** Of all normal days, how many passed quietly? TN ÷ (TN + FP).
- **Balanced accuracy.** The average of recall and specificity, so the rare answer counts as much as the common one.
- **MCC (Matthews correlation coefficient).** Uses all four boxes, and is high only if all four are good [ref. @chicco2020]. 0 is guessing, 1 is perfect. Hard to fool when one answer is rare.

{{tab:yesno}}

- **Accuracy rewards doing nothing.** Someone who always says "no surge" scores {{x:lazy}}, without catching a single surge. Balanced accuracy and MCC expose this: the lazy answer scores 50% and 0.
- **Same model, different cut-off, different winner.** The classifier at 50% has the best accuracy and precision, but it catches only {{x:cls_rec50}} of the surges. At 33% it catches {{x:cls_rec33}}, with the best F1 and MCC.
- **Use MCC or balanced accuracy** for one fair number when the event is rare.

**PR-AUC: ranking, with the eye on the rare event.** It is the average precision you get as you lower the line step by step (the area under the precision-recall curve). Guessing scores the share of surges, here about {{x:pr_guess}}. It is stricter than AUC (ROC-AUC) when events are rare [ref. @saito2015].

{{tab:ranking}}

- **The classifier ranks best by both.** Its two rows are the same: the cut-off does not change the ranking.
- **Prefer PR-AUC** when the event is rare.

**Three checks on a probability.** A classifier gives a chance, such as "35% chance of a surge". A chance is only useful if it is honest.

- **Calibration.** Group the cases by the chance the model gave them. In each group, compare the average chance with how often the event really happened.
- **Brier score.** The average of (probability − outcome)², where the outcome is 1 for a surge and 0 otherwise. 0 is perfect [ref. @brier1950].
- **Log loss (cross-entropy).** It punishes confident mistakes hard: saying 99% for something that does not happen costs far more than saying 60%. 0 is perfect.

{{tab:calibration}}

When the classifier says about a quarter, about a quarter of those cases really surge. Brier score and log loss need a reference. The honest lazy answer gives every case the same chance, the share of surges (the base rate):

{{tab:probability}}

- **Use calibration** before you turn a probability into a decision. **Use the Brier score** to compare probability models in plain terms. **Use log loss** when confident mistakes are especially costly.
- **Watch out:** a model can rank well (high AUC) and still give wrong probabilities. Then the cost rule of section 5.8 picks the wrong cut-off.

:::ex Exercise 8: precision and recall by hand

Compute Prophet's precision and recall yourself from these four boxes. What does each one tell a store manager who orders extra stock on every alarm?

{{tab:confusion}}

:::answer

Precision = TP ÷ (TP + FP) and recall = TP ÷ (TP + FN). Averaged over the periods, about {{x:prec_P}} of Prophet's alarms are real, and it catches about {{x:rec_P}} of the surges. Your pooled numbers will be close to these. For the store manager: about that share of the extra orders was needed, and the store was ready for about that share of the surges.

:::

:::ex Exercise 9: a rare event

**In plain words.** A *product-day* is one product in one store on one day. An *empty shelf* means that the product has run out (a stock-out).

A model warns that a product will run out tomorrow. It has ROC-AUC 0.95, but only 1 product-day in 1,000 ends with an empty shelf. Why can PR-AUC still be low?

:::answer

ROC-AUC compares the empty-shelf days with the huge number of normal days, and ranking 95% of those below an empty-shelf day sounds good. But 5% of a million normal days is 50,000 false alarms around 1,000 real ones, so precision is low at every line. PR-AUC shows that; ROC-AUC hides it.

:::

:::ex Exercise 10: an overconfident model

Model P says 90% for a sales surge that does not happen. Model Q says 60%. Compute each one's Brier score for that case.

:::answer

P: (0.9 − 0)² = 0.81. Q: (0.6 − 0)² = 0.36. The overconfident model pays more than twice as much.

:::

:::ex Exercise 11: where to cut

**In plain words.** *Extra stock* is more units than the usual order, bought to be ready for higher sales.

A store orders extra stock when the surge alarm rings. A false alarm costs €30 in stock that is thrown away, and a correct alarm gains €10 in extra sales. From what probability should the store act? What does that tell you about the alarm?

:::answer

30 ÷ (30 + 10) = 75%. Act only when a surge is very likely. Few cases will pass, so the alarm will rarely ring, and it may not be worth building at all.

:::

=== s6 ===
Practice: choose the level by the cost

:::ex Exercise 12: the bakery

**In plain words.** *Lost profit* is the money the bakery would have earned on a loaf it could not sell.

A missing unit of bread costs €1 in lost profit; a leftover loaf costs €3, because it is thrown away. Which level should the bakery order?

:::answer

1 ÷ (1 + 3) = 25%: the level sales stay below only a quarter of the time, well under the middle forecast. Leftovers are the expensive mistake, so order low.

:::

:::ex Exercise 13: too high or too low?

A shop sells tinned tomatoes, which keep for years. A missing tin loses €6 of profit and a customer's trust; a leftover tin costs €2 of storage. Which level should it order, and would the middle forecast be too high or too low for it?

:::answer

6 ÷ (6 + 2) = 75%. The middle forecast (50%) is too low: here the empty shelf is the expensive mistake, so order higher. The same shop orders low for bread and high for tins.

:::

=== s7 ===
The twelve extra scores at a glance, and a last exercise

| Score | Predicts | Question it answers | Formula | Best | Use it when | Weakness |
|---|---|---|---|---|---|---|
| **MedAE** | a number | Typical miss, in units | median of \|F − A\| | 0 | Describing a typical day | Blind to rare large misses |
| **sMAPE** | a number | Percentage miss, divided by the average of F and A | mean of 2\|F − A\| ÷ (\|F\| + \|A\|) | 0% | Comparing with published results | Any forecast on a zero day scores 200% |
| **MASE** | a number | Miss compared with "same day last week" | mean of MAE ÷ that rule's MAE on past weeks, per series | below 1 | Comparing series of different size | Depends on how calm the past weeks were |
| **Width** | a range | How wide the range is | mean of (P90 − P10) | narrow, if coverage holds | Judging usefulness | Means nothing without coverage |
| **Interval score** | a range | Width plus misses outside | (P90 − P10) + 10 × distance outside | 0 | Comparing whole 80% ranges | Hard to explain |
| **Specificity** | yes or no | Share of normal cases left alone | TN ÷ (TN + FP) | 1 | False alarms annoy people | Ignores missed events |
| **Balanced accuracy** | yes or no | Accuracy with both answers weighted equally | (recall + specificity) ÷ 2 | 1 | The event is rare | Ignores precision |
| **MCC** | yes or no | Agreement using all four boxes | (TP·TN − FP·FN) ÷ √((TP+FP)(TP+FN)(TN+FP)(TN+FN)) | 1 | One fair number for a rare event | Hard to explain |
| **PR-AUC** | yes or no | Average precision as the line is lowered | area under the precision-recall curve | 1 | Ranking rare events | Guessing scores the event share, not 0.5 |
| **Calibration** | a chance | Do X% predictions happen X% of the time? | compare per group | equal | Before using a chance to decide | Says nothing about ranking |
| **Brier score** | a chance | How close chances are to outcomes | mean of (p − outcome)² | 0 | Comparing probability models | Rare events make it look small |
| **Log loss** | a chance | Chances, with confident mistakes punished | −mean of log(p of what happened) | 0 | Confident mistakes are costly | One sure mistake can dominate |

**The order that works**

The six steps of section 9 hold. Add a seventh: try to break your own result. Change one design choice, such as where the history starts, and see if the answer holds. And fix the rule for the winner before you look at the scores.

:::ex Exercise 14: choose your scores

**In plain words.** A *supermarket chain* is a group of stores run by one company.

You forecast daily sales of fresh fish for a supermarket chain, to place the orders. Too little means empty shelves and lost customers. Too much is thrown away, which costs more. Pick three scores and say why.

:::answer

One possible set. WAPE, for the overall size of the miss in units. Bias, to see whether you lean towards over-ordering. Pinball loss at a low level such as P25, because a leftover costs more than a missing unit. Then check them on many past periods, not one.

:::
