"""Field readings of the article: one source (article.md) and one small file per field (domains/<field>.md).

article.md marks field-specific passages as {{domain:KEY}}retail text{{/domain}}; an empty pair is a slot
that only the field readings fill. A field file has sections that start with a line "=== NAME ===":
meta (label, ratio), words ("old => new", "old => =" keeps a phrase), fix (regular expressions run after
the words), check (retail words that must not remain), "block KEY" (the field's text for a passage) and "ex N" (exercise N of
student.md as a case of the field, written like there: ':::ex Exercise N: title', the question, ':::answer', the answer, ':::').

Pictures follow the field's words too: picwords.py writes `<picture>.<field>.png` for each picture whose words the field's word
list changes (same drawing, same numbers), and picture_check.py lists what was checked and corrected per picture and field in
domains/pictures_check.md (the words of every picture are in domains/picture_strings.json).

Print the plain text of one reading of the built page:
    uv run python metrics/domains.py text hospital > hospital.txt
"""
import html
import re
import sys
from pathlib import Path

import theme

here = Path(__file__).parent
FOLDER = here / "domains"
PAGE = here / "guide.html"

def fill(text):
    """The public addresses of a source text: {{public}} is the pages address, {{repo}} the repository, {{name}} its name."""
    return text.replace("{{public}}", theme.PUBLIC_PAGES).replace("{{repo}}", theme.PUBLIC_REPO_URL).replace("{{name}}", theme.PUBLIC_REPO)


# the passages of design decision 2; the field files must fill REQUIRED, the rest fall back to the retail text
KEYS = {"subtitle", "banner", "who", "data", "gaps", "shelf_life", "cost_intro", "cost_levels", "your_ratio",
        "glance_number", "glance_range", "glance_yesno", "limit_demand8", "not_transfer", "other_q", "other_fields",
        "limit_promo", "limit_demand12", "limit_units", "gl_leftover", "levels",
        # the manager's reading of a field: the one-minute box, a reading path, the manager boxes on decisions, the name of the rule
        "minute", "mgr_path", "mgr_alarm", "mgr_cutoff", "mgr_netgain", "mgr_cost", "mgr_rule", "mgr_decision", "mgr_limits",
        "mgr_message", "rule_title",
        # a note that reads the same in every field
        "pricing", "use_guide", "not_fit", "first_edition"}
SAME = {"pricing", "use_guide", "not_fit", "first_edition"}
REQUIRED = {"banner", "your_ratio", "not_transfer", "subtitle", "data", "cost_intro", "cost_levels",
            "glance_number", "glance_range", "glance_yesno", "other_q", "other_fields", "levels"}

# never replaced: placeholders, the prefix of line markers, link targets, bare URLs, the reference list, proper names
PROTECT = re.compile(
    r"\{\{(?:x|m|s|md|t|v|c|for|domain):[^}]*\}\}|\{\{/domain\}\}|\{\{\w+:?|\}\}"
    r"|\]\((?:[^()\s]|\([^()\s]*\))*\)"
    r"|https?://[^\s)\]]+"
    r"|\*\*References\*\*.*?(?=\n## |\Z)"
    "|Store Sales – Time Series Forecasting|Corporación Favorita|" + re.escape(theme.PUBLIC_REPO), re.S)
MARK = re.compile(r"\{\{domain:(\w+)\}\}(.*?)\{\{/domain\}\}", re.S)


# ---------- the word replacement ----------
def an_sound(word):
    """True when a word starts with a vowel sound ('an office', 'an hour'), false for 'a unit', 'a usage', 'a one'."""
    w = word.lower()
    if w.startswith(("hour", "honest", "honour", "heir")):
        return True
    if w.startswith(("uni", "use", "usa", "usu", "uti", "eu", "one", "once", "ur")):
        return False
    return w[:1] in "aeiou"


