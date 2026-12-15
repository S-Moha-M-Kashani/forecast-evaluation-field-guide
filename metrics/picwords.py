"""Pictures in the words of a field (design decision 3 of the change field-pictures-per-domain).

Every picture of the guide is drawn once with its retail words. Right after that, the same drawing is written again for each
field whose word list (domains/<field>.md) changes a word of it: `<picture>.<field>.png`, same drawing, same numbers,
the field's words. A picture without such a word has no field file (the field reading shows the retail picture).
The words of every picture are saved in domains/picture_strings.json; picture_check.py reads them.

    save(fig, path, **kw)             a matplotlib figure (replaces fig.savefig)
    html_versions(name, body)         the HTML of a screenshot picture, once per field that changes a word
"""
import json
import re
from pathlib import Path

import domains

here = Path(__file__).parent
RECORD = here / "domains" / "picture_strings.json"
_LEX = None


def lexes():
    """{field: word function}, in the order of the spec. A field file that does not load is skipped (build.py reports it)."""
    global _LEX
    if _LEX is None:
        _LEX = {}
        for p in domains.fields():
            try:
                f = domains.load(p)
                _LEX[f.name] = f.lex
            except ValueError:
                pass
    return _LEX


def used():
    """The pictures a reading of the guide shows: the images and comparison cards of article.md (not the cover, which names the five fields)."""
    src = (here / "article.md").read_text()
    names = set(re.findall(r"^!\[.*?\]\(([\w.-]+\.png)\)\s*$", src, re.M))
    names |= {"cmp-" + "-".join(k.split(",")) + ".png" for k in re.findall(r"^\{\{c:([\w,]+)\}\}$", src, re.M)}
    names.discard("metrics-guide-cover.png")
    return names


def version_name(name, field):
    return f"{Path(name).stem}.{field}.png"


def shrink(path, colors=64):
    """A field version is stored in 64 colours (no dithering): charts of flat colours and text lose nothing a reader sees, and the page stays small."""
    from PIL import Image
    Image.open(path).convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


def words_in(strings):
    return [s for s in strings if re.search(r"[A-Za-z]", s)]


def changed(strings, lex):
    """The strings in the field's words; no digit may change."""
    new = [lex(s) for s in strings]
    for a, b in zip(strings, new):
        assert re.findall(r"\d", a) == re.findall(r"\d", b), f"the field words changed a number: {a!r} -> {b!r}"
    return new


def record(name, strings):
    data = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    if data.get(name) != strings:
        data[name] = strings
        RECORD.write_text(json.dumps(dict(sorted(data.items())), indent=1, ensure_ascii=False) + "\n")


def _fit(fig, texts):
    """A longer word must not run out of the picture: a text that ends beyond the right edge gets a smaller font, just enough to fit."""
    renderer = fig.canvas.get_renderer()
    for t in texts:
        box = t.get_window_extent(renderer)
        room = 0.97 * fig.bbox.width - box.x0   # a little margin: the picture is saved at another resolution than it is measured at
        if t.get_text() and box.width > room > 0 and t.get_visible():
            t.set_fontsize(t.get_fontsize() * room / box.width)


def save(fig, path, **kw):
    """fig.savefig for the retail picture, then once more for each field that changes a word (the texts are put back afterwards)."""
    from matplotlib.text import Text
    from matplotlib.ticker import FixedFormatter, FixedLocator
    path = Path(path)
    fig.savefig(path, **kw)
    if path.name not in used():
        return
    texts = [t for t in fig.findobj(Text) if re.search(r"[A-Za-z]", t.get_text())]
    old = [t.get_text() for t in texts]
    record(path.name, old)
    axes = [a for ax in fig.axes for a in (ax.xaxis, ax.yaxis)]
    for field, lex in lexes().items():
        out = path.with_name(version_name(path.name, field))
        new = changed(old, lex)
        if new == old:
            out.unlink(missing_ok=True)   # no field version: the reading shows the retail picture
            continue
        sizes = [t.get_fontsize() for t in texts]
        for t, s in zip(texts, new):
            t.set_text(s)
        saved = []
        for a in axes:   # tick labels are rebuilt from their formatter at every draw, so they get a fixed one
            ticks = a.get_major_ticks()
            if any(re.search(r"[A-Za-z]", t.label1.get_text()) for t in ticks):
                saved.append((a, a.get_major_locator(), a.get_major_formatter()))
                a.set_major_locator(FixedLocator([t.get_loc() for t in ticks]))
                a.set_major_formatter(FixedFormatter([t.label1.get_text() for t in ticks]))
        _fit(fig, [t for t, a, b in zip(texts, old, new) if a != b])
        fig.savefig(out, **kw)
        shrink(out)
        for a, loc, fmt in saved:
            a.set_major_locator(loc)
            a.set_major_formatter(fmt)
        for t, s, z in zip(texts, old, sizes):
            t.set_text(s)
            t.set_fontsize(z)


def text_nodes(body):
    """The visible words of a piece of HTML: the text between tags (not the tags, attributes, styles or scripts)."""
    return [m[1] for m in re.finditer(r">([^<>]*[A-Za-z][^<>]*)<", body)]


def html_versions(name, body):
    """[(field, body in the field's words)] for each field that changes a word of the picture; records the words."""
    if name not in used():
        return []
    nodes = text_nodes(body)
    record(name, [n.strip() for n in nodes])
    out = []
    for field, lex in lexes().items():
        new = changed(nodes, lex)
        if new == nodes:
            (here / version_name(name, field)).unlink(missing_ok=True)
            continue
        it = iter(new)
        out.append((field, re.sub(r">([^<>]*[A-Za-z][^<>]*)<", lambda m: ">" + next(it) + "<", body)))
    return out
