"""One look for every page of the project: colours, model colours, font, navigation bar and folds.

Every page builder imports this module, so a colour or a link is changed in one place.
"""

FONT = 'Inter, -apple-system, "Helvetica Neue", Arial, sans-serif'

TOKENS = {
    "bg": "#f4f3ef", "surface": "#fcfcfb", "ink": "#0b0b0b", "ink-2": "#52514e", "muted": "#8a8882",
    "line": "#e3e1da", "warm": "#eb6834", "link": "#1a66bd",
    "biz-bg": "#fbe7c2", "biz": "#d08a1c", "biz-ink": "#8a5a0c",   # managers and business teams
    "ds-bg": "#d9e7f9", "ds": "#2f6db5", "ds-ink": "#1d4f8c",      # data scientists and analysts
    "th": "#22304a", "th-ink": "#22304a",                          # table head, and the first column of a table
    "card": "#ffffff", "zebra": "#f7f6f2", "hover": "#efeee8",     # a white box on the page, every second table row, a row under the mouse
    "strong": "#b93a26", "btn": "#1a66bd", "best": "#dff3e8",
    "ds-soft": "#f5f9ff", "biz-soft": "#fff8ea",
    "stu": "#11906a", "stu-ink": "#0a6e4d", "stu-line": "#bfe3d4", "stu-bg": "#f2faf6",   # the student parts
}
# the dark theme: the same names, other values (a name left out keeps its light value)
DARK = {
    "bg": "#121211", "surface": "#1a1a19", "ink": "#f4f3ef", "ink-2": "#c3c2b7", "muted": "#8f8d86",
    "line": "#2e2d2a", "warm": "#e2703f", "link": "#7fb0ea",
    "biz-bg": "#3b2f17", "biz-ink": "#f0c36d", "ds-bg": "#1e2c40", "ds": "#6ea3e6", "ds-ink": "#a9c8f0",
    "th": "#2a3a58", "th-ink": "#a9c8f0",
    "card": "#212120", "zebra": "#1e1e1d", "hover": "#2a2927",
    "strong": "#f08a75", "btn": "#2a78d6", "best": "#1d3a2c",
    "ds-soft": "#172132", "biz-soft": "#2a2213",
    "stu": "#2fae85", "stu-ink": "#7fd4b3", "stu-line": "#2a4a3d", "stu-bg": "#16261f",
}
assert set(DARK) <= set(TOKENS)

MODEL_COLOURS = {
    "Last week": "#b9b7b0", "Weekday mean": "#75736d", "ETS": "#b7791f",
    "Prophet": "#2a78d6", "Prophet tuned": "#7fb0ea",
    "Gradient boosting": "#1baf7a", "GB tuned": "#0b7a55", "Classifier": "#c23d7a",
    "TFT": "#7b5cd6",  # temporal fusion transformer; the scoring charts draw it in the same purple. ETS is amber here (green in the scoring charts, where gradient boosting is orange), so no page shows two models in one colour
}


def css_vars():
    """The tokens and model colours as CSS variables, light and dark.
    Dark holds when the reader chose it (<html data-theme="dark">, set by the switch in the corner), or when the device asks for dark and the reader chose nothing."""
    slug = lambda s: s.lower().replace(" ", "-")
    pairs = [f"--{k}:{v}" for k, v in TOKENS.items()] + [f"--m-{slug(k)}:{v}" for k, v in MODEL_COLOURS.items()]
    return ":root{" + ";".join(pairs) + f";--font:{FONT};color-scheme:light" + "}" + dark_css(";".join(f"--{k}:{v}" for k, v in DARK.items()) + ";color-scheme:dark")


def dark_css(declarations, selector=""):
    """A CSS rule that holds in the dark theme only (see css_vars), for `selector` inside the page, or for the page itself."""
    sel = f" {selector}" if selector else ""
    return (f'@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){sel}{{{declarations}}}}}'
            f':root[data-theme="dark"]{sel}{{{declarations}}}')


# the one name of the public repository; every public address is built from it
PUBLIC_REPO = "forecast-evaluation-field-guide"
PUBLIC_PAGES = f"https://s-moha-m-kashani.github.io/{PUBLIC_REPO}/"
PUBLIC_REPO_URL = f"https://github.com/S-Moha-M-Kashani/{PUBLIC_REPO}"

