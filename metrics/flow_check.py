"""The flow check of the guide: what a reader of one version sees, read from top to bottom, says nothing twice.

A version is one reading level in one field (5 x 5 = 25). The text of a version is what the page shows in a real
browser for that choice, so the CSS and the script of the page decide what is visible, not a second copy of their rules here.

    uv run --no-project --with playwright python metrics/flow_check.py            # all 25: write the texts, list the findings
    uv run --no-project --with playwright python metrics/flow_check.py energy manager
    uv run python metrics/flow_check.py --offline                                 # check the texts written before

Writes outputs/flow/<field>-<level>.txt (the text) and <field>-<level>.words (the dictionary words, one per line).
Three lists per version:
  repeated sentences   the same sentence twice (fails)
  double explanations  a dictionary word explained in brackets at more than one place (fails)
  near repeats         two sentences that share most of their words (printed for a reader; never fails)
"""
import re
import sys
from pathlib import Path

here = Path(__file__).parent
PAGE = here / "guide.html"
OUT = here / "outputs" / "flow"
CHROME_CHANNEL = "chrome"
LEVELS = ["quick", "simple", "manager", "student", "all"]
FIELDS = ["retail", "hospital", "spare_parts", "energy", "insurance"]

MIN_WORDS = 6          # a shorter sentence is a label or a heading, not a claim
NEAR_LINE = 0.72       # share of words (Jaccard) that two sentences must have in common to be listed as near repeats
NEAR_MIN_WORDS = 9
# Fixed labels and caption openers of a repeated layout. Each is a label, none states a fact or a number.
ALLOW = {
    "for managers and business teams:", "for data scientists and analysts:", "words explained",
    "same card layout as in section 3.1.", "in plain words", "click to open", "show the technical picture",
    "chart and how to read it", "words explained: a short dictionary at the end", "open as a separate page",
    "open the dictionary: words explained", "slides: this part on the slide deck",
    "metric what it tells you formula use in retail", "how it works, the numbers, the pictures",
    "cost level against the middle forecast.", "cost level against the markup.", "average ± spread (final test)",
}


# ---------- the analysis (no browser needed) ----------
def sentences(text):
    """(line number, sentence) for every sentence of the running text; a line break always ends a sentence."""
    out = []
    for n, line in enumerate(text.split("\n"), 1):
        line = re.sub(r"\s+", " ", line).strip()
        if not line:
            continue
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z“\"(0-9])", line):
            out.append((n, s.strip()))
    return out


def norm(s):
    return re.sub(r"[^\w€%.\- ]+", "", s.lower()).strip()


def mask(k):
    """The sentence with its numbers blanked: two lines that differ only in a number are the same template."""
    return re.sub(r"[€−+-]?\d[\d,.]*%?k?", "#", k)


ALLOW_PATTERNS = [re.compile(r"metric what it tells you formula use in .*")]   # the head of the reference tables, with the name of the field


def allowed(k, s, allow):
    return k in allow or s.lower() in allow or any(p.fullmatch(k) for p in ALLOW_PATTERNS)


def repeated(text, allow=ALLOW):
    """Sentences that stand twice or more: [(sentence, [line, line, ...])]."""
    seen = {}
    for n, s in sentences(text):
        k = norm(s)
        if len(k.split()) < MIN_WORDS or allowed(k, s, allow):
            continue
        seen.setdefault(k, []).append((n, s))
    return [(v[0][1], [n for n, _ in v]) for v in seen.values() if len(v) > 1]


def near_repeats(text, allow=ALLOW):
    """Pairs of different sentences that share most of their words: [(a, b, share)]. Candidates only."""
    items, exact = [], set()
    for n, s in sentences(text):
        k = norm(s)
        w = set(mask(k).split())
        if len(k.split()) >= NEAR_MIN_WORDS and not allowed(k, s, allow) and k not in exact:
            exact.add(k)
            items.append((n, s, w, mask(k)))
    out = []
    for i, (n1, a, wa, ma) in enumerate(items):
        for n2, b, wb, mb in items[i + 1:]:
            if ma == mb or (re.search(r"\d", a) and re.search(r"\d", b)):   # a result line of a template (a card, a table row) is not prose
                continue
            share = len(wa & wb) / len(wa | wb)
            if share >= NEAR_LINE:
                out.append((a, b, round(share, 2), n1, n2))
    return out


def word_names(entry):
    """The names a dictionary entry answers to: the same rule as the script of the page (a comma or ' / ' splits; brackets are dropped)."""
    t = re.sub(r"\([^)]*\)", " ", entry)
    out = []
    for x in re.split(r",|\s/\s", t):
        x = x.replace('"', "").replace("“", "").replace("”", "").strip()
        if len(x) >= 3 or (len(x) == 2 and re.search(r"[A-Z0-9]", x)):
            out.append(x)
    return out


