=== meta ===
label: Insurance
ratio: 4

=== words ===
# ---- protect phrases from shorter rules ----
order of the gaps => =
order of magnitude => =
in order to => =
the order used here => =
the order that works => =
alphabetical order => =
payday => =
Store Sales – Time Series Forecasting => =
forecast-evaluation-field-guide => =
# in a picture's footnote the data is named as the field's assumed data, the source stays named
Kaggle Favorita data => assumed insurance data (Kaggle Favorita grocery data as a stand-in)

grocery sales from 54 stores in Ecuador => =

# ---- people ----
supply-chain and category managers => operations and claims-team managers
a store or a chain => a claims office or the whole network
or a chain => or the whole network
stops a customer's production line => leaves a policyholder without help
customer's => policyholder's
customers => policyholders
customer => policyholder
shops => claims offices
shop => claims office

# ---- store, family, product ----
young-store rule => new-office rule
store-days => office-days
store-day => office-day
stores => claims offices
store => claims office
product families => claim types
product family => claim type
product groups => claim types
product group => claim type
products => claim types
product => claim type
families => claim types
family => claim type

# ---- sales, sold, sell ----
sold nothing in any product family => received no claims of any type
sold nothing in any family => received no claims of any type
has sold for 56 days => has received claims for 56 days
sell 1 and forecast 3 => receive 1 claim and forecast 3
fast-selling => high-volume
on best-sellers => on the busiest claim types
best-sellers => busiest claim types
big sellers => big claim types
small sellers => small claim types
sellers => claim types
selling => receiving
sells => receives
sell => receive
sold => received
will demand surge => will claims surge
order what sales stay below => plan for the level that claims stay below
sales are not demand => claims received are not everything that happened
demand instead of sales => claims that happened instead of claims received
sales => claims

# ---- units ----
kind of unit: pieces, or percent => kind of measure: claims, or percent
every unit of error => every missed claim
each unit of error => each missed claim
unit of empty space => unused slot
10-unit minimum => 10-claim minimum
units of sales => claims
unit of sales => claim
units => claims
unit => claim

# ---- the two costs ----
price of a missing unit => price of a claim in the backlog
a missing unit => a claim in the backlog
a leftover unit => an idle slot
missing units => claims in the backlog
missing unit => claim in the backlog
leftover units => idle slots
leftover unit => idle slot
leftovers and waste => idle capacity
leftover price => idle-slot price
leftover cost => idle-slot cost
shortage price => backlog price
shortage cost => backlog cost
a shortage => a backlog
a leftover => an idle slot
leftovers => idle slots
leftover => idle capacity
shortages => backlogs
shortage => backlog
steady waste or steady empty shelves => steady idle capacity or a steady backlog
full warehouses, waste => idle capacity
fills a warehouse or empties a shelf => builds idle capacity or a backlog
prices for waste and for empty shelves => prices for idle capacity and for a backlog
waste and empty shelves => idle capacity and a backlog
empty shelves during a surge => a backlog during a surge
empty shelves => a backlog
empty shelf => a backlog
an empty shelf => a backlog
the lost sales you avoid => the backlog you avoid
waste => idle capacity
when running out is expensive => when a backlog is expensive

# ---- order (the decision) ----
the best order => the best capacity plan
the wrong order => the wrong capacity plan
for the order => for the capacity plan
to order 90 units or 110 => to plan capacity for 90 claims or 110
order up to => plan capacity up to
how much* to order => how much* capacity to plan
when we order => when we plan capacity
when you order => when you plan capacity
order less than => plan less capacity than
order the middle forecast => plan for the middle forecast
over-ordering => over-planning
under-ordering => under-planning
ordering rules => planning rules
ordering rule => planning rule
order costs => planning costs
order cost => planning cost
order-cost => planning-cost
order levels => capacity levels
order level => capacity level
ordering => planning
ordered => planned
orders => plans
order => plan

