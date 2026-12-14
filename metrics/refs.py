"""Sources by key: the text cites [ref. @key]; the build numbers the keys by first appearance and sorts the list.

In article.md the list under "**References**" has one line per source, "N. @key citation" (N is ignored).
Student blocks and field files cite with the same keys. Numbers are only set here, never by hand.
"""
import re

MARK = re.compile(r"\[ref\. @(\w+)\]")
LIST = re.compile(r"(\*\*References\*\*\n\n)((?:\d+\. @\w+ .*\n?)+)")
ENTRY = re.compile(r"^\d+\. @(\w+) (.*)$", re.M)


def entries(text):
    """{key: citation} of the reference list in article.md (in the order written)."""
    m = LIST.search(text)
    assert m, "no reference list with keys in the text"
    found = ENTRY.findall(m[2])
    assert len({k for k, _ in found}) == len(found), "a key is used twice in the list"
    return dict(found)


def order(*texts, listed):
    """The keys in order of first appearance in the given texts (in reading order); stops on an unknown or an unused key."""
    seen = []
    for t in texts:
        for k in MARK.findall(LIST.sub("", t)):
            if k not in seen:
                seen.append(k)
    unknown, unused = [k for k in seen if k not in listed], [k for k in listed if k not in seen]
    assert not unknown, f"cited but not in the list: {unknown}"
    assert not unused, f"in the list but never cited: {unused}"
    return seen


def number(text, seq, listed):
    """Write [ref. n] for every [ref. @key], and the list sorted by number."""
    num = {k: i for i, k in enumerate(seq, 1)}
    def one(m):
        assert m[1] in num, f"unknown source key {m[1]}"
        return f"[ref. {num[m[1]]}]"
    text = LIST.sub(lambda m: m[1] + "".join(f"{num[k]}. {listed[k]}\n" for k in seq), text) if LIST.search(text) else text
    return MARK.sub(one, text)
