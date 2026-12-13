"""Record the short demo video for the LinkedIn post: the guide's "Read as a … in …" switch, then the forecast explorer.

    uv run --no-project --with playwright python metrics/demo_video.py

Records the live public pages (4:5, 1080x1350), opens with the feed picture and ends on a card with the address.
Writes metrics-guide-demo.mp4 beside this file. Needs ffmpeg.
"""
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

here = Path(__file__).parent
SITE = os.environ.get("DEMO_SITE", "https://s-moha-m-kashani.github.io/forecast-evaluation-field-guide/")  # a local copy of docs/ before a release
REPO = "github.com/S-Moha-M-Kashani/forecast-evaluation-field-guide"
W, H = 1080, 1350   # the video; the page is drawn at zoom 2, so it lays out like a phone but stays sharp
OUT = here / "metrics-guide-demo.mp4"
PICTURE = here / "metrics-guide-post.png"

OVERLAY = """
(() => {
  if (window.__demo) return; window.__demo = 1;
  const add = () => {
    document.body.style.zoom = 2;
    const nav = document.querySelector('.pnav'); if (nav) nav.style.display = 'none';
    const st = document.createElement('style'); st.textContent = '#author-footer{display:none!important}'; document.head.append(st);
    const c = document.createElement('div'); c.id = '__cur';
    c.style.cssText = 'position:fixed;z-index:2147483647;width:28px;height:28px;margin:-14px 0 0 -14px;border-radius:50%;'
      + 'background:rgba(51,92,255,.35);border:3px solid #335cff;pointer-events:none;left:-50px;top:-50px;transition:transform .12s';
    const k = document.createElement('div'); k.id = '__cap';
    k.style.cssText = 'position:fixed;z-index:2147483646;left:50%;bottom:56px;transform:translateX(-50%);width:max-content;max-width:940px;'
      + 'padding:20px 36px;border-radius:22px;background:rgba(20,24,36,.92);color:#fff;font:700 40px/1.25 -apple-system,Helvetica,Arial,sans-serif;'
      + 'text-align:center;pointer-events:none;opacity:0;transition:opacity .35s';
    document.documentElement.append(c, k);
    addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', () => c.style.transform = 'scale(.6)', true);
    addEventListener('mouseup', () => c.style.transform = '', true);
  };
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', add) : add();
})();
"""


