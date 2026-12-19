"""Which of the forecasts wins? One rule, applied the same way to every cut of the data. Trains nothing.
Run from the project root:   uv run python metrics/winner.py
Reads outputs/backtest13.csv.gz and outputs/backtest13_h2015.csv.gz (through evaluate13.py), data/train.csv,
evaluation13.json (cross-check, MASE per period). Writes winner.json, winner.md, winner-gaps.png, winner-ranks.png next to this file.

THE RULE. It is a POST-HOC rule: it was written after a first table of yearly scores had been seen (evaluation13).
The zone (2%), the number of draws (2,000) and the seed (0) were fixed earlier, in evaluate13.py.
  Unit of analysis: the period (a 28-day window). Score = WAPE of the period (sum |forecast - sales| / sum sales). 13 cv periods, scores paired.
  Candidate = the model with the lowest mean rank over the 13 cv periods (rank 1 = lowest WAPE in a period).
  The candidate is announced as THE WINNER only if, against EVERY other model, all three hold on the cv periods:
    (1) the paired bootstrap (periods, then series) gives a chance "candidate clearly better" >= 0.95
        ("clearly" = better by more than 2% of the better model's mean score);
    (2) the Holm-adjusted exact Wilcoxon signed-rank p-value is < 0.05
        (family = the candidate against each of the other models);
    (3) a moving-block bootstrap over periods (circular blocks of 3 consecutive periods, then series) does not flip the verdict:
        its largest chance is still "candidate clearly better".
  If any rival fails, the verdict is "no single winner", and the group of models that cannot be separated from the candidate is listed.
  If two or more models share the lowest mean rank there is no single candidate: the verdict is always "no single winner", the tied models are
  listed ("tied_candidates"), and the one with the lowest mean WAPE only leads the list so that the output is deterministic.
  The test period never enters the rule; it is reported afterwards as a confirmation.
  The rule is run twice: (i) on all the forecasts; (ii) on the default-setting forecasts only (the tuned ones were tuned on the same cv periods).
Extra variants (reported next to, never instead of, the rule above):
  * verdict_dm_gate: condition (2) is replaced by "Holm-adjusted Diebold-Mariano p < 0.05".
  * family-level bootstrap (p_*_family): periods, then whole FAMILIES inside each period (all stores of a family move together).
    It does not enter the rule; a field says whether using it for condition (1) would change a verdict.
"""
import json
import math
import sys
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import picwords  # noqa: E402
import evaluate13 as ev  # noqa: E402  (importing runs nothing: evaluate13 has a main guard)

ROOT, MODELS, ZONE_REL, N_DRAWS, SEED = ev.ROOT, ev.MODELS, ev.ZONE_REL, ev.N_DRAWS, ev.SEED
ALL_MODELS = dict(ev.MODELS)
NAMES = list(MODELS)
DEFAULTS = ["Last week", "Weekday mean", "ETS", "Prophet", "Gradient boosting", "TFT"]
H15_DEFAULTS = [m for m in DEFAULTS if m != "TFT"]  # the history-2015 file has no TFT
H15_NAMES = H15_DEFAULTS + ["Gradient boosting tuned"]
NA, ND, N15 = len(NAMES), len(DEFAULTS), len(H15_DEFAULTS)  # counts used in labels (never typed by hand)
CLEAR_MIN, ALPHA, BLOCK = 0.95, 0.05, 3
# Harvey-Leybourne-Newbold correction with h = 1: the periods do not overlap (each is a separate 28-day stretch), so the
# forecast-horizon term is that of one-step differentials. The Newey-West lag stays at 1 because neighbouring periods share
# training history and so their errors can still be related. (An earlier version used h = 2, i.e. h = lag + 1.)
HLN_H = 1
TOL = 0.0005
QCRIT = {2: 1.960, 3: 2.343, 4: 2.569, 5: 2.728, 6: 2.850, 7: 2.949, 8: 3.031}  # Nemenyi q_0.05 (Demsar 2006)
GAP_MONTHS = ("2014-06", "2017-06")
GAP_THRESHOLDS = [0.4, 0.6, 0.8]
GAP_MAIN = 0.6
THREE_PERIODS = ["2017-04-26", "2017-05-24", "2017-06-21"]
RULE_TEXT = [
    "Unit of analysis: the period (a 28-day window). Score = WAPE of the period. 13 cv periods; the scores of two models are paired (same days, same series).",
    "Candidate = the model with the lowest mean rank over the cv periods (rank 1 = lowest WAPE in a period).",
    "THE WINNER only if, against every other model, all three hold on the cv periods: "
    "(1) bootstrap chance 'candidate clearly better' (2% zone) >= 0.95; "
    "(2) Holm-adjusted exact Wilcoxon p < 0.05 (family: the candidate against each other model); "
    "(3) the moving-block bootstrap (blocks of 3 periods) does not flip the verdict: its largest chance is still 'candidate clearly better'.",
    "Otherwise: 'no single winner', with the group of models that cannot be separated from the candidate. If several models share the lowest mean rank there is no single candidate and the verdict is 'no single winner' ('Tied on mean rank: ...').",
    "The test period never enters the rule; it is reported afterwards as a confirmation.",
    f"The rule is run on (i) all {NA} forecasts and (ii) the {ND} default-setting forecasts (the tuned ones were tuned on the same cv periods).",
    "Honest status: this is a post-hoc rule. It was written after a first table of yearly scores had been seen (evaluation13). Only the 2% zone, the 2,000 draws and the seed were fixed before.",
]
CHECKS = []


def check(cond, text):
    assert cond, f"CHECK FAILED: {text}"
    CHECKS.append(text)


@contextmanager
def ev_models(names):
    """evaluate13's helpers loop over its MODELS dict: temporarily shrink it to the models a file really has."""
    saved = dict(ev.MODELS)
    ev.MODELS.clear()
    ev.MODELS.update({n: ALL_MODELS[n] for n in names})
    try:
        yield
    finally:
        ev.MODELS.clear()
        ev.MODELS.update(saved)


# ---------------------------------------------------------------- statistics of one pair
def lag1_acf(d):
    c = d - d.mean()
    return float((c[1:] * c[:-1]).sum() / (c ** 2).sum())


def diebold_mariano(d, h=HLN_H):
    """Period-level loss differential d (A minus B). Newey-West lag 1 (Bartlett weight 1/2), HLN correction with h, t with n-1 df."""
    n = len(d)
    c = d - d.mean()
    g0, g1 = float((c ** 2).sum() / n), float((c[1:] * c[:-1]).sum() / n)
    lrv, lag, flag = g0 + g1, 1, False
    if lrv <= 0:
        lrv, lag, flag = g0, 0, True  # fall back to lag 0, flagged
    hln = math.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    stat = hln * float(d.mean()) / math.sqrt(lrv / n)
    return {"stat": stat, "p": float(2 * stats.t.sf(abs(stat), n - 1)), "lag_used": lag, "fallback_to_lag0": flag, "hln_factor": hln, "hln_h": h, "df": n - 1}


def wilcoxon_exact(d):
    r = stats.rankdata(np.abs(d))
    neg, pos = float(r[d < 0].sum()), float(r[d > 0].sum())
    res = stats.wilcoxon(d, method="exact")
    return {"p": float(res.pvalue), "stat": float(res.statistic), "rank_biserial": (neg - pos) / (neg + pos)}  # + means A better (lower WAPE)


def three(dd):
    return ev.three_chances(dd, ZONE_REL)


def chance_block(dd):
    return {**three(dd), "verdict": ev.verdict_of(three(dd)), "interval90_rel_gap": [float(np.quantile(dd, .05)), float(np.quantile(dd, .95))]}


class Ctx:
    """One cut of the data: periods, paired scores per model, three sets of bootstrap draws, test scores."""

    def __init__(self, name, windows, names, scores, draws, bdraws, fdraws, test, note=""):
        self.name, self.windows, self.names, self.W, self.draws, self.bdraws, self.fdraws, self.test, self.note = name, windows, names, scores, draws, bdraws, fdraws, test, note
        self.n = len(windows)
        self._c = {}

    def pair(self, a, b):
        if (a, b) in self._c:
            return self._c[(a, b)]
        x, y = self.W[a], self.W[b]
        d = x - y
        n = self.n
        assert int((d == 0).sum()) == 0, ("tie in paired differences", a, b)
        ma, mb = float(x.mean()), float(y.mean())
        best = min(ma, mb)
        wins = int((d < 0).sum())
        t = stats.ttest_rel(x, y)
        r = {"a": a, "b": b, "n_windows": n, "mean_diff": float(d.mean()), "median_diff": float(np.median(d)), "rel_mean_diff": (ma - mb) / best,
             "mean_a": ma, "mean_b": mb, "wins_a": wins, "sign_p": float(stats.binomtest(wins, n, 0.5).pvalue),
             "wilcoxon": wilcoxon_exact(d), "paired_t": {"stat": float(t.statistic), "p": float(t.pvalue), "label": "reference only"},
             "shapiro_p_diff": float(stats.shapiro(d).pvalue), "dm": diebold_mariano(d), "acf1_diff": lag1_acf(d)}
        r["boot"] = chance_block((self.draws[a] - self.draws[b]) / best)
        r["block"] = chance_block((self.bdraws[a] - self.bdraws[b]) / best)
        r["boot_family"] = chance_block((self.fdraws[a] - self.fdraws[b]) / best)
        self._c[(a, b)] = r
        return r


