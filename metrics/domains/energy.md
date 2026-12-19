=== meta ===
study: hong2016
label: Energy
ratio: 2

=== words ===
# words that occur only in pictures
54 stores, all families => 54 supply areas, all customer groups
stay below the order => stay below the purchase
# Protected phrases: the real data, and idioms that must not change
54 stores => =
grocery sales => =
Store Sales => =
Corporación Favorita => =
# in a picture's footnote the data is named as the field's assumed data, the source stays named
Kaggle Favorita data => assumed energy data (Kaggle Favorita grocery data as a stand-in)
forecast-evaluation-field-guide => =
supply-chain => =
order of the gaps => =
order of magnitude => =
in order to => =
alphabetical order => =
the order used here => =
the order that works => =
inventory planning => =

# Places and groups
product families => customer groups
product family => customer group
product groups => customer groups
product group => customer group
young-store rule => new-area rule
store manager => area manager
stores => supply areas
store => supply area
families => customer groups
family-level => customer-group-level
family => customer group
products => customer groups
product => customer group
chain => network
opened => started
one store opened on => one supply area (a newly opened shop in the real data) has data only from
has sold for 56 days => has 56 days of recorded consumption
store-days => area-days
store-day => area-day
pieces, or percent => units (think MWh), or percent
if one big miss stops a customer's production line => if one big miss means buying a large shortfall at a peak price

# Reserve, staff, stock
should we send extra staff and stock => should we book extra reserve power
call in extra staff or not, order extra stock or not => call in extra reserve or not, buy extra power or not
extra staff => extra reserve
safety stock => a reserve margin
stock results => purchase results
stock model => storage model
stock => reserve
full warehouses, waste => a surplus sold back cheaply
which fills a warehouse or empties a shelf => which builds a steady surplus or a steady shortfall

