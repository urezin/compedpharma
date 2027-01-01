"""
CompePharma: shared page shell, the VigiEye data feed, newsletter sign-up, archive pages, robots, sitemap and icons.

The public site itself (calculators, medicines database, guides, calendar, filings) is in hub.py. Data about dates and
official documents comes from VigiEye's shared engine (https://vigi-eye.com/api/business-news and /api/ticker).
The CRM/HR product lives at /app.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import threading
import time
from datetime import date, datetime

from fastapi import APIRouter, HTTPException, Request

import legal as _legal
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response

router = APIRouter()

VIGIEYE = os.getenv("VIGIEYE_API", "https://vigi-eye.com").rstrip("/")
BASE = (os.getenv("PORTAL_BASE_URL") or os.getenv("APP_BASE_URL") or os.getenv("RENDER_EXTERNAL_URL")
        or "http://localhost:8000").rstrip("/")

BEATS = [("deals", "Deals & M&A", "#7c3aed"), ("financing", "Financing", "#be185d"), ("launches", "Approvals & launches", "#0369a1"),
         ("marketing", "Marketing & sales", "#db2777"), ("manufacturing", "Manufacturing & supply", "#b45309"),
         ("pricing", "Pricing & policy", "#047857"), ("legal", "Legal", "#475569"),
         ("earnings", "Earnings", "#0f766e"), ("pipeline", "Pipeline & R&D", "#4338ca"),
         ("industry", "Industry", "#334155")]
BEAT_LABEL = {k: v for k, v, _ in BEATS}
BEAT_COLOR = {k: c for k, _, c in BEATS}
BEAT_BLURB = {
    "deals": "Acquisitions, licensing and partnerships across pharma and biotech.",
    "financing": "IPOs, public offerings, private placements, venture rounds, debt and royalty financings, from company filings.",
    "launches": "New approvals in the US and EU, label expansions and commercial launches.",
    "marketing": "Commercial strategy, DTC and HCP promotion, sales forces and launch performance.",
    "manufacturing": "Plants, CDMOs, supply chains, shortages, recalls and warning letters.",
    "pricing": "Drug pricing, IRA, MFN, 340B, PBMs, payers and reimbursement policy.",
    "legal": "Patent fights, litigation, enforcement and settlements.",
    "earnings": "Quarterly results and guidance from the drugmakers that matter.",
    "pipeline": "Readouts, trials and R&D strategy.",
    "industry": "Everything else moving the pharma business.",
}

CSS_V = "12"

_cache: dict = {"t": 0.0, "items": [], "ticker": [], "error": None}
_lock = threading.Lock()


def _e(s) -> str:
    return html.escape(str(s or ""), quote=True)


EDITOR = {
    "name": os.getenv("EDITOR_NAME", "Dimitrios Gkikas"),
    "slug": os.getenv("EDITOR_SLUG", "dimitrios-gkikas"),
    "role": "Editor",
    "bio": os.getenv("EDITOR_BIO",
                     "Dimitrios Gkikas is the editor of CompePharma and holds editorial responsibility for everything it publishes. "
                     "He is General Manager of PQRA, the Athens consultancy in pharmacovigilance, quality, regulatory affairs and "
                     "market access that publishes CompePharma, and works on pharmaceutical commercial operations, regulatory affairs "
                     "and compliance in Greece and Cyprus. He holds a degree in biology."),
}
EDITOR_URL = f"/author/{EDITOR['slug']}"


def _author_ld() -> dict:
    return {"@type": "Person", "name": EDITOR["name"], "jobTitle": EDITOR["role"], "url": BASE + EDITOR_URL}


# Off-topic filter. The shared engine picks up some SEC filers that are not pharma businesses (mining, cannabis,
# tobacco, crypto, shipping ...). Company stories that hit these terms are dropped unless they also carry a clear
# drug/clinical signal. Regulator items (approvals, recalls, notices) are always pharma and always kept.
_OFF_TOPIC = re.compile(
    r"rare earth|copper|\bgold\b|silver mine|mining|\bmines?\b|lithium|uranium|\boil\b|natural gas|petroleum|drone|"
    r"crypto|bitcoin|blockchain|digital currency|stablecoin|real estate|\breit\b|identity verif|authid|biometric|"
    r"cannabis|marijuana|\bhemp\b|tobacco|cigarette|nicotine|\bvap(?:e|ing)\b|beverage|brewer|restaurant|apparel|"
    r"semiconductor|electric vehicle|\bev\b|solar|wind farm|shipping|airline|casino|gambling|esports|metaverse|\bnft\b|"
    r"cybersecur|defen[cs]e contractor|aerospace", re.I)
_PHARMA_STRONG = re.compile(r"\b(?:fda|ema|chmp|clinical|phase [1-3]|patients?|drug candidate|therapeutic|prescription)\b", re.I)
_BLOCK = {s.strip().lower() for s in os.getenv("OFF_TOPIC_PUBLISHERS", "").split(",") if s.strip()}


def _on_topic(it: dict) -> bool:
    if it.get("kind") != "company":
        return True
    if (it.get("publisher") or "").strip().lower() in _BLOCK:
        return False
    txt = " ".join(str(it.get(k) or "") for k in ("publisher", "title", "summary"))
    return not (_OFF_TOPIC.search(txt) and not _PHARMA_STRONG.search(txt))


def _get(path: str, timeout: float = 25):
    import httpx
    r = httpx.get(VIGIEYE + path, timeout=timeout, headers={"User-Agent": "CompePharma portal"})
    r.raise_for_status()
    return r.json()


def _load(force: bool = False) -> dict:
    with _lock:
        if not force and time.time() - _cache["t"] < 600 and _cache["items"]:
            return _cache
        try:
            items = [i for i in _get("/api/business-news?limit=400&days=45").get("items", []) if _on_topic(i)]
            if items:
                _cache["items"] = items
            try:
                _cache["ticker"] = _get("/api/ticker?limit=30&region=US").get("items", [])
            except Exception:
                pass
            _cache["t"], _cache["error"] = time.time(), None
        except Exception as ex:            # keep serving the last good copy
            _cache["error"] = str(ex)
            _cache["t"] = time.time() - 480   # retry in ~2 minutes
        return _cache


def _fmt(d: str) -> str:
    try:
        return datetime.strptime(d, "%Y-%m-%d").strftime("%d %b %Y")
    except Exception:
        return d


def _sid(it: dict) -> str:
    return re.sub(r"[^a-zA-Z0-9\-]", "", it.get("id", ""))[:60]


KIND_LABEL = {"earnings": "CP+ Earnings analysis", "analysis": "CP+ Analysis", "opinion": "Opinion · CompePharma View"}


FONTS = ('<link rel="preload" href="/static/fonts/schibsted.woff2" as="font" type="font/woff2" crossorigin>'      # served from here, not from Google
         '<style>@font-face{font-family:"Schibsted Grotesk";src:url(/static/fonts/schibsted.woff2) format("woff2");font-weight:400 900;font-display:swap;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212}'
         '@font-face{font-family:"Schibsted Grotesk";src:url(/static/fonts/schibsted-ext.woff2) format("woff2");font-weight:400 900;font-display:swap;unicode-range:U+0100-02BA,U+1E00-1EFF,U+20A0-20AB,U+20AD-20C0}'
         '@font-face{font-family:Newsreader;src:url(/static/fonts/newsreader.woff2) format("woff2");font-weight:200 800;font-display:swap}</style>')

CSS = """
:root{--ink:#0d1321;--mut:#5d6677;--rule:#e3e6eb;--paper:#fff;--tint:#f3f5f8;--navy:#0a1730;--brand:#0e9c8a;--red:#d7263d;
--sans:Inter,system-ui,Segoe UI,Roboto,sans-serif;--serif:'Source Serif 4',Georgia,'Times New Roman',serif}
@media (prefers-color-scheme: dark){:root:not([data-theme=light]){--ink:#e7eaf0;--mut:#9aa4b5;--rule:#1f2a3a;--paper:#0a0f18;--tint:#0f1622}}
*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth}
body{font:16px/1.55 var(--sans);color:var(--ink);background:var(--paper);-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}img{max-width:100%}
.wrap{max-width:1480px;margin:0 auto;padding:0 32px}@media(max-width:700px){.wrap{padding:0 16px}}
.util{background:var(--navy);color:#aab6cc;font-size:12.5px}.util .wrap{display:flex;justify-content:space-between;align-items:center;height:34px;gap:12px}
.util a{color:#e5ebf5;font-weight:600;margin-left:18px}@media(max-width:700px){.util a{margin-left:12px}.util .vx{display:none}.util a{white-space:nowrap}}.util a:hover{color:#fff}@media(max-width:700px){.util .d{display:none}.util .wrap{justify-content:flex-end}.mast .cta .ghost{display:none}.logo{font-size:38px}}
.mast{border-bottom:1px solid var(--rule);background:var(--paper)}
.mast .wrap{display:flex;align-items:center;justify-content:space-between;gap:20px;padding-top:20px;padding-bottom:18px;flex-wrap:wrap}
.logo{font:900 46px/1 var(--sans);letter-spacing:-.045em}.logo b{color:var(--brand)}.logo i{font-style:normal;color:var(--red)}
.tag{font-size:13.5px;color:var(--mut);margin-top:6px;font-weight:500}
.mast .cta{display:flex;gap:10px;align-items:center}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--red);color:#fff;padding:11px 18px;border-radius:4px;font-weight:800;font-size:13.5px;letter-spacing:.02em}
.btn:hover{filter:brightness(1.08)}.btn.ghost{background:transparent;color:var(--ink);border:1.5px solid var(--ink)}.btn.teal{background:var(--brand)}
nav.beats{background:var(--navy);position:sticky;top:0;z-index:20;box-shadow:0 2px 10px rgba(0,0,0,.18)}
nav.beats .wrap{display:flex;overflow-x:auto;scrollbar-width:none;gap:2px}
nav.beats a{color:#dfe6f2;padding:15px 14px 13px;font-weight:800;font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;white-space:nowrap;border-bottom:3px solid transparent}
nav.beats a:hover{color:#fff;background:rgba(255,255,255,.06)}nav.beats a.on{color:#fff;border-bottom-color:var(--c,var(--red))}
.tick{background:var(--tint);border-bottom:1px solid var(--rule);font-size:13px;overflow:hidden}
.tick .wrap{display:flex;align-items:center;gap:0;height:40px}
.tick .tl{flex:none;background:var(--red);color:#fff;font-weight:900;font-size:11px;letter-spacing:.1em;text-transform:uppercase;padding:6px 10px;border-radius:3px;margin-right:16px}
.tick .tr{overflow:hidden;flex:1;mask-image:linear-gradient(90deg,transparent,#000 3%,#000 97%,transparent)}
.tick .tm{display:inline-flex;gap:34px;white-space:nowrap;animation:scroll 70s linear infinite}.tick:hover .tm{animation-play-state:paused}
.tick b{color:var(--red);margin-right:6px}@keyframes scroll{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@media (prefers-reduced-motion:reduce){.tick .tm{animation:none}}
.th{display:block;width:100%;background:#0b1220;object-fit:cover;border-radius:3px}
.th.wide{aspect-ratio:16/9;height:auto}.th.hw{aspect-ratio:16/9;height:auto;border-radius:0}
.th.sq{width:112px;height:76px;flex:none}.th.rv{width:220px;aspect-ratio:16/10;height:auto;flex:none}
@media(max-width:700px){.th.rv{width:110px}.th.sq{width:88px;height:62px}}
.lab{display:inline-block;font-weight:800;font-size:11.5px;text-transform:uppercase;letter-spacing:.09em;color:var(--c);border-left:3px solid var(--c);padding-left:7px;line-height:1.1}
.by{font-size:12.5px;color:var(--mut);margin-top:6px}.tk{font-weight:700;color:var(--ink)}
h2 a:hover,h3 a:hover{color:var(--brand)}
.front{display:grid;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr) 300px;gap:30px;padding-top:28px}
@media(max-width:1250px){.front{grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)}.front>.adcol{display:none}}
@media(max-width:860px){.front{grid-template-columns:1fr}}
.hero{position:relative;overflow:hidden;border-radius:4px;background:#0b1220}
.hero .hi{display:block}.hero .hov{position:absolute;inset:auto 0 0 0;padding:90px 30px 26px;background:linear-gradient(180deg,transparent,rgba(5,10,22,.78) 38%,rgba(5,10,22,.96));color:#fff}
.hero .lab{color:#fff;border-color:var(--c)}.hero h2{font:800 40px/1.1 var(--serif);margin:10px 0 10px;letter-spacing:-.01em}
.hero h2 a:hover{color:#9ff2e5}.hero .dek{font-size:16.5px;color:#d9e1ee;max-width:820px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.hero .by{color:#b9c4d6}@media(max-width:700px){.hero .hov{position:static;padding:16px;background:#0b1220}.hero h2{font-size:26px}}
.hd{display:flex;justify-content:space-between;align-items:baseline;border-top:4px solid var(--c,var(--ink));padding-top:10px;margin-bottom:6px}
.hd span{font-weight:900;font-size:14px;letter-spacing:.1em;text-transform:uppercase}.hd a{font-size:12.5px;font-weight:700;color:var(--mut)}.hd a:hover{color:var(--brand)}
.mini{display:flex;gap:14px;padding:14px 0;border-bottom:1px solid var(--rule)}.mini:last-child{border:0}
.mini h3{font:700 17px/1.28 var(--serif);margin-top:5px}
.cols{display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:40px;margin-top:40px}@media(max-width:960px){.cols{grid-template-columns:1fr}}
.cols aside{position:relative}.stick{position:sticky;top:64px}
.river{display:flex;gap:20px;padding:20px 0;border-bottom:1px solid var(--rule)}
.river h3{font:800 22px/1.22 var(--serif);margin-top:6px}.river .dek{color:var(--mut);font-size:15px;margin-top:6px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
@media(max-width:700px){.river h3{font-size:17px}.river .dek{display:none}}
.band{margin-top:46px;padding:34px 0 38px}.band.alt{background:var(--tint)}
.bg{display:grid;grid-template-columns:minmax(0,1.5fr) repeat(3,minmax(0,1fr));gap:24px;margin-top:14px}
@media(max-width:1100px){.bg{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:600px){.bg{grid-template-columns:1fr}}
.gc .gb{padding-top:12px}.gc h3{font:700 18px/1.28 var(--serif);margin-top:6px}.gc.big h3{font-size:25px;line-height:1.18}
.gc .dek{color:var(--mut);font-size:15px;margin-top:6px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.box{border:1px solid var(--rule);border-radius:4px;padding:18px;margin-bottom:24px;background:var(--paper)}
.box h2{font-weight:900;font-size:13px;letter-spacing:.1em;text-transform:uppercase;border-top:4px solid var(--ink);padding-top:9px;margin:-18px -18px 10px;padding-left:18px;padding-right:18px}
.most{counter-reset:n}.most li{list-style:none;display:flex;gap:12px;padding:11px 0;border-bottom:1px solid var(--rule);font:700 15.5px/1.3 var(--serif)}
.most li:last-child{border:0}.most li:before{counter-increment:n;content:counter(n);font:900 26px/1 var(--sans);color:var(--red);min-width:26px}
.ad{position:relative;background:linear-gradient(160deg,#ecfdf9,#fff 60%);border-color:#a7eee2}
@media (prefers-color-scheme: dark){:root:not([data-theme=light]) .ad{background:linear-gradient(160deg,#052b27,var(--paper))}}
.ad .adt{position:absolute;top:9px;right:12px;font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#94a3b8}
.ad .al{font:900 28px var(--sans);letter-spacing:-.03em;color:#0d9488}.ad ul{margin:10px 0 10px 18px;font-size:14px}.ad li{margin:3px 0}
.ve{background:var(--navy);color:#e5ebf5;border-color:var(--navy)}.ve h2{color:#fff;border-color:var(--brand)}.ve p{font-size:14px;color:#c3cede}
.cu{display:flex;gap:12px;padding:9px 0;border-bottom:1px solid var(--rule);font-size:14px}.cu:last-child{border:0}
.cu b{flex:none;width:54px;color:var(--red);font-size:12px;font-weight:900;text-transform:uppercase}
.banner{display:flex;justify-content:space-between;gap:24px;align-items:center;flex-wrap:wrap;padding:26px 30px}
.dark{background:var(--navy);color:#e5ebf5;margin-top:46px;padding:38px 0 42px}.dark .hd{border-color:var(--brand)}.dark .hd span{color:#fff}
.eds{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px;margin-top:14px}@media(max-width:1000px){.eds{grid-template-columns:repeat(2,1fr)}}
@media(max-width:560px){.eds{grid-template-columns:1fr}}
.ed{border-top:1px solid #23314a;padding-top:14px}.ed .k{font-size:11px;font-weight:900;letter-spacing:.1em;text-transform:uppercase;color:#5eead4}
.ed h3{font:700 20px/1.25 var(--serif);margin-top:8px;color:#fff}.ed p{color:#aebad0;font-size:14px;margin-top:6px}
.shead{padding:30px 0 22px;border-bottom:1px solid var(--rule);background:linear-gradient(90deg,color-mix(in srgb,var(--c) 14%,var(--paper)),var(--paper) 70%)}
.shead h1{font:900 48px/1.05 var(--sans);letter-spacing:-.03em;color:var(--c)}.shead p{color:var(--mut);margin-top:8px;max-width:760px;font-size:16px}
.art{max-width:780px}.art h1{font:800 46px/1.1 var(--serif);margin:14px 0 14px;letter-spacing:-.01em}
@media(max-width:700px){.art h1{font-size:30px}.shead h1{font-size:32px}}
.art .dek{font-size:21px;line-height:1.45;color:var(--mut);margin-bottom:14px;font-family:var(--serif)}
.art .body p{font:19px/1.7 var(--serif);margin:0 0 20px}.art .body p:first-child::first-letter{font:800 60px/.9 var(--serif);float:left;margin:6px 10px 0 0;color:var(--c)}
.take{border-left:4px solid var(--c);background:var(--tint);padding:18px 22px;margin:26px 0;border-radius:0 4px 4px 0}
.take h2{font-weight:900;font-size:13px;letter-spacing:.1em;text-transform:uppercase}.take ul{margin:10px 0 0 18px}.take li{margin:7px 0}
.share{display:flex;gap:8px;margin:16px 0;flex-wrap:wrap}.share a{border:1px solid var(--rule);padding:7px 12px;border-radius:3px;font-size:12.5px;font-weight:700}
.note{font-size:12.5px;color:var(--mut);margin-top:16px}
.pager{display:flex;gap:10px;margin:22px 0}.pager a{border:1px solid var(--rule);padding:9px 16px;border-radius:4px;font-weight:700}
.kk{display:inline-block;font-size:11px;font-weight:900;letter-spacing:.09em;text-transform:uppercase;padding:3px 7px;border-radius:3px;background:#e8f7f4;color:#0e7c6f}
.kk.earnings{background:#fde8eb;color:var(--red)}.kk.opinion{background:#eef0ff;color:#4338ca}
@media (prefers-color-scheme: dark){:root:not([data-theme=light]) .kk{background:#0f2a27}:root:not([data-theme=light]) .kk.earnings{background:#3a0f16}:root:not([data-theme=light]) .kk.opinion{background:#1c1f45}}
.co{font-size:12.5px;font-weight:700;color:var(--mut);margin-top:8px;text-transform:uppercase;letter-spacing:.04em}
.ic .gb{padding-top:12px}.ic h3{font:700 19px/1.25 var(--serif);margin-top:6px}.ic.big h3{font-size:27px;line-height:1.15}
.ic .dek{color:var(--mut);font-size:14.5px;margin-top:6px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.ic.opinion h3{font-style:italic}
.figs{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.figs span{background:var(--tint);border:1px solid var(--rule);border-radius:3px;padding:4px 8px;font-size:12px;color:var(--mut)}
.figs b{display:block;color:var(--ink);font-size:15px;font-weight:900}
.ig{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px;margin-top:14px}
.ig.e3{grid-template-columns:minmax(0,1.4fr) repeat(2,minmax(0,1fr))}
@media(max-width:1100px){.ig,.ig.e3{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:600px){.ig,.ig.e3{grid-template-columns:1fr}}
.earn{background:linear-gradient(180deg,#fff5f6,var(--paper));border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
@media (prefers-color-scheme: dark){:root:not([data-theme=light]) .earn{background:linear-gradient(180deg,#1a0b10,var(--paper))}}
.nlb{background:var(--tint)}.nlf{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}.nlf input{flex:1;min-width:160px;padding:10px;border:1px solid var(--rule);border-radius:4px;font:inherit;background:var(--paper);color:var(--ink)}
.opn{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px;margin-top:14px}@media(max-width:900px){.opn{grid-template-columns:1fr}}
.op{border-top:3px solid #4338ca;padding-top:14px}.op .kk{background:transparent;padding:0;color:#4338ca}
.op h3{font:italic 700 23px/1.22 var(--serif);margin-top:8px}.op p{color:var(--mut);margin-top:8px;font-size:15px}
.statp{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0}
.statp div{border:1px solid var(--rule);border-top:4px solid var(--red);padding:12px 14px;border-radius:3px}
.statp b{display:block;font:900 24px/1.1 var(--sans)}.statp span{font-size:12.5px;color:var(--mut)}
.art h2.sh{font:800 24px/1.25 var(--serif);margin:30px 0 12px}
.srcs li{list-style:none;padding:6px 0;border-bottom:1px solid var(--rule);font-size:14px}
/* --- STAT-style editorial skin --- */
:root{--navy:#000;--red:#e4322b}
body{font-family:var(--sans)}
.util{background:#000;border-bottom:1px solid #222}
.mast{background:#000;border:0}.mast .wrap{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding-top:16px;padding-bottom:14px}
.mast .ml{display:flex;gap:18px}.mast .ml a{color:#fff;font-weight:700;font-size:13px;text-transform:uppercase;letter-spacing:.08em}
.mast .mc{text-align:center}.mast .logo{color:#fff;font-size:50px}.mast .logo b{color:var(--red)}
.mast .tag{color:#9a9a9a;font-size:11.5px;text-transform:uppercase;letter-spacing:.24em;margin-top:6px}
.mast .cta{justify-content:flex-end}
@media(max-width:700px){.mast .wrap{grid-template-columns:1fr auto}.mast .ml{display:none}.mast .mc{text-align:left}.mast .logo{font-size:34px}.mast .tag{display:none}}
nav.beats{background:#000;border-top:1px solid #2a2a2a;box-shadow:none}
nav.beats a{font-size:12px;color:#d6d6d6;padding:15px 12px 13px;letter-spacing:.06em}
nav.beats .wrap{justify-content:space-between}@media(max-width:1200px){nav.beats .wrap{justify-content:flex-start}}nav.beats a.on{border-bottom-color:var(--red)}
.tick{background:#fff;border-bottom:1px solid var(--rule)}
@media (prefers-color-scheme: dark){:root:not([data-theme=light]) .tick{background:var(--paper)}}
.lab{border:0;padding:0;color:var(--red);font-size:11.5px;letter-spacing:.1em}
.hero{background:transparent;border-radius:0;overflow:visible}.hero .hov{position:static;padding:14px 0 0;background:none;color:var(--ink)}
.hero .lab{color:var(--red)}.hero h2{font:800 40px/1.08 var(--sans);letter-spacing:-.025em;margin:8px 0}.hero h2 a:hover{color:var(--red)}
.hero .dek{color:var(--mut);font-family:var(--serif);font-size:18px}.hero .by{color:var(--mut)}
.th,.th.hw{border-radius:0}
.front{grid-template-columns:minmax(0,1.9fr) minmax(0,1fr) minmax(0,.95fr);gap:28px;border-bottom:1px solid var(--ink);padding-bottom:30px}
@media(max-width:1200px){.front{grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)}.front .latest{grid-column:1/-1}}
@media(max-width:800px){.front{grid-template-columns:1fr}}
.sec2{display:flex;flex-direction:column;gap:22px;border-left:1px solid var(--rule);padding-left:28px}
@media(max-width:800px){.sec2{border:0;padding:0}}
.latest{border-left:1px solid var(--rule);padding-left:24px}.latest .hd{border-top:0;padding-top:0}.latest .hd span{color:var(--red)}
.lt{padding:11px 0;border-bottom:1px solid var(--rule)}.lt:last-child{border:0}.lt>span{font-size:11.5px;font-weight:700;color:var(--mut);margin-right:8px}
.lt h4{font:700 15.5px/1.3 var(--sans);margin-top:4px}.lt h4 a:hover{color:var(--red)}
.hd{border-top:3px solid var(--ink)}.hd span{font-size:13px;letter-spacing:.14em}
.mini h3,.gc h3,.ic h3,.river h3,.most li{font-family:var(--sans);font-weight:800;letter-spacing:-.01em}
.gc h3{font-size:18px;line-height:1.25}.gc.big h3{font-size:26px}.river h3{font-size:21px}.ic h3{font-size:19px}.ic.big h3{font-size:28px}
.op h3{font-family:var(--serif)}
.btn{border-radius:2px}.btn.teal{background:var(--red)}
.band.alt{background:#f6f6f4}@media (prefers-color-scheme: dark){:root:not([data-theme=light]) .band.alt{background:var(--tint)}}
.earn{background:#fff;border-top:0}@media (prefers-color-scheme: dark){:root:not([data-theme=light]) .earn{background:var(--paper)}}
.art h1{font-family:var(--sans);font-weight:900;letter-spacing:-.025em}
.dark{background:#000}
footer{background:#000;color:#9eabc2;margin-top:56px;padding:44px 0 28px;font-size:14px}
footer .fg{display:grid;grid-template-columns:1.4fr repeat(3,1fr);gap:30px}@media(max-width:800px){footer .fg{grid-template-columns:1fr 1fr}}
footer h4{color:#fff;font-size:12px;letter-spacing:.12em;text-transform:uppercase;margin-bottom:10px}footer li{list-style:none;margin:6px 0}
footer a:hover{color:#fff}footer .logo{font-size:32px;color:#fff}footer .fine{border-top:1px solid #1b2840;margin-top:30px;padding-top:18px;font-size:12.5px}

/* --- richer STAT-style layer --- */
.trend{background:#111;color:#ddd;font-size:12.5px;border-bottom:1px solid #222}.trend .wrap{display:flex;gap:10px;align-items:center;height:38px;overflow-x:auto;scrollbar-width:none}
.trend b{color:var(--red);text-transform:uppercase;letter-spacing:.14em;font-size:11px;font-weight:900;margin-right:6px;flex:none}
.chip{flex:none;border:1px solid #333;border-radius:999px;padding:3px 11px;font-weight:600;color:#eee;white-space:nowrap}
.th{transition:transform .5s ease,filter .3s}a:hover>.th{transform:scale(1.03);filter:saturate(1.15)}
a.hi,a.mi,.gc>a,.river>a,.mini>a,.ic>a{display:block;overflow:hidden}
.river>a{flex:0 0 220px}.mini>a{flex:0 0 112px}.river>a .th.rv,.mini>a .th.sq{width:100%}.mini>a .th.sq{height:76px}
@media(max-width:700px){.river>a{flex-basis:110px}.mini>a{flex-basis:88px}.mini>a .th.sq{height:62px}}
.kk{background:var(--red)!important;color:#fff!important;border-radius:2px}.kk.opinion{background:#1f2937!important}
.lab{position:relative;padding-left:14px}.lab:before{content:"";position:absolute;left:0;top:50%;width:8px;height:8px;margin-top:-4px;background:var(--red)}
.hero h2{font-size:46px}@media(max-width:700px){.hero h2{font-size:28px}}
.nums{background:#0b0d12;color:#e8ebf1;margin-top:44px;padding:34px 0 40px}
.nums .hd{border-color:var(--red)}.nums .hd span{color:#fff}.live{font-style:normal;font-size:12px;color:#fca5a5;font-weight:700;letter-spacing:.04em}
.ntg{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:1px;background:#1d222d;border:1px solid #1d222d;margin-top:16px}
@media(max-width:1100px){.ntg{grid-template-columns:repeat(3,1fr)}}@media(max-width:560px){.ntg{grid-template-columns:repeat(2,1fr)}}
.nt{background:#0f131a;padding:16px 16px 10px;display:flex;flex-direction:column;gap:2px}
.nt span{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#9aa3b2;font-weight:800}
.nt b{font:900 44px/1 var(--sans);letter-spacing:-.04em;color:#fff;margin-top:6px}
.nt small{font-size:12px;color:#8b94a5}.nt em{font-style:normal;font-weight:800;color:#9aa3b2}.nt em.up{color:#4ade80}.nt em.dn{color:#f87171}
.spk{width:100%;height:38px;margin-top:8px}
.nrow{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:24px;margin-top:24px}@media(max-width:860px){.nrow{grid-template-columns:1fr}}
.nbox{border-top:1px solid #262c38;padding-top:12px}.nbox h4{font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;color:#9aa3b2;margin-bottom:8px}
.cb{display:grid;grid-template-columns:170px 1fr 44px;align-items:center;gap:12px;padding:6px 0;font-size:13.5px;color:#d7dce5}
.cb i{display:block;height:12px;background:var(--c);border-radius:1px;min-width:4px}.cb b{text-align:right;font-weight:800;color:#fff}
.cb:hover span{color:#fff;text-decoration:underline}
.cos{list-style:none;counter-reset:c}.cos li{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid #1d222d;font-size:14px}
.cos li:before{counter-increment:c;content:counter(c);font:900 20px/1 var(--sans);color:var(--red);width:22px}
.cos li span{flex:1;font-weight:700}.cos code,.dtr code{font:700 11.5px/1 ui-monospace,monospace;background:#1f2937;color:#e5e7eb;padding:3px 6px;border-radius:3px}
.cos b{color:#fff}.cos.up li span{font-weight:600;font-size:13.5px}.cos.up a:hover{color:#fff;text-decoration:underline}
.hstrip{display:grid;grid-template-columns:1fr 1fr;gap:0 24px;margin-top:22px;border-top:3px solid var(--ink)}@media(max-width:700px){.hstrip{grid-template-columns:1fr}}
.hstrip .mini h3{font-size:15.5px}
.mods{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:34px 30px;margin-top:16px}
@media(max-width:1200px){.mods{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:600px){.mods{grid-template-columns:1fr}}
.mod{border-top:4px solid var(--c);padding-top:10px}.mh{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px}
.mh>a:first-child{font-weight:900;font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--c)}
.more{font-size:12px;font-weight:800;color:var(--mut)}.more:hover{color:var(--red)}
.mod h3{font:800 19px/1.25 var(--sans);letter-spacing:-.01em;margin-top:10px}.mod h3 a:hover{color:var(--red)}
.mod .dek{color:var(--mut);font-size:14px;margin-top:6px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.mod ul{list-style:none;margin-top:10px}.mod li{border-top:1px solid var(--rule);padding:9px 0;font:700 14.5px/1.3 var(--sans)}
.mod li a:hover{color:var(--red)}.mod li span{display:block;font-size:11.5px;color:var(--mut);font-weight:600;margin-top:3px}
.dtr table{width:100%;border-collapse:collapse;font-size:13px}.dtr td{border-bottom:1px solid var(--rule);padding:8px 6px 8px 0;vertical-align:top}
.dtr td a{font-weight:600}.dtr td a:hover{color:var(--red)}.dtr .dt{color:var(--red);font-weight:900;white-space:nowrap;font-size:11.5px}
.dtr code{background:var(--tint);color:var(--ink)}
"""


# short labels so every section fits on one line of the section bar
NAV_LABEL = {"deals": "Deals", "financing": "Financing", "launches": "Launches", "marketing": "Marketing",
             "manufacturing": "Manufacturing", "pricing": "Pricing", "legal": "Legal", "earnings": "Earnings",
             "pipeline": "Pipeline", "industry": "Industry"}


_GLYPH = {
    "deals": '<path d="M-30 6 L-12 -10 L0 0 L12 -10 L30 6 M-30 6 L-14 22 M30 6 L14 22 M-6 6 L6 18" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    "launches": '<path d="M0 -32 C14 -18 14 6 6 22 H-6 C-14 6 -14 -18 0 -32Z M-6 22 L-14 32 M6 22 L14 32" fill="none" stroke="#fff" stroke-width="3.5"/><circle cy="-8" r="5" fill="none" stroke="#fff" stroke-width="3"/>',
    "marketing": '<path d="M-26 -8 H-10 L18 -24 V24 L-10 8 H-26Z M24 -10 C30 -4 30 4 24 10" fill="none" stroke="#fff" stroke-width="3.5" stroke-linejoin="round"/>',
    "manufacturing": '<path d="M-30 24 V-6 L-14 4 V-6 L2 4 V-20 H14 V24 Z" fill="none" stroke="#fff" stroke-width="3.5" stroke-linejoin="round"/>',
    "pricing": '<path d="M-24 -24 H4 L28 0 L4 24 L-24 -4Z" fill="none" stroke="#fff" stroke-width="3.5" stroke-linejoin="round"/><circle cx="-12" cy="-12" r="4" fill="#fff"/>',
    "legal": '<path d="M0 -30 V26 M-22 26 H22 M-26 -18 H26 M-26 -18 L-34 2 H-18Z M26 -18 L18 2 H34Z" fill="none" stroke="#fff" stroke-width="3.5" stroke-linejoin="round"/>',
    "earnings": '<path d="M-30 22 L-12 2 L2 12 L28 -18 M14 -18 H28 V-4" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    "pipeline": '<circle cx="-18" r="8" fill="none" stroke="#fff" stroke-width="3.5"/><circle cx="18" r="8" fill="none" stroke="#fff" stroke-width="3.5"/><path d="M-10 0 H10" stroke="#fff" stroke-width="3.5"/>',
    "industry": '<rect x="-24" y="-24" width="48" height="48" rx="6" fill="none" stroke="#fff" stroke-width="3.5"/><path d="M-12 0 H12 M0 -12 V12" stroke="#fff" stroke-width="3.5"/>',
}


_ART: dict = {}


def _cp_article(slug: str) -> dict | None:
    hit = _ART.get(slug)
    if hit and time.time() - hit[0] < 1800:
        return hit[1]
    try:
        a = _get(f"/api/cp-article/{slug}", timeout=15)
    except Exception:
        a = hit[1] if hit else None
    if a:
        _ART[slug] = (time.time(), a)
    return a


@router.post("/newsletter/subscribe", include_in_schema=False)
async def newsletter_subscribe(request: Request):
    form = await request.form()
    email = (form.get("email") or "").strip()
    ok = "1" if _subscribe(email, form.get("src") or "site") else "0"
    return RedirectResponse(f"/newsletter?ok={ok}", status_code=303)


def _subscribe(email: str, src: str) -> bool:
    """Add an address to CompePharma Daily (the list lives on VigiEye, which sends it)."""
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email or ""):
        return False
    try:
        import httpx
        r = httpx.post(VIGIEYE + "/cp/subscribe", json={"email": email, "source": f"cp:{src}"[:60]}, timeout=20)
        return r.status_code == 200
    except Exception:
        return False


@router.post("/api/newsletter", include_in_schema=False)
async def newsletter_api(request: Request):
    """JSON sign-up used by the CRM & HR app (/app)."""
    from fastapi.responses import JSONResponse
    try:
        j = await request.json()
    except Exception:
        j = {}
    email = str(j.get("email") or "").strip()
    if _subscribe(email, str(j.get("src") or "app")):
        return {"ok": True}
    return JSONResponse({"ok": False, "error": "That didn't work. Check the address and try again."}, status_code=400)


@router.get("/thumb/{beat}/{seed}.svg", include_in_schema=False)
def thumb(beat: str, seed: str):
    """Editorial illustration for a story: a duotone scene in one of five styles, varied by seed."""
    b = beat if beat in BEAT_COLOR else "industry"
    h = hashlib.sha1(seed.encode()).digest()
    col = BEAT_COLOR[b]
    style = h[0] % 5
    W, H = 640, 360
    acc = "#e4322b"
    def r(k, lo, hi):
        return lo + (h[k % 20] * 7 + k * 13) % max(1, hi - lo)
    layers = []
    # halftone dot field, fading across the frame
    for y in range(12, H, 16):
        for x in range(8 + (y // 16 % 2) * 8, W, 16):
            d = ((x - r(1, 80, 560)) ** 2 + (y - r(2, 60, 300)) ** 2) ** .5
            rad = max(0.0, 3.4 - d / 120)
            if rad > .35:
                layers.append(f'<circle cx="{x}" cy="{y}" r="{rad:.2f}" fill="#fff" fill-opacity=".16"/>')
    if style == 0:      # molecule network
        pts = [(r(3 + k * 2, 60, 580), r(4 + k * 2, 50, 310)) for k in range(9)]
        for a in range(9):
            for bb in range(a + 1, 9):
                if (pts[a][0] - pts[bb][0]) ** 2 + (pts[a][1] - pts[bb][1]) ** 2 < 210 ** 2:
                    layers.append(f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[bb][0]}" y2="{pts[bb][1]}" stroke="#fff" stroke-opacity=".35" stroke-width="3"/>')
        for k, (x, y) in enumerate(pts):
            rr = 10 + h[k] % 22
            fill = acc if k == h[9] % 9 else "#fff"
            layers.append(f'<circle cx="{x}" cy="{y}" r="{rr}" fill="{fill}" fill-opacity="{.95 if fill == acc else .85}"/>'
                          f'<circle cx="{x - rr * .3:.0f}" cy="{y - rr * .3:.0f}" r="{rr * .3:.0f}" fill="#fff" fill-opacity=".5"/>')
    elif style == 1:    # capsules and tablets
        for k in range(7):
            x, y, ang = r(3 + k, 40, 600), r(10 + k, 40, 320), h[k] % 180
            L = 70 + h[k + 5] % 80
            c1 = acc if k % 3 == 0 else "#fff"
            layers.append(f'<g transform="translate({x} {y}) rotate({ang})"><rect x="{-L / 2}" y="-18" width="{L}" height="36" rx="18" fill="{c1}" fill-opacity=".9"/>'
                          f'<rect x="0" y="-18" width="{L / 2}" height="36" rx="18" fill="{col}" fill-opacity=".85"/>'
                          f'<rect x="{-L / 2 + 8}" y="-12" width="{L / 2 - 14}" height="7" rx="3.5" fill="#fff" fill-opacity=".45"/></g>')
        for k in range(5):
            layers.append(f'<circle cx="{r(30 + k, 30, 610)}" cy="{r(40 + k, 30, 330)}" r="{18 + h[k + 9] % 14}" fill="#fff" fill-opacity=".8"/>')
    elif style == 2:    # market chart
        n = 18
        ys = [r(5 + k, 90, 290) for k in range(n)]
        ys = [int(sum(ys[max(0, k - 2):k + 1]) / len(ys[max(0, k - 2):k + 1])) for k in range(n)]
        pts = " ".join(f"{30 + k * 34},{y}" for k, y in enumerate(ys))
        for k, y in enumerate(ys):
            hh = 20 + h[k % 20] % 70
            layers.append(f'<rect x="{24 + k * 34}" y="{340 - hh}" width="14" height="{hh}" fill="#fff" fill-opacity=".14"/>')
        layers.append(f'<polygon points="30,340 {pts} {30 + (n - 1) * 34},340" fill="#fff" fill-opacity=".10"/>'
                      f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>'
                      f'<circle cx="{30 + (n - 1) * 34}" cy="{ys[-1]}" r="11" fill="{acc}"/><circle cx="{30 + (n - 1) * 34}" cy="{ys[-1]}" r="22" fill="none" stroke="{acc}" stroke-width="3" stroke-opacity=".6"/>')
        for g in range(1, 5):
            layers.append(f'<line x1="0" x2="{W}" y1="{g * 72}" y2="{g * 72}" stroke="#fff" stroke-opacity=".08"/>')
    elif style == 3:    # cells under the microscope
        for k in range(11):
            x, y, rr = r(3 + k, 20, 620), r(12 + k, 20, 340), 26 + h[k] % 46
            layers.append(f'<circle cx="{x}" cy="{y}" r="{rr}" fill="#fff" fill-opacity=".10" stroke="#fff" stroke-opacity=".5" stroke-width="2.5"/>'
                          f'<circle cx="{x + rr * .2:.0f}" cy="{y - rr * .15:.0f}" r="{rr * .32:.0f}" fill="{acc if k % 4 == 0 else "#fff"}" fill-opacity="{.9 if k % 4 == 0 else .55}"/>')
        layers.append(f'<circle cx="{W / 2}" cy="{H / 2}" r="230" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="80"/>')
    else:               # plant and supply line
        base = 300
        for k in range(6):
            x = 30 + k * 100
            hh = 60 + h[k] % 130
            layers.append(f'<rect x="{x}" y="{base - hh}" width="80" height="{hh}" fill="#fff" fill-opacity="{.12 + (k % 3) * .08:.2f}"/>')
            for w in range(3):
                layers.append(f'<rect x="{x + 10 + w * 22}" y="{base - hh + 16}" width="12" height="12" fill="#fff" fill-opacity=".45"/>')
            if k % 2 == 0:
                sh = 40 + h[k + 6] % 60
                layers.append(f'<rect x="{x + 56}" y="{base - hh - sh}" width="14" height="{sh}" fill="#fff" fill-opacity=".3"/>'
                              f'<circle cx="{x + 63}" cy="{base - hh - sh - 14}" r="{12 + h[k] % 10}" fill="#fff" fill-opacity=".18"/>')
        layers.append(f'<rect x="0" y="{base}" width="{W}" height="10" fill="#fff" fill-opacity=".5"/>')
        for k in range(9):
            layers.append(f'<rect x="{20 + k * 70}" y="{base + 18}" width="46" height="26" rx="3" fill="{acc if k == h[3] % 9 else "#fff"}" fill-opacity=".8"/>')
    ang = h[5] % 180
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="g" gradientTransform="rotate({ang} .5 .5)"><stop offset="0" stop-color="{col}"/><stop offset=".7" stop-color="#0b0f17"/><stop offset="1" stop-color="#05070b"/></linearGradient>
<radialGradient id="v" cx="50%" cy="45%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient></defs>
<rect width="{W}" height="{H}" fill="url(#g)"/>{"".join(layers)}<rect width="{W}" height="{H}" fill="url(#v)"/>
<rect x="0" y="{H - 6}" width="{W}" height="6" fill="{acc}"/></svg>"""
    return Response(svg, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


INDEXNOW_KEY = os.getenv("INDEXNOW_KEY", "9177237c1d4269414fc9178f1355df96")


@router.get("/google59c51f9757a51fb0.html", response_class=PlainTextResponse, include_in_schema=False)
def google_site_verification():
    """Google Search Console ownership file (keep it: removing it unverifies the site)."""
    return "google-site-verification: google59c51f9757a51fb0.html"


@router.get(f"/{INDEXNOW_KEY}.txt", response_class=PlainTextResponse, include_in_schema=False)
def indexnow_key():
    return INDEXNOW_KEY


@router.get("/robots.txt", response_class=PlainTextResponse, include_in_schema=False)
def robots():
    return (f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /app\nDisallow: /reader/\nSitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/news-sitemap.xml\n")


# ---- public ticker feed (same contract as VigiEye's /api/ticker) ----------------------------
# Lets partner sites (pqra.gr etc.) show CompePharma's "Coming up" FDA dates in their own tickers.
@router.get("/api/ticker", include_in_schema=False)
def api_ticker(limit: int = 20, region: str = ""):
    from fastapi.responses import JSONResponse
    limit = max(1, min(int(limit or 20), 50))
    reg = (region or "").strip().upper()
    today = date.today().isoformat()
    items = []
    for i in (_load().get("ticker") or []):
        if not i.get("date") or i["date"] < today:
            continue
        if reg and (i.get("region") or "").upper() != reg:
            continue
        items.append({"date": i["date"], "region": i.get("region") or "US", "label": i.get("label") or "",
                      "title": i.get("title") or "", "url": i.get("url") or BASE + "/"})
    items.sort(key=lambda x: x["date"])
    return JSONResponse({"items": items[:limit], "home": BASE + "/"},
                        headers={"Access-Control-Allow-Origin": "*", "Cache-Control": "public, max-age=300"})


# ---- page shell ----------------------------------------------------------------------------------------
NAV = [("news", "/news", "News"), ("outlook", "/outlook", "Outlooks"), ("stocks", "/stocks", "Stocks"), ("data", "/data/best-selling-drugs", "Medicines"), ("calendar", "/calendar", "FDA & EMA"), ("tools", "/tools", "Calculators"), ("guides", "/guides", "Guides")]


def _beatbar(active: str = "") -> str:
    return ""          # the section bar of the former news site; kept so that older page modules still import


def _mast(active: str = "") -> str:
    import medicines
    links = "".join(f'<a href="{u}"{" aria-current=" + chr(34) + "page" + chr(34) if k == active else ""}>{_e(t)}</a>' for k, u, t in NAV)
    find = "" if active == "search" else medicines.box()          # the search page has its own large box
    t = date.today()
    links += f'<a href="/filings"{" aria-current=" + chr(34) + "page" + chr(34) if active == "filings" else ""}>Newswire</a><a href="/market-analysis">Reports</a>'
    return (f'<a class="skip" href="#main">Skip to content</a><div class="ut"><div class="wrap"><span>{t.strftime("%A")}, {t.day} {t.strftime("%B %Y")}</span>'
            f'<nav aria-label="Service"><a href="/newsletter">Free morning email</a><a href="/about">About us</a><a href="/contact">Contact</a><a class="cta" href="/market-analysis">Order a market report</a></nav></div></div>'
            f'<header class="bar tb"><div class="wrap"><a href="/" class="lg0" aria-label="CompePharma home">Compe<b>Pharma</b></a><span class="strap">News and data on the business of medicines</span>{find}</div>'
            f'<nav class="sn" aria-label="Main"><div class="wrap">{links}</div></nav></header>')


def _page(title: str, desc: str, path: str, body: str, canonical: str | None = None, ld: list | None = None,
          robots: str | None = None, active: str = "", image: str = "") -> HTMLResponse:
    can = canonical or (BASE + path)
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>' for x in (ld or []))
    nav = "".join(f'<li><a href="{u}">{_e(t)}</a></li>' for _, u, t in NAV)
    return HTMLResponse(f"""<!doctype html><html lang="en" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{_e(title)}</title><meta name="description" content="{_e(desc)}"><link rel="canonical" href="{_e(can)}">{f'<meta name="robots" content="{_e(robots)}">' if robots else ""}
<meta property="og:type" content="website"><meta property="og:site_name" content="CompePharma"><meta property="og:title" content="{_e(title)}">
<meta property="og:description" content="{_e(desc)}"><meta property="og:url" content="{_e(can)}"><meta property="og:image" content="{BASE}{image or "/icon-512.png"}"><meta name="twitter:card" content="{"summary_large_image" if image else "summary"}"><link rel="alternate" type="application/rss+xml" title="CompePharma" href="{BASE}/feed.xml">
<meta name="theme-color" content="#ffffff"><link rel="icon" href="/favicon.ico?v=2" sizes="any"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png?v=2"><link rel="manifest" href="/site.webmanifest?v=2">{FONTS}<style>{CSS}</style><link rel="stylesheet" href="/static/site.css?v={CSS_V}">{lds}</head><body>
{_mast(active)}<div id="main">{body}</div>
<footer class="fx"><div class="wrap"><div class="fc"><div class="fa"><div class="lg0">Compe<b>Pharma</b></div><p>News and data on the business of medicines. Published by PQRA, Marousi, Athens.
Responsible editor: <a href="{EDITOR_URL}">{_e(EDITOR["name"])}</a>.</p></div>
<div><h2>Read and use</h2><ul>{nav}<li><a href="/filings">Newswire</a></li><li><a href="/newsletter">Free email</a></li><li><a href="/feed.xml">RSS feed</a></li></ul></div>
<div><h2>For companies</h2><ul><li><a href="/market-analysis/top-100-drugs">Five-year outlook</a></li><li><a href="/market-analysis">Order a market analysis</a></li><li><a href="/enterprise">Enterprise</a></li><li><a href="/app">CRM and HR app</a></li><li><a href="{VIGIEYE}/?utm_source=compepharma">VigiEye regulatory news</a></li></ul></div>
<div><h2>About</h2><ul><li><a href="/about">About us</a></li><li><a href="/contact">Contact</a></li><li><a href="/editorial-policy">Editorial policy</a></li><li><a href="/privacy">Privacy</a></li><li><a href="/cookies">Cookies</a></li><li><a href="/terms">Terms of use</a></li><li><a href="/disclaimer">Disclaimer</a></li></ul></div></div>
<p class="ff">© {date.today().year} PQRA. {_legal.FOOTER_NOTE}</p></div><div class="big0" aria-hidden="true">CompePharma</div></footer><script src="/static/search.js?v={CSS_V}" defer></script></body></html>""")


@router.get("/static/site.css", include_in_schema=False)
def site_css():
    from fastapi.responses import FileResponse
    return FileResponse(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "site.css"), media_type="text/css",
                        headers={"Cache-Control": "public, max-age=604800"})


@router.get("/insights/{slug}", response_class=HTMLResponse, include_in_schema=False)
def insight(slug: str, request: Request):
    """Archive of the former daily analysis. Still opens from older emails; not listed, not indexed, no ads."""
    if not re.match(r"^[a-z0-9\-]{5,120}$", slug):
        raise HTTPException(404)
    a = _cp_article(slug)
    if not a:
        raise HTTPException(404)
    secs = "".join(f'<h2>{_e(x.get("heading"))}</h2>' + "".join(f"<p>{_e(p)}</p>" for p in x.get("paragraphs") or []) for x in a.get("sections") or [])
    srcs = "".join((f'<li><a href="{_e(x["url"])}" target="_blank" rel="noopener">{_e(x.get("title"))}</a>' if str(x.get("url") or "").startswith("http") else f'<li>{_e(x.get("title"))}')
                   + f' ({_e(x.get("publisher"))}, {_e(_fmt(x.get("date", "")))})</li>' for x in a.get("sources") or [])
    body = f"""<main class="hub"><div class="wrap head"><h1>{_e(a["title"])}</h1><p class="meta">{_e(_fmt(a.get("date", "")))}. From our archive.</p></div><div class="wrap"><article class="prose">
<p class="arch">We no longer publish daily articles of this kind. This one was drafted with AI from the documents listed below and has not been updated. Our current work is in the <a href="/guides">guides</a> and <a href="/tools">calculators</a>.</p>
<p class="lead">{_e(a.get("dek"))}</p>{secs}{f'<section class="srcbox"><h2>Sources</h2><ol>{srcs}</ol></section>' if srcs else ""}<p class="na">Not investment advice.</p></article></div></main>"""
    return _page(f"{a['title'][:90]} | CompePharma archive", (a.get("dek") or a["title"])[:155], f"/insights/{slug}", body, robots="noindex,follow")


@router.get("/newsletter", response_class=HTMLResponse, include_in_schema=False)
def newsletter(ok: str = ""):
    msg = {"1": "You are on the list. The next email arrives on a weekday morning.", "0": "That did not work. Check the address and try again."}.get(ok, "")
    body = f"""<main class="hub"><div class="wrap head"><h1>The CompePharma email</h1><p>One free email on weekday mornings: the next FDA dates, new official filings with a link to each document, and one guide.</p></div>
<div class="wrap"><div class="prose">{f'<p class="arch" role="status">{_e(msg)}</p>' if msg else ""}<form method="post" action="/newsletter/subscribe" class="nlx"><input type="hidden" name="src" value="newsletter-page"><input type="email" name="email" required placeholder="Your email" aria-label="Your email"><button class="b1" type="submit">Sign up</button></form>
<p>Every email has a link to unsubscribe. We use your address for this email only. See the <a href="/privacy">privacy policy</a>.</p></div></div></main>"""
    return _page("Free pharma email: FDA dates and official filings | CompePharma", "A free weekday email with coming FDA dates, new official filings and one guide to the business of pharma.", "/newsletter", body)


@router.get("/author/{slug}", response_class=HTMLResponse, include_in_schema=False)
def author(slug: str):
    if slug != EDITOR["slug"]:
        raise HTTPException(404)
    body = f"""<main class="hub"><div class="wrap head"><h1>{_e(EDITOR["name"])}</h1><p>Responsible editor of CompePharma</p></div><div class="wrap"><article class="prose"><p class="lead">{_e(EDITOR["bio"])}</p>
<h2>What he is responsible for</h2><p>He sets the editorial rules, decides what the site publishes and answers for corrections. Texts are drafted with the help of AI language models from official sources. The <a href="/editorial-policy">editorial policy</a> explains how.</p>
<h2>Where to start</h2><ul><li><a href="/data/best-selling-drugs">The 100 best-selling medicines</a></li><li><a href="/guides">All guides</a></li><li><a href="/tools">All calculators</a></li></ul><p><a href="/contact">Write to the editor</a></p></article></div></main>"""
    ld = [{"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {**_author_ld(), "description": EDITOR["bio"],
           "worksFor": {"@type": "Organization", "name": "CompePharma", "url": BASE + "/"}}}]
    return _page(f"{EDITOR['name']}, responsible editor | CompePharma", EDITOR["bio"][:155], EDITOR_URL, body, ld=ld)


@router.get("/sitemap.xml", include_in_schema=False)
def sitemap():
    import hub
    import stocks
    body = "".join(f"<url><loc>{_e(BASE + u)}</loc></url>" for u in hub.SITEMAP + stocks.ANALYSED + ["/outlook"] + [f"/medicines/{k}" for k in __import__("medicines").SLUG])
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>', media_type="application/xml")