# every page that carries the bar: key, label, path from the repository root, file name in the public docs/ folder
NAV = [
    ("guide", "Guide", "publication/metrics-post/guide.html", "field_guide.html"),
    ("course", "Course", "publication/metrics-post/course.html", "metrics_guide.html"),
    ("slides", "Guide slides", "publication/metrics-post/metrics_slides.html", "metrics_slides.html"),
    ("explorer13", "Test exploration", "publication/metrics-post/forecast_explorer.html", "forecast_explorer.html"),
    ("case", "Case study", "docs/case_study/case_study_slides.html", "index.html"),
    ("gbdeck", "Gradient boosting deck", "docs/case_study/extras/gradient_boosting/gradient_boosting_slides.html", "gradient_boosting_slides.html"),
    ("tftdeck", "TFT deck", "docs/case_study/extras/tft/tft_slides.html", "tft_slides.html"),
    ("series", "Model exploration", "publication/metrics-post/series_explorer.html", "series_explorer.html"),
    ("glossary", "Dictionary", "publication/metrics-post/metrics_glossary.html", "metrics_glossary.html"),
]
# the buttons of the bar, in order: the year-long study with both explorations, then the case study (a thin line stands before BAR_BREAK)
BAR = ("guide", "slides", "explorer13", "series", "case")
BAR_BREAK = "case"
# a page without a button lights the button of the page it belongs to
PARENT = {"course": "guide", "glossary": "guide", "gbdeck": "case", "tftdeck": "case"}

NAV_CSS = (
    ".pnav{display:flex;flex-wrap:wrap;gap:4px 6px;align-items:center;padding:8px 14px;background:#22304a;"
    f"font:600 13px/1.3 {FONT};position:relative;z-index:50}}"
    ".pnav a{color:#dfe6f1;text-decoration:none;padding:4px 10px;border-radius:999px;white-space:nowrap}"
    ".pnav a:hover{background:#34466a;color:#fff}.pnav a.on{background:#eb6834;color:#fff}"
    ".pnav .pn-t{color:#8fa1bd;margin-right:6px;font-weight:500}"
    ".pnav .pn-s{flex:none;width:1px;height:16px;background:#4a5d80;margin:0 4px}"
    "@media (max-width:720px){.pnav{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch}.pnav .pn-t{display:none}}"
    "@media print{.pnav,.pdock{display:none}}"
    # the corner of every page: the contact and the light / dark switch. A page moves it with --dock-right and --dock-bottom.
    ".pdock{position:fixed;right:var(--dock-right,18px);bottom:var(--dock-bottom,18px);z-index:55;display:flex;align-items:center;gap:8px;"
    "font:13px/1.25 system-ui,-apple-system,'Segoe UI',sans-serif;text-align:left}"
    ".pdock a,.pdock button{box-sizing:border-box;display:flex;align-items:center;gap:10px;height:44px;min-height:0;margin:0;border-radius:999px;border:1px solid rgba(128,128,128,.4);"
    "background:color-mix(in srgb,var(--surface,#fcfcfb) 84%,transparent);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);"
    "color:var(--ink,#0b0b0b);text-decoration:none;font:inherit;box-shadow:0 4px 14px -6px rgba(0,0,0,.35)}"
    ".pdock a{padding:0 14px 0 5px}.pdock img{width:34px;height:34px;max-width:none;margin:0;border-radius:50%;object-fit:cover;background:none}"
    ".pdock b{font-weight:600}.pdock a span span{opacity:.75}.pdock a:hover{border-color:#0a66c2}"
    ".pdock button{width:44px;min-width:0;justify-content:center;padding:0;font-size:18px;line-height:1;cursor:pointer}.pdock button:hover{border-color:var(--warm,#eb6834)}"
    "@media (max-width:900px){.pdock a>span{display:none}.pdock a{padding:0 4px}}"
)


def nav_html(current, public=False):
    """The navigation bar. Local pages link by relative path; public pages are siblings in docs/."""
    import os
    here = next(p for k, _, p, _ in NAV if k == current)
    links = []
    on = PARENT.get(current, current)
    pages = {k: (label, path, pub) for k, label, path, pub in NAV}
    for key in BAR:
        label, path, pub = pages[key]
        href = pub if public else os.path.relpath(path, os.path.dirname(here))
        if key == BAR_BREAK:
            links.append('<span class="pn-s" aria-hidden="true"></span>')
        links.append(f'<a{" class=\"on\"" if key == on else ""} href="{href}" data-nav="{key}">{label}</a>')
    return f'<nav class="pnav" aria-label="Project pages"><span class="pn-t">Forecast evaluation field guide</span>{"".join(links)}</nav>' + DOCK


