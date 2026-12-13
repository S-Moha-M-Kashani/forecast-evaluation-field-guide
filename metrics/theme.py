"""One look for every page of the project: colours, model colours, font, navigation bar and folds.

Every page builder imports this module, so a colour or a link is changed in one place.
"""

FONT = 'Inter, -apple-system, "Helvetica Neue", Arial, sans-serif'

TOKENS = {
    "bg": "#f4f3ef", "surface": "#fcfcfb", "ink": "#0b0b0b", "ink-2": "#52514e", "muted": "#8a8882",
    "line": "#e3e1da", "warm": "#eb6834", "link": "#1a66bd",
    "biz-bg": "#fbe7c2", "biz": "#d08a1c", "biz-ink": "#8a5a0c",   # managers and business teams
    "ds-bg": "#d9e7f9", "ds": "#2f6db5", "ds-ink": "#1d4f8c",      # data scientists and analysts
    "th": "#22304a",
}

MODEL_COLOURS = {
    "Last week": "#b9b7b0", "Weekday mean": "#75736d", "ETS": "#7b5cd6",
    "Prophet": "#2a78d6", "Prophet tuned": "#7fb0ea",
    "Gradient boosting": "#1baf7a", "GB tuned": "#0b7a55", "Classifier": "#c23d7a",
    "TFT": "#7b5cd6",  # temporal fusion transformer, only in the series explorer (never drawn next to ETS)
}


def css_vars():
    """The tokens and model colours as CSS variables."""
    slug = lambda s: s.lower().replace(" ", "-")
    pairs = [f"--{k}:{v}" for k, v in TOKENS.items()] + [f"--m-{slug(k)}:{v}" for k, v in MODEL_COLOURS.items()]
    return ":root{" + ";".join(pairs) + f";--font:{FONT}" + "}"


# the one name of the public repository; every public address is built from it
PUBLIC_REPO = "forecast-evaluation-field-guide"
PUBLIC_PAGES = f"https://s-moha-m-kashani.github.io/{PUBLIC_REPO}/"
PUBLIC_REPO_URL = f"https://github.com/S-Moha-M-Kashani/{PUBLIC_REPO}"

# key, label, path from the repository root, file name in the public docs/ folder
NAV = [
    ("guide", "Guide", "publication/metrics-post/guide.html", "field_guide.html"),
    ("course", "Course", "publication/metrics-post/course.html", "metrics_guide.html"),
    ("slides", "Metrics slides", "publication/metrics-post/metrics_slides.html", "metrics_slides.html"),
    ("explorer13", "Forecast explorer", "publication/metrics-post/forecast_explorer.html", "forecast_explorer.html"),
    ("case", "Case study", "docs/case_study/case_study_slides.html", "index.html"),
    ("gbdeck", "Gradient boosting deck", "docs/case_study/extras/gradient_boosting/gradient_boosting_slides.html", "gradient_boosting_slides.html"),
    ("series", "Series by model", "publication/metrics-post/series_explorer.html", "series_explorer.html"),
    ("glossary", "Dictionary", "publication/metrics-post/metrics_glossary.html", "metrics_glossary.html"),
]

NAV_CSS = (
    ".pnav{display:flex;flex-wrap:wrap;gap:4px 6px;align-items:center;padding:8px 14px;background:#22304a;"
    f"font:600 13px/1.3 {FONT};position:relative;z-index:50}}"
    ".pnav a{color:#dfe6f1;text-decoration:none;padding:4px 10px;border-radius:999px;white-space:nowrap}"
    ".pnav a:hover{background:#34466a;color:#fff}.pnav a.on{background:#eb6834;color:#fff}"
    ".pnav .pn-t{color:#8fa1bd;margin-right:6px;font-weight:500}"
    "@media (max-width:720px){.pnav{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch}.pnav .pn-t{display:none}}"
    "@media print{.pnav{display:none}}"
)


