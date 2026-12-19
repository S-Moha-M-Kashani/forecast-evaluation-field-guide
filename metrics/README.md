# The year-long study: run order

Run these from the folder of the scripts, after both notebooks have run. The first steps are slow; results are cached per period in `outputs/backtest13/`, a folder the run creates (it does not exist before the first run). Test: `uv run --with pytest pytest` run in the folder of the tests (the `test_*.py` files next to this file).

```bash
uv run python backtest13.py     # five forecasters on 13 rolling periods plus the final test (slow, cached per period)
uv run python tune.py sample    # then: gbm, prophet, choose, tuned, recheck (tuning on the 13 periods)
(cd ../../docs/case_study/extras/tft && uv run python backtest13_tft.py)   # the TFT on the 13 periods, own environment (hours on a CPU, cached per period); assemble13.py needs its files
uv run python assemble13.py     # writes outputs/backtest13.csv.gz (created by the run)
uv run python evaluate13.py     # first evaluation of the yearly scores (evaluation13.md)
uv run python history2015.py    # the 13 periods again with the history starting on 1 June 2015 (about 1 hour, cached)
uv run python winner.py         # the winner rule and its stress tests (winner.md)
uv run python metrics.py        # error metrics per period
uv run python classify.py       # the surge classifier, prices every cut-off
uv run python quantiles13.py    # gradient boosting at each order level (about 45 minutes, cached)
uv run python costs.py
uv run python costcurve.py
uv run python significance.py   # three chances per comparison
uv run python build.py          # images, guide and dictionary (macOS with Google Chrome); also rewrites the two marked blocks of the main README
uv run python course.py         # the course page
uv run python slides.py         # the slide deck
uv run python explorer13.py     # the four-model test exploration
```

`backtest.py` keeps the earlier three-period study. The guide page (`guide.html` here, `field_guide.html` in the public site) also holds four field readings of the same text and numbers, built by `domains.py` from `domains/<field>.md`.

The `.md` files with `{{...}}` tokens (`article.md`, `student.md`, `studies.md`, `domains/*.md`) are build templates: `build.py` reads them and fills the tokens with numbers from the result files. They are not meant to be read as they stand.
