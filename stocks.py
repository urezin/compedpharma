"""Stocks: a ranking that the reader controls, and a page for each company with our reading of its latest results.
The ranking is arithmetic on four facts about a company's medicines in the top 100. It is not a recommendation."""
from __future__ import annotations

import json
import os
import re
from urllib.parse import quote_plus
from datetime import date

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

import adsense
import business as _b
import hub as _h
import medicines as _m
from news_data import STORIES
from portal import _e, _page
from stocks_data import EARNINGS, LISTED

router = APIRouter()
_HERE = os.path.dirname(os.path.abspath(__file__))
MIN_SALES = 9.0          # $bn of top-100 sales needed to be ranked
WEIGHTS = [("g", "Growth", "Sales growth of its medicines, 2025 on 2024"), ("safe", "Patent safety", "Share of sales that keeps US protection until 2032"),
           ("spread", "Spread", "How little it depends on its largest medicine"), ("out", "Our 2031 scenario", "Our estimate of sales in 2031 against 2025")]
PRESETS = [("Balanced", (5, 5, 5, 5)), ("Growth first", (10, 2, 2, 6)), ("Patent safety first", (2, 10, 6, 2))]


def _slug(n: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")


def _build() -> list[dict]:
    co: dict[str, dict] = {}
    for x in _m.DRUGS:
        ps = x["company"].split(" / ")
        for p in ps:
            c = co.setdefault(p, dict(key=p, meds=[], s=0.0, s_pair=0.0, q_pair=0.0, exposed=0.0, out=0.0, top=0.0))
            v = x["s2025"] / len(ps)
            c["meds"].append(x)
            c["s"] += v
            c["top"] = max(c["top"], v)
            c["out"] += x["proj"]["base"][-1] / len(ps)
            if x.get("s2024"):
                c["s_pair"] += v
                c["q_pair"] += x["s2024"] / len(ps)
            if x.get("loe_us") and 2026 <= x["loe_us"] <= 2031:
                c["exposed"] += v
    out = []
    for k, c in co.items():
        if k not in LISTED or c["s"] < MIN_SALES:
            continue
        name, tick, where = LISTED[k]
        out.append(dict(key=k, name=name, tick=tick, where=where, slug=_slug(name), meds=c["meds"], s=c["s"], g=(c["s_pair"] / c["q_pair"] - 1) * 100 if c["q_pair"] > 0.5 * c["s"] / 1.3 else None,
                        safe=100 - c["exposed"] / c["s"] * 100, spread=100 - c["top"] / c["s"] * 100, out=(c["out"] / c["s"] - 1) * 100))
    for m, _, _ in WEIGHTS:            # percentile rank of each fact, 0 to 100
        order = sorted((c for c in out if c[m] is not None), key=lambda c: c[m])
        for i, c in enumerate(order):
            c["p_" + m] = i / (len(order) - 1) * 100
        for c in out:
            c.setdefault("p_" + m, 50.0)          # no comparable figure: middle of the field
    return out


COS = _build()
CO = {c["slug"]: c for c in COS}
BY_KEY = {c["key"]: c for c in COS}


def ranked(w=(5, 5, 5, 5)) -> list[dict]:
    t = sum(w) or 1
    return sorted(({**c, "score": sum(a * c["p_" + m] for a, (m, _, _) in zip(w, WEIGHTS)) / t} for c in COS), key=lambda c: -c["score"])


def data_json() -> str:
    return json.dumps([{"n": c["name"], "t": c["tick"], "u": f"/stocks/{c['slug']}", "s": round(c["s"], 1), "e": c["key"] in EARNINGS, **{m: None if c[m] is None else round(c[m], 1) for m, _, _ in WEIGHTS}, **{"p_" + m: round(c["p_" + m], 1) for m, _, _ in WEIGHTS}} for c in COS], ensure_ascii=False).replace("</", "<\\/")


def _pct(v, sign: bool = True) -> str:
    if v is None:
        return "n/a"
    if sign and round(v) == 0:
        return "flat"
    return f"{'+' if sign and v >= 0 else ''}{v:.0f}%"


def rows(cs, full: bool) -> str:
    o = ""
    for i, c in enumerate(cs):
        extra = f'<td class="n">{_pct(c["g"])}</td><td class="n">{_pct(c["safe"], False)}</td><td class="n">{_pct(c["spread"], False)}</td><td class="n">{_pct(c["out"])}</td>' if full else ""
        o += f'<tr><td class="rk">{i + 1}</td><td><a href="/stocks/{c["slug"]}"><b>{_e(c["name"])}</b></a><small>{c["tick"]}</small></td><td class="sc"><i style="width:{c["score"]:.0f}%"></i><span>{c["score"]:.0f}</span></td>{extra}</tr>'
    return o


def sliders(idp: str) -> str:
    return "".join(f'<label><span>{_e(t)}<small>{_e(d)}</small></span><input type="range" min="0" max="10" value="5" data-w="{m}" aria-label="{_e(t)}: how much it counts"></label>' for m, t, d in WEIGHTS)


NOTE = "This is arithmetic on four facts about each company's medicines in our top-100 database. It ignores the share price, debt, the pipeline and everything else. It is not a recommendation to buy or sell."


def widget() -> str:
    """Small version for the front page."""
    return f"""<div class="pk" data-picker data-n="5"><div class="pkh"><h2>Stock picker</h2><p>Move the sliders. The ranking is yours.</p></div><div class="pkw">{sliders("h")}</div>
<table class="pkt"><tbody data-list>{rows(ranked()[:5], False)}</tbody></table><a class="b1" href="/stocks">Open the stock picker</a><p class="pkn">Not a recommendation. <a href="/stocks#how">How it works</a></p></div>"""


def _chip(e) -> str:
    return f'<span class="chip c-{e["guide"].lower()}">Forecast {e["guide"].lower()}</span>'


def cards(n: int = 6) -> str:
    es = sorted(EARNINGS.items(), key=lambda kv: kv[1]["date"], reverse=True)[:n]
    return "".join(f'<li><a href="/stocks/{BY_KEY[k]["slug"]}#results"><span class="ec1"><b>{_e(BY_KEY[k]["name"])}</b>{_chip(e)}</span><strong>{_e(e["rev"])}<em>{_pct(e["growth"])}</em></strong><p>{_e(e["line"])}</p><small>{_e(e["period"])}</small></a></li>' for k, e in es if k in BY_KEY)


@router.get("/stocks", response_class=HTMLResponse, include_in_schema=False)
def stocks():
    pre = "".join(f'<button type="button" data-preset="{",".join(map(str, w))}">{_e(t)}</button>' for t, w in PRESETS)
    body = f"""<main class="hub"><div class="wrap head"><h1>Stock picker</h1><p>Rank {len(COS)} listed drugmakers by what matters to you. Move the sliders and the order changes. Click a company for its medicines and our reading of its latest results.</p></div>
<div class="wrap pkfull" data-picker data-n="99"><aside class="pkside"><h2>What counts for you?</h2><div class="pkw">{sliders("f")}</div><div class="pre"><span>Or start from</span>{pre}</div></aside>
<div><div class="tw"><table class="pkt full"><thead><tr><th></th><th>Company</th><th>Your score</th><th>Growth</th><th>Patent safety</th><th>Spread</th><th>2031 scenario</th></tr></thead><tbody data-list>{rows(ranked(), True)}</tbody></table></div>
<p class="note">{NOTE}</p></div></div>
{adsense.unit()}
<section class="wrap ern"><div class="nh"><h2>Latest results, read line by line</h2></div><ul class="ecards">{cards()}</ul></section>
<div class="wrap"><article class="prose" id="how"><h2>How the ranking works</h2><p>We look at each company's medicines among the 100 best-selling in the world and work out four facts.</p>
<ul><li><b>Growth.</b> Sales of those medicines in 2025 against 2024, where both years were reported. Where too few were, we show n/a and place the company in the middle.</li><li><b>Patent safety.</b> The share of those sales in medicines that keep US protection until at least 2032. The dates are our estimates.</li>
<li><b>Spread.</b> 100% minus the share of the largest medicine. A company that lives on one product scores low.</li><li><b>Our 2031 scenario.</b> Our base estimate of those medicines' sales in 2031 against 2025. It is a scenario, not a company forecast, and it is already too low for Mounjaro.</li></ul>
<p>Each fact is turned into a position from 0 (lowest of the {len(COS)}) to 100 (highest). Your score is the average of the four positions, weighted by your sliders. Where two companies share a medicine, each gets half of its sales.</p>
<h2>What it cannot tell you</h2><p>A high score does not mean a share is cheap, and a low score does not mean it is expensive. The ranking knows nothing about the share price, debt, costs, medicines outside the top 100 or medicines still in trials. Companies with less than ${MIN_SALES:.0f}bn of sales in the top 100 are left out. Use it to decide what to read next.</p>{_h.NOT_ADVICE}
{_h._sources([("CompePharma, the 100 best-selling medicines, with a source for each figure", _h.DATA_PATH), ("CompePharma, five-year outlook and method", "/market-analysis/top-100-drugs#method")])}</article></div></main>
<script type="application/json" id="picker-data">{data_json()}</script><script src="/static/picker.js?v={_h.JS_V}" defer></script>"""
    return _page("Pharma stock picker: rank drugmakers your way | CompePharma", f"Rank {len(COS)} listed drugmakers by growth, patent safety and spread of their medicines. Free, with the method explained. Not investment advice.", "/stocks", body, active="stocks")


@router.get("/stocks/{slug}", response_class=HTMLResponse, include_in_schema=False)
def company(slug: str):
    c = CO.get(slug)
    if not c:
        raise HTTPException(404)
    e = EARNINGS.get(c["key"])
    pos = {x["slug"]: i + 1 for i, x in enumerate(ranked())}[slug]
    big = max(c["meds"], key=lambda x: x["s2025"] / len(x["company"].split(" / ")))
    facts = [("Sales in our top 100", f"${c['s']:.1f}bn", f"{len(c['meds'])} medicines, 2025"), ("Growth", _pct(c["g"]), "2025 on 2024"), ("Patent safety", _pct(c["safe"], False), "of sales protected in the US until 2032"),
             ("Largest medicine", _m.name(big), f"{100 - c['spread']:.0f}% of these sales")]
    meds = "".join(f'<li><a href="/medicines/{_m.slug(x)}"><b>{_e(_m.name(x))}</b><span>{_e(_m.WHAT.get(x["ta"], "a medicine")[2:].lstrip("n ").capitalize())}{", US protection to " + str(x["loe_us"]) if x.get("loe_us") and x["loe_us"] >= 2026 else ""}</span><em>${x["s2025"]:.1f}bn</em></a></li>' for x in c["meds"])
    res = ""
    if e:
        d = date.fromisoformat(e["date"])
        tr = "".join(f"<div><span>{_e(a)}</span><b>{_e(b)}</b><b>{_e(g)}</b></div>" for a, b, g in e["rows"])
        li = lambda xs: "".join(f"<li>{_e(x)}</li>" for x in xs)
        res = f"""<section id="results" class="res"><p class="resk">{_e(e["period"])}, reported {d.day} {d.strftime("%B %Y")} {_chip(e)}</p><h2>{_e(e["line"])}</h2>
<div class="rt"><div class="rth"><span></span><b>Quarter</b><b>On a year before</b></div>{tr}</div>
<div class="gw"><div class="good"><h3>What went well</h3><ul>{li(e["good"])}</ul></div><div class="wat"><h3>What to be careful about</h3><ul>{li(e["watch"])}</ul></div></div>
<h3>The forecast</h3><p>{_e(e["guidance"])}</p><h3>What to watch next</h3><p>{_e(e["next"])}</p>
<p class="resp">Our reading of the company's own results release, written with AI assistance and checked against it on 1 January 2027. We did not use the recording of the call with analysts. {_h.NOT_ADVICE[14:-4]}</p>{_h._sources(e["sources"])}</section>"""
    st = [s for s in STORIES if re.search(r"\b" + re.escape(c["name"].split()[0]) + r"\b", s["title"] + s["dek"] + s["body"])][:4]
    body = f"""<main class="hub"><div class="wrap head med"><nav class="crumb" aria-label="Breadcrumb"><a href="/stocks">Stocks</a> / <span>{_e(c["name"])}</span></nav><h1>{_e(c["name"])}</h1>
<p>{_e(c["tick"])}, traded in {_e(c["where"])}. Number {pos} of {len(COS)} in the <a href="/stocks">stock picker</a> with balanced settings.</p></div>
<div class="wrap"><dl class="mf">{"".join(f'<div><dt>{a}</dt><dd><b>{_e(b)}</b><span>{_e(x)}</span></dd></div>' for a, b, x in facts)}</dl></div>
<div class="wrap medg"><div>{res or '<p class="arch">We have not analysed this company&#39;s latest results yet. The facts above come from our database of the 100 best-selling medicines.</p>'}
{adsense.unit()}{f'<h2>In the news</h2><ul class="gs">' + "".join(f'<li><a href="/news/{s["slug"]}"><b>{_e(s["title"])}</b><span>{_e(s["dek"])}</span></a></li>' for s in st) + "</ul>" if st else ""}</div>
<aside><h2>Its medicines in the top 100</h2><ul class="ml">{meds}</ul><div class="ord"><h2>Need more depth?</h2><p>A five-year report on any of these medicines: sales in three cases, competitors, patents, price.</p><p><b>{_b.PRICE_STANDARD}</b> for one, <b>{_b.PRICE_PACK}</b> for five</p><a class="b1" href="/market-analysis?q={quote_plus(c["name"])}#catalogue">Order a report</a></div></aside></div></main>"""
    t = f"{c['name']} ({c['tick']}): results and medicines" if e else f"{c['name']} ({c['tick']}): medicines and patents"
    return _page(_h._t(t), (e["line"] if e else f"{c['name']}: its medicines among the 100 best-selling, their growth and patent dates.")[:158], f"/stocks/{slug}", body, active="stocks", robots=None if e else "noindex,follow")


@router.get("/static/picker.js", include_in_schema=False)
def picker_js():
    return FileResponse(os.path.join(_HERE, "static", "picker.js"), media_type="text/javascript", headers={"Cache-Control": "public, max-age=604800"})


ANALYSED = [f"/stocks/{BY_KEY[k]['slug']}" for k in EARNINGS if k in BY_KEY]
