# Pictures: what was checked and what was corrected

Made by `picture_check.py` from `picture_strings.json`. Per picture and field: the words of the picture that the field's word list changes (the drawing and every number stay), and the words of the field's check list that remain (none, except names of the real data). "looked at": the field version was looked at by eye (clipped titles, overlaps, grammar).

| picture | spare_parts | hospital | energy | insurance |
|---|---|---|---|---|
| cmp-acc.png | same as retail | same as retail | same as retail | same as retail |
| cmp-auc.png | same as retail | same as retail | same as retail | same as retail |
| cmp-auc_cls.png | same as retail | same as retail | same as retail | same as retail |
| cmp-bias.png | same as retail | same as retail | same as retail | same as retail |
| cmp-cost_mid-cost_markup-cost_level.png | 3 changed, looked at | 3 changed, looked at | 3 changed, looked at | 3 changed, looked at |
| cmp-f1.png | same as retail | same as retail | same as retail | same as retail |
| cmp-fresh_over-fresh_short.png | 4 changed, looked at | 4 changed, looked at | 2 changed, looked at | 4 changed, looked at |
| cmp-mae.png | same as retail | 1 changed, looked at | same as retail | 1 changed, looked at |
| cmp-mape.png | same as retail | same as retail | same as retail | same as retail |
| cmp-net5-net10-net20.png | same as retail | same as retail | same as retail | same as retail |
| cmp-prec.png | same as retail | same as retail | same as retail | same as retail |
| cmp-r2.png | same as retail | same as retail | same as retail | same as retail |
| cmp-rec.png | same as retail | same as retail | same as retail | same as retail |
| cmp-rmse.png | same as retail | 1 changed, looked at | same as retail | 1 changed, looked at |
| cmp-rmsle.png | same as retail | same as retail | same as retail | same as retail |
| cmp-tcost_mid-tcost_markup.png | 2 changed, looked at | 2 changed, looked at | 2 changed, looked at | 2 changed, looked at |
| cmp-wape.png | same as retail | same as retail | same as retail | same as retail |
| eval13-year.png | 1 changed, looked at | 1 changed, looked at | 1 changed, looked at | 1 changed, looked at |
| metrics-alarms.png | 1 changed, looked at | 1 changed, looked at | 1 changed, looked at | 1 changed, looked at |
| metrics-cmp-coverage.png | 2 changed, looked at | 2 changed, looked at | 2 changed, looked at | 2 changed, looked at |
| metrics-cmp-number.png | same as retail | 2 changed, looked at | same as retail | 2 changed, looked at |
| metrics-cmp-pinball.png | same as retail | 1 changed, looked at | same as retail | 1 changed, looked at |
| metrics-cmp-yes-no.png | same as retail | same as retail | same as retail | same as retail |
| metrics-cost.png | 2 changed, looked at | 4 changed, looked at | 4 changed, looked at | 4 changed, looked at |
| metrics-guide-steps.png | same as retail | same as retail | same as retail | same as retail |
| metrics-headline.png | 2 changed, looked at | 7 changed, looked at | 7 changed, looked at | 7 changed, looked at |
| metrics-net.png | 1 changed, looked at | 1 changed, looked at | 1 changed, looked at | 1 changed, looked at |
| metrics-order-level.png | 5 changed, looked at | 13 changed, looked at | 13 changed, looked at | 13 changed, looked at |
| metrics-research.png | 3 changed, looked at | 6 changed, looked at | 6 changed, looked at | 6 changed, looked at |
| metrics-sweep.png | 2 changed, looked at | 4 changed, looked at | 4 changed, looked at | 4 changed, looked at |
| metrics-threshold-pr.png | same as retail | same as retail | same as retail | same as retail |
| metrics-threshold.png | same as retail | same as retail | same as retail | same as retail |
| winner-gaps.png | same as retail | same as retail | same as retail | same as retail |
| winner-ranks.png | same as retail | same as retail | same as retail | same as retail |

## What changed, picture by picture

### cmp-cost_mid-cost_markup-cost_level.png · spare_parts

