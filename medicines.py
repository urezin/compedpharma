"""One page per medicine in the top 100, and the site search. Both are built from data that the site already holds.
Medicine pages are for finding your way: they are not indexed and carry no ads."""
from __future__ import annotations

import json
import os
import re
from urllib.parse import quote_plus
import unicodedata

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

import business as _b
import hub as _h
import news_art
from news_data import STORIES, TOPICS
from portal import _e, _page

router = APIRouter()
_HERE = os.path.dirname(os.path.abspath(__file__))
WHAT = {"Oncology": "a cancer medicine", "Immunology & inflammation": "a medicine for immune diseases", "Diabetes & obesity": "a medicine for diabetes or obesity", "Cardiovascular & renal": "a heart or kidney medicine",
        "Neurology": "a medicine for the brain and nerves", "Vaccines": "a vaccine", "Infectious disease & HIV": "a medicine for infections", "Respiratory": "a lung medicine", "Rare disease": "a medicine for rare diseases",
        "Ophthalmology": "an eye medicine", "Haematology": "a blood medicine"}
# Medicines that leave the negotiated list (CMS, selected drugs page, read on 1 January 2027).
MEDICARE = {**{k: ("Ended", "applied in 2026 only") for k in ("Entresto", "Stelara", "Xarelto")}, **{k: ("Ends in 2027", "no longer applies from 2028") for k in ("Farxiga", "Januvia", "Ofev", "Pomalyst")},
            "Xolair": ("None", "chosen, but leaves without a price")}
DRUGS = _h._D["drugs"]


def name(x) -> str:
    return re.split(r"[/(+]", x["brand"])[0].strip()


def slug(x) -> str:
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", name(x)).encode("ascii", "ignore").decode().lower()).strip("-")


SLUG = {slug(x): x for x in DRUGS}
assert len(SLUG) == len(DRUGS), "two medicines share an address"
_h.MEDICINE_URL.update({x["brand"]: f"/medicines/{k}" for k, x in SLUG.items()})


def _plain(note: str) -> str:
    for a, b in (("IRA (Part B) price", "Medicare price"), ("IRA price", "Medicare price"), ("LOE", "end of protection"), ("China VBP", "price tenders in China"), ("MFN deal", "price deal with the US government"), ("nAMD/DME", "eye diseases"), ("~", "about ")):
        note = note.replace(a, b)
    return re.sub(r"(\d)-(\d)", r"\1 to \2", note).replace("-29 to 33%", "down 29 to 33%")


def _news(x) -> list:
    return [s for s in STORIES if re.search(r"\b" + re.escape(name(x)) + r"\b", s["title"] + s["dek"] + s["body"])]


def _owners(x) -> str:
    import stocks
    cs = [stocks.BY_KEY[p] for p in x["company"].split(" / ") if p in stocks.BY_KEY]
    return ('<h2>Who sells it</h2><ul class="ml">' + "".join(f'<li><a href="/stocks/{c["slug"]}"><b>{_e(c["name"])}</b><span>{c["tick"]}, results and other medicines</span><em></em></a></li>' for c in cs) + "</ul>") if cs else ""


def _rows(xs) -> str:
    return "".join(f'<li><a href="/medicines/{slug(y)}"><b>{_e(name(y))}</b><span>{_e(y["company"])}</span><em>${y["s2025"]:.1f}bn</em></a></li>' for y in xs)


