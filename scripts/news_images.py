"""Make the 1200 x 675 share picture of each story that has none yet: python scripts/news_images.py [--all]
Needs playwright with Chromium (pip install playwright; playwright install chromium)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import news_art  # noqa: E402
import news_data  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

out = os.path.join(ROOT, "static", "news")
todo = [s for s in news_data.STORIES if "--all" in sys.argv or not os.path.isfile(os.path.join(out, s["slug"] + ".png"))]
with sync_playwright() as p:
    b = p.chromium.launch()
    g = b.new_page(viewport={"width": 1200, "height": 675})
    for s in todo:
        tmp = os.path.join(out, "_tmp.html")
        with open(tmp, "w") as f:
            f.write('<meta charset="utf-8"><style>@font-face{font-family:SG;src:url(../fonts/schibsted.woff2);font-weight:400 900}body{margin:0;--sans:SG,Arial}svg{display:block}</style>' + news_art.art(s).replace("<svg ", '<svg width="1200" height="675" ', 1))
        g.goto("file://" + tmp)
        g.wait_for_timeout(300)
        g.screenshot(path=os.path.join(out, s["slug"] + ".png"))
        os.remove(tmp)
        print("made", s["slug"])
    b.close()
