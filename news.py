"""CompePharma newsroom: front page, story pages, topic pages, RSS and the Google News sitemap.
Stories are in news_data.py. The newswire is the live list of official filings (hub._filings); it links to the originals."""
from __future__ import annotations

import html as _html
import os
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response

import business as _b
import hub as _h
import news_art
from news_data import STORIES, STORY, TOPICS
from portal import BASE, EDITOR, EDITOR_URL, _e, _fmt, _page

router = APIRouter()
_HERE = os.path.dirname(os.path.abspath(__file__))
# our topics -> topics of the live feed
WIRE = {"markets": ("earnings",), "pricing": ("pricing",), "launches": ("launches",), "deals": ("deals", "financing"), "legal": ("legal",)}
NEW_DAYS = 3


def _when(s) -> str:
    d = date.fromisoformat(s["date"])
    return f'<time datetime="{s["date"]}">{d.day} {d.strftime("%B %Y")}</time>'


def _card(s, cls="", h="h3", dek=True) -> str:
    d = " dk" if news_art.dark(s) else ""
    return (f'<article class="st {cls}{d}" style="--tone:{news_art.tone(s)}"><a href="/news/{s["slug"]}"><div class="pic">{news_art.art(s)}</div><div class="tx"><span class="tp">{_e(TOPICS[s["topics"][0]])}</span>'
            f'<{h}>{_e(s["title"])}</{h}>{f"<p>{_e(s["dek"])}</p>" if dek else ""}</div></a></article>')


def _wire(n: int, beats=()) -> list:
    rows = [i for i in _h._filings(400) if not beats or i.get("beat") in beats]
    best = sorted(rows[:max(60, n * 5)], key=lambda i: -(i.get("score") or 0))[:n]
    return sorted(best, key=lambda i: i.get("date") or "", reverse=True)


def _wire_html(rows) -> str:
    return "".join(f'<li><a href="{_e(i["source_url"])}" target="_blank" rel="noopener">{_e(i["title"])}</a><span>{_e(_fmt(i.get("date", "")))}, {_e(i.get("publisher"))}</span></li>' for i in rows)


