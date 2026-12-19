"""The reference rules of the guide: keys in the text, numbers by first appearance, one list in every reading, journal sources only.
Run from the repository root: uv run --with pytest pytest publication/metrics-post"""
import html as _html
import re
from pathlib import Path

import pytest

import refs

here = Path(__file__).parent
PAGE = next(p for p in (here / "guide.html", here.parent / "docs/field_guide.html") if p.exists()).read_text()
READINGS = dict(re.findall(r'<template id="v-(\w+)"[^>]*>(.*?)</template>', PAGE, re.S))


def refs_list(h):
    return re.findall(r'<li id="ref-(\d+)">(.*?)</li>', re.search(r'<div class="refs">.*?</ol>', h, re.S)[0], re.S)


def marks_in_order(h):
    body = re.sub(r'<div class="refs">.*?</ol>', "", h, flags=re.S)
    seen = []
    for n in re.findall(r'href="#ref-(\d+)"', body):
        if n not in seen:
            seen.append(n)
    return seen


def test_a_new_source_moves_the_later_numbers():
    listed = {"a2000": "A.", "b2001": "B.", "c2002": "C."}
    text = "x [ref. @a2000] y [ref. @c2002]\n\n**References**\n\n1. @a2000 A.\n2. @b2001 B.\n3. @c2002 C.\n"
    with pytest.raises(AssertionError, match="b2001"):
        refs.order(text, listed=listed)
    text2 = text.replace("y [ref.", "y [ref. @b2001] [ref.")
    seq = refs.order(text2, listed=listed)
    assert seq == ["a2000", "b2001", "c2002"]
    out = refs.number(text2, seq, listed)
    assert "[ref. 1]" in out and "[ref. 2]" in out and "[ref. 3]" in out and "3. C." in out
    text3 = text2.replace("x [ref.", "x [ref. @c2002] [ref.")   # cited first: it becomes number 1
    assert refs.number(text3, refs.order(text3, listed=listed), listed).startswith("x [ref. 1]")


def test_an_unknown_key_stops():
    with pytest.raises(AssertionError, match="z1999"):
        refs.order("[ref. @z1999]", listed={})


def test_every_mark_has_an_entry_and_every_entry_a_mark():
    for name, h in READINGS.items():
        ids = {n for n, _ in refs_list(h)}
        cited = set(re.findall(r'href="#ref-(\d+)"', h))
        assert cited <= ids, (name, cited - ids)
        assert "[ref. @" not in h, name


def test_the_numbers_follow_the_order_of_first_appearance():
    h = READINGS["retail"]
    seen = marks_in_order(h)
    assert seen == [str(i) for i in range(1, len(seen) + 1)], seen
    assert {n for n, _ in refs_list(h)} == set(seen)


def test_the_list_is_the_same_in_every_reading():
    base = refs_list(READINGS["retail"])
    for name, h in READINGS.items():
        assert [(n, re.sub(r" <em>\(cited in the retail reading only\)</em>$", "", x)) for n, x in refs_list(h)] == base, name


def test_the_weak_sources_are_gone():
    lst = " ".join(t for _, t in refs_list(READINGS["retail"]))
    for bad in ("Wikipedia", "not peer reviewed", "Proceedings", "online textbook"):
        assert bad not in lst, bad
    for bad in ("wikipedia.org", "Further reading: [the newsvendor"):
        assert bad not in PAGE or bad not in READINGS["retail"], bad

def record_rows():
    rows = [ln.split(" | ") for ln in (here / "references.md").read_text().split("## Replaced")[0].split("\n") if ln.startswith("| ") and not ln.startswith("| Key") and not ln.startswith("|---")]
    return [[c.strip(" |") for c in r] for r in rows]


def test_the_record_has_every_entry_in_the_order_of_the_list_with_its_figure():
    rows = record_rows()
    lst = refs_list(READINGS["retail"])
    assert len(rows) == len(lst), (len(rows), len(lst))
    for r, (n, text) in zip(rows, lst):
        key, cite, journal, factor, year, where = r[0], r[1], r[5], r[6], r[7], r[8]
        assert re.fullmatch(r"\w+", key) and journal and year and where, r[:1]
        assert float(factor) > 1, (key, factor)
        assert journal.split(":")[0] in _html.unescape(re.sub(r"<[^>]+>", "", text)), (key, journal)
        assert all(r[i] for i in range(10)), key


def test_every_listed_source_is_a_journal_paper():
    for _, text in refs_list(READINGS["retail"]):
        assert "<a href=" in text and "<em>" in text
        for bad in ("IJCAI", "arXiv", "preprint", "textbook", "Wikipedia"):
            assert bad not in text, (bad, text[:80])