@router.get("/medicines/{key}", response_class=HTMLResponse, include_in_schema=False)
def medicine(key: str):
    x = SLUG.get(key)
    if not x:
        raise HTTPException(404)
    n, s5, s4, loe, ira = name(x), x["s2025"], x.get("s2024"), x.get("loe_us"), x.get("ira")
    place = {1: "more than any other medicine in the world", 2: "second in the world"}.get(x["rank"], f"number {x['rank']} in the world")
    ch = round((s5 / s4 - 1) * 100) if s4 else None
    facts = [("Sales in 2025", f"${s5:.1f}bn", f"Number {x['rank']} of 100"),
             ("Change in a year", "n/a" if ch is None else f"{'+' if ch >= 0 else ''}{ch}%", f"from ${s4:.1f}bn in 2024" if s4 else "no comparable figure for 2024"),
             ("US protection", "None left" if loe and loe < 2026 else "Ending now" if loe == 2026 else f"Until {loe}" if loe else "Past 2031", f"ended in {loe}" if loe and loe < 2026 else "rivals from 2026, our estimate" if loe == 2026 else "our estimate"),
             ("Medicare price", *MEDICARE.get(n, (f"{'Since' if ira[0] <= 2027 else 'From'} {ira[0]}", "negotiated by the US government") if ira else ("None", "no negotiated price announced")))]
    rows = ([("2024", s4, f"{s4:.1f}")] if s4 else []) + [("2025", s5, f"{s5:.1f}")] + [(str(y), v, f"{v:.1f}") for y, v in zip(_h._D["years"], x["proj"]["base"])]
    chart = news_art.art({"art": dict(tone="foil", kind="columns", solid=("2024", "2025"), rows=rows, label=f"{n}: sales by year in billions of dollars, reported to 2025 and our base scenario to 2031")})
    same = [y for y in DRUGS if y["ta"] == x["ta"] and y is not x][:6]
    co = [y for y in DRUGS if y is not x and set(y["company"].split(" / ")) & set(x["company"].split(" / "))][:6]
    st = _news(x)
    warn = '<p class="arch"><b>Our 2026 figure is too low.</b> Mounjaro sold $29.3bn in the first nine months of 2026. <a href="/news/mounjaro-passes-keytruda">Read the story</a>.</p>' if n == "Mounjaro" else ""
    body = f"""<main class="hub"><div class="wrap head med"><nav class="crumb" aria-label="Breadcrumb"><a href="{_h.DATA_PATH}">Medicines</a> / <span>{_e(n)}</span></nav><h1>{_e(n)}</h1>
<p>{_e(n)} ({_e(x['inn'])}) is {WHAT.get(x['ta'], 'a medicine')} from {_e(x['company'])}. It sold ${s5:.1f}bn in 2025, {place}.</p></div>
<div class="wrap"><dl class="mf">{"".join(f'<div><dt>{a}</dt><dd><b>{_e(b)}</b><span>{_e(c)}</span></dd></div>' for a, b, c in facts)}</dl>{warn}</div>
<div class="wrap medg"><div><h2>Sales by year</h2><p class="wn">Billions of US dollars. Red is what the company reported. White is our base scenario, an estimate.</p><div class="medc">{chart}</div>
{f'<p class="medn"><b>Behind the scenario:</b> {_e(_plain(x["note"]))}.</p>' if x.get("note") else ""}<p class="medn">{f'<a href="{_e(x["src"])}" target="_blank" rel="noopener">Open the company document</a> for the 2025 figure. ' if str(x.get("src") or "").startswith("http") else ""}<a href="/market-analysis/top-100-drugs#method">How we make the scenarios</a>.</p>
{f'<h2>News about {_e(n)}</h2><ul class="gs">' + "".join(f'<li><a href="/news/{s["slug"]}"><b>{_e(s["title"])}</b><span>{_e(s["dek"])}</span></a></li>' for s in st) + "</ul>" if st else ""}</div>
<aside><div class="ord"><h2>Need the full picture?</h2><p>A five-year report on {_e(n)}: sales in three cases, competitors, patents, price and access. PDF and Excel.</p><p><b>{_b.PRICE_STANDARD}</b>, ready in {_b.DELIVERY_STANDARD}</p><a class="b1" href="/market-analysis?product={quote_plus(n)}#order">Order this report</a></div>
{_owners(x)}<h2>Same area</h2><ul class="ml">{_rows(same)}</ul>{f'<h2>Same company</h2><ul class="ml">{_rows(co)}</ul>' if co else ""}<p><a class="all" href="/tools/loss-of-exclusivity-calculator">What happens after the patent?</a></p></aside></div></main>"""
    return _page(_h._t(f"{n}: sales, patent and forecast"), f"{n} from {x['company']}: 2025 sales, scenarios to 2031 and when US protection ends.", f"/medicines/{key}", body, active="data", robots="noindex,follow")


# ---- search ------------------------------------------------------------------------------------------
ORDER = ["Stock", "Medicine", "News", "Calculator", "Guide", "Company", "FDA date", "Page"]