- `Order cost, fresh · lower is better` → `Order cost, ageing · lower is better`
- `Order cost, fresh · lower is better` → `Order cost, ageing · lower is better`
- `Order cost, fresh · lower is better` → `Order cost, ageing · lower is better`

### cmp-cost_mid-cost_markup-cost_level.png · hospital

- `Order cost, fresh · lower is better` → `Staffing cost, urgent-care · lower is better`
- `Order cost, fresh · lower is better` → `Staffing cost, urgent-care · lower is better`
- `Order cost, fresh · lower is better` → `Staffing cost, urgent-care · lower is better`

### cmp-cost_mid-cost_markup-cost_level.png · energy

- `Order cost, fresh · lower is better` → `Purchase cost, fresh · lower is better`
- `Order cost, fresh · lower is better` → `Purchase cost, fresh · lower is better`
- `Order cost, fresh · lower is better` → `Purchase cost, fresh · lower is better`

### cmp-cost_mid-cost_markup-cost_level.png · insurance

- `Order cost, fresh · lower is better` → `Planning cost, same-day · lower is better`
- `Order cost, fresh · lower is better` → `Planning cost, same-day · lower is better`
- `Order cost, fresh · lower is better` → `Planning cost, same-day · lower is better`

### cmp-fresh_over-fresh_short.png · spare_parts

- `Too many (fresh) · lower is better` → `Too many (ageing) · lower is better`
- `Gap GB − Weekday avg.: −0.6 per 100 sold` → `Gap GB − Weekday avg.: −0.6 per 100 used`
- `Too few (fresh) · lower is better` → `Too few (ageing) · lower is better`
- `Gap GB − Weekday avg.: −0.4 per 100 sold` → `Gap GB − Weekday avg.: −0.4 per 100 used`

### cmp-fresh_over-fresh_short.png · hospital

- `Too many (fresh) · lower is better` → `Idle capacity (urgent-care) · lower is better`
- `Gap GB − Weekday avg.: −0.6 per 100 sold` → `Gap GB − Weekday avg.: −0.6 per 100 seen`
- `Too few (fresh) · lower is better` → `Understaffing (urgent-care) · lower is better`
- `Gap GB − Weekday avg.: −0.4 per 100 sold` → `Gap GB − Weekday avg.: −0.4 per 100 seen`

### cmp-fresh_over-fresh_short.png · energy

- `Gap GB − Weekday avg.: −0.6 per 100 sold` → `Gap GB − Weekday avg.: −0.6 per 100 consumed`
- `Gap GB − Weekday avg.: −0.4 per 100 sold` → `Gap GB − Weekday avg.: −0.4 per 100 consumed`

### cmp-fresh_over-fresh_short.png · insurance

- `Too many (fresh) · lower is better` → `Too many (same-day) · lower is better`
- `Gap GB − Weekday avg.: −0.6 per 100 sold` → `Gap GB − Weekday avg.: −0.6 per 100 received`
- `Too few (fresh) · lower is better` → `Too few (same-day) · lower is better`
- `Gap GB − Weekday avg.: −0.4 per 100 sold` → `Gap GB − Weekday avg.: −0.4 per 100 received`

### cmp-mae.png · hospital

- `Gap GB − Weekday avg.: −14.7 units` → `Gap GB − Weekday avg.: −14.7 visits`

### cmp-mae.png · insurance

- `Gap GB − Weekday avg.: −14.7 units` → `Gap GB − Weekday avg.: −14.7 claims`

### cmp-rmse.png · hospital

- `Gap GB − Weekday avg.: −50.1 units` → `Gap GB − Weekday avg.: −50.1 visits`

### cmp-rmse.png · insurance

- `Gap GB − Weekday avg.: −50.1 units` → `Gap GB − Weekday avg.: −50.1 claims`

### cmp-tcost_mid-tcost_markup.png · spare_parts

- `Order cost, fresh, tuned · lower is better` → `Order cost, ageing, tuned · lower is better`
- `Order cost, fresh, tuned · lower is better` → `Order cost, ageing, tuned · lower is better`

### cmp-tcost_mid-tcost_markup.png · hospital

