"""The flow rules of the guide: in every version (one level in one field) no sentence comes twice and a dictionary word is
explained in brackets at most once. The 20 texts come from the real page in headless Chrome (flow_check.py).
Run from the repository root: uv run --with pytest --with playwright pytest metrics/test_flow.py"""
import os
import pytest

import flow_check as fc

NAMES = ["gradient boosting", "WAPE", "series"]


# ---------- the tool itself, on small hand-made texts (no browser) ----------
def test_a_repeated_sentence_is_listed_with_both_places():
    text = "A first line that says something new today.\nThe forecast is judged by its error and by its cost.\nAnother line.\nThe forecast is judged by its error and by its cost."
    assert fc.repeated(text) == [("The forecast is judged by its error and by its cost.", [2, 4])]


def test_a_short_sentence_and_an_allowed_label_are_not_repeats():
    text = "Higher is better.\nHigher is better.\nFor managers and business teams:\nFor managers and business teams:\nSlides: this part on the slide deck\nSlides: this part on the slide deck"
    assert fc.repeated(text) == []


def test_a_double_explanation_is_listed():
    text = "We use a forecast made of many small trees (gradient boosting) here.\nLater, the same tool (gradient boosting) is described again."
    assert fc.explained(text, NAMES) == {"gradient boosting": [1, 2]}


def test_one_explanation_and_a_table_label_are_fine():
    text = "We use many small trees (gradient boosting) here.\nLater gradient boosting stands alone.\nAverage (WAPE)\tx\nAverage (WAPE)\ty"
    assert fc.explained(text, NAMES) == {}


def test_the_form_word_then_phrase_counts():
    text = "WAPE (the units missed for every hundred sold) is the score.\nWAPE (the units missed for every hundred sold) again."
    assert fc.explained(text, NAMES) == {"WAPE": [1, 2]}


def test_near_repeats_are_candidates_only():
    text = "Pick the score that weighs the mistakes in the same way for you.\nPick the metric that weighs the mistakes in the same way for you."
    found = fc.near_repeats(text)
    assert len(found) == 1 and fc.check(text, NAMES)["repeated"] == []


def test_lines_that_differ_only_in_a_number_are_one_template():
    text = "The cost level was cheaper in 7 of 13 periods here.\nThe cost level was cheaper in 5 of 13 periods here."
    assert fc.near_repeats(text) == []


# ---------- the 20 versions of the page ----------
def _browser_ready():
    try:
        import playwright  # noqa: F401
    except ImportError:
        return "playwright is not installed (run with: uv run --with playwright ...)"
    if not os.path.exists("/Applications/Google Chrome.app") and not os.environ.get("CI_CHROME"):
        return "Google Chrome is not installed"
    return None


@pytest.fixture(scope="module")
def texts():
    why = _browser_ready()
    if why:
        pytest.skip(why)
    fc.write_texts()
    return {(f, l): fc.read_version(f, l) for f in fc.FIELDS for l in fc.LEVELS}


def test_all_20_versions_are_written(texts):
    assert len(texts) == 20 and all(len(t[0].split()) > 300 for t in texts.values())


def test_quick_reading_holds_the_gists_not_the_section_text(texts):
    quick, manager = texts[("retail", "quick")][0], texts[("retail", "manager")][0]
    assert len(quick.split()) < len(manager.split()) / 3


@pytest.mark.parametrize("field", fc.FIELDS)
@pytest.mark.parametrize("level", fc.LEVELS)
def test_no_repeated_sentence_and_no_double_explanation(texts, field, level):
    text, names, _ = texts[(field, level)]
    found = fc.check(text, names)
    msg = fc.report(f"{field}-{level}", found)
    assert not found["repeated"] and not found["double"], "\n" + msg
