=== meta ===
label: Hospitals
ratio: 4

=== words ===
# --- protected phrases (names of the real data, ordinary English) ---
Store Sales – Time Series Forecasting => =
Store Sales - Time Series Forecasting => =
Corporación Favorita => =
forecast-evaluation-field-guide => =
order of the gaps => =
the order used here => =
the order that works => =
alphabetical order => =
in order to => =
order of magnitude => =
daily grocery sales from 54 stores in Ecuador => =
daily grocery sales in 54 stores in Ecuador => =
daily grocery sales => =
real grocery sales (54 stores => =
payday => =
supply-chain => =
# --- the stand-in note where the summary and the abstract name the real data ---
1,782 series) over a full year => 1,782 series), used here as a stand-in for patient visits, over a full year
(1,782 series, each forecast => (read here as patient visits per clinic and service line; 1,782 series, each forecast
months with missing sales => months with missing records
young-store rule => young-clinic rule
store-days => clinic-days
store-day => clinic-day
10-unit minimum => 10-visit minimum
perishable families => urgent-care service lines
perishable => urgent-care
what is left over is counted as lost => every miss is counted as lost in its own period, with no patients carried over to later days
# --- clinics and service lines ---
store manager => clinic manager
a store or a chain => a clinic or a network
stores => clinics
store => clinic
product families => service lines
product family => service line
product group => service line
families => service lines
family => service line
products => services
product => service
chain => network
customers => patients
customer => patient
stops a customer's production line => leaves a clinic without enough staff for a shift
will this customer leave => will this patient miss the visit
# --- visits ---
sales history => visit history
sales forecast => visit forecast
sales model => visit model
recorded sales => recorded visits
usual sales => usual visits
sales => visits
sold nothing => recorded no visits
the sales number => the visit count
has sold for 56 days => has recorded visits for 56 days
per 100 units sold => per 100 visits
per 100 sold => per 100 seen
units sold => visits seen
sold units => seen visits
sold => seen
really sells 125 => really has 125 visits
sell 1 and forecast 3 => forecast 3 visits when only 1 comes
products that sell a lot count the most => services with many visits count the most
a product selling 5 a day with one selling 5,000 => a service with 5 visits a day with one with 5,000
selling at least 10 units a day => with at least 10 visits a day
best-sellers => the busiest services
big sellers => high-volume services
small sellers => low-volume services
sellers => services
selling => seeing
sells => sees
sell => see
in which kind of unit: pieces, or percent => in which kind of unit: visits, or percent
every unit of error costs about the same => every missed visit costs about the same
each unit of error costs about the same => each missed visit costs about the same
every unit of error costs the same => every missed visit costs the same
if every unit of error costs the same => if every missed visit costs the same
each unit of sales above the edge costs nine times as much as each unit of empty space below it => each visit above the edge costs nine times as much as each visit of spare room below it
unit of sales above the edge costs nine times as much as a unit of empty space below it => visit above the edge costs nine times as much as a visit of spare room below it
one leftover unit => one visit of idle capacity
leftover unit => visit of idle capacity
leftover cost different => idle capacity cost different
leftover cost the same => idle capacity cost the same
a missing unit => a visit left understaffed
units => visits
unit => visit
pieces => visits
kilos => hours
# --- staffing instead of ordering ---
if the goods keep for years and only steady over-ordering hurts => if the care can wait and only steady over-staffing hurts
over-ordering => over-staffing
under-ordering => under-staffing
order-cost => staffing-cost
order costs => staffing costs
order cost => staffing cost
order levels => staffing levels
order level => staffing level
order up to => staff up to
when running out is expensive => when being short-staffed is expensive
for the order => for staffing
when we order => when we plan staffing
to order at => to staff at
order at the 30% level => staff at the 30% level
at or below the order => at or below the staffing level
gradient boosting's order cost => gradient boosting's staffing cost
gradient boosting's order => gradient boosting's staffing level
its orders are => its staffing levels are
the orders sit => the staffing levels sit
order extra stock => open extra rooms
extra staff and stock => extra staff and beds
fresh units ordered too many and too few, per 100 fresh units sold => urgent-care capacity too high and too low, per 100 urgent-care visits seen
to order => to staff for
when you order => when you plan staffing
the best order => the best staffing level
the wrong order => the wrong staffing level
for the order it => for staffing it
simply order => simply staff for
order what => staff for what
order exactly => staff for exactly
order generously => staff generously
order less than => staff for less than
stores order => clinics staff for
ordering => staffing
ordered => staffed
orders => staffs for
# --- waste, shortage, idle capacity ---
safety stock => a staffing buffer
stock model => staffing model
stock results => staffing results
stock => capacity
steady waste or steady empty shelves => steady idle capacity or steady understaffing
full warehouses, waste => idle staff
waste and empty shelves => idle capacity and understaffing
leftovers and waste => idle capacity
the lost sales you avoid => the understaffing you avoid
fills a warehouse or empties a shelf => leaves staff idle or a shift short
empty shelves => understaffed shifts
an empty shelf => an understaffed shift
shelves => shifts
shelf => shift
warehouses => wards
warehouse => ward
waste => idle capacity
leftover cost => idle-capacity cost
leftovers => idle capacity
leftover => idle capacity
shortage cost => understaffing cost
shortages => understaffing
shortage => understaffing
too many => idle capacity
too few => understaffing
# --- urgent care and care that can be moved ---
long-lasting goods are left out of the claim: their leftovers are sold on later days, so a one-period cost overstates both their cost and the saving => care that can be moved is left out of the claim: its visits can be seen on later days, so a one-period cost overstates both its cost and the saving
for long-lasting goods => for care that can be moved
long-lasting goods => care that can be moved
goods => care
fresh produce => urgent care
fresh food => urgent care
fresh => urgent-care
# --- the name of the rule in section 6.2 (the technical name stays in parentheses) ---
the newsvendor rule => staffing to the cost of each mistake (the newsvendor rule)
the textbook rule => the cost-of-each-mistake rule
# --- planned procedures ---
promotion plan => procedure plan
promotion calendar => procedure calendar
promotions => planned procedures
promotion => planned procedure

=== fix ===
\bvisits (is|was)\b => visits are
\b(understaffing|idle capacity) (are)\b => \1 is
\b(understaffing|idle capacity) get\b => \1 gets
\b(idle capacity) (costs) only\b => \1 \2 only
\b([Aa])n idle(?:-| )capacity\b(?! cost of) => \1 visit of idle capacity
\b([Aa])n understaffing\b(?! cost of) => \1 visit left understaffed

=== check ===
store
stores
shop
shops
family
families
product
products
sales
shelf
shelves
grocery
customer
customers
bread
rice
perishable
leftover
leftovers
shortage
shortages
warehouse
ordering
ordered
waste
fresh

=== block subtitle ===
*What should a forecast aim for: a small error, a right yes or no, or the most money? 15 ways to score a forecast (metrics), tested over a full year on 1,782 series of daily grocery sales, read here as patient visits per clinic and service line.*

=== block banner ===
> **📌 The hospital reading: a stand-in dataset.** This page is the same guide, with the same numbers, read for hospital staffing. The data was not collected in a hospital. It is daily grocery sales (54 stores, 33 product families, Ecuador; Corporación Favorita, Kaggle "Store Sales – Time Series Forecasting") used as a stand-in.
>
> - **The mapping (an assumption):** store → clinic, product family → service line, sales → patient visits. The fresh-food families stand for urgent care (care that cannot wait), the long-lasting goods for care that can be moved.
> - **The two costs (an assumption):** a leftover → idle capacity (staff time with no patient to use it), a shortage → understaffing (more patients than the shift can serve well).
> - **The charts keep their retail labels.** Read "store" as clinic and "family" as service line.
> - **The prices are assumed.** The price ratio of 4 used for the hospital (section 6.2) and every euro figure are my assumptions, not measurements.

=== block who ===
**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), hospital operations, capacity and service-line managers who act on forecasts, and students who are learning evaluation.

=== block data ===
I used this example with my data science students. Here the same idea is applied to real data: daily grocery sales in 54 stores in Ecuador, split into 33 product families. In this reading they stand in for patient visits: each store plays a clinic and each product family a service line (an assumption, see the box at the top). That makes 1,782 series: one history of daily visits per clinic and service line (a time series). Each one is forecast 28 days ahead.

=== block gaps ===
**Where the history starts.** For the first of the 13 periods, the 779 days of past visits reach back to June 2014. In the grocery data used as the stand-in, 2014 and early 2015 have months in which whole product families have almost no recorded sales. Fresh produce shows about 7,000 units in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} families show exactly zero in every one of the 54 stores in their lowest month. This looks like sales that were not recorded, not like low demand. But the data cannot tell me which. I left these months as they are. A model in a real hospital gets the data it gets, and records there can have gaps too.

