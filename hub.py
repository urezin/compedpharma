"""
CompePharma reference desk: calculators, the best-selling medicines database, guides, FDA calendar and official filings.

Replaces the former news front page (1 Jan 2027). The old front was built from short AI rewrites of press releases, which
Google AdSense classed as low-value content. What is published here is our own: tools that run in the browser, a data set
with a source for every figure, and guides that are checked and kept up to date. Nothing in this module needs VigiEye to
be up except the calendar and the filings list, and both degrade to a plain message.

Routes: /  /tools  /tools/{slug}  /data/best-selling-drugs  /guides  /guides/{slug}  /calendar  /filings  /static/tools.js
"""
from __future__ import annotations

import json
import os
import re
from datetime import date

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse

import guides_data as _g
import portal as _p
from portal import BASE, EDITOR, EDITOR_URL, _e, _fmt, _load, _page

router = APIRouter()
_HERE = os.path.dirname(os.path.abspath(__file__))
GUIDE = {g["slug"]: g for g in _g.GUIDES}
DATA_PATH = "/data/best-selling-drugs"
JS_V = "1"


# ---- calculators -------------------------------------------------------------------------------------
def _f(name, label, value, unit="", step="any", mn="0", hint=""):
    return (f'<label class="fl"><span>{label}</span><span class="in"><input type="number" inputmode="decimal" name="{name}" value="{value}" step="{step}" min="{mn}">'
            f'{f"<em>{unit}</em>" if unit else ""}</span>{f"<small>{hint}</small>" if hint else ""}</label>')


def _d(name, label, value="", hint=""):
    return f'<label class="fl"><span>{label}</span><span class="in"><input type="date" name="{name}" value="{value}"></span>{f"<small>{hint}</small>" if hint else ""}</label>'


def _s(name, label, opts, hint=""):
    return (f'<label class="fl"><span>{label}</span><span class="in"><select name="{name}">' + "".join(f'<option value="{k}">{v}</option>' for k, v in opts)
            + f'</select></span>{f"<small>{hint}</small>" if hint else ""}</label>')


def _c(name, label):
    return f'<label class="ck"><input type="checkbox" name="{name}"><span>{label}</span></label>'


def _phase_table():
    rows = [("p1", "Phase 1", 52.0, 2.3, 8), ("p2", "Phase 2", 28.9, 3.6, 30), ("p3", "Phase 3", 57.8, 3.3, 120), ("review", "FDA review", 90.6, 1.3, 10)]
    return ('<div class="tw"><table class="ft"><thead><tr><th>Step</th><th>Chance of success, %</th><th>Years</th><th>Cost, $m</th></tr></thead><tbody>'
            + "".join(f'<tr data-st="{k}"><td>{n}</td>' + "".join(f'<td><input type="number" step="any" min="0" name="{p}{k}" value="{v}" aria-label="{n}: {l}"></td>'
                      for p, v, l in (("pos_", a, "chance of success in percent"), ("yr_", b, "years"), ("cost_", c, "cost in million dollars"))) + "</tr>" for k, n, a, b, c in rows)
            + "</tbody></table></div>")


def _mile_table():
    rows = [("Start of phase 3", 30, 29, 2), ("Approval", 130, 15, 6), ("First sales target", 200, 6, 10), ("Second sales target", 400, 2, 12)]
    return ('<div class="tw"><table class="ft"><thead><tr><th>Milestone</th><th>Amount, $m</th><th>Chance, %</th><th>Paid in year</th></tr></thead><tbody>'
            + "".join(f'<tr><td>{n}</td><td><input type="number" step="any" min="0" name="m{i}" value="{a}" aria-label="{n}: amount"></td>'
                      f'<td><input type="number" step="any" min="0" max="100" name="p{i}" value="{b}" aria-label="{n}: chance"></td>'
                      f'<td><input type="number" step="any" min="0" name="y{i}" value="{c}" aria-label="{n}: year"></td></tr>' for i, (n, a, b, c) in enumerate(rows, 1))
            + "</tbody></table></div>")