def mirror_ok(ctx):
    for a in ctx.names:
        for b in ctx.names:
            if a < b:
                p, q = ctx.pair(a, b), ctx.pair(b, a)
                for k in ("boot", "block", "boot_family"):
                    assert abs(p[k]["p_a"] - q[k]["p_b"]) < 1e-12
                assert abs(p["mean_diff"] + q["mean_diff"]) < 1e-12 and p["wins_a"] + q["wins_a"] == ctx.n
                assert abs(p["wilcoxon"]["p"] - q["wilcoxon"]["p"]) < 1e-12 and abs(p["wilcoxon"]["rank_biserial"] + q["wilcoxon"]["rank_biserial"]) < 1e-12
                assert abs(p["dm"]["stat"] + q["dm"]["stat"]) < 1e-9


# ---------------------------------------------------------------- all models at once
def holm(ps):
    order = np.argsort(ps)
    m, out, run = len(ps), np.zeros(len(ps)), 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i])
        out[i] = min(1.0, run)
    return out


def rank_block(ctx, models):
    k, n = len(models), ctx.n
    M = np.column_stack([ctx.W[m] for m in models])
    R = np.apply_along_axis(stats.rankdata, 1, M)
    assert np.allclose(R.sum(axis=1), k * (k + 1) / 2), "ranks per period must sum to k(k+1)/2"
    assert not np.any(R % 1 == 0.5), "tied ranks"
    mr = R.mean(axis=0)
    chi = float(stats.friedmanchisquare(*[M[:, j] for j in range(k)]).statistic)
    chi_p = float(stats.chi2.sf(chi, k - 1))
    f_id = (n - 1) * chi / (n * (k - 1) - chi)
    f_p = float(stats.f.sf(f_id, k - 1, (k - 1) * (n - 1)))
    q = QCRIT[k]
    cd = q * math.sqrt(k * (k + 1) / (6 * n))
    best = float(mr.min())
    return {"models": models, "mean_rank": dict(zip(models, map(float, mr))), "ranks_by_window": {m: R[:, j].tolist() for j, m in enumerate(models)},
            "friedman_chi2": chi, "friedman_p": chi_p, "iman_davenport_F": f_id, "iman_davenport_df": [k - 1, (k - 1) * (n - 1)], "iman_davenport_p": f_p,
            "kendall_W": chi / (n * (k - 1)), "nemenyi_q": q, "nemenyi_CD": cd,
            "within_cd_of_best": [m for m, v in zip(models, mr) if v - best < cd], "n_windows": n}


# ---------------------------------------------------------------- the rule
def verdict_text(cand, group, tied=None):
    tied = tied or [cand]
    if len(tied) == 1:
        return f"THE WINNER: {cand}" if len(group) == 1 else f"No single winner. Cannot be separated from {cand}: " + ", ".join(group[1:])
    text = "No single winner. Tied on mean rank: " + ", ".join(tied)
    more = [m for m in group if m not in tied]
    return text + (f". Also cannot be separated from {cand}: " + ", ".join(more) if more else "")


def run_rule(ctx, models, label):
    rb = rank_block(ctx, models)
    low = min(rb["mean_rank"].values())
    tied = [m for m in models if np.isclose(rb["mean_rank"][m], low)]
    # a tie on mean rank means no single candidate; the tied model with the lowest mean WAPE only leads the list (deterministic output)
    cand = min(tied, key=lambda m: float(ctx.W[m].mean()))
    tied = [cand] + [m for m in tied if m != cand]
    rivals = [m for m in models if m != cand]
    pr = {m: ctx.pair(cand, m) for m in rivals}
    hp = holm(np.array([pr[m]["wilcoxon"]["p"] for m in rivals]))
    hdm = holm(np.array([pr[m]["dm"]["p"] for m in rivals]))
    rows, group, group_dm, group_fam = {}, [cand], [cand], [cand]
    gtied = lambda m: m in tied  # noqa: E731  (a model tied with the candidate on mean rank is never separated from it)
    for m, h, hd in zip(rivals, hp, hdm):
        p = pr[m]
        c1, c2, c2dm, c1f = p["boot"]["p_a"], float(h), float(hd), p["boot_family"]["p_a"]
        bl = p["block"]
        c3 = ev.verdict_of(bl) == "A better"
        ok = (c1 >= CLEAR_MIN) and (c2 < ALPHA) and c3 and not gtied(m)
        ok_dm = (c1 >= CLEAR_MIN) and (c2dm < ALPHA) and c3 and not gtied(m)
        ok_fam = (c1f >= CLEAR_MIN) and (c2 < ALPHA) and c3 and not gtied(m)
        rows[m] = {"boot_clear": c1, "boot_same": p["boot"]["p_same"], "boot_rival_clear": p["boot"]["p_b"],
                   "boot_clear_family": c1f, "boot_same_family": p["boot_family"]["p_same"], "boot_rival_clear_family": p["boot_family"]["p_b"],
                   "wilcoxon_p": p["wilcoxon"]["p"], "wilcoxon_p_holm": c2,
                   "block_clear": bl["p_a"], "block_same": bl["p_same"], "block_rival_clear": bl["p_b"], "block_verdict": ev.verdict_of(bl),
                   "wins": p["wins_a"], "median_diff": p["median_diff"], "dm_p": p["dm"]["p"], "dm_p_holm": c2dm,
                   "rule1_boot>=0.95": c1 >= CLEAR_MIN, "rule2_holm<0.05": c2 < ALPHA, "rule3_block_holds": c3, "tied_on_mean_rank": gtied(m), "separated": bool(ok),
                   "separated_dm_gate": bool(ok_dm), "separated_family_boot": bool(ok_fam)}
        for g, flag in ((group, ok), (group_dm, ok_dm), (group_fam, ok_fam)):
            if not flag:
                g.append(m)
    winner = cand if len(group) == 1 else None
    t = {m: ctx.test[m] for m in models}
    order = sorted(models, key=lambda m: t[m])
    return {"label": label, "models": models, "candidate": cand, "tied_candidates": tied, "mean_ranks": rb["mean_rank"], "rivals": rows, "winner": winner, "verdict": verdict_text(cand, group, tied),
            "unseparated_group": group, "verdict_dm_gate": verdict_text(cand, group_dm, tied), "unseparated_group_dm_gate": group_dm,
            "dm_gate_changes_verdict": group_dm != group,
            "verdict_family_bootstrap": verdict_text(cand, group_fam, tied), "unseparated_group_family_bootstrap": group_fam,
            "family_bootstrap_changes_verdict": group_fam != group, "friedman": rb,
            "test_confirmation": {"candidate_rank_on_test": order.index(cand) + 1, "of": len(models), "candidate_test_wape": t[cand], "test_wape": t, "test_order": order}}


# ---------------------------------------------------------------- bootstrap helpers
def _picks(rng, n, kind):
    if kind == "iid":
        return rng.integers(0, n, size=(N_DRAWS, n))
    nb = math.ceil(n / BLOCK)
    starts = rng.integers(0, n, size=(N_DRAWS, nb))
    return ((starts[:, :, None] + np.arange(BLOCK)) % n).reshape(N_DRAWS, -1)[:, :n]


def block_draws(sums, cvc, names):
    """Moving-block (circular) bootstrap over periods, block length 3, then series inside each period; WAPE of every model, same draws for all."""
    rng = np.random.default_rng(SEED)
    n = len(cvc)
    pick = _picks(rng, n, "block")
    vals = {m: np.zeros(pick.shape) for m in names}
    for j, c in enumerate(cvc):
        X = sums.loc[c]
        cols = list(X.columns)
        idx = [cols.index("y")] + [cols.index(f"abs|{m}") for m in names]
        A = X.to_numpy(float)[:, idx]
        where = np.argwhere(pick == j)
        if not len(where):
            continue
        Wt = rng.multinomial(len(A), np.full(len(A), 1 / len(A)), size=len(where)).astype(float)
        tot = Wt @ A
        for i, m in enumerate(names):
            vals[m][where[:, 0], where[:, 1]] = tot[:, i + 1] / tot[:, 0]
    out = {m: v.mean(axis=1) for m, v in vals.items()}
    assert all(np.isfinite(v).all() for v in out.values())
    return out


