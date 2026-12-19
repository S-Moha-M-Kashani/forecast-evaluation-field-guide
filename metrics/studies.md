Studies for section 11 of the guide (build.py reads this file; every value needs a place in the paper).
A study block has "key: value" lines, then one line per metric: Metric | baseline | value | meaning | conclusion of the authors | where in the paper.
A metric that starts with * is the study's own (not one of the guide's). Marks use source keys, as in article.md.
Everything below was read in the paper itself; values read in a preprint or author copy say so in "where".

=== study m5 ===
title: M5 accuracy competition (Walmart)
field: retail
cite: [ref. @m5]
use case: Daily unit sales of 42,840 Walmart series, covering products, stores and groups of both, forecast 28 days ahead; the competition was judged on one weighted scaled score.
conclusion: The winner was 22.4% better than the best statistical benchmark (the paper's figure, Table 3; the rounded scores 0.520 and 0.671 give 22.5%); the authors call M5 the first M competition where all top methods were machine learning and clearly better than all statistical benchmarks.
note: The score is made for the competition. None of the guide's own scores was reported in the paper.
guide: Same kind of data as this guide (daily grocery-type sales) but a different test: one 28-day period, and a score that weighs series by their dollar sales.
* WRMSSE (weighted scaled error) | Best statistical benchmark, exponential smoothing built bottom-up: 0.671 | Winner (an average of LightGBM models): 0.520 | Each series' error is divided by the error of a naive "same as yesterday" forecast on the training days, then averaged with weights by dollar sales over 12 levels of detail. Lower is better. | the first M competition where all top-performing methods were machine learning methods and clearly better than all statistical benchmarks and their combinations | Table 3, PDF p.17 (author copy); 22.4% on p.16; conclusion p.33

=== study lim2021 ===
title: Temporal Fusion Transformer on the Favorita data
field: retail
cite: [ref. @lim2021]
use case: A neural network that forecasts the log of daily product sales 30 days ahead from 90 days of history, on the Favorita grocery data (the same Kaggle data as this guide), against other neural networks.
conclusion: The Temporal Fusion Transformer outperformed all benchmarks, the authors say; on Favorita its 50% loss was 7% lower than the next best model.
note: The paper has no naive or seasonal-naive baseline on Favorita; its baselines are neural networks.
guide: The data is the same as in this guide. The test design is not: the paper's split, horizon (30 days) and target (log of sales) differ, so its numbers cannot be compared with the guide's.
Pinball loss | Best rival (MQRNN): 50% level 0.379, 90% level 0.152 | Temporal Fusion Transformer: 50% level 0.354, 90% level 0.147 | Quantile loss at the 50% and 90% levels, divided by the sum of the actual values, on log sales. Lower is better. | the authors state that it beats all benchmarks (the Table 2 caption gives its gain over the next best method as between 3% and 26% across data sets) | Table 2 (c) and (d), p.15; conclusion p.16, section 6.5 (arXiv v3)

=== study hong2016 ===
title: GEFCom2014 probabilistic energy forecasting
field: energy
cite: [ref. @hong2016]
use case: A competition with 581 participants from 61 countries and four tracks (electric load, price, wind power, solar power), asking for hourly forecasts of the quantiles 1% to 99%.
conclusion: The pinball loss was chosen to judge the quantiles, and the authors expect it to become better known, but say that industry practitioners still find it hard to adopt.
note: Benchmarks were "generated using naive models"; the paper gives no numbers for them, only the winners' gain over them.
guide: Pinball loss is the range score of section 4. The competition reports gains over a benchmark, not the pinball values themselves.
Pinball loss | A naive benchmark per track (its values are not given) | Winners' gain over the benchmark: load 50.8%, price 71.7%, wind 56.6%, solar 68.1% | For each quantile the loss is (1 - q) times the miss if too high, q times the miss if too low, averaged over all 99 quantiles, periods and zones. Rating: the percentage by which a team beats the benchmark; later weeks count more. Lower loss is better. | GEFCom2014 "brought the pinball loss function to the attention of the wider energy forecasting community", but it has "still been difficult for industry practitioners to adopt" | Section 3.2 p.900; Table 3 p.901; section 7 pp.911-912 (CORE copy with the journal's page numbers)

=== study ban2019 ===
title: Staffing nurses in a hospital emergency room
field: hospital
cite: [ref. @ban2019]
use case: Patient counts every two hours in the emergency room of a UK teaching hospital (July 2008 to June 2009); the decision is how many nurses to staff, up to six hours ahead (three two-hour steps). Too few means expensive agency nurses (2.5 times the pay); too many means idle regular nurses.
conclusion: Learning the staffing level directly from the cost (a kernel method) cut the cost by 24% against the best practice, the average by day of the week.
note: The paper reports no forecast-error score, only the cost of the decision.
guide: This is the cost-level idea of section 6 on real data: the order (here, the staffing level) is chosen for the two prices, not for the middle forecast.
* Order cost / stock result | Best practice, the sample average by day of the week (SAA-day): 1.523 (plus or minus 0.109) | Kernel method with extra features (Ker-OS): 1.156 (plus or minus 0.140), a 24.1% saving | Out-of-sample newsvendor cost in normalised units, mean with a 95% interval, on 672 unseen observations. Lower is better. | "a cost improvement of 24% ... relative to the best practice benchmark ('SAA-day') with statistical significance at the 5% level"; regress-then-optimise (SEO-0) saved 16.0% | Table 3, p.28; p.27 (accepted manuscript)

