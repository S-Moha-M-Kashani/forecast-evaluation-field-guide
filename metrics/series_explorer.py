"""Series explorer: pick a store and a family (or a total) and a model, and see that model taken apart on the one
test window (19 Jul - 15 Aug 2017): history and fit, the test with its 80% range, the next 4 weeks, the errors, the pieces.

Reads the saved series file of each model and writes series_explorer.html (small, no data inside) and one data file
per model in series_data/, which the page loads only when that model is picked. Nothing is computed here: each data
file is its saved file, unchanged. A model whose saved file is missing is skipped; Prophet must be there.
The two old private pages become tiny pages that forward to it.
The build fails if the page is 0.5 MB or larger, or if a data file is 20 MB or larger.
Run from the project root:  uv run python metrics/series_explorer.py
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import guide  # noqa: E402
import theme  # noqa: E402

MAX_PAGE_MB = 0.5
MAX_DATA_MB = 20
TFT = ROOT / "docs/case_study/extras/tft/outputs"
# key in the address (?model=) -> (name on the switch and in theme.MODEL_COLOURS, saved series file)
MODELS = {
    "prophet": ("Prophet", ROOT / "outputs/series.json"),
    "gradient-boosting": ("Gradient boosting", ROOT / "outputs/series_gbm.json"),
    "tft": ("TFT", TFT / "series_tft.json"),
}
# the old private pages: each becomes a tiny page that forwards to the merged page with its model
FORWARD = {
    ROOT / "docs/case_study/series_explorer.html": "prophet",
    ROOT / "docs/case_study/extras/gradient_boosting/series_explorer_gradient_boosting.html": "gradient-boosting",
}
HEAD = 'window.SERIES_DATA=window.SERIES_DATA||{{}};window.SERIES_DATA["{key}"]='


def payload(key, src):
    """The saved file as one line of JSON, without the weekly long view (full_weeks, and "full" per series) the page no longer shows.
    The TFT gets its overall attention from tft.json, as its old page had it."""
    data = json.loads(src.read_text())
    data.pop("full_weeks", None)
    for s in data["series"].values():
        s.pop("full", None)
    if key == "tft":
        data["overall_attention"] = json.loads((src.parent / "tft.json").read_text())["attention"]
    return json.dumps(data, separators=(",", ":"))


def read_data(path):
    """A written data file, read back as the saved data."""
    text = Path(path).read_text().strip()
    return json.loads(text[text.index("]=") + 2:].removesuffix(";"))


SERIES_LEVEL = "Series level (what ordering sees)"


def results_table(texts):
    """The table of the box "About the models": the saved scores of all series together, one row per model that was built.
    texts = {key: (label, the saved file as text)}. Nothing is computed beyond shares of the saved sums."""
    pct = lambda v, sign="": "–" if v is None else f"{100 * v:{sign}.1f}%"
    rows, hand = "", None
    for key, (label, text) in texts.items():
        s = json.loads(text)["series"]["all|all"]
        lv, b = s["levels"][SERIES_LEVEL], s["business"]
        before = lv.get("cv") or lv.get("validation")
        rows += (f"<tr><td>{label}</td><td class='n'>{pct(lv['fit'][0])}</td><td class='n'>{pct(before[0])} ({'cross-validation' if 'cv' in lv else 'validation'})</td>"
                 f"<td class='n'>{pct(lv['test'][0])}</td><td class='n'>{pct(lv['test'][1], '+')}</td>"
                 f"<td class='n'>{pct(b['over'][1] / b['sold'])}</td><td class='n'>{pct(b['short'][1] / b['sold'])}</td></tr>")
        hand = hand or b
    over, short = hand["over"][0] / hand["sold"], hand["short"][0] / hand["sold"]
    rows += (f"<tr><td>Weekday average (reference)</td><td class='n'>–</td><td class='n'>–</td><td class='n'>{pct(over + short)}</td>"
             f"<td class='n'>{pct(over - short, '+')}</td><td class='n'>{pct(over)}</td><td class='n'>{pct(short)}</td></tr>")
    return ("<div class='scroll'><table><tr><th>Model</th><th class='n'>Fit (days it was trained on)</th><th class='n'>Check before the test</th>"
            "<th class='n'>Final test (WAPE)</th><th class='n'>Bias in the test</th><th class='n'>Left over</th><th class='n'>Short</th></tr>" + rows + "</table></div>")


def build(out=HERE, models=MODELS):
    """Write the data files and the page into `out`. Returns {file name: size in MB}."""
    sizes, built, texts = {}, {}, {}
    (out / "series_data").mkdir(parents=True, exist_ok=True)
    for key, (label, src) in models.items():
        if not src.exists():
            assert key != "prophet", f"{src} is missing: Prophet is the model shown first, so the page cannot be built"
            print(f"skipped {label}: {src} is missing, so the switch does not offer this model")
            (out / "series_data" / f"{key}.js").unlink(missing_ok=True)  # no stale file of a model that is not offered
            continue
        f = out / "series_data" / f"{key}.js"
        texts[key] = (label, payload(key, src))
        f.write_text(HEAD.format(key=key) + texts[key][1] + ";\n")
        sizes[f"series_data/{f.name}"] = f.stat().st_size / 1e6
        built[key] = (label, f.stat().st_size / 1e6)
    # the switch: one button per model that was built, with its colour from the theme and the size of its data file
    switch = "".join(f'<button data-model="{key}" data-mb="{mb:.1f}" role="radio"><span class="dot" style="background:var(--m-{key})"></span>{label}</button>'
                     for key, (label, mb) in built.items())
    page = out / "series_explorer.html"
    page.write_text(guide.fill((HERE / "series_explorer_template.html").read_text(), "series")
                    .replace("/*__CSS_VARS__*/", theme.css_vars()).replace("/*__NAV_CSS__*/", theme.NAV_CSS)
                    .replace("/*__FOLD_CSS__*/", theme.FOLD_CSS).replace("<!--__RESULTS__-->", results_table(texts))
                    .replace("<!--__NAV__-->", theme.nav_html("series")).replace("<!--__SWITCH__-->", switch))
    sizes[page.name] = page.stat().st_size / 1e6
    for name, mb in sizes.items():
        limit = MAX_PAGE_MB if name == page.name else MAX_DATA_MB
        assert mb < limit, f"{name} is {mb:.2f} MB, limit {limit} MB"
    return sizes


def main():
    for name, mb in build().items():
        print(f"{name}: {mb:.2f} MB")
    for path, key in FORWARD.items():
        if not path.parent.is_dir():  # another folder layout (the public repository): no old private pages
            continue
        target = os.path.relpath(HERE / "series_explorer.html", path.parent)
        path.write_text(theme.forward_page(f"{target}?model={key}"))
        print(f"{path.relative_to(ROOT)}: forwards to {target}?model={key}")


if __name__ == "__main__":
    main()