MD = (here / "article.md").read_text()


def section(a, b):
    return MD[MD.index(a):MD.index(b)]


def test_the_listed_places_carry_a_mark_and_no_claim_has_more_than_three():
    marks = lambda s: len(refs.MARK.findall(s))
    places = {"core idea": section("## 📘 1. The core idea", "## 📘 2."), "rolling test": section("### 📘 2.1", "### 📘 2.2"),
              "paired test": section("### 📘 2.2", "### 🛠 2.4"), "MAPE": section("### 📘 3.5", "### 📘 3.6"), "coverage": section("### 📘 4.1", "### 📘 4.2"),
              "pinball": section("### 📘 4.2", "## 📘 5."), "rare events": section("### 📘 5.2", "### 📘 5.3"), "cut-off": section("### 📘 5.7", "### 📘 5.8"),
              "ordering rule": section("### 📘 6.2", "### 💡 6.3"), "sales and demand": section("## ⚠️ 8.", "## 💡 9.")}
    for name, s in places.items():
        assert marks(s) >= 1, name
    for para in re.split(r"\n\s*\n", MD):
        for sentence in re.split(r"(?<=[.!?])\s", para):
            assert marks(sentence) <= 3, sentence[:100]


def test_the_sheet_has_the_fields_and_the_ways_of_judging():
    h = READINGS["retail"]
    studies = re.findall(r'<div class="evs[^"]*" data-study="(\w+)"', h)
    assert 5 <= len(studies) <= 8
    fields = re.findall(r"^field: (\w+)$", (here / "studies.md").read_text(), re.M)
    assert {"retail", "energy", "hospital", "spare_parts"} <= set(fields)
    body = (here / "studies.md").read_text()
    assert re.search(r"^Pinball loss \|", body, re.M) and re.search(r"^\* Order cost / stock result \|", body, re.M)
    assert "competition" in body.lower()


def test_the_field_readings_open_on_their_own_study():
    first = {"retail": "m5", "energy": "hong2016", "hospital": "ban2019", "spare_parts": "syntetos2015"}
    for name, key in first.items():
        assert re.search(rf'class="evs evfirst evon" data-study="{key}"', READINGS[name]), name


def test_every_reading_has_the_same_studies_and_values():
    base = re.sub(r' evfirst evon|selected=""| selected', "", re.sub(r'<div class="evsheet">.*?</select>', "", READINGS["retail"].split("11.1 The metric sheet")[1].split("<h2 id=\"s12\"")[0], flags=re.S))
    for name, h in READINGS.items():
        h = h.replace(" <em>(cited in the retail reading only)</em>", "")
        part = re.sub(r' evfirst evon|selected=""| selected', "", re.sub(r'<div class="evsheet">.*?</select>', "", h.split("11.1 The metric sheet")[1].split("<h2 id=\"s12\"")[0], flags=re.S))
        assert part == base, name


def test_the_competition_table_is_not_sorted_and_says_why():
    h = READINGS["retail"]
    assert "not sorted" in h and "cannot be set against another" in h


def test_the_parser_stops_on_a_value_without_a_place_and_on_an_unknown_metric():
    import studies
    names = {"MAE"}
    study = lambda i, row: f"=== study s{i} ===\ntitle: t\nfield: retail\ncite: c\nuse case: u\nconclusion: k\nguide: g\n{row}\n"
    tables = "=== good ===\n" + "\n".join(["a | b | c | d | e"] * 6) + "\n=== comps ===\n" + "\n".join(["a | b | c | d | e"] * 4) + "\n"
    row = "MAE | b | v | m | c | Table 1"
    ok = "".join(study(i, row) for i in range(5)) + tables
    assert len(studies.parse(ok, names)[0]) == 5
    with pytest.raises(AssertionError, match="six parts|without its place"):
        studies.parse(ok.replace(row, "MAE | b | v | m | c | ", 1), names)
    with pytest.raises(AssertionError, match="without its place"):
        studies.parse(ok.replace(row, "MAE | b | v | m |   | Table 1", 1), names)
    with pytest.raises(AssertionError, match="not a metric"):
        studies.parse(ok.replace("MAE | b", "WAPE | b", 1), names)
    assert len(studies.parse(ok.replace(row, "* Own score | b | v | m | c | Table 1", 1), names)[0]) == 5


def test_the_page_stays_light():
    assert len(PAGE) <= 10_197_066 + 300_000 + 8 * 2**20   # the references add 0.3 MB; the field pictures (test_domains.py) up to 8 MB more
