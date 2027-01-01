"""
Trust & legal pages: /about, /contact, /privacy, /terms, /editorial-policy, /disclaimer.

Required for Google AdSense review (About and Contact pages, a privacy policy that discloses
advertising cookies) and for EU users (GDPR information, publisher identity). The same module
exists in the CompePharma repo; keep the two in step when the wording changes.
"""
from __future__ import annotations

from datetime import date
from html import escape as _e

from fastapi import APIRouter
from fastapi.responses import FileResponse as _FileResponse, HTMLResponse
from pathlib import Path as _Path

UPDATED = "1 January 2027"
OPERATOR = "PQRA, the regulatory, quality and pharmacovigilance consultancy of Dimitrios Gkikas"
CITY = "Marousi, Athens, Greece"
EMAIL = "info@pqra.gr"
PHONE = "+30 210 996 7585"
# Provider identification required by P.D. 131/2003 art. 4 (Greek e-commerce rules)
LEGAL_NAME = "Dimitrios Gkikas (trading as PQRA)"
ADDRESS = "Leof. Kifisias 44, 151 25 Marousi, Athens, Greece"
VAT_NO = "EL131680720"
DISCLAIMER_UPDATED = "16 November 2026"

# One-line notice for every page footer
FOOTER_NOTE = ("General information only, not medical, regulatory, legal or investment advice. Content is produced with "
               "AI assistance and may contain errors: always check the official source before acting. "
               '<a href="/disclaimer">Full disclaimer</a>.')

CSS = """.lg{max-width:780px;margin:34px auto 10px;padding:0 16px;line-height:1.65;font-size:16.5px}
.lg h1{font-size:32px;line-height:1.2;margin-bottom:6px}.lg .upd{color:#64748b;font-size:13.5px;margin-bottom:22px}
.lg h2{font-size:20px;margin:26px 0 8px}.lg p,.lg li{margin:8px 0}.lg ul{padding-left:22px}
.lg a{color:inherit;text-decoration:underline;text-underline-offset:2px}
.lg .card{border:1px solid rgba(100,116,139,.35);border-radius:12px;padding:16px 18px;margin:14px 0}
.lg nav.lgn{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:14px;margin-top:34px;padding-top:16px;border-top:1px solid rgba(100,116,139,.3)}"""


def _nav() -> str:
    return ('<nav class="lgn"><a href="/about">About</a><a href="/contact">Contact</a><a href="/editorial-policy">Editorial policy</a>'
            '<a href="/privacy">Privacy</a><a href="/cookies">Cookies</a><a href="/terms">Terms of use</a><a href="/disclaimer">Disclaimer</a></nav>')


