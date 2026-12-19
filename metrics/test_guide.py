"""The guide "Find a series": its data file (outputs/guide.json) and the shared module that draws it (guide.py).
Run from the repository root: uv run --with pytest pytest metrics/test_guide.py"""
import json
import re
from pathlib import Path

import pytest

import theme

here = Path(__file__).parent
ROOT = here.parent
GUIDE = ROOT / "outputs/guide.json"
FRESH = {"BREAD/BAKERY", "DAIRY", "DELI", "EGGS", "MEATS", "POULTRY", "PRODUCE", "SEAFOOD"}
BY_NAME = {"GROCERY I", "GROCERY II", "HOME AND KITCHEN I", "HOME AND KITCHEN II", "HOME CARE", "CELEBRATION"}


@pytest.fixture(scope="module")
def g():
    if not GUIDE.exists():
        pytest.skip("needs outputs/guide.json (guide_data.py)")
    return json.loads(GUIDE.read_text())


# ---- the data ----
def test_stores_have_their_facts(g):
    assert sorted(map(int, g["stores"])) == list(range(1, 55))
    for nbr, facts in g["stores"].items():
        city, state, kind, cluster = facts
        assert city and state and kind in "ABCDE" and 1 <= int(cluster) <= 17, nbr
    assert g["stores"]["44"][:3] == ["Quito", "Pichincha", "A"]


def test_families_have_a_meaning(g):
    assert len(g["families"]) == 33 and g["families"] == sorted(g["families"])
    assert set(g["meaning"]) == set(g["families"]) and all(m.strip() for m in g["meaning"].values())
    assert {f for f, m in g["meaning"].items() if m.endswith("(read from the name)")} == BY_NAME
    assert set(g["fresh"]) == FRESH


def test_every_series_has_its_sales_and_a_rank(g):
    avg, rank = g["avg"], g["rank"]
    assert set(avg) == set(rank) == set(g["families"])
    assert all(len(avg[f]) == len(rank[f]) == 54 for f in g["families"])
    values = [v for f in g["families"] for v in avg[f]]
    ranks = sorted(r for f in g["families"] for r in rank[f])
    assert len(values) == 1782 and all(v >= 0 for v in values)
    assert ranks == list(range(1, 1783))
    best = min(g["families"], key=lambda f: min(rank[f]))
    assert max(avg[best]) == max(values)  # rank 1 is the biggest seller


def test_six_picks_that_exist(g):
    picks = g["picks"]
    assert len(picks) == 6 and len({p["key"] for p in picks}) == 6
    assert picks[0]["key"] == "all|all"
    for p in picks:
        assert p["name"] and p["why"], p
        store, family = p["key"].split("|")
        assert p["key"] == "all|all" or (store in g["stores"] and family in g["families"]), p
    s, f = picks[1]["key"].split("|")
    assert g["rank"][f][int(s) - 1] == 1  # the biggest seller
    assert picks[2]["key"].split("|")[1] in FRESH


@pytest.mark.skipif(not GUIDE.exists(), reason="needs outputs/guide.json (guide_data.py)")
def test_file_is_small():
    assert GUIDE.stat().st_size < 60_000


# ---- the shared module: one look and one behaviour on both pages ----
MODELS = {"p": "Prophet", "g": "Gradient boosting", "t": "Gradient boosting tuned", "f": "TFT"}


@pytest.fixture(scope="module", params=["series", "explorer"])
def parts(request):
    import guide
    page = request.param
    return page, guide.css(), guide.html(page, MODELS if page == "explorer" else None), guide.js(page)


def test_button_says_whether_the_pop_up_is_open(parts):
    _, _, h, _ = parts
    btn = re.search(r'<button[^>]*id="fs-open"[^>]*>', h["button"]).group(0)
    assert 'aria-expanded="false"' in btn and 'aria-controls="fs-pop"' in btn and 'aria-haspopup="dialog"' in btn
    assert "Find a series</button>" in h["button"]
    assert 'id="fs-line"' in h["line"]


def test_pop_up_holds_picks_filters_map_and_details(parts):
    page, _, h, _ = parts
    pop = h["pop"]
    assert re.search(r'<div[^>]*role="dialog"[^>]*aria-modal="true"', pop) and 'id="fs-pop"' in pop
    assert 'id="fs-picks"' in pop and 'id="fs-map"' in pop and 'id="fs-info"' in pop and 'id="fs-legend"' in pop
    assert 'aria-label="close"' in pop and "Clear filters" in pop and 'id="fs-count"' in pop
    labels = re.findall(r'<label[^>]*>\s*([^<]+?)\s*<select id="fs-f-(\w+)"', pop)
    assert [name for _, name in labels] == ["city", "type", "cluster", "group", "size"]
    assert [text for text, _ in labels] == ["City", "Store type", "Cluster", "Product group", "Sales size"]
    colour = re.search(r'<select id="fs-by"[^>]*>(.*?)</select>', pop, re.S)
    if page == "explorer":   # the explorer offers its models; the series page colours by the model on its switch
        assert re.findall(r'<option value="(\w)"', colour.group(1)) == list(MODELS) and "Colour by" in pop
    else:
        assert colour is None


def test_colours_come_from_the_theme(parts):
    _, css, _, _ = parts
    assert not re.search(r"#[0-9a-fA-F]{3,6}\b|rgba?\(|hsla?\(", css)
    names = set(re.findall(r"--([\w-]+):", theme.css_vars()))
    used = set(re.findall(r"var\(--([\w-]+)\)", css))
    assert used and used <= names, used - names
    assert "max-width: 600px" in css   # the pop-up fills a phone screen


def test_script_offers_open_close_update_and_keys(parts):
    page, _, _, js = parts
    assert "window.GUIDE = { update, open, close }" in js
    assert '"Escape"' in js and "ArrowRight" in js and "ArrowDown" in js and "tabIndex" in js
    assert 'dispatchEvent(new Event("change"))' in js and "GUIDE_ERR" in js
    assert "load(" not in js   # the series page counts its own load( calls