def index() -> list[dict]:
    o = [dict(k="Medicine", t=name(x), s=f"{x['inn']}, {x['company']}", u=f"/medicines/{slug(x)}", x=f"{x['brand']} {x['ta']}") for x in DRUGS]
    cos: dict[str, int] = {}
    for x in DRUGS:
        for c in x["company"].split(" / "):
            cos[c] = cos.get(c, 0) + 1
    o += [dict(k="Company", t=c, s=f"{v} of the 100 best-selling medicines", u=f"{_h.DATA_PATH}?company={c.replace('&', '%26').replace(' ', '+')}", x="") for c, v in cos.items()]
    import stocks
    o = [dict(k="Stock", t=f"{c['name']} ({c['tick']})", s="Results, medicines and patents", u=f"/stocks/{c['slug']}", x=c["key"]) for c in stocks.COS] + o
    o += [dict(k="News", t=s["title"], s=TOPICS[s["topics"][0]], u=f"/news/{s['slug']}", x=s["dek"]) for s in STORIES]
    o += [dict(k="Calculator", t=t["q"], s=t["name"], u=f"/tools/{t['slug']}", x=t["desc"]) for t in _h.TOOLS]
    o += [dict(k="Guide", t=g["title"], s=g["short"], u=f"/guides/{g['slug']}", x=g["desc"]) for g in _h.GUIDE.values()]
    o += [dict(k="FDA date", t=str(i.get("title")), s=_h._fmt(i["date"]), u="/calendar", x="pdufa decision") for i in _h._dates(40)]
    o += [dict(k="Page", t=t, s=s, u=u, x=x) for t, s, u, x in (("Stock picker", "Rank drugmakers your way", "/stocks", "shares invest ranking screener"), ("Order a market report", f"from {_b.PRICE_STANDARD}", "/market-analysis", "buy price analysis forecast"), ("FDA and EMA calendar", "Coming decisions and meetings", "/calendar", "pdufa dates approval ema chmp europe opinion"), ("Newswire", "Official filings", "/filings", "sec recall"),
                                                               ("Free email", "Every weekday morning", "/newsletter", "newsletter subscribe"), ("Contact", "Write to us", "/contact", "email phone correction"), ("CRM and HR app", "Software for teams", "/app", "login sign in"))]
    return o


def _find(q: str) -> list[dict]:
    w = [t for t in re.split(r"\W+", q.lower()) if t]
    out = []
    for i in index():
        t, rest = i["t"].lower(), (i["t"] + " " + i["s"] + " " + i["x"]).lower()
        if w and all(a in rest for a in w):
            out.append((0 if t.startswith(q.lower()) else 1 if all(a in t for a in w) else 2, ORDER.index(i["k"]), i))
    return [i for _, _, i in sorted(out, key=lambda r: r[:2])]


@router.get("/search.json", include_in_schema=False)
def search_json():
    return JSONResponse(index(), headers={"Cache-Control": "public, max-age=900"})


@router.get("/search", response_class=HTMLResponse, include_in_schema=False)
def search(q: str = ""):
    q = q.strip()[:80]
    r = _find(q) if q else []
    lst = "".join(f'<li><a href="{_e(i["u"])}"><em>{i["k"]}</em><b>{_e(i["t"])}</b><span>{_e(i["s"])}</span></a></li>' for i in r[:60])
    msg = f"{len(r)} {'result' if len(r) == 1 else 'results'} for \u201c{_e(q)}\u201d" if r else f"Nothing found for \u201c{_e(q)}\u201d. Check the spelling, or try the ingredient or the company." if q else "Type a medicine, a company or a question."
    more = (f'<div class="ord wide"><h2>Need a medicine that is not here?</h2><p>We can write a five-year market report on any medicine in the EU and US catalogue.</p><a class="b1" href="/market-analysis?q={quote_plus(q)}#catalogue">Find it in the catalogue</a></div>')
    body = f"""<main class="hub"><div class="wrap head"><h1>Search</h1>{box(q, big=True)}<p class="sm">{msg}</p></div><div class="wrap"><ul class="sr">{lst}</ul>{more}</div></main>"""
    return _page("Search | CompePharma", "Search medicines, companies, news, calculators and guides.", "/search", body, robots="noindex,follow", active="search")


def box(q: str = "", big: bool = False) -> str:
    return (f'<form class="sb{" lg1" if big else ""}" action="/search" role="search" data-search><input type="search" name="q" value="{_e(q)}" placeholder="{"Medicine or company" if big else "Find"}" aria-label="Search medicines, companies, news, calculators and guides" autocomplete="off">'
            f'<button type="submit">{"Search" if big else "<svg viewBox=%s0 0 24 24%s aria-hidden=%strue%s><circle cx=%s10.5%s cy=%s10.5%s r=%s6.5%s/><path d=%sM15.5 15.5 21 21%s/></svg>" % ((chr(34),) * 12) + "<span class=vh>Search</span>"}</button></form>')


@router.get("/static/search.js", include_in_schema=False)
def search_js():
    return FileResponse(os.path.join(_HERE, "static", "search.js"), media_type="text/javascript", headers={"Cache-Control": "public, max-age=604800"})


def tablets_json(n: int = 40) -> str:
    return json.dumps([{"b": name(x), "c": x["company"], "s": x["s2025"], "a": x["ta"], "u": f"/medicines/{slug(x)}"} for x in DRUGS[:n]], ensure_ascii=False).replace("</", "<\\/")
