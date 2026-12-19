"""The guide "Find a series", shared by the page Model exploration and the Test exploration, so the two cannot drift apart.

css()              the styles; colours only from theme.css_vars(), so dark mode works
html(page, models) {"button": the button for the end of the picker, "line": the grey line under it, "pop": the pop-up}
js(page)           the script: window.GUIDE = { update(key), open(), close() }
fill(text, page, models)  puts all of it into a page template (placeholders GUIDE_CSS, GUIDE_BUTTON, GUIDE_LINE, GUIDE_POP, GUIDE_JS)

The page gives the guide one hook, window.GUIDE_ERR: (key) => the error of a series under the model shown (Model exploration),
or (key, model) => its error under the model picked in "Colour by" (Test exploration); null = no error, undefined = still loading.
The page calls GUIDE.update(key) at the end of each redraw. To open a series the guide sets the two drop-down lists and
sends a change event on the family list, which both pages already follow.
The data (outputs/guide.json) is written by guide_data.py.
"""
import html as _html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "outputs/guide.json"
WHAT = {"series": "error in the final test (WAPE)", "explorer": "error, mean of the 13 periods (WAPE)"}

CSS = """
.pick .fs-btn { display: inline-flex; align-items: center; gap: 6px; padding: 8px 14px; border: 1px solid var(--btn); border-radius: 10px;
  background: var(--surface); color: var(--link); font: 600 14px var(--font); cursor: pointer; }
.pick .fs-btn:hover { background: var(--ds-soft); }
.fs-line { margin: -6px 0 14px; font-size: 13px; line-height: 1.5; color: var(--ink-2); }
.fs-line b { color: var(--ink); font-weight: 600; }
.fs-dot { color: var(--muted); margin: 0 3px; }
html.fs-lock { overflow: hidden; }
.fs-back { position: fixed; inset: 0; z-index: 100; display: flex; align-items: flex-start; justify-content: center; padding: 32px 16px;
  overflow: auto; background: color-mix(in srgb, var(--th) 60%, transparent); }
.fs-back[hidden] { display: none; }
.fs-pop { width: min(1120px, 100%); box-sizing: border-box; display: flex; flex-direction: column; gap: 12px; padding: 20px 24px;
  background: var(--card); color: var(--ink); border-radius: 16px; box-shadow: 0 24px 60px color-mix(in srgb, var(--th) 45%, transparent); font-family: var(--font); }
.fs-pop:focus { outline: none; }
.fs-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.fs-head h2 { margin: 0; font-size: 18px; color: var(--ink); }
.fs-sub, .fs-hint, .fs-why { font-size: 13px; color: var(--ink-2); margin: 0; }
.fs-why { min-height: 1.5em; }
.fs-x { margin-left: auto; width: 40px; height: 40px; border: 1px solid var(--line); border-radius: 8px; background: var(--surface); color: var(--ink); font-size: 20px; cursor: pointer; }
.fs-picks { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.fs-picks b { font-size: 13px; color: var(--biz-ink); margin-right: 2px; }
.fs-pick { height: 34px; padding: 0 14px; border: 1px solid var(--line); border-radius: 999px; background: var(--surface); color: var(--ink); font: 500 13px var(--font); cursor: pointer; }
.fs-pick:hover, .fs-pick:focus-visible { border-color: var(--btn); background: var(--ds-soft); }
.fs-filters { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 10px 12px; padding: 12px 14px; background: var(--bg); border-radius: 10px; }
.fs-filters label, .fs-by { display: flex; flex-direction: column; gap: 3px; font-size: 11px; font-weight: 600; color: var(--ink-2); }
.fs-filters select, .fs-by select { height: 36px; min-width: 120px; padding: 0 8px; border: 1px solid var(--line); border-radius: 8px; background: var(--surface); color: var(--ink); font: 14px var(--font); }
.fs-clear { height: 36px; padding: 0 6px; border: 0; background: none; color: var(--link); font: 600 13px var(--font); cursor: pointer; }
.fs-count { margin-left: auto; align-self: center; font-size: 13px; color: var(--ink-2); }
.fs-count b { color: var(--ink); }
.fs-mapbox { overflow-x: auto; padding: 4px 2px 6px; }
.fs-axis { font-size: 11px; color: var(--ink-2); margin-bottom: 4px; }
.fs-map { display: grid; grid-template-columns: repeat(54, 14px) max-content; grid-auto-rows: 14px; gap: 2px; width: max-content; }
.fs-sq { width: 14px; height: 14px; padding: 0; border: 0; border-radius: 2px; cursor: pointer; background: var(--line); }
.fs-sq.q0, .fs-legend .q0 { background: color-mix(in srgb, var(--ds) 35%, var(--card)); }
.fs-sq.q1, .fs-legend .q1 { background: var(--ds); }
.fs-sq.q2, .fs-legend .q2 { background: var(--biz); }
.fs-sq.q3, .fs-legend .q3 { background: var(--strong); }
.fs-sq.none, .fs-legend .none { background: transparent; box-shadow: inset 0 0 0 1px var(--muted); }
.fs-sq.out { opacity: .12; }
.fs-sq.on { outline: 2px solid var(--ink); outline-offset: 1px; position: relative; z-index: 1; }
.fs-sq:focus-visible { outline: 2px solid var(--link); outline-offset: 1px; position: relative; z-index: 2; }
.fs-map.wait .fs-sq { background: var(--line); box-shadow: none; }
.fs-fam { padding-left: 8px; font-size: 10px; line-height: 14px; white-space: nowrap; color: var(--muted); opacity: .55; }
.fs-fam.on { color: var(--ink); opacity: 1; font-weight: 700; }
.fs-row { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 10px 16px; }
.fs-legend { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; font-size: 12px; color: var(--ink-2); }
.fs-legend i { display: inline-block; width: 16px; height: 10px; border-radius: 2px; margin-right: 4px; vertical-align: -1px; }
.fs-info { display: flex; flex-wrap: wrap; align-items: center; gap: 14px 20px; min-height: 64px; padding: 14px 18px;
  background: var(--ds-soft); border: 1px solid var(--ds-bg); border-radius: 12px; font-size: 13px; color: var(--ink-2); }
.fs-info .col { display: flex; flex-direction: column; gap: 3px; min-width: 220px; }
.fs-info .k { font-size: 11px; font-weight: 700; letter-spacing: .06em; color: var(--ds-ink); }
.fs-info .big { font-size: 16px; font-weight: 700; color: var(--ink); }
.fs-info .m { color: var(--ds-ink); }
.fs-go { margin-left: auto; height: 44px; padding: 0 18px; border: 0; border-radius: 8px; background: var(--link); color: var(--card); font: 600 14px var(--font); cursor: pointer; }
@media (max-width: 600px) {
  .fs-back { padding: 0; }
  .fs-pop { min-height: 100%; border-radius: 0; padding: 16px; }
  .fs-filters label { flex: 1 1 40%; }
  .fs-filters select { min-width: 0; width: 100%; }
  .fs-go { margin-left: 0; }
}
"""