TOOLS = [
 dict(slug="pdufa-date-calculator", calc="pdufa", group="Work out a date", guide="pdufa-dates-explained", name="PDUFA date calculator",
  q="When will the FDA decide?", title="PDUFA date calculator: work out an FDA goal date", desc="Enter the day an application reached the FDA and get the goal date for standard or priority review, new medicines, resubmissions and extensions.",
  form=lambda: _d("received", "Application received by the FDA", "2026-09-01") + _s("type", "Kind of application", [("nme", "New molecular entity or original biologic"), ("other", "Other new drug application"), ("class1", "Resubmission, class 1"), ("class2", "Resubmission, class 2")])
  + _s("review", "Review", [("standard", "Standard"), ("priority", "Priority")], "Has no effect on resubmissions.") + _c("amend", "Extended by three months (major amendment)"),
  how="""<h2>How the date is worked out</h2><p>For a new molecular entity or an original biologic, the FDA first has 60 days to accept the file. The goal of 10 months (standard) or 6 months (priority) is counted from the end of those 60 days. For other applications it is counted from receipt. Resubmissions have a goal of two months (class 1) or six months (class 2).</p>
<p>A major amendment during the review can move the goal by three months, once in each cycle.</p><h2>Check yourself against a real case</h2><p>In December 2026 Aquestive reported that the FDA had accepted its class 2 resubmission for Anaphylm with a goal date of 16 March 2027. Choose "Resubmission, class 2" and enter 16 September 2026, and you get the same day. This shows that the clock started when the file arrived and not when the company announced it.</p>
<h2>When the result will be wrong</h2><ul><li>You used the date of the press release. Companies often announce an application some days or weeks later.</li><li>The medicine is reviewed under a special programme with a faster, separately agreed timetable.</li><li>The last day of a month is involved. We move to the last day of the shorter month, and the FDA's letter may differ by a day.</li></ul>""",
  sources=[_g.S_PDUFA, _g.S_PDUFA_T]),
 dict(slug="rnpv-calculator", calc="rnpv", group="Value a medicine", guide="rnpv-explained", name="Medicine value (rNPV)",
  q="What is a medicine in development worth?", title="rNPV calculator for medicines in development", desc="Free risk-adjusted NPV calculator for drug development. Starts from published success rates by phase; change odds, cost, time, sales and margin.",
  form=lambda: _s("stage", "The medicine is now at the start of", [("p2", "Phase 2"), ("p1", "Phase 1"), ("p3", "Phase 3"), ("review", "FDA review")]) + _f("peak", "Peak sales a year", 600, "$m") + _f("ramp", "Years to reach peak", 5) + _f("market", "Years on the market before generics", 11)
  + _f("margin", "Profit after tax, share of sales", 35, "%") + _f("rate", "Discount rate", 10, "%") + _phase_table(),
  how="""<h2>What the calculator does</h2><ol><li>It multiplies the chances of all remaining steps. That is the chance of reaching the market.</li><li>It builds sales up in equal steps to the peak and keeps them there until the protected years end. After that it counts nothing.</li><li>It turns each year's profit into today's money with the discount rate.</li><li>It takes off the development costs, each multiplied by the chance that you get as far as paying it.</li></ol>
<p>The success rates are averages for 2011 to 2020 from BIO, QLS Advisors and Informa. The lengths of the phases are the averages reported from the same study. The costs are round figures of our own, so replace them first. A phase 3 programme in a rare disease can cost 30 million dollars, and one in heart disease 500 million.</p>
<h2>Try this</h2><p>Leave everything as it is and change only the chance of success in phase 2 from 28.9 to 40. Then put it back and raise peak sales from 600 to 700. You will see why good evidence is worth more than a bold sales forecast.</p>
<h2>What is left out</h2><p>Sales after generics arrive, sales in other countries with a later launch, tax losses, the cost of building a sales force and the value of further uses. Each can be large. Use the result to compare cases, and not as a price.</p>""",
  sources=[_g.S_BIO, ("Umbrex, Drug development probability of success, which reports the phase lengths from the same study", "https://umbrex.com/resources/benchmarks/pharmaceutical-industry/probability-of-success/")]),
 dict(slug="deal-value-calculator", calc="deal", group="Value a medicine", guide="licensing-deals-biobucks", name="Licensing deal value",
  q="What is an \"up to $1 billion\" deal really worth?", title="Licensing deal calculator: headline against real value", desc="Turn an 'up to' licensing headline into a risk-adjusted value today: upfront, development and sales milestones, and royalties.",
  form=lambda: _f("upfront", "Paid at signing", 40, "$m") + _f("rate", "Discount rate", 10, "%") + _mile_table() + _f("sales", "Average yearly sales if launched", 500, "$m") + _f("royalty", "Royalty", 8, "%") + _f("roystart", "First royalty in year", 7) + _f("royyears", "Years of royalties", 10) + _f("royprob", "Chance of launch", 15, "%"),
  how="""<h2>How to fill it in</h2><p>Start with the press release or, better, the company's Form 8-K. Put the payment at signing in the first field. Divide the "up to" amount over the milestones. Companies rarely give the split, so a fair guess is that one quarter depends on development and three quarters on sales.</p>
<p>For the chances, use the stage of the medicine. A phase 2 medicine has about a 29 percent chance of starting phase 3 and a 15 percent chance of approval. Sales targets are harder still, because the medicine must be approved and also sell well.</p>
<h2>Reading the result</h2><p>The headline adds everything up as if it were certain and paid today. The value counts each payment at its chance and its date. Between the two lies the part that the news left out. Royalties are shown separately because headlines normally do not include them.</p>
<h2>A habit worth having</h2><p>Write the upfront share next to every deal you read about. After twenty deals you will know what is normal for phase 1, phase 2 and phase 3, and an unusual one will stand out at once.</p>""",
  sources=[_g.S_BIO]),
 dict(slug="cash-runway-calculator", calc="runway", group="Read a company", guide="biotech-cash-runway", name="Cash runway",
  q="How long will the money last?", title="Biotech cash runway calculator", desc="How many months of cash does a biotech have left? Enter cash, quarterly burn, growth in spending and a planned raise, and see it quarter by quarter.",
  form=lambda: _f("cash", "Cash and short-term investments", 62, "$m") + _f("burn", "Cash used in the last quarter", 15.5, "$m", hint="From the cash flow statement, operating activities. Not the net loss.") + _f("growth", "Change in spending each quarter", 5, "%", mn="-50") + _f("raise", "Planned raise, after fees", 0, "$m") + _f("raiseq", "Raise arrives in quarter", 2, step="1", mn="1"),
  how="""<h2>How it works</h2><p>The calculator takes one quarter of spending off the cash, lets the spending grow or shrink by your percentage, and repeats this until nothing is left. A raise is added at the start of the quarter that you choose.</p>
<h2>Where to find the numbers</h2><ul><li><b>Cash:</b> balance sheet. Add cash, cash equivalents and short-term investments. Leave out restricted cash.</li><li><b>Cash used:</b> cash flow statement. Reports often show the figure since January, so take off the earlier quarters.</li><li><b>Change in spending:</b> look for a large trial that is about to start or end. 5 to 10 percent a quarter is common before phase 3.</li></ul>
<h2>The date matters</h2><p>The balance sheet is usually six to ten weeks old when you read it. Take that time off the result. Then compare the month with the next trial result. The gap between them tells you whether the company will have to raise money before or after it knows the answer.</p>""",
  sources=[("FASB Accounting Standards Codification 205-40, Going concern", ""), ("SEC, EDGAR company filings", "https://www.sec.gov/edgar/search/")]),
 dict(slug="offering-dilution-calculator", calc="offering", group="Read a company", guide="pipe-atm-registered-direct", name="Share offering and dilution",
  q="How much do shareholders give up?", title="Dilution calculator for biotech offerings, warrants and the baby shelf", desc="Work out dilution from a PIPE, registered direct or public offering, with warrants, fees, the discount to the last price and the baby-shelf limit.",
  form=lambda: _f("shares", "Shares before the sale", 30, "m") + _f("last", "Last closing price", 4, "$") + _f("newshares", "New shares and pre-funded warrants", 10, "m") + _f("price", "Price per new share", 3, "$") + _f("cover", "Warrants for each 100 new shares", 100) + _f("strike", "Exercise price of the warrants", 3.3, "$") + _f("fees", "Fees", 7, "%") + _f("float", "Public float", 100, "$m", hint="Value of shares not held by insiders."),
  how="""<h2>What is counted</h2><p>Dilution is the share of the company that existing holders give up. We divide the old shares by all shares after the sale. Then we do it again as if every warrant had been used. The truth will lie between the two, and nearer to the second if the share price rises.</p>
<p>Enter pre-funded warrants together with the new shares. Their price is already paid, so they are shares in all but name.</p>
<h2>The baby-shelf line</h2><p>A company with a public float under 75 million dollars may sell no more than one third of it on Form S-3 in twelve months. Enter the float and you will see the limit. The SEC proposed in 2026 to remove this rule. We had found no final decision when we last checked this page.</p>
<h2>What the percentage does not say</h2><p>Giving up a quarter of a company for two years of cash and a decisive trial may be a good bargain. Giving up the same quarter for four months is not. Put the net proceeds into the <a href="/tools/cash-runway-calculator">cash runway calculator</a> to see which one it is.</p>""",
  sources=[_g.S_S3, _g.S_REF]),
 dict(slug="eu-exclusivity-calculator", calc="eu", group="Work out a date", guide="eu-data-exclusivity-new-rules", name="EU exclusivity and SPC",
  q="When can a generic be sold in the EU?", title="EU exclusivity calculator: data protection, market protection and SPC", desc="Work out EU data and market protection under the current 8+2+1 rules and the new rules that apply from 24 December 2028, plus patent and SPC expiry.",
  form=lambda: _d("app", "Application for authorisation filed", "2025-05-15", "Decides which rules apply.") + _d("ma", "First authorisation in the EU", "2026-06-01") + _s("ext", "Extra years of market protection", [("0", "None"), ("1", "One"), ("2", "Two (new rules only)")]) + _d("patent", "Basic patent filed", "2015-06-01", "Leave empty if you do not know it.") + _c("paed", "Six-month extension for studies in children"),
  how="""<h2>The rules behind it</h2><ul><li><b>Application filed before 24 December 2028:</b> eight years of data protection, ten years of market protection and one extra year for a significant new use.</li><li><b>Filed on or after that day:</b> eight years of data protection, nine of market protection, and up to two extra years that must be earned.</li><li><b>SPC:</b> the time between patent filing and first authorisation, less five years. Never more than five years, and never beyond fifteen years from the first authorisation.</li></ul>
<h2>What to put in</h2><p>Use the first authorisation anywhere in the EU for this active ingredient and this company. A later form or strength does not start a new period. For the patent, take the one on which the SPC is based, and use its filing date and not the priority date.</p>
<h2>Good to know</h2><p>A generic may be assessed once data protection ends and sold once market protection ends. If the SPC runs longer, it may still have to wait. Medicines for rare diseases have a separate market exclusivity of ten years under the current rules. It is not included here.</p>""",
  sources=[_g.S_REG, _g.S_DIR, _g.S_SPC, _g.S_SPCREG]),
 dict(slug="us-exclusivity-calculator", calc="us", group="Work out a date", guide="us-drug-exclusivity", name="US exclusivity",
  q="When can a generic be sold in the US?", title="US drug exclusivity calculator: NCE, biologic, orphan and paediatric", desc="Enter the FDA approval date and see when NCE, biologic, orphan, clinical and paediatric exclusivity end, and when a generic or biosimilar can apply.",
  form=lambda: _d("approval", "First approval by the FDA", "2026-03-10") + _s("kind", "Main exclusivity", [("nce", "New chemical entity"), ("bio", "New biologic"), ("clin", "New clinical investigation")]) + _c("orphan", "Orphan drug exclusivity") + _c("paed", "Paediatric exclusivity (six months)") + _d("patent", "Latest relevant patent expires", "2034-01-01", "From the Orange Book or Purple Book. Optional."),
  how="""<h2>The rules behind it</h2><ul><li>New chemical entity: five years. A generic application that challenges a patent may be filed after four.</li><li>New biologic: twelve years. A biosimilar application may be filed after four.</li><li>Orphan: seven years, for the orphan disease only.</li><li>New clinical investigation: three years, for the change that needed the trial.</li><li>Paediatric: six months on top of protection that exists. For biologics it is not added to patents, and the calculator takes this into account.</li></ul>
<h2>The date to watch is often the early one</h2><p>The first line of the result shows when a competitor can apply. For a successful tablet with a new ingredient, this is normally when the lawsuits begin, years before the last patent ends. Many of them are settled, and the agreed launch date usually falls between the two.</p>
<h2>Limits</h2><p>The calculator does not check whether a product qualifies. It does not know about extensions for certain antibiotics, court decisions or settlements. Look the product up in the FDA's books before you rely on a date.</p>""",
  sources=[_g.S_EX, _g.S_PED, _g.S_PEDBIO]),
 dict(slug="loss-of-exclusivity-calculator", calc="loe", group="Value a medicine", guide="how-to-read-pharma-results", name="Patent cliff",
  q="How fast do sales fall after the patent?", title="Patent cliff calculator: sales after loss of exclusivity", desc="Estimate how quickly sales fall when generics or biosimilars arrive, with starting curves for tablets and biologics that you can change year by year.",
  form=lambda: _f("sales", "Sales in the last protected year", 1000, "$m") + _s("type_loe", "Kind of medicine", [("small", "Small molecule (tablet, capsule)"), ("bio", "Biologic (injection)")], "Fills in our starting curve. You can change each year.")
  + "".join(_f(f"k{i}", f"Year {i}: sales kept", v, "%") for i, v in enumerate((60, 28, 17, 12, 10), 1)),
  how="""<h2>Where the curves come from</h2><p>They are the US curves from our own <a href="/market-analysis/top-100-drugs#method">five-year outlook for the 100 best-selling medicines</a>. A small molecule keeps 60, 28 and 17 percent of its sales in the first three years, a biologic 85, 62 and 48 percent. Years four and five continue the same line and are our assumption. They are estimates, so change them when you know more.</p>
<h2>What makes the fall faster or slower</h2><ul><li><b>How many competitors start on the first day.</b> One generic takes sales. Six take the price.</li><li><b>How it is made.</b> Inhalers, patches and complex injections attract fewer copies.</li><li><b>Who decides.</b> A US pharmacist can normally replace a brand tablet with a generic. With many biosimilars, a doctor or an insurer has to act first.</li><li><b>Country.</b> Outside the US the fall is usually slower in the first year, because prices were lower before.</li></ul>
<h2>Use it with the database</h2><p>Open the <a href="/data/best-selling-drugs">best-selling medicines</a>, sort by year of lost protection, and put the 2025 sales of a medicine in here. You will see how large a hole its owner has to fill.</p>""",
  sources=[_g.S_DATA]),
 dict(slug="gross-to-net-calculator", calc="gtn", group="Value a medicine", guide="gross-to-net-explained", name="Gross-to-net price",
  q="What does the company really receive?", title="Gross-to-net calculator: from US list price to net price", desc="From US list price to average net price: commercial rebates, Medicaid, 340B, distribution fees and copay help, with each step visible.",
  form=lambda: _f("list", "US list price (WAC)", 1000, "$") + _f("rebate", "Average rebate, commercial and Medicare", 40, "%") + _f("medicaid", "Share of volume in Medicaid", 15, "%") + _f("meddisc", "Medicaid discount", 55, "%", hint="At least 23.1% by law for most brands.") + _f("b340", "Share of volume in 340B", 15, "%") + _f("b340disc", "340B discount", 50, "%") + _f("fees", "Distribution fees and prompt payment", 5, "%") + _f("copay", "Help with patients' share", 6, "%"),
  how="""<h2>How it works</h2><p>The calculator weighs the discount in each channel by its share of volume. Then it takes off fees and help for patients. The result is the average that the manufacturer keeps for one package.</p>
<h2>Starting points</h2><p>The numbers in the form are an invented example. Companies rarely publish the discount for a single product. What you can often find is the total for the whole company, in the annual report, in the table that leads from gross to net sales. Change the average rebate until the result matches that total, and you have a reasonable start.</p>
<ul><li>Cancer medicines given in hospital: low commercial rebates, a large 340B share.</li><li>Diabetes and asthma: several similar products and high rebates.</li><li>Rare diseases: almost no rebates, and Medicaid can be a large share of patients.</li></ul>
<h2>What is simplified</h2><p>Medicaid and 340B discounts are calculated in reality from an average price and not from the list price. Since 2026, Medicare also has negotiated prices for some medicines. If yours is among them, treat Medicare as a channel of its own. Our guide to <a href="/guides/medicare-drug-price-negotiation">Medicare price negotiation</a> shows how.</p>""",
  sources=[("Medicaid.gov, Medicaid Drug Rebate Program", "https://www.medicaid.gov/medicaid/prescription-drugs/medicaid-drug-rebate-program"), ("HRSA, 340B Drug Pricing Program", "https://www.hrsa.gov/opa")]),
]
TOOL = {t["slug"]: t for t in TOOLS}
TOOL_GROUPS = ["Read a company", "Value a medicine", "Work out a date"]


