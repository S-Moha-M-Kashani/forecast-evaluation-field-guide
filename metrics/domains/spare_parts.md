=== meta ===
label: Spare parts
ratio: 10

=== words ===
# Protected names and idioms (kept as they are)
Store Sales – Time Series Forecasting => =
Store Sales - Time Series Forecasting => =
Corporación Favorita => =
forecast-evaluation-field-guide => =
supply-chain => =
in order to => =
order of magnitude => =
safety stock => =
shelf life => =
grocery sales => =
grocery sales (54 stores, 1,782 series) => =
grocery sales from 54 stores in Ecuador => =

# Passages that name the real data: say it is a stand-in
daily grocery sales from 54 stores in Ecuador => daily grocery sales from 54 stores in Ecuador, used as a stand-in for parts usage in warehouses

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
*What should a forecast aim for: a small error, a right yes or no, or the most money? 15 ways to score a forecast (metrics), tested over a full year on 1,782 real daily series. The data is grocery sales, used as a stand-in for spare-parts usage.*

=== block banner ===
> **📌 This is the spare-parts reading.** The data is real daily grocery sales (54 stores, 33 product families, Ecuador; Corporación Favorita, from Kaggle). I use it as a **stand-in**. Nothing here was measured in spare parts. The mapping below is my assumption:
>
> - store → **warehouse**
> - product family → **part group**
> - sales → **usage** (parts used)
> - leftover (too much) → a **part left on the shelf**
> - shortage (too little) → a **missing part**, with a machine waiting for it
>
> The charts and cards keep their retail labels (store, family, sales). Read them with the mapping above. The prices are assumed too, and so is the price ratio of 10 in section 6.2.

=== block who ===
**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), spare-parts planners and supply managers who act on forecasts, and students who are learning evaluation.

=== block data ===
I used this example with my data science students. Here the same idea is applied to real data: daily grocery sales in 54 stores in Ecuador, split into 33 product families. In this reading I treat them as a stand-in for spare-parts usage: each store is a warehouse and each product family is a part group (my assumption). That makes 1,782 series: one usage history per warehouse and part group (a time series). Each one is forecast 28 days ahead.

=== block gaps ===
**Where the history starts.** For the first of the 13 periods, the 779 days of past usage reach back to June 2014. In 2014 and early 2015 the data has months in which whole product families (part groups in this reading) have almost no recorded sales. One of them, fresh produce, shows about 7,000 units in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} families show exactly zero in every one of the 54 stores (warehouses here) in their lowest month. This looks like usage that was not booked, not like low demand. But the data cannot tell me which. Spare-parts records can have the same hole, for example when a system change loses bookings. I left these months as they are. A model in a real company gets the data it gets.

=== block shelf_life ===
The leftover cost also depends on how well a part keeps: a part that ages may have to be scrapped, a part that keeps is only stored.

=== block cost_intro ===
This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take parts that age, such as batteries, seals or adhesives with a limited shelf life. (In the data, the groups that spoil fastest stand in for them.) A forecast that is too high means parts left on the shelf, and one that is too low means a missing part and a machine that waits. Suppose a warehouse orders exactly what the model forecasts:

=== block cost_levels ===
Why it moves: when leftovers get dearer, ordering extra hurts more, so the cost level slides down (parts that age: 50%, 30%, 20%). When a shortage costs far more than a leftover, it slides up (parts that keep: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, parts that age have a shortage cost of €0.30 and a leftover cost of €0.70 per unit (level 30%). These are the prices behind the charts. They are not spare-parts prices. For spare parts I use a different, higher ratio in the next paragraphs.

The cost claim covers **parts that age only**. In the stand-in data these groups spoil fast, so a leftover really is lost after one period, which is what the rule assumes [ref. 10]. Real spare parts that age usually last much longer than one period, so for them the one-period cost is a simplification too (section 8). Parts that keep are left out of the claim: their leftovers are used on later days, so a one-period cost overstates both their cost and the saving.

=== block your_ratio ===
**My assumption for spare parts is a price ratio of about 10**: a missing part can stop a machine, while a leftover part only ties up capital. {{x:sweep_at_10}} These savings still use the one-period cost, which is too simple for most spare parts (section 8).

=== block glance_number ===
| Metric | What it tells you | Formula | Use in spare parts |
|---|---|---|---|
| **MAE** | Average miss, in units | mean of \|F − A\| | Typical miss for one part, in pieces |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a missing part that stops a machine |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-ordering or under-ordering of parts |
| **WAPE** | Missed units per 100 units sold | Σ\|F − A\| ÷ ΣA | Headline score for a warehouse, part group or network |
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
- **Obsolescence instead of spoilage.** A leftover part is usually not thrown away after one period. It stays on the shelf, ties up capital, and may become useless when a machine model is retired. The one-period cost used for parts that age here is too simple for most parts. A stock model with carryover (section 12.3) is closer to the truth.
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
> - A forecast can be judged in three ways: by how far it misses (its **error**), by whether it warns you right (a correct **yes or no**), or by the **money** its misses cost in stock. Most planning teams look only at the first.
> - I tested seven forecasts over a full year, 13 test periods in a row, on real grocery sales (54 stores, 1,782 series), used as a stand-in for parts usage.
> - **By error**, one method wins: gradient boosting (many small decision trees added up), with tuned settings. But the size of the win depends on the data. Change where the usage history starts, and Prophet (a forecasting tool from Meta) is level with gradient boosting at default settings.
> - **By yes or no**, a model trained directly on the question "will usage surge?" sorts surge days better than both forecasts (AUC {{x:cls_auc}} against {{m:G|AUC|d2}} for gradient boosting). That is the kind of early warning you want before a maintenance peak. But it also sees newer data, so I name no winner.
> - **By money**, setting stock by the price of a missing part against a part left over (the newsvendor rule, the one-period form of a service-level target) saved {{x:t_saving_pos}} only with the tuned model. A simple fixed top-up (a flat markup) did as well. The prices are assumed.
> - The lesson for your stock: judge a forecast by the order or the warning it feeds. And ask for proof that a clever method beats your planners' simple rule.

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

=== block mgr_alarm ===
Many stock decisions are a yes or a no: order extra parts before a maintenance peak or not, send a rush delivery or not. For those, ask the data team to count the four outcomes and to put a price on a false alarm and on a missed usage surge.

=== block mgr_cutoff ===
When to raise the alarm is a stock decision, not a technical default. Tell the data team what a needless rush order costs and what a missing part during a usage surge costs, and let the cut-off follow from those prices.

=== block mgr_netgain ===
Judge a warning by the money it saves, not by how often it is right. Here the more accurate cut-off was not the more profitable one. So give the data team your best guess of the prices, even a rough one.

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