- `Order cost, fresh, tuned · lower is better` → `Staffing cost, urgent-care, tuned · lower is better`
- `Order cost, fresh, tuned · lower is better` → `Staffing cost, urgent-care, tuned · lower is better`

### cmp-tcost_mid-tcost_markup.png · energy

- `Order cost, fresh, tuned · lower is better` → `Purchase cost, fresh, tuned · lower is better`
- `Order cost, fresh, tuned · lower is better` → `Purchase cost, fresh, tuned · lower is better`

### cmp-tcost_mid-tcost_markup.png · insurance

- `Order cost, fresh, tuned · lower is better` → `Planning cost, same-day, tuned · lower is better`
- `Order cost, fresh, tuned · lower is better` → `Planning cost, same-day, tuned · lower is better`

### eval13-year.png · spare_parts

- `WAPE (units missed per 100 sold)` → `WAPE (units missed per 100 used)`

### eval13-year.png · hospital

- `WAPE (units missed per 100 sold)` → `WAPE (visits missed per 100 seen)`

### eval13-year.png · energy

- `WAPE (units missed per 100 sold)` → `WAPE (units missed per 100 consumed)`

### eval13-year.png · insurance

- `WAPE (units missed per 100 sold)` → `WAPE (claims missed per 100 received)`

### metrics-alarms.png · spare_parts

- `Surge = 20% or more above the usual weekday, for series selling 10+ units a day. Cross-validation: average ± spread of 13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017. Kaggle Favorita data.` → `Surge = 20% or more above the usual weekday, for series with usage of 10+ units a day. Cross-validation: average ± spread of 13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017. Assumed spare-parts data (Kaggle Favorita grocery data as a stand-in).`

### metrics-alarms.png · hospital

- `Surge = 20% or more above the usual weekday, for series selling 10+ units a day. Cross-validation: average ± spread of 13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017. Kaggle Favorita data.` → `Surge = 20% or more above the usual weekday, for series seeing 10+ visits a day. Cross-validation: average ± spread of 13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017. Assumed hospital data (Kaggle Favorita grocery data as a stand-in).`

### metrics-alarms.png · energy

- `Surge = 20% or more above the usual weekday, for series selling 10+ units a day. Cross-validation: average ± spread of 13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017. Kaggle Favorita data.` → `Surge = 20% or more above the usual weekday, for series consuming 10+ units a day. Cross-validation: average ± spread of 13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017. Assumed energy data (Kaggle Favorita grocery data as a stand-in).`

### metrics-alarms.png · insurance

- `Surge = 20% or more above the usual weekday, for series selling 10+ units a day. Cross-validation: average ± spread of 13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017. Kaggle Favorita data.` → `Surge = 20% or more above the usual weekday, for series receiving 10+ claims a day. Cross-validation: average ± spread of 13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017. Assumed insurance data (Kaggle Favorita grocery data as a stand-in).`

### metrics-cmp-coverage.png · spare_parts

- `Share of real sales inside the 80% range` → `Share of real usage inside the 80% range`
- `13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017; final test 19 Jul – 15 Aug 2017. Days with sales only.` → `13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017; final test 19 Jul – 15 Aug 2017. Days with usage only.`

### metrics-cmp-coverage.png · hospital

- `Share of real sales inside the 80% range` → `Share of real visits inside the 80% range`
- `13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017; final test 19 Jul – 15 Aug 2017. Days with sales only.` → `13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017; final test 19 Jul – 15 Aug 2017. Days with visits only.`

### metrics-cmp-coverage.png · energy

- `Share of real sales inside the 80% range` → `Share of real consumption inside the 80% range`
- `13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017; final test 19 Jul – 15 Aug 2017. Days with sales only.` → `13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017; final test 19 Jul – 15 Aug 2017. Days with consumption only.`

### metrics-cmp-coverage.png · insurance

- `Share of real sales inside the 80% range` → `Share of real claims inside the 80% range`
- `13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017; final test 19 Jul – 15 Aug 2017. Days with sales only.` → `13 periods of 28 days, 20 Jul 2016 – 18 Jul 2017; final test 19 Jul – 15 Aug 2017. Days with claims only.`

### metrics-cmp-number.png · hospital

- `MAE (units)` → `MAE (visits)`
- `RMSE (units)` → `RMSE (visits)`