def make_lex(words, fix=()):
    """A function that swaps a field's words in one pass, longest phrase first, then runs the fix rules.
    A word in capitals only (a family name such as PRODUCE) is left alone; protected spans are never touched."""
    table = {old.lower(): new for old, new in words}
    fixes = [(re.compile(p), r) for p, r in fix]
    if not table and not fixes:
        return lambda text: text
    alt = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    # a rule is tried first where it stands (so a rule may itself start with "a "); only then "a/an" + a rule
    rx = re.compile(rf"(?<![\w-])(?:({alt})|(an?)(\s+)({alt}))(?![\w-])", re.I) if table else None

    def one(m):
        art, gap, old = m[2], m[3], m[1] or m[4]
        new = table[old.lower()]
        if new == "=" or (old.isupper() and len(old) > 1):
            return m[0]
        if old[0].isupper():
            new = new[0].upper() + new[1:]
        if art:
            a = "an" if an_sound(new) else "a"
            art = (a.capitalize() if art[0].isupper() else a) + gap
        return (art or "") + new

    def plain(text):
        if rx:
            text = rx.sub(one, text)
        for p, r in fixes:
            text = p.sub(r, text)
        return text

    def lex(text):
        out, i = [], 0
        for m in PROTECT.finditer(text):
            out += [plain(text[i:m.start()]), m[0]]
            i = m.end()
        return "".join(out + [plain(text[i:])])
    return lex


# ---------- the field file ----------
class Field:
    def __init__(self, name, meta, words, fix, check, blocks, exercises=None):
        self.name, self.meta, self.words, self.fix, self.check, self.blocks = name, meta, words, fix, check, blocks
        self.exercises = exercises or {}   # {number: the exercise as a case of the field}
        self.label, self.ratio = meta.get("label", name), meta.get("ratio", "")
        self.lex = make_lex(words, fix)


def parse(text, name="field"):
    """Read a field file. Errors name the file and the line."""
    meta, words, fix, check, blocks, exercises = {}, [], [], [], {}, {}
    section, raw = None, None
    def err(n, msg):
        raise ValueError(f"{name}.md line {n}: {msg}")
    for n, line in enumerate(text.split("\n"), 1):
        if line.startswith("=== "):
            m = re.fullmatch(r"=== (meta|words|fix|check|block (\w+)|ex (\d+)) ===\s*", line)
            if not m:
                err(n, f"unknown section {line!r}")
            section = m[1]
            if m[2]:
                if m[2] not in KEYS:
                    err(n, f"unknown block key {m[2]!r}")
                if m[2] in blocks:
                    err(n, f"block {m[2]!r} twice")
                raw = blocks[m[2]] = []
            if m[3]:
                if int(m[3]) in exercises:
                    err(n, f"exercise {m[3]} twice")
                raw = exercises[int(m[3])] = []
            continue
        if section and section.startswith(("block ", "ex ")):
            raw.append(line)
            continue
        line = line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if section == "meta":
            k, sep, v = line.partition(":")
            if not sep:
                err(n, f"expected 'key: value', got {line!r}")
            meta[k.strip()] = v.strip()
        elif section in ("words", "fix"):
            m = re.fullmatch(r"(.+?) =>(?: (.*))?", line)
            if not m:
                err(n, f"expected 'old => new', got {line!r}")
            old, new = m[1].strip() if section == "words" else m[1], (m[2] or "")
            if section == "words":
                if not new.strip():
                    err(n, f"empty replacement in {line!r}")
                words.append((old, new.strip()))
            else:
                try:
                    re.compile(old)
                except re.error as e:
                    err(n, f"bad pattern {old!r}: {e}")
                fix.append((old, new))
        elif section == "check":
            check.append(line.strip())
        else:
            err(n, f"text outside a section: {line!r}")
    blocks = {k: re.sub(r"\A(?:[ \t]*\n)+", "", "\n".join(v)).rstrip() for k, v in blocks.items()}   # no blank lines around
    exercises = {k: "\n".join(v).strip() for k, v in exercises.items()}
    for k, v in exercises.items():
        if not re.fullmatch(rf":::ex Exercise {k}\b[^\n]*\n.+?\n:::answer\n.+?\n:::", v, re.S) or v.count(":::") != 3:
            raise ValueError(f"{name}.md: exercise {k} must be ':::ex Exercise {k}…', the question, ':::answer', the answer, ':::'")
    missing = sorted(REQUIRED - set(blocks))
    if missing:
        raise ValueError(f"{name}.md: missing blocks {', '.join(missing)}")
    if not re.fullmatch(r"\d+", meta.get("ratio", "")):
        raise ValueError(f"{name}.md: meta 'ratio' must be a whole number, got {meta.get('ratio')!r}")
    return Field(name, meta, words, fix, check, blocks, exercises)


