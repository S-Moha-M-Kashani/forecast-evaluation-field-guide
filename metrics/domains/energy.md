=== meta ===
label: Energy
ratio: 2

=== words ===
# Protected phrases: the real data, and idioms that must not change
54 stores => =
grocery sales => =
Store Sales => =
Corporación Favorita => =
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
(The data is daily grocery sales from 54 stores in Ecuador) \( => \1, used here as a stand-in for energy consumption (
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
*What should a forecast aim for: a small error, a right yes or no, or the most money? 15 ways to score a forecast (metrics), tested over a full year on 1,782 series of real daily grocery sales, read here as energy consumption (a stand-in).*

=== block banner ===
> **📌 Reading this in energy.** This is the energy reading of the guide. The data stays what it is: real daily grocery sales (54 stores, 33 product families, Ecuador; Corporación Favorita, Kaggle "Store Sales – Time Series Forecasting"), used as a stand-in. Nothing here was measured in energy. The mapping and the prices are my assumptions:
>
> - **Places and groups:** store → supply area, product family → customer group.
> - **The number:** sales → consumption (think MWh).
> - **The two costs:** leftover → a surplus sold back, shortage → a shortfall bought at short notice.
> - **The charts and cards** keep their retail labels ("store", "sales", "order"). Read them with the mapping above.
> - **All prices are assumed.** The euro results show the method, not real energy profit.

=== block who ===
**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), energy planners, traders and portfolio managers who buy power on forecasts, and students who are learning evaluation.

=== block data ===
I used this example with my data science students. Here the same idea is applied to real data, read in this field as a stand-in: daily grocery sales in 54 stores in Ecuador, split into 33 product families. In this reading a store stands for a supply area and a product family for a customer group (an assumed mapping). That makes 1,782 series: one consumption history per supply area and customer group (a time series). Each one is forecast 28 days ahead.

=== block gaps ===
**Where the history starts.** For the first of the 13 periods, the 779 days of past consumption reach back to June 2014. In 2014 and early 2015 the data has months in which whole customer groups (product families in the real data) have almost no recorded consumption. Fresh produce shows about 7,000 units in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} customer groups show exactly zero in every one of the 54 supply areas (stores in the real data) in their lowest month. This looks like consumption that was not recorded, not like low demand. Energy data has the same trap: a failed meter or data feed leaves a hole that looks like zero use. But the data cannot tell me which. I left these months as they are. A model in a real company gets the data it gets.

=== block shelf_life ===
The surplus cost also depends on storage: power can hardly be stored at scale, so a surplus is sold back at once, while a fuel can be kept for later.

=== block cost_intro ===
This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take power, which can hardly be stored at scale. A forecast that is too high means a surplus sold back, and one that is too low means a shortfall bought at short notice. Suppose a supply area buys exactly what the model forecasts. The numbers below come from the fresh-food groups of the stand-in data, because their surplus is also lost after one period:

=== block cost_levels ===
Why it moves: when a surplus gets dearer, buying extra hurts more, so the cost level slides down (the fresh-food scenarios of the stand-in data, which here stand in for power: 50%, 30%, 20%). When a shortfall costs far more than a surplus, it slides up (the long-lasting goods scenarios, which here stand in for storable fuels: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, fresh food (the stand-in for power) has a shortfall cost of €0.30 and a surplus cost of €0.70 per unit (level 30%).

The cost claim covers **the fresh-food groups only**, which stand in for power. There a surplus is really gone after one period, because power can hardly be stored at scale, and this is what the rule assumes [ref. 10]. Storable fuels are left out of the claim (the long-lasting goods of the stand-in data): their surplus can be kept and used on later days, so a one-period cost overstates both their cost and the saving.

=== block your_ratio ===
**Your price ratio: about 2.** For day-ahead purchase of power I assume a price ratio of about 2 (an assumption): buying a shortfall at short notice costs about twice what selling back a surplus loses, because the shortfall is settled at short notice while the surplus is sold back at a lower price. Real imbalance prices change every settlement period (an hour or a quarter hour) and can even flip sign, so this is one example, not a market fact. {{x:sweep_at_2}}

=== block glance_number ===
| Metric | What it tells you | Formula | Use in energy |
|---|---|---|---|
| **MAE** | Average miss, in units | mean of \|F − A\| | Typical miss for one supply area or customer group, in MWh |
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
> - A forecast can be judged in three ways: by its **error**, by a correct **yes or no** (such as "will tomorrow be a peak day?"), or by the **money** its mistakes cost when you are long or short. Most teams stop at the first.
> - I tested seven forecasts on real grocery sales (54 stores, 1,782 series), used here as a stand-in for energy consumption, over a full year, 13 test periods in a row.
> - **By error**, one method wins: gradient boosting (many small decision trees added up), with tuned settings. But the size of the win depends on the data. Change where the past data starts (the training history), and Prophet (a forecasting tool from Meta) is level with gradient boosting at default settings. So ask any forecast provider how its win was tested.
> - **By yes or no**, a model trained directly on the question "will consumption surge?" sorts surge days better than both forecasts (AUC {{x:cls_auc}} against {{m:G|AUC|d2}} for gradient boosting). But it also sees newer consumption, so I name no winner.
> - **By money**, buying above or below the forecast by the price of being short against being long (the newsvendor rule) saved {{x:t_saving_pos}} only with the tuned model. A simple fixed top-up on the forecast (a flat markup) did as well. The prices are assumed, not market prices.
> - The lesson: judge a forecast by the purchase decision it feeds. And test any clever buying rule against the simple top-up your team already uses before you switch.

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

=== block mgr_alarm ===
Many portfolio decisions are a yes or a no: book extra reserve for tomorrow or not, buy extra power early or not. For those, ask the data team to count the four outcomes and to put a price on a false peak warning and on a missed peak.

=== block mgr_cutoff ===
When a peak warning goes off is a business choice, not a technical default. Tell the data team what a false warning and a missed peak cost you, and let the cut-off follow from those prices.

=== block mgr_netgain ===
Judge a peak warning by the money it saves, not by how often it is right. Here the more accurate cut-off was not the more profitable one. So give the data team your best guess of the prices, even a rough one.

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