ICON = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
        '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>'
        '<rect x="14" y="14" width="7" height="7"/></svg>')
FILTERS = [("city", "City"), ("type", "Store type"), ("cluster", "Cluster"), ("group", "Product group"), ("size", "Sales size")]


def css():
    return CSS


def html(page, models=None):
    """The three pieces of markup. `models` ({key: name}) gives the "Colour by" choice of the Test exploration."""
    assert page in WHAT and (models is None) == (page == "series")
    by = ""
    if models:
        options = "".join(f'<option value="{k}">{_html.escape(name)}</option>' for k, name in models.items())
        by = f'<label class="fs-by">Colour by <select id="fs-by">{options}</select></label>'
    filters = "".join(f'<label>{text} <select id="fs-f-{name}"></select></label>' for name, text in FILTERS)
    pop = f"""<div class="fs-back" id="fs-back" hidden>
<div class="fs-pop" id="fs-pop" role="dialog" aria-modal="true" aria-labelledby="fs-title" tabindex="-1">
  <div class="fs-head"><h2 id="fs-title">Find a series</h2><span class="fs-sub">54 stores × 33 product families = 1,782 series</span>
    <button type="button" class="fs-x" id="fs-x" aria-label="close">×</button></div>
  <div class="fs-picks" id="fs-picks"><b>Start here:</b></div>
  <p class="fs-why" id="fs-why" aria-live="polite"></p>
  <div class="fs-filters">{filters}<button type="button" class="fs-clear" id="fs-clear">Clear filters</button><span class="fs-count" id="fs-count"></span></div>
  <p class="fs-hint">Colour = forecast error. Point at a square for its name; click it to see the store and product below. On the map the arrow keys move.</p>
  <div class="fs-mapbox"><div class="fs-axis">54 stores → · 33 product families ↓</div><div class="fs-map" id="fs-map" role="group" aria-label="Map of all series"></div></div>
  <div class="fs-row"><div class="fs-legend" id="fs-legend"></div>{by}</div>
  <div class="fs-info" id="fs-info"></div>
</div>
</div>"""
    return {
        "button": f'<button type="button" class="fs-btn" id="fs-open" aria-haspopup="dialog" aria-expanded="false" aria-controls="fs-pop">{ICON}Find a series</button>',
        "line": '<p class="fs-line" id="fs-line"></p>',
        "pop": pop,
    }


