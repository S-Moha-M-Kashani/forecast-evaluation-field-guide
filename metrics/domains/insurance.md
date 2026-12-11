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

# ---- the data, named once as a stand-in ----
real grocery sales (54 stores => real grocery sales as a stand-in for claims (54 stores
real grocery sales as a stand-in for claims (54 stores => =
real grocery sales (54 stores, 1,782 series), used as a stand-in for claims => =
real grocery sales => grocery sales used as a stand-in for claims
daily grocery sales from 54 stores in Ecuador => daily grocery sales from 54 stores in Ecuador, read here as incoming claims at 54 claims offices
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
*What should a forecast aim for: a small error, a right yes or no, or the most money? 15 ways to score a forecast (metrics), tested over a full year on 1,782 real series of daily sales that stand in for incoming claims.*

=== block banner ===
> **📌 Read this first: the insurance reading.** The guide was written for grocery retail. This reading tells the same story, with the same numbers, for planning claims-handling capacity: how many handlers a claims office needs on a day. Nothing in the results changes. Only the words do.
>
> - **The data is a stand-in.** It is daily grocery sales from 54 stores and 33 product families in Ecuador (Corporación Favorita, Kaggle "Store Sales – Time Series Forecasting"). It was not collected in insurance, and it says nothing about real claims.
> - **The mapping is an assumption**, made to carry the method over: a store becomes a **claims office**, a product family becomes a **claim type**, and sales become **incoming claims**. The two costs become **idle capacity** (handler time with no claim to work on, the "leftover") and a **backlog** (claims waiting, the "shortage").
> - **The charts keep their retail labels** (store, sales, leftover, shortage). Read them with the mapping above.
> - **The prices are assumed too.** For claims handling I use a price ratio of about 4: a claim in the backlog costs about four times an idle handler slot (section 6.2). No real insurer's costs were used.
> - **This is about handling capacity**, not about reserves or pricing, which are actuarial work.

=== block who ===
**Who this is for.** Data scientists who pick metrics, people who build the reports (analytics and BI), claims-operations managers and capacity planners (workforce management) who act on forecasts, and students who are learning evaluation.

=== block data ===
I used this example with my data science students. Here the same idea is applied to real data that stands in for incoming claims: daily grocery sales in 54 stores in Ecuador (read as claims offices), split into 33 product families (read as claim types). That makes 1,782 series: one claims history per claims office and claim type (a time series). Each one is forecast 28 days ahead.

=== block gaps ===
**Where the history starts.** For the first of the 13 periods, the 779 days of past claims reach back to June 2014. In 2014 and early 2015 the data has months in which whole claim types have almost no recorded claims. In the real grocery data, the fresh-produce family shows about 7,000 units (read as claims) in such a month against about 3.4 million in a normal one. {{x:n_zero_families}} claim types show exactly zero in every one of the 54 claims offices in their lowest month. This looks like claims that were not recorded, not like a quiet month. A gap in a claims system looks the same. But the data cannot tell me which. I left these months as they are. A model in a real company gets the data it gets.

=== block shelf_life ===
The idle-capacity cost also depends on how long a claim can wait: an unused handler slot is lost, but a claim that can wait is only moved to a later day.

=== block cost_intro ===
This section shows what a forecast's misses cost when you need a quantity, not a yes or no. Take same-day claims, the ones that should be handled on the day they arrive. A forecast that is too high means idle capacity (handler time with no claim to work on), and one that is too low means a backlog (claims waiting for the next day). Suppose a claims office plans exactly what the model forecasts:

=== block cost_levels ===
Why it moves: when idle capacity gets dearer, planning extra hurts more, so the cost level slides down (same-day claims: 50%, 30%, 20%). When a backlog costs far more than idle capacity, it slides up (claims that can wait: 94%, 86%, 75%).

The data has no prices, so I assumed some, in three scenarios. In the middle one, same-day claims have a backlog cost of €0.30 and an idle-slot cost of €0.70 per claim (level 30%). This middle scenario was set for food retail, where the stand-in data comes from and leftovers are dear. In claims handling a backlog is more likely to cost more than an idle slot, so the sweep below also shows a price ratio of 4.

The cost finding covers **same-day claims only**. There an idle slot really is lost after one period, which is what the rule assumes [ref. 10]. Claims that can wait are left out of the finding: the work not done today is done on a later day, so a one-period cost overstates both their cost and the saving.

=== block your_ratio ===
**At a price ratio of about 4.** For claims handling I assume that a claim left in the backlog costs about four times an idle handler slot, because a waiting claim risks a late settlement and an unhappy policyholder, while an idle slot costs only paid time. This is an assumption, not a measurement. {{x:sweep_at_4}}

=== block glance_number ===
| Metric | What it tells you | Formula | Use in insurance operations |
|---|---|---|---|
| **MAE** | Average miss, in units | mean of \|F − A\| | Typical miss for one claim type, in claims per day |
| **RMSE** | Typical miss, with big misses counting extra | √(mean of (F − A)²) | When one huge miss hurts most, such as a storm that floods an office with claims |
| **Bias** | Whether you lean high or low | Σ(F − A) ÷ ΣA | Steady over-planning (idle handlers) or under-planning (a growing backlog) |
| **WAPE** | Missed units per 100 units sold | Σ\|F − A\| ÷ ΣA | Headline score for a claims office, a claim type or the whole network |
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
> - A forecast of incoming claims can be judged in three ways: by its **error**, by a correct **yes or no** (surge day or not), or by the **money** its mistakes cost in backlog and idle handlers. Most teams stop at the first.
> - I tested seven forecasts on real grocery sales (54 stores, 1,782 series), used as a stand-in for claims, over a full year, 13 test periods in a row.
> - **By error**, one method wins: gradient boosting (many small decision trees added up), with tuned settings. But the size of the win depends on the data. Change where the past data starts (the training history), and Prophet (a forecasting tool from Meta) is level with gradient boosting at default settings.
> - **By yes or no** ("will tomorrow be a surge day, so do I call in extra handlers?"), a model trained directly on that question sorts surge days better than both forecasts (AUC {{x:cls_auc}} against {{m:G|AUC|d2}} for gradient boosting). But it also sees newer data, so I name no winner.
> - **By money**, planning capacity by the price of each mistake (the newsvendor rule) saved {{x:t_saving_pos}} only with the tuned model. A simple fixed top-up (a flat markup) did as well. The prices are assumed, and the rule fits claims only partly, because a backlog carries over to the next day.
> - The lesson: judge a model by the staffing decision it feeds. And try to break your own result before someone else does.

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

=== block mgr_alarm ===
Your clearest yes-or-no decision is whether to call in extra handlers or approve overtime for tomorrow. Ask the data team to count the four outcomes of such an alarm, and to put a price on a false alarm (paid hours with too little work) and on a missed surge (a backlog that builds up).

=== block mgr_cutoff ===
When to call in extra handlers is your choice, not a technical default. Tell the data team what a false alarm and a missed surge cost you, and let the cut-off for the alarm follow from those prices.

=== block mgr_netgain ===
Judge a surge alarm by the money it saves, not by how often it is right. Here the more accurate cut-off was not the more profitable one. So give the data team your best guess of what an unneeded overtime shift and a missed surge cost, even a rough one.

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