def main():
    tmp = Path(tempfile.mkdtemp())
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        ctx = browser.new_context(viewport={"width": W, "height": H}, record_video_dir=str(tmp), record_video_size={"width": W, "height": H})
        ctx.add_init_script(OVERLAY)
        page = ctx.new_page()
        t0 = time.monotonic()
        mouse = [W / 2, H / 2]

        def cap(text, hold=0.0):
            page.evaluate("t => { const k = document.getElementById('__cap'); k.textContent = t; k.style.opacity = t ? 1 : 0; }", text)
            page.wait_for_timeout(int(hold * 1000))

        def move(x, y, steps=25):
            page.mouse.move(x, y, steps=steps)
            mouse[:] = [x, y]

        def point(sel, pause=0.5):
            el = (page.locator(sel) if isinstance(sel, str) else sel).first
            el.scroll_into_view_if_needed()
            b = el.bounding_box()
            move(b["x"] + min(b["width"] / 2, 120), b["y"] + b["height"] / 2)
            page.wait_for_timeout(int(pause * 1000))

        def click(sel, pause=0.9):
            point(sel, 0.35)
            page.mouse.down(); page.mouse.up()
            page.wait_for_timeout(int(pause * 1000))

        def scroll(dy, secs=2.0):
            n = max(1, int(secs * 30))
            for _ in range(n):
                page.mouse.wheel(0, dy / n)
                page.wait_for_timeout(33)

        # the guide, at the manager level in retail
        page.goto(SITE + "field_guide.html?level=manager&field=retail", wait_until="networkidle")
        page.wait_for_timeout(800)
        start = time.monotonic() - t0          # the first useful frame
        move(W / 2, 400, 1)
        cap("One guide. Read it your way.", 1.8)

        cap("① Pick how deep you read")
        click(page.locator("details.dd summary").nth(0), 0.6)
        for lv in ("quick", "simple", "manager", "all"):
            point(f'[data-level="{lv}"]', 0.45)
        click('[data-level="quick"]', 0.8)
        cap("Quick reader: the gist in five minutes")
        scroll(1000, 1.6)
        page.wait_for_timeout(400)
        scroll(-1000, 0.6)

        cap("② Pick your field")
        click(page.locator("details.dd summary").nth(1), 0.6)
        for f in ("retail", "spare_parts", "hospital", "energy"):
            point(f'[data-field="{f}"]', 0.35)
        click('[data-field="hospital"]', 0.8)
        cap("Hospitals: every example, price and word follows")
        scroll(1400, 2.0)
        page.wait_for_timeout(600)
        scroll(-1400, 0.6)

        cap("Want the maths? Open everything.")
        click(page.locator("details.dd summary").nth(0), 0.5)
        click('[data-level="all"]', 1.0)
        cap("Data scientist: every formula, test and caveat")
        scroll(3000, 3.0)
        page.wait_for_timeout(500)

        # the forecast explorer
        page.goto(SITE + "forecast_explorer.html", wait_until="networkidle")
        page.wait_for_timeout(600)
        cap("③ Pick any store and product")
        point("#store", 0.5)
        stores = page.eval_on_selector_all("#store option", "o => o.map(x => x.value)")
        page.select_option("#store", "all")
        page.wait_for_timeout(600)
        point("#family", 0.5)
        fams = page.eval_on_selector_all("#family option", "o => o.map(x => [x.value, x.textContent])")
        pick = next((v for v, t in fams if t.strip().upper() == "DAIRY"), fams[min(5, len(fams) - 1)][0])
        page.select_option("#family", pick)
        page.wait_for_timeout(700)
        cap("Three models, a whole year, against real sales")
        top = page.evaluate("() => document.getElementById('main').getBoundingClientRect().top")
        scroll(top - 420, 1.6)
        page.wait_for_timeout(1800)
        cap("Zoom into any 28-day period")
        click(page.locator("button[data-v]").filter(has_text=re.compile(r"^P7$")), 2.0)
        click(page.locator("button[data-v]").filter(has_text=re.compile(r"^Final test$")), 2.0)

        # the end card
        page.set_content(f"""<body style="margin:0;zoom:2;height:50vh;display:flex;flex-direction:column;justify-content:center;align-items:center;
          background:#fff;font-family:-apple-system,Helvetica,Arial,sans-serif;color:#1b1f2a;text-align:center;padding:0 40px">
          <div style="letter-spacing:.2em;color:#335cff;font-weight:800;font-size:14px">A FIELD GUIDE TO EVALUATING FORECASTS</div>
          <div style="font-size:40px;font-weight:800;line-height:1.1;margin:22px 0">Judge a model by<br>the decision it feeds.</div>
          <div style="font-size:19px;color:#4a5160;line-height:1.5">Four reading levels · five fields<br>Free and open on GitHub</div>
          <div style="margin-top:30px;font-size:21px;font-weight:700;color:#335cff">Link in the first comment →</div></body>""")
        page.wait_for_timeout(2800)
        end = time.monotonic() - t0
        video = page.video.path()
        ctx.close(); browser.close()

    title = tmp / "title.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", "3", "-i", str(PICTURE),
                    "-vf", f"scale={W}:{H},fps=30,format=yuv420p", "-c:v", "libx264", str(title)], check=True)
    body = tmp / "body.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-to", f"{end:.2f}", "-i", str(video),
                    "-vf", f"scale={W}:{H},fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "20", str(body)], check=True)
    (tmp / "list.txt").write_text(f"file '{title}'\nfile '{body}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"),
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(OUT)], check=True)
    shutil.rmtree(tmp)
    print(OUT, f"{end - start + 3:.1f} s")


if __name__ == "__main__":
    main()
