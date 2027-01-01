"""Checks that run before a story is published: python scripts/check_stories.py. Exits with 1 if anything is wrong."""
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/check_stories.db")
os.environ.setdefault("VIGIEYE_API", "http://127.0.0.1:9")
import news_art  # noqa: E402
import news_data as n  # noqa: E402
import main  # noqa: E402,F401
import hub  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

bad = []
need = ("slug", "art", "date", "topics", "title", "seo", "dek", "points", "sources", "rel", "tool", "body")
for s in n.STORIES:
    k = s.get("slug", "?")
    bad += [f"{k}: no {x}" for x in need if not s.get(x)]
    txt = " ".join([s["title"], s["dek"], s["seo"], *s["points"], s["body"]])
    words = len(re.sub(r"<[^>]+>", " ", s["body"]).split())
    for ok, why in ((not re.search("[\u2013\u2014]", txt), "has an en or em dash"), (len(s["title"]) <= 95, "title over 95 characters"), (len(s["seo"]) <= 60, "seo title over 60"), (110 <= len(s["dek"]) <= 200, "dek should be 110 to 200 characters"),
                    (words >= 320, f"only {words} words"), (sum(1 for _, u in s["sources"] if u and u.startswith("http")) >= 1 or any(u == "/data/best-selling-drugs" for _, u in s["sources"]), "no linked primary source"),
                    (all(t in n.TOPICS for t in s["topics"]), "unknown topic"), (all(r in hub.GUIDE for r in s["rel"]), "unknown guide"), (s["tool"] in hub.TOOL, "unknown calculator"),
                    (date.fromisoformat(s["date"]) <= date.today(), "dated in the future"), (os.path.isfile(f"static/news/{k}.png"), "no share picture"), (s["art"]["tone"] in news_art.TONES, "unknown tone"), ("<table" in s["body"], "no table")):
        if not ok:
            bad.append(f"{k}: {why}")
if len({s["slug"] for s in n.STORIES}) != len(n.STORIES):
    bad.append("two stories share a slug")
if [s["date"] for s in n.STORIES] != sorted((s["date"] for s in n.STORIES), reverse=True):
    bad.append("newest story must come first")
if len(n.STORIES) > 1 and n.STORIES[0]["art"]["tone"] == n.STORIES[1]["art"]["tone"]:
    bad.append("the two newest stories have the same colour")
c = TestClient(main.app)
import stocks  # noqa: E402
for k, e in stocks.EARNINGS.items():
    if k not in stocks.BY_KEY or e["guide"] not in ("Raised", "Kept", "Cut") or re.search("[\u2013\u2014]", str(e)):
        bad.append(f"results of {k}: unknown company, forecast word or a dash")
for u in ["/", "/news", "/stocks", "/feed.xml", "/news-sitemap.xml"] + stocks.ANALYSED + [f"/news/{s['slug']}" for s in n.STORIES]:
    r = c.get(u)
    if r.status_code != 200:
        bad.append(f"{u} answers {r.status_code}")
    for h in set(re.findall(r'href="(/(?:news|guides|tools|data|calendar|filings|market-analysis)[^"#]*)', r.text if u.startswith("/news/") else "")):
        if c.get(h, follow_redirects=False).status_code != 200:
            bad.append(f"{u} links to {h}, which does not open")
print("\n".join(bad) or f"{len(n.STORIES)} stories, all checks pass")
sys.exit(bool(bad))