### metrics-cmp-number.png · insurance

- `MAE (units)` → `MAE (claims)`
- `RMSE (units)` → `RMSE (claims)`

### metrics-cmp-pinball.png · hospital

- `Pinball loss at P90, units (lower is better)` → `Pinball loss at P90, visits (lower is better)`

### metrics-cmp-pinball.png · insurance

- `Pinball loss at P90, units (lower is better)` → `Pinball loss at P90, claims (lower is better)`

### metrics-cost.png · spare_parts

- `Cost of forecast errors per 100 fresh units sold (1 = the cost of one leftover unit)` → `Cost of forecast errors per 100 ageing units used (1 = the cost of one leftover unit)`
- `Assumes the store orders exactly the forecast. Errors are against recorded sales, not real waste. Year: 20 Jul 2016 – 18 Jul 2017; final test: 19 Jul – 15 Aug 2017.` → `Assumes the warehouse orders exactly the forecast. Errors are against recorded usage, not real idle stock. Year: 20 Jul 2016 – 18 Jul 2017; final test: 19 Jul – 15 Aug 2017.`

### metrics-cost.png · hospital

- `Cost of forecast errors per 100 fresh units sold (1 = the cost of one leftover unit)` → `Cost of forecast errors per 100 urgent-care visits seen (1 = the cost of one visit of idle capacity)`
- `Cost of a missing unit ÷ cost of a leftover unit` → `Cost of a visit left understaffed ÷ cost of a visit of idle capacity`
- `Cost of a missing unit ÷ cost of a leftover unit` → `Cost of a visit left understaffed ÷ cost of a visit of idle capacity`
- `Assumes the store orders exactly the forecast. Errors are against recorded sales, not real waste. Year: 20 Jul 2016 – 18 Jul 2017; final test: 19 Jul – 15 Aug 2017.` → `Assumes the clinic staffs for exactly the forecast. Errors are against recorded visits, not real idle capacity. Year: 20 Jul 2016 – 18 Jul 2017; final test: 19 Jul – 15 Aug 2017.`

### metrics-cost.png · energy

- `Cost of forecast errors per 100 fresh units sold (1 = the cost of one leftover unit)` → `Cost of forecast errors per 100 fresh-food units consumed (1 = the cost of one surplus unit)`
- `Cost of a missing unit ÷ cost of a leftover unit` → `Cost of a missing unit ÷ cost of a surplus unit`
- `Cost of a missing unit ÷ cost of a leftover unit` → `Cost of a missing unit ÷ cost of a surplus unit`
- `Assumes the store orders exactly the forecast. Errors are against recorded sales, not real waste. Year: 20 Jul 2016 – 18 Jul 2017; final test: 19 Jul – 15 Aug 2017.` → `Assumes the supply area buys exactly the forecast. Errors are against recorded consumption, not real surplus. Year: 20 Jul 2016 – 18 Jul 2017; final test: 19 Jul – 15 Aug 2017.`

### metrics-cost.png · insurance

- `Cost of forecast errors per 100 fresh units sold (1 = the cost of one leftover unit)` → `Cost of forecast errors per 100 same-day claims received (1 = the cost of one idle slot)`
- `Cost of a missing unit ÷ cost of a leftover unit` → `Cost of a claim in the backlog ÷ cost of an idle slot`
- `Cost of a missing unit ÷ cost of a leftover unit` → `Cost of a claim in the backlog ÷ cost of an idle slot`
- `Assumes the store orders exactly the forecast. Errors are against recorded sales, not real waste. Year: 20 Jul 2016 – 18 Jul 2017; final test: 19 Jul – 15 Aug 2017.` → `Assumes the claims office plans exactly the forecast. Errors are against recorded claims, not real idle capacity. Year: 20 Jul 2016 – 18 Jul 2017; final test: 19 Jul – 15 Aug 2017.`

### metrics-headline.png · spare_parts