def _t(title: str) -> str:
    """Browser title: add the site name only where it still fits."""
    return f"{title} | CompePharma" if len(title) <= 48 else title


# ---- shared pieces -----------------------------------------------------------------------------------
def _sources(src) -> str:
    def li(n, u):
        if not u:
            return f"<li>{_e(n)}</li>"
        ext = ' target="_blank" rel="noopener"' if u.startswith("http") else ""
        return f'<li><a href="{_e(u)}"{ext}>{_e(n)}</a></li>'
    return '<section class="srcbox"><h2>Sources</h2><ol>' + "".join(li(n, u) for n, u in src) + "</ol></section>"


def _resp(what: str = "guide") -> str:
    return (f'<p class="resp">Written for CompePharma with AI assistance. Facts checked against the sources below on {_g.CHECKED}. Responsible editor: '
            f'<a href="{EDITOR_URL}">{_e(EDITOR["name"])}</a>. Found a mistake? <a href="/contact">Tell us</a> and we will correct this {what}.</p>')


NOT_ADVICE = '<p class="na">General information, not investment, legal or medical advice.</p>'


def _ld_base(kind, title, desc, path):
    return {"@context": "https://schema.org", "@type": kind, "name": title, "headline": title, "description": desc, "url": BASE + path, "inLanguage": "en",
            "publisher": {"@type": "Organization", "name": "CompePharma", "url": BASE + "/"}}


