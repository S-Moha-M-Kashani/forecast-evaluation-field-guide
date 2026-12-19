=== meta ===
study: syntetos2015
label: Spare parts
ratio: 10

=== words ===
# Protected names and idioms (kept as they are)
Store Sales – Time Series Forecasting => =
Store Sales - Time Series Forecasting => =
Corporación Favorita => =
# in a picture's footnote the data is named as the field's assumed data, the source stays named
Kaggle Favorita data => assumed spare-parts data (Kaggle Favorita grocery data as a stand-in)
forecast-evaluation-field-guide => =
supply-chain => =
in order to => =
order of magnitude => =
safety stock => =
shelf life => =
grocery sales => =
grocery sales (54 stores, 1,782 series) => =
grocery sales from 54 stores in Ecuador => =


# Stores and groups
store-days => warehouse-days
store-day => warehouse-day
young-store rule => young-warehouse rule
store managers => warehouse managers
store manager => warehouse manager
stores => warehouses
store => warehouse
chain => network
product families => part groups
product family => part group
product groups => part groups
product group => part group
families => part groups
family bootstrap => part-group bootstrap
family-level => part-group-level
family => part group
products => parts
product => part

# Sales and selling
lost sales => unmet usage
sold nothing => had no usage
product selling 5 a day with one selling 5,000 => part used 5 times a day with one used 5,000 times
products that sell a lot => parts that are used a lot
series selling at least 10 units a day => series with usage of at least 10 units a day
series selling 10+ units a day => series with usage of 10+ units a day
demand surge => usage surge
has sold for => has had usage for
sales => usage
sold => used
sells => uses
sell => use
selling => using
fast-selling => fast-moving
best-sellers => high-use parts
best-seller => high-use part
big sellers => high-use parts
big seller => high-use part
small sellers => low-use parts
small seller => low-use part
sellers => movers
seller => mover

# Leftover and shortage words
leftovers and waste => leftover parts and tied-up capital
waste => idle stock
empty shelves => missing parts
empty shelf => missing part
empties a shelf => leaves a part missing

# Fresh and long-lasting
fresh produce is one of the families => ageing parts are among the part groups
fresh food => parts that age
fresh produce => parts that age
fresh families => part groups that age
perishable families => part groups that age
fresh goods => parts that age
fresh units => ageing units
fresh days => ageing-part days
fresh => ageing
perishable => ageing
long-lasting goods => parts that keep
long-lasting => long-keeping
goods => parts

# Plans, calendar, staff
promotion calendar => campaign calendar
promotion plan => campaign plan
promotions => service campaigns
promotion => service campaign
on promotions => on campaign days
payday => mid-month and month-end dates
extra staff => extra warehouse staff

=== fix ===
(?<=[,;] )Assumed(?= \w+-?\w* data \(Kaggle) => assumed
\busage are\b => usage is
\bUsage are\b => Usage is
\busage were\b => usage was
\busage stay\b => usage stays
\busage that were\b => usage that was
\busage that are\b => usage that is
\ban usage\b => a usage
\bAn usage\b => A usage
\bparts that age is\b => parts that age are
Usual usage" for a surge are => Usual usage" for a surge is

=== check ===
store
stores
family
families
product
products
sales
sold
sell
sells
selling
seller
sellers
fresh
perishable
bread
rice
payday
promotion
promotions
waste
chain
shop
shops
grocery
goods
food
markdown
markdowns
shelves

=== block subtitle ===
*Tested over a full year on {{x:n_series}} series of daily usage per warehouse and part group (data assumed {{datanote}}).*

=== block banner ===
> **📌 About this data: a stand-in for spare parts.**
>
> - **What the data really is:** daily grocery sales of a chain in Ecuador (54 stores, 33 product families; Corporación Favorita, Kaggle "Store Sales – Time Series Forecasting").
> - **How it is used:** for teaching, under the assumption that it is spare-parts usage data. The numbers are the same as in the retail reading; only the words change.
> - **The mapping (an assumption):** store → warehouse, product family → part group, sales → usage (parts used). A leftover (too much) → a part left on the shelf, a shortage (too little) → a missing part, with a machine waiting for it.
> - **The charts use the field's words.** Their numbers are the grocery numbers of the retail reading; only the labels change (warehouse, part group, usage).
> - **The prices are assumed,** and so is the price ratio of 10 in section 6.2.
> - **Nothing was measured in spare parts.** No result in this reading comes from spare-parts data.

=== block who ===
**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), spare-parts planners and supply managers who act on forecasts, and students who are learning evaluation.