- `How much cheaper the first is (order cost, fresh food, 28 days)` → `How much cheaper the first is (order cost, parts that age, 28 days)`
- `Assumed prices: €0.30 per missing unit, €0.70 per leftover unit (fresh families only). Prophet's cost level is estimated from its 80% range.` → `Assumed prices: €0.30 per missing unit, €0.70 per leftover unit (part groups that age only). Prophet's cost level is estimated from its 80% range.`

### metrics-headline.png · hospital

- `Between models, same ordering rule` → `Between models, same staffing rule`
- `Between ordering rules, same model (gradient boosting)` → `Between staffing rules, same model (gradient boosting)`
- `How much cheaper the first is (order cost, fresh food, 28 days)` → `How much cheaper the first is (staffing cost, urgent care, 28 days)`
- `Gradient boosting vs Prophet,
both order the middle` → `Gradient boosting vs Prophet,
both staff for the middle`
- `Gradient boosting vs Prophet,
both order the middle` → `Gradient boosting vs Prophet,
both staff for the middle`
- `Over the year the model moved fresh-food cost far more than the ordering rule` → `Over the year the model moved urgent-care cost far more than the staffing rule`
- `Assumed prices: €0.30 per missing unit, €0.70 per leftover unit (fresh families only). Prophet's cost level is estimated from its 80% range.` → `Assumed prices: €0.30 per missing visit, €0.70 per visit of idle capacity (urgent-care service lines only). Prophet's cost level is estimated from its 80% range.`

### metrics-headline.png · energy

- `Between models, same ordering rule` → `Between models, same buying rule`
- `Between ordering rules, same model (gradient boosting)` → `Between buying rules, same model (gradient boosting)`
- `How much cheaper the first is (order cost, fresh food, 28 days)` → `How much cheaper the first is (purchase cost, the fresh-food groups, 28 days)`
- `Gradient boosting vs Prophet,
both order the middle` → `Gradient boosting vs Prophet,
both buy the middle`
- `Gradient boosting vs Prophet,
both order the middle` → `Gradient boosting vs Prophet,
both buy the middle`
- `Over the year the model moved fresh-food cost far more than the ordering rule` → `Over the year the model moved fresh-food cost far more than the buying rule`
- `Assumed prices: €0.30 per missing unit, €0.70 per leftover unit (fresh families only). Prophet's cost level is estimated from its 80% range.` → `Assumed prices: €0.30 per missing unit, €0.70 per surplus unit (fresh customer groups only). Prophet's cost level is estimated from its 80% range.`

### metrics-headline.png · insurance

- `Between models, same ordering rule` → `Between models, same planning rule`
- `Between ordering rules, same model (gradient boosting)` → `Between planning rules, same model (gradient boosting)`
- `How much cheaper the first is (order cost, fresh food, 28 days)` → `How much cheaper the first is (planning cost, same-day claims, 28 days)`
- `Gradient boosting vs Prophet,
both order the middle` → `Gradient boosting vs Prophet,
both plan the middle`
- `Gradient boosting vs Prophet,
both order the middle` → `Gradient boosting vs Prophet,
both plan the middle`
- `Over the year the model moved fresh-food cost far more than the ordering rule` → `Over the year the model moved same-day cost far more than the planning rule`
- `Assumed prices: €0.30 per missing unit, €0.70 per leftover unit (fresh families only). Prophet's cost level is estimated from its 80% range.` → `Assumed prices: €0.30 per claim in the backlog, €0.70 per idle slot (same-day claim types only). Prophet's cost level is estimated from its 80% range.`

### metrics-net.png · spare_parts

- `Invented prices, to show the method. Each model uses its best cut-off, chosen on the same 13 periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Kaggle Favorita data, 20 Jul 2016 – 15 Aug 2017.` → `Invented prices, to show the method. Each model uses its best cut-off, chosen on the same 13 periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Assumed spare-parts data (Kaggle Favorita grocery data as a stand-in), 20 Jul 2016 – 15 Aug 2017.`

### metrics-net.png · hospital

- `Invented prices, to show the method. Each model uses its best cut-off, chosen on the same 13 periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Kaggle Favorita data, 20 Jul 2016 – 15 Aug 2017.` → `Invented prices, to show the method. Each model uses its best cut-off, chosen on the same 13 periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Assumed hospital data (Kaggle Favorita grocery data as a stand-in), 20 Jul 2016 – 15 Aug 2017.`