def _crumb(*parts):
    return '<nav class="crumb" aria-label="Breadcrumb">' + " / ".join(f'<a href="{u}">{_e(n)}</a>' if u else f"<span>{_e(n)}</span>" for n, u in parts) + "</nav>"


def _drugs() -> dict:
    with open(os.path.join(_HERE, "reports", "top100_2025.json")) as f:
        return json.load(f)


_D = _drugs()
_TOT25 = sum(x["s2025"] for x in _D["drugs"])


def _drug_json() -> str:
    rows = [{"r": x["rank"], "b": x["brand"], "i": x["inn"], "c": x["company"], "a": x["ta"], "s": x["s2025"], "q": x.get("s2024"),
             "p": {k: [round(v, 2) for v in x["proj"][k]] for k in ("low", "base", "high")}, "l": x.get("loe_us"),
             "u": x["src"] if str(x.get("src") or "").startswith("http") else ""} for x in _D["drugs"]]
    return json.dumps({"years": _D["years"], "drugs": rows}, ensure_ascii=False).replace("</", "<\\/")


def _script(data: bool = False) -> str:
    return (f'<script type="application/json" id="drugs-data">{_drug_json()}</script>' if data else "") + f'<script src="/static/tools.js?v={JS_V}" defer></script>'


_OFF_TOPIC = re.compile(r"tobacco|medical devices|device panel|devices panel|food advisory|cosmetic", re.I)


