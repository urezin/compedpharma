"""CompePharma newsroom: front page, story pages, topic pages, RSS and the Google News sitemap.
Stories are in news_data.py. The newswire is the live list of official filings (hub._filings); it links to the originals."""
from __future__ import annotations

import html as _html
import os
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, Response

import adsense
import business as _b
import hub as _h
import news_art
import news_photos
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
            wells += f'<a class="wl on{" eu" if x.get("ema") else ""}" data-day="{k}" href="{_e(x.get("url"))}" aria-label="{d.day} {d.strftime("%B")}: {_e(x.get("title"))}"><i>{lab}</i></a>'
        else:
            wells += f'<span class="wl{" past" if d < t else ""}{" now" if d == t else ""}"><i>{lab}</i></span>'
    rows = [(k, x) for k in sorted(by) if k < end.isoformat() for x in by[k]][:7]
    if not rows:
        return ""
    li = ""
    for k, x in rows:
        d = date.fromisoformat(k)
        li += (f'<li data-day="{k}"><a href="{_e(x.get("url"))}"><b>{d.day} {d.strftime("%b")}</b><span>{_e(x.get("title"))}<small>{"EMA opinions on new EU medicines" if x.get("ema") else "FDA decision due" if "PDUFA" in str(x.get("label")) else "FDA expert meeting"}</small></span></a></li>')
    heads = "".join(f"<em>{w}</em>" for w in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"))
    return f"""<section class="bl"><div class="wrap blg"><div><h2>The next six weeks at the FDA and EMA</h2><p>Red days: an FDA decision or meeting. Blue days: the EMA committee adopts its opinions. Choose one to open it.</p><ol class="bll">{li}</ol><a class="b1" href="/calendar">See the full calendar</a></div>
<div class="foil"><div class="fh">{heads}</div><div class="wells">{wells}</div><p>From {start.day} {start.strftime("%B")} to {(end - timedelta(days=1)).day} {(end - timedelta(days=1)).strftime("%B %Y")}</p></div></div></section>"""


def _sell() -> str:
    """The paid product, on the front page and under each story."""
    return f"""<section class="offr"><div class="wrap offg">
<div><h2>Order a market report</h2>
<p class="sl">Choose any medicine in our EU and US catalogue. We model its sales for five years and send you a PDF report with the Excel file behind it.</p>
<ol class="how"><li><b>Choose</b><span>Find your medicine and tell us your markets.</span></li><li><b>We write</b><span>We reply by email, usually within one business day.</span></li><li><b>You receive</b><span>The report and the Excel model, by email.</span></li></ol>
<dl class="dose"><div><dt>One medicine</dt><dd><b>{_b.PRICE_STANDARD}</b><span>Ready in {_b.DELIVERY_STANDARD}</span></dd></div><div><dt>Five medicines</dt><dd><b>{_b.PRICE_PACK}</b><span>Ready in 10 business days</span></dd></div><div><dt>Your own question</dt><dd><b>{_b.PRICE_CUSTOM}</b><span>Scoped with you first</span></dd></div></dl>
<p class="acts"><a class="b1 wh" href="/market-analysis#catalogue">Find your medicine</a><a class="b3" href="/market-analysis/top-100-drugs">Read a free report first</a></p></div></div></section>"""


def _signup(src: str) -> str:
    return (f'<form method="post" action="/newsletter/subscribe" class="nlx"><input type="hidden" name="src" value="{src}">'
            f'<input type="email" name="email" required placeholder="Your work email" aria-label="Your work email"><button class="b1" type="submit">Sign up free</button></form>')


def _doors() -> str:
    """The five things people come for, each with what is there right now."""
    d = next(iter(_h._dates(1)), None)
    nxt = f'Next: {date.fromisoformat(d["date"][:10]).day} {date.fromisoformat(d["date"][:10]).strftime("%B")}, {d["title"]}' if d else "Coming decisions, updated every day"
    rows = [("/stocks", "Pick stocks", "Rank drugmakers by growth, patents and spread"), ("/news", "Read the news", STORIES[0]["title"]), (_h.DATA_PATH, "Look up a medicine", "Sales, forecast and patent date of the top 100"), ("/calendar", "Check an FDA or EMA date", nxt), ("/market-analysis", "Order a report", f"Any medicine, five years, from {_b.PRICE_STANDARD}")]
    return "".join(f'<li><a href="{u}"><b>{_e(t)}</b><span>{_e(x)}</span></a></li>' for u, t, x in rows)


def _row(s) -> str:
    return (f'<article class="rw"><a href="/news/{s["slug"]}"><div class="pic">{news_photos.img(s)}</div><div><span class="kx">{_e(TOPICS[s["topics"][0]])}</span>'
            f'<h3>{_e(s["title"])}</h3><p>{_e(s["dek"])}</p>{_when(s)}</div></a></article>')


def _datelist(n: int = 8) -> str:
    li = ""
    for x in _h._dates(n):
        d = date.fromisoformat(x["date"][:10])
        kind = x["note"] if x.get("ema") else "FDA decision due" if "PDUFA" in str(x.get("label")) else "FDA expert meeting"
        li += f'<li{" class=eu" if x.get("ema") else ""}><a href="{_e(x.get("url"))}"><b>{d.day} {d.strftime("%b")}</b><span>{_e(x.get("title"))}<small>{kind}</small></span></a></li>'
    return li or "<li>The calendar is being refreshed.</li>"


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    import json as _j
    import medicines as _m
    import stocks as _s
    g = [_h.GUIDE[k] for k in ("licensing-deals-biobucks", "chance-of-approval-by-phase", "biotech-cash-runway", "eu-data-exclusivity-new-rules", "gross-to-net-explained")]
    tools = "".join(f'<li><a href="/tools/{t["slug"]}">{_e(t["q"])}</a></li>' for t in _h.TOOLS if t["calc"] in ("pdufa", "rnpv", "deal", "runway", "loe"))
    top = "".join(f'<li><a href="{x["u"]}"><span>{_e(x["b"])}<small>{_e(x["c"])}</small></span><b>${x["s"]:.1f}bn</b></a></li>' for x in _j.loads(_m.tablets_json(10).replace("<\\/", "</")))
    s0 = STORIES[0]
    body = f"""<main class="hub tr"><h1 class="vh">CompePharma: news and data on the business of medicines</h1><div class="wrap tg">
<div class="tm"><article class="tl"><a href="/news/{s0["slug"]}"><div class="pic">{news_photos.img(s0, True)}</div><span class="kx">{_e(TOPICS[s0["topics"][0]])}</span><h2>{_e(s0["title"])}</h2><p>{_e(s0["dek"])}</p>{_when(s0)}</a></article>
<div class="rows">{"".join(_row(s) for s in STORIES[1:4])}</div>
<section class="olh"><h2 class="sh">Product outlooks to {_m.END}</h2><div class="ol2"><div><h3>Set to gain most</h3>{_m._otab(_m.movers()[0])}</div><div><h3>Set to lose most</h3>{_m._otab(_m.movers()[1])}</div></div><a class="all" href="/outlook">All 100 outlooks and our predicted top 10</a></section>
<div class="rows r2">{"".join(_row(s) for s in STORIES[4:9])}</div><a class="all" href="/news">All news</a>
<section><h2 class="sh">Company results</h2><ul class="ecards">{_s.cards()}</ul><a class="all" href="/stocks">All companies and the stock picker</a></section>
<section><h2 class="sh">Newswire</h2><p class="shn">New filings from companies and regulators. Each line opens the original document.</p><ul class="wire">{_wire_html(_wire(8)) or "<li>The newswire is being refreshed.</li>"}</ul><a class="all" href="/filings">All filings</a></section></div>
<aside class="rail"><section class="rb"><h2 class="sh">FDA and EMA calendar</h2><ol class="dl">{_datelist()}</ol><a class="all" href="/calendar">Full calendar</a></section>
{adsense.unit()}
<section class="rb">{_s.widget()}</section>
<section class="rb"><h2 class="sh">Top 10 medicines by sales, 2025</h2><ol class="t10">{top}</ol><a class="all" href="{_h.DATA_PATH}">All 100 medicines</a></section>
<section class="rb bx"><h2>Free morning email</h2><p>New stories, FDA and EMA dates and filings, on weekdays. Stop with one click.</p>{_signup("home")}</section>
<section class="rb"><h2 class="sh">Calculators</h2><ul class="pl">{tools}</ul><a class="all" href="/tools">All nine calculators</a></section>
<section class="rb"><h2 class="sh">Guides</h2><ul class="pl">{"".join(f'<li><a href="/guides/{x["slug"]}">{_e(x["title"])}</a></li>' for x in g)}</ul><a class="all" href="/guides">All {len(_h.GUIDE)} guides</a></section>
<section class="rb bx"><h2>Market reports</h2><p>A five-year sales model of any medicine in our EU and US catalogue, as a PDF report with the Excel file. From {_b.PRICE_STANDARD}.</p><a class="b1" href="/market-analysis">Order a report</a></section></aside></div>
</main><script type="application/json" id="picker-data">{_s.data_json()}</script><script src="/static/picker.js?v={_h.JS_V}" defer></script>"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "CompePharma", "url": BASE + "/", "potentialAction": {"@type": "SearchAction", "target": BASE + "/search?q={q}", "query-input": "required name=q"}},
          {"@context": "https://schema.org", "@type": "NewsMediaOrganization", "name": "CompePharma", "url": BASE + "/", "email": "info@pqra.gr", "logo": BASE + "/icon-512.png",
           "publishingPrinciples": BASE + "/editorial-policy", "correctionsPolicy": BASE + "/editorial-policy", "parentOrganization": {"@type": "Organization", "name": "PQRA"}}]
    return _page("CompePharma: news and data on the business of medicines",
                 "Look up the sales, patents and forecasts of the 100 best-selling medicines. Pharma business news, FDA and EMA dates and free calculators, with sources.", "/", body, ld=ld, image=f"/news-image/{STORIES[0]['slug']}.png", active="home")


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
    body = f"""<main class="hub"><div class="wrap head"><h1>News</h1><p>Stories on sales, prices, deals, approvals and patents. Each one is built on filings and data that you can open.</p><nav class="tabs" aria-label="Topics"><a class="on" href="/news">All</a>{tabs}<a href="/filings">Newswire</a></nav></div>
<section class="wrap rows nlr">{"".join(_row(s) for s in STORIES)}</section>
<section class="wrap nwire"><h2>Newswire</h2><p class="wn">New official filings. Each line opens the original document. The one-line descriptions are made with AI assistance.</p><ul class="wire">{_wire_html(_wire(12))}</ul><a class="all" href="/filings">All filings</a></section></main>"""
    return _page("Pharma business news | CompePharma", "News on pharma sales, prices, deals, approvals and patents, each story with its sources.", "/news", body, active="news")


def _topic(k: str) -> HTMLResponse:
    tabs = '<a href="/news">All</a>' + "".join(f'<a class="{"on" if x == k else ""}" href="/news/{x}">{_e(v)}</a>' for x, v in TOPICS.items()) + '<a href="/filings">Newswire</a>'
    st = [s for s in STORIES if k in s["topics"]]
    body = f"""<main class="hub"><div class="wrap head"><h1>{_e(TOPICS[k])}</h1><nav class="tabs" aria-label="Topics">{tabs}</nav></div>
<section class="wrap rows nlr">{"".join(_row(s) for s in st)}</section>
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
<figure class="stfig">{news_photos.img(s, True)}</figure></div><p class="wrap figc">{news_photos.credit(s)}</p>
<div class="wrap stcols"><div class="prose"><aside class="kp"><h2>In short</h2><ul>{"".join(f"<li>{_e(p)}</li>" for p in s['points'])}</ul></aside><figure class="chart">{news_art.art(s)}<figcaption>Chart: CompePharma, from the sources listed below.</figcaption></figure>{s['body']}
{_h._resp("story")}{_h.NOT_ADVICE}{_h._sources(s['sources'])}{adsense.unit()}</div>
<aside class="next"><h2>Work it out yourself</h2><a href="/tools/{tool['slug']}"><b>{_e(tool['q'])}</b><span>{_e(tool['name'])}</span></a>
<h2>Understand it</h2>{"".join(f'<a href="/guides/{k}"><b>{_e(_h.GUIDE[k]["title"])}</b><span>Guide</span></a>' for k in s['rel'])}
<h2>Get the morning email</h2><p class="asn">FDA dates, new filings and one guide. Free, on weekdays.</p>{_signup("story")}</aside></div></article>
<section class="wrap nws mr"><div class="nh"><h2>More news</h2></div><div class="rows">{"".join(_row(x) for x in more)}</div></section>{_sell()}</main>"""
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