=== block shelf_life ===
The cost of a miss also depends on whether care can wait: an unused staffed hour is gone, while a planned visit that does not fit today can often be moved to a later day.

=== block cost_intro ===
This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take urgent care, where a visit cannot wait for another day. A forecast that is too high means idle capacity (staff paid for hours with no patient), and one that is too low means understaffing (more patients than the shift can serve well). Suppose a clinic staffs for exactly what the model forecasts:

=== block cost_levels ===
Why it moves: when idle capacity gets dearer, staffing extra hurts more, so the cost level slides down (urgent care: 50%, 30%, 20%). When understaffing costs far more than idle capacity, it slides up (care that can be moved: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, urgent care has an understaffing cost of €0.30 and an idle-capacity cost of €0.70 per visit (level 30%). These scenario prices are the same in every reading of this guide, so that the numbers match. The hospital price ratio of 4 comes a little further down.

The cost claim covers **urgent care only**. There each day stands on its own: an unused staffed hour cannot be saved for later, and a patient who needed care that day cannot simply be booked for tomorrow, which is what the one-period rule assumes [ref. 10]. Care that can be moved is left out of the claim: its visits can be booked for later days, so a one-period cost overstates both its cost and the saving.

=== block your_ratio ===
**A price ratio for hospital staffing.** For a hospital I assume a price ratio of about 4: an understaffed shift costs about four times an idle one (an assumption, because waiting patients, overtime and agency cover usually cost more than a few unused hours). {{x:sweep_at_4}} Read it as one point on the chart above, not as a measurement.

=== block glance_number ===
| Metric | What it tells you | Formula | Use in a hospital |
|---|---|---|---|
| **MAE** | Average miss, in units | mean of \|F − A\| | Typical miss for one service line, in patient visits per day |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a sudden wave of visits |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-staffing or under-staffing |
| **WAPE** | Missed units per 100 units sold | Σ\|F − A\| ÷ ΣA | Headline score for a clinic, a service line or a hospital network |
| **MAPE** | Average percentage miss per row | mean of (\|F − A\| ÷ A) | Steady services with many visits every day |
| **RMSLE** | Proportional miss, on a log scale | √(mean of (log(1 + F) − log(1 + A))²) | Ranges that mix small and large services |
| **R²** | Improvement over always predicting the average | 1 − Σ(F − A)² ÷ Σ(A − mean A)² | Quick check only. Differences in clinic size inflate it |

=== block glance_range ===
| Metric | What it tells you | Formula | Use in a hospital |
|---|---|---|---|
| **Coverage** | How often the real value falls inside the range | rows inside the range ÷ all rows | Check a range before using it to set a staffing buffer |
| **Pinball loss** | How good one edge (quantile q) of the range is | mean of q·(A − F) if too low, (1 − q)·(F − A) if too high | Staffing levels where understaffing and idle capacity cost different amounts |

=== block glance_yesno ===
| Metric | What it tells you | Formula | Use in a hospital |
|---|---|---|---|
| **Accuracy** | Share of all answers that are right | (TP + TN) ÷ all | Only when both answers are about equally common |
| **Precision** | Share of alarms that are real | TP ÷ (TP + FP) | When acting on an alarm is expensive: extra staff called in, extra beds opened |
| **Recall** | Share of real events you catch | TP ÷ (TP + FN) | When missing the event is expensive: an understaffed shift during a surge |
| **F1** | Balance of precision and recall | 2 · precision · recall ÷ (precision + recall) | One score to compare surge alarms |
| **Net gain** | Money earned compared with never acting | TP × gain − FP × cost | Decide whether a surge alarm is worth acting on |
| **AUC** | How often a real event is ranked above a non-event | area under the ROC curve | Rank services or days by risk before choosing a cut-off |

=== block limit_demand8 ===
**Visits are not demand.** If a shift was already full, or patients waited or went elsewhere, the visits do not show what patients needed, so understaffing is under-counted.

=== block not_transfer ===
**What does not carry over from retail to a hospital.** Retail was the worked example. These parts of it do not transfer as they are:

- **Capacity is staff, beds and rooms, not stock.** An unused staffed hour cannot be kept for later, and idle capacity cannot be sold on.
- **Shifts come in steps, and rosters are fixed weeks ahead.** A 28-day forecast fits roster planning, but the staffing level cannot be changed freely day by day.
- **Demand is capped by capacity and waiting lists.** Visit counts show who was seen, not everyone who needed care.
- **Emergencies cannot be turned away.** Safe minimum staffing comes first. The cost level only helps to decide what to plan above that minimum.
- **Patient safety is not a price.** The ratio of 4 is a planning assumption, not a value of harm, and nothing here is clinical advice.
- **A visit is not a fixed amount of work.** Visits differ in length and in how ill the patient is (acuity), so visit counts and staff hours do not match one to one.

=== block other_q ===
This method was worked out on retail data, but it is not tied to retail or to a hospital. The table below lists other fields, retail included.

=== block other_fields ===
| Field | Running short or missing costs… | Too much or a false alarm costs… | Number or yes/no? |
|---|---|---|---|
| Retail (where the method was worked out) | Empty-handed buyers, lost business | Unsold items, markdowns | Number (items to plan) |
| Hospital and call-centre staffing (this reading) | Long waits, overtime | Idle staff | Number (staff per hour) |
| Spare parts | A stopped production line | Tied-up capital | Number (parts in stock) |
| Energy trading | Buying at the peak price | Selling the surplus cheaply | Number (energy to buy) |
| Fraud alerts | Missed fraud | A blocked honest payment | Yes/no |
| Machine maintenance | A breakdown | An unnecessary service | Yes/no |
| Fashion and seasonal items | Lost revenue | Markdowns | Number (items to buy) |

**Mini example (invented numbers for illustration, not from the study, and not a staffing rule).** A ward plans nurses per shift, above its safe minimum. Suppose an idle nurse hour costs €30 and an understaffed hour costs €120, the ratio of 4 assumed in this reading. The cost level is 120 ÷ (120 + 30) = 80%, so plan enough staff to cover the need on about 4 shifts in 5, not only the middle forecast.

=== block limit_promo ===
**Planned procedures known in advance.** In this stand-in data the promotion calendar plays the part of planned procedures. All models that use it were given the real calendar for all 28 days, while a clinic would usually know only part of it. They probably look more accurate than they would in a clinic.

=== block limit_demand12 ===
**Visits, not demand.** If a shift was already full, or patients waited or went elsewhere, we do not see what patients needed. Idle capacity and understaffing are measured against recorded visits, so understaffing is under-counted, and the cost of staffing low (as the 30% cost level does) is probably understated.

=== block limit_units ===
**Service-line-level visits.** A service line mixes many services and kinds of visit (short or long, simple or complex), and clinics staff for single services, not service lines. One price per visit for a whole service line makes the euro totals an illustration, not a cost estimate, and real savings per service could be larger or smaller.

=== block gl_leftover ===
**Idle capacity, understaffing**: idle capacity is staffed time with no patient to use it (too much). Understaffing is a visit that needed staff and had none free (too little). Textbooks call their costs overage and underage. (sections 5.8, 6)

=== block minute ===
> - A forecast can be judged in three ways: by its **error** (how many visits it misses), by a right **yes or no** (call in extra staff or not), or by the **money** its mistakes cost (idle staff against short-staffed shifts). Most teams stop at the first.
> - I tested seven forecasts on real grocery sales (54 stores, 1,782 series), used here as a stand-in for patient visits, over a full year, 13 test periods in a row.
> - **By error**, one method wins: gradient boosting (many small decision trees added up), with tuned settings. But the size of the win depends on the data. Change where the past data starts (the training history), and Prophet (a forecasting tool from Meta) is level with gradient boosting at default settings.
> - **By yes or no**, a model trained directly on the question "will visits surge?" sorts surge days better than both forecasts (AUC {{x:cls_auc}} against {{m:G|AUC|d2}} for gradient boosting). That is the alarm behind "call in extra staff". But it also sees newer data, so I name no winner.
> - **By money**, staffing to the cost of each mistake (the newsvendor rule) saved {{x:t_saving_pos}} only with the tuned model. A simple fixed top-up on the usual plan (a flat markup) did as well. The prices are assumed.
> - The lesson for staffing: judge a forecast by the decision it feeds, not by its accuracy alone. And ask the data team to try to break the result before you rely on it.

=== block mgr_path ===
> **💼 If you plan hospital staffing: your reading path**
>
> - **Section 5, the surge alarm: most relevant.** Calling in extra staff or opening extra beds is a yes-or-no decision. Sections 5.1, 5.7 and 5.8 show how to count the four outcomes, set the cut-off from what a needless call-in and a missed surge cost, and judge the alarm by what it saves.
> - **Section 6.1, the price of each mistake: most relevant.** An idle staffed hour and a short-staffed hour do not cost the same. This part shows that which forecast is cheaper can depend on those two prices.
> - **Section 6.2, staffing to the cost of each mistake: relevant, with a caveat.** The rule assumes you can set any staffing level each day. Rosters are fixed weeks ahead, staff come in whole shifts, safe minimum staffing comes first, and patient safety is not a price. Use it to plan the buffer above the minimum, not as a staffing rule.
> - **Sections 2.5, 8 and 10: worth reading.** What happens when the records have gaps, what the numbers do not prove, what does not carry over from retail, and the questions to ask your data team.
> - **You can skip** sections 3, 4 and 7 (scores of the error and the range, for the data team) and everything technical: the blue boxes and folds, and sections 11–12.

=== block rule_title ===
Staff to the cost of each mistake (the newsvendor rule)

=== block mgr_alarm ===
Many staffing decisions are a yes or a no: call in extra staff for a shift or not, open extra beds or not. For those, ask the data team to count the four outcomes and to put a price on a false alarm (staff called in for nothing) and on a missed surge (a shift left short).

=== block mgr_cutoff ===
When to call in extra staff is a management choice, not a technical default. Tell the data team what a needless call-in and a missed surge cost you, and let the cut-off follow from those prices.

=== block mgr_netgain ===
Judge a surge alarm by what it saves, not by how often it is right. Here the more accurate cut-off was not the one that saved most. So give the data team your best guess of what a needless call-in and a missed surge cost, even a rough one.

=== block mgr_cost ===
Which forecast is cheaper can depend on what an idle staffed hour and a short-staffed hour cost you. Give the data team those two prices (for example unused paid hours against overtime and agency cover), and ask how the answer changes if the prices are wrong.

=== block mgr_rule ===
When idle capacity and understaffing cost different amounts, do not simply staff for the middle forecast: plan the buffer above your safe minimum from the two prices. But rosters are set weeks ahead and come in whole shifts, so before you change how they are built, test this rule for a full year against the simple top-up your planners already use.

=== block mgr_decision ===
Start from the staffing decision, not from the model. Ask the data team to show that the clever way beats the simple way on your own visit records before you invest in it.

=== block mgr_limits ===
Treat these results as a tested method, not as a promise of savings. The data is a stand-in, the prices are invented, and recorded visits do not show everyone who needed care. So redo the money part with your own visit records and staffing costs.

=== block mgr_message ===
ask "what does a short-staffed shift cost us, and what does an idle one cost?" before asking "which model is best?". And ask your data scientists two more questions: over how many months was this tested, and what happens to the model when the visit records have gaps? {{x:manager_cost_sentence}}