def _dates(n: int) -> list:
    t = date.today().isoformat()
    return [i for i in (_load().get("ticker") or []) if (i.get("date") or "") >= t
            and not _OFF_TOPIC.search(str(i.get("title") or ""))][:n]


def _filings(n: int, topic: str = "") -> list:
    """Official documents only, each linked straight to the regulator or the filing. One per publisher per day."""
    out, seen = [], set()
    for i in _load().get("items") or []:
        u = i.get("source_url") or ""
        k = ((i.get("publisher") or "").lower(), i.get("date"), i.get("beat"))
        if not u.startswith("http") or k in seen or (topic and i.get("beat") != topic):
            continue
        seen.add(k)
        out.append(i)
        if len(out) >= n:
            break
    return out


# ---- pages -------------------------------------------------------------------------------------------
def _tool_list() -> str:
    out = ""
    for g in TOOL_GROUPS:
        out += f'<div class="tgrp"><h3>{g}</h3><ul>' + "".join(
            f'<li><a href="/tools/{t["slug"]}"><b>{_e(t["q"])}</b><span>{_e(t["name"])}</span></a></li>' for t in TOOLS if t["group"] == g) + "</ul></div>"
    return f'<div class="tgrid">{out}</div>'


def _date_rows(rows) -> str:
    return "".join(f'<tr><td class="dt">{_e(_fmt(i["date"]))}</td><td><a href="{_e(i.get("url"))}">{_e(i.get("title"))}</a></td><td>{_e(i.get("label"))}</td></tr>' for i in rows)


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    top10 = sum(x["s2025"] for x in _D["drugs"][:10])
    lead, rest = GUIDE["eu-data-exclusivity-new-rules"], [g for g in _g.GUIDES if g["slug"] != "eu-data-exclusivity-new-rules"][:6]
    dates = _dates(6)
    dates_html = (f'<table class="plain"><tbody>{_date_rows(dates)}</tbody></table><p class="more2"><a href="/calendar">All coming FDA dates</a></p>' if dates
                  else '<p class="note">The calendar is being refreshed. <a href="/calendar">Open the calendar page</a>.</p>')
    body = f"""<main class="hub">
<section class="top"><div class="wrap topg">
<div class="tt"><h1>What medicines earn, what they are worth and when protection ends</h1>
<p>Free calculators, a database of the 100 best-selling medicines and plain guides to the business of pharma. Every reported sales figure links to its source.</p>
<p class="acts"><a class="b1" href="/tools">Open the calculators</a><a class="b2" href="{DATA_PATH}">Explore the 100 medicines</a></p></div>
<div class="racebox"><div class="rh"><h2>The ten largest medicines</h2><output id="race-l" for="race-y">2025, reported sales</output></div>
<ol id="race" class="race"><li><span class="rn">Loading the chart</span></li></ol>
<label class="rs"><span>Move the year</span><input id="race-y" type="range" min="2025" max="2031" step="1" value="2025"><span class="rt"><i>2025</i><i>2031</i></span></label>
<p class="rnote">2025 figures are company-reported sales. Later years are our own base scenario, not company guidance. <a href="/market-analysis/top-100-drugs#method">Method</a></p></div>
</div></section>
<section class="sec"><div class="wrap"><div class="sh2"><h2>Nine calculators, nine questions</h2><p>They run in your browser. Nothing you type is sent to us.</p></div>{_tool_list()}</div></section>
<section class="sec tint"><div class="wrap"><div class="sh2"><h2>Guides</h2><p>How the business works, with worked examples.</p></div>
<div class="gg"><a class="gl" href="/guides/{lead['slug']}"><span class="tagx">Rules changed in December 2026</span><h3>{_e(lead['title'])}</h3><p>{_e(lead['desc'])}</p></a>
<ul class="gs">{"".join(f'<li><a href="/guides/{g["slug"]}"><b>{_e(g["title"])}</b><span>{_e(g["short"])}</span></a></li>' for g in rest)}</ul></div>
<p class="more2"><a href="/guides">All {len(_g.GUIDES)} guides</a></p></div></section>
<section class="sec"><div class="wrap two"><div><div class="sh2"><h2>Coming FDA dates</h2></div>{dates_html}</div>
<div class="facts"><h2>From the data</h2><dl><div><dt>${_TOT25:.0f}bn</dt><dd>earned by the 100 best-selling medicines in 2025</dd></div>
<div><dt>{top10 / _TOT25 * 100:.0f}%</dt><dd>of that came from just ten of them</dd></div>
<div><dt>{sum(1 for x in _D["drugs"] if x.get("loe_us") and 2026 <= x["loe_us"] <= 2031)}</dt><dd>of the 100 are expected to lose US protection between 2026 and 2031</dd></div></dl><p><a href="{DATA_PATH}">See which ones</a></p></div></div></section>
<section class="sec tint"><div class="wrap two"><div><h2>How this site is made</h2><p>CompePharma is published by PQRA, a regulatory and quality consultancy in Athens, under the editorial responsibility of <a href="{EDITOR_URL}">{_e(EDITOR['name'])}</a>.
Texts are written with AI assistance from official sources, and each page says when it was last checked. <a href="/editorial-policy">Read the editorial policy</a>.</p></div>
<div><h2>Free email</h2><p>Coming FDA dates, new official filings and a guide, on weekday mornings.</p><form method="post" action="/newsletter/subscribe" class="nlx"><input type="hidden" name="src" value="home"><input type="email" name="email" required placeholder="Your email" aria-label="Your email"><button class="b1" type="submit">Sign up</button></form></div></div></section>
</main>{_script(True)}"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": "CompePharma", "url": BASE + "/"},
          {"@context": "https://schema.org", "@type": "Organization", "name": "CompePharma", "url": BASE + "/", "email": "info@pqra.gr"}]
    return _page("CompePharma: pharma calculators, drug sales data and guides",
                 "Free calculators for PDUFA dates, rNPV, cash runway and exclusivity, sales of the 100 best-selling medicines, and plain guides to the business of pharma.", "/", body, ld=ld, active="home")


@router.get("/tools", response_class=HTMLResponse, include_in_schema=False)
def tools():
    body = f"""<main class="hub"><div class="wrap head"><h1>Calculators</h1><p>Pick the question you have. Each page explains the rule behind the result, shows an example and links to the source. Nothing you type leaves your browser.</p></div>
