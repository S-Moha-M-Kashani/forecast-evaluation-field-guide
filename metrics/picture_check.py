"""The check of the pictures of the guide (change field-pictures-per-domain): for every picture and every field, what the field's
word list changes in it, and which words of the field's check list it still holds. Reads domains/picture_strings.json (written by build.py
and by evaluate13.py / winner.py when they draw) and writes domains/pictures_check.md.

    uv run python metrics/picture_check.py          # write the table
    uv run python metrics/picture_check.py --list   # only the leftovers
"""
import json
import re
import sys
from pathlib import Path

import domains
import picwords

here = Path(__file__).parent
STRINGS = here / "domains" / "picture_strings.json"
TABLE = here / "domains" / "pictures_check.md"
LOOKED = here / "domains" / "pictures_looked_at.txt"   # "picture field" per line, written after looking at the field version by eye
NAMES = re.compile("Store Sales – Time Series Forecasting|Corporación Favorita|Kaggle Favorita grocery data as a stand-in")   # names of the real data: allowed to stay


def load_fields():
    return [domains.load(p) for p in domains.fields()]


def leftovers(field, strings):
    """Strings that still hold a word of the field's check list (a family name in capitals or a source name is allowed)."""
    out = []
    for s in strings:
        bare = NAMES.sub(" ", s)
        for w in field.check:
            for m in re.finditer(rf"(?<![\w-]){re.escape(w)}(?![\w-])", bare, re.I):
                if not (m[0].isupper() and len(m[0]) > 1):
                    out.append((w, s))
    return out


def report(strings=None):
    strings = strings or json.loads(STRINGS.read_text())
    fs = load_fields()
    looked = set(LOOKED.read_text().split("\n")) if LOOKED.exists() else set()
    rows, details, left = [], [], []
    for name in sorted(picwords.used()):
        cells = []
        for f in fs:
            old = strings[name]
            new = picwords.changed(old, f.lex)
            diff = [(a, b) for a, b in zip(old, new) if a != b]
            lo = leftovers(f, new)
            left += [(name, f.name, w, s) for w, s in lo]
            mark = ("same as retail" if not diff else f"{len(diff)} changed") + (f", {len(lo)} left" if lo else "")
            if diff and f"{name} {f.name}" in looked:
                mark += ", looked at"
            cells.append(mark)
            if diff:
                details.append(f"### {name} · {f.name}\n\n" + "\n".join(f"- `{a}` → `{b}`" for a, b in diff))
        rows.append(f"| {name} | " + " | ".join(cells) + " |")
    head = "| picture | " + " | ".join(f.name for f in fs) + " |\n|---|" + "---|" * len(fs)
    text = ("# Pictures: what was checked and what was corrected\n\n"
            "Made by `picture_check.py` from `picture_strings.json`. Per picture and field: the words of the picture that the field's "
            "word list changes (the drawing and every number stay), and the words of the field's check list that remain (none, "
            "except names of the real data). \"looked at\": the field version was looked at by eye (clipped titles, overlaps, grammar).\n\n"
            + head + "\n" + "\n".join(rows) + "\n\n## What changed, picture by picture\n\n" + "\n\n".join(details) + "\n")
    return text, left


if __name__ == "__main__":
    text, left = report()
    if "--list" in sys.argv:
        for l in left:
            print(*l, sep=" | ")
    else:
        TABLE.write_text(text)
    print(f"{len(left)} leftover check-list words", file=sys.stderr)