# Waste, shelves, goods
steady waste or steady empty shelves => a steady surplus or a steady shortfall
for waste and for empty shelves => for a surplus and for a shortfall
waste and empty shelves => a surplus and a shortfall
leftovers and waste => a surplus sold back at a loss
or low (empty shelves => or low (shortfalls bought at short notice
empty shelves => shortfalls
empty shelf => shortfall
waste => surplus
the lost sales you avoid => the shortfall cost you avoid
the goods keep for years => the fuel keeps for years
long-lasting goods => long-lasting groups (the stand-in for storable fuels)
long-lasting => storable
goods => fuel
for fresh food with assumed prices => for the fresh-food groups (the stand-in for power), with assumed prices
with assumed prices for fresh food => with assumed prices for the fresh-food groups (the stand-in for power)
perishable families => fresh-food groups
fresh food => the fresh-food groups
fresh units ordered too many and too few => units bought too many and too few in the fresh-food groups
fresh units => fresh-food units
fresh days => days of the fresh-food groups
fresh order cost => purchase cost on the fresh-food groups
fresh produce => the produce group

# Surplus and shortfall
leftover unit => surplus unit
times a leftover => times a surplus unit
times** a leftover => times** a surplus unit
leftovers => surpluses
leftover => surplus
shortages => shortfalls
shortage => shortfall

# Selling and sales
for every 100 we sell => for every 100 consumed
has sold for => has shown consumption for
on best-sellers => on the largest consumers
best-sellers => largest consumers
best-seller => largest consumer
sellers => consumers
seller => consumer
selling => consuming
sells => consumes
sell => consume
sold => consumed
sales => consumption
closed days => zero-consumption days
closed day => zero-consumption day

# Promotions
promotion calendar => planned-event calendar
promotion plan => planned-event calendar
promotions => planned events
promotion => planned event

# Ordering
over-ordering => over-buying
under-ordering => under-buying
ordering => buying
ordered => bought
orders => buys
order costs => purchase costs
order cost => purchase cost
order-cost => purchase-cost
order levels => purchase levels
order level => purchase level
order-level => purchase-level
the best order => the best purchase
the wrong order => the wrong purchase
at or below the order => at or below the purchase
gradient boosting's order => gradient boosting's purchase
the orders sit => the purchases sit
for the order => for the purchase
order => buy

# The rule of section 6.2, under the name a procurement manager uses
the textbook ordering rule => the cost-of-each-mistake rule
the textbook rule => the cost-of-each-mistake rule

=== fix ===
(?<=[,;] )Assumed(?= \w+-?\w* data \(Kaggle) => assumed
# words that occur only in pictures
\bshort (€[\d.]+), left over (€[\d.]+) => shortfall \1, surplus \2
\b(consumption) are\b => \1 is
\b(consumption) were\b => \1 was
\b(consumption) stay\b => \1 stays
\b(consumption) that were\b => \1 that was
\b(consumption) have\b => \1 has
\b(consumption) do\b => \1 does
\b(consumption) show\b => \1 shows
\b(consumption) differ\b => \1 differs
\b(consumption) that are\b => \1 that is
(\bconsumption" for a surge) are\b => \1 is
New Year's Day among them\. => New Year's Day among them (days the shops were closed, in the real data).
# the glossary stays in alphabetical order after the renames
- \*\*Zero-consumption day\*\*: [^\n]*\n => 
(- \*\*Cut-off \(threshold\)\*\*: (?:[^\n]*\n)+?)(- \*\*Customer group bootstrap\*\*: [^\n]*\n) => \2\1
(- \*\*Purchase level, quantile, P10 / P50 / P90\*\*: [^\n]*\n)((?:[^\n]*\n)*?- \*\*Prophet\*\*: [^\n]*\n) => \2\1
(- \*\*Net gain\*\*: [^\n]*\n)((?:[^\n]*\n)*?)(- \*\*New-area rule\*\*: [^\n]*\n) => \1\3\2
(- \*\*Wins \("ahead in k of 13"\)\*\*: [^\n]*\n) => \1- **Zero-consumption day**: a day on which a supply area consumed nothing in any customer group. Such days are scored as zero consumption. (section 12.2)\n

=== check ===
store
stores
product family
product families
grocery
sales
sell
sells
seller
sellers
ordering
ordered
waste
leftover
leftovers
shortage
shortages
promotion
promotions
bread
rice
warehouse
safety stock
chain
family
families
products

=== block subtitle ===
*Tested over a full year on {{x:n_series}} series of daily energy consumption per supply area and customer group (data assumed {{datanote}}).*

=== block banner ===
> **📌 About this data: a stand-in for energy.**
>
> - **What the data really is:** daily grocery sales of a chain in Ecuador (54 stores, 33 product families; Corporación Favorita, Kaggle "Store Sales – Time Series Forecasting").
> - **How it is used:** for teaching, under the assumption that it is energy consumption data. The numbers are the same as in the retail reading; only the words change.
> - **The mapping (an assumption):** store → supply area, product family → customer group, sales → consumption (think MWh). A leftover → a surplus sold back, a shortage → a shortfall bought at short notice.
> - **The charts use the field's words.** Their numbers are the grocery numbers of the retail reading; only the labels change (supply area, customer group, consumption).
> - **All prices are assumed.** The euro results show the method, not real energy profit.
> - **Nothing was measured in energy.** No result in this reading comes from energy data.

=== block who ===
**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), energy planners, traders and portfolio managers who buy power on forecasts, and students who are learning evaluation.

=== block data ===
I used this example with my data science students. Here the same idea is applied to data that I assume to be energy consumption {{datanote}}: every supply area and customer group has its own consumption history (a time series), and each one is forecast {{x:horizon}} days ahead.

=== block gaps ===
**Where the history starts.** For the first of the 13 periods, the 779 days of past consumption reach back to June 2014. In 2014 and early 2015 the data has months in which whole customer groups (product families in the real data) have almost no recorded consumption. In the real grocery data, the fresh-produce family shows about 7,000 units (read as consumption) in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} customer groups show exactly zero in every one of the 54 supply areas (stores in the real data) in their lowest month. This looks like consumption that was not recorded, not like low demand. Energy data has the same trap: a failed meter or data feed leaves a hole that looks like zero use. But the data cannot tell me which. I left these months as they are. A model in a real company gets the data it gets.

=== block shelf_life ===
The surplus cost also depends on storage: power can hardly be stored at scale, so a surplus is sold back at once, while a fuel can be kept for later.

=== block cost_intro ===
This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take power, which can hardly be stored at scale. A forecast that is too high means a surplus sold back, and one that is too low means a shortfall bought at short notice. Suppose a supply area buys exactly what the model forecasts. The numbers below come from the fresh-food groups of the stand-in data, because their surplus is also lost after one period:

=== block cost_levels ===
Why it moves: when a surplus gets dearer, buying extra hurts more, so the cost level slides down (the fresh-food scenarios of the stand-in data, which here stand in for power: 50%, 30%, 20%). When a shortfall costs far more than a surplus, it slides up (the long-lasting goods scenarios, which here stand in for storable fuels: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, fresh food (the stand-in for power) has a shortfall cost of €0.30 and a surplus cost of €0.70 per unit (level 30%).

The cost claim covers **the fresh-food groups only**, which stand in for power. There a surplus is really gone after one period, because power can hardly be stored at scale, and this is what the rule assumes. Storable fuels are left out of the claim (the long-lasting goods of the stand-in data): their surplus can be kept and used on later days, so a one-period cost overstates both their cost and the saving.

=== block your_ratio ===
**Your price ratio: about 2.** For day-ahead purchase of power I assume a price ratio of about 2 (an assumption): buying a shortfall at short notice costs about twice what selling back a surplus loses, because the shortfall is settled at short notice while the surplus is sold back at a lower price. Real imbalance prices change every settlement period (an hour or a quarter hour) and can even flip sign, so this is one example, not a market fact. {{x:sweep_at_2}}

=== block glance_number ===
| Metric | What it tells you | Formula | Use in energy |
|---|---|---|---|
| **MAE** | Average miss, in MWh | mean of \|F − A\| | Typical miss for one supply area or customer group, in MWh |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as an unexpected cold snap |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-buying or under-buying of power |
| **WAPE** | Missed units per 100 units consumed | Σ\|F − A\| ÷ ΣA | Headline score for a supply area, a customer group or the whole portfolio |
| **MAPE** | Average percentage miss per row | mean of (\|F − A\| ÷ A) | Steady, large customer groups |
| **RMSLE** | Proportional miss, on a log scale | √(mean of (log(1 + F) − log(1 + A))²) | Ranges that mix small and large consumers |
| **R²** | Improvement over always predicting the average | 1 − Σ(F − A)² ÷ Σ(A − mean A)² | Quick check only. Differences in size between supply areas inflate it |

=== block glance_range ===
| Metric | What it tells you | Formula | Use in energy |
|---|---|---|---|
| **Coverage** | How often the real value falls inside the range | rows inside the range ÷ all rows | Check a range before using it to set a reserve margin |
| **Pinball loss** | How good one edge (quantile q) of the range is | mean of q·(A − F) if too low, (1 − q)·(F − A) if too high | Buy levels where a shortfall and a surplus cost different amounts |

=== block glance_yesno ===
| Metric | What it tells you | Formula | Use in energy |
|---|---|---|---|
| **Accuracy** | Share of all answers that are right | (TP + TN) ÷ all | Only when both answers are about equally common |
| **Precision** | Share of alarms that are real | TP ÷ (TP + FP) | When acting on an alarm is expensive: extra reserve, early purchases |
| **Recall** | Share of real events you catch | TP ÷ (TP + FN) | When missing the event is expensive: a shortfall during a consumption surge |
| **F1** | Balance of precision and recall | 2 · precision · recall ÷ (precision + recall) | One score to compare surge alarms |
| **Net gain** | Money earned compared with never acting | TP × gain − FP × cost | Decide whether a surge alarm is worth acting on |
| **AUC** | How often a real event is ranked above a non-event | area under the ROC curve | Rank supply areas or days by risk before choosing a cut-off |

=== block limit_demand8 ===
**Consumption is not demand.** In the stand-in data, an empty shelf hides what customers wanted, so shortfalls are under-counted. In energy, load that was cut or shifted hides the real need in the same way.

=== block not_transfer ===
**What does not carry over from retail to energy.** This study is a worked example of the method. Before you reuse it for power, keep these differences in mind:

- **Resolution.** Power is bought and settled by the hour or by the quarter hour. The data here is daily.
- **Weather.** Temperature and daylight drive consumption, and wind and sun drive own generation. Each one is itself a forecast, and its error adds to yours. The stand-in data has no weather input.
- **The price ratio is not fixed.** Imbalance prices change by the hour and can change sign. A ratio of 2 is one assumed example, not a rule. The sweep in section 6.2 shows what a different ratio does.
- **Horizon.** A 28-day horizon is not day-ahead. A real day-ahead purchase needs a forecast made the day before, hour by hour.
- **Power can hardly be stored, and the grid must balance.** Supply must match consumption at every moment. A miss is settled at the imbalance price, not carried to the next day.
- **Own generation.** With rooftop solar, for example, consumption turns into net load (consumption minus own generation), which is harder to forecast and can fall below zero.

=== block limit_promo ===
**Planned events known in advance.** All models that use planned events (price campaigns in the stand-in data) were given their real calendar for all 28 days, while a supply area would usually know only part of such a plan. They probably look more accurate than they would in practice.

=== block limit_demand12 ===
**Consumption, not demand.** If a shelf was empty in the stand-in data, we do not see what customers wanted. "Too many" and "too few" are errors against consumption, so shortfalls are under-counted, and the cost of buying low (as the 30% cost level does) is probably understated. Real power data can have the same gap when load was cut or shifted: measured consumption is then not the full need.

=== block limit_units ===
**Group-level units.** A customer group mixes many consumers, and the stand-in data mixes many kinds of units (pieces, kilos, bottles). Real energy data would be in one unit, such as MWh, and a supplier buys for its whole portfolio hour by hour, not per customer group and day. One price per unit for a whole group makes the euro totals an illustration, not a cost estimate, and real savings could be larger or smaller.

=== block gl_leftover ===
**Long, short (surplus, shortfall)**: being long means a surplus, a unit bought but not consumed (too much, sold back). Being short means a shortfall, a unit needed but not bought (too little, bought at short notice). Textbooks call their costs overage and underage. (sections 5.8, 6)

=== block other_q ===
This method was built on retail data, and you are reading it in the energy reading. Does it only work in one field? No.

=== block other_fields ===
| Field | Running short or missing costs… | Too much or a false alarm costs… | Number or yes/no? |
|---|---|---|---|
| Retail (where this method came from) | Empty shelves, lost revenue | Unsold goods, markdowns | Number (units to order) |
| Energy (this reading) | Buying the shortfall at short notice | Selling the surplus back at a lower price | Number (energy to buy day-ahead) |
| Hospital and call-centre staffing | Long waits, overtime | Idle staff | Number (staff per hour) |
| Spare parts | A stopped production line | Tied-up capital | Number (parts in stock) |
| Fraud alerts | Missed fraud | A blocked good customer | Yes/no |
| Machine maintenance | A breakdown | An unnecessary service | Yes/no |
| Fashion and seasonal goods | Lost revenue | Markdowns | Number (units to buy) |

**Mini example (illustrative numbers, not from the study).** A supplier buys power for one supply area the day before. A missing MWh bought at short notice costs €80 more than planned. A surplus MWh sold back loses €40. The cost level is 80 ÷ (80 + 40) = 67%, so buy the amount that covers consumption on 2 days in 3, not the middle. Real prices change by the hour, so redo this with your own.

=== block minute ===
> - **Story.** A forecast of energy consumption can look good on its error score and still cost money. So I asked what changes when it is judged in two other ways.
> - **Aim.** (1) Evaluation: which forecast is best, and does the answer change with the way of judging? (2) Education: teach how to choose and read a score, at four levels.
> - **Method.** Data (assumed) {{datanote}}: {{x:n_series}} series of daily energy consumption ({{x:n_stores}} supply areas times {{x:n_families}} customer groups), each forecast {{x:horizon}} days ahead from {{x:hist_days}} days of history. Six methods give eight forecasts. Tested on {{x:n_periods}} periods of {{x:horizon}} days over one year ({{x:span}}), plus one final test.
> - **Results.** By **error**, none wins: tuned gradient boosting (many small decision trees added up) and the untuned TFT (a neural network) are level. A later start lets Prophet (a forecasting tool from Meta) catch up. By **yes or no** ("will consumption surge?"), a model trained on that question sorts surges better (AUC {{x:cls_auc}} against {{m:G|AUC|d2}}), but it sees newer data, so I name no winner. By **money**, buying by the price of each mistake saved {{x:t_saving_pos}} only with the tuned model, and a flat markup did as well. The prices are assumed.
> - **Conclusion.** Judge a forecast by the purchase decision it feeds, and try to break your own result first.

=== block mgr_path ===
> **💼 If you buy energy for a portfolio: your reading path**
>
> - **Most relevant: can we buy on this forecast?** Sections 2 and 3 show how to score a forecast's misses and how to test it fairly over a full year. Use them when you choose or review a forecast, from a provider or from your own team.
> - **Most relevant: how big a reserve margin?** Section 4 checks whether a forecast's range is honest: does real consumption fall inside it as often as promised? Any margin you hold rests on that.
> - **Relevant, with a caveat: buy above or below the forecast?** Section 6 prices each mistake and buys above or below the middle forecast by the price of being short against being long. This is the idea behind positioning against imbalance prices. But here the prices are fixed and assumed, and the study is daily with a 28-day horizon. Real imbalance prices change every settlement period and can flip sign, and day-ahead buying is hourly.
> - **Useful: peak-day warnings.** Section 5 builds a surge alarm and sets its cut-off by money, not by accuracy. Read it as a warning for peak days, when you may book reserve or buy extra early.
> - **Read before you reuse:** section 8 says what this study does not prove and what does not carry over to energy. Section 10 sums up the questions to ask your data team.
> - **You can skip:** the blue 🔬 boxes, the technical folds and sections 11–12 (references, full tables and checks). Your data team reads those.

=== block rule_title ===
Buy to the cost of each mistake (the newsvendor rule)

=== block levels ===
A small consumption peak and a big one start different work on the trading desk. So draw two or three lines instead of one, each where a new process starts: under +20% the normal plan; from +20% to +50% buy a little extra power ahead; from +50% book extra reserve and put the control room on alert. A dip below −20% can start selling surplus power early.

=== block mgr_alarm ===
Many portfolio decisions are a yes or a no: book extra reserve for tomorrow or not, buy extra power early or not. For those, ask the data team to count the four outcomes and to put a price on a false peak warning and on a missed peak.

=== block mgr_cutoff ===
When a peak warning goes off is a business choice, not a technical default. Tell the data team what a false warning and a missed peak cost you, and let the cut-off follow from those prices.

=== block mgr_netgain ===
Judge a peak warning by the money it saves, not by how often it is right. So give the data team your best guess of the prices, even a rough one.

=== block mgr_cost ===
Which forecast is cheaper can depend on what a surplus and a shortfall cost you. Give the data team those two prices, and ask how the answer changes if the prices are wrong, because imbalance prices move a lot.

=== block mgr_rule ===
Do not simply buy the middle forecast. When being short costs more than being long, buy a little above it; when being long costs more, buy a little below it. But before you change your buying rule, test it for a full year against the simple top-up your team already uses, and with your own imbalance prices, which change every settlement period.

=== block mgr_decision ===
Start from the purchase decision, not from the model. Ask the data team to show that the clever way beats the simple way on your own portfolio data before you invest in it.

=== block mgr_limits ===
Treat these results as a tested method, not as a promise of profit. The data is retail used as a stand-in, the prices are assumed and measured consumption is not always the full need. So redo the money part with your own consumption data, hour by hour, and your own imbalance prices.

=== block mgr_message ===
ask "what does being short and being long cost us?" before asking "which forecast is best?". And ask your data scientists two more questions: over how many months was this tested, and what happens to the model when the history is not clean, for example after a meter or data-feed failure? {{x:manager_cost_sentence}}


=== ex 1 ===
:::ex Exercise 1

**In plain words.** A *supplier* is the company that delivers power to homes and firms; it has to buy that power in advance. A *supply area* is the group of customers it serves. *MWh* (megawatt-hour) is the unit of electricity: roughly what one home uses in three to four months. Power *bought at short notice* is bought on the day itself, at a high price. A surplus is *sold back* to the market, at a low price.

A supplier buys power for a supply area one week ahead, exactly as forecast. Read the misses in the table as MWh. A missing MWh is bought at short notice and costs about twice what a surplus MWh loses when it is sold back. Count 1 for each surplus MWh and 2 for each missing one. Which of A, B and C is the most expensive forecaster, and why?

:::answer

C. A has a surplus of 30, which counts 30. B has a surplus of 5 × 8 = 40, which counts 40. C has a surplus of 20 and a shortfall of 20, which counts 20 + 2 × 20 = 60. C has the best bias of the three and still costs the most, because it is the only one that is ever too low. The direction of a miss matters, not only its size.

:::

=== ex 2 ===
:::ex Exercise 2

**In plain words.** A *consumption model* is a forecast of how much electricity the customers of a supply area use each day.

A colleague trains a consumption model for a supply area on 2015 to 2017, then reports its error on a random 20% of the same days. What is wrong, and how would you fix it?

:::answer

Random days mix past and future: the model learns from a Wednesday's consumption and is tested on the Tuesday before it. Real forecasts never know the future. Train on days before a start date, test on the days after it, and repeat for many start dates.

:::

=== ex 3 ===
:::ex Exercise 3: the size of the miss

Forecast D misses by 0, 0, 0, 0 and 50 MWh. Compute its MAE, MedAE and RMSE. Which of A, B, C and D does each score pick as worst?

:::answer

MAE = 10, MedAE = 0, RMSE = √(2,500 ÷ 5) = 22.4. MAE: D is worst (10). MedAE: C is worst (10), and D looks perfect. RMSE: D is worst by far. Only RMSE warns you about D's disaster week, and in power one large miss is settled at the worst prices.

:::

=== ex 4 ===
:::ex Exercise 4: the lean

**In plain words.** *Consumption* is the electricity that the customers use.

A model has a bias of −5% on the consumption of a supply area. What will a supplier who buys exactly the forecast notice?

:::answer

On average the supplier buys 5% too little, so a shortfall is bought at short notice more often than a surplus is sold back. Bias does not say how often or by how much on a given day; an error score does.

:::

=== ex 5 ===
:::ex Exercise 5: two percentages

A factory uses 0 MWh on Monday, when it is shut, and 100 MWh on Tuesday. Forecast X says 1 and 100. Forecast Y says 0 and 90. Which one does sMAPE prefer, and which does WAPE prefer?

:::answer

sMAPE: X scores 200% on Monday and 0% on Tuesday, an average of 100%. Y scores 0% and about 10.5%, an average of 5.3%. sMAPE prefers Y. WAPE: X misses 1 MWh out of 100 (1%), Y misses 10 (10%). WAPE prefers X. One MWh on a zero day decides sMAPE.

:::

=== ex 6 ===
:::ex Exercise 6: better than what?

**In plain words.** *Households* are homes, whose use follows the weather and the time of day. *Industry* is factories and large firms, which use power in large blocks that depend on their production plans.

A model's MASE is 0.75 for households and 1.20 for industry. What does that mean in plain words?

:::answer

For households, the model's average miss is 25% smaller than that of "same day last week". For industry it is 20% larger, so for industry the simple rule would have been better.

:::

=== ex 7 ===
:::ex Exercise 7: one edge

The P90 edge of a supply area is 120 MWh. Consumption is 150 MWh on one day and 100 MWh on another. Compute the pinball loss of each day.

:::answer

Consumption above the edge: 0.9 × (150 − 120) = 27. Consumption below: 0.1 × (120 − 100) = 2. Being 30 too low costs far more than being 20 too high, as a 90% edge should.

:::

=== ex 8 ===
:::ex Exercise 8: precision and recall by hand

**In plain words.** A *trader* buys and gives back power on the market for the supplier. The *portfolio* is everything the trader has to cover: all the customers and all the contracts.

Compute Prophet's precision and recall yourself from these four boxes. What does each one tell a trader who buys extra power on every alarm?

{{tab:confusion}}

:::answer

Precision = TP ÷ (TP + FP) and recall = TP ÷ (TP + FN). Averaged over the periods, about {{x:prec_P}} of Prophet's alarms are real, and it catches about {{x:rec_P}} of the surges. Your pooled numbers will be close to these. For the trader: about that share of the extra purchases was needed, and the portfolio was covered for about that share of the surges.

:::

=== ex 9 ===
:::ex Exercise 9: a rare event

**In plain words.** A *price spike* is an hour in which the market price of power jumps far above normal. A *hedge* is a purchase made in advance as protection against such a price.

A model warns that an hour will have a price spike. It has ROC-AUC 0.95, but only 1 hour in 1,000 has a spike. Why can PR-AUC still be low?

:::answer

ROC-AUC compares the spike hours with the huge number of normal hours, and ranking 95% of those below a spike hour sounds good. But 5% of a million normal hours is 50,000 false alarms around 1,000 spikes, so precision is low at every line: most hedges are bought for nothing. PR-AUC shows that; ROC-AUC hides it.

:::

=== ex 10 ===
:::ex Exercise 10: an overconfident model

**In plain words.** A *peak day* is a day with unusually high consumption, such as a very cold one.

Model P says 90% for a peak day that does not come. Model Q says 60%. Compute each one's Brier score for that case.

:::answer

P: (0.9 − 0)² = 0.81. Q: (0.6 − 0)² = 0.36. The overconfident model pays more than twice as much.

:::

=== ex 11 ===
:::ex Exercise 11: where to cut

**In plain words.** *Reserve power* is power that the supplier pays for in advance to have it ready, whether it is used or not.

A supplier books reserve power when the peak-day alarm rings. A false alarm costs €30 per MWh for reserve nobody needed, and a correct alarm gains €10 per MWh against the short-notice price. From what probability should the supplier act? What does that tell you about the alarm?

:::answer

30 ÷ (30 + 10) = 75%. Act only when a peak is very likely. Few cases will pass, so the alarm will rarely ring, and it may not be worth building at all.

:::

=== ex 12 ===
:::ex Exercise 12: the day-ahead purchase

**In plain words.** *Day-ahead* means bought today for delivery tomorrow, the usual way to buy power.

A missing MWh costs €20 more when it is bought at short notice. A surplus MWh loses €10 when it is sold back. Which level should the supplier buy?

:::answer

20 ÷ (20 + 10) = 67%: the level consumption stays below two days out of three, above the middle forecast. The shortfall is the expensive mistake, so buy a little high.

:::

=== ex 13 ===
:::ex Exercise 13: too high or too low?

**In plain words.** The market is *flooded* when sun and wind produce more power than people use. The price then falls, sometimes below zero: whoever has a surplus must pay to get rid of it.

On a sunny, windy holiday the market is flooded. A surplus MWh must be given away and loses €30. A missing MWh costs only €10 more. Which level should the supplier buy, and would the middle forecast be too high or too low for that day?

:::answer

10 ÷ (10 + 30) = 25%. The middle forecast (50%) is too high: on that day the surplus is the expensive mistake, so buy lower. The same supplier buys a little high on a normal day and low on a flooded one.

:::

=== ex 14 ===
:::ex Exercise 14: choose your scores

You forecast the daily consumption of each supply area, to buy power one day ahead. Too little means a shortfall bought at short notice. Too much means a surplus sold back at a loss, which costs about half as much. Pick three scores and say why.

:::answer

One possible set. WAPE, for the overall size of the miss in MWh. Bias, to see whether you lean towards buying too little. Pinball loss at a level such as P67, because a shortfall costs about twice a surplus. Then check them on many past periods, not one.

:::
