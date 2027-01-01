"""CompePharma newsroom: front page, story pages, topic pages, RSS and the Google News sitemap.
Stories are in news_data.py. The newswire is the live list of official filings (hub._filings); it links to the originals."""
from __future__ import annotations

import html as _html
import os
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, Response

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
    return (f'<article class="st {cls}"><a href="/news/{s["slug"]}"><div class="pic">{news_art.art(s)}</div><div class="tx"><span class="tp">{_e(TOPICS[s["topics"][0]])}</span>'
            f'<{h}>{_e(s["title"])}</{h}>{f"<p>{_e(s["dek"])}</p>" if dek else ""}</div></a></article>')


def _wire(n: int, beats=()) -> list:
    rows = [i for i in _h._filings(400) if not beats or i.get("beat") in beats]
    best = sorted(rows[:max(60, n * 5)], key=lambda i: -(i.get("score") or 0))[:n]
    return sorted(best, key=lambda i: i.get("date") or "", reverse=True)


def _wire_html(rows) -> str:
    return "".join(f'<li><a href="{_e(i["source_url"])}" target="_blank" rel="noopener">{_e(i["title"])}</a><span>{_e(_fmt(i.get("date", "")))}, {_e(i.get("publisher"))}</span></li>' for i in rows)


def _tiles(n: int) -> str:
    out = ""
    for i in _h._dates(n):
        d = date.fromisoformat(i["date"][:10])
        kind = "FDA decision due" if "PDUFA" in str(i.get("label")) else "Expert meeting"
        out += f'<li><a href="{_e(i.get("url"))}"><b><i>{d.day}</i> {d.strftime("%b")}</b><span>{_e(i.get("title"))}</span><small>{kind}</small></a></li>'
    return out


def _sell() -> str:
    """The paid product, on the front page and under each story."""
    return f"""<section class="sell"><div class="wrap sellg">
<div class="cover" aria-hidden="true"><div class="cv"><em>Compe<b>Pharma</b></em><strong>Your product</strong><span>Five-year market analysis</span><svg viewBox="0 0 220 96"><path d="M4 88 L46 74 L88 52 L130 30 L172 22 L216 40" fill="none" stroke="#f0c05a" stroke-width="5"/><path d="M4 88 L46 80 L88 66 L130 52 L172 50 L216 66" fill="none" stroke="#57b8ac" stroke-width="3"/><path d="M4 88 L46 66 L88 36 L130 12 L172 4 L216 16" fill="none" stroke="#9fb0c1" stroke-width="3"/></svg><u>Low, base and high case</u></div></div>
<div><h2>One medicine, five years, every assumption on the table</h2>
<p class="sl">Order a market analysis on any medicine in our EU and US catalogue. You get a PDF report and the Excel model behind it, so your team can change the numbers.</p>
<ul class="ticks"><li>Sales in a low, base and high case</li><li>Competitors, patents and generic entry</li><li>Price and access in the US and the EU5</li><li>A source for every fact</li></ul>
<dl class="offer"><div><dt>{_b.PRICE_STANDARD}</dt><dd>One medicine, in {_b.DELIVERY_STANDARD}</dd></div><div><dt>{_b.PRICE_PACK}</dt><dd>Five medicines, in 10 business days</dd></div><div><dt>{_b.PRICE_CUSTOM}</dt><dd>Your own question, scoped with you</dd></div></dl>
<p class="acts"><a class="b1" href="/market-analysis#catalogue">Find your medicine</a><a class="b3" href="/market-analysis/top-100-drugs">Read a free report first</a></p></div></div></section>"""