def bodies(s: dict) -> dict[str, tuple[str, str, str]]:
    """s: name, domain, what (one sentence), audience, sister (name, url), accounts (bool), payments (bool).
    Returns path -> (title, description, html)."""
    n, sister_n, sister_u = s["name"], s["sister"][0], s["sister"][1]
    contact = (f'<div class="card"><b>{_e(n)}</b><br>Published by {_e(OPERATOR)}<br>{_e(CITY)}<br>'
               f'Email: <a href="mailto:{EMAIL}">{EMAIL}</a><br>Phone: {_e(PHONE)}</div>')
    acc = ("<li><b>Account data</b> if you sign in to a paid product: your name, email address and the "
           "identifier returned by Google or Microsoft sign-in, used to run your account.</li>") if s.get("accounts") else ""
    pay = ("<li><b>Payment data</b> is handled by Stripe, our payment processor. We never see or store your card details; "
           "we keep the subscription status and invoices Stripe returns to us.</li>") if s.get("payments") else ""

    about = f"""<h1>About {_e(n)}</h1><div class="upd">{_e(s['domain'])}</div>
<p>{_e(s['what'])}</p>
<p>{_e(n)} is written for {_e(s['audience'])}.</p>
<h2>What you find here</h2>
<ul><li><b><a href="/news">News</a></b> on sales, prices, deals, approvals and patents. Each story lists its sources and has a chart drawn from them.</li>
<li><b><a href="/tools">Calculators</a></b> that answer one question each and explain the rule behind the answer.</li>
<li><b><a href="/data/best-selling-drugs">The 100 best-selling medicines</a></b>, with 2025 sales, the document each figure comes from, and scenarios to 2031.</li>
<li><b><a href="/guides">Guides</a></b> with worked examples, sources and the date of the last check.</li>
<li><b><a href="/calendar">FDA and EMA dates</a></b> and a <b><a href="/filings">newswire of official filings</a></b>, linked to the original records.</li></ul>
<h2>What changed in January 2027</h2>
<p>Until the end of 2026 {_e(n)} was a news site with many short articles a day, drafted with AI from press releases. We stopped
that. The newswire now links straight to the original documents. We publish fewer stories, and only when we can add something: a
comparison, a calculation or data of our own.</p>
<h2>Who publishes {_e(n)}</h2>
<p>{_e(n)} is published by {_e(OPERATOR)}, based in {_e(CITY)}. PQRA has worked in pharmaceutical regulatory affairs,
quality and pharmacovigilance for clients in Greece and Cyprus, and that experience decides what the site covers and how
it explains it.</p>
<p>Our sister site <a href="{_e(sister_u)}">{_e(sister_n)}</a> covers the {_e(s['sister_scope'])}.</p>
<h2>How the site is funded</h2>
<p>Everything on the pages listed above is free, without an account. The site is funded by advertising (Google AdSense), by paid
market analyses and software for companies, and it is published by a consultancy that wants to be known for good work.
Advertisers have no influence on what we write, and ads appear only on pages with content of our own.</p>
<h2>How we work</h2>
<p>See our <a href="/editorial-policy">editorial policy</a> for our sources, our use of AI tools and how to ask for a correction.</p>
{contact}"""

    contact_html = f"""<h1>Contact {_e(n)}</h1><div class="upd">We usually reply within two working days.</div>
{contact}
<h2>What to write to us about</h2>
<ul><li><b>Corrections:</b> tell us the page address and what is wrong. We check against the official source and correct
the story, with a note on the page when the change is material.</li>
<li><b>News and announcements:</b> regulators and companies can send official documents and releases.</li>
<li><b>Advertising, enterprise plans and custom work:</b> ask for a proposal.</li>
<li><b>Privacy requests:</b> access, correction or deletion of your data, or unsubscribing from our emails
(every email also has an unsubscribe link). See our <a href="/privacy">privacy policy</a>.</li></ul>"""

    editorial = f"""<h1>Editorial policy</h1><div class="upd">Last updated {UPDATED}</div>
<h2>Sources</h2>
<p>We work from primary records wherever they exist: laws and official journals, medicines regulators (FDA, EMA and national
authorities), company reports and filings with the US Securities and Exchange Commission. Each story, guide and calculator lists its
sources. Where we rely on a study or a secondary source, we name it. We do not rewrite other publications' articles.</p>
<h2>Use of AI tools</h2>
<p>We use AI language models (Anthropic's Claude) to draft texts, to check them against the sources and to write code. Facts,
figures and dates are compared with the listed source, and worked examples are recalculated. Each page shows the date of the
last check. AI can still make mistakes, which is why every source is linked. The publisher, {_e(OPERATOR)}, is responsible for
what appears here.</p>
<h2>Examples, estimates and opinions</h2>
<p>Companies in worked examples are invented, and the text says so. Estimates, such as sales after 2025 or the year in which
protection ends, are marked as ours, with the method. We do not give investment recommendations.</p>
<h2>What we choose to cover</h2>
<p>A story has to add something to the document it is based on: a comparison, a calculation, or figures from our own database. If it
does not, the item stays in the newswire, which links to the original. We also report it when our own forecasts turn out wrong.</p>
<h2>Keeping pages up to date</h2>
<p>When a rule changes, we change the page and its date. We would rather have thirty pages that are right than a thousand that
were right once.</p>
<h2>Corrections</h2>
<p>If something is wrong, write to <a href="mailto:{EMAIL}">{EMAIL}</a> with the page address. We check against the
official source and correct promptly.</p>
<h2>Independence and conflicts of interest</h2>
<p>{_e(n)} and PQRA have the same owner, and PQRA's services are promoted in labelled house advertisements. Companies do not
pay to be mentioned, and we do not publish sponsored articles.</p>"""

    privacy = f"""<h1>Privacy &amp; cookie policy</h1><div class="upd">Last updated {UPDATED}</div>
<p>This policy explains what personal data {_e(n)} ({_e(s['domain'])}) collects, why, and your rights under the EU
General Data Protection Regulation (GDPR).</p>
<h2>Who is responsible</h2>
<p>The data controller is {_e(OPERATOR)}, {_e(CITY)}. Contact: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>What we collect and why</h2>
<ul><li><b>Reader account and subscription:</b> your email address, confirmed through a link we email you, so we can sign
you in and give subscribers access to full articles (legal basis: performing the contract you asked for). A cookie on your
device keeps you signed in for a year; there is no password. Payments and the subscription are handled by Stripe; we keep the
subscription status and Stripe's customer reference, never card details. Because the subscription is sold through Link
(Stripe) as seller of record, Stripe and Link also process your payment and billing details as an independent controller. Ask us at any time to delete your account.</li>
<li><b>Newsletter:</b> your email address, so we can send the daily email you asked for (legal basis: your consent,
which you can withdraw at any time with the unsubscribe link).</li>
{acc}{pay}
<li><b>Messages</b> you send us, to answer them (legitimate interest).</li>
<li><b>Server logs:</b> IP address, browser and pages requested, kept for a short time for security and to keep the site
running (legitimate interest).</li></ul>
<p>We do not sell personal data.</p>
<h2>Advertising and cookies</h2>
<p>This site shows advertising from Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on
a user's prior visits to this website or other websites. Google's use of advertising cookies enables it and its partners to
serve ads to you based on your visits to this site and/or other sites on the Internet.</p>
<ul><li>You can opt out of personalised advertising in Google's
<a href="https://adssettings.google.com" rel="noopener">Ads Settings</a>, or opt out of some third-party vendors' use of
cookies for personalised advertising at <a href="https://www.aboutads.info/choices/" rel="noopener">aboutads.info</a>
and <a href="https://www.youronlinechoices.eu/" rel="noopener">youronlinechoices.eu</a>.</li>
<li>How Google uses data when you use partner sites:
<a href="https://policies.google.com/technologies/partner-sites" rel="noopener">policies.google.com/technologies/partner-sites</a>.</li>
<li>Visitors in the European Economic Area, the UK and Switzerland are asked for consent through a consent message before
personalised ads are shown. You can change your choice at any time from the privacy link in that message.</li></ul>
<p>Besides advertising cookies, the site uses only cookies that are strictly necessary, for example to keep you signed in.</p>
<h2>How long we keep data</h2>
<p>Newsletter addresses until you unsubscribe; account and billing records for as long as the account is open and then as
long as Greek tax law requires; server logs for up to 90 days.</p>
<h2>Who processes data for us</h2>
<p>Our hosting provider (Render), our email delivery provider, Google (advertising and sign-in), Microsoft (sign-in) and
Stripe (payments). Some of them are in the United States; transfers rely on the EU-US Data Privacy Framework or the
European Commission's standard contractual clauses.</p>
<h2>Your rights</h2>
<p>You can ask to access, correct, delete or export your data, to restrict or object to processing, and to withdraw consent.
Write to <a href="mailto:{EMAIL}">{EMAIL}</a>. You can also complain to the Hellenic Data Protection Authority
(<a href="https://www.dpa.gr" rel="noopener">dpa.gr</a>).</p>
<h2>Changes</h2><p>We will post any change to this policy on this page, with the date at the top.</p>"""

    terms = f"""<h1>Terms of use</h1><div class="upd">Last updated {UPDATED}</div>
<p>By using {_e(s['domain'])} you accept these terms. The site is published by {_e(OPERATOR)}, {_e(CITY)}.</p>
<h2>Information only</h2>
<p>Content on {_e(n)} is for professional information. It is not medical, legal, regulatory or investment advice. Dates,
figures and decisions can change after publication: always confirm against the official source before acting on them.</p>
<h2>Intellectual property</h2>
<p>Our stories, analyses, data compilations and design belong to the publisher. You may quote short extracts with a link
to the original page. Republishing whole articles, or systematic copying or scraping, needs our written permission. Official
documents we link to remain the property of their authors.</p>
<h2>Links</h2>
<p>We link to official websites we do not control and are not responsible for their content or availability.</p>
<h2>Reader subscription</h2>
<p>Full articles on VigiEye and CompePharma need a reader subscription of $4.99 per month, any VAT or sales tax included, billed
monthly until you cancel. Payments are processed through Stripe's Managed Payments: the subscription is sold through Link
(Stripe), which acts as the seller of record, charges the tax that applies in your country and sends your receipts and
invoices. You can cancel at any time at link.com, from the link in your account or by emailing us; access continues
until the end of the period you paid for, and paid periods are not refunded. Access starts immediately when you subscribe:
by subscribing you ask for that and accept that the 14-day right of withdrawal for digital content ends once access starts.
We may change the price with at least 30 days' notice by email; the change applies from your next billing period.</p>
<h2>Other paid products</h2>
<p>Subscriptions and enterprise products are also governed by the terms shown when you buy them.</p>
<h2>Liability</h2>
<p>We work to keep the site accurate and available but cannot guarantee either. To the extent the law allows, we are not
liable for losses arising from use of the site or reliance on its content. See the full <a href="/disclaimer">legal
disclaimer</a>.</p>
<h2>Law</h2>
<p>These terms are governed by Greek law, and the courts of Athens have jurisdiction, without prejudice to any mandatory
consumer protection rules of your country of residence.</p>
<p>Questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""

    disclaimer = f"""<h1>Legal disclaimer</h1><div class="upd">Last updated {DISCLAIMER_UPDATED}</div>