<section class="sec nt"><div class="wrap">{_tool_list()}</div></section>
<section class="sec tint"><div class="wrap rd"><h2>Which one do I need?</h2><ul><li><b>A company has announced an application to the FDA.</b> Use the <a href="/tools/pdufa-date-calculator">PDUFA date calculator</a>, then check whether the <a href="/tools/cash-runway-calculator">cash</a> lasts until that day.</li>
<li><b>A company has sold new shares.</b> Start with <a href="/tools/offering-dilution-calculator">dilution</a> and put the net proceeds into the cash calculator.</li>
<li><b>You read about a billion-dollar licence.</b> The <a href="/tools/deal-value-calculator">deal calculator</a> separates what is paid now from what may never be paid.</li>
<li><b>A large medicine is about to lose its patent.</b> Find the date with the <a href="/tools/us-exclusivity-calculator">US</a> or <a href="/tools/eu-exclusivity-calculator">EU</a> calculator and the effect with the <a href="/tools/loss-of-exclusivity-calculator">patent cliff</a>.</li></ul></div></section></main>"""
    return _page("Free pharma and biotech calculators | CompePharma", "Nine free calculators: PDUFA dates, rNPV, licensing deals, cash runway, dilution, EU and US exclusivity, patent cliff and gross-to-net.", "/tools", body, active="tools")


@router.get("/tools/{slug}", response_class=HTMLResponse, include_in_schema=False)
def tool(slug: str):
    t = TOOL.get(slug)
    if not t:
        raise HTTPException(404)
    g = GUIDE[t["guide"]]
    others = [x for x in TOOLS if x["slug"] != slug and x["group"] == t["group"]][:3] or [x for x in TOOLS if x["slug"] != slug][:3]
    body = f"""<main class="hub"><div class="wrap head">{_crumb(("Calculators", "/tools"), (t["name"], ""))}<h1>{_e(t["q"])}</h1><p>{_e(t["desc"])}</p></div>
<div class="wrap calc"><form data-calc="{t["calc"]}" autocomplete="off"><div class="fgrid">{t["form"]()}</div></form><div class="result" aria-live="polite"><p class="ans-l">This calculator needs JavaScript.</p></div></div>
<div class="wrap tcols"><article class="prose">{t["how"]}{_resp("page")}{NOT_ADVICE}{_sources(t["sources"])}</article>
<aside class="next"><h2>Read next</h2><a href="/guides/{g["slug"]}"><b>{_e(g["title"])}</b><span>{_e(g["short"])}</span></a><h2>Related calculators</h2>{"".join(f'<a href="/tools/{x["slug"]}"><b>{_e(x["q"])}</b><span>{_e(x["name"])}</span></a>' for x in others)}</aside></div></main>{_script()}"""
    ld = [{**_ld_base("WebApplication", t["title"], t["desc"], f"/tools/{slug}"), "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}]
    return _page(_t(t["title"]), t["desc"], f"/tools/{slug}", body, ld=ld, active="tools")


@router.get(DATA_PATH, response_class=HTMLResponse, include_in_schema=False)
def drugs():
    D = _D["drugs"]
    areas = sorted({x["ta"] for x in D})
    cos = sorted({c.strip() for x in D for c in x["company"].split(" / ")})
    opt = lambda xs: "".join(f"<option>{_e(x)}</option>" for x in xs)
    by = {}
    for x in D:
        by.setdefault(x["ta"], [0, 0.0])
        by[x["ta"]][0] += 1
        by[x["ta"]][1] += x["s2025"]
    big = sorted(by.items(), key=lambda kv: -kv[1][1])
    grow = sorted((x for x in D if x.get("s2024")), key=lambda x: -(x["s2025"] - x["s2024"]))[:3]
    fall = sorted((x for x in D if x.get("s2024")), key=lambda x: x["s2025"] - x["s2024"])[:3]
    nm = lambda x: f'{_e(x["brand"])} ({"plus" if x["s2025"] >= x["s2024"] else "minus"} {abs(x["s2025"] - x["s2024"]):.1f} billion)'
    half, acc = 0, 0.0
    for x in D:
        acc += x["s2025"]
        half += 1
        if acc >= _TOT25 / 2:
            break
    noscript = "".join(f'<tr><td class="n">{x["rank"]}</td><td><b>{_e(x["brand"])}</b><small>{_e(x["inn"])}</small></td><td>{_e(x["company"])}</td><td>{_e(x["ta"])}</td><td class="n">{x["s2025"]:.2f}</td><td></td><td class="n">{x.get("loe_us") or ""}</td><td></td></tr>' for x in D)
    body = f"""<main class="hub"><div class="wrap head"><h1>The 100 best-selling medicines</h1><p>Worldwide sales in 2025 as the companies reported them, in US dollars, with our scenarios to 2031 and the year in which we expect each medicine to lose US protection. Search, filter and sort.</p></div>
