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


# Scenarios rebased where the year now under way has already overtaken them. Mounjaro sold $29.3bn in the first nine months of 2026
# ($10.7bn in the third quarter). We assume the fourth quarter equals the third, start 2026 at $40.0bn and keep each scenario's own growth after that.
REBASE = {"Mounjaro": 40.0}
for _x in DRUGS:
    _v = REBASE.get(name(_x))
    if _v and not _x.get("rebased"):
        _x["proj"] = {k: [round(_v * y / v[0], 3) for y in v] for k, v in _x["proj"].items()}
        _x["rebased"] = True
YEARS = [2025] + list(_h._D["years"])
END = YEARS[-1]


def base(x) -> list:
    return [x["s2025"]] + list(x["proj"]["base"])


def change(x) -> float:
    return (x["proj"]["base"][-1] / x["s2025"] - 1) * 100


RANK31 = {name(x): i for i, x in enumerate(sorted(DRUGS, key=lambda x: -x["proj"]["base"][-1]), 1)}


def verdict(x) -> str:
    c, loe, ser = change(x), x.get("loe_us"), base(x)
    pk = YEARS[ser.index(max(ser))]
    if c <= -40:
        v = "Heading over the patent cliff" if loe and loe <= END else "In steep decline"
    elif c <= -5:
        v = "In decline"
    elif c < 5:
        v = "Holding steady"
    elif c < 25:
        v = "Growing"
    else:
        v = "Growing strongly"
    return f"Peaks in {pk}, then declines" if 2025 < pk < END and c < 5 else v


def _pc(v: float) -> str:
    return "0%" if abs(v) < 0.5 else f"{'+' if v >= 0 else ''}{v:.0f}%"


def fan(x) -> str:
    """Reported sales and the three scenarios as one line chart with the range shaded."""
    s4, ser, lo, hi = x.get("s2024"), base(x), [x["s2025"]] + list(x["proj"]["low"]), [x["s2025"]] + list(x["proj"]["high"])
    ys = ([2024] if s4 else []) + YEARS
    top = max(hi + ser + ([s4] if s4 else [])) * 1.12
    L, R, T, B = 96, 960, 40, 470
    X = lambda y: L + (y - ys[0]) / (ys[-1] - ys[0]) * (R - L)
    Y = lambda v: B - v / top * (B - T)
    t = lambda x_, y_, s_, size=24, w=500, a="start", f="#15181d": f'<text x="{x_:.0f}" y="{y_:.0f}" font-size="{size}" font-weight="{w}" fill="{f}" text-anchor="{a}" style="font-family:var(--sans,Arial,sans-serif)">{s_}</text>'
    step = next(k for k in (1, 2, 5, 10, 20, 25, 50) if top / k <= 5)
    g = "".join(f'<path d="M{L} {Y(v):.0f}H{R}" stroke="#dcdfe4" stroke-width="2"/>' + t(L - 14, Y(v) + 8, f"${v}bn", 22, 500, "end", "#5b6470") for v in range(0, int(top) + 1, step))
    g += "".join(t(X(y), B + 40, y, 23, 700 if y in (2025, END) else 500, "middle") for y in ys)
    band = "M" + " L".join(f"{X(y):.0f} {Y(v):.0f}" for y, v in zip(YEARS, hi)) + " L" + " L".join(f"{X(y):.0f} {Y(v):.0f}" for y, v in reversed(list(zip(YEARS, lo)))) + "z"
    line = lambda pts, c, w, d="": f'<path d="M{" L".join(f"{X(y):.0f} {Y(v):.0f}" for y, v in pts)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {d}/>'
    g += f'<path d="{band}" fill="#d0112b" opacity=".13"/>' + line(list(zip(YEARS, hi)), "#d0112b", 2, 'stroke-dasharray="6 8"') + line(list(zip(YEARS, lo)), "#d0112b", 2, 'stroke-dasharray="6 8"')
    if s4:
        g += line([(2024, s4), (2025, x["s2025"])], "#15181d", 7) + f'<circle cx="{X(2024):.0f}" cy="{Y(s4):.0f}" r="8" fill="#15181d"/>'
    g += line(list(zip(YEARS, ser)), "#d0112b", 7) + "".join(f'<circle cx="{X(y):.0f}" cy="{Y(v):.0f}" r="7" fill="#d0112b"/>' for y, v in list(zip(YEARS, ser))[1:])
    g += f'<circle cx="{X(2025):.0f}" cy="{Y(x["s2025"]):.0f}" r="10" fill="#15181d"/>' + t(X(2025), Y(x["s2025"]) - 20, f"${x['s2025']:.1f}bn", 25, 800, "middle")
    ends = sorted([(hi[-1], "High", 500), (ser[-1], "Base", 800), (lo[-1], "Low", 500)], key=lambda e: -e[0])
    yy = None
    for v, lab, w in ends:
        y0 = Y(v) + 9 if yy is None else max(Y(v) + 9, yy + 30)
        g += t(R + 16, y0, f"{lab} ${v:.1f}bn", 24 if w == 800 else 21, w, "start", "#d0112b" if w == 800 else "#5b6470")
        yy = y0
    loe = x.get("loe_us")
    if loe and ys[0] < loe <= END:
        g += f'<path d="M{X(loe):.0f} {T}V{B}" stroke="#15181d" stroke-width="2" stroke-dasharray="3 7"/>' + t(X(loe) + (-8 if loe > 2029 else 8), T + 16, "US protection ends", 20, 600, "end" if loe > 2029 else "start")
    return (f'<svg class="nart" viewBox="0 0 1200 540" role="img" aria-label="{_e(name(x))}: reported sales to 2025 and low, base and high scenarios to {END}" xmlns="http://www.w3.org/2000/svg">'
            f'<rect width="1200" height="540" fill="#fff"/>{g}</svg>')


