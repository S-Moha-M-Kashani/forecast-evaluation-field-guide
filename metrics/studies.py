"""Reads studies.md: the studies of the metric sheet, the table of good values and the table of competitions (section 11 of the guide)."""
import re


def parse(text, names):
    """{key: study dict}, the good-values rows and the competition rows. A value without its place in the paper, or an unknown metric, stops the build."""
    parts = re.split(r"^=== (study \w+|good|comps) ===\n", text, flags=re.M)
    studies, tables = {}, {}
    for name, body in zip(parts[1::2], parts[2::2]):
        if name in ("good", "comps"):
            rows = [[c.strip() for c in ln.split(" | ")] for ln in body.strip().split("\n")]
            assert len({len(r) for r in rows}) == 1 and len(rows[0]) >= 5, name
            tables[name] = rows
            continue
        s = {"rows": []}
        for ln in body.strip().split("\n"):
            m = re.match(r"(title|field|cite|use case|conclusion|note|guide): (.*)$", ln)
            if m:
                s[m[1]] = m[2]
                continue
            cells = [c.strip() for c in ln.split(" | ")]
            assert len(cells) == 6, f"{name}: a metric line needs six parts: {ln[:60]}"
            own = cells[0].startswith("* ")
            metric = cells[0][2:] if own else cells[0]
            assert own or metric in names, f"{name}: {metric} is not a metric of the guide (start the line with * for the study's own)"
            assert all(cells), f"{name}: {metric} has a value without its place in the paper, or an empty part"
            s["rows"].append((own, metric, *cells[1:]))
        assert all(k in s for k in ("title", "field", "cite", "use case", "conclusion", "guide")), name
        studies[name.split()[1]] = s
    assert set(tables) == {"good", "comps"} and 5 <= len(studies) <= 8 and len(tables["good"]) >= 6 and len(tables["comps"]) >= 4, (len(studies), {k: len(v) for k, v in tables.items()})
    return studies, tables