<div class="wrap"><form class="dx" onsubmit="return false"><label><span>Search</span><input id="dx-q" type="search" placeholder="Brand, ingredient or company"></label>
<label><span>Area</span><select id="dx-a"><option value="">All areas</option>{opt(areas)}</select></label><label><span>Company</span><select id="dx-c"><option value="">All companies</option>{opt(cos)}</select></label>
<label><span>Year</span><select id="dx-y">{"".join(f"<option>{y}</option>" for y in [2025] + _D["years"])}</select></label><label><span>Scenario</span><select id="dx-s"><option value="base">Base</option><option value="low">Low</option><option value="high">High</option></select></label>
<label><span>Sort by</span><select id="dx-o"><option value="sales">Sales</option><option value="gain">Largest gain on 2025</option><option value="loss">Largest loss on 2025</option><option value="loe">Year protection ends</option></select></label></form>
<p id="dx-sum" class="dsum" aria-live="polite">100 medicines</p>
<div class="tw"><table class="dtab"><thead><tr><th>#</th><th>Medicine</th><th>Company</th><th>Area</th><th id="dx-sh">2025, $bn</th><th id="dx-ch">On 2024</th><th>US protection ends</th><th>Source</th></tr></thead><tbody id="dx-body">{noscript}</tbody></table></div>
<p class="note"><a href="/market-analysis/top-100-drugs.csv">Download everything as CSV</a>. Free to use with a link to this page.</p></div>
<div class="wrap tcols"><article class="prose"><h2>What stands out</h2>
<p><b>A few medicines carry the industry.</b> The 100 earned {_TOT25:.0f} billion dollars together. The first {half} brought in half of it. If you hold a pharma company in a fund, you probably depend on a handful of products without having chosen them.</p>
<p><b>{_e(big[0][0])} is the largest area</b> with {big[0][1][0]} medicines and {big[0][1][1]:.0f} billion dollars. {_e(big[1][0])} follows with {big[1][1][1]:.0f} billion from {big[1][1][0]}, and {_e(big[2][0].lower())} reaches {big[2][1][1]:.0f} billion with only {big[2][1][0]}. Sales per medicine are highest there.</p>
<p><b>Winners and losers of the year.</b> Among the {sum(1 for x in D if x.get("s2024"))} medicines with comparable figures for both years, the largest gains came from {", ".join(nm(x) for x in grow)}. The largest falls were {", ".join(nm(x) for x in fall)}.</p>
<h2>How the figures were collected</h2><ul><li><b>Sales</b> come from each company's results for 2025. The source is linked in every row where the document is public. Companies with another financial year are shown for the year that fits best.</li>
<li><b>Shared medicines</b> are counted once, with the sales of both partners together.</li><li><b>Currencies</b> are converted at average rates for 2025.</li><li><b>Product groups</b> that a company reports only together are left out.</li></ul>
<h2>What the scenarios are</h2><p>For 2026 to 2031 we model three cases: low, base and high. They combine recent growth, the end of patents and negotiated Medicare prices. They are estimates on stated assumptions and not company guidance. The <a href="/market-analysis/top-100-drugs#method">full method</a> and the discussion of each area are in our report.</p>
<h2>Limits</h2><p>The year in which protection ends is our reading of public information on the main US patents and agreed launch dates. Courts and settlements move such dates. Where the column is empty, we do not expect the loss of protection before 2032, or the question does not apply, as with some vaccines. Please <a href="/contact">tell us</a> if you find an error.</p>{NOT_ADVICE}</article>
<aside class="next"><h2>Use the numbers</h2><a href="/tools/loss-of-exclusivity-calculator"><b>How fast do sales fall after the patent?</b><span>Patent cliff calculator</span></a><a href="/market-analysis/top-100-drugs"><b>Five-year outlook by area</b><span>The full report on this data</span></a><a href="/guides/how-to-read-pharma-results"><b>{_e(GUIDE["how-to-read-pharma-results"]["title"])}</b><span>Guide</span></a></aside></div></main>{_script(True)}"""
    desc = f"Sales of the 100 best-selling medicines in 2025 (${_TOT25:.0f}bn in total), searchable by brand, company and area, with scenarios to 2031 and patent expiry."
    ld = [{**_ld_base("Dataset", "The 100 best-selling medicines of 2025", desc, DATA_PATH), "creator": {"@type": "Organization", "name": "CompePharma"}, "temporalCoverage": "2024/2031",
           "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": BASE + "/market-analysis/top-100-drugs.csv"}]}]
    return _page("100 best-selling drugs of 2025: sales and patent expiry", desc, DATA_PATH, body, ld=ld, active="data")


@router.get("/guides", response_class=HTMLResponse, include_in_schema=False)
def guides():
    groups = list(dict.fromkeys(g["group"] for g in _g.GUIDES))
    secs = "".join(f'<section class="ggrp"><h2>{_e(k)}</h2><ul class="gs">' + "".join(f'<li><a href="/guides/{g["slug"]}"><b>{_e(g["title"])}</b><span>{_e(g["short"])}</span></a></li>' for g in _g.GUIDES if g["group"] == k) + "</ul></section>" for k in groups)
    body = f"""<main class="hub"><div class="wrap head"><h1>Guides to the business of pharma</h1><p>Each guide explains one subject from the beginning, with a worked example, its sources and the date on which we last checked it.</p></div><div class="wrap ggrid">{secs}</div></main>"""
    return _page("Guides to the business of pharma | CompePharma", "Plain guides to PDUFA dates, success rates, rNPV, licensing deals, cash runway, exclusivity in the EU and US, Medicare prices and recalls.", "/guides", body, active="guides")


@router.get("/guides/{slug}", response_class=HTMLResponse, include_in_schema=False)
def guide(slug: str):
    g = GUIDE.get(slug)
    if not g:
        raise HTTPException(404)
    t = TOOL.get(g["tool"])
    heads = re.findall(r"<h2>(.*?)</h2>", g["body"])
    n = [0]

    def anchor(m):
        n[0] += 1
        return f'<h2 id="s{n[0]}">{m.group(1)}</h2>'
    text = re.sub(r"<h2>(.*?)</h2>", anchor, g["body"])
    mins = max(3, round(len(re.sub(r"<[^>]+>", " ", g["body"]).split()) / 200))
    rel = [x for x in _g.GUIDES if x["slug"] != slug and x["group"] == g["group"]][:2]
    rel += [x for x in _g.GUIDES if x["slug"] != slug and x not in rel][: 3 - len(rel)]
    body = f"""<main class="hub"><div class="wrap head gh">{_crumb(("Guides", "/guides"), (g["group"], ""))}<h1>{_e(g["title"])}</h1><p class="meta">{mins} minutes to read. Checked on {_g.CHECKED}.</p></div>
