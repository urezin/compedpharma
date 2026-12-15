"""
Google AdSense (Auto ads) for this site.

A small ASGI middleware that
  * inserts the AdSense loader and account meta tag before </head> of every public HTML page, and
  * serves /ads.txt,
so no page template has to be edited. Private areas (the logged-in app, admin, APIs) are excluded:
ads never appear inside the product. Which ad formats show, and where, is set in the AdSense
account (Ads > By site > Auto ads), not here.

Consent: the AdSense loader is NOT in the page. A small banner asks first; adsbygoogle.js is loaded only after
the visitor clicks Accept (choice kept 6 months in the cp_consent cookie, reopened from "Cookie settings").
Google's AdSense crawlers (Mediapartners-Google, AdsBot-Google) get the loader directly so site review can see it.

Turn it off without a deploy by setting ADSENSE_CLIENT to an empty string; change account the same way.
"""
from __future__ import annotations

import os

ADSENSE_CLIENT = os.environ.get("ADSENSE_CLIENT", "ca-pub-4782116626518435").strip()


_LOADER = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={c}"
_AD_CRAWLERS = (b"mediapartners-google", b"adsbot-google", b"google-adwords")

_BANNER = """<style>#cpc{position:fixed;left:16px;right:16px;bottom:16px;z-index:2147483000;max-width:760px;margin:0 auto;
background:#fff;color:#0f172a;border:1px solid #cbd5e1;border-top:4px solid #e4322b;border-radius:6px;
box-shadow:0 14px 44px rgba(0,0,0,.25);padding:16px 18px;font:14.5px/1.5 Inter,system-ui,sans-serif;display:none}
#cpc p{margin:0 0 12px}#cpc a{color:#e4322b;font-weight:700}#cpc .b{display:flex;gap:10px;flex-wrap:wrap}
#cpc button{flex:1;min-width:140px;padding:10px 14px;border-radius:4px;font:800 14px Inter,system-ui,sans-serif;cursor:pointer;border:1.5px solid #0f172a}
#cpc .y{background:#0f172a;color:#fff}#cpc .n{background:#fff;color:#0f172a}</style>
<div id="cpc" role="dialog" aria-live="polite" aria-label="Cookie consent"><p><b>Cookies and ads.</b> We would like to use
advertising cookies from Google AdSense to keep CompePharma free. Ads only load if you accept. Strictly necessary cookies are always on.
See our <a href="/cookies">cookie policy</a> and <a href="/privacy">privacy policy</a>.</p>
<div class="b"><button class="n" type="button" onclick="cpConsentSet('denied')">Reject</button>
<button class="y" type="button" onclick="cpConsentSet('granted')">Accept</button></div></div>
<script>(function(){var K='cp_consent',SRC='__SRC__';
function get(){var m=document.cookie.match(/(?:^|; )cp_consent=([^;]*)/);return m?m[1]:'';}
function load(){if(document.getElementById('cp-ads'))return;var s=document.createElement('script');s.id='cp-ads';s.async=true;
s.src=SRC;s.crossOrigin='anonymous';document.head.appendChild(s);}
function box(v){var b=document.getElementById('cpc');if(b)b.style.display=v?'block':'none';}
window.cpConsentSet=function(v){document.cookie=K+'='+v+';path=/;max-age=15552000;SameSite=Lax'+(location.protocol==='https:'?';Secure':'');
box(false);if(v==='granted')load();else if(document.getElementById('cp-ads'))location.reload();};
window.cpConsentOpen=function(){box(true);};
function init(){var v=get();if(v==='granted')load();else if(v!=='denied')box(true);}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();})();</script>"""


def _snippet(crawler: bool = False) -> bytes:
    c = ADSENSE_CLIENT
    meta = f'<meta name="google-adsense-account" content="{c}">'
    if crawler:
        return (meta + f'<script async src="{_LOADER.format(c=c)}" crossorigin="anonymous"></script>').encode()
    return meta.encode()


def _banner() -> bytes:
    return _BANNER.replace("__SRC__", _LOADER.format(c=ADSENSE_CLIENT)).encode()


def _ads_txt() -> bytes:
    pub = ADSENSE_CLIENT.replace("ca-", "", 1)
    return f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n".encode()


class AdSenseMiddleware:
    def __init__(self, app, exclude: tuple[str, ...] = ()):
        self.app = app
        self.exclude = tuple(exclude)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not ADSENSE_CLIENT:
            return await self.app(scope, receive, send)
        path = scope.get("path") or "/"
        if path == "/ads.txt" and scope.get("method") in ("GET", "HEAD"):
            body = _ads_txt()
            await send({"type": "http.response.start", "status": 200,
                        "headers": [(b"content-type", b"text/plain; charset=utf-8"),
                                    (b"content-length", str(len(body)).encode()),
                                    (b"cache-control", b"public, max-age=86400")]})
            await send({"type": "http.response.body", "body": body if scope["method"] == "GET" else b""})
            return
        if any(path == p or path.startswith(p.rstrip("/") + "/") for p in self.exclude):
            return await self.app(scope, receive, send)

        ua = dict(scope.get("headers") or []).get(b"user-agent", b"").lower()
        crawler = any(b in ua for b in _AD_CRAWLERS)
        start: dict | None = None
        chunks: list[bytes] = []
        is_html = False

        async def _send(msg):
            nonlocal start, is_html
            if msg["type"] == "http.response.start":
                ctype = dict(msg.get("headers") or []).get(b"content-type", b"")
                enc = dict(msg.get("headers") or []).get(b"content-encoding", b"")
                is_html = ctype.startswith(b"text/html") and not enc and msg.get("status", 200) == 200
                if not is_html:
                    return await send(msg)
                start = msg
                return
            if not is_html:
                return await send(msg)
            chunks.append(msg.get("body", b""))
            if msg.get("more_body"):
                return
            body = b"".join(chunks)
            if b"google-adsense-account" not in body:
                i = body.lower().find(b"</head>")
                if i != -1:
                    body = body[:i] + _snippet(crawler) + body[i:]
                if not crawler:
                    j = body.lower().rfind(b"</body>")
                    if j != -1:
                        body = body[:j] + _banner() + body[j:]
            headers = [(k, v) for k, v in (start.get("headers") or []) if k.lower() != b"content-length"]
            headers.append((b"content-length", str(len(body)).encode()))
            await send({**start, "headers": headers})
            await send({"type": "http.response.body", "body": body})

        await self.app(scope, receive, _send)