def family_draws(sums, cvc, names):
    """Periods with replacement (as the main bootstrap), then whole FAMILIES with replacement inside each period: all stores of a family move together."""
    rng = np.random.default_rng(SEED)
    n = len(cvc)
    pick = _picks(rng, n, "iid")
    vals = {m: np.zeros(pick.shape) for m in names}
    for j, c in enumerate(cvc):
        X = sums.loc[c]
        cols = list(X.columns)
        idx = [cols.index("y")] + [cols.index(f"abs|{m}") for m in names]
        F = X[[cols[i] for i in idx]].groupby(level="family").sum().to_numpy(float)
        where = np.argwhere(pick == j)
        if not len(where):
            continue
        Wt = rng.multinomial(len(F), np.full(len(F), 1 / len(F)), size=len(where)).astype(float)
        tot = Wt @ F
        for i, m in enumerate(names):
            with np.errstate(divide="ignore", invalid="ignore"):
                vals[m][where[:, 0], where[:, 1]] = tot[:, i + 1] / tot[:, 0]
    out = {m: v.mean(axis=1) for m, v in vals.items()}
    assert all(np.isfinite(v).all() for v in out.values()), "non-finite family-bootstrap draw (a draw with zero sales?)"
    return out


def make_ctx(name, sums, counts, cvc, names, note=""):
    cvc = list(cvc)
    with ev_models(names):
        draws = ev.bootstrap_draws(sums, cvc)
    draws = {m: draws[(m, "WAPE")] for m in names}
    bd = block_draws(sums, cvc, names)
    fd = family_draws(sums, cvc, names)
    W = {m: np.array([float(sums.loc[c][f"abs|{m}"].sum() / sums.loc[c]["y"].sum()) for c in cvc]) for m in names}
    test_c = next(pd.Timestamp(w) for w, c in counts.items() if c["split"] == "test")
    S = sums.loc[test_c]
    test = {m: float(S[f"abs|{m}"].sum() / S["y"].sum()) for m in names}
    return Ctx(name, [ev.window_key(c) for c in cvc], list(names), W, draws, bd, fd, test, note)


def sanity_ctx(ctx):
    mirror_ok(ctx)
    for a in ctx.names:
        for b in ctx.names:
            if a != b:
                p = ctx.pair(a, b)
                for k in ("boot", "block", "boot_family"):
                    assert abs(p[k]["p_a"] + p[k]["p_same"] + p[k]["p_b"] - 1) < 1e-12


def summarize_scores(ctx):
    return {m: {"mean": float(ctx.W[m].mean()), "sd": float(ctx.W[m].std(ddof=1)), "median": float(np.median(ctx.W[m])), "min": float(ctx.W[m].min()),
                "max": float(ctx.W[m].max()), "test": ctx.test[m]} for m in ctx.names}


def pair_table(ctx):
    return {f"{a} vs {b}": ctx.pair(a, b) for i, a in enumerate(ctx.names) for b in ctx.names[i + 1:]}


def pair_light(p):
    """The chances of a pair, series-level next to family-level (p_*_family)."""
    return {"a": p["a"], "b": p["b"], "wins_a": p["wins_a"], "median_diff": p["median_diff"],
            "p_a": p["boot"]["p_a"], "p_same": p["boot"]["p_same"], "p_b": p["boot"]["p_b"],
            "p_a_family": p["boot_family"]["p_a"], "p_same_family": p["boot_family"]["p_same"], "p_b_family": p["boot_family"]["p_b"],
            "p_a_block": p["block"]["p_a"], "p_same_block": p["block"]["p_same"], "p_b_block": p["block"]["p_b"]}


RULES_ALL = {"rule_all7": (NAMES, f"(i) all {NA} forecasts"), "rule_defaults": (DEFAULTS, f"(ii) {ND} default-setting forecasts")}


def cut_block(ctx, rules=None, pairs=("Prophet|Gradient boosting", "Prophet|Weekday mean")):
    rules = rules or RULES_ALL
    sanity_ctx(ctx)
    out = {"name": ctx.name, "note": ctx.note, "windows": ctx.windows, "n_windows": ctx.n, "scores": summarize_scores(ctx),
           "wape_by_window": {m: ctx.W[m].tolist() for m in ctx.names}}
    for k, (models, label) in rules.items():
        out[k] = run_rule(ctx, models, label)
    out["key_pairs"] = {f"{a} vs {b}": ctx.pair(a, b) for a, b in (p.split("|") for p in pairs) if a in ctx.names and b in ctx.names}
    out["family_bootstrap_changes_any_verdict"] = any(out[k]["family_bootstrap_changes_verdict"] for k in rules)
    out["dm_gate_changes_any_verdict"] = any(out[k]["dm_gate_changes_verdict"] for k in rules)
    return out


# ---------------------------------------------------------------- gap families (raw sales only)
def gap_families():
    tr = pd.read_csv(ROOT / "data/train.csv", usecols=["date", "store_nbr", "family", "sales"], parse_dates=["date"])
    tr["month"] = tr.date.dt.to_period("M").astype(str)
    tr = tr[(tr.month >= GAP_MONTHS[0]) & (tr.month <= GAP_MONTHS[1])]
    M = tr.groupby(["family", "month"]).sales.sum().unstack()
    assert M.shape[1] == 37
    stores = (tr.groupby(["family", "month", "store_nbr"]).sales.sum() > 0).groupby(level=["family", "month"]).sum().unstack()
    med = M.median(axis=1)
    zero_med = sorted(med[med <= 0].index)  # no sales in a typical month: no meaningful ratio; never flagged
    M = M.drop(index=zero_med)
    ratio = M.div(M.median(axis=1), axis=0)
    low = ratio.min(axis=1)
    lowmon = ratio.idxmin(axis=1)
    lists = {f"{int(t * 100)}%": sorted(low[low < t].index) for t in GAP_THRESHOLDS}
    facts = {}
    for f in lists["60%"]:
        lm = [m for m in ratio.columns if ratio.loc[f, m] < GAP_MAIN]
        facts[f] = {"lowest_month": lowmon[f], "lowest_ratio": float(low[f]), "lowest_month_units": float(M.loc[f, lowmon[f]]),
                    "lowest_month_stores_selling": int(stores.loc[f, lowmon[f]]), "monthly_median_units": float(M.loc[f].median()),
                    "low_months": [{"month": m, "ratio": float(ratio.loc[f, m]), "units": float(M.loc[f, m]), "stores_selling": int(stores.loc[f, m]),
                                    "exactly_zero_all_stores": bool(M.loc[f, m] == 0)} for m in lm],
                    "all_low_months_exactly_zero": bool(all(M.loc[f, m] == 0 for m in lm))}
    return {"months": list(M.columns), "n_families": int(len(M)), "excluded_median_zero": zero_med,
            "lowest_ratio": {f: float(low[f]) for f in low.sort_values().index}, "lowest_month": {f: lowmon[f] for f in low.sort_values().index},
            "flagged_by_threshold": lists, "main_threshold": GAP_MAIN, "per_family_facts": facts}


# ---------------------------------------------------------------- charts
COL = {"Last week": "#9aa3ad", "Weekday mean": "#7b8590", "ETS": "#00b894", "Prophet": "#257de0", "Prophet tuned": "#1a58a0",
       "Gradient boosting": "#f47230", "Gradient boosting tuned": "#b8490f", "TFT": "#7b5cd6"}
GREY = "#6b7480"
CLIP = 0.10  # WAPE units (10 points) at which a dot is clipped


def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#cfd4da")
    ax.tick_params(colors=GREY, length=0)


def title(fig, t, sub):
    fig.text(0.02, 0.965, t, fontsize=16, fontweight="bold", ha="left", va="top", color="#1d232b")
    fig.text(0.02, 0.9, sub, fontsize=10, ha="left", va="top", color=GREY)


