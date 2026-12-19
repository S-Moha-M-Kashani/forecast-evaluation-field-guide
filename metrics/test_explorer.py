"""The explorer's all-series scores must equal metrics.json (within 0.0005) and the page must stay under 30 MB.
Run from the repository root: uv run --with pytest pytest metrics/test_explorer.py"""
import copy
import json
import re
import sys
import unittest

import pandas as pd
from pathlib import Path

here = Path(__file__).parent
sys.path.insert(0, str(here))
import explorer13  # noqa: E402


class ExplorerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (explorer13.ROOT / "outputs/backtest13.csv.gz").exists():
            raise unittest.SkipTest("needs outputs/backtest13.csv.gz (see the run order)")
        cls.bt, cls.keep = bt, keep = explorer13.load()
        cls.data = explorer13.build_data(bt, keep)

    def test_totals_match_metrics_json(self):
        rows, worst, big, win = explorer13.check_against_metrics(self.data)  # raises above 0.0005
        self.assertLess(worst, explorer13.TOLERANCE)
        self.assertLess(big[0], explorer13.TOLERANCE)
        self.assertEqual(len(rows), 4)
        self.assertLess(win[0], explorer13.TOLERANCE)

    def test_windows_check_fails_when_a_period_sum_is_changed(self):
        for i, delta in [(6, 1), (0, 0.01 * self.data["series"]["all|all"]["qp"][3]["y"])]:
            bad = copy.deepcopy(self.data)
            bad["series"]["all|all"]["qp"][3]["m"]["p"][i] += delta
            with self.assertRaises(AssertionError):
                explorer13.check_against_metrics(bad)

    def test_period_blocks_add_up(self):
        t = self.data["series"]["all|all"]
        qp, q = t["qp"], t["q"][0]
        for key in ["n", "ns", "su", "sr"]:
            self.assertEqual(sum(b[key] for b in qp[:13]), q[key])
        for key in ["y", "y2", "fy"]:
            self.assertAlmostEqual(sum(b[key] for b in qp[:13]), q[key], delta=0.5)
        for k in q["m"]:
            for j in range(10):
                v = [b["m"][k][j] for b in qp[:13]]
                if v[0] is None:
                    continue
                self.assertAlmostEqual(sum(v), q["m"][k][j], delta=0.5)
        self.assertEqual(qp[13], t["q"][1])

    def test_weekly_history_of_one_series(self):
        train = explorer13.read_train()
        d = train[(train.store_nbr == 44) & (train.family == "PRODUCE")].set_index("date").sales
        hw = self.data["series"]["44|PRODUCE"]["hw"]
        start = pd.Timestamp(explorer13.HIST0)
        for i in [0, 10, 57, 110]:
            days = pd.date_range(start + pd.Timedelta(days=7 * i), periods=7)
            days = days[days <= pd.Timestamp(explorer13.HIST_END)]
            m = d.reindex(days).dropna().mean()
            self.assertAlmostEqual(hw[i], m, delta=0.5 if m >= 100 else 0.05)
        self.assertEqual(len(hw), 112)
        self.assertEqual(len(self.data["series"]["all|all"]["hw"]), 112)

    def test_range_hits_and_busy_per_period(self):
        s = self.data["series"]["44|PRODUCE"]
        x, q = s["x"], s["q"][0]
        self.assertEqual(len(x), 14)
        for k in "pgtf":
            self.assertEqual(sum(e[1][k] for e in x[:13] if e), q["m"][k][7])
        e = x[0]
        d = self.bt[(self.bt.store_nbr == 44) & (self.bt.family == "PRODUCE") & (self.bt.cutoff == self.bt.cutoff.min())].sort_values("date")
        busy = (d.level >= explorer13.MIN_LEVEL) & (d.weekday_mean > 0)
        self.assertEqual(e[0], sum(1 << j for j, b in enumerate(busy.values) if b))

    def test_k_constants_and_opened(self):
        K = self.data["K"]
        self.assertEqual(K, {"surge": explorer13.SURGE, "min_level": explorer13.MIN_LEVEL, "gain": explorer13.GAIN, "cost": explorer13.COST,
                             "hist_days": 779, "h2015": "2015-06-01", "hist0": "2014-06-02", "min_history": explorer13.MIN_HISTORY})
        self.assertEqual(len(self.data["opened"]), 54)

    def test_axis_and_series(self):
        d = self.data
        self.assertEqual(len(d["dates"]), 392)
        self.assertEqual(d["cutoffs"][0], "2016-07-20")
        self.assertEqual(d["cutoffs"][-1], "2017-07-19")
        self.assertIn("44|PRODUCE", d["series"])
        self.assertIn("all|all", d["series"])
        self.assertEqual(len(d["series"]["44|PRODUCE"]["p"]), 392)

    def test_young_store_dropped_from_totals(self):
        n = self.data["series"]["all|all"]["n"]
        self.assertEqual(n[0], 1749)
        self.assertEqual(n[-1], 1782)

    def test_packed_sums_of_one_series(self):
        d = self.bt[self.keep]
        d = d[(d.store_nbr == 44) & (d.family == "PRODUCE") & (d.cutoff < d.cutoff.max())]
        y, f = d.sales, d.p50_gbm_tuned
        busy = (d.level >= 10) & (d.weekday_mean > 0)
        surge = busy & (y >= 1.2 * d.weekday_mean)
        flag = busy & (f >= 1.2 * d.weekday_mean)
        q = self.data["series"]["44|PRODUCE"]["q"][0]
        self.assertEqual((q["n"], q["su"], q["sr"]), (len(d), surge.sum(), busy.sum()))
        e, fl, hit, cov, se = q["m"]["t"][0], q["m"]["t"][5], q["m"]["t"][6], q["m"]["t"][7], q["m"]["t"][2]
        self.assertAlmostEqual(e, (f - y).sum(), delta=0.01)
        self.assertAlmostEqual(se, ((f - y) ** 2).sum(), delta=0.01)
        self.assertEqual((fl, hit), (flag.sum(), (flag & surge).sum()))
        self.assertEqual(cov, (y.between(d.p10_gbm_tuned, d.p90_gbm_tuned) & (y > 0)).sum())
        self.assertEqual(len(q["m"]["t"]), 10)
        self.assertIsNone(q["m"]["w"][5])
        self.assertIsNone(q["m"]["h"][7])

    def test_check_fails_when_a_sum_is_changed(self):
        for i, delta in [(6, 1), (0, 0.01 * self.data["series"]["all|all"]["q"][0]["y"])]:  # hits of model t +1, then its error sum
            bad = copy.deepcopy(self.data)
            bad["series"]["all|all"]["q"][0]["m"]["t"][i] += delta
            with self.assertRaises(AssertionError):
                explorer13.check_against_metrics(bad)

    def test_slow_series_is_not_scored(self):
        slow = [k for k, v in self.data["series"].items() if v["q"][0]["sr"] == 0]
        self.assertTrue(slow)
        for k in slow:
            self.assertEqual(self.data["series"][k]["q"][0]["m"]["t"][5:7], [0, 0])
        self.assertEqual(self.data["series"]["all|all"]["q"][0]["su"], 90492)

    def test_fresh_sales(self):
        s = self.data["series"]
        self.assertEqual(s["44|AUTOMOTIVE"]["q"][0]["fy"], 0)
        self.assertGreater(s["44|PRODUCE"]["q"][0]["fy"], 0)

    def test_constants_match_sources(self):
        m = (here / "metrics.py").read_text()
        c = (here / "classify.py").read_text()
        a, b = re.search(r"^SURGE, MIN_LEVEL = ([\d.]+), (\d+)", m, re.M).groups()
        self.assertEqual((float(a), int(b)), (explorer13.SURGE, explorer13.MIN_LEVEL))
        self.assertEqual(int(re.search(r"^GAIN = (\d+)", c, re.M).group(1)), explorer13.GAIN)
        self.assertIn(explorer13.COST, json.loads(re.search(r"^COSTS = (\[[^\]]*\])", c, re.M).group(1)))
        self.assertEqual(self.data["prices"], {"gain": explorer13.GAIN, "cost": explorer13.COST})

    @staticmethod
    def page_parts():
        """GLOSS, GROUPS and RULE of the template, parsed as JSON between their // NAME-START and // NAME-END markers."""
        tpl = (here / "explorer13_template.html").read_text()
        body = lambda name: tpl.split(f"// {name}-START")[1].split(f"// {name}-END")[0].split("=", 1)[1].strip().rstrip(";")
        return tpl, json.loads(body("GLOSS")), json.loads(body("GROUPS")), json.loads(body("RULE"))

    def kt(self):
        """The constants as the page names them (the KT object of the template), from the packed DATA.K."""
        K = self.data["K"]
        return {"surge_pct": round((K["surge"] - 1) * 100), "min_level": K["min_level"], "gain": K["gain"], "cost": K["cost"], "hist_days": K["hist_days"],
                "min_history": K["min_history"], "h2015": "1 June 2015", "hist0": "2 June 2014", "h2015_days": 415, "fresh": "produce"}

    def test_every_score_is_explained(self):
        tpl, gloss, groups, rule = self.page_parts()
        self.assertEqual([len(g["all"]) for g in groups], [8, 6, 5])
        surge_line = set(groups[1]["all"]) | {"net", "gain", "cost"}  # every yes-or-no score and the money scores built on alarms
        for g in groups:
            self.assertTrue(set(g["head"]) <= set(g["all"]))
            for i in g["all"]:
                e = gloss[i]
                for field in ["name", "short", "label", "what", "calc"]:
                    self.assertTrue(e.get(field), (i, field))
                self.assertEqual(e["q"], g["id"], i)
                self.assertIn(e["fmt"], ["pct", "sgn", "eur", "int", "d1", "d3", "r2"], i)
                self.assertIn(e["dir"], ["lower", "higher", "zero", "target", "none"], i)
                self.assertEqual(e["rule"], i in surge_line, i)
                self.assertLessEqual(len(re.findall(r"[.!?](?: |$)", e["what"])), 3, i)
        for k in explorer13.COLS:
            self.assertTrue(gloss["m_" + k]["what"], k)
        self.assertTrue(gloss["l_a"]["what"])
        for part in ["Usual sales", "A surge", "An alarm", "{min_level}", "{count}", "set by hand"]:
            self.assertIn(part, rule)
        self.assertIn("days with sales", gloss["coverage"]["calc"].replace("series-days with sales", "days with sales"))  # coverage counts days with sales only
        self.assertIn("sales above 0", gloss["mape"]["calc"])  # MAPE leaves out days without sales
        for part in ["€0", "assumed, not measured", "€{gain}", "€{cost}"]:
            self.assertIn(part, gloss["net"]["calc"])

    def test_texts_take_the_constants_of_the_calculation(self):
        tpl, gloss, groups, rule = self.page_parts()
        # no number of the calculation is typed into a text: they come from DATA.K through placeholders
        for literal in ["20%", "779", "1 June 2015", "1 Jun 2015", "2 June 2014", "10 or more"]:
            self.assertNotIn(literal, tpl, literal)
        self.assertFalse(re.findall(r"€[1-9]", tpl), "a price is typed into the template")
        self.assertIn("surge_pct: Math.round((K.surge - 1) * 100)", tpl)
        self.assertIn("{min_history} days before", tpl)
        kt = self.kt()
        texts = [rule] + [e[f] for e in gloss.values() for f in ("what", "calc") if f in e]
        for t in texts:
            self.assertTrue(set(re.findall(r"\{(\w+)\}", t)) <= set(kt) | {"count"}, t)
        fill = lambda t: re.sub(r"\{(\w+)\}", lambda m: str(kt.get(m.group(1), m.group(0))), t)
        self.assertIn(f"at least {round((explorer13.SURGE - 1) * 100)}% above usual", fill(rule))
        self.assertIn(f"{explorer13.MIN_LEVEL} or more units a day", fill(rule))
        net = fill(gloss["net"]["calc"])
        self.assertTrue(net.startswith(f"€{explorer13.GAIN} × caught surges − €{explorer13.COST} × false alarms"), net)
        self.assertIn(f"{explorer13.HIST_DAYS}", fill(gloss["m_h"]["what"]))
        self.assertEqual(self.data["K"]["hist_days"], (pd.Timestamp(explorer13.HIST_END) - pd.Timestamp(explorer13.HIST0)).days + 1)

    def test_rule_numbers_of_all_series(self):
        q = self.data["series"]["all|all"]["q"][0]
        self.assertEqual((q["su"], q["sr"]), (90492, 400880))  # the rule text says "90,492 of 400,880 scored days"

    def test_exact_mean_wape_of_one_series(self):
        d = self.bt[self.keep]
        d = d[(d.store_nbr == 1) & (d.family == "BOOKS") & (d.cutoff < d.cutoff.max())]
        g = (d.p50_prophet - d.sales).abs().groupby(d.cutoff).sum() / d.sales.groupby(d.cutoff).sum()
        mean = g[d.sales.groupby(d.cutoff).sum() > 0].mean()
        self.assertAlmostEqual(self.data["series"]["1|BOOKS"]["wm"]["p"], mean, delta=explorer13.TOLERANCE)  # sums are packed rounded to 2 decimals
        self.assertNotIn("wm", self.data["series"]["all|all"])

    def test_phone_names_view_title_and_key(self):
        tpl = self.page_parts()[0]
        for full, short in [("Score per period", "Per period"), ("About the models", "Models")]:  # short tab names on a phone, full accessible name kept
            self.assertIn(f'aria-label="{full}"><span class="tfull">{full}</span><span class="tshort">{short}</span>', tpl)
        self.assertIn('"all 13 periods and the final test" : periodName(zoom)', tpl)  # the chart title names its view
        self.assertIn('short: "GB tuned"', tpl)
        for q in ["error", "yesno", "money"]:
            self.assertIn(f'<i style="background:var(--q-{q})"></i>', tpl)  # the colour key of the three questions
        self.assertIn("max-height:calc(100vh - 16px)", tpl)  # the explanation box may grow to the window height
        self.assertIn("padding:24px 16px 96px", tpl)  # room for the site's LinkedIn bubble

    def test_file_size(self):
        f = explorer13.OUT
        if f.exists():
            self.assertLess(f.stat().st_size / 1e6, explorer13.MAX_MB)

    def test_page_has_the_guide(self):
        """The guide "Find a series" (guide.py, shared with the page Model exploration), coloured by a model of this page."""
        page = explorer13.OUT.read_text()
        body = page.split("<body>")[1]
        pick = re.search(r'<div class="pick">(.*?)</div>\s*<p class="fs-line" id="fs-line">', body, re.S)   # the grey line right under the picker
        self.assertTrue(pick and re.search(r'id="next"[^>]*>→</button>\s*<button type="button" class="fs-btn" id="fs-open"', pick.group(1)))  # the button right after →
        self.assertIn('role="dialog" aria-modal="true"', body)
        self.assertIn("const GUIDE_DATA=", page)
        by = re.search(r'Colour by <select id="fs-by">(.*?)</select>', body, re.S).group(1)
        self.assertEqual(re.findall(r'<option value="(\w)">([^<]+)</option>', by), [(k, v[1]) for k, v in explorer13.MODELS.items()])
        render = page.split("function render() {")[1].split("\n}")[0]
        self.assertIn("GUIDE.update(curKey)", render)
        self.assertIn('window.GUIDE_ERR = (key, k) => summ("wape", DATA.series[key], k)', page)


if __name__ == "__main__":
    unittest.main()