def drivers(x) -> list:
    n, s5, s4, loe, ser = name(x), x["s2025"], x.get("s2024"), x.get("loe_us"), dict(zip(YEARS, base(x)))
    out = []
    if s4:
        g = (s5 / s4 - 1) * 100
        out.append(("Momentum", f"Sales {'rose' if g >= 0.5 else 'fell' if g <= -0.5 else 'were flat'}{f' {abs(g):.0f}%' if abs(g) >= 0.5 else ''} in 2025, from ${s4:.1f}bn to ${s5:.1f}bn."))
    if loe and loe < 2026:
        out.append(("Patents", f"US protection ended in {loe}, so copies are already on the market and the decline is under way."))
    elif loe and loe <= END:
        a, b = max(loe - 1, 2025), min(loe + 2, END)
        out.append(("Patents", f"US protection ends in {loe} by our estimate. In the base case sales go from ${ser[a]:.1f}bn in {a} to ${ser[b]:.1f}bn in {b}."))
    else:
        out.append(("Patents", f"We see no loss of US protection before {END + 1}, so these scenarios contain no patent cliff."))
    if x.get("loe_x"):
        out.append(("Outside the US", f"Protection in the main markets outside the US ends in {x['loe_x']} by our estimate."))
    if x.get("ira"):
        y = x["ira"][0]
        out.append(("US price", f"A price negotiated by Medicare {'has applied since' if y <= 2027 else 'applies from'} {y}. It lowers what the company earns on older patients in the US."))
    same = [y for y in DRUGS if y["ta"] == x["ta"] and y is not x]
    if same:
        f = max(same, key=change)
        out.append(("Competition", f"{len(same)} other medicines in our top 100 are in the same field. The fastest grower among them in our scenarios is {name(f)} ({_pc(change(f))} to {END})."))
    if x.get("rebased"):
        out.append(("Model", f"Rebased on 2026: the first nine months brought $29.3bn, so the scenarios start from about ${x['proj']['base'][0]:.0f}bn for the year and keep their own growth after that."))
    elif x.get("note"):
        out.append(("Model", _plain(x["note"]) + "."))
    return out


