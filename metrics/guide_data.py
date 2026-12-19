"""Data for the guide "Find a series" on the two model pages: what each store and family is, how much each series sells, and six picks.

Reads data/stores.csv, data/train.csv (the last 364 days) and the cached backtest (through explorer13.load(), so the same young-store rule)
and writes outputs/guide.json:
  stores   {store: [city, state, type, cluster]}
  families the 33 families, sorted;  meaning {family: one plain line};  fresh  the 8 fresh-food families
  avg      {family: [units a day, stores 1..54]}  over the last 364 days
  rank     {family: [rank, stores 1..54]}  1 = biggest seller of the 1,782; ties go to the lower store, then the earlier family
  picks    [{key, name, why}]  six series worth a look, chosen by fixed rules
Nothing is fitted. The build fails if a store, a family or a series is missing.
Run from the project root:  uv run python metrics/guide_data.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
OUT = ROOT / "outputs/guide.json"
DAYS = 364
FRESH = ["BREAD/BAKERY", "DAIRY", "DELI", "EGGS", "MEATS", "POULTRY", "PRODUCE", "SEAFOOD"]
BY_NAME = " (read from the name)"  # the data has no official definitions of these families
MEANING = {
    "AUTOMOTIVE": "Car care: oil, cleaners, small car parts",
    "BABY CARE": "Nappies, baby wipes, baby food and care",
    "BEAUTY": "Make-up, hair and skin products",
    "BEVERAGES": "Soft drinks, juice, water, coffee and tea",
    "BOOKS": "Books, a tiny line with mostly zero sales",
    "BREAD/BAKERY": "Fresh bread and cakes, short shelf life",
    "CELEBRATION": "Party goods: decorations, cards, seasonal items" + BY_NAME,
    "CLEANING": "Detergents, soap and cleaning products",
    "DAIRY": "Milk, yoghurt, cheese and butter, kept cold",
    "DELI": "Sliced meats and cheese from the counter",
    "EGGS": "Fresh eggs",
    "FROZEN FOODS": "Frozen meals, ice cream, frozen vegetables",
    "GROCERY I": "Main dry food shelf: rice, pasta, oil, tins" + BY_NAME,
    "GROCERY II": "A smaller, second dry food group" + BY_NAME,
    "HARDWARE": "Tools, light bulbs, batteries",
    "HOME AND KITCHEN I": "Kitchenware: pots, plates, storage" + BY_NAME,
    "HOME AND KITCHEN II": "More household goods: textiles and decor" + BY_NAME,
    "HOME APPLIANCES": "Small electric appliances for the home",
    "HOME CARE": "Paper towels, toilet paper, home care goods" + BY_NAME,
    "LADIESWEAR": "Women’s clothing",
    "LAWN AND GARDEN": "Plants, garden tools and supplies",
    "LINGERIE": "Underwear and sleepwear",
    "LIQUOR,WINE,BEER": "Alcoholic drinks",
    "MAGAZINES": "Magazines and newspapers",
    "MEATS": "Fresh beef and pork, short shelf life",
    "PERSONAL CARE": "Toothpaste, shampoo, deodorant",
    "PET SUPPLIES": "Pet food and pet care",
    "PLAYERS AND ELECTRONICS": "Small electronics and media players",
    "POULTRY": "Fresh chicken and other birds",
    "PREPARED FOODS": "Ready-to-eat meals made in the store",
    "PRODUCE": "Fresh fruit and vegetables, highest waste risk",
    "SCHOOL AND OFFICE SUPPLIES": "Notebooks, pens; peaks at school start",
    "SEAFOOD": "Fresh fish and seafood, very short shelf life",
}
MODELS = {"p": "p50_prophet", "g": "p50_gbm", "t": "p50_gbm_tuned", "f": "p50_tft"}  # as in explorer13.MODELS


def sales_facts():
    """One row per series over the last 364 days: mean units a day, zero days, promotion days; ranked by sales."""
    train = pd.read_csv(ROOT / "data/train.csv", usecols=["date", "store_nbr", "family", "sales", "onpromotion"], parse_dates=["date"])
    last = train.date.max()
    d = train[train.date > last - pd.Timedelta(days=DAYS)]
    assert d.date.nunique() <= DAYS and d.date.min() == last - pd.Timedelta(days=DAYS - 1)
    f = d.groupby(["store_nbr", "family"]).agg(avg=("sales", "mean"), zeros=("sales", lambda s: int((s == 0).sum())),
                                               promo=("onpromotion", lambda s: int((s > 0).sum()))).reset_index()
    f = f.sort_values(["avg", "store_nbr", "family"], ascending=[False, True, True]).reset_index(drop=True)
    f["rank"] = np.arange(1, len(f) + 1)
    return f


def mean_wape():
    """The 13-period mean WAPE of each series and model, as the Test exploration shows it (young-store rule; periods without sales skipped)."""
    import explorer13
    bt, keep = explorer13.load()
    d = bt[keep & bt.cutoff.isin(sorted(bt.cutoff.unique())[:13])]
    g = d.assign(**{k: (d[c] - d.sales).abs() for k, c in MODELS.items()}).groupby(["store_nbr", "family", "cutoff"])[["sales", *MODELS]].sum()
    w = g[list(MODELS)].div(g.sales, axis=0)[g.sales > 0]
    return w.groupby(level=[0, 1]).mean()


def choose(f, wape):
    """The six picks, by fixed rules. A rule that lands on an earlier pick takes the next one down its list."""
    f = f.set_index(["store_nbr", "family"])
    name = lambda k: f"Store {k[0]} · {k[1]}"
    taken, picks = set(), [{"key": "all|all", "name": "All stores, all products", "why": "The big picture: all 1,782 series added up"}]

    def take(order, why):
        k = next(k for k in order if k not in taken)
        taken.add(k)
        picks.append({"key": f"{k[0]}|{k[1]}", "name": name(k), "why": why})

    take(list(f.sort_values("rank").index), "The biggest seller of all 1,782 series")
    top = f[(f["rank"] <= len(f) // 10) & f.index.get_level_values(1).isin(FRESH)]
    take(list(wape.p.reindex(top.index).dropna().sort_values(ascending=False).index), "Fresh food that sells a lot and is hard to forecast: where waste costs most")
    sold = f[f.zeros < DAYS]
    take(list(sold.sort_values(["zeros", "avg"], ascending=[False, True]).index), "Mostly zero sales: hard for every model")
    take(list(f.sort_values(["promo", "avg"], ascending=[False, False]).index), "On promotion on more days than any other series")
    busy = wape.reindex(f[f.avg >= 10].index).dropna()
    take(list((busy.max(axis=1) - busy.min(axis=1)).sort_values(ascending=False).index), "The four models disagree most here")
    return picks


def build():
    stores = pd.read_csv(ROOT / "data/stores.csv").set_index("store_nbr").sort_index()
    f = sales_facts()
    families = sorted(f.family.unique())
    assert len(stores) == 54 and list(stores.index) == list(range(1, 55)), "a store is missing"
    assert len(families) == 33 and set(MEANING) == set(families), "a family or its meaning is missing"
    assert len(f) == 1782 and sorted(f["rank"]) == list(range(1, 1783)), "a series is missing"
    assert set(FRESH) <= set(families)
    grid = f.pivot(index="family", columns="store_nbr").reindex(columns=range(1, 55), level=1)
    assert not grid.isna().any().any()
    picks = choose(f, mean_wape())
    out = {
        "stores": {str(n): [r.city, r.state, r.type, str(r.cluster)] for n, r in stores.iterrows()},
        "families": families, "meaning": MEANING, "fresh": FRESH,
        "avg": {fam: [round(float(v), 1) for v in grid["avg"].loc[fam]] for fam in families},
        "rank": {fam: [int(v) for v in grid["rank"].loc[fam]] for fam in families},
        "picks": picks,
    }
    OUT.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))
    return out, f


def main():
    out, f = build()
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1e3:.1f} KB")
    f = f.set_index(["store_nbr", "family"])
    for p in out["picks"]:
        extra = ""
        if p["key"] != "all|all":
            s, fam = p["key"].split("|")
            r = f.loc[(int(s), fam)]
            extra = f"  (avg {r.avg:.1f} a day, rank {r['rank']:.0f}, zero days {r.zeros:.0f} of {DAYS}, promotion days {r.promo:.0f})"
        print(f"{p['name']:32s} {p['why']}{extra}")


if __name__ == "__main__":
    main()