def load(path):
    path = Path(path)
    return parse(path.read_text(), path.stem)


def fields():
    """Every field file in domains/, in the order of the spec (others after, by name)."""
    order = ["spare_parts", "hospital", "energy", "insurance"]
    return sorted((p for p in FOLDER.glob("*.md") if p.stem != "pictures_check"), key=lambda p: (order.index(p.stem) if p.stem in order else len(order), p.stem))


# ---------- the source ----------
def strip(source):
    """The retail text: markers removed, empty slots (a line of their own and the blank line after it) dropped."""
    source = re.sub(r"^\{\{domain:\w+\}\}\{\{/domain\}\}\n\n", "", source, flags=re.M)
    return MARK.sub(lambda m: m[2], source)


def apply(source, field):
    """The field's markdown: each marked passage is the field's block, or the retail text with the words swapped;
    everything outside the passages gets the words. Block text is not touched (its placeholders are swapped by expand())."""
    for k in MARK.findall(source):
        if k[0] not in KEYS:
            raise ValueError(f"article.md: unknown marker key {k[0]!r}")
    out, i = [], 0
    for m in MARK.finditer(source):
        out.append(field.lex(source[i:m.start()]))
        key, text = m[1], m[2]
        if key in field.blocks:
            out.append(field.blocks[key])
        elif text:
            out.append(text if key in SAME else field.lex(text))
        i = m.end()
        if key not in field.blocks and not text and source.startswith("\n\n", i):
            i += 2                         # an empty slot the field does not fill: drop it as for retail
    out.append(field.lex(source[i:]))
    return _dictionary_order("".join(out), strip(source))


TERM = re.compile(r"^- \*\*(.+?)\*\*", re.M)


def _dictionary_order(md, retail):
    """Section 13 is alphabetical. An entry a field renamed moves to its new place; the others keep the retail order."""
    head = md.find("13. Words explained")
    if head < 0:
        return md
    lines = md[head:].split("\n")
    known = set(TERM.findall(retail[retail.find("13. Words explained"):]))
    key = lambda line: re.sub(r"[^a-z0-9]", "", TERM.match(line)[1].lower())
    rows = [n for n, l in enumerate(lines) if TERM.match(l)]
    kept = [lines[n] for n in rows if TERM.match(lines[n])[1] in known]
    for line in (lines[n] for n in rows if TERM.match(lines[n])[1] not in known):
        at = next((k for k, other in enumerate(kept) if key(other)[:1].isalpha() and key(other) > key(line)), len(kept))
        kept.insert(at, line)
    for n, line in zip(rows, kept):
        lines[n] = line
    return md[:head] + "\n".join(lines)


# ---------- the built page ----------
BLOCK_TAGS = r"p|li|h[1-6]|tr|div|blockquote|details|summary|br|table|ul|ol|main|figure|template"