=== block data ===
I used this example with my data science students. Here the same idea is applied to data that I assume to be spare-parts usage {{datanote}}: every warehouse and part group has its own usage history (a time series), and each one is forecast {{x:horizon}} days ahead.

=== block gaps ===
**Where the history starts.** For the first of the 13 periods, the 779 days of past usage reach back to June 2014. In 2014 and early 2015 the data has months in which whole product families (part groups in this reading) have almost no recorded usage. In the real grocery data, the fresh-produce family shows about 7,000 units (read as parts used) in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} part groups show exactly zero in every one of the 54 warehouses (stores in the real data) in their lowest month. This looks like usage that was not booked, not like low demand. But the data cannot tell me which. Spare-parts records can have the same hole, for example when a system change loses bookings. I left these months as they are. A model in a real company gets the data it gets.

=== block shelf_life ===
The leftover cost also depends on how well a part keeps: a part that ages may have to be scrapped, a part that keeps is only stored.

=== block cost_intro ===
This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take parts that age, such as batteries, seals or adhesives with a limited shelf life. (In the data, the groups that spoil fastest stand in for them.) A forecast that is too high means parts left on the shelf, and one that is too low means a missing part and a machine that waits. Suppose a warehouse orders exactly what the model forecasts:

=== block cost_levels ===
Why it moves: when leftovers get dearer, ordering extra hurts more, so the cost level slides down (parts that age: 50%, 30%, 20%). When a shortage costs far more than a leftover, it slides up (parts that keep: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, parts that age have a shortage cost of €0.30 and a leftover cost of €0.70 per unit (level 30%). These are the prices behind the charts. They are not spare-parts prices. For spare parts I use a different, higher ratio in the next paragraphs.

The cost claim covers **parts that age only**. In the stand-in data these groups spoil fast, so a leftover really is lost after one period, which is what the rule assumes. Real spare parts that age usually last much longer than one period, so for them the one-period cost is a simplification too (section 8). Parts that keep are left out of the claim: their leftovers are used on later days, so a one-period cost overstates both their cost and the saving.

=== block your_ratio ===
**My assumption for spare parts is a price ratio of about 10**: a missing part can stop a machine, while a leftover part only ties up capital. {{x:sweep_at_10}} These savings still use the one-period cost, which is too simple for most spare parts (section 8).

=== block glance_number ===
| Metric | What it tells you | Formula | Use in spare parts |
|---|---|---|---|
| **MAE** | Average miss, in pieces | mean of \|F − A\| | Typical miss for one part, in pieces |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a missing part that stops a machine |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-ordering or under-ordering of parts |
| **WAPE** | Missed pieces per 100 pieces used | Σ\|F − A\| ÷ ΣA | Headline score for a warehouse, part group or network |
| **MAPE** | Average percentage miss per row | mean of (\|F − A\| ÷ A) | Steady, fast-moving parts. Not for parts with many zero days |
| **RMSLE** | Proportional miss, on a log scale | √(mean of (log(1 + F) − log(1 + A))²) | Ranges that mix slow and fast movers |
| **R²** | Improvement over always predicting the average | 1 − Σ(F − A)² ÷ Σ(A − mean A)² | Quick check only. Differences in warehouse size inflate it |

=== block glance_range ===
| Metric | What it tells you | Formula | Use in spare parts |
|---|---|---|---|
| **Coverage** | How often the real value falls inside the range | rows inside the range ÷ all rows | Check a range before using it for safety stock |
| **Pinball loss** | How good one edge (quantile q) of the range is | mean of q·(A − F) if too low, (1 − q)·(F − A) if too high | Order levels where a missing part and a leftover part cost different amounts |

=== block glance_yesno ===
| Metric | What it tells you | Formula | Use in spare parts |
|---|---|---|---|
| **Accuracy** | Share of all answers that are right | (TP + TN) ÷ all | Only when both answers are about equally common |
| **Precision** | Share of alarms that are real | TP ÷ (TP + FP) | When acting on an alarm is expensive: a rush delivery, extra stock |
| **Recall** | Share of real events you catch | TP ÷ (TP + FN) | When missing the event is expensive: a missing part during a usage surge |
| **F1** | Balance of precision and recall | 2 · precision · recall ÷ (precision + recall) | One score to compare surge alarms |
| **Net gain** | Money earned compared with never acting | TP × gain − FP × cost | Decide whether a surge alarm is worth acting on |
| **AUC** | How often a real event is ranked above a non-event | area under the ROC curve | Rank part groups or days by risk before choosing a cut-off |

=== block limit_demand8 ===
**Usage is not demand.** If a part was missing, we do not see how many were needed, so shortages are under-counted.

=== block not_transfer ===
**What does not carry over from retail to spare parts.** The numbers above come from a retail data set. Spare parts differ in ways that change how you read them:

- **Many zero days.** Many parts are used only a few times a year, in lumps (intermittent demand). Percentage errors such as MAPE break on zeros, and daily error scores say little. Methods made for this kind of demand exist (for example Croston's method). Test them against the same simple baselines.
- **Long lead times.** A supplier may need weeks or months. The forecast must then look as far ahead as the lead time plus the time between orders, not a fixed 28 days.
- **Usage follows machines, not trading days.** Part usage is driven by the installed base (how many machines are running, and how old they are) and by maintenance plans. Weekdays and paydays matter little. Machine counts and planned service dates are the better inputs.
- **Obsolescence instead of spoilage.** A leftover part is usually not thrown away after one period. It stays on the shelf, ties up capital, and may become useless when a machine model is retired. The one-period cost used for parts that age here is too simple for most parts. A stock model with carryover is closer to the truth.
- **Criticality classes.** One price ratio for every part is a simplification. A missing part that stops a production line costs far more than one that only causes a small delay. In practice parts are grouped by how critical they are, and each class gets its own cost level.

=== block other_q ===
This is the spare-parts reading, but the method came from retail. Does it only work in one field? No.

=== block other_fields ===
| Field | Running short or missing costs… | Too much or a false alarm costs… | Number or yes/no? |
|---|---|---|---|
| Retail | A customer finds the item missing | Marked-down or thrown-away stock | Number (items to order) |
| Hospital and call-centre staffing | Long waits, overtime | Idle staff | Number (staff per hour) |
| Energy trading | Buying at the peak price | Offloading the surplus cheaply | Number (energy to buy) |
| Fraud alerts | Missed fraud | A blocked good customer | Yes/no |
| Machine maintenance | A breakdown | An unnecessary service | Yes/no |
| Fashion and seasonal items | Customers leave without buying | Discounts to clear stock | Number (items to buy) |

**Mini example (illustrative numbers, not from the study).** A warehouse plans how many of one part to hold. A part left on the shelf costs €20 (capital tied up). A missing part costs €200 (a machine waits). The cost level is 200 ÷ (200 + 20) = 91%, so plan for the stock that covers usage in about 9 periods out of 10, not for the middle.

=== block limit_promo ===
**Planned service campaigns known in advance.** All models that use such plans (in the stand-in data: planned price campaigns) were given the real calendar for all 28 days, while a warehouse would usually know only part of it. They probably look more accurate than they would in a real warehouse.

=== block limit_demand12 ===
**Usage, not demand.** If a part was missing, we do not see how many were needed (the repair may wait or use another part). "Too many" and "too few" are errors against usage, so shortages are under-counted, and the cost of ordering low (as the 30% cost level does) is probably understated.

=== block limit_units ===
**Group-level units.** A part group mixes many parts and units (pieces, metres, litres), and warehouses order single parts, not groups. One price per unit for a whole group makes the euro totals an illustration, not a cost estimate, and real savings per part could be larger or smaller. Real parts also differ hugely in price (a screw and a motor), so one price per group is a strong simplification.

=== block gl_leftover ===
**Leftover, shortage**: a leftover is a part ordered but not used (too much), left on the shelf. A shortage is a part needed but missing (too little), so a machine may wait. Textbooks call their costs overage and underage. (sections 5.8, 6)

=== block minute ===
> - **Story.** A forecast of parts usage can look good on its error score and still cost money. So I asked what changes when it is judged in two other ways.
> - **Aim.** (1) Evaluation: which forecast is best, and does the answer change with the way of judging? (2) Education: teach how to choose and read a score, at four levels.
> - **Method.** Data (assumed) {{datanote}}: {{x:n_series}} series of daily usage of spare parts ({{x:n_stores}} warehouses times {{x:n_families}} part groups), each forecast {{x:horizon}} days ahead from {{x:hist_days}} days of history. Six methods give eight forecasts. Tested on {{x:n_periods}} periods of {{x:horizon}} days over one year ({{x:span}}), plus one final test.
> - **Results.** By **error**, none wins: tuned gradient boosting (many small decision trees added up) and the untuned TFT (a neural network) are level. A later start lets Prophet (a forecasting tool from Meta) catch up. By **yes or no** ("will usage surge?"), a model trained on that question sorts surges better (AUC {{x:cls_auc}} against {{m:G|AUC|d2}}), but it sees newer data, so I name no winner. By **money**, setting stock by the price of each mistake saved {{x:t_saving_pos}} only with the tuned model, and a flat markup did as well. The prices are assumed.
> - **Conclusion.** Judge a forecast by the order or the warning it feeds, and try to break your own result first.

=== block mgr_path ===
> **💼 If you manage spare-parts stock: your reading path**
>
> - **Most relevant: section 6, how much stock to hold.** Setting stock by the price of a missing part against a part left over is your home ground: it is the one-period form of the service-level thinking you already use. Read it as the idea, not as a stocking policy. Real parts are held over many periods, with long lead times and lumpy usage (intermittent demand).
> - **Relevant: section 5, early warnings.** A yes-or-no alarm before a usage surge is a warning before a maintenance peak. Sections 5.7 and 5.8 show how to set the alarm from what a false alarm and a missed peak cost.
> - **Relevant, with care: sections 3 and 4, error scores and ranges.** Many parts have many days with zero usage, and percentage scores break on zeros (sections 3.4–3.5). A range (section 4) is what safety stock is built on, so check how often usage really falls inside it.
> - **Before you trust any number: sections 2 and 8.** Section 2 shows a fair test over a full year. Section 8 says what the results do not prove and what does not carry over from retail to spare parts.
> - **Your summary is section 10. You can skip** the blue technical folds, the methods and references (section 11) and the full tables (section 12).

=== block rule_title ===
Set stock by the cost of each mistake (the newsvendor rule)

=== block levels ===
A small usage surge and a big one start different work in the parts depot. So draw two or three lines instead of one, each where a new process starts: under +20% the normal reorder; from +20% to +50% add a few parts to the next regular delivery; from +50% send a rush order or move parts from another depot. A dip below −20% can delay the next reorder.

=== block mgr_alarm ===
Many stock decisions are a yes or a no: order extra parts before a maintenance peak or not, send a rush delivery or not. For those, ask the data team to count the four outcomes and to put a price on a false alarm and on a missed usage surge.

=== block mgr_cutoff ===
When to raise the alarm is a stock decision, not a technical default. Tell the data team what a needless rush order costs and what a missing part during a usage surge costs, and let the cut-off follow from those prices.

=== block mgr_netgain ===
Judge a warning by the money it saves, not by how often it is right. So give the data team your best guess of the prices, even a rough one.

=== block mgr_cost ===
Which forecast is cheaper can depend on your prices for a part left on the shelf and for a missing part. Give the data team those two prices, and ask how the answer changes if the prices are wrong.

=== block mgr_rule ===
When a missing part costs far more than one left over, do not stock to the middle forecast: this is the same reasoning as a high service level for critical parts. But the rule here looks at one period only. So ask the data team to test it for a full year against the safety margin your planners already use, inside your real stocking policy (lead times, reorder points).

=== block mgr_decision ===
Start from the stock decision, not from the model. Ask the data team to show that the clever way beats your planners' simple rule on your own usage data before you invest in it.

=== block mgr_limits ===
Treat these results as a tested method, not as a promise of savings in your warehouses. The data is a retail stand-in, the prices are invented and usage is not demand. So redo the money part with your own parts, prices and lead times.

=== block mgr_message ===
ask "what does a missing part cost us, and what does a part left on the shelf cost us?" before asking "which model is best?". And ask your data scientists three more questions: over how many months was this tested, how does it score parts with many zero days, and what happens to the model when the usage history is not clean? {{x:manager_cost_sentence}}


=== ex 1 ===
:::ex Exercise 1

**In plain words.** A *spare part* is a replacement piece kept ready for a machine. A *sealant* is a paste that closes gaps so that nothing leaks; it hardens with age, so it has a use-by date. *Scrapped* means thrown away as unusable.

A warehouse forecasts how many tins of a sealant to order each week. The sealant ages: it must be used within a few weeks of delivery. A few tins too many are used up the week after. A large surplus passes its date and is scrapped. Which of A, B and C is the worst forecaster for the warehouse, and why?

:::answer

A. Its one big miss is 30 tins too many in week 5. The next weeks cannot use that many in time, so most of them are scrapped. B and C are never off by more than 10, which the following week absorbs. For the warehouse, the size of the worst week matters more than the average.

:::

=== ex 2 ===
:::ex Exercise 2

**In plain words.** A *usage model* is a forecast of how many parts are taken from the warehouse each day.

A colleague trains a usage model for a warehouse on 2015 to 2017, then reports its error on a random 20% of the same days. What is wrong, and how would you fix it?

:::answer

Random days mix past and future: the model learns from a Wednesday's usage and is tested on the Tuesday before it. Real forecasts never know the future. Train on days before a start date, test on the days after it, and repeat for many start dates.

:::

=== ex 3 ===
:::ex Exercise 3: the size of the miss

**In plain words.** When a part is missing, the *machine waits*: it stands still and earns nothing until the part arrives.

Forecast D misses the usage of a part by 0, 0, 0, 0 and 50 units. Compute its MAE, MedAE and RMSE. Which of A, B, C and D does each score pick as worst?

:::answer

MAE = 10, MedAE = 0, RMSE = √(2,500 ÷ 5) = 22.4. MAE: D is worst (10). MedAE: C is worst (10), and D looks perfect. RMSE: D is worst by far. Only RMSE warns you about D's disaster week, the one in which a machine may wait.

:::

=== ex 4 ===
:::ex Exercise 4: the lean

**In plain words.** *Parts that age* have a use-by date: rubber seals, glues, pastes.

A model has a bias of −5% on parts that age. What will a warehouse that orders exactly the forecast notice?

:::answer

On average it orders 5% too little, so a part is missing more often than one ages on the shelf. Bias does not say how often or by how much on a given day; an error score does.

:::

=== ex 5 ===
:::ex Exercise 5: two percentages

**In plain words.** To *issue* a part is to hand it out from the warehouse to a mechanic.

A warehouse issues 0 units of a part on Monday and 100 on Tuesday. Forecast X says 1 and 100. Forecast Y says 0 and 90. Which one does sMAPE prefer, and which does WAPE prefer?

:::answer

sMAPE: X scores 200% on Monday and 0% on Tuesday, an average of 100%. Y scores 0% and about 10.5%, an average of 5.3%. sMAPE prefers Y. WAPE: X misses 1 unit out of 100 (1%), Y misses 10 (10%). WAPE prefers X. One unit on a zero day decides sMAPE, and spare parts have many zero days.

:::

=== ex 6 ===
:::ex Exercise 6: better than what?

**In plain words.** A *filter* cleans the air, oil or fuel of a machine and is changed on a schedule. A *bearing* lets a shaft turn smoothly and is replaced when it wears out.

A model's MASE is 0.75 for filters and 1.20 for bearings. What does that mean in plain words?

:::answer

For filters, the model's average miss is 25% smaller than that of "same day last week". For bearings it is 20% larger, so for bearings the simple rule would have been better.

:::

=== ex 7 ===
:::ex Exercise 7: one edge

The P90 edge of a part is 120 units. Usage is 150 on one day and 100 on another. Compute the pinball loss of each day.

:::answer

Usage above the edge: 0.9 × (150 − 120) = 27. Usage below: 0.1 × (120 − 100) = 2. Being 30 too low costs far more than being 20 too high, as a 90% edge should.

:::

=== ex 8 ===
:::ex Exercise 8: precision and recall by hand

**In plain words.** A *planner* decides which parts go to which warehouse, and when.

Compute Prophet's precision and recall yourself from these four boxes. What does each one tell a planner who sends extra parts on every alarm?

{{tab:confusion}}

:::answer

Precision = TP ÷ (TP + FP) and recall = TP ÷ (TP + FN). Averaged over the periods, about {{x:prec_P}} of Prophet's alarms are real, and it catches about {{x:rec_P}} of the surges. Your pooled numbers will be close to these. For the planner: about that share of the extra shipments was needed, and the warehouse was ready for about that share of the surges.

:::

=== ex 9 ===
:::ex Exercise 9: a rare event

**In plain words.** A *breakdown* is an unplanned stop of a machine. A *machine-day* is one machine on one day. A part is *sent ahead* when it is shipped to the site before it is needed.

A model warns that a machine will break down tomorrow, so that the part can be sent ahead. It has ROC-AUC 0.95, but only 1 machine-day in 1,000 has a breakdown. Why can PR-AUC still be low?

:::answer

ROC-AUC compares the breakdown days with the huge number of normal days, and ranking 95% of those below a breakdown day sounds good. But 5% of a million normal days is 50,000 false alarms around 1,000 breakdowns, so precision is low at every line: most parts sent ahead are not needed. PR-AUC shows that; ROC-AUC hides it.

:::

=== ex 10 ===
:::ex Exercise 10: an overconfident model

Model P says 90% for a usage surge that does not happen. Model Q says 60%. Compute each one's Brier score for that case.

:::answer

P: (0.9 − 0)² = 0.81. Q: (0.6 − 0)² = 0.36. The overconfident model pays more than twice as much.

:::

=== ex 11 ===
:::ex Exercise 11: where to cut

**In plain words.** An *express delivery* is a faster and dearer transport than the normal one.

A warehouse books an express delivery of a cheap part when the surge alarm rings. A false alarm costs €30 for a delivery nobody needed, and a correct alarm gains €10 in waiting time avoided. From what probability should the warehouse act? What does that tell you about the alarm?

:::answer

30 ÷ (30 + 10) = 75%. Act only when a surge is very likely. Few cases will pass, so the alarm will rarely ring, and for this cheap part it may not be worth building at all.

:::

=== ex 12 ===
:::ex Exercise 12: the seal

**In plain words.** A *seal* is a ring that keeps oil or air inside a machine. A leftover part *ties up money*: what was paid for it cannot be used for anything else until the part is needed.

A missing seal stops a machine and costs €45. A leftover seal costs €5, because it ties up money and ages. Which level should the warehouse order?

:::answer

45 ÷ (45 + 5) = 90%: the level usage stays below nine times out of ten, well above the middle forecast. The missing part is the expensive mistake, so order high.

:::

=== ex 13 ===
:::ex Exercise 13: too high or too low?

**In plain words.** An *adhesive* is an industrial glue. It *expires*: after its use-by date it may no longer be used. A *next-day courier* brings a part by the next day for an extra fee.

An adhesive expires a few weeks after delivery. A missing tin costs €2, the price of a next-day courier. A leftover tin costs €6, because it is scrapped. Which level should the warehouse order, and would the middle forecast be too high or too low for it?

:::answer

2 ÷ (2 + 6) = 25%. The middle forecast (50%) is too high: here the leftover is the expensive mistake, so order lower. The same warehouse orders high for seals and low for the adhesive.

:::

=== ex 14 ===
:::ex Exercise 14: choose your scores

**In plain words.** Parts that are needed only now and then have *intermittent demand*: many days with zero, then a few units at once.

You forecast the daily usage of parts in a network of warehouses, to place the orders. A missing part can stop a machine. A leftover part only ties up money. Many parts are used on few days. Pick three scores and say why.

:::answer

One possible set. MASE, because parts differ hugely in size and many days are zero, where percentage scores break. Bias, to see whether you lean towards ordering too little. Pinball loss at a high level such as P90, because a missing part costs far more than a leftover. Then check them on many past periods, not one.

:::
