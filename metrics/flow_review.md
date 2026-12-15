# Flow review: the 25 versions of the guide

Final run of `flow_check.py` (2026-12-14). Columns: repeated sentences and double explanations (both must be 0), near repeats (candidates a reader looked at). Each version was read once: retail by the main session, the four fields by one agent each (five versions per agent, lowest level first, higher levels as new lines only).

| Version | Repeated | Double | Near | Read | What was done |
|---|---|---|---|---|---|
| retail / quick | 0 | 0 | 0 | yes | gists: cut the repeated sizes and the 8% (told in the abstract) |
| retail / simple | 0 | 0 | 0 | yes | cut repeats in the method list, section 1 data text, cards (metric named in each result line), six-steps list; removed a stray build note from the field files |
| retail / manager | 0 | 0 | 0 | yes | nothing new at this level (folds only) |
| retail / student | 0 | 0 | 1 | yes | student boxes now point to the main text (R2, MAPE, ranges, recipe) |
| retail / all | 0 | 0 | 1 | yes | double explanations of whisker, median, recall, AUC removed; walk-forward result told once |
| hospital / quick | 0 | 0 | 0 | yes | gists: cut the repeated sizes and the 8% (told in the abstract) |
| hospital / simple | 0 | 0 | 0 | yes | cut repeats in the method list, section 1 data text, cards (metric named in each result line), six-steps list; removed a stray build note from the field files |
| hospital / manager | 0 | 0 | 0 | yes | nothing new at this level (folds only) |
| hospital / student | 0 | 0 | 1 | yes | student boxes now point to the main text (R2, MAPE, ranges, recipe) |
| hospital / all | 0 | 0 | 1 | yes | double explanations of whisker, median, recall, AUC removed; walk-forward result told once |
| spare_parts / quick | 0 | 0 | 0 | yes | gists: cut the repeated sizes and the 8% (told in the abstract) |
| spare_parts / simple | 0 | 0 | 0 | yes | cut repeats in the method list, section 1 data text, cards (metric named in each result line), six-steps list; removed a stray build note from the field files |
| spare_parts / manager | 0 | 0 | 0 | yes | nothing new at this level (folds only) |
| spare_parts / student | 0 | 0 | 1 | yes | student boxes now point to the main text (R2, MAPE, ranges, recipe) |
| spare_parts / all | 0 | 0 | 1 | yes | double explanations of whisker, median, recall, AUC removed; walk-forward result told once |
| energy / quick | 0 | 0 | 0 | yes | gists: cut the repeated sizes and the 8% (told in the abstract) |
| energy / simple | 0 | 0 | 0 | yes | cut repeats in the method list, section 1 data text, cards (metric named in each result line), six-steps list; removed a stray build note from the field files |
| energy / manager | 0 | 0 | 0 | yes | nothing new at this level (folds only) |
| energy / student | 0 | 0 | 1 | yes | student boxes now point to the main text (R2, MAPE, ranges, recipe) |
| energy / all | 0 | 0 | 1 | yes | double explanations of whisker, median, recall, AUC removed; walk-forward result told once |
| insurance / quick | 0 | 0 | 0 | yes | gists: cut the repeated sizes and the 8% (told in the abstract) |
| insurance / simple | 0 | 0 | 0 | yes | cut repeats in the method list, section 1 data text, cards (metric named in each result line), six-steps list; removed a stray build note from the field files |
| insurance / manager | 0 | 0 | 0 | yes | nothing new at this level (folds only) |
| insurance / student | 0 | 0 | 1 | yes | student boxes now point to the main text (R2, MAPE, ranges, recipe) |
| insurance / all | 0 | 0 | 1 | yes | double explanations of whisker, median, recall, AUC removed; walk-forward result told once |

Accepted, with reasons:
- Pointers to blue boxes or section 12 in the reading guide and the parts line at the Story level: they describe the whole page, and a link to a hidden part switches the level.
- Retail words in field readings that name the real data ("in the real data", the first edition, a shelf in a limit about the stand-in data): they say what the data really is.
- "Message to managers" and section 6.3 restate a few figures of section 6.2: kept as the conclusion box; not cut in this change.
- Near repeats listed by the tool are different metrics with similar wording, or labels of a layout.
