"""The "Quick reader" level of the guide: the gist of every section, with its sources, and every section one click away.
Run from the repository root: uv run --with pytest pytest publication/metrics-post"""
import re
from pathlib import Path

here = Path(__file__).parent
PAGE = (here / "guide.html").read_text()
READINGS = dict(re.findall(r'<template id="v-(\w+)"[^>]*>(.*?)</template>', PAGE, re.S))
SECTIONS = ["s1", "s2", "s3", "s4", "s5", "s6", "the-metrics-at-a-glance", "s8", "s9", "s10", "s11", "words-explained"]
MAX_QUICK_WORDS = 1300   # what the quick reader sees: title, the one-minute box, headings and gists (about five minutes)


def words(h):
    """Words as a reader sees them: a block tag separates words, an inline tag (a reference link) does not."""
    h = re.sub(r"</?(?:a|span|strong|em|b|i|code)\b[^>]*>", "", h)
    return len(re.sub(r"<[^>]+>", " ", h).split())


def gists(h):
    return re.findall(r'<p class="gist">(.*?)</p>', h, re.S)


def test_the_level_menu_has_quick_and_story_reader():
    levels = re.findall(r'<button data-level="(\w+)" data-label="([^"]+)"', PAGE)
    assert levels == [("quick", "Quick reader"), ("simple", "Story reader"), ("manager", "Manager"), ("all", "Data scientist or analyst")]
    assert 'class="ln-quick"' in PAGE and "body.lvl-quick" in PAGE


def test_every_reading_has_one_gist_per_section():
    assert set(READINGS) >= {"retail", "hospital", "spare_parts", "energy", "insurance"}
    for name, h in READINGS.items():
        for sec in SECTIONS:
            part = re.search(rf'<h2 id="{sec}">.*?</h2>(.*?)(?=<h2|<details class="fold ds sec"|$)', h, re.S)
            assert part, (name, sec)
            body = part[1]
            assert body.lstrip().startswith('<p class="gist">'), (name, sec, body[:120])
            assert len(gists(body)) == 1, (name, sec)
            assert f'<button class="secopen" data-sec="{sec}"' in body and '<div class="secb">' in body, (name, sec)


def test_the_intro_folds_behind_one_button_except_the_minute_box():
    for name, h in READINGS.items():
        intro = h[:h.index('<h2 id="s1">')]
        assert '<button class="secopen" data-sec="top"' in intro, name
        minute = intro.index("In one minute")
        assert minute < intro.index('<div class="secb">'), (name, "the one-minute box stays visible")


def test_gists_are_short_and_cite_their_sources():
    for name, h in READINGS.items():
        g = gists(h)
        assert all(words(x) <= 60 for x in g), (name, [words(x) for x in g])
        cited = [x for x in g if 'class="ref"' in x]
        assert len(cited) >= 5, (name, len(cited))
        for ref in re.findall(r'href="#(ref-\d+)"', "".join(g)):
            assert f'id="{ref}"' in h, (name, ref)
        assert "{{" not in "".join(g) and "@@" not in "".join(g), name


def test_quick_reading_is_short():
    for name, h in READINGS.items():
        intro = h[:h.index('<h2 id="s1">')]
        minute = re.search(r"<blockquote[^>]*>.*?In one minute.*?</blockquote>", intro, re.S)[0]
        visible = words(re.search(r"<h1.*?</h1>", h, re.S)[0]) + words(minute) + sum(words(x) for x in gists(h))
        visible += sum(words(x) for x in re.findall(r"<h2.*?</h2>", h, re.S))
        assert visible <= MAX_QUICK_WORDS, (name, visible)


def test_the_references_stay_visible_in_the_quick_reading():
    assert "body.lvl-quick .secb:not(.open)>:not(.refs)" in PAGE
    assert re.search(r'<div class="secb">(?:(?!<h2).)*<div class="refs">', READINGS["retail"], re.S)


def test_page_text_names_the_four_levels():
    note = re.search(r'<p class="webnote">(.*?)</p>', READINGS["retail"], re.S)[1]
    for label in ("Quick reader", "Story reader", "Manager", "Data scientist"):
        assert label in note, label


# ---------- linkedin_quick.html: the quick read as a LinkedIn article ----------
import theme  # noqa: E402

QUICK_LI = here / "linkedin_quick.html"
GUIDE_URL = theme.PUBLIC_PAGES + "field_guide.html"


def test_quick_article_is_static_and_short():
    li = QUICK_LI.read_text()
    for bad in ("<table", "<details", "<script", 'href="#', "@@", "{{"):
        assert bad not in li, bad
    assert words(li) <= 1500, words(li)
    assert li.count("<h2>") == 12 and "[[metrics-guide-cover.png]]" in li


def test_quick_article_has_every_gist_and_a_link_per_section():
    li = QUICK_LI.read_text()
    plain = lambda h: re.sub(r"<[^>]+>", "", h)
    for g in gists(READINGS["retail"]):
        assert plain(g) in plain(li), plain(g)[:60]
    for sec in SECTIONS[:-1]:
        assert f'href="{GUIDE_URL}?level=simple#{sec}"' in li, sec
    assert f'href="{theme.PUBLIC_PAGES}metrics_glossary.html"' in li


def test_quick_article_keeps_the_reference_list():
    li = QUICK_LI.read_text()
    refs = re.search(r"<ol>(.*?)</ol>", li.split("References")[-1], re.S)
    assert refs and refs[1].count("<li>") == 11


def test_the_address_can_choose_the_level():
    assert "get('level')" in theme.FOLD_JS
