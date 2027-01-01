"""
Google AdSense (Auto ads) for this site.

A small ASGI middleware that
  * inserts the AdSense loader and account meta tag before </head> of every public HTML page, and
  * serves /ads.txt,
so no page template has to be edited. Private areas (the logged-in app, admin, APIs) are excluded:
ads never appear inside the product. Which ad formats show, and where, is set in the AdSense
account (Ads > By site > Auto ads), not here.

Consent: Google's own certified consent message (AdSense > Privacy & messaging > European regulations, published for this
site) asks visitors in the EEA, the UK and Switzerland. It is delivered by the ad script itself, so the script loads
without a banner of our own in front of it. Every visitor and every crawler gets the same page.

Turn it off without a deploy by setting ADSENSE_CLIENT to an empty string; change account the same way.
"""
from __future__ import annotations

import os

ADSENSE_CLIENT = os.environ.get("ADSENSE_CLIENT", "ca-pub-4782116626518435").strip()


_LOADER = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={c}"

def _snippet(ads: bool) -> bytes:
    """Account tag on every public page; the ad script only on pages with enough content of our own."""
    meta = f'<meta name="google-adsense-account" content="{ADSENSE_CLIENT}">'
    return (meta + (f'<script async src="{_LOADER.format(c=ADSENSE_CLIENT)}" crossorigin="anonymous"></script>' if ads else "")).encode()


def _ads_txt() -> bytes:
    pub = ADSENSE_CLIENT.replace("ca-", "", 1)
    return f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n".encode()


class AdSenseMiddleware:
    def __init__(self, app, exclude: tuple[str, ...] = (), allowed=None):
        self.app = app
        self.allowed = allowed or (lambda path: True)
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
                    body = body[:i] + _snippet(self.allowed(path)) + body[i:]
            headers = [(k, v) for k, v in (start.get("headers") or []) if k.lower() != b"content-length"]
            headers.append((b"content-length", str(len(body)).encode()))
            await send({**start, "headers": headers})
            await send({"type": "http.response.body", "body": body})

        await self.app(scope, receive, _send)


ADSENSE_SLOT = os.environ.get("ADSENSE_SLOT", "").strip()      # number of a responsive display ad unit, created in AdSense after approval


def unit() -> str:
    """A labelled ad place inside the content. Empty until ADSENSE_SLOT is set, so nothing shows before approval."""
    if not (ADSENSE_CLIENT and ADSENSE_SLOT.isdigit()):
        return ""
    return (f'<aside class="adu" aria-label="Advertisement"><span>Advertisement</span><ins class="adsbygoogle" style="display:block" data-ad-client="{ADSENSE_CLIENT}" data-ad-slot="{ADSENSE_SLOT}" '
            'data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle = window.adsbygoogle || []).push({});</script></aside>')