def _signup(src: str) -> str:
    return (f'<form method="post" action="/newsletter/subscribe" class="nlx"><input type="hidden" name="src" value="{src}">'
            f'<input type="email" name="email" required placeholder="Your work email" aria-label="Your work email"><button class="b1" type="submit">Sign up free</button></form>')


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    lead, second, rest = STORIES[0], STORIES[1:3], STORIES[3:6]
    wire = _wire(6)
    wire_html = f'<ul class="wire">{_wire_html(wire)}</ul>' if wire else '<p class="note">The newswire is being refreshed.</p>'
    tiles = _tiles(5)
    D = _h._D["drugs"]
    top10 = sum(x["s2025"] for x in D[:10])
    g = [_h.GUIDE[k] for k in ("eu-data-exclusivity-new-rules", "licensing-deals-biobucks", "chance-of-approval-by-phase", "biotech-cash-runway")]
    body = f"""<main class="hub fp"><h1 class="vh">CompePharma, the business of medicines</h1>
<section class="wrap front"><div class="fl1">{_card(lead, "lead", "h2")}<ul class="lp">{"".join(f"<li>{_e(p)}</li>" for p in lead["points"])}</ul></div>
<div class="fl2">{"".join(_card(s, "side", "h3") for s in second)}</div>
<aside class="fl3"><h2>Newswire</h2><p class="wn">New official filings. Each line opens the original.</p>{wire_html}<a class="all" href="/filings">All filings</a></aside></section>
<section class="wrap row3">{"".join(_card(s, "std") for s in rest)}</section>
{f'<section class="fdas"><div class="wrap"><div class="sh3"><h2>Next at the FDA</h2><a class="all" href="/calendar">Full calendar</a></div><ol class="tiles">{tiles}</ol></div></section>' if tiles else ""}
<section class="wrap why"><h2>Why read CompePharma</h2><ul>
<li><b>The original is one click away</b><span>Every story lists the filing, law or data behind it. The newswire opens the document itself.</span></li>
<li><b>Figures you can work with</b><span>Sales of the 100 best-selling medicines, with a source for each, and nine calculators that run in your browser.</span></li>
<li><b>Written to be understood</b><span>Plain words, short pages and worked examples, for people who did not study finance or pharmacy.</span></li>
<li><b>Free to read</b><span>No paywall and no account. Ads and paid reports pay for the site.</span></li></ul></section>
<section class="sec dat"><div class="wrap datg"><div><h2>Who sells the most, now and in 2031</h2><p>The 100 best-selling medicines earned ${_h._TOT25:.0f}bn in 2025, and ten of them took {top10 / _h._TOT25 * 100:.0f}% of it. Move the year to see our base scenario.</p>
<p class="acts"><a class="b2" href="{_h.DATA_PATH}">Open the database</a></p>
<p class="rnote">2025 figures are company-reported sales. Later years are our own scenario from November 2026, not company guidance. Mounjaro has <a href="/news/mounjaro-passes-keytruda">already passed</a> our figure for 2026. <a href="/market-analysis/top-100-drugs#method">Method</a></p></div>
<div class="racebox"><div class="rh"><h3>The ten largest medicines</h3><output id="race-l" for="race-y">2025, reported sales</output></div><ol id="race" class="race"><li><span class="rn">Loading the chart</span></li></ol>
<label class="rs"><span>Move the year</span><input id="race-y" type="range" min="2025" max="2031" step="1" value="2025"><span class="rt"><i>2025</i><i>2031</i></span></label></div></div></section>
{_sell()}
<section class="wrap toolbox"><div><div class="sh3"><h2>Calculators</h2><a class="all" href="/tools">All nine</a></div><ul class="gs">{"".join(f'<li><a href="/tools/{t["slug"]}"><b>{_e(t["q"])}</b><span>{_e(t["name"])}</span></a></li>' for t in _h.TOOLS if t["calc"] in ("pdufa", "rnpv", "deal", "runway"))}</ul></div>
<div><div class="sh3"><h2>Guides</h2><a class="all" href="/guides">All {len(_h.GUIDE)}</a></div><ul class="gs">{"".join(f'<li><a href="/guides/{x["slug"]}"><b>{_e(x["title"])}</b><span>{_e(x["short"])}</span></a></li>' for x in g)}</ul></div></section>
<section class="nlb"><div class="wrap nlg"><div><h2>The day in pharma business, before your first meeting</h2><p>FDA dates, new filings and one guide, free on weekday mornings. Leave with one click.</p></div>{_signup("home")}</div></section>
</main>{_h._script(True)}"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "CompePharma", "url": BASE + "/"},
          {"@context": "https://schema.org", "@type": "NewsMediaOrganization", "name": "CompePharma", "url": BASE + "/", "email": "info@pqra.gr", "logo": BASE + "/icon-512.png",
           "publishingPrinciples": BASE + "/editorial-policy", "correctionsPolicy": BASE + "/editorial-policy", "parentOrganization": {"@type": "Organization", "name": "PQRA"}}]
    return _page("CompePharma: news and data on the business of medicines",
                 "Pharma business news with the numbers attached: sales, prices, deals, approvals and patents, with a source for each story. Free calculators and market data.", "/", body, ld=ld, image=f"/news-image/{lead['slug']}.png")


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
    body = f"""<main class="hub"><article><header class="wrap sthead"><nav class="crumb" aria-label="Breadcrumb"><a href="/news">News</a> / <a href="/news/{s['topics'][0]}">{_e(TOPICS[s['topics'][0]])}</a></nav>
<h1>{_e(s['title'])}</h1><p class="sdek">{_e(s['dek'])}</p><p class="byl">CompePharma newsroom. Published {_when(s)}. {max(2, round(words / 210))} minutes to read.</p></header>
<figure class="wrap stfig">{news_art.art(s)}<figcaption>Chart: CompePharma, from the sources listed below.</figcaption></figure>
<div class="wrap stcols"><div class="prose"><aside class="kp"><h2>In short</h2><ul>{"".join(f"<li>{_e(p)}</li>" for p in s['points'])}</ul></aside>{s['body']}
{_h._resp("story")}{_h.NOT_ADVICE}{_h._sources(s['sources'])}</div>
<aside class="next"><h2>Work it out yourself</h2><a href="/tools/{tool['slug']}"><b>{_e(tool['q'])}</b><span>{_e(tool['name'])}</span></a>
<h2>Understand it</h2>{"".join(f'<a href="/guides/{k}"><b>{_e(_h.GUIDE[k]["title"])}</b><span>Guide</span></a>' for k in s['rel'])}
<h2>Get the morning email</h2><p class="asn">FDA dates, new filings and one guide. Free, on weekdays.</p>{_signup("story")}</aside></div></article>
<section class="wrap row3 mr"><h2>More news</h2>{"".join(_card(x, "std", dek=False) for x in more)}</section>{_sell()}</main>"""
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