=== study asheim2019 ===
title: Forecasting arrivals at a hospital emergency department
field: hospital
cite: [ref. @asheim2019]
use case: Patient arrivals per hour at the emergency department of a Norwegian university hospital (191,939 arrivals, 2010 to 2018); the forecast looks 1, 2 and 3 hours ahead and is tested on the last full year, which was not used for training.
conclusion: Adding the time at which an ambulance first announced a patient made the forecast clearly better, mostly on the one-hour horizon; the authors also warn that the percentage error is still over 50% and is sensitive to periods of small inflow.
note: The baseline is a Poisson regression on month, day and hour of arrival, built as the authors say is common in the literature.
guide: This is the guide's section 3.5 on real data: a percentage error that is large when the counts are small. The authors themselves suggest judging the error against the size of the inflow, not by one number.
MAPE | Baseline Poisson regression without the notifications: 57% (1 hour), 43% (2 hours), 36% (3 hours) | Full model with the notifications: 52%, 38%, 31% | The average of the miss divided by the actual number of arrivals, over the hours of the test year. Lower is better. | "a substantial improvement in forecasting accuracy, especially on a one-hour horizon"; yet "the MAPE is still over 50%" and "sensitive to periods of small inflow" | Results (the paragraph after Fig. 2) and Discussion (last paragraphs); article 42 in BMC Emergency Medicine, full text in PubMed Central

=== study syntetos2015 ===
title: Forecasting intermittent demand of electronics spare parts
field: spare_parts
cite: [ref. @syntetos2015]
use case: Two data sets of low, irregular demand: 4,076 costume-jewellery items (52 weeks) and 3,055 electronics spare parts (48 months); the question is which method gives the best customer service for a given stock investment.
conclusion: The simplest method, simple exponential smoothing, performed well; on the electronics parts it gave fewer backorders than the more complex bootstrapping method at every level of stock investment.
note: Forecast-accuracy scores were deliberately not used; the paper judges the methods by service level, stock investment and backorders.
guide: A cost and stock result without an error score: the method is judged by what it does to stock and service, as in section 6.
* Order cost / stock result | Bootstrapping method (WSS) on the electronics parts, at 35 million euros of stock: backorders of 2.2 million euros | Simple exponential smoothing (SES): backorders of 1.4 million euros | Backorders are the value of demand that could not be served. Fewer backorders at the same stock investment is better. | "the simplest method of all, SES, performs well. In the messy electronics data, SES produces fewer backorders than WSS at all levels of inventory investment." | Backorders: p.1749; conclusion p.1751 (publisher layout)
* Cycle service level | Target 99% | SES reached 95% on the electronics parts | The share of replenishment cycles without a stock-out. | The achieved level differs from the target: well below 95% and 99% in the electronics data | p.1749 and p.1751

=== good ===
Use case and data | Score (level, horizon) | Reported numbers | What the authors say it is for | Source
Daily grocery sales, Walmart (42,840 series) | WRMSSE, 28 days, 12 levels | Winner 0.520; best statistical benchmark 0.671 | To pick the best forecasting method in a competition | [ref. @m5]
Daily grocery sales, Favorita | Quantile loss at 50% and 90%, 30 days, log sales | 0.354 and 0.147; best neural rival 0.379 and 0.152 | To compare forecasting models for planning | [ref. @lim2021]
Electric load, price, wind and solar power | Pinball loss, hourly quantiles | Winners beat the benchmark by 50.8% (load), 71.7% (price), 56.6% (wind), 68.1% (solar) | To judge probabilistic forecasts in a competition | [ref. @hong2016]
Hospital emergency department arrivals, hourly (191,939 arrivals) | MAPE, 1, 2 and 3 hours ahead | Baseline 57%, 43%, 36%; model with notifications 52%, 38%, 31% | To plan the staff and beds of the next hours | [ref. @asheim2019]
Hospital emergency room staffing | Newsvendor cost, up to six hours ahead (three two-hour steps) | 1.156 against 1.523 for the best practice (24.1% saving) | To staff for the two costs of a short or a long shift | [ref. @ban2019]
Spare parts, electronics (3,055 items) | Backorders at a stock investment; service level | At 35 million euros: 1.4 against 2.2 million euros; 95% service reached at a 99% target | To get customer service for the stock held | [ref. @syntetos2015]
This study: grocery sales, 13 periods | WAPE of tuned gradient boosting, 28 days | {{m:GT|WAPE|pct1}} on average over the 13 periods; {{t:GT|WAPE|pct1}} in the final test | The guide's own result; the prices behind its euro figures are invented | sections 2 and 3

=== comps ===
Competition and size | Task | Judged on | How it was won | Winner against the benchmark | Source
M4: 100,000 series from yearly to hourly | Point forecasts and prediction intervals | OWA, an overall weighted average of the errors (this review does not spell out its parts) | The two best entries used neural networks and machine learning that learn across series; five of the top six combined several forecasts | A simple combination of exponential smoothing methods cut the OWA error by 17.9% against naive; the top six methods cut it by over 5% more (as reported in a review, not in the M4 paper) | [ref. @petropoulos2022]
M5 accuracy: 42,840 daily Walmart series | Point forecast, 28 days | WRMSSE: error scaled by a naive forecast, weighted by dollar sales | An average of 220 LightGBM models, one set per store, store and category, store and department | 0.520 against 0.671 for the best statistical benchmark (22.4% better, the paper's figure from unrounded scores; the rounded scores give 22.5%) | [ref. @m5]
GEFCom2014: 581 participants, four energy tracks | Hourly quantiles 1% to 99% | Pinball loss, shown as the percentage gain over a naive benchmark | Different winners per track: Tololo (load, price), kPower (wind), Gang-gang (solar) | Gain of 50.8% (load), 71.7% (price), 56.6% (wind), 68.1% (solar) | [ref. @hong2016]