### metrics-net.png · energy

- `Invented prices, to show the method. Each model uses its best cut-off, chosen on the same 13 periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Kaggle Favorita data, 20 Jul 2016 – 15 Aug 2017.` → `Invented prices, to show the method. Each model uses its best cut-off, chosen on the same 13 periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Assumed energy data (Kaggle Favorita grocery data as a stand-in), 20 Jul 2016 – 15 Aug 2017.`

### metrics-net.png · insurance

- `Invented prices, to show the method. Each model uses its best cut-off, chosen on the same 13 periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Kaggle Favorita data, 20 Jul 2016 – 15 Aug 2017.` → `Invented prices, to show the method. Each model uses its best cut-off, chosen on the same 13 periods (in-sample), so the bars are optimistic; the final test is the out-of-sample figure. Assumed insurance data (Kaggle Favorita grocery data as a stand-in), 20 Jul 2016 – 15 Aug 2017.`

### metrics-order-level.png · spare_parts

- `Order level: how often sales should stay below the order` → `Order level: how often usage should stay below the order`
- `Fresh food` → `Parts that age`
- `Order level: how often sales should stay below the order` → `Order level: how often usage should stay below the order`
- `Long-lasting goods` → `Parts that keep`
- `Gradient boosting trained at each level (quantile forecasts). Invented prices per unit. 54 stores, all families of the group, Kaggle Favorita data.` → `Gradient boosting trained at each level (quantile forecasts). Invented prices per unit. 54 warehouses, all part groups of the group, assumed spare-parts data (Kaggle Favorita grocery data as a stand-in).`

### metrics-order-level.png · hospital

- `Order level: how often sales should stay below the order` → `Staffing level: how often visits should stay below the staffing level`
- `Fresh food` → `Urgent care`
- `Cheap leftovers: short €0.50, left over €0.50` → `Cheap idle capacity: understaffed €0.50, idle €0.50`
- `Middle: short €0.30, left over €0.70` → `Middle: understaffed €0.30, idle €0.70`
- `Costly leftovers: short €0.20, left over €0.80` → `Costly idle capacity: understaffed €0.20, idle €0.80`
- `Order level: how often sales should stay below the order` → `Staffing level: how often visits should stay below the staffing level`
- `Long-lasting goods` → `Care that can be moved`
- `Cheap leftovers: short €0.30, left over €0.02` → `Cheap idle capacity: understaffed €0.30, idle €0.02`
- `Middle: short €0.30, left over €0.05` → `Middle: understaffed €0.30, idle €0.05`
- `Costly leftovers: short €0.30, left over €0.10` → `Costly idle capacity: understaffed €0.30, idle €0.10`
- `The cheapest order level moves with the price of a leftover` → `The cheapest staffing level moves with the price of a visit of idle capacity`
- `Cost of shortages plus leftovers at each level, average of 13 cross-validation periods. Big dot = the cost level = shortage cost ÷ (shortage + leftover cost).` → `Cost of understaffing plus idle capacity at each level, average of 13 cross-validation periods. Big dot = the cost level = understaffing cost ÷ (understaffing + idle-capacity cost).`
- `Gradient boosting trained at each level (quantile forecasts). Invented prices per unit. 54 stores, all families of the group, Kaggle Favorita data.` → `Gradient boosting trained at each level (quantile forecasts). Invented prices per visit. 54 clinics, all service lines of the group, assumed hospital data (Kaggle Favorita grocery data as a stand-in).`

### metrics-order-level.png · energy