JS = r"""
(() => {
const G = GUIDE_DATA, WHAT = "%WHAT%";
const el = id => document.getElementById(id);
const FAMS = G.families, NS = 54, NF = FAMS.length, N = NS * NF;
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const fmt = n => n.toLocaleString("en-US");
const lower = s => s[0].toLowerCase() + s.slice(1);
const DOT = '<span class="fs-dot">·</span>';
const btn = el("fs-open"), back = el("fs-back"), pop = el("fs-pop"), map = el("fs-map"), by = el("fs-by");
let cur = "all|all", sel = null, at = [0, 0], cells = null, labels = null, shown = false;

// ---- the words ----
const avg = (r, c) => G.avg[FAMS[r]][c], rank = (r, c) => G.rank[FAMS[r]][c];
function sizeOf(r, c) {
  const a = avg(r, c), k = rank(r, c);
  return a < 1 ? "none" : k <= N * 0.1 ? "top" : k > N * 0.75 ? "bottom" : "middle";
}
function sizeWords(r, c) {
  const k = rank(r, c), steps = [1, 2, 5, 10, 25, 50];
  if (avg(r, c) < 1) return "almost no sales";
  for (const p of steps) if (k <= N * p / 100) return `top ${p}% by sales`;
  for (const p of steps) if (N + 1 - k <= N * p / 100) return `bottom ${p}% by sales`;
  return "";
}
const storeWords = s => { const st = G.stores[s]; return `Store ${s} in ${esc(st[0])}, type ${esc(st[2])}`; };
const famWords = f => `<b>${esc(f)}</b>: ${esc(lower(G.meaning[f]))}`;
function line(key) {
  const [s, f] = key.split("|");
  if (s === "all" && f === "all") return `All ${fmt(N)} series added up ${DOT} ${NS} stores × ${NF} product families`;
  if (!G.stores[s] && s !== "all" || !G.meaning[f] && f !== "all") return "";
  if (f === "all") return `${storeWords(s)} ${DOT} all ${NF} product families added up`;
  if (s === "all") return `${famWords(f)} ${DOT} all ${NS} stores added up`;
  return `${storeWords(s)} ${DOT} ${famWords(f)} ${DOT} ${sizeWords(FAMS.indexOf(f), +s - 1)}`;
}

// ---- the map ----
const keyOf = (r, c) => `${c + 1}|${FAMS[r]}`;
function build() {
  const frag = document.createDocumentFragment();
  cells = []; labels = [];
  FAMS.forEach((f, r) => {
    for (let c = 0; c < NS; c++) {
      const b = document.createElement("button");
      b.type = "button"; b.className = "fs-sq"; b.tabIndex = -1; b.dataset.r = r; b.dataset.c = c;
      b.title = `Store ${c + 1} · ${f}`; b.setAttribute("aria-label", b.title);
      frag.append(b); cells.push(b);
    }
    const lab = document.createElement("span");
    lab.className = "fs-fam"; lab.textContent = f; lab.setAttribute("aria-hidden", "true");
    frag.append(lab); labels.push(lab);
  });
  map.append(frag);
  map.onclick = e => { const b = e.target.closest(".fs-sq"); if (b) choose(+b.dataset.r, +b.dataset.c); };
  map.onkeydown = e => {
    const d = { ArrowRight: [0, 1], ArrowLeft: [0, -1], ArrowDown: [1, 0], ArrowUp: [-1, 0] }[e.key];
    if (!d) return;
    e.preventDefault();
    choose(Math.min(NF - 1, Math.max(0, at[0] + d[0])), Math.min(NS - 1, Math.max(0, at[1] + d[1])), true);
  };
  // the picks and the filters
  G.picks.forEach(p => {
    const b = document.createElement("button");
    b.type = "button"; b.className = "fs-pick"; b.textContent = p.name; b.title = p.why;
    b.onmouseenter = b.onfocus = () => { el("fs-why").textContent = p.why; };
    b.onclick = () => go(p.key);
    el("fs-picks").append(b);
  });
  el("fs-why").textContent = "Six series worth a look, each for a different reason: point at one to see why.";
  const st = Object.values(G.stores), uniq = (xs, num) => [...new Set(xs)].sort((a, b) => num ? a - b : a.localeCompare(b));
  const opts = { city: uniq(st.map(x => x[0])), type: uniq(st.map(x => x[2])), cluster: uniq(st.map(x => x[3]), true),
                 group: ["Fresh food", "Other products"], size: ["Top 10%", "Middle", "Bottom 25%", "Almost no sales"] };
  for (const [name, list] of Object.entries(opts)) {
    const s = el("fs-f-" + name);
    s.add(new Option("All", ""));
    list.forEach((v, i) => s.add(new Option(v, name === "size" ? ["top", "middle", "bottom", "none"][i] : v)));
    s.onchange = filter;
  }
  el("fs-clear").onclick = () => { Object.keys(opts).forEach(n => { el("fs-f-" + n).value = ""; }); filter(); };
  if (by) by.onchange = paint;
}

function filter() {
  const f = n => el("fs-f-" + n).value, city = f("city"), type = f("type"), cluster = f("cluster"), group = f("group"), size = f("size");
  let n = 0;
  cells.forEach((b, i) => {
    const r = Math.floor(i / NS), c = i % NS, st = G.stores[c + 1], fresh = G.fresh.includes(FAMS[r]);
    const keep = (!city || st[0] === city) && (!type || st[2] === type) && (!cluster || st[3] === cluster)
      && (!group || (group === "Fresh food") === fresh) && (!size || sizeOf(r, c) === size);
    b.classList.toggle("out", !keep); n += keep;
  });
  el("fs-count").innerHTML = `Showing <b>${fmt(n)}</b> of ${fmt(N)}`;
}

// the colours: four steps, the quartiles of the errors shown
const pct = v => (100 * v).toFixed(v < 0.1 ? 1 : 0) + "%";
function paint() {
  if (!cells) return;
  const hook = window.GUIDE_ERR, errs = [];
  let waiting = !hook;
  for (let i = 0; i < N && !waiting; i++) {
    const v = by ? hook(keyOf(Math.floor(i / NS), i % NS), by.value) : hook(keyOf(Math.floor(i / NS), i % NS));
    if (v === undefined) waiting = true;
    errs.push(v != null && isFinite(v) ? v : null);
  }
  map.classList.toggle("wait", waiting);
  const name = by ? by.selectedOptions[0].text : hook && hook.model ? hook.model() : "";
  if (waiting) { el("fs-legend").textContent = `Loading the data of ${name || "the model"}…`; return; }
  const vals = errs.filter(v => v != null).sort((a, b) => a - b), q = p => vals[Math.floor(p * (vals.length - 1))];
  const cut = vals.length ? [q(0.25), q(0.5), q(0.75)] : [];
  const step = v => v == null ? "none" : "q" + (v <= cut[0] ? 0 : v <= cut[1] ? 1 : v <= cut[2] ? 2 : 3);
  cells.forEach((b, i) => { b.classList.remove("q0", "q1", "q2", "q3", "none"); b.classList.add(step(errs[i])); });
  const edges = vals.length ? [vals[0], ...cut, vals.at(-1)] : [];
  el("fs-legend").innerHTML = `<span>Colour = ${WHAT} of <b>${esc(name)}</b>, low to high:</span>`
    + [0, 1, 2, 3].map(k => `<span><i class="q${k}"></i>${edges.length ? pct(edges[k]) + "–" + pct(edges[k + 1]) : ""}</span>`).join("")
    + `<span><i class="none"></i>no error (nothing sold in the scored days)</span>`;
}

// ---- the chosen square and its details ----
function choose(r, c, fromKeys) {
  if (sel) { cells[sel[0] * NS + sel[1]].classList.remove("on"); labels[sel[0]].classList.remove("on"); }
  cells[at[0] * NS + at[1]].tabIndex = -1;
  sel = at = [r, c];
  const b = cells[r * NS + c];
  b.classList.add("on"); labels[r].classList.add("on"); b.tabIndex = 0;
  if (fromKeys) b.focus();
  info();
}
function info() {
  if (!sel) { el("fs-info").innerHTML = "Click a square to see its store and product family here."; return; }
  const [r, c] = sel, s = c + 1, st = G.stores[s], f = FAMS[r];
  el("fs-info").innerHTML = `<div class="col"><span class="k">STORE ${s}</span><span class="big">${esc(st[0])}, ${esc(st[1])}</span>`
    + `<span>Store type ${esc(st[2])} · cluster ${esc(st[3])}</span></div>`
    + `<div class="col"><span class="k">PRODUCT FAMILY</span><span><span class="big">${esc(f)}</span> <span class="m">${esc(G.meaning[f])}</span></span>`
    + `<span>${fmt(avg(r, c))} units a day on average (last 12 months) · rank ${fmt(rank(r, c))} of ${fmt(N)} by sales</span></div>`
    + `<button type="button" class="fs-go" id="fs-go">Open this series →</button>`;
  el("fs-go").onclick = () => go(keyOf(r, c));
}

// ---- open a series on the page: the page follows its own drop-down lists ----
function go(key) {
  const [s, f] = key.split("|");
  close();
  el("store").value = s; el("family").value = f;
  el("family").dispatchEvent(new Event("change"));
}

// ---- open and close ----
function open() {
  if (!cells) build(), filter();
  shown = true; back.hidden = false; btn.setAttribute("aria-expanded", "true");
  document.documentElement.classList.add("fs-lock");
  const [s, f] = cur.split("|"), r = FAMS.indexOf(f);
  if (s !== "all" && r >= 0) choose(r, +s - 1);
  else { if (sel) { cells[sel[0] * NS + sel[1]].classList.remove("on"); labels[sel[0]].classList.remove("on"); } sel = null; cells[at[0] * NS + at[1]].tabIndex = 0; info(); }
  paint();
  pop.focus();
}
function close() {
  if (!shown) return;
  shown = false; back.hidden = true; btn.setAttribute("aria-expanded", "false");
  document.documentElement.classList.remove("fs-lock");
  btn.focus();
}
function update(key) {
  cur = key;
  el("fs-line").innerHTML = line(key);
  if (shown) paint();
}
btn.onclick = () => shown ? close() : open();
el("fs-x").onclick = close;
back.onclick = e => { if (e.target === back) close(); };
document.addEventListener("keydown", e => {
  if (!shown) return;
  if (e.key === "Escape") { e.preventDefault(); close(); return; }
  if (e.key !== "Tab") return;   // keep the focus inside the pop-up
  const list = [...pop.querySelectorAll('button:not([tabindex="-1"]), select')].filter(x => x.offsetParent);
  const first = list[0], last = list.at(-1);
  if (e.shiftKey && (document.activeElement === first || document.activeElement === pop)) { e.preventDefault(); last.focus(); }
  else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
});
window.GUIDE = { update, open, close };
})();
"""


def js(page):
    assert page in WHAT
    return JS.replace("%WHAT%", WHAT[page])


def fill(text, page, models=None):
    """Put the guide into a page template: its styles, button, line, pop-up, and its script with the data inside."""
    parts = html(page, models)
    script = "const GUIDE_DATA=" + DATA.read_text().strip() + ";" + js(page)
    for name, value in (("GUIDE_BUTTON", parts["button"]), ("GUIDE_LINE", parts["line"]), ("GUIDE_POP", parts["pop"])):
        assert text.count(f"<!--__{name}__-->") == 1, name
        text = text.replace(f"<!--__{name}__-->", value)
    for name, value in (("GUIDE_CSS", css()), ("GUIDE_JS", script)):
        assert text.count(f"/*__{name}__*/") == 1, name
        text = text.replace(f"/*__{name}__*/", value)
    return text