<div class="wrap gcols"><nav class="toc" aria-label="On this page"><h2>On this page</h2><ol>{"".join(f'<li><a href="#s{i}">{h}</a></li>' for i, h in enumerate(heads, 1))}</ol></nav>
<article class="prose">{text}{f'<a class="trybox" href="/tools/{t["slug"]}"><b>{_e(t["q"])}</b><span>Try it with your own numbers in the calculator</span></a>' if t else ""}{_resp()}{NOT_ADVICE}{_sources(g["sources"])}
<section class="relx"><h2>Read next</h2><ul class="gs">{"".join(f'<li><a href="/guides/{x["slug"]}"><b>{_e(x["title"])}</b><span>{_e(x["short"])}</span></a></li>' for x in rel)}</ul></section></article></div></main>"""
    ld = [{**_ld_base("Article", g["title"], g["desc"], f"/guides/{slug}"), "datePublished": "2027-01-01", "dateModified": "2027-01-01",
           "author": {"@type": "Organization", "name": "CompePharma", "url": BASE + "/about"}, "editor": _p._author_ld(),
           "citation": [u for _, u in g["sources"] if u.startswith("http")]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Guides", "item": BASE + "/guides"}, {"@type": "ListItem", "position": 2, "name": g["title"]}]}]
    return _page(_t(g.get("seo") or g["title"]), g["desc"], f"/guides/{slug}", body, ld=ld, active="guides")


@router.get("/calendar", response_class=HTMLResponse, include_in_schema=False)
def calendar():
    rows = _dates(60)
    tab = (f'<div class="tw"><table class="plain cal"><thead><tr><th>Date</th><th>Medicine or meeting</th><th>What happens</th></tr></thead><tbody>{_date_rows(rows)}</tbody></table></div>' if rows
           else '<p class="note">The calendar could not be refreshed just now. Please try again in a few minutes.</p>')
    body = f"""<main class="hub"><div class="wrap head"><h1>Coming FDA dates</h1><p>Goal dates and advisory committee meetings that companies or the FDA have announced. Each entry opens its record on our sister site VigiEye, where you find the source.</p></div>
<div class="wrap tcols"><div>{tab}</div><aside class="next"><h2>Understand the dates</h2><a href="/guides/pdufa-dates-explained"><b>{_e(GUIDE["pdufa-dates-explained"]["title"])}</b><span>Guide</span></a><a href="/tools/pdufa-date-calculator"><b>When will the FDA decide?</b><span>PDUFA date calculator</span></a></aside></div>
<div class="wrap"><article class="prose"><h2>Before you use a date</h2><p>A goal date is the day by which the FDA aims to answer. The answer can come earlier or later, and it can be no. The FDA does not publish goal dates itself. They become known when a company announces them, so this list is never complete. Smaller companies and private ones often say nothing.</p>
<p>An advisory committee is a public meeting at which outside experts discuss a medicine and usually vote. The FDA is not bound by the vote, but it follows it more often than not.</p>{NOT_ADVICE}</article></div></main>"""
    return _page("FDA calendar: coming PDUFA dates | CompePharma", "Coming FDA goal dates (PDUFA) and advisory committee meetings announced by companies and the FDA, updated every day.", "/calendar", body, active="calendar")


TOPICS = [(k, v) for k, v, _ in _p.BEATS]


@router.get("/filings", response_class=HTMLResponse, include_in_schema=False)
def filings(topic: str = ""):
    topic = topic if topic in dict(TOPICS) else ""
    rows = _filings(80, topic)
    tabs = "".join(f'<a class="{"on" if topic == k else ""}" href="/filings{f"?topic={k}" if k else ""}">{_e(v)}</a>' for k, v in [("", "All")] + TOPICS)
    lst = "".join(f'<li><span class="dt">{_e(_fmt(i.get("date", "")))}</span><div><a href="{_e(i["source_url"])}" target="_blank" rel="noopener">{_e(i["title"])}</a><small>{_e(i.get("publisher"))}</small></div></li>' for i in rows)
    body = f"""<main class="hub"><div class="wrap head"><h1>Official filings and notices</h1><p>A reading list. Each line opens the original document at the regulator or the US Securities and Exchange Commission. We do not rewrite them. The one-line descriptions are made with AI assistance.</p><nav class="tabs" aria-label="Topics">{tabs}</nav></div>
<div class="wrap">{f'<ul class="fil">{lst}</ul>' if lst else '<p class="note">Nothing here right now. Choose another topic or try again in a few minutes.</p>'}</div></main>"""
    return _page("Official pharma filings and notices | CompePharma", "New company filings and regulator notices in pharma, each linked to the original document.", "/filings", body, active="filings", robots="noindex,follow")


@router.get("/static/tools.js", include_in_schema=False)
def tools_js():
    return FileResponse(os.path.join(_HERE, "static", "tools.js"), media_type="text/javascript", headers={"Cache-Control": "public, max-age=604800"})


# ---- old addresses -----------------------------------------------------------------------------------
@router.get("/news/{beat}", include_in_schema=False)
def old_beat(beat: str):
    return RedirectResponse(f"/filings?topic={beat}" if beat in dict(TOPICS) else "/filings", status_code=301)


@router.get("/story/{sid}", include_in_schema=False)
def old_story(sid: str):
    """Links in older emails: open the official document that the story was about."""
    it = next((i for i in _load().get("items") or [] if _p._sid(i) == sid), None)
    u = (it or {}).get("source_url") or ""
    return RedirectResponse(u if u.startswith("https://") else "/filings", status_code=302)


@router.get("/insights", include_in_schema=False)
def old_insights():
    return RedirectResponse("/guides", status_code=301)


SITEMAP = (["/", "/tools", DATA_PATH, "/guides", "/calendar", "/market-analysis/top-100-drugs", "/about", "/contact", "/editorial-policy", EDITOR_URL, "/newsletter",
            "/market-analysis", "/enterprise", "/privacy", "/cookies", "/terms", "/disclaimer"] + [f"/tools/{t['slug']}" for t in TOOLS] + [f"/guides/{g['slug']}" for g in _g.GUIDES])
# Pages with enough of our own content to carry ads. Lists, forms, legal pages and the archive never do.
AD_PATHS = ("/", DATA_PATH, "/market-analysis/top-100-drugs", "/tools/", "/guides/")


def ads_allowed(path: str) -> bool:
    return any(path == p or (p.endswith("/") and p != "/" and path.startswith(p) and len(path) > len(p)) for p in AD_PATHS)