def swings(x) -> tuple:
    loe, c = x.get("loe_us"), change(x)
    if loe and loe <= END:
        up = ["Copies arrive later or more slowly than assumed, through patent settlements or limited supply.", "New uses or new forms of the medicine keep patients on the brand."]
        down = ["Copies arrive earlier, or several arrive at once.", "Deeper price cuts to defend market share."]
    else:
        up = ["Approval in new uses and wider reimbursement.", "More supply, or faster uptake outside the US."]
        down = ["A new rival in the same field, or a better result from one.", "Price cuts, in the US or in Europe.", "A safety finding that narrows use."]
    if x.get("ira") and x["ira"][0] > 2026:
        down.append("A lower Medicare price than we assume.")
    return up, down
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
    b, lo, hi = x["proj"]["base"], x["proj"]["low"], x["proj"]["high"]
    c = change(x)
    cagr = ((b[-1] / s5) ** (1 / (END - 2025)) - 1) * 100
    facts = [("Sales in 2025", f"${s5:.1f}bn", f"Number {x['rank']} of 100"),
             (f"Base case, {END}", f"${b[-1]:.1f}bn", f"{_pc(c)} on 2025, {_pc(cagr)} a year"),
             (f"Range in {END}", f"${lo[-1]:.1f}bn to ${hi[-1]:.1f}bn", "low case to high case"),
             ("US protection", "None left" if loe and loe < 2026 else "Ending now" if loe == 2026 else f"Until {loe}" if loe else f"Past {END}", f"ended in {loe}" if loe and loe < 2026 else "our estimate"),
             ("Medicare price", *MEDICARE.get(n, (f"{'Since' if ira[0] <= 2027 else 'From'} {ira[0]}", "negotiated by the US government") if ira else ("None", "no negotiated price announced")))]
    r31 = RANK31[n]
    tab = "".join(f"<tr><td>{y}</td><td>${l:.1f}bn</td><td><b>${m:.1f}bn</b></td><td>${h:.1f}bn</td></tr>" for y, l, m, h in zip(YEARS[1:], lo, b, hi))
    up, down = swings(x)
    same = [y for y in DRUGS if y["ta"] == x["ta"] and y is not x][:6]
    co = [y for y in DRUGS if y is not x and set(y["company"].split(" / ")) & set(x["company"].split(" / "))][:6]
    st = _news(x)
    body = f"""<main class="hub"><div class="wrap head med"><nav class="crumb" aria-label="Breadcrumb"><a href="/outlook">Outlooks</a> / <span>{_e(n)}</span></nav><p class="vd">Outlook to {END}: {_e(verdict(x))}</p><h1>{_e(n)}</h1>
<p>{_e(n)} ({_e(x['inn'])}) is {WHAT.get(x['ta'], 'a medicine')} from {_e(x['company'])}. It sold ${s5:.1f}bn in 2025, {place}. Our base case for {END} is ${b[-1]:.1f}bn.</p></div>
<div class="wrap"><dl class="mf ol5">{"".join(f'<div><dt>{a}</dt><dd><b>{_e(v)}</b><span>{_e(w)}</span></dd></div>' for a, v, w in facts)}</dl></div>
<div class="wrap medg"><div><h2>Sales outlook</h2><p class="wn">Billions of US dollars. Black is what the company reported. Red is our base case, with the low and high cases as the shaded range. All three are estimates.</p><div class="medc">{fan(x)}</div>
<h2>Our prediction</h2><p class="pred">We expect {_e(n)} to sell about <b>${b[-1]:.1f}bn in {END}</b>, {abs(c):.0f}% {"more" if c >= 0 else "less"} than in 2025. The low case is ${lo[-1]:.1f}bn and the high case ${hi[-1]:.1f}bn.
Among today's 100 best sellers it would be number {r31} in {END}, {"unchanged" if r31 == x["rank"] else f"from number {x['rank']} now"}.</p>
<h2>What drives it</h2><dl class="drv">{"".join(f"<div><dt>{_e(k)}</dt><dd>{_e(v)}</dd></div>" for k, v in drivers(x))}</dl>
<h2>What could change the picture</h2><div class="gw"><div class="good"><h3>Higher than our base case if</h3><ul>{"".join(f"<li>{_e(u)}</li>" for u in up)}</ul></div><div class="watch"><h3>Lower if</h3><ul>{"".join(f"<li>{_e(u)}</li>" for u in down)}</ul></div></div>
<h2>The three cases, year by year</h2><div class="tw"><table class="plain sc3"><thead><tr><th>Year</th><th>Low</th><th>Base</th><th>High</th></tr></thead><tbody><tr><td>2025, reported</td><td></td><td><b>${s5:.1f}bn</b></td><td></td></tr>{tab}</tbody></table></div>
<p class="medn">{f'<a href="{_e(x["src"])}" target="_blank" rel="noopener">Open the company document</a> for the 2025 figure. ' if str(x.get("src") or "").startswith("http") else ""}<a href="/market-analysis/top-100-drugs#method">How we make the scenarios</a>. These are our own estimates, made with AI assistance, and they can be wrong. They are general information, not investment advice.</p>
{f'<h2>News about {_e(n)}</h2><ul class="gs">' + "".join(f'<li><a href="/news/{t["slug"]}"><b>{_e(t["title"])}</b><span>{_e(t["dek"])}</span></a></li>' for t in st) + "</ul>" if st else ""}</div>
<aside><div class="ord"><h2>Need the full picture?</h2><p>A five-year report on {_e(n)}: sales in three cases by market, competitors, patents, price and access. PDF and Excel.</p><p><b>{_b.PRICE_STANDARD}</b>, ready in {_b.DELIVERY_STANDARD}</p><a class="b1" href="/market-analysis?product={quote_plus(n)}#order">Order this report</a></div>
{_owners(x)}<h2>Same field</h2><ul class="ml">{_orows(same)}</ul>{f'<h2>Same company</h2><ul class="ml">{_orows(co)}</ul>' if co else ""}<p><a class="all" href="/outlook">All outlooks</a></p></aside></div></main>"""
    return _page(_h._t(f"{n} sales forecast to {END}: outlook and prediction"), f"{n} from {x['company']}: ${s5:.1f}bn in 2025, our base case of ${b[-1]:.1f}bn in {END}, low and high cases, patents and what could change it.", f"/medicines/{key}", body, active="outlook")