def write_charts(js):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "sans-serif"
    c = js["cuts"]["all"]
    r = c["rule_all7"]
    cand = r["candidate"]
    rivals = sorted(r["rivals"], key=lambda m: r["mean_ranks"][m])
    n = len(rivals)
    fig, axes = plt.subplots(n, 1, figsize=(10, 1.0 * n + 1.9), sharex=True)
    fig.subplots_adjust(left=0.2, right=0.8, top=0.84, bottom=0.1, hspace=0.35)
    title(fig, f"{cand} against each rival, period by period",
          "Gap in WAPE points, candidate minus rival, one dot per period (left of zero = candidate better). Diamond = mean, bar = median.")
    clip = CLIP * 100
    for ax, m in zip(axes, rivals):
        d = (np.array(c["wape_by_window"][cand]) - np.array(c["wape_by_window"][m])) * 100
        style(ax)
        ax.set_xlim(-clip * 1.2, clip * 1.2)
        ax.set_ylim(-1, 1)
        ax.set_yticks([])
        ax.axvline(0, color="#1d232b", lw=1)
        jit = np.tile([-0.35, 0.0, 0.35], len(d))[:len(d)]
        off = []
        for x, y in zip(d, jit):
            if abs(x) > clip:
                xe = np.sign(x) * clip
                ax.annotate("", xy=(xe * 1.1, y), xytext=(xe * 0.97, y), arrowprops=dict(arrowstyle="->", color=COL[m], lw=1.2))
                off.append(x)
            else:
                ax.scatter(x, y, s=26, color=COL[m], alpha=0.85, zorder=3)
        if off:
            ax.text(clip * 1.17, 0.95, "off scale: " + ", ".join(f"{v:.0f}" for v in sorted(off)), fontsize=7.5, color=GREY, ha="right", va="top")
        mu = d.mean()
        if abs(mu) > clip:  # the mean is off the scale too: diamond at the edge, an arrow and the true value
            xe = np.sign(mu) * clip
            ax.scatter(xe, 0.8, marker="D", s=46, color="#1d232b", zorder=4)
            ax.annotate("", xy=(xe * 1.1, 0.8), xytext=(xe * 1.0, 0.8), arrowprops=dict(arrowstyle="->", color="#1d232b", lw=1.4))
            ax.text(clip * 1.17, 0.5, f"mean {mu:.1f} (off scale)", fontsize=7.5, color="#1d232b", ha="right", va="top")
        else:
            ax.scatter(mu, 0.8, marker="D", s=46, color="#1d232b", zorder=4)
        med = np.median(d)
        ax.plot([max(med, -clip)] * 2, [-0.8, -0.5], color="#1d232b", lw=2.2, zorder=4)
        ax.text(-0.02, 0.5, m, transform=ax.transAxes, ha="right", va="center", fontsize=10.5, color=COL[m], fontweight="bold")
        rv = r["rivals"][m]
        ax.text(1.02, 0.5, f"wins {rv['wins']} of 13\nHolm p = {rv['wilcoxon_p_holm']:.4f}\nmean gap {mu:+.1f}", transform=ax.transAxes, ha="left", va="center",
                fontsize=9.5, color="#1d232b", linespacing=1.4)
    axes[-1].set_xlabel("WAPE points. Dots and means beyond 10 points sit at the edge with an arrow; true values are written.", color=GREY, fontsize=9)
    picwords.save(fig, HERE / "winner-gaps.png", dpi=150, facecolor="white")
    plt.close(fig)

    fr = r["friedman"]
    mr = fr["mean_rank"]
    order = sorted(mr, key=mr.get)
    best = mr[order[0]]
    cd = fr["nemenyi_CD"]
    fig, ax = plt.subplots(figsize=(10, 4.3))
    fig.subplots_adjust(left=0.05, right=0.96, top=0.74, bottom=0.17)
    title(fig, f"Mean rank of the {len(mr)} forecasts over the 13 periods",
          f"Rank 1 = best in a period. Models further from the best than the bar (Nemenyi critical difference {cd:.2f}) differ at 5%.")
    style(ax)
    ax.set_ylim(-1.3, 2.3)
    ax.set_xlim(0.7, len(mr) + 0.3)
    ax.set_yticks([])
    ax.axhline(0, color="#cfd4da", lw=1.5, zorder=1)
    ax.set_xticks(range(1, len(mr) + 1))
    ax.set_xlabel("mean rank (lower is better)", color=GREY)
    ax.plot([best, best + cd], [1.7, 1.7], color="#1d232b", lw=3, solid_capstyle="butt")
    ax.plot([best, best], [1.6, 1.8], color="#1d232b", lw=2)
    ax.plot([best + cd] * 2, [1.6, 1.8], color="#1d232b", lw=2)
    ax.text(best + cd / 2, 1.95, f"critical difference = {cd:.2f}", ha="center", fontsize=9.5, color="#1d232b")
    ax.axvline(best + cd, color="#9aa3ad", lw=0.8, ls=(0, (3, 3)), ymin=0.0, ymax=0.78)
    for i, m in enumerate(order):
        y = 0.6 if i % 2 == 0 else -0.6
        ax.scatter(mr[m], 0, s=110, color=COL[m], zorder=3)
        ax.plot([mr[m], mr[m]], [0, y * 0.45], color=COL[m], lw=1)
        ax.text(mr[m], y, f"{m}\n{mr[m]:.2f}", ha="center", va="center", fontsize=9.5, color=COL[m], fontweight="bold",
                bbox=dict(fc="white", ec="none", pad=1.5), zorder=5)
    picwords.save(fig, HERE / "winner-ranks.png", dpi=150, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- the report (every number is read from the json)
def pv(p):
    return "< 0.0001" if p < 1e-4 else f"{p:.4f}" if p < 0.1 else f"{p:.3f}"


def pc(x):
    return f"{100 * x:.1f}%"


def pts(x):
    return f"{100 * x:+.1f}"


def rival_table(a, r, gate=False):
    a("| Rival | Wins | Median gap | Wilcoxon p (Holm) | DM p (Holm) | Bootstrap by series: better / same / worse | Bootstrap by family: better / same / worse | Block: better / same / worse | Passes? |")
    a("|---|---|---|---|---|---|---|---|---|")
    for m, v in r["rivals"].items():
        a(f"| {m} | {v['wins']} of 13 | {pts(v['median_diff'])} | {pv(v['wilcoxon_p_holm'])} | {pv(v['dm_p_holm'])} | "
          f"{pc(v['boot_clear'])} / {pc(v['boot_same'])} / {pc(v['boot_rival_clear'])} | "
          f"{pc(v['boot_clear_family'])} / {pc(v['boot_same_family'])} / {pc(v['boot_rival_clear_family'])} | "
          f"{pc(v['block_clear'])} / {pc(v['block_same'])} / {pc(v['block_rival_clear'])} | {'yes' if v['separated'] else 'NO'} |")


def write_md(js):
    L = []
    a = L.append
    cuts = js["cuts"]
    full = cuts["all"]
    r7, rd = full["rule_all7"], full["rule_defaults"]
    cons = js["constants"]
    a("# Which forecast wins?\n")
    a("Plain words first. A *period* (also called a window) is one 28-day stretch of the backtest. We have 13 of them (the cross-validation periods, or cv) plus one test period kept apart. "
      "*WAPE* is the total miss divided by the total sales, so 0.15 means the forecast was off by 15% of sales. Lower is better.\n")
    a("## 1. The rule (a post-hoc rule)\n")
    for t in js["rule_text"]:
        a(f"- {t}")
    a(f"\nFixed numbers: zone of {pc(cons['zone_rel'])}, {cons['n_draws']:,} bootstrap draws, seed {cons['seed']}. "
      f"Inputs: {js['inputs']['rows_after_young_store_rule']:,} forecast rows after dropping young stores "
      f"({js['inputs']['cv_rows']:,} in the 13 cv periods, {js['inputs']['test_rows']:,} in the test period).\n")
    a("## 2. The scores of the 13 periods\n")
    a("Mean +- SD is the average and the typical swing between periods. The median is the middle period, so two extreme periods cannot move it. "
      f"Mean rank: in each period the {NA} models are ranked (1 = best); this is the average of those ranks. Test is the one period never used for any choice.\n")
    a("| Model | Mean +- SD | Median | Min | Max | Mean rank | Test |")
    a("|---|---|---|---|---|---|---|")
    for m in r7["models"]:
        s = full["scores"][m]
        a(f"| {m} | {s['mean']:.4f} +- {s['sd']:.4f} | {s['median']:.4f} | {s['min']:.4f} | {s['max']:.4f} | {r7['mean_ranks'][m]:.2f} | {s['test']:.4f} |")
    a("\nThe two tuned models were tuned on these same 13 periods, so their cv scores are a little optimistic. The test column is the honest one.\n")
    for key, r, tag in (("rule_all7", r7, f"(i) all {NA} forecasts"), ("rule_defaults", rd, f"(ii) the {ND} default-setting forecasts")):
        a(f"## 3{'a' if key == 'rule_all7' else 'b'}. The verdict, {tag}\n")
        if len(r["tied_candidates"]) > 1:
            a(f"**{r['verdict']}.** Models tied for the lowest mean rank ({r['mean_ranks'][r['candidate']]:.2f}): {', '.join(r['tied_candidates'])}. "
              f"No single candidate; {r['candidate']} (lowest mean WAPE of the tied) leads the table below only so that the output is fixed.\n")
        else:
            a(f"**{r['verdict']}.** Candidate (lowest mean rank): {r['candidate']}, mean rank {r['mean_ranks'][r['candidate']]:.2f}.\n")
        if key == "rule_all7":
            a("Columns: wins = periods (of 13) where the candidate scored lower. Median gap = candidate minus rival in WAPE points (negative = candidate better). "
              "Wilcoxon p = a rank test on the 13 paired gaps (exact, two-sided), then Holm-adjusted: Holm raises each p-value to pay for running several comparisons at once. "
              "DM p = Diebold-Mariano test, a forecast-comparison test that allows neighbouring periods to be related (Holm-adjusted too). "
              "Bootstrap by series = resample periods, then series, 2,000 times and count how often the candidate is clearly better (by more than 2% of the better score), practically the same, or clearly worse. "
              "Bootstrap by family = the same, but whole product families move together (all stores of a family are picked or dropped as one), which respects that the stores of a family are not independent. "
              "Block = resampling 3 neighbouring periods at a time, to respect dependence between periods.\n")
        rival_table(a, r)
        t = r["test_confirmation"]
        a(f"\nTest period, afterwards (it was not part of the rule): the candidate ranks {t['candidate_rank_on_test']} of {t['of']} with WAPE {t['candidate_test_wape']:.4f}. "
          "Test WAPE of every model, best first: " + ", ".join(f"{m} {t['test_wape'][m]:.4f}" for m in t["test_order"]) + ".\n")
        a(f"Would the by-family bootstrap change this verdict? {'YES: ' + r['verdict_family_bootstrap'] if r['family_bootstrap_changes_verdict'] else 'No.'}\n")
    a("## 4. All models at once: Friedman and Nemenyi\n")
    a("The Friedman test asks one question for all models together: are the mean ranks different at all? The Iman-Davenport F is a sharper version of the same test. "
      "Kendall's W says how much the periods agree on the order (0 = no agreement, 1 = perfect). The Nemenyi critical difference (CD) is how far apart two mean ranks must be to count as different at 5%.\n")
    for key, r, tag in (("rule_all7", r7, f"All {NA} models"), ("rule_defaults", rd, f"{ND} default models")):
        f = r["friedman"]
        a(f"**{tag}** ({f['n_windows']} periods): Friedman chi-square {f['friedman_chi2']:.2f}, p {pv(f['friedman_p'])}; "
          f"Iman-Davenport F({f['iman_davenport_df'][0]}, {f['iman_davenport_df'][1]}) = {f['iman_davenport_F']:.2f}, p {pv(f['iman_davenport_p'])}; "
          f"Kendall's W {f['kendall_W']:.2f}. Nemenyi q = {f['nemenyi_q']}, CD = {f['nemenyi_CD']:.2f}. "
          f"Within one CD of the best mean rank: {', '.join(f['within_cd_of_best'])}.\n")
        a("Mean ranks: " + ", ".join(f"{m} {v:.2f}" for m, v in sorted(r["mean_ranks"].items(), key=lambda t: t[1])) + ".\n")
    a("![mean ranks](winner-ranks.png)\n")
    a("![paired gaps](winner-gaps.png)\n")
    # ---- 5 robustness
    a("## 5. Robustness cuts\n")
    gf = js["gap_families"]
    a("Each cut repeats the whole rule (both runs) on different data. Same rule, same draws, same seed.\n")
    a("**Cut 1: without the Christmas period** (7 Dec 2016 to 3 Jan 2017). 12 periods left. The block bootstrap treats the 12 as a circle, so two periods that were not neighbours now touch.\n")
    a("**Cut 2: families with and without recording gaps.** In the raw data some product families have whole months with almost no recorded sales before mid 2015, and those months sit inside the training history. "
      f"The split uses raw sales only: sum sales per family and month for {gf['months'][0]} to {gf['months'][-1]}; a family is a *gap family* if one month is below {int(gf['main_threshold'] * 100)}% of that family's median month.\n")
    a("Gap families at 60% (lowest month as a share of the family's median month):\n")
    a("| Family | Lowest month | Share of median |")
    a("|---|---|---|")
    for f in js["gap_flagged"]:
        a(f"| {f} | {gf['lowest_month'][f]} | {pc(gf['lowest_ratio'][f])} |")
    a("\nHow the list changes with the threshold: " + "; ".join(f"at {k}: {len(v)} families" for k, v in gf["flagged_by_threshold"].items()) + ". "
      "Added when going from 40% to 60%: " + ", ".join(sorted(set(gf["flagged_by_threshold"]["60%"]) - set(gf["flagged_by_threshold"]["40%"]))) + ". "
      "Added when going from 60% to 80%: " + ", ".join(sorted(set(gf["flagged_by_threshold"]["80%"]) - set(gf["flagged_by_threshold"]["60%"]))) + ".\n")
    if gf["excluded_median_zero"]:
        a("Not scored for gaps (median month is zero, so no ratio exists): " + ", ".join(gf["excluded_median_zero"]) + ". They count as families without a gap.\n")
    a(f"Share of cv sales: families without a gap {pc(js['gap_sales_share']['no_gap'])}, gap families {pc(js['gap_sales_share']['gap'])}.\n")
    a("**Cut 3: median instead of mean** is the Median column of the table below.\n")
    a(f"| Cut | Model | Mean | Median | Mean rank ({NA}) |")
    a("|---|---|---|---|---|")
    for k in ("all", "no_christmas", "no_gap", "gap"):
        b = cuts[k]
        for m in NAMES:
            a(f"| {b['name']} | {m} | {b['scores'][m]['mean']:.4f} | {b['scores'][m]['median']:.4f} | {b['rule_all7']['mean_ranks'][m]:.2f} |")
    a("\nVerdicts by cut:\n")
    a("| Cut | Rule | Verdict |")
    a("|---|---|---|")
    for k in ("all", "no_christmas", "no_gap", "gap"):
        b = cuts[k]
        for key in ("rule_all7", "rule_defaults"):
            a(f"| {b['name']} | {b[key]['label']} | {b[key]['verdict']} |")
    if any(len(cuts[k][key]["tied_candidates"]) > 1 for k in cuts if k in ("all", "no_christmas", "no_gap", "gap") for key in ("rule_all7", "rule_defaults")):
        a("\nA verdict that starts with 'Tied on mean rank' means two or more models have exactly the same mean rank in that cut (an integer-rank coincidence; their WAPE differs). "
          "There is then no single candidate, the verdict is 'no single winner', and the tied models are never counted as separated from each other.\n")
    a("\nTwo pairs the discussion keeps returning to, in each cut (A = first model; gaps in WAPE points; wins = periods where A is lower):\n")
    a("| Cut | Pair | Wins of A | Median gap | Wilcoxon p | Bootstrap: A better / same / B better | Block: A better / same / B better |")
    a("|---|---|---|---|---|---|---|")
    for k in ("all", "no_christmas", "no_gap", "gap"):
        b = cuts[k]
        for name, p in b["key_pairs"].items():
            a(f"| {b['name']} | {name} | {p['wins_a']} of {p['n_windows']} | {pts(p['median_diff'])} | {pv(p['wilcoxon']['p'])} | "
              f"{pc(p['boot']['p_a'])} / {pc(p['boot']['p_same'])} / {pc(p['boot']['p_b'])} | {pc(p['block']['p_a'])} / {pc(p['block']['p_same'])} / {pc(p['block']['p_b'])} |")
    a("\n**Cut 4: other metrics** for the candidate of run (i) against each rival (wins of 13 and the exact Wilcoxon p only). Bias is compared as its size, ignoring the sign. "
      "RMSLE is the error on a log scale, which punishes missing small sales more than WAPE does.\n")
    om = js["other_metrics"]["rule_all7"]
    a(f"Candidate: {om['candidate']}.\n")
    a("| Rival | Bias: wins / p | MAE: wins / p | RMSLE: wins / p |")
    a("|---|---|---|---|")
    for m, v in om["vs"].items():
        a(f"| {m} | " + " | ".join(f"{v[k]['wins_candidate']} of 13 / {pv(v[k]['wilcoxon_p'])}" for k in ("Bias", "MAE", "RMSLE")) + " |")
    # ---- 6 history 2015
    h = js["history_2015"]
    a("\n## 6. Same test, history from June 2015\n")
    a("The sliding 779-day history pulls months before June 2015 (with whole months of near-zero recorded sales in some families) into every cv period, but not into the test period. "
      "So the 13 cv periods were fitted again with a history that starts on 2015-06-01, the start date of the published case study (an expanding history). "
      "The test period is unchanged. The tuned gradient boosting keeps the settings tuned under the sliding history. There is no tuned Prophet in this run.\n")
    a("Check that the history rule is the published one: WAPE over all rows of the three published periods against the published numbers.\n")
    a("| Model | Period | Here | Published | Difference |")
    a("|---|---|---|---|---|")
    for v in h["validation"]:
        a(f"| {v['model']} | {v['cutoff']} | {v['wape']:.4f} | {v['published']:.4f} | {v['wape'] - v['published']:+.4f} |")
    hc = h["cut"]
    a("\nWAPE per period, history from June 2015:\n")
    ms = hc["scores"].keys()
    a("| Period | " + " | ".join(ms) + " |")
    a("|---|" + "---|" * len(hc["scores"]))
    for i, w in enumerate(hc["windows"]):
        a(f"| {w} | " + " | ".join(f"{hc['wape_by_window'][m][i]:.4f}" for m in ms) + " |")
    a("\nSummary:\n")
    a("| Model | Mean +- SD | Median | Min | Max | Mean rank (6) | Test |")
    a("|---|---|---|---|---|---|---|")
    r6 = hc["rule_defaults_plus_gbm_tuned"]
    for m in ms:
        s = hc["scores"][m]
        a(f"| {m} | {s['mean']:.4f} +- {s['sd']:.4f} | {s['median']:.4f} | {s['min']:.4f} | {s['max']:.4f} | {r6['mean_ranks'][m]:.2f} | {s['test']:.4f} |")
    for key, tag in (("rule_defaults", f"(ii) the {N15} default forecasts"), ("rule_defaults_plus_gbm_tuned", f"(i') the {N15} defaults plus tuned gradient boosting")):
        r = hc[key]
        a(f"\n**{tag}: {r['verdict']}.** Mean rank of the candidate {r['candidate']}: {r['mean_ranks'][r['candidate']]:.2f}. DM-gate verdict: {r['verdict_dm_gate']}.\n")
        rival_table(a, r)
    a("\nTwo pairs, history from June 2015 (A = first model; gaps in WAPE points):\n")
    a("| Pair | Wins of A | Median gap | Mean of A / B | Wilcoxon p | Bootstrap: A better / same / B better | Block |")
    a("|---|---|---|---|---|---|---|")
    for name, p in hc["key_pairs"].items():
        a(f"| {name} | {p['wins_a']} of 13 | {pts(p['median_diff'])} | {p['mean_a']:.4f} / {p['mean_b']:.4f} | {pv(p['wilcoxon']['p'])} | "
          f"{pc(p['boot']['p_a'])} / {pc(p['boot']['p_same'])} / {pc(p['boot']['p_b'])} | {pc(p['block']['p_a'])} / {pc(p['block']['p_same'])} / {pc(p['block']['p_b'])} |")
    # ---- 7 same three periods
    a("\n## 7. The same three periods under both histories\n")
    a("WAPE after the young-store rule, for the three periods of the published study that are inside the cv set. (a) sliding 779-day history, (b) history from 2015-06-01.\n")
    a("| Period | Model | (a) sliding | (b) from 2015-06-01 | Difference (b - a) |")
    a("|---|---|---|---|---|")
    for w, d in js["same_three_periods"]["table"].items():
        for m, v in d.items():
            a(f"| {w} | {m} | {v['sliding']:.4f} | {v['from_2015']:.4f} | {v['from_2015'] - v['sliding']:+.4f} |")
    # ---- 8 family bootstrap
    a("\n## 8. Bootstrap by family\n")
    fb = js["family_bootstrap"]
    a("The ordinary bootstrap picks series (store x family) one by one. But the stores of one family move together (a family with a recording gap has it in every store). "
      "So this version picks whole families inside each period. It does not enter the rule. Below: the largest changes in the chance of 'A clearly better' for the pairs of the main table, and whether any verdict changes.\n")
    a(f"Largest change in a chance (series-level against family-level): {pc(fb['largest_change']['abs_change'])}, for {fb['largest_change']['pair']} "
      f"(A better {pc(fb['largest_change']['p_a_series'])} against {pc(fb['largest_change']['p_a_family'])}).\n")
    a(f"Would the family-level bootstrap change a verdict of the rule? Run (i): {'YES' if full['rule_all7']['family_bootstrap_changes_verdict'] else 'no'}. "
      f"Run (ii): {'YES' if full['rule_defaults']['family_bootstrap_changes_verdict'] else 'no'}. "
      f"Any cut or run in this file: {'YES: ' + ', '.join(fb['verdict_changes']) if fb['verdict_changes'] else 'no'}.\n")
    a("Pairs with the largest movement:\n")
    a("| Pair | A better: series / family | Same: series / family | B better: series / family |")
    a("|---|---|---|---|")
    for p in fb["top_movers"]:
        a(f"| {p['a']} vs {p['b']} | {pc(p['p_a'])} / {pc(p['p_a_family'])} | {pc(p['p_same'])} / {pc(p['p_same_family'])} | {pc(p['p_b'])} / {pc(p['p_b_family'])} |")
    # ---- 9 DM gate
    a("\n## 9. Verdict if the Diebold-Mariano test replaces the Wilcoxon test\n")
    a("Condition (2) becomes: Holm-adjusted DM p < 0.05. The DM test uses the Harvey-Leybourne-Newbold small-sample correction with h = 1 "
      "(the periods do not overlap) and a Newey-West variance with lag 1 (neighbouring periods share training history).\n")
    for key, r, tag in (("rule_all7", r7, f"(i) all {NA}"), ("rule_defaults", rd, f"(ii) {ND} defaults")):
        a(f"- {tag}: {r['verdict_dm_gate']}. " + "; ".join(f"{m} DM p {pv(v['dm_p'])}, Holm {pv(v['dm_p_holm'])}" for m, v in r["rivals"].items()) + ".")
    # ---- 10 gap splits
    a("\n## 10. Gap families at other thresholds, and PRODUCE alone\n")
    a("For each way of defining gap families, the rule is run on the families WITHOUT such months. Wins are of 13 periods.\n")
    a("| Definition | Families flagged | Sales share without them | Verdict (i) | Verdict (ii) | Prophet vs gradient boosting: means / median gap / wins / chances |")
    a("|---|---|---|---|---|---|")
    for k, g in js["gap_splits"].items():
        p = g["cut"]["key_pairs"]["Prophet vs Gradient boosting"]
        a(f"| {g['label']} | {g['n_flagged']} | {pc(g['sales_share_without'])} | {g['cut']['rule_all7']['verdict']} | {g['cut']['rule_defaults']['verdict']} | "
          f"{p['mean_a']:.4f} / {p['mean_b']:.4f}; {pts(p['median_diff'])}; {p['wins_a']}; {pc(p['boot']['p_a'])} / {pc(p['boot']['p_same'])} / {pc(p['boot']['p_b'])} |")
    a("\nFacts per flagged family (60%): the lowest month, and whether the low months are exactly zero in every store.\n")
    a("| Family | Lowest month | Share of median | Units in it | Stores selling in it | Low months (below 60%) | All low months exactly zero? |")
    a("|---|---|---|---|---|---|---|")
    for f, v in gf["per_family_facts"].items():
        a(f"| {f} | {v['lowest_month']} | {pc(v['lowest_ratio'])} | {v['lowest_month_units']:,.0f} | {v['lowest_month_stores_selling']} | {len(v['low_months'])} | {'yes' if v['all_low_months_exactly_zero'] else 'no'} |")
    # ---- 11 closed days
    cd = js["closed_days"]
    a("\n## 11. Closed store-days dropped from scoring\n")
    a("A store-day on which the store sold nothing in any of the 33 families is treated as a closure (the data records closed days as zero sales). "
      f"There are {cd['closed_store_days_cv']} such store-days in the cv periods, {cd['scored_rows_cv']:,} scored rows ({pc(cd['row_share_cv'])} of cv rows), and {cd['closed_store_days_test']} in the test period.\n")
    a("Share of each model's total absolute error (cv) that sits on those rows:\n")
    a("| Model | Share of absolute error on closed days |")
    a("|---|---|")
    for m, v in cd["abs_error_share_cv"].items():
        a(f"| {m} | {pc(v)} |")
    cc = cd["cut"]
    a("\n13-period WAPE with those rows dropped:\n")
    a(f"| Model | Mean +- SD | Median | Mean rank ({NA}) | Test |")
    a("|---|---|---|---|---|")
    for m in NAMES:
        s = cc["scores"][m]
        a(f"| {m} | {s['mean']:.4f} +- {s['sd']:.4f} | {s['median']:.4f} | {cc['rule_all7']['mean_ranks'][m]:.2f} | {s['test']:.4f} |")
    a(f"\nVerdict (i): {cc['rule_all7']['verdict']}. Verdict (ii): {cc['rule_defaults']['verdict']}.\n")
    # ---- 12 where winner does not win
    w = js["where_winner_does_not_win"]
    a("## 12. Where the winner does not win\n")
    a(f"Candidate of run (i): {w['candidate']}. Listed: every comparison (metric, rival) where it is not ahead at Holm p < 0.05 (Holm within each metric, over the {w['n_rivals']} rivals) or wins fewer than 10 of 13 periods. "
      "Bias is compared as its size. MASE is the error scaled by the error of a one-week-ago naive forecast.\n")
    a("| Metric | Rival | Wins of 13 | Wilcoxon p | Holm p | Mean candidate | Mean rival |")
    a("|---|---|---|---|---|---|---|")
    for v in w["not_ahead"]:
        a(f"| {v['metric']} | {v['rival']} | {v['wins']} | {pv(v['p'])} | {pv(v['p_holm'])} | {v['mean_candidate']:.4f} | {v['mean_rival']:.4f} |")
    a(f"\nOf {w['n_comparisons']} comparisons, {len(w['not_ahead'])} are not clearly ahead.\n")
    # ---- why, limits
    a("## 13. Why these tests and not others\n")
    a("The periods are the unit. Both models in a pair are scored on the same periods, the same days and the same series, so the data are paired. "
      "Tests that treat the two score lists as unrelated groups (a two-sample t-test, Mann-Whitney, Kolmogorov-Smirnov) throw that pairing away and lose power, so they are not used. "
      "Prophet has two extreme periods that drag its mean far above its median, so a test that works on ranks (sign test, Wilcoxon) is safer than the paired t-test; the t-test is only computed as a labelled reference, "
      "and the Shapiro-Wilk p of the gaps shows when the bell-curve assumption fails. "
      "Neighbouring periods share history, so they are not fully independent: the Diebold-Mariano test with a Newey-West variance and the block bootstrap check that this does not change the answer. "
      f"With {NA} models, many pairs could look good by luck, so the all-models Friedman test comes first and Holm corrects the p-values. "
      "Finally, a tiny gap can be statistically real and still useless in a shop, so the bootstrap uses a 2% zone of practical sameness.\n")
    a("## 14. Limits\n")
    for t in ["13 periods is few. Exact tests have a floor: with 13 periods the smallest possible two-sided Wilcoxon p is 2/8192, about 0.0002, before Holm.",
              "The periods overlap in their training history and cover one year, one country and one chain.",
              f"The two tuned models were tuned on the same 13 periods. Their cv advantage over their default versions is optimistic. That is why the rule is also run on the {ND} default models, and why the test period is reported. "
              "In the history-from-June-2015 run the tuned gradient boosting keeps settings tuned under the sliding history.",
              "The rule is post-hoc: it was written after the first table of yearly scores (evaluation13) had been seen. The 2% zone, the 2,000 draws and the seed were fixed earlier.",
              "The test period is a single period, so it can confirm or contradict but cannot decide."]:
        a(f"- {t}")
    a("\n## Checks that ran\n")
    for t in js["checks"]:
        a(f"- {t}")
    (HERE / "winner.md").write_text("\n".join(L) + "\n")


# ---------------------------------------------------------------- main
def main():
    ev.check_constants()
    bt, counts = ev.load_inputs()
    ev.check_inputs(ev.load_forecasts(), bt, counts)
    sums = ev.metric_sums(bt)
    cvc = sorted(pd.Timestamp(w) for w, c in counts.items() if c["split"] == "cv")
    check(len(cvc) == 13 and all(counts[ev.window_key(c)]["split"] == "cv" for c in cvc), "13 cv periods, none of them the test period")
    check(ZONE_REL == 0.02 and N_DRAWS == 2000 and SEED == 0, "zone 2%, 2000 draws, seed 0 (imported from evaluate13)")
    check(all(math.isclose(QCRIT[k], stats.studentized_range.ppf(0.95, k, np.inf) / math.sqrt(2), abs_tol=2e-3) for k in QCRIT), f"Nemenyi q table agrees with scipy for k={min(QCRIT)}..{max(QCRIT)}")

    full = make_ctx("All 13 cv periods", sums, counts, cvc, NAMES)
    saved = json.loads((HERE / "evaluation13.json").read_text())
    assert saved["windows"] and list(saved["cv"]) == NAMES
    for m in NAMES:
        for w, x in zip(full.windows, full.W[m]):
            assert abs(x - saved["cv"][m]["WAPE"]["windows"][w]) < TOL, (m, w, x)
        assert abs(full.test[m] - saved["test"][m]["WAPE"]) < TOL, (m, "test")
    check(True, f"13x{NA} WAPE table equals evaluation13.json (cv periods and test) within 0.0005")
    n_cmp = 0
    for key, s in saved["comparisons"]["pairs"].items():
        if s["metric"] != "WAPE":
            continue
        p = full.pair(s["a"], s["b"])["boot"]
        for k in ("p_a", "p_same", "p_b"):
            assert abs(p[k] - s[k]) < 1e-9, (key, k, p[k], s[k])
        assert all(abs(u - v) < 1e-5 for u, v in zip(p["interval90_rel_gap"], s["interval90"])), key
        n_cmp += 1
    check(n_cmp == len(ev.PAIRS), f"bootstrap chances equal the {n_cmp} saved WAPE pairs of evaluation13.json (tolerance 1e-9, same draws; interval ends within 1e-5 because the saved ones are rounded)")
    check(True, "ranks sum to k(k+1)/2 in every period; chances sum to 1; A-vs-B mirrors B-vs-A for all pairs (on every cut, for all three bootstraps)")

    # --- diagnostic only (printed, not saved): DM p-values with the old h=2 correction against the new h=1
    old_new = {}
    for key, (models, _) in RULES_ALL.items():
        mr = rank_block(full, models)["mean_rank"]
        cand = min(models, key=mr.get)
        old_new[key] = {m: (diebold_mariano(full.W[cand] - full.W[m], h=2)["p"], full.pair(cand, m)["dm"]["p"]) for m in models if m != cand}
        print("DM p old (h=2) -> new (h=1), candidate", cand, {m: (round(o, 4), round(n, 4)) for m, (o, n) in old_new[key].items()})

    gf = gap_families()
    fam = sums.index.get_level_values("family")
    cut = {"all": full}
    xm = [c for c in cvc if ev.window_key(c) != ev.CHRISTMAS_CUTOFF]
    check(len(xm) == 12, "Christmas cut keeps 12 periods")
    cut["no_christmas"] = make_ctx("Without the Christmas period (12 periods)", sums, counts, xm, NAMES,
                                   "block bootstrap treats the 12 remaining periods as a circle, so 7 Nov and 4 Jan become neighbours")
    cvmask = bt.cutoff.isin(cvc)
    tot = float(bt.sales[cvmask].sum())

    def split(flagged):
        mask = bt.family.isin(flagged)
        return float(bt.sales[cvmask & ~mask].sum() / tot), float(bt.sales[cvmask & mask].sum() / tot)

    flagged = set(gf["flagged_by_threshold"]["60%"])
    cut["no_gap"] = make_ctx(f"Families without a recording gap (threshold {int(GAP_MAIN * 100)}%)", sums[~fam.isin(flagged)], counts, cvc, NAMES)
    cut["gap"] = make_ctx(f"Families with a recording gap (threshold {int(GAP_MAIN * 100)}%)", sums[fam.isin(flagged)], counts, cvc, NAMES)
    share = dict(zip(("no_gap", "gap"), split(flagged)))
    check(abs(share["no_gap"] + share["gap"] - 1) < 1e-12, "sales shares of the two family groups sum to 1")
    check(len(flagged) > 0 and set(gf["flagged_by_threshold"]["40%"]) <= flagged <= set(gf["flagged_by_threshold"]["80%"]), "gap family lists are nested: 40% subset of 60% subset of 80%")

    # --- gap splits at 40/60/80 and PRODUCE only removed (families WITHOUT such months)
    splits = {}
    for label, key, fl in (("threshold 40%", "40", set(gf["flagged_by_threshold"]["40%"])), ("threshold 60%", "60", flagged),
                           ("threshold 80%", "80", set(gf["flagged_by_threshold"]["80%"])), ("only PRODUCE removed", "produce", {"PRODUCE"})):
        c = cut["no_gap"] if key == "60" else make_ctx(f"Families without gap families ({label})", sums[~fam.isin(fl)], counts, cvc, NAMES)
        s_no, s_gap = split(fl)
        check(abs(s_no + s_gap - 1) < 1e-12, f"gap split {label}: sales shares sum to 1")
        splits[key] = {"label": label, "flagged": sorted(fl), "n_flagged": len(fl), "sales_share_without": s_no, "sales_share_flagged": s_gap, "cut": cut_block(c)}

    # --- closed store-days
    ds = bt.groupby(["date", "store_nbr"]).sales.transform("sum")
    nfam = bt.groupby(["date", "store_nbr"]).family.transform("size")
    check(bool((nfam == 33).all()), "every kept store-day has all 33 families")
    closed = (ds == 0)
    cl_cv = closed & cvmask
    abs_share = {}
    for m, col in MODELS.items():
        e = (bt[col] - bt.sales).abs()
        abs_share[m] = float(e[cl_cv].sum() / e[cvmask].sum())
    bt_nc = bt[~closed].reset_index(drop=True)
    sums_nc = ev.metric_sums(bt_nc)
    counts_nc = ev.count_per_window(bt_nc)
    cut["no_closed"] = make_ctx("Closed store-days dropped", sums_nc, counts_nc, cvc, NAMES)
    closed_days = {"closed_store_days_cv": int(bt[cl_cv].groupby(["date", "store_nbr"]).ngroups), "closed_store_days_test": int(bt[closed & ~cvmask].groupby(["date", "store_nbr"]).ngroups),
                   "scored_rows_cv": int(cl_cv.sum()), "scored_rows_test": int((closed & ~cvmask).sum()), "row_share_cv": float(cl_cv.sum() / cvmask.sum()),
                   "abs_error_share_cv": abs_share, "definition": "store-day on which the store sold nothing in any of its 33 families", "cut": cut_block(cut["no_closed"])}
    check(closed_days["scored_rows_cv"] == 33 * closed_days["closed_store_days_cv"], "closed rows = 33 x closed store-days")

    # --- history from June 2015
    h15 = pd.read_csv(ROOT / "outputs/backtest13_h2015.csv.gz", parse_dates=["cutoff", "date"])
    meta = json.loads((ROOT / "outputs/backtest13_h2015_meta.json").read_text())
    check(h15.cutoff.nunique() == 14 and len(h15) == 698_544, "history-2015 file: 14 cutoffs, same row count")
    raw = ev.load_forecasts()
    kc = ["cutoff", "date", "store_nbr", "family"]
    check(bool((h15[kc].to_numpy() == raw[kc].to_numpy()).all()), "history-2015 file has the same keys in the same row order as backtest13.csv.gz")
    bt2 = ev.apply_young_store_rule(h15)
    counts2 = ev.count_per_window(bt2)
    with ev_models(H15_NAMES):
        sums2 = ev.metric_sums(bt2)
    ctx2 = make_ctx("History from 2015-06-01", sums2, counts2, cvc, H15_NAMES)
    for m in H15_NAMES:
        if m in ("Last week", "Weekday mean", "ETS", "Prophet", "Gradient boosting"):
            assert abs(ctx2.test[m] - full.test[m]) < 1e-12, ("test window must be the copied one", m)
    for m in ("Last week", "Weekday mean"):
        assert np.allclose(ctx2.W[m], full.W[m], atol=1e-12), "baselines do not depend on the history"
    check(True, "history-2015 file: test period and baselines equal the sliding-history file")
    h15_rules = {"rule_defaults": (H15_DEFAULTS, f"(ii) {N15} default-setting forecasts"), "rule_defaults_plus_gbm_tuned": (H15_NAMES, f"(i') the {N15} defaults plus tuned gradient boosting")}
    h15_cut = cut_block(ctx2, h15_rules)
    history_2015 = {"history_rule": meta["history_rule"], "tuned_note": meta["tuned_note"], "tuned_gbm_settings": meta["tuned_gbm_settings"], "no_tuned_prophet": True,
                    "validation": meta["validation"], "cut": h15_cut, "pairs": {k: pair_light(v) for k, v in pair_table(ctx2).items()}}
    for v in meta["validation"]:
        assert abs(v["wape"] - v["published"]) < v["tolerance"]
    check(True, f"history-2015 validation: {len(meta['validation'])} numbers equal the published per-period WAPE of prophet.json / gbm.json")
    three_t = {}
    for w in THREE_PERIODS:
        i, j = full.windows.index(w), ctx2.windows.index(w)
        three_t[w] = {m: {"sliding": float(full.W[m][i]), "from_2015": float(ctx2.W[m][j])} for m in ("Weekday mean", "Prophet", "Gradient boosting")}

    # --- family-level bootstrap summary
    movers = []
    for k, c in (("all", full), ("history_2015", ctx2)):
        for key, p in pair_table(c).items():
            q = pair_light(p)
            q["cut"] = k
            q["abs_change"] = max(abs(q["p_a"] - q["p_a_family"]), abs(q["p_same"] - q["p_same_family"]), abs(q["p_b"] - q["p_b_family"]))
            movers.append(q)
    movers.sort(key=lambda q: -q["abs_change"])
    fam_boot = {"design": "periods with replacement, then whole families with replacement inside each period; WAPE only; 2000 draws, seed 0, 2% zone",
                "pairs_main_table": {k: pair_light(v) for k, v in pair_table(full).items()}, "largest_change": {"pair": f"{movers[0]['a']} vs {movers[0]['b']} ({movers[0]['cut']})", "abs_change": movers[0]["abs_change"],
                                                                                                                 "p_a_series": movers[0]["p_a"], "p_a_family": movers[0]["p_a_family"]},
                "top_movers": movers[:8], "verdict_changes": []}

    # --- extra metrics for the candidate (wins and exact Wilcoxon only) and where the winner does not win
    obs = ev.window_scores(sums, cvc)
    mase_saved = {m: np.array([saved["cv"][m]["MASE"]["windows"][w] for w in full.windows]) for m in NAMES}
    metrics_json = json.loads((HERE / "metrics.json").read_text())
    for m in NAMES:  # metrics.json holds MASE per period too; it must agree where both have the period
        for i, w in enumerate(full.windows):
            if w in metrics_json["windows"] and m in metrics_json["windows"][w]:
                assert abs(mase_saved[m][i] - metrics_json["windows"][w][m]["MASE"]) < TOL, (m, w)
    check(True, "MASE per period of evaluation13.json agrees with metrics.json within 0.0005")
    per_metric = {k: {m: obs[(m, k)] for m in NAMES} for k in ("Bias", "MAE", "RMSLE")}
    per_metric["MASE"] = mase_saved
    res = {"rule_text": RULE_TEXT, "constants": {"zone_rel": ZONE_REL, "n_draws": N_DRAWS, "seed": SEED, "clear_min": CLEAR_MIN, "alpha": ALPHA, "block_length": BLOCK,
                                                  "hln_h": HLN_H, "nemenyi_q": QCRIT,
                                                  "dm": "Newey-West lag 1 (Bartlett weight 1/2), HLN correction with h=1 (periods do not overlap), t with n-1 df; fallback to lag 0 if variance <= 0"},
           "inputs": {"rows_raw": int(len(ev.load_forecasts())), "rows_after_young_store_rule": int(len(bt)), "cv_rows": int(cvmask.sum()),
                      "test_rows": int((~cvmask).sum()), "n_cv_windows": 13, "models": NAMES,
                      "rows_per_window": {w: c["rows"] for w, c in counts.items() if w[0] == "2"}},
           "cuts": {k: (closed_days["cut"] if k == "no_closed" else cut_block(c)) for k, c in cut.items()},
           "pairs_all": pair_table(full), "gap_families": gf, "gap_sales_share": share, "gap_flagged": sorted(flagged), "gap_splits": splits,
           "history_2015": history_2015, "same_three_periods": {"periods": THREE_PERIODS, "table": three_t,
                                                                 "note": "WAPE after the young-store rule; (sliding) = 779-day history, (from_2015) = history from 2015-06-01"},
           "family_bootstrap": fam_boot, "closed_days": closed_days}
    res["other_metrics"] = {}
    for rkey in ("rule_all7", "rule_defaults"):
        cand = res["cuts"]["all"][rkey]["candidate"]
        out = {}
        for k in ("Bias", "MAE", "RMSLE"):
            for m in res["cuts"]["all"][rkey]["models"]:
                if m == cand:
                    continue
                d = obs[(cand, k)] - obs[(m, k)]
                out.setdefault(m, {})[k] = {"wins_candidate": int((d < 0).sum()), "wilcoxon_p": float(stats.wilcoxon(d, method="exact").pvalue),
                                            "mean_candidate": float(obs[(cand, k)].mean()), "mean_rival": float(obs[(m, k)].mean())}
        res["other_metrics"][rkey] = {"candidate": cand, "note": "Bias compared as |bias| (lower is better); wins = periods where the candidate scores lower", "vs": out}
    cand = res["cuts"]["all"]["rule_all7"]["candidate"]
    rivals = [m for m in NAMES if m != cand]
    allc, bad = [], []
    for k, pm in per_metric.items():
        ps = []
        for m in rivals:
            d = pm[cand] - pm[m]
            ps.append(float(stats.wilcoxon(d, method="exact").pvalue))
        hs = holm(np.array(ps))
        for m, p, hp in zip(rivals, ps, hs):
            d = pm[cand] - pm[m]
            row = {"metric": k, "rival": m, "wins": int((d < 0).sum()), "p": p, "p_holm": float(hp), "mean_candidate": float(pm[cand].mean()), "mean_rival": float(pm[m].mean())}
            allc.append(row)
            if hp >= ALPHA or row["wins"] < 10:
                bad.append(row)
    res["where_winner_does_not_win"] = {"candidate": cand, "n_rivals": len(rivals), "metrics": list(per_metric), "n_comparisons": len(allc), "not_ahead": bad, "all_comparisons": allc,
                                        "rule": "listed if Holm-adjusted exact Wilcoxon p >= 0.05 (Holm within each metric over the rivals) or fewer than 10 wins of 13"}
    vchg = [f"{ck}:{rk}" for ck, b in res["cuts"].items() for rk in ("rule_all7", "rule_defaults") if b[rk]["family_bootstrap_changes_verdict"]]
    vchg += [f"gap_split_{ck}:{rk}" for ck, g in splits.items() for rk in ("rule_all7", "rule_defaults") if g["cut"][rk]["family_bootstrap_changes_verdict"]]
    vchg += [f"history_2015:{rk}" for rk in h15_rules if h15_cut[rk]["family_bootstrap_changes_verdict"]]
    fam_boot["verdict_changes"] = vchg
    res["checks"] = CHECKS
    res["verdicts"] = {"all7": res["cuts"]["all"]["rule_all7"]["verdict"], "defaults": res["cuts"]["all"]["rule_defaults"]["verdict"],
                       "all7_dm_gate": res["cuts"]["all"]["rule_all7"]["verdict_dm_gate"], "defaults_dm_gate": res["cuts"]["all"]["rule_defaults"]["verdict_dm_gate"],
                       "history_2015_defaults": h15_cut["rule_defaults"]["verdict"], "history_2015_defaults_plus_gbm_tuned": h15_cut["rule_defaults_plus_gbm_tuned"]["verdict"],
                       "family_bootstrap_changes_any_verdict": bool(vchg)}
    CHECKS.append("winner.json, winner.md and both charts are written from one dictionary; every number in winner.md is read back from winner.json")
    (HERE / "winner.json").write_text(json.dumps(res, indent=1, allow_nan=False))
    js = json.loads((HERE / "winner.json").read_text())
    write_charts(js)
    write_md(js)
    print(js["verdicts"])
    return res


if __name__ == "__main__":
    main()