def html_text(h):
    """The plain text of a piece of HTML: no tags, no scripts, no pictures; one line per block."""
    h = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->|<button class=\"secopen\".*?</button>", "", h, flags=re.S)   # the section buttons are controls, not text
    h = re.sub(r"\s+", " ", h)
    h = re.sub(rf"</?(?:{BLOCK_TAGS})\b[^>]*>", "\n", h)
    h = re.sub(r"</t[hd]>", " | ", h)
    h = html.unescape(re.sub(r"<[^>]+>", "", h))
    lines = (re.sub(r"\s+", " ", ln).strip(" |") for ln in h.split("\n"))
    return "\n".join(ln for ln in lines if ln) + "\n"


def template(page, name):
    """The HTML of one reading's <template> in the built page."""
    m = re.search(rf'<template id="v-{name}"[^>]*>(.*?)</template>', page, re.S)
    if not m:
        raise KeyError(f"no reading {name!r} in the page")
    return m[1]


def reading_text(field, page=None):
    """The plain text of one reading of the built guide.html ('retail' is the text in <main>)."""
    page = page if page is not None else PAGE.read_text()
    if field == "retail":
        return html_text(re.search(r'<main class="paper">(.*)</main>', page, re.S)[1])
    return html_text(template(page, field))


DATA_BLOCKS = ("banner", "data", "gaps", "gl_leftover")   # passages that name the real (retail) data on purpose


def stray_words(field, text):
    """Places in a reading where a retail word of the field's check list remains. Allowed: the blocks that name the real data
    (DATA_BLOCKS), phrases kept by an identity rule (old => =), the first three columns of the glance tables (kept from retail),
    the reference list, names in capitals (family names), link targets and the protected proper names."""
    import mistune
    md = mistune.create_markdown(plugins=["table"])
    def lines(key):
        return [ln for ln in html_text(md(field.blocks.get(key, ""))).split("\n") if ln.strip()]
    allowed = [re.compile(".*?".join(re.escape(p) for p in re.split(r"\{\{\w+:[^}]*\}\}", ln)))
               for k in DATA_BLOCKS for ln in lines(k)]
    glance = {" | ".join(ln.split(" | ")[:3]) + " | " for k in ("glance_number", "glance_range", "glance_yesno")
              for ln in lines(k) if ln.count(" | ") >= 3}
    kept = [old for old, new in field.words if new == "="]
    keep = re.compile(r"(?<![\w-])(?:" + "|".join(re.escape(k) for k in sorted(kept, key=len, reverse=True)) + r")(?![\w-])", re.I) if kept else None
    names = re.compile("Store Sales – Time Series Forecasting|Corporación Favorita|" + re.escape(theme.PUBLIC_REPO))
    hits, in_refs = [], False
    for ln in text.split("\n"):
        if ln == "References" or ln.startswith("🔬 11.1 "):   # the studies of section 11 and the list of sources keep their own words
            in_refs = True
        elif in_refs and re.match(r"🔬 12\.", ln):
            in_refs = False
        if in_refs or any(a.fullmatch(ln) for a in allowed):
            continue
        bare = names.sub(" ", ln)
        bare = next((bare[len(g):] for g in glance if bare.startswith(g)), bare)
        bare = keep.sub(" ", bare) if keep else bare
        for w in field.check:
            for m in re.finditer(rf"(?<![\w-]){re.escape(w)}(?![\w-])", bare, re.I):
                if not (m[0].isupper() and len(m[0]) > 1):
                    hits.append(f"{w!r}: {bare[max(0, m.start() - 70):m.end() + 70]}")
    return hits


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "text":
        sys.stdout.write(reading_text(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1] == "check":
        for p in fields():                     # parse every field file and list its stray retail words
            try:
                f = load(p)
                hits = stray_words(f, reading_text(f.name))
                print(f"{f.name}: {len(hits)} stray retail words", *hits[:20], sep="\n  ")
            except (ValueError, KeyError) as e:
                print(f"{p.stem}: {e}")
    else:
        sys.exit("usage: domains.py text <field>  |  domains.py check")