- `Order level: how often sales should stay below the order` → `Purchase level: how often consumption should stay below the purchase`
- `Fresh food` → `The fresh-food groups`
- `Cheap leftovers: short €0.50, left over €0.50` → `Cheap surpluses: shortfall €0.50, surplus €0.50`
- `Middle: short €0.30, left over €0.70` → `Middle: shortfall €0.30, surplus €0.70`
- `Costly leftovers: short €0.20, left over €0.80` → `Costly surpluses: shortfall €0.20, surplus €0.80`
- `Order level: how often sales should stay below the order` → `Purchase level: how often consumption should stay below the purchase`
- `Long-lasting goods` → `Long-lasting groups (the stand-in for storable fuels)`
- `Cheap leftovers: short €0.30, left over €0.02` → `Cheap surpluses: shortfall €0.30, surplus €0.02`
- `Middle: short €0.30, left over €0.05` → `Middle: shortfall €0.30, surplus €0.05`
- `Costly leftovers: short €0.30, left over €0.10` → `Costly surpluses: shortfall €0.30, surplus €0.10`
- `The cheapest order level moves with the price of a leftover` → `The cheapest purchase level moves with the price of a surplus`
- `Cost of shortages plus leftovers at each level, average of 13 cross-validation periods. Big dot = the cost level = shortage cost ÷ (shortage + leftover cost).` → `Cost of shortfalls plus surpluses at each level, average of 13 cross-validation periods. Big dot = the cost level = shortfall cost ÷ (shortfall + surplus cost).`
- `Gradient boosting trained at each level (quantile forecasts). Invented prices per unit. 54 stores, all families of the group, Kaggle Favorita data.` → `Gradient boosting trained at each level (quantile forecasts). Invented prices per unit. 54 supply areas, all customer groups of the group, assumed energy data (Kaggle Favorita grocery data as a stand-in).`

### metrics-order-level.png · insurance

- `Order level: how often sales should stay below the order` → `Capacity level: how often claims should stay below the plan`
- `Fresh food` → `Same-day claims`
- `Cheap leftovers: short €0.50, left over €0.50` → `Cheap idle slots: backlog €0.50, idle €0.50`
- `Middle: short €0.30, left over €0.70` → `Middle: backlog €0.30, idle €0.70`
- `Costly leftovers: short €0.20, left over €0.80` → `Costly idle slots: backlog €0.20, idle €0.80`
- `Order level: how often sales should stay below the order` → `Capacity level: how often claims should stay below the plan`
- `Long-lasting goods` → `Claims that can wait`
- `Cheap leftovers: short €0.30, left over €0.02` → `Cheap idle slots: backlog €0.30, idle €0.02`
- `Middle: short €0.30, left over €0.05` → `Middle: backlog €0.30, idle €0.05`
- `Costly leftovers: short €0.30, left over €0.10` → `Costly idle slots: backlog €0.30, idle €0.10`
- `The cheapest order level moves with the price of a leftover` → `The cheapest capacity level moves with the price of an idle slot`
- `Cost of shortages plus leftovers at each level, average of 13 cross-validation periods. Big dot = the cost level = shortage cost ÷ (shortage + leftover cost).` → `Cost of backlogs plus idle slots at each level, average of 13 cross-validation periods. Big dot = the cost level = backlog cost ÷ (backlog + idle-slot cost).`
- `Gradient boosting trained at each level (quantile forecasts). Invented prices per unit. 54 stores, all families of the group, Kaggle Favorita data.` → `Gradient boosting trained at each level (quantile forecasts). Invented prices per claim. 54 claims offices, all claim types of the group, assumed insurance data (Kaggle Favorita grocery data as a stand-in).`

### metrics-research.png · spare_parts

- `Shortage cost ÷ (shortage + leftover cost), for goods lost after one period.` → `Shortage cost ÷ (shortage + leftover cost), for parts lost after one period.`
- `Cost level against a tuned flat markup, fresh food only.` → `Cost level against a tuned flat markup, parts that age only.`
- `A rule registered before any score is seen · resampling whole stores · demand instead of sales · a stock model with carryover.` → `A rule registered before any score is seen · resampling whole warehouses · demand instead of usage · a stock model with carryover.`

### metrics-research.png · hospital

- `The order level` → `The staffing level`
- `Shortage cost ÷ (shortage + leftover cost), for goods lost after one period.` → `Understaffing cost ÷ (understaffing + idle-capacity cost), for care lost after one period.`
- `Cost level against a tuned flat markup, fresh food only.` → `Cost level against a tuned flat markup, urgent care only.`
- `A more accurate forecast does not always give better stock results.` → `A more accurate forecast does not always give better staffing results.`
- `Order cost measured with assumed prices, one period at a time.` → `Staffing cost measured with assumed prices, one period at a time.`
- `A rule registered before any score is seen · resampling whole stores · demand instead of sales · a stock model with carryover.` → `A rule registered before any score is seen · resampling whole clinics · demand instead of visits · a staffing model with carryover.`

