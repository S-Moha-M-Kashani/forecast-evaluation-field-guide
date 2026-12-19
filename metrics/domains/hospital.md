=== meta ===
study: ban2019
label: Hospitals
ratio: 4

=== words ===
# words that occur only in pictures
both order the middle => both staff for the middle
fresh-food cost => urgent-care cost
stay below the order => stay below the staffing level
# --- protected phrases (names of the real data, ordinary English) ---
Store Sales – Time Series Forecasting => =
Store Sales - Time Series Forecasting => =
Corporación Favorita => =
# in a picture's footnote the data is named as the field's assumed data, the source stays named
Kaggle Favorita data => assumed hospital data (Kaggle Favorita grocery data as a stand-in)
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
sales forecasts => visit forecasts
sales forecast => visit forecast
sales models => visit models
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
(?<=[,;] )Assumed(?= \w+-?\w* data \(Kaggle) => assumed
# words that occur only in pictures
\bshort (€[\d.]+), left over (€[\d.]+) => understaffed \1, idle \2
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
*Tested over a full year on {{x:n_series}} series of daily patient visits per clinic and service line (data assumed {{datanote}}).*

=== block banner ===
> **📌 About this data: a stand-in for hospital staffing.**
>
> - **What the data really is:** daily grocery sales of a chain in Ecuador (54 stores, 33 product families; Corporación Favorita, Kaggle "Store Sales – Time Series Forecasting").
> - **How it is used:** for teaching, under the assumption that it is hospital data. The numbers are the same as in the retail reading; only the words change.
> - **The mapping (an assumption):** store → clinic, product family → service line, sales → patient visits. The fresh-food families stand for urgent care (care that cannot wait), the long-lasting goods for care that can be moved. A leftover → idle capacity (staff time with no patient to use it), a shortage → understaffing (more patients than the shift can serve well).
> - **The charts use the field's words.** Their numbers are the grocery numbers of the retail reading; only the labels change (clinic, service line, visits).
> - **The prices are assumed.** The price ratio of 4 used for the hospital (section 6.2) and every euro figure are my assumptions, not measurements.
> - **Nothing was measured in a hospital.** No result in this reading comes from hospital data.

=== block who ===
**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), hospital operations, capacity and service-line managers who act on forecasts, and students who are learning evaluation.

=== block data ===
I used this example with my data science students. Here the same idea is applied to data that I assume to be a hospital's {{datanote}}: every clinic and service line has its own history of daily visits (a time series), and each one is forecast {{x:horizon}} days ahead.

=== block gaps ===
**Where the history starts.** For the first of the 13 periods, the 779 days of past visits reach back to June 2014. In the grocery data used as the stand-in, 2014 and early 2015 have months in which whole product families (read as service lines) have almost no recorded visits. In the real grocery data, the fresh-produce family shows about 7,000 units (read as visits) in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} service lines show exactly zero in every one of the 54 clinics (stores in the real data) in their lowest month. This looks like visits that were not recorded, not like low demand. But the data cannot tell me which. I left these months as they are. A model in a real hospital gets the data it gets, and records there can have gaps too.

=== block shelf_life ===
The cost of a miss also depends on whether care can wait: an unused staffed hour is gone, while a planned visit that does not fit today can often be moved to a later day.

=== block cost_intro ===
This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take urgent care, where a visit cannot wait for another day. A forecast that is too high means idle capacity (staff paid for hours with no patient), and one that is too low means understaffing (more patients than the shift can serve well). Suppose a clinic staffs for exactly what the model forecasts:

=== block cost_levels ===
Why it moves: when idle capacity gets dearer, staffing extra hurts more, so the cost level slides down (the fresh-food scenarios of the stand-in data, which here stand in for urgent care: 50%, 30%, 20%). When understaffing costs far more than idle capacity, it slides up (the long-lasting goods scenarios, which here stand in for care that can be moved: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, urgent care has an understaffing cost of €0.30 and an idle-capacity cost of €0.70 per visit (level 30%). These scenario prices are the same in every reading of this guide, so that the numbers match. The hospital price ratio of 4 comes a little further down.

The cost claim covers **urgent care only**. There each day stands on its own: an unused staffed hour cannot be saved for later, and a patient who needed care that day cannot simply be booked for tomorrow, which is what the one-period rule assumes. Care that can be moved is left out of the claim: its visits can be booked for later days, so a one-period cost overstates both its cost and the saving.

=== block your_ratio ===
**A price ratio for hospital staffing.** For a hospital I assume a price ratio of about 4: an understaffed shift costs about four times an idle one (an assumption, because waiting patients, overtime and agency cover usually cost more than a few unused hours). {{x:sweep_at_4}} Read it as one point on the chart above, not as a measurement.

=== block glance_number ===
| Metric | What it tells you | Formula | Use in a hospital |
|---|---|---|---|
| **MAE** | Average miss, in patient visits | mean of \|F − A\| | Typical miss for one service line, in patient visits per day |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a sudden wave of visits |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-staffing or under-staffing |
| **WAPE** | Missed visits per 100 visits seen | Σ\|F − A\| ÷ ΣA | Headline score for a clinic, a service line or a hospital network |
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
> - **Story.** A forecast of patient visits can look good on its error score and still cost money. So I asked what changes when it is judged in two other ways.
> - **Aim.** (1) Evaluation: which forecast is best, and does the answer change with the way of judging? (2) Education: teach how to choose and read a score, at four levels.
> - **Method.** Data (assumed) {{datanote}}: {{x:n_series}} series of daily patient visits ({{x:n_stores}} clinics times {{x:n_families}} service lines), each forecast {{x:horizon}} days ahead from {{x:hist_days}} days of history. Six methods give eight forecasts. Tested on {{x:n_periods}} periods of {{x:horizon}} days over one year ({{x:span}}), plus one final test.
> - **Results.** By **error**, none wins: tuned gradient boosting (many small decision trees added up) and the untuned TFT (a neural network) are level. A later start lets Prophet (a forecasting tool from Meta) catch up. By **yes or no** ("will visits surge?"), a model trained on that question sorts surges better (AUC {{x:cls_auc}} against {{m:G|AUC|d2}}), but it sees newer data, so I name no winner. By **money**, staffing by the price of each mistake saved {{x:t_saving_pos}} only with the tuned model, and a flat markup did as well. The prices are assumed.
> - **Conclusion.** Judge a forecast by the staffing decision it feeds, and try to break your own result first.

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

=== block levels ===
A small surge of patients and a big one start different work on the ward. So draw two or three lines instead of one, each where a new process starts: under +20% the normal roster; from +20% to +50% move staff between wards or extend shifts; from +50% call in extra staff and agency cover and open extra beds. A dip below −20% can free staff for training or leave.

=== block mgr_alarm ===
Many staffing decisions are a yes or a no: call in extra staff for a shift or not, open extra beds or not. For those, ask the data team to count the four outcomes and to put a price on a false alarm (staff called in for nothing) and on a missed surge (a shift left short).

=== block mgr_cutoff ===
When to call in extra staff is a management choice, not a technical default. Tell the data team what a needless call-in and a missed surge cost you, and let the cut-off follow from those prices.

=== block mgr_netgain ===
Judge a surge alarm by what it saves, not by how often it is right. So give the data team your best guess of what a needless call-in and a missed surge cost, even a rough one.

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


=== ex 1 ===
:::ex Exercise 1

**In plain words.** *Urgent care* is care for people who come without an appointment and cannot wait for days. To *staff for the forecast* is to plan just enough nurses and doctors for that many visits.

A clinic forecasts its urgent-care visits each week and staffs for exactly the forecast. Too few staff means that patients wait or are sent elsewhere. Too many means paid hours with no patient, which is much cheaper. Which of A, B and C is the worst forecaster for the clinic, and why?

:::answer

C. It is the only one that is ever too low: in weeks 2 and 4 the clinic was staffed for 10 visits too few, and patients waited. A's big miss is 30 visits too high, and B is always 8 too high. Both are the cheap kind of mistake. C has the best bias of the three and is still the worst for the clinic: the direction of a miss matters, not only its size.

:::

=== ex 2 ===
:::ex Exercise 2

**In plain words.** A *visit model* is a forecast of how many patients come each day.

A colleague trains a visit model for a clinic on 2015 to 2017, then reports its error on a random 20% of the same days. What is wrong, and how would you fix it?

:::answer

Random days mix past and future: the model learns from a Wednesday's visits and is tested on the Tuesday before it. Real forecasts never know the future. Train on days before a start date, test on the days after it, and repeat for many start dates.

:::

=== ex 3 ===
:::ex Exercise 3: the size of the miss

Forecast D misses by 0, 0, 0, 0 and 50 visits. Compute its MAE, MedAE and RMSE. Which of A, B, C and D does each score pick as worst?

:::answer

MAE = 10, MedAE = 0, RMSE = √(2,500 ÷ 5) = 22.4. MAE: D is worst (10). MedAE: C is worst (10), and D looks perfect. RMSE: D is worst by far. Only RMSE warns you about D's disaster week, the one a ward remembers.

:::

=== ex 4 ===
:::ex Exercise 4: the lean

**In plain words.** A *shift* is one block of working hours, such as the night. It is *understaffed* when it has fewer nurses and doctors than its patients need, and *idle* when staff are paid but have no patient.

A model has a bias of −5% on urgent care. What will a clinic that staffs for exactly the forecast notice?

:::answer

On average it staffs for 5% too few visits, so shifts are understaffed more often than they are idle. Bias does not say how often or by how much on a given day; an error score does.

:::

=== ex 5 ===
:::ex Exercise 5: two percentages

**In plain words.** A *service line* is one kind of care that a hospital offers, such as heart care or eye care.

A service line has 0 visits on Monday, when it is closed, and 100 on Tuesday. Forecast X says 1 and 100. Forecast Y says 0 and 90. Which one does sMAPE prefer, and which does WAPE prefer?

:::answer

sMAPE: X scores 200% on Monday and 0% on Tuesday, an average of 100%. Y scores 0% and about 10.5%, an average of 5.3%. sMAPE prefers Y. WAPE: X misses 1 visit out of 100 (1%), Y misses 10 (10%). WAPE prefers X. One visit on a zero day decides sMAPE.

:::

=== ex 6 ===
:::ex Exercise 6: better than what?

**In plain words.** The *emergency room* treats sudden, serious cases at any hour. *Radiology* makes the pictures of the inside of the body: X-rays and scans, mostly by appointment.

A model's MASE is 0.75 for the emergency room and 1.20 for radiology. What does that mean in plain words?

:::answer

For the emergency room, the model's average miss is 25% smaller than that of "same day last week". For radiology it is 20% larger, so for radiology the simple rule would have been better.

:::

=== ex 7 ===
:::ex Exercise 7: one edge

The P90 edge of a clinic is 120 visits. It has 150 visits on one day and 100 on another. Compute the pinball loss of each day.

:::answer

Visits above the edge: 0.9 × (150 − 120) = 27. Visits below: 0.1 × (120 − 100) = 2. Being 30 too low costs far more than being 20 too high, as a 90% edge should.

:::

=== ex 8 ===
:::ex Exercise 8: precision and recall by hand

**In plain words.** To *call in* staff is to ask people who are off duty to come to work, usually at a higher rate of pay.

Compute Prophet's precision and recall yourself from these four boxes. What does each one tell a clinic manager who calls in extra staff on every alarm?

{{tab:confusion}}

:::answer

Precision = TP ÷ (TP + FP) and recall = TP ÷ (TP + FN). Averaged over the periods, about {{x:prec_P}} of Prophet's alarms are real, and it catches about {{x:rec_P}} of the surges. Your pooled numbers will be close to these. For the clinic manager: about that share of the extra shifts was needed, and the clinic was ready for about that share of the surges.

:::

=== ex 9 ===
:::ex Exercise 9: a rare event

**In plain words.** *Intensive care* is the unit for the most seriously ill patients, who are watched around the clock. A *ward* is a normal hospital department with its own beds and staff. A *patient-day* is one patient on one day.

A model warns that a patient on a ward will need intensive care within a day. It has ROC-AUC 0.95, but only 1 patient-day in 1,000 ends that way. Why can PR-AUC still be low?

:::answer

ROC-AUC compares those rare days with the huge number of normal days, and ranking 95% of the normal days below a critical one sounds good. But 5% of a million normal days is 50,000 false alarms around 1,000 real ones, so precision is low at every line, and staff learn to ignore the alarm. PR-AUC shows that; ROC-AUC hides it.

:::

=== ex 10 ===
:::ex Exercise 10: an overconfident model

Model P says 90% for a surge of visits that does not happen. Model Q says 60%. Compute each one's Brier score for that case.

:::answer

P: (0.9 − 0)² = 0.81. Q: (0.6 − 0)² = 0.36. The overconfident model pays more than twice as much.

:::

=== ex 11 ===
:::ex Exercise 11: where to cut

**In plain words.** An *extra shift* is a team called in on top of the plan. *Overtime* is work beyond the normal hours, paid at a higher rate.

A clinic calls in an extra shift when the surge alarm rings. A false alarm costs €300 for a shift nobody needed, and a correct alarm gains €100 in overtime and waiting avoided. From what probability should the clinic act? What does that tell you about the alarm?

:::answer

300 ÷ (300 + 100) = 75%. Act only when a surge is very likely. Few cases will pass, so the alarm will rarely ring, and it may not be worth building at all.

:::

=== ex 12 ===
:::ex Exercise 12: the emergency room

**In plain words.** *Agency cover* is temporary staff hired from an outside firm at short notice, at a still higher price.

In the emergency room, a visit the shift cannot serve well costs €40 in overtime, agency cover and waiting. A staffed visit that does not come costs €10 in idle time. For which level should the emergency room staff?

:::answer

40 ÷ (40 + 10) = 80%: the level visits stay below four days out of five, well above the middle forecast. Understaffing is the expensive mistake, so staff high.

:::

=== ex 13 ===
:::ex Exercise 13: too high or too low?

**In plain words.** A *check-up* is a planned visit without an emergency. A *slot* is one booked place in the day's schedule. To *rebook* is to move the visit to another day.

A check-up can be moved to another day. A check-up that does not fit today costs €5 to rebook. A staffed slot that stays empty costs €15. For which level should the check-up clinic staff, and would the middle forecast be too high or too low for it?

:::answer

5 ÷ (5 + 15) = 25%. The middle forecast (50%) is too high: here the empty slot is the expensive mistake, so staff lower. The same hospital staffs high for the emergency room and low for check-ups.

:::

=== ex 14 ===
:::ex Exercise 14: choose your scores

**In plain words.** A *network* is a group of clinics run by one organisation.

You forecast the daily urgent-care visits of each clinic in a network, to plan the staff. Too few staff means long waits and patients sent elsewhere. Too many means paid idle time, which is cheaper. Pick three scores and say why.

:::answer

One possible set. WAPE, for the overall size of the miss in visits. Bias, to see whether you lean towards understaffing. Pinball loss at a high level such as P80, because understaffing costs more than idle time. Then check them on many past periods, not one.

:::