# ---- fresh, long-lasting ----
fresh produce is one of the families with near-empty months in its history => some same-day claim types (the fresh families of the real data) have near-empty months in their history
taking out fresh produce alone => taking out the fresh-produce claim type alone
only fresh produce removed => only the fresh-produce claim type removed
per 100 fresh units sold => per 100 same-day claims received
fresh units ordered too many and too few => same-day claims planned for too many and too few
fresh days with sales => days with same-day claims
fresh-food cost => same-day cost
fresh-food => same-day
fresh food => same-day claims
fresh produce => fresh-produce claim type
fresh goods => same-day claims
long-lasting goods => claims that can wait
the goods keep for years and only steady over-ordering hurts => the claims can wait for weeks and only steady over-planning hurts
perishable => same-day
fresh => same-day
goods => claims

# ---- stock, capacity ----
extra staff, extra stock => extra handlers, overtime
extra staff and stock => extra handlers
call in extra staff or not, order extra stock or not => call in extra handlers or not, add extra capacity or not
safety stock => spare capacity
stock model => queue model
stock results => capacity results
extra stock => extra capacity
stock => capacity

# ---- planned events ----
promotion calendar => planned-event calendar
promotion plan => planned events
promotional => planned-event
promotions => planned events
promotion => planned event

# ---- the name of the rule in section 6.2 ----
the textbook ordering rule => the price-of-each-mistake rule
the textbook rule => the price-of-each-mistake rule

# ---- the article's own "claim" ----
cost claim => cost finding
stronger claim => stronger statement

=== fix ===
(?<=[,;] )Assumed(?= \w+-?\w* data \(Kaggle) => assumed
# words that occur only in pictures
\bshort (€[\d.]+), left over (€[\d.]+) => backlog \1, idle \2
\b[Aa]n? an? backlog\b => a backlog
\b([Aa])n idle capacity\b => \1n idle slot
\b(a backlog and) an idle-slot cost\b => \1 an idle slot cost

=== check ===
store
stores
product family
product families
shelf
grocery
safety stock
perishable
bread
rice
shop
seller
sellers
warehouse

=== block subtitle ===
*Tested over a full year on {{x:n_series}} series of daily incoming claims per claims office and claim type (data assumed {{datanote}}).*

=== block banner ===
> **📌 About this data: a stand-in for insurance claims.**
>
> - **What the data really is:** daily grocery sales of a chain in Ecuador (54 stores, 33 product families; Corporación Favorita, Kaggle "Store Sales – Time Series Forecasting").
> - **How it is used:** for teaching, under the assumption that it is claims data, to plan claims-handling capacity (not reserves or pricing, which are actuarial work). The numbers are the same as in the retail reading; only the words change.
> - **The mapping (an assumption):** store → claims office, product family → claim type, sales → incoming claims. A leftover → idle capacity (handler time with no claim to work on), a shortage → a backlog (claims waiting).
> - **The charts use the field's words.** Their numbers are the grocery numbers of the retail reading; only the labels change (claims office, claim type, claims).
> - **The prices are assumed.** For claims handling I use a price ratio of about 4: a claim in the backlog costs about four times an idle handler slot (section 6.2). No real insurer's costs were used.
> - **Nothing was measured in insurance.** No result in this reading comes from claims data.

=== block who ===
**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), claims-operations managers and capacity planners (workforce management) who act on forecasts, and students who are learning evaluation.

=== block data ===
I used this example with my data science students. Here the same idea is applied to data that I assume to be incoming claims {{datanote}}: every claims office and claim type has its own claims history (a time series), and each one is forecast {{x:horizon}} days ahead.

=== block gaps ===
**Where the history starts.** For the first of the 13 periods, the 779 days of past claims reach back to June 2014. In 2014 and early 2015 the data has months in which whole claim types have almost no recorded claims. In the real grocery data, the fresh-produce family shows about 7,000 units (read as claims) in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} claim types show exactly zero in every one of the 54 claims offices in their lowest month. This looks like claims that were not recorded, not like a quiet month. A gap in a claims system looks the same. But the data cannot tell me which. I left these months as they are. A model in a real company gets the data it gets.