# The corner of every page: the contact and the light / dark switch. It comes with the bar, so every page has the same one.
# The choice is kept under one name ("theme"), so it holds on every page; a page that is open in another tab follows at once.
# A page that draws its charts from the colours sets window.onThemeChange to draw again; a page with a <canvas> and no such function is loaded again.
CONTACT_URL = "https://www.linkedin.com/in/moha-kashani/"
CONTACT_NAME = "Dr. Moha Kashani"
CONTACT_PHOTO = "data:image/jpeg;base64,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"
DOCK = (
    '<div class="pdock">'
    '<script>try{var t=localStorage.getItem("theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t}catch(e){}</script>'
    f'<a href="{CONTACT_URL}" target="_blank" rel="noopener" title="Questions? Ask me on LinkedIn"><img src="{CONTACT_PHOTO}" alt="{CONTACT_NAME}">'
    f'<span><span>Questions? Ask me on LinkedIn</span><br><b>{CONTACT_NAME}</b></span></a>'
    '<button type="button" id="theme-switch"></button>'
    '<script>(function(){var r=document.documentElement,b=document.getElementById("theme-switch"),mq=matchMedia("(prefers-color-scheme: dark)");'
    'function dark(){return(r.dataset.theme||(mq.matches?"dark":"light"))==="dark"}'
    'function paint(){var d=dark();b.textContent=d?"\u2600":"\u263e";b.title=d?"Switch to the light theme":"Switch to the dark theme";b.setAttribute("aria-label",b.title)}'
    'function changed(){paint();if(window.onThemeChange)window.onThemeChange();else if(document.querySelector("canvas"))location.reload()}'
    'b.onclick=function(){var t=dark()?"light":"dark";r.dataset.theme=t;try{localStorage.setItem("theme",t)}catch(e){}changed()};'
    'window.addEventListener("storage",function(e){if(e.key==="theme"&&(e.newValue==="dark"||e.newValue==="light")&&e.newValue!==r.dataset.theme){r.dataset.theme=e.newValue;changed()}});'
    'mq.addEventListener("change",function(){if(!r.dataset.theme)changed()});paint()})();</script>'
    '</div><!--/pdock-->'
)


def forward_page(target):
    """A tiny page for an old address: it sends the browser to `target` and keeps the #store|family part.
    Without scripts it shows a plain link."""
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>This page has moved</title>'
            f'<script>location.replace("{target}" + location.hash)</script></head>\n'
            f'<body><p>This page has moved. <a href="{target}">Open the Model exploration page</a>.</p></body></html>\n')


# Folds: native <details>, so they work without JavaScript. The script adds the bar buttons,
# the reading level, and opens a fold when a link points inside it.
FOLD_CSS = (
    "details.fold{margin:14px 0;border:1px solid var(--line,#e3e1da);border-radius:12px;background:var(--surface,#fcfcfb)}"
    "details.fold>summary{cursor:pointer;list-style:none;padding:10px 14px;font-weight:600;border-radius:12px;display:flex;gap:8px;align-items:center}"
    "details.fold>summary::-webkit-details-marker{display:none}"
    "details.fold>summary::before{content:'＋';font-weight:700;color:#eb6834;width:1.1em}"
    "details.fold[open]>summary::before{content:'－'}"
    "details.fold>summary:hover{background:rgba(128,128,128,.1)}"
    "details.fold>summary .hint{font-weight:400;color:#8a8882;font-size:.85em;margin-left:auto}"
    "details.fold[open]>summary .hint{display:none}"
    "details.fold>.foldb{padding:2px 14px 12px}"
    "details.fold.ds{border-color:var(--ds,#2f6db5);background:var(--ds-soft,#f5f9ff)}details.fold.ds>summary{color:var(--ds-ink,#1d4f8c)}"
    "details.fold.biz{border-color:var(--biz,#d08a1c);background:var(--biz-soft,#fff8ea)}details.fold.biz>summary{color:var(--biz-ink,#8a5a0c)}"
    "body.lvl-simple details.fold.ds,body.lvl-quick details.fold.ds{display:none}"
    "@media print{details.fold>.foldb{display:block!important}details.fold:not([open])>*:not(summary){display:block}}"
)

FOLD_JS = """
(function(){
  var all=function(){return Array.prototype.slice.call(document.querySelectorAll('details.fold'))};
  var store={get:function(){try{return localStorage.getItem('readLevel')}catch(e){return null}},
             set:function(v){try{localStorage.setItem('readLevel',v)}catch(e){}}};
  function level(v){
    document.body.classList.remove('lvl-quick','lvl-simple','lvl-student','lvl-manager','lvl-all');document.body.classList.add('lvl-'+v);
    all().forEach(function(d){d.open=!d.classList.contains('ans')&&((v==='all'||v==='student')||(v==='manager'&&d.classList.contains('biz'))||d.hasAttribute('data-open')&&v!=='simple'&&v!=='quick'&&!d.classList.contains('ds'))});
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
    else level(b.getAttribute('data-fold')==='open'?(document.body.classList.contains('lvl-student')?'student':'all'):'manager');
  });
  window.addEventListener('hashchange',reveal);
  window.addEventListener('beforeprint',function(){all().forEach(function(d){d.open=true})});
  // the level: from the address (?level=quick), else the reader's last choice, else Manager; only a level this page offers
  var ok=function(v){return v&&/^\w+$/.test(v)&&document.querySelector('[data-level="'+v+'"]')?v:null};
  var old=function(v){return v==='simple'&&!ok(v)?'manager':v};   // an old link to a level that this page no longer has
  level(ok(old(new URLSearchParams(location.search).get('level')))||ok(old(store.get()))||'manager');reveal();
})();
"""
