"""Story photographs. Free-licence photos from Unsplash, chosen by hand: objects and buildings only, no people.
A story gets its photo from art["photo"], else the calendar for a month chart, else from its first topic.
The site fetches each photo once, keeps a copy and serves it from /photo/<key>-<width>.jpg."""
import os
import threading

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse, Response

router = APIRouter()
# key: (Unsplash photo id, photographer's Unsplash name, what it shows)
PHOTOS = {
    "tablets": ("1471864190281-a93a3070b6de", "freestocks", "Tablets and capsules of many colours"),
    "pen": ("1745939921744-ba8ef27940bf", "haberdoedas", "A semaglutide injection pen"),
    "bottle": ("1628771065518-0d82f1938462", "towfiqu999999", "Pills spilling from a bottle"),
    "money": ("1690786800314-1f33de7353a6", "jccards", "Blister packs on a stack of euro notes"),
    "towers": ("1462396240927-52058a6a84ec", "impatrickt", "Glass office towers seen from below"),
    "lab": ("1578496479273-878c39a9d5e0", "nci", "Rows of sample tubes in a laboratory"),
    "ema": ("1594810205183-18a8b0ce6c13", "guillaumeperigois", "European Union flags in front of the Commission building"),
    "eu": ("1774771759351-5ea38c80b041", "fabiankleiser", "The European Union flag on a glass building"),
    "calendar": ("1611988615248-5d4f0b9ac31e", "kyrie3", "A small desk calendar"),
    "blister": ("1584308666744-24d5c474f2ae", "lenscapewithme", "Blister packs of tablets"),
    "packs": ("1631549916768-4119b2e5f926", "roberto_sorin", "A pile of blister packs"),
    "gavel": ("1589216532372-1c2a367900d9", "tingeyinjurylawfirm", "A judge's gavel"),
}
BY_TOPIC = {"markets": "tablets", "pricing": "money", "deals": "towers", "launches": "lab", "legal": "blister"}
WIDTHS = (480, 1200)
_DIR = os.environ.get("PHOTO_CACHE", "/tmp/cp-photos")
_LOCK = threading.Lock()


def key(story) -> str:
    a = story["art"]
    k = a.get("photo") or ("calendar" if a.get("kind") == "month" else BY_TOPIC.get(story["topics"][0], "tablets"))
    return k if k in PHOTOS else "tablets"


def _src(k: str, w: int) -> str:
    return f"https://images.unsplash.com/photo-{PHOTOS[k][0]}?w={w}&h={w * 9 // 16}&fit=crop&q=76&fm=jpg"


def img(story, lead: bool = False) -> str:
    k = key(story)
    return (f'<img src="/photo/{k}-{1200 if lead else 480}.jpg" srcset="/photo/{k}-480.jpg 480w, /photo/{k}-1200.jpg 1200w" sizes="{"(max-width:860px) 100vw, 560px" if lead else "(max-width:560px) 112px, 210px"}" '
            f'alt="{PHOTOS[k][2]}" width="1200" height="675"{"" if lead else " loading=lazy"} decoding="async">')


def credit(story) -> str:
    k = key(story)
    return f'{PHOTOS[k][2]}. Photo: <a href="https://unsplash.com/@{PHOTOS[k][1]}" rel="noopener nofollow">{PHOTOS[k][1]}</a> on Unsplash.'


@router.get("/photo/{name}.jpg", include_in_schema=False)
def photo(name: str):
    k, _, w = name.rpartition("-")
    if k not in PHOTOS or not w.isdigit() or int(w) not in WIDTHS:
        raise HTTPException(404)
    path = os.path.join(_DIR, f"{name}.jpg")
    if not os.path.isfile(path):
        with _LOCK:
            if not os.path.isfile(path):
                try:
                    r = httpx.get(_src(k, int(w)), timeout=12, follow_redirects=True)
                    if r.status_code != 200 or not r.headers.get("content-type", "").startswith("image/") or len(r.content) < 2000:
                        raise ValueError(r.status_code)
                    os.makedirs(_DIR, exist_ok=True)
                    with open(path + ".part", "wb") as f:
                        f.write(r.content)
                    os.replace(path + ".part", path)
                except Exception:
                    return RedirectResponse(_src(k, int(w)), status_code=302)        # the reader's browser loads it from the source instead
    with open(path, "rb") as f:
        return Response(f.read(), media_type="image/jpeg", headers={"Cache-Control": "public, max-age=2592000"})