def _blister(weeks: int = 6) -> str:
    """The next weeks as a blister pack. Every date in the live feed is a tablet."""
    t = date.today()
    start = t - timedelta(days=t.weekday())
    end = start + timedelta(days=weeks * 7)
    by: dict[str, list] = {}
    for i in _h._dates(60):
        by.setdefault(i["date"][:10], []).append(i)
    days = [start + timedelta(days=n) for n in range(weeks * 7)]
    wells = ""
    for d in days:
        k, lab = d.isoformat(), f'{d.day}<small>{d.strftime("%b")}</small>' if d.day == 1 or d == start else f"{d.day}"
        if k in by:
            x = by[k][0]
            wells += f'<a class="wl on" data-day="{k}" href="{_e(x.get("url"))}" aria-label="{d.day} {d.strftime("%B")}: {_e(x.get("title"))}"><i>{lab}</i></a>'
        else:
            wells += f'<span class="wl{" past" if d < t else ""}{" now" if d == t else ""}"><i>{lab}</i></span>'
    rows = [(k, x) for k in sorted(by) if k < end.isoformat() for x in by[k]][:7]
    if not rows:
        return ""
    li = ""
    for k, x in rows:
        d = date.fromisoformat(k)
        li += (f'<li data-day="{k}"><a href="{_e(x.get("url"))}"><b>{d.day} {d.strftime("%b")}</b><span>{_e(x.get("title"))}<small>{"FDA decision due" if "PDUFA" in str(x.get("label")) else "Expert meeting"}</small></span></a></li>')
    heads = "".join(f"<em>{w}</em>" for w in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"))
    return f"""<section class="bl"><div class="wrap blg"><div><h2>The next six weeks at the FDA</h2><p>Each tablet is a day with a decision or a meeting that a company or the FDA has announced.</p><ol class="bll">{li}</ol><a class="b1" href="/calendar">See the full calendar</a></div>
<div class="foil"><div class="fh">{heads}</div><div class="wells">{wells}</div><p>From {start.day} {start.strftime("%B")} to {(end - timedelta(days=1)).day} {(end - timedelta(days=1)).strftime("%B %Y")}</p></div></div></section>"""


def _sell() -> str:
    """The paid product, on the front page and under each story."""
    return f"""<section class="offr"><div class="wrap offg">
<div class="stage" aria-hidden="true"><div class="box3"><div class="bf bfr"><span class="bw">Compe<b>Pharma</b></span><strong>Your<br>medicine</strong><u>Five-year market analysis</u><i class="cap"></i><small>1 report and 1 Excel model</small></div><div class="bf sd"><span>Your medicine</span></div><div class="bf tp3"></div></div></div>
<div><h2>A market report, in the right dose</h2>
<p class="sl">Choose any medicine in our EU and US catalogue. We model its sales for five years in a low, base and high case, and give you the Excel file, so your team can change every assumption.</p>
<dl class="dose"><div><dt>One medicine</dt><dd><b>{_b.PRICE_STANDARD}</b><span>Ready in {_b.DELIVERY_STANDARD}</span></dd></div><div><dt>Five medicines</dt><dd><b>{_b.PRICE_PACK}</b><span>Ready in 10 business days</span></dd></div><div><dt>Your own question</dt><dd><b>{_b.PRICE_CUSTOM}</b><span>Scoped with you first</span></dd></div></dl>
<p class="acts"><a class="b1 wh" href="/market-analysis#catalogue">Find your medicine</a><a class="b3" href="/market-analysis/top-100-drugs">Read a free report first</a></p></div></div></section>"""


def _signup(src: str) -> str:
    return (f'<form method="post" action="/newsletter/subscribe" class="nlx"><input type="hidden" name="src" value="{src}">'
            f'<input type="email" name="email" required placeholder="Your work email" aria-label="Your work email"><button class="b1" type="submit">Sign up free</button></form>')


AREAS = [("", "All"), ("cancer", "Cancer"), ("immune", "Immune system"), ("metabolic", "Diabetes, obesity"), ("heart", "Heart, kidney"), ("brain", "Brain"), ("infection", "Infection"), ("lungs", "Lungs"), ("other", "Other")]


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    lead = STORIES[0]
    wire = _wire(8)
    chips = "".join(f'<button type="button" data-area="{k}" aria-pressed="{"false" if k else "true"}"{f" class={chr(34)}a-{k}{chr(34)}" if k else ""}>{_e(v)}</button>' for k, v in AREAS)
    g = [_h.GUIDE[k] for k in ("eu-data-exclusivity-new-rules", "licensing-deals-biobucks", "chance-of-approval-by-phase", "biotech-cash-runway", "pipe-atm-registered-direct")]
    tools = "".join(f'<li><a href="/tools/{t["slug"]}">{_e(t["q"])}</a></li>' for t in _h.TOOLS if t["calc"] != "runway")
    body = f"""<main class="hub fp">
<section class="cabs"><canvas id="cab" tabindex="0" role="img" aria-label="The 100 best-selling medicines as tablets. The larger the tablet, the higher the sales. Use the arrow keys to go through them, or open the database for a table."></canvas>
<div class="wrap cabw"><div class="ht" data-solid><h1>The business of medicines, pill by pill</h1><p>These are the 100 best-selling medicines in the world. The bigger the tablet, the bigger the sales. Pick one up.</p></div>
<div class="ro" id="ro" data-solid aria-live="polite"><div class="ro1"><i></i><div><b id="ro-n">Keytruda</b><span id="ro-c">pembrolizumab, Merck &amp; Co</span></div></div><div class="ro2"><strong id="ro-v">$31.7bn</strong><span id="ro-y">sales in 2025, as reported</span></div><p><span id="ro-d">Up 7% on 2024</span><span id="ro-l">US protection ends about 2029</span></p></div></div>
<div class="cabc"><div class="wrap"><div class="chips" role="group" aria-label="Show one area of medicine">{chips}</div><label class="yr"><span>Year <output id="cab-o" for="cab-y">2025, as reported</output></span><input id="cab-y" type="range" min="2025" max="2031" step="1" value="2025"></label><a class="dbl" href="{_h.DATA_PATH}">Open the database</a></div></div></section>
<section class="wrap nws"><div class="nh"><h2>Today in the business of medicines</h2><a class="all" href="/news">All news</a></div>{_card(lead, "lead", "h3")}
<div class="duo">{"".join(_card(s, "big") for s in STORIES[1:3])}</div><div class="trio">{"".join(_card(s, "std", dek=False) for s in STORIES[3:6])}</div></section>
<section class="wrap wr"><div><h2>Newswire</h2><p>New filings from companies and regulators. Each line opens the original document.</p><a class="all" href="/filings">All filings</a></div><ul class="wire">{_wire_html(wire) or "<li>The newswire is being refreshed.</li>"}</ul></section>
{_blister()}
<section class="wrap why"><div><h2>Read the label</h2><p>You check what is in a medicine before you take it. Do the same with your news.</p></div>
<div class="label"><h3>CompePharma facts</h3><dl><div><dt>Active ingredients</dt><dd>Company filings, regulator documents, and our own database of 100 medicines with a source for each figure</dd></div><div><dt>Uses</dt><dd>Checking a headline before a meeting. Putting a value on a deal. Knowing when a patent ends.</dd></div>
<div><dt>Directions</dt><dd>Read the story. Open its sources. Put your own numbers in a calculator.</dd></div><div><dt>Price</dt><dd>Free to read, without an account. Ads and paid reports pay for the site.</dd></div><div><dt>Does not contain</dt><dd>Paywalls or sponsored articles</dd></div><div><dt>Warning</dt><dd>Written with AI assistance and checked against the sources. Not investment or medical advice.</dd></div></dl></div></section>
<section class="try"><div class="wrap tryg"><div class="rw"><h2>How long will the money last?</h2><p>The first question to ask about any small biotech. Try it here.</p>
<label><span>Cash in the bank <output id="rw-co">$120m</output></span><input id="rw-c" type="range" min="5" max="500" step="5" value="120"></label><label><span>Spent each quarter <output id="rw-bo">$22m</output></span><input id="rw-b" type="range" min="2" max="100" step="1" value="22"></label>
<div class="rwa"><strong id="rw-m">16 months</strong><div class="rwb"><i id="rw-f"></i></div><p id="rw-n">One to two years. The next share offering is probably being planned.</p></div><a class="b1" href="/tools/cash-runway-calculator">Open the full calculator</a></div>
<div><h2>Eight more questions, answered</h2><ul class="qs">{tools}</ul></div></div></section>
{_sell()}
<section class="wrap gds"><div class="nh"><h2>Guides in plain words</h2><a class="all" href="/guides">All {len(_h.GUIDE)} guides</a></div><ul>{"".join(f'<li><a href="/guides/{x["slug"]}"><b>{_e(x["title"])}</b><span>{_e(x["short"])}</span></a></li>' for x in g)}</ul></section>
<section class="nlb"><div class="wrap nlg"><div><h2>Once a day, in the morning</h2><p>New stories, FDA dates and filings by email. Free, on weekdays. Stop with one click.</p></div>{_signup("home")}</div></section>
</main><script type="application/json" id="drugs-data">{_h._drug_json()}</script><script src="/static/cabinet.js?v={_h.JS_V}" defer></script>"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "CompePharma", "url": BASE + "/"},
          {"@context": "https://schema.org", "@type": "NewsMediaOrganization", "name": "CompePharma", "url": BASE + "/", "email": "info@pqra.gr", "logo": BASE + "/icon-512.png",
           "publishingPrinciples": BASE + "/editorial-policy", "correctionsPolicy": BASE + "/editorial-policy", "parentOrganization": {"@type": "Organization", "name": "PQRA"}}]
    return _page("CompePharma: news and data on the business of medicines",
                 "Pharma business news with the numbers attached: sales, prices, deals, approvals and patents, with a source for each story. Free calculators and market data.", "/", body, ld=ld, image=f"/news-image/{lead['slug']}.png")


@router.get("/static/cabinet.js", include_in_schema=False)
def cabinet_js():
    return FileResponse(os.path.join(_HERE, "static", "cabinet.js"), media_type="text/javascript", headers={"Cache-Control": "public, max-age=604800"})


@router.get("/static/fonts/{name}", include_in_schema=False)
def font(name: str):
    if name not in ("schibsted.woff2", "schibsted-ext.woff2", "newsreader.woff2"):
        raise HTTPException(404)
    return FileResponse(os.path.join(_HERE, "static", "fonts", name), media_type="font/woff2", headers={"Cache-Control": "public, max-age=31536000, immutable"})


@router.get("/news", response_class=HTMLResponse, include_in_schema=False)
def newsroom():
    tabs = "".join(f'<a href="/news/{k}">{_e(v)}</a>' for k, v in TOPICS.items())
    body = f"""<main class="hub"><div class="wrap head"><h1>News</h1><p>Stories on sales, prices, deals, approvals and patents. Each one is built on filings and data that you can open.</p><nav class="tabs" aria-label="Topics"><a class="on" href="/news">All</a>{tabs}</nav></div>
<section class="wrap nlist">{"".join(_card(s, "std") for s in STORIES)}</section>
<section class="wrap nwire"><h2>Newswire</h2><p class="wn">New official filings. Each line opens the original document. The one-line descriptions are made with AI assistance.</p><ul class="wire">{_wire_html(_wire(12))}</ul><a class="all" href="/filings">All filings</a></section></main>"""
    return _page("Pharma business news | CompePharma", "News on pharma sales, prices, deals, approvals and patents, each story with its sources.", "/news", body, active="news")


def _topic(k: str) -> HTMLResponse:
    tabs = '<a href="/news">All</a>' + "".join(f'<a class="{"on" if x == k else ""}" href="/news/{x}">{_e(v)}</a>' for x, v in TOPICS.items())
    st = [s for s in STORIES if k in s["topics"]]
    body = f"""<main class="hub"><div class="wrap head"><h1>{_e(TOPICS[k])}</h1><nav class="tabs" aria-label="Topics">{tabs}</nav></div>
<section class="wrap nlist">{"".join(_card(s, "std") for s in st)}</section>
<section class="wrap nwire"><h2>From the newswire</h2><ul class="wire">{_wire_html(_wire(20, WIRE[k])) or "<li>Nothing new right now.</li>"}</ul></section></main>"""
    return _page(f"{TOPICS[k]} | CompePharma news", f"CompePharma news: {TOPICS[k].lower()}.", f"/news/{k}", body, active="news", robots="noindex,follow")


@router.get("/news/{slug}", response_class=HTMLResponse, include_in_schema=False)
def story(slug: str):
    if slug in TOPICS:
        return _topic(slug)
    s = STORY.get(slug)
    if not s:
        return RedirectResponse("/news", status_code=301)        # section pages of the old site
    words = len(_strip(s["body"]).split())
    tool = _h.TOOL[s["tool"]]
    path = f"/news/{slug}"
    more = [x for x in STORIES if x["slug"] != slug][:3]
    body = f"""<main class="hub"><article><div class="sttop{" dk" if news_art.dark(s) else ""}" style="--tone:{news_art.tone(s)}"><header class="wrap sthead"><nav class="crumb" aria-label="Breadcrumb"><a href="/news">News</a> / <a href="/news/{s['topics'][0]}">{_e(TOPICS[s['topics'][0]])}</a></nav>
<h1>{_e(s['title'])}</h1><p class="sdek">{_e(s['dek'])}</p><p class="byl">CompePharma newsroom. Published {_when(s)}. {max(2, round(words / 210))} minutes to read.</p></header>
<figure class="stfig">{news_art.art(s)}</figure></div><p class="wrap figc">Chart: CompePharma, from the sources listed below.</p>
<div class="wrap stcols"><div class="prose"><aside class="kp"><h2>In short</h2><ul>{"".join(f"<li>{_e(p)}</li>" for p in s['points'])}</ul></aside>{s['body']}
{_h._resp("story")}{_h.NOT_ADVICE}{_h._sources(s['sources'])}</div>
<aside class="next"><h2>Work it out yourself</h2><a href="/tools/{tool['slug']}"><b>{_e(tool['q'])}</b><span>{_e(tool['name'])}</span></a>
<h2>Understand it</h2>{"".join(f'<a href="/guides/{k}"><b>{_e(_h.GUIDE[k]["title"])}</b><span>Guide</span></a>' for k in s['rel'])}
<h2>Get the morning email</h2><p class="asn">FDA dates, new filings and one guide. Free, on weekdays.</p>{_signup("story")}</aside></div></article>
<section class="wrap nws mr"><div class="nh"><h2>More news</h2></div><div class="trio">{"".join(_card(x, "std", dek=False) for x in more)}</div></section>{_sell()}</main>"""
    ld = [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": s["title"][:110], "description": s["dek"], "datePublished": s["date"] + "T08:00:00+02:00", "dateModified": s["date"] + "T08:00:00+02:00",
           "image": [f"{BASE}/news-image/{slug}.png"], "mainEntityOfPage": BASE + path, "inLanguage": "en", "isAccessibleForFree": True,
           "author": {"@type": "Organization", "name": "CompePharma", "url": BASE + "/about"}, "editor": {"@type": "Person", "name": EDITOR["name"], "url": BASE + EDITOR_URL},
           "publisher": {"@type": "Organization", "name": "CompePharma", "logo": {"@type": "ImageObject", "url": BASE + "/icon-512.png"}}}]
    return _page(_h._t(s["seo"]), s["dek"][:158], path, body, ld=ld, active="news", image=f"/news-image/{slug}.png")


def _strip(x: str) -> str:
    import re
    return re.sub(r"<[^>]+>", " ", x)


@router.get("/news-image/{slug}.png", include_in_schema=False)
def image(slug: str):
    p = os.path.join(_HERE, "static", "news", f"{slug}.png")
    if slug not in STORY or not os.path.isfile(p):
        raise HTTPException(404)
    with open(p, "rb") as f:
        return Response(f.read(), media_type="image/png", headers={"Cache-Control": "public, max-age=604800"})


def _dt(s) -> datetime:
    return datetime.fromisoformat(s["date"] + "T06:00:00").replace(tzinfo=timezone.utc)


@router.get("/feed.xml", include_in_schema=False)
def rss():
    x = _html.escape
    items = "".join(f"<item><title>{x(s['title'])}</title><link>{BASE}/news/{s['slug']}</link><guid>{BASE}/news/{s['slug']}</guid><description>{x(s['dek'])}</description><pubDate>{format_datetime(_dt(s))}</pubDate></item>" for s in STORIES[:30])
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>CompePharma</title><link>{BASE}/</link><description>The business of medicines</description><language>en</language>{items}</channel></rss>', media_type="application/rss+xml")


@router.get("/news-sitemap.xml", include_in_schema=False)
def news_sitemap():
    """Google News format: stories of the last two days only."""
    x = _html.escape
    lim = (date.today() - timedelta(days=2)).isoformat()
    u = "".join(f"<url><loc>{BASE}/news/{s['slug']}</loc><news:news><news:publication><news:name>CompePharma</news:name><news:language>en</news:language></news:publication><news:publication_date>{s['date']}</news:publication_date><news:title>{x(s['title'])}</news:title></news:news></url>" for s in STORIES if s["date"] >= lim)
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">{u}</urlset>', media_type="application/xml")