=== block shelf_life ===
The idle-capacity cost also depends on how long a claim can wait: an unused handler slot is lost, but a claim that can wait is only moved to a later day.

=== block cost_intro ===
This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take same-day claims, the ones that should be handled on the day they arrive. A forecast that is too high means idle capacity (handler time with no claim to work on), and one that is too low means a backlog (claims waiting for the next day). Suppose a claims office plans exactly what the model forecasts:

=== block cost_levels ===
Why it moves: when idle capacity gets dearer, planning extra hurts more, so the cost level slides down (the fresh-food scenarios of the stand-in data, which here stand in for same-day claims: 50%, 30%, 20%). When a backlog costs far more than idle capacity, it slides up (the long-lasting goods scenarios, which here stand in for claims that can wait: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, same-day claims have a backlog cost of €0.30 and an idle-slot cost of €0.70 per claim (level 30%). This middle scenario was set for food retail, where the stand-in data comes from and leftovers are dear. In claims handling a backlog is more likely to cost more than an idle slot, so the sweep below also shows a price ratio of 4.

The cost finding covers **same-day claims only**. There an idle slot really is lost after one period, which is what the rule assumes. Claims that can wait are left out of the finding: the work not done today is done on a later day, so a one-period cost overstates both their cost and the saving.

=== block your_ratio ===
**At a price ratio of about 4.** For claims handling I assume that a claim left in the backlog costs about four times an idle handler slot, because a waiting claim risks a late settlement and an unhappy policyholder, while an idle slot costs only paid time. This is an assumption, not a measurement. {{x:sweep_at_4}}

=== block glance_number ===
| Metric | What it tells you | Formula | Use in insurance operations |
|---|---|---|---|
| **MAE** | Average miss, in claims | mean of \|F − A\| | Typical miss for one claim type, in claims per day |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a storm that floods an office with claims |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-planning (idle handlers) or under-planning (a growing backlog) |
| **WAPE** | Missed claims per 100 claims received | Σ\|F − A\| ÷ ΣA | Headline score for a claims office, a claim type or the whole network |
| **MAPE** | Average percentage miss per row | mean of (\|F − A\| ÷ A) | Steady claim types with many claims every day |
| **RMSLE** | Proportional miss, on a log scale | √(mean of (log(1 + F) − log(1 + A))²) | Ranges that mix small and large claim types |
| **R²** | Improvement over always predicting the average | 1 − Σ(F − A)² ÷ Σ(A − mean A)² | Quick check only. Differences in claims office size inflate it |

=== block glance_range ===
| Metric | What it tells you | Formula | Use in insurance operations |
|---|---|---|---|
| **Coverage** | How often the real value falls inside the range | rows inside the range ÷ all rows | Check a range before using it to set spare handler capacity |
| **Pinball loss** | How good one edge (quantile q) of the range is | mean of q·(A − F) if too low, (1 − q)·(F − A) if too high | Capacity levels where a backlog and idle capacity cost different amounts |

=== block glance_yesno ===
| Metric | What it tells you | Formula | Use in insurance operations |
|---|---|---|---|
| **Accuracy** | Share of all answers that are right | (TP + TN) ÷ all | Only when both answers are about equally common |
| **Precision** | Share of alarms that are real | TP ÷ (TP + FP) | When acting on an alarm is expensive: extra handlers, overtime |
| **Recall** | Share of real events you catch | TP ÷ (TP + FN) | When missing the event is expensive: a backlog during a surge of claims |
| **F1** | Balance of precision and recall | 2 · precision · recall ÷ (precision + recall) | One score to compare surge alarms |
| **Net gain** | Money earned compared with never acting | TP × gain − FP × cost | Decide whether a surge alarm is worth acting on |
| **AUC** | How often a real event is ranked above a non-event | area under the ROC curve | Rank claim types or days by risk before choosing a cut-off |

=== block limit_demand8 ===
**Claims received are not everything that happened.** Claims are reported with a delay after the event, and some are reported late or not at all. So the claims we count are fewer than the claims that happened, and a backlog is under-counted.

=== block not_transfer ===
**What does not carry over from retail to claims operations.** The method carries over. These parts of the story do not:

- **A backlog carries over to the next day. A lost sale does not.** The cost sections count every period on its own, so they probably understate what a backlog costs. A model with carryover (a queue model) would be closer to claims work.
- **Claims are reported with a delay after the event.** The claims counted today are not all the claims that happened, so the latest days are usually too low.
- **Storms and other catastrophe events drive spikes that no calendar shows.** Holidays and planned events are known in advance. A storm is not. The surge alarm is the part of this guide closest to that problem, and it was not tested on such events.
- **Claims differ greatly in handling time and size, so counts are not workload.** A count of claims is only a stand-in for handling hours. A real plan would weigh claims by the time they need.
- **This is about handling capacity, not about reserves or pricing.** Those are actuarial work and need other methods.

=== block other_q ===
This reading is set in insurance operations, but the method came from retail. **Does it only work in one field? No.**

=== block limit_promo ===
**Planned events known in advance.** All models that use planned events were given the real promotion calendar of the stand-in data for all 28 days, while a claims office would usually know only part of its calendar, and a storm not at all. They probably look more accurate than they would in daily work.

=== block limit_demand12 ===
**Claims received, not everything that happened.** Claims are reported with a delay, and some are never reported, so the counts do not show everything that happened. "Too many" and "too few" are errors against claims received, so a backlog is under-counted, and the cost of planning low (as the 30% cost level does) is probably understated.

=== block limit_units ===
**Counts are not workload.** A claim type mixes claims of very different size and handling time, and handlers work on single claims, not on types. One price per claim for a whole type makes the euro totals an illustration, not a cost estimate, and real savings per claim type, or in handling hours, could be larger or smaller.

=== block gl_leftover ===
**Leftover, shortage (idle capacity, backlog)**: a leftover is a handler slot planned but not used (too much). A shortage is a claim that came but could not be handled in time (too little). Textbooks call their costs overage and underage. (sections 5.8, 6)

=== block other_fields ===
| Field | Running short or missing costs… | Too much or a false alarm costs… | Number or yes/no? |
|---|---|---|---|
| Food retail (where the method came from) | Lost sales, empty shelves | Waste and markdowns | Number (units to order) |
| Hospital and call-centre staffing | Long waits, overtime | Idle staff | Number (staff per hour) |
| Spare parts | A stopped production line | Tied-up capital | Number (parts in stock) |
| Energy trading | Buying at the peak price | Selling the surplus cheaply | Number (energy to buy) |
| Fraud alerts | Missed fraud | A blocked good customer | Yes/no |
| Machine maintenance | A breakdown | An unnecessary service | Yes/no |
| Fashion and seasonal goods | Lost sales | Markdowns | Number (units to buy) |

**Mini example (illustrative numbers, not from the study).** A claims office plans handler slots for each day. An idle slot costs €30. A claim left in the backlog costs €120, a price ratio of 4. The cost level is 120 ÷ (120 + 30) = 80%, so plan for the number of claims that is not exceeded on 4 days in 5, not for the middle.

=== block minute ===
> - **Story.** A forecast of incoming claims can look good on its error score and still cost money. So I asked what changes when it is judged in two other ways.
> - **Aim.** (1) Evaluation: which forecast is best, and does the answer change with the way of judging? (2) Education: teach how to choose and read a score, at four levels.
> - **Method.** Data (assumed) {{datanote}}: {{x:n_series}} series of daily incoming claims ({{x:n_stores}} claims offices times {{x:n_families}} claim types), each forecast {{x:horizon}} days ahead from {{x:hist_days}} days of history. Six methods give eight forecasts. Tested on {{x:n_periods}} periods of {{x:horizon}} days over one year ({{x:span}}), plus one final test.
> - **Results.** By **error**, none wins: tuned gradient boosting (many small decision trees added up) and the untuned TFT (a neural network) are level. A later start lets Prophet (a forecasting tool from Meta) catch up. By **yes or no** ("will tomorrow be a surge day?"), a model trained on that question sorts surges better (AUC {{x:cls_auc}} against {{m:G|AUC|d2}}), but it sees newer data, so I name no winner. By **money**, planning capacity by the price of each mistake saved {{x:t_saving_pos}} only with the tuned model, and a flat markup did as well. The prices are assumed.
> - **Conclusion.** Judge a model by the staffing decision it feeds, and try to break your own result first.

=== block mgr_path ===
> **💼 If you run claims operations: your reading path**
>
> - **Section 5 is your core: the surge alarm.** It answers "will tomorrow be a surge day, so do I call in extra handlers or approve overtime?". Read 5.1 (the four outcomes of an alarm), 5.7 (where to set the alarm) and 5.8 (what the alarm earns).
> - **Section 6.1 prices the two mistakes: a backlog against idle handlers.** It shows how to compare models by what their misses cost, once you put a price on both.
> - **Section 6.2 fits only partly.** Its rule treats each day on its own. In claims a backlog carries over to the next day, so the rule probably understates the cost of planning too low. Read it for the idea, not for the exact level.
> - **Sections 2 and 8 tell you how far to trust the results:** how the models were tested over a full year, and what the numbers do not prove, including what does not carry over from retail to claims.
> - **Sections 9 and 10 are the recipe and the take-aways** to bring to your data team.
> - **You can skip** the metric details in sections 3 and 4, the blue boxes, and sections 11 and 12, which are for data scientists. Section 7 is a lookup table if a word comes up.

=== block rule_title ===
Plan to the price of each mistake (the newsvendor rule)

=== block levels ===
A small surge of claims and a big one start different work in the claims team. So draw two or three lines instead of one, each where a new process starts: under +20% the normal plan; from +20% to +50% approve overtime; from +50% bring in handlers from other teams or an outside partner and tell customers about longer waits. A dip below −20% can free handlers for training or older cases.

=== block mgr_alarm ===
Your clearest yes-or-no decision is whether to call in extra handlers or approve overtime for tomorrow. Ask the data team to count the four outcomes of such an alarm, and to put a price on a false alarm (paid hours with too little work) and on a missed surge (a backlog that builds up).

=== block mgr_cutoff ===
When to call in extra handlers is your choice, not a technical default. Tell the data team what a false alarm and a missed surge cost you, and let the cut-off for the alarm follow from those prices.

=== block mgr_netgain ===
Judge a surge alarm by the money it saves, not by how often it is right. So give the data team your best guess of what an unneeded overtime shift and a missed surge cost, even a rough one.

=== block mgr_cost ===
Which model is cheaper can depend on your prices for idle handler time and for a backlog. Give the data team those two prices, and ask how the answer changes if the prices are wrong.

=== block mgr_rule ===
When a backlog costs more than idle handlers, do not simply plan capacity for the middle forecast. But this rule treats each day on its own, while a backlog carries over to the next day, so ask the data team to check it with a model that carries the backlog forward (a queue model). And before you switch, test it for a full year against the simple top-up your planners already use.

=== block mgr_decision ===
Start from the staffing decision, not from the model. Ask the data team to show that the clever way beats the simple way on your own claims data before you invest in it.

=== block mgr_limits ===
Treat these results as a tested method, not as a promise of savings. The data is a stand-in, not real claims, the prices are invented, and claims received are not everything that happened. So redo the money part with your own claims data and your own prices.

=== block mgr_message ===
ask "what does a backlog cost us, and what do idle handlers cost us?" before asking "which model is best?". And ask your data scientists two more questions: over how many months was this tested, and what happens to the model when the claims history is not clean? {{x:manager_cost_sentence}}


=== ex 1 ===
:::ex Exercise 1

**In plain words.** A *claim* is a customer's request to be paid for a loss, such as a car accident. A *handler* is the employee who checks the claim and pays it. A *handler slot* is the time to handle one claim, and it is *idle* when no claim fills it. The *backlog* is the pile of claims still waiting.

A claims office plans its handlers each week for exactly the forecast. Read the misses in the table as claims. A claim left in the backlog costs about four times an idle handler slot. Count 1 for each idle slot and 4 for each claim in the backlog. Which of A, B and C is the most expensive forecaster, and why?

:::answer

C. A has 30 idle slots, which counts 30. B has 5 × 8 = 40 idle slots, which counts 40. C has 20 idle slots and 20 claims in the backlog, which counts 20 + 4 × 20 = 100. C has the best bias of the three and still costs the most, because it is the only one that is ever too low. The direction of a miss matters, not only its size.

:::

=== ex 2 ===
:::ex Exercise 2

**In plain words.** A *claims model* is a forecast of how many claims arrive each day.

A colleague trains a claims model for a claims office on 2015 to 2017, then reports its error on a random 20% of the same days. What is wrong, and how would you fix it?

:::answer

Random days mix past and future: the model learns from a Wednesday's claims and is tested on the Tuesday before it. Real forecasts never know the future. Train on days before a start date, test on the days after it, and repeat for many start dates.

:::

=== ex 3 ===
:::ex Exercise 3: the size of the miss

**In plain words.** After a *storm*, claims arrive in a wave, because many homes and cars are damaged at once.

Forecast D misses by 0, 0, 0, 0 and 50 claims. Compute its MAE, MedAE and RMSE. Which of A, B, C and D does each score pick as worst?

:::answer

MAE = 10, MedAE = 0, RMSE = √(2,500 ÷ 5) = 22.4. MAE: D is worst (10). MedAE: C is worst (10), and D looks perfect. RMSE: D is worst by far. Only RMSE warns you about D's disaster week, the one after a storm.

:::

=== ex 4 ===
:::ex Exercise 4: the lean

**In plain words.** A *lean* is a steady tilt to one side: here, planning for fewer claims than arrive.

A model has a bias of −5% on same-day claims. What will a claims office that plans exactly the forecast notice?

:::answer

On average it plans for 5% too few claims, so the backlog grows more often than handlers sit idle. Bias does not say how often or by how much on a given day; an error score does.

:::

=== ex 5 ===
:::ex Exercise 5: two percentages

**In plain words.** A *claim type* is one kind of loss, such as car, home or travel.

A claim type has 0 claims on Monday and 100 on Tuesday. Forecast X says 1 and 100. Forecast Y says 0 and 90. Which one does sMAPE prefer, and which does WAPE prefer?

:::answer

sMAPE: X scores 200% on Monday and 0% on Tuesday, an average of 100%. Y scores 0% and about 10.5%, an average of 5.3%. sMAPE prefers Y. WAPE: X misses 1 claim out of 100 (1%), Y misses 10 (10%). WAPE prefers X. One claim on a zero day decides sMAPE.

:::

=== ex 6 ===
:::ex Exercise 6: better than what?

**In plain words.** *Motor claims* come from car accidents and arrive steadily. *Storm claims* come from weather damage and arrive in waves.

A model's MASE is 0.75 for motor claims and 1.20 for storm claims. What does that mean in plain words?

:::answer

For motor claims, the model's average miss is 25% smaller than that of "same day last week". For storm claims it is 20% larger, so for storm claims the simple rule would have been better.

:::

=== ex 7 ===
:::ex Exercise 7: one edge

The P90 edge of a claims office is 120 claims. It receives 150 claims on one day and 100 on another. Compute the pinball loss of each day.

:::answer

Claims above the edge: 0.9 × (150 − 120) = 27. Claims below: 0.1 × (120 − 100) = 2. Being 30 too low costs far more than being 20 too high, as a 90% edge should.

:::

=== ex 8 ===
:::ex Exercise 8: precision and recall by hand

**In plain words.** A *team lead* runs a group of handlers. *Overtime* is work beyond the normal hours, paid at a higher rate.

Compute Prophet's precision and recall yourself from these four boxes. What does each one tell a team lead who books overtime on every alarm?

{{tab:confusion}}

:::answer

Precision = TP ÷ (TP + FP) and recall = TP ÷ (TP + FN). Averaged over the periods, about {{x:prec_P}} of Prophet's alarms are real, and it catches about {{x:rec_P}} of the surges. Your pooled numbers will be close to these. For the team lead: about that share of the booked overtime was needed, and the office was ready for about that share of the surges.

:::

=== ex 9 ===
:::ex Exercise 9: a rare event

**In plain words.** *Fraud* is a claim for a loss that did not happen, or that is made larger than it was. *Investigators* are the staff who check suspicious claims by hand.

A fraud model has ROC-AUC 0.95, but only 1 claim in 1,000 is fraud. Why can PR-AUC still be low?

:::answer

ROC-AUC compares the fraud with the huge number of honest claims, and ranking 95% of those below a fraud sounds good. But 5% of a million honest claims is 50,000 false alarms around 1,000 frauds, so precision is low at every line: most claims sent to the investigators are honest. PR-AUC shows that; ROC-AUC hides it.

:::

=== ex 10 ===
:::ex Exercise 10: an overconfident model

Model P says 90% for a surge of claims that does not happen. Model Q says 60%. Compute each one's Brier score for that case.

:::answer

P: (0.9 − 0)² = 0.81. Q: (0.6 − 0)² = 0.36. The overconfident model pays more than twice as much.

:::

=== ex 11 ===
:::ex Exercise 11: where to cut

**In plain words.** A *late settlement* is a claim paid after the promised time, which can cost a penalty and the customer's goodwill.

A claims office books overtime when the surge alarm rings. A false alarm costs €300 for overtime nobody needed, and a correct alarm gains €100 in late settlements avoided. From what probability should the office act? What does that tell you about the alarm?

:::answer

300 ÷ (300 + 100) = 75%. Act only when a surge is very likely. Few cases will pass, so the alarm will rarely ring, and it may not be worth building at all.

:::

=== ex 12 ===
:::ex Exercise 12: the same-day desk

**In plain words.** The *same-day desk* is the team for claims that must be handled on the day they arrive. A *policyholder* is the customer who holds the insurance contract. *Capacity* is how many claims the team can handle in a day.

At the same-day desk, a claim left for tomorrow costs €20 in a late settlement and an unhappy policyholder. An idle handler slot costs €5. For which level should the desk plan its capacity?

:::answer

20 ÷ (20 + 5) = 80%: the level claims stay below four days out of five, well above the middle forecast. The backlog is the expensive mistake, so plan high.

:::

=== ex 13 ===
:::ex Exercise 13: too high or too low?

**In plain words.** A *glass claim* is a claim for a broken window or windscreen.

A glass claim can wait a few days without harm. A claim that waits one more day costs €2. An idle handler slot costs €6. For which level should the team plan its capacity, and would the middle forecast be too high or too low for it?

:::answer

2 ÷ (2 + 6) = 25%. The middle forecast (50%) is too high: here the idle slot is the expensive mistake, so plan lower. The same insurer plans high for the same-day desk and low for claims that can wait.

:::

=== ex 14 ===
:::ex Exercise 14: choose your scores

You forecast the daily claims of each claims office, to plan the handlers. Too few handlers means a backlog, late settlements and unhappy policyholders. Too many means paid idle time, which is cheaper. Pick three scores and say why.

:::answer

One possible set. WAPE, for the overall size of the miss in claims. Bias, to see whether you lean towards planning too little. Pinball loss at a high level such as P80, because a backlog costs more than idle time. Then check them on many past periods, not one.

:::