### metrics-research.png · energy

- `The order level` → `The purchase level`
- `Shortage cost ÷ (shortage + leftover cost), for goods lost after one period.` → `Shortfall cost ÷ (shortfall + surplus cost), for fuel lost after one period.`
- `Cost level against a tuned flat markup, fresh food only.` → `Cost level against a tuned flat markup, the fresh-food groups only.`
- `A more accurate forecast does not always give better stock results.` → `A more accurate forecast does not always give better purchase results.`
- `Order cost measured with assumed prices, one period at a time.` → `Purchase cost measured with assumed prices, one period at a time.`
- `A rule registered before any score is seen · resampling whole stores · demand instead of sales · a stock model with carryover.` → `A rule registered before any score is seen · resampling whole supply areas · demand instead of consumption · a storage model with carryover.`

### metrics-research.png · insurance

- `The order level` → `The capacity level`
- `Shortage cost ÷ (shortage + leftover cost), for goods lost after one period.` → `Backlog cost ÷ (backlog + idle-slot cost), for claims lost after one period.`
- `Cost level against a tuned flat markup, fresh food only.` → `Cost level against a tuned flat markup, same-day claims only.`
- `A more accurate forecast does not always give better stock results.` → `A more accurate forecast does not always give better capacity results.`
- `Order cost measured with assumed prices, one period at a time.` → `Planning cost measured with assumed prices, one period at a time.`
- `A rule registered before any score is seen · resampling whole stores · demand instead of sales · a stock model with carryover.` → `A rule registered before any score is seen · resampling whole claims offices · claims that happened instead of claims received · a queue model with carryover.`

### metrics-sweep.png · spare_parts

- `Saving, fresh food` → `Saving, parts that age`
- `Gradient boosting, fresh families, average of 13 periods; band = 90% range. Grey: within ±2%.
The markup is re-tuned at every price ratio.` → `Gradient boosting, part groups that age, average of 13 periods; band = 90% range. Grey: within ±2%.
The markup is re-tuned at every price ratio.`

### metrics-sweep.png · hospital

- `Price of a missing unit ÷ price of a leftover unit` → `Price of a visit left understaffed ÷ price of a visit of idle capacity`
- `Saving, fresh food` → `Saving, urgent care`
- `Gradient boosting, fresh families, average of 13 periods; band = 90% range. Grey: within ±2%.
The markup is re-tuned at every price ratio.` → `Gradient boosting, urgent-care service lines, average of 13 periods; band = 90% range. Grey: within ±2%.
The markup is re-tuned at every price ratio.`
- `Cost level against ordering the middle forecast` → `Cost level against staffing the middle forecast`

### metrics-sweep.png · energy

- `Price of a missing unit ÷ price of a leftover unit` → `Price of a missing unit ÷ price of a surplus unit`
- `Saving, fresh food` → `Saving, the fresh-food groups`
- `Gradient boosting, fresh families, average of 13 periods; band = 90% range. Grey: within ±2%.
The markup is re-tuned at every price ratio.` → `Gradient boosting, fresh customer groups, average of 13 periods; band = 90% range. Grey: within ±2%.
The markup is re-tuned at every price ratio.`
- `Cost level against ordering the middle forecast` → `Cost level against buying the middle forecast`

### metrics-sweep.png · insurance

- `Price of a missing unit ÷ price of a leftover unit` → `Price of a claim in the backlog ÷ price of an idle slot`
- `Saving, fresh food` → `Saving, same-day claims`
- `Gradient boosting, fresh families, average of 13 periods; band = 90% range. Grey: within ±2%.
The markup is re-tuned at every price ratio.` → `Gradient boosting, same-day claim types, average of 13 periods; band = 90% range. Grey: within ±2%.
The markup is re-tuned at every price ratio.`
- `Cost level against ordering the middle forecast` → `Cost level against planning the middle forecast`