def _orows(xs) -> str:
    return "".join(f'<li><a href="/medicines/{slug(y)}"><b>{_e(name(y))}</b><span>{_e(y["company"])}</span><em>{_pc(change(y))}</em></a></li>' for y in xs)


def _otab(xs, rank=False) -> str:
    return ('<div class="tw"><table class="plain otb"><thead><tr><th>Medicine</th><th>Company</th><th>2025</th><th>' + str(END) + '</th><th>Change</th></tr></thead><tbody>'
            + "".join(f'<tr><td>{f"{RANK31[name(y)]}. " if rank else ""}<a href="/medicines/{slug(y)}">{_e(name(y))}</a></td><td>{_e(y["company"])}</td><td>${y["s2025"]:.1f}bn</td><td><b>${y["proj"]["base"][-1]:.1f}bn</b></td><td class="{"up" if change(y) >= 0 else "dn"}">{_pc(change(y))}</td></tr>' for y in xs)
            + "</tbody></table></div>")


def movers(n: int = 5) -> tuple:
    d = sorted(DRUGS, key=lambda y: y["proj"]["base"][-1] - y["s2025"])
    return list(reversed(d[-n:])), d[:n]


@router.get("/outlook", response_class=HTMLResponse, include_in_schema=False)
def outlook():
    up, down = movers(10)
    t25, t31 = sum(y["s2025"] for y in DRUGS), sum(y["proj"]["base"][-1] for y in DRUGS)
    tas = {}
    for y in DRUGS:
        a = tas.setdefault(y["ta"], [0, 0.0, 0.0])
        a[0] += 1
        a[1] += y["s2025"]
        a[2] += y["proj"]["base"][-1]
    ta = "".join(f'<tr><td>{_e(k)}</td><td>{v[0]}</td><td>${v[1]:.0f}bn</td><td><b>${v[2]:.0f}bn</b></td><td class="{"up" if v[2] >= v[1] else "dn"}">{_pc((v[2] / v[1] - 1) * 100)}</td></tr>' for k, v in sorted(tas.items(), key=lambda kv: -kv[1][2]))
    top = sorted(DRUGS, key=lambda y: -y["proj"]["base"][-1])[:10]
    allr = "".join(f'<li><a href="/medicines/{slug(y)}"><b>{_e(name(y))}</b><span>{_e(verdict(y))}</span><em>{_pc(change(y))}</em></a></li>' for y in DRUGS)
    body = f"""<main class="hub"><div class="wrap head"><h1>Product outlooks to {END}</h1><p>Our sales predictions for the 100 best-selling medicines: a base case with a low and a high case for each, built from company filings, patent dates and price rules. Together the 100 sold ${t25:.0f}bn in 2025. Our base case for {END} is ${t31:.0f}bn, {_pc((t31 / t25 - 1) * 100)}.</p></div>
<div class="wrap olx"><section><h2 class="sh">Our predicted top 10 in {END}</h2>{_otab(top, True)}</section>
<section><h2 class="sh">Set to gain most</h2>{_otab(up)}</section><section><h2 class="sh">Set to lose most</h2>{_otab(down)}</section>
<section><h2 class="sh">By field</h2><div class="tw"><table class="plain otb"><thead><tr><th>Field</th><th>Medicines</th><th>2025</th><th>{END}</th><th>Change</th></tr></thead><tbody>{ta}</tbody></table></div></section>
<section><h2 class="sh">All 100 outlooks</h2><ul class="ml all100">{allr}</ul></section>
<article class="prose"><h2>How to read these</h2><p>Each figure for {END} is our base case, an estimate. Behind it are reported sales for 2025, the growth of the past year, the year US and other protection ends, and price rules such as Medicare negotiation. The low and high cases show how far the result moves if growth, copies or prices turn out differently. <a href="/market-analysis/top-100-drugs#method">The method is described here</a>. Only today's 100 best sellers are covered, so medicines that launch later are outside the totals.</p>{_h.NOT_ADVICE}</article></div></main>"""
    return _page(f"Pharma product outlooks to {END}: sales predictions for the top 100 | CompePharma", f"Sales predictions to {END} for the 100 best-selling medicines: predicted top 10, biggest gainers and losers, and the outlook by field.", "/outlook", body, active="outlook")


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
    o += [dict(k="Page", t=t, s=s, u=u, x=x) for t, s, u, x in (("Product outlooks", "Sales predictions to 2031", "/outlook", "forecast prediction outlook winners losers"), ("Stock picker", "Rank drugmakers your way", "/stocks", "shares invest ranking screener"), ("Order a market report", f"from {_b.PRICE_STANDARD}", "/market-analysis", "buy price analysis forecast"), ("FDA and EMA calendar", "Coming decisions and meetings", "/calendar", "pdufa dates approval ema chmp europe opinion"), ("Newswire", "Official filings", "/filings", "sec recall"),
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