<p>Please read this disclaimer before relying on anything published on {_e(s['domain'])}. By using the site you accept it,
together with our <a href="/terms">terms of use</a>.</p>
<h2>1. General information only</h2>
<p>Everything on {_e(n)} (news, analysis, opinion, calendars, data, newsletters and any other material) is general
information for professionals in the pharmaceutical and life-sciences sector. It is <b>not</b> medical, clinical,
pharmaceutical, regulatory, legal, tax, financial or investment advice, and it does not create a client, consultancy or
any other professional relationship with the publisher or PQRA. Do not act, or refrain from acting, on it without taking
advice that fits your own circumstances.</p>
<h2>2. Accuracy and official sources</h2>
<p>Our stories are drawn from public official records (regulators, official journals, courts and company filings), and each
one links to its source. Those records can be updated, corrected or withdrawn after we report them, and summaries can omit
detail. We do not warrant that any content is accurate, complete, current or fit for a particular purpose. The official
source always prevails: check it before making any regulatory, clinical, commercial or investment decision. Deadlines and
dates in particular must be confirmed with the competent authority.</p>
<h2>3. Use of artificial intelligence</h2>
<p>Content on this site is drafted with the help of AI language models, under the editorial control and responsibility of
the publisher (see our <a href="/editorial-policy">editorial policy</a>). AI-assisted text can contain errors, omissions or
outdated information. Please tell us about any mistake you find and we will correct it.</p>
<h2>4. Medicines and health</h2>
<p>Mentions of medicines, medical devices or treatments are news reporting for professionals. They are not advertising or
promotion of any product and not a recommendation to prescribe, use or stop using anything. Patients should talk to their
doctor or pharmacist. Report suspected side effects to your national medicines authority (in Greece, the EOF at
<a href="https://www.eof.gr" rel="noopener">eof.gr</a>).</p>
<h2>5. Companies, markets and investments</h2>
<p>Reporting or analysis about companies, deals, earnings or the possible effect of news on a company is not an investment
recommendation, an offer, or a solicitation to buy or sell any security, and it does not take account of anyone's
investment objectives or financial situation. Past performance and our analysis are no guide to future results. Consult an
authorised financial adviser before investing.</p>
<h2>6. Links, third parties and advertising</h2>
<p>Links to official and third-party websites, and advertisements shown on the site (including Google AdSense and PQRA house
advertisements), are provided for convenience. We do not control or endorse third-party content, products or services and are
not responsible for them.</p>
<h2>7. Limitation of liability</h2>
<p>To the fullest extent permitted by applicable law, the publisher, PQRA and their staff and contributors are not liable for
any direct, indirect, incidental or consequential loss or damage (including loss of profit, revenue, data or business
opportunity, regulatory sanctions or missed deadlines) arising from use of, or reliance on, the site or its content, or from
the site being unavailable. Nothing in this disclaimer excludes or limits liability that cannot be excluded or limited under
applicable law, including liability for intent or gross negligence, or the mandatory rights of consumers.</p>
<h2>8. Corrections and complaints</h2>
<p>If you believe something we published is inaccurate, unfair or infringes your rights, write to
<a href="mailto:{EMAIL}">{EMAIL}</a> with the page address and what you believe is wrong. We review every request promptly,
correct or remove material that is wrong, and note material corrections on the page.</p>
<h2>9. Publisher information</h2>
<div class="card"><b>{_e(n)}</b> ({_e(s['domain'])})<br>Published by {_e(LEGAL_NAME)}<br>{_e(ADDRESS)}<br>
VAT number: {_e(VAT_NO)}<br>Email: <a href="mailto:{EMAIL}">{EMAIL}</a> · Phone: {_e(PHONE)}<br>
Editorial responsibility: Dimitrios Gkikas</div>
<p>This disclaimer is governed by Greek law. If any part of it is found unenforceable, the rest remains in effect.</p>"""

    return {
        "/disclaimer": (f"Legal disclaimer | {n}", f"Legal disclaimer, limitation of liability and publisher information for {s['domain']}.", disclaimer),
        "/about": (f"About {n}", f"Who publishes {n}, what you find here and how it is funded.", about),
        "/contact": (f"Contact {n}", f"Contact {n} for corrections, news, advertising, enterprise plans or privacy requests.", contact_html),
        "/editorial-policy": (f"Editorial policy | {n}", f"{n}'s sources, use of AI tools, estimates, corrections and independence.", editorial),
        "/privacy": (f"Privacy & cookie policy | {n}", f"How {n} handles personal data, cookies and advertising.", privacy),
        "/terms": (f"Terms of use | {n}", f"Terms of use for {s['domain']}.", terms),
    }


def make_router(site: dict, page_fn) -> APIRouter:
    """page_fn(title, description, path, body_html) -> HTMLResponse, using the site's own chrome."""
    router = APIRouter()
    # Terms, privacy and cookie policies (English and Greek) are full standalone pages kept in static/legal/;
    # they replace the short built-in versions below when the files are present.
    legal_dir = _Path(__file__).resolve().parent / "static" / "legal"
    served = set()
    for kind in ("terms", "privacy", "cookies"):
        for lang, suffix in (("en", ""), ("el", "/el")):
            f = legal_dir / f"{kind}-{lang}.html"
            if f.exists():
                router.add_api_route(f"/{kind}{suffix}", (lambda _f=f: _FileResponse(_f, media_type="text/html")),
                                     methods=["GET"], include_in_schema=False)
                served.add(f"/{kind}{suffix}")
    for path, (title, desc, html) in bodies(site).items():
        if path in served:
            continue
        def handler(_t=title, _d=desc, _p=path, _h=html) -> HTMLResponse:
            return page_fn(_t, _d, _p, f'<style>{CSS}</style><main class="lg">{_h}{_nav()}</main>')
        router.add_api_route(path, handler, methods=["GET"], response_class=HTMLResponse, include_in_schema=False)
    return router


FOOTER_LINKS = ('<a href="/about">About</a> · <a href="/contact">Contact</a> · <a href="/editorial-policy">Editorial policy</a> · '
                '<a href="/privacy">Privacy</a> · <a href="/cookies">Cookies</a> · <a href="/terms">Terms</a> · <a href="/disclaimer">Disclaimer</a> · <a href="#" onclick="window.cpConsentOpen&&cpConsentOpen();return false">Cookie settings</a>')
PATHS = ["/about", "/contact", "/editorial-policy", "/privacy", "/cookies", "/terms", "/disclaimer"]