def nav_html(current, public=False):
    """The navigation bar. Local pages link by relative path; public pages are siblings in docs/."""
    import os
    here = next(p for k, _, p, _ in NAV if k == current)
    links = []
    for key, label, path, pub in NAV:
        href = pub if public else os.path.relpath(path, os.path.dirname(here))
        links.append(f'<a{" class=\"on\"" if key == current else ""} href="{href}" data-nav="{key}">{label}</a>')
    return f'<nav class="pnav" aria-label="Project pages"><span class="pn-t">Forecast evaluation field guide</span>{"".join(links)}</nav>'


def forward_page(target):
    """A tiny page for an old address: it sends the browser to `target` and keeps the #store|family part.
    Without scripts it shows a plain link."""
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>This page has moved</title>'
            f'<script>location.replace("{target}" + location.hash)</script></head>\n'
            f'<body><p>This page has moved. <a href="{target}">Open the series explorer</a>.</p></body></html>\n')


# Folds: native <details>, so they work without JavaScript. The script adds the bar buttons,
# the reading level, and opens a fold when a link points inside it.
FOLD_CSS = (
    "details.fold{margin:14px 0;border:1px solid var(--line,#e3e1da);border-radius:12px;background:var(--surface,#fcfcfb)}"
    "details.fold>summary{cursor:pointer;list-style:none;padding:10px 14px;font-weight:600;border-radius:12px;display:flex;gap:8px;align-items:center}"
    "details.fold>summary::-webkit-details-marker{display:none}"
    "details.fold>summary::before{content:'＋';font-weight:700;color:#eb6834;width:1.1em}"
    "details.fold[open]>summary::before{content:'－'}"
    "details.fold>summary:hover{background:rgba(0,0,0,.04)}"
    "details.fold>summary .hint{font-weight:400;color:#8a8882;font-size:.85em;margin-left:auto}"
    "details.fold[open]>summary .hint{display:none}"
    "details.fold>.foldb{padding:2px 14px 12px}"
    "details.fold.ds{border-color:#2f6db5;background:#f5f9ff}details.fold.ds>summary{color:#1d4f8c}"
    "details.fold.biz{border-color:#d08a1c;background:#fff8ea}details.fold.biz>summary{color:#8a5a0c}"
    "body.lvl-simple details.fold.ds,body.lvl-quick details.fold.ds{display:none}"
    "@media print{details.fold>.foldb{display:block!important}details.fold:not([open])>*:not(summary){display:block}}"
)

FOLD_JS = """
(function(){
  var all=function(){return Array.prototype.slice.call(document.querySelectorAll('details.fold'))};
  var store={get:function(){try{return localStorage.getItem('readLevel')}catch(e){return null}},
             set:function(v){try{localStorage.setItem('readLevel',v)}catch(e){}}};
  function level(v){
    document.body.classList.remove('lvl-quick','lvl-simple','lvl-manager','lvl-all');document.body.classList.add('lvl-'+v);
    all().forEach(function(d){d.open=(v==='all')||(v==='manager'&&d.classList.contains('biz'))||d.hasAttribute('data-open')&&v!=='simple'&&v!=='quick'&&!d.classList.contains('ds')});
    Array.prototype.forEach.call(document.querySelectorAll('[data-level]'),function(b){b.classList.toggle('on',b.getAttribute('data-level')===v)});
    store.set(v);
  }
  function reveal(){
    var id=decodeURIComponent(location.hash.slice(1));if(!id)return;var el=document.getElementById(id);if(!el)return;
    if(el.closest('details.fold.ds'))document.body.classList.remove('lvl-simple','lvl-quick');
    for(var p=el;p;p=p.parentElement){if(p.tagName==='DETAILS')p.open=true}
    el.scrollIntoView();
  }
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('[data-level],[data-fold]');if(!b)return;
    if(b.hasAttribute('data-level'))level(b.getAttribute('data-level'));
    else level(b.getAttribute('data-fold')==='open'?'all':'manager');
  });
  window.addEventListener('hashchange',reveal);
  window.addEventListener('beforeprint',function(){all().forEach(function(d){d.open=true})});
  // the level: from the address (?level=quick), else the reader's last choice, else Manager; only a level this page offers
  var ok=function(v){return v&&/^\w+$/.test(v)&&document.querySelector('[data-level="'+v+'"]')?v:null};
  level(ok(new URLSearchParams(location.search).get('level'))||ok(store.get())||'manager');reveal();
})();
"""