def explained(text, names):
    """Dictionary words that are explained in brackets at more than one place: {name: [line, ...]}.
    Both forms count: 'plain phrase (word)' and 'word (plain phrase)'."""
    lines = text.split("\n")
    found = {}
    for name in sorted(set(names), key=len, reverse=True):
        esc = re.escape(name)
        before = re.compile(rf"\((?:a |an |the )?{esc}s?\)", re.I)                                  # plain phrase (word)
        after = re.compile(rf"(?<![\w-]){esc}s? \((?:[^()0-9\n]{{12,}})\)", re.I if len(name) > 3 else 0)  # word (plain phrase of 3+ words, no number)
        hits = []
        for n, line in enumerate(lines, 1):
            if "\t" in line:      # a table row: its brackets are labels of the columns
                continue
            hits += [n] * (len(before.findall(line)) + sum(1 for m in after.finditer(line) if len(m.group(0).split("(", 1)[1].split()) >= 4))
        if len(hits) > 1:
            found[name] = hits
    return found


def check(text, names, allow=ALLOW):
    return {"repeated": repeated(text, allow), "double": explained(text, names), "near": near_repeats(text, allow)}


def report(version, f):
    lines = []
    for s, ns in f["repeated"]:
        lines.append(f"  repeated sentence (lines {', '.join(map(str, ns))}): {s[:140]}")
    for w, ns in f["double"].items():
        lines.append(f"  double explanation of '{w}' (lines {', '.join(map(str, ns))})")
    for a, b, share, n1, n2 in f["near"]:
        lines.append(f"  near repeat {share} (lines {n1}, {n2}): {a[:90]} || {b[:90]}")
    return f"{version}: {len(f['repeated'])} repeated, {len(f['double'])} double, {len(f['near'])} near\n" + "\n".join(lines)


# ---------- the texts (a browser) ----------
def write_texts(todo=None):
    """Open the page in headless Chrome for each version and write its visible text. Returns the list of versions written."""
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    todo = todo or [(f, l) for f in FIELDS for l in LEVELS]
    with sync_playwright() as p:
        b = p.chromium.launch(channel=CHROME_CHANNEL)
        pg = b.new_page(viewport={"width": 1400, "height": 900})
        for f, l in todo:
            pg.goto(f"{PAGE.as_uri()}?level={l}&field={f}")
            pg.wait_for_selector("main .tm", state="attached", timeout=20000)
            pg.wait_for_timeout(300)
            text = pg.inner_text("main")
            words = pg.evaluate("Array.from(document.querySelectorAll('main li[id^=\"w-\"] > strong:first-child')).map(s => s.textContent)")
            marked = pg.evaluate("Array.from(new Set(Array.from(document.querySelectorAll('main .tm')).map(s => s.getAttribute('data-w'))))")
            (OUT / f"{f}-{l}.txt").write_text(text)
            (OUT / f"{f}-{l}.words").write_text("\n".join(words) + "\n\n#marked\n" + "\n".join(marked))
        b.close()
    return todo


def read_version(f, l):
    text = (OUT / f"{f}-{l}.txt").read_text()
    raw = (OUT / f"{f}-{l}.words").read_text().split("\n\n#marked\n")
    entries = [x for x in raw[0].split("\n") if x]
    names = [n for e in entries for n in word_names(e)]
    marked = [x for x in raw[1].split("\n") if x] if len(raw) > 1 else []
    return text, names, marked


def counts():
    """{(field, level): (repeated, double, near)} from the texts written before."""
    out = {}
    for f in FIELDS:
        for l in LEVELS:
            text, names, _ = read_version(f, l)
            r = check(text, names)
            out[(f, l)] = (len(r["repeated"]), len(r["double"]), len(r["near"]))
    return out


def main(argv):
    offline = "--offline" in argv
    args = [a for a in argv if not a.startswith("--")]
    only = None
    if len(args) == 2:
        only = (args[0], args[1])
    elif len(args) == 1:
        only = (args[0], None) if args[0] in FIELDS else (None, args[0])
    versions = [(f, l) for f in FIELDS for l in LEVELS if not only or (only[0] in (None, f) and only[1] in (None, l))]
    if not offline:
        write_texts(versions)
    total = 0
    for f, l in versions:
        text, names, _ = read_version(f, l)
        res = check(text, names)
        print(report(f"{f}-{l}", res))
        total += len(res["repeated"]) + len(res["double"])
    print(f"\n{len(versions)} versions, {total} failing findings")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
