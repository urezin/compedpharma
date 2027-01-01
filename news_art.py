"""Chart art. The pill is the unit: bars are capsules, deals are tablets, dates sit in a blister pack.
A story names a kind and its data, so new stories need no new drawing code:
  art=dict(tone="butter", kind="columns", rows=[("2025", 46, "46"), ("2026", 61, "61")], hot="2026", label="...")
Kinds: columns, bars, slope, tablets, month. Tones: butter, cobalt, mint, lilac, coral, ink, sky, foil. 1200 x 675."""
import calendar
import math

INK = "#131a2b"
TONES = {"butter": "#ffc433", "cobalt": "#2c55f0", "mint": "#7fdcc2", "lilac": "#cbbcff", "coral": "#ff7a66", "ink": "#131a2b", "sky": "#a9dcf8", "foil": "#dfe5ea"}
DARK = {"cobalt", "ink"}
RED = "#e02433"


def _t(x, y, s, size=26, fill=INK, w=600, a="start"):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size:.0f}" font-weight="{w}" fill="{fill}" text-anchor="{a}" style="font-family:var(--sans,Arial,sans-serif);letter-spacing:-.02em">{s}</text>'


DEFS = ('<defs><linearGradient id="pgh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#131a2b" stop-opacity=".2"/></linearGradient>'
        '<linearGradient id="pgv" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#131a2b" stop-opacity=".2"/></linearGradient>'
        '<linearGradient id="pgd" x1=".2" y1="0" x2=".75" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#131a2b" stop-opacity=".18"/></linearGradient></defs>')


def _h(x, y, w, h, c1, c2=None, split=.5):
    """Horizontal capsule; c2 colours the part right of the split."""
    r, w = h / 2, max(w, h)
    s = f'<rect x="{x + 3:.1f}" y="{y + h * .14:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="#131a2b" opacity=".16"/><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="{c2 or c1}"/>'
    if c2:
        m = min(max(x + w * split, x + r), x + w - r)
        s += f'<path d="M{m:.1f} {y:.1f}H{x + r:.1f}a{r:.1f} {r:.1f} 0 0 0 0 {h:.1f}H{m:.1f}z" fill="{c1}"/><rect x="{m - 1.5:.1f}" y="{y:.1f}" width="3" height="{h:.1f}" fill="#131a2b" opacity=".16"/>'
    return s + f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="url(#pgh)"/>'


def _v(x, base, w, h, c1, c2=None):
    """Upright capsule standing on `base`; c2 colours the lower half. Short values become a flat tablet."""
    r, y = min(w, h) / 2, base - h
    s = f'<rect x="{x + 6:.1f}" y="{y + 5:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="#131a2b" opacity=".16"/><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="{c2 if c2 and h > w * 1.3 else c1}"/>'
    if c2 and h > w * 1.3:
        m = y + h / 2
        s += f'<path d="M{x:.1f} {m:.1f}V{y + r:.1f}a{r:.1f} {r:.1f} 0 0 1 {w:.1f} 0V{m:.1f}z" fill="{c1}"/><rect x="{x:.1f}" y="{m - 1.5:.1f}" width="{w:.1f}" height="3" fill="#131a2b" opacity=".16"/>'
    return s + f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" fill="url(#pgv)"/>'


def _o(x, y, r, c):
    return (f'<circle cx="{x + r * .04:.1f}" cy="{y + r * .09:.1f}" r="{r:.1f}" fill="#131a2b" opacity=".17"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#pgd)"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .88:.1f}" fill="none" stroke="#131a2b" stroke-opacity=".15" stroke-width="{max(1.5, r * .02):.1f}"/>')


def columns(a, fg, hi, lo):
    rows, n = a["rows"], len(a["rows"])
    top = max(v for _, v, _ in rows)
    gap = 1060 / n
    w, b = min(gap * .66, 120), ""
    for i, (k, v, lab) in enumerate(rows):
        x, h, hot = 70 + gap * i + (gap - w) / 2, max(v / top * 440, 8), k == a.get("hot")
        b += _v(x, 592, w, h, hi if hot or k in a.get("solid", ()) else lo, "#fff" if hot else None) + _t(x + w / 2, 592 - h - 20, lab, 58 if hot else 33, fg, 900 if hot else 700, "middle") + _t(x + w / 2, 643, k, 29, fg, 800 if hot else 500, "middle")
    return b


def bars(a, fg, hi, lo):
    rows, n = a["rows"], len(a["rows"])
    step = 560 / n
    h, b = step * .74, ""
    if a.get("title"):
        b += _t(390, 54, a["title"], 25, fg, 500)
    for i, (k, v, lab) in enumerate(rows):        # v: filled share, 0 to 1
        y, hot = 78 + i * step, k == a.get("hot")
        b += _t(366, y + h * .78, k, min(26, h * .95), fg, 800 if hot else 500, "end") + _h(390, y, 650, h, hi if hot else "#fff", "#5b7cf5" if a["tone"] == "cobalt" else lo, v) + _t(1062, y + h * .78, lab, min(26, h * .95), fg, 800)
    return b


def slope(a, fg, hi, lo):
    """Two or more lines between two dates, drawn as capsules. rows: (name, start, end, start label, end label)."""
    vs = [v for r in a["rows"] for v in r[1:3]]
    mn, mx = min(vs), max(vs)
    Y = lambda v: 520 - (v - mn) / (mx - mn) * 340
    x0, x1, b = 330, 830, ""
    for name, s, e, ls, le in sorted(a["rows"], key=lambda r: r[0] == a.get("hot")):
        hot = name == a.get("hot")
        ys, ye, th = Y(s), Y(e), 92 if hot else 50
        L, ang = math.hypot(x1 - x0, ye - ys), math.degrees(math.atan2(ye - ys, x1 - x0))
        b += f'<g transform="translate({x0} {ys:.1f}) rotate({ang:.2f})">{_h(-th / 2, -th / 2, L + th, th, "#fff", hi if hot else lo)}</g>'
        b += _t(x0 - th / 2 - 22, ys + 15, ls, 46 if hot else 40, fg, 800, "end") + _t(x1 + th / 2 + 26, ye + (6 if hot else 2), le, 66 if hot else 42, fg, 900 if hot else 700) + _t(x1 + th / 2 + 26, ye + (46 if hot else 38), name, 32 if hot else 29, fg, 600)
    return b + _t(x0, 642, a["from"], 27, fg, 500, "middle") + _t(x1, 642, a["to"], 27, fg, 500, "middle")


def tablets(a, fg, hi, lo):
    """First row is the large one. All circles share one scale, so areas compare."""
    (n0, v0, l0), rest = a["rows"][0], a["rows"][1:7]
    k = 196 / math.sqrt(v0)
    b = _o(236, 338, 196, hi) + _t(236, 350, l0, 88, "#fff", 900, "middle") + _t(236, 394, n0, 34, "#fff", 600, "middle")
    for i, (n, v, lab) in enumerate(rest):
        x, y, r = (582, 812, 1042)[i % 3], 192 if i < 3 else 482, k * math.sqrt(v)
        b += _o(x, y, r, "#fff") + _t(x, y + 6, lab, min(40, r * .36), INK, 800, "middle") + _t(x, y + 40, n, min(25, r * .23), INK, 500, "middle")
    return b


def month(a, fg, hi, lo):
    y, m, marks = a["year"], a["month"], a["marks"]
    weeks = calendar.monthcalendar(y, m)
    sh = min(100, 500 / len(weeks))
    b = f'<rect x="40" y="36" width="1120" height="603" rx="34" fill="#f6f8f9"/><rect x="40" y="36" width="1120" height="603" rx="34" fill="none" stroke="#131a2b" stroke-opacity=".12" stroke-width="2"/>' + _t(80, 104, f"{calendar.month_name[m]} {y}", 46, INK, 800)
    for r, wk in enumerate(weeks):
        for c, d in enumerate(wk):
            if not d:
                continue
            x, yy = 132 + c * 156, 174 + r * sh
            if d in marks:
                b += _h(x - 66, yy - sh * .41, 132, sh * .82, hi, "#fff", .46) + _t(x - 32, yy + 12, d, 33, "#fff", 900, "middle") + _t(x + 29, yy + 6, marks[d], 15, INK, 700, "middle")
            else:
                b += f'<circle cx="{x}" cy="{yy:.0f}" r="{sh * .38:.0f}" fill="#e1e7eb"/><circle cx="{x}" cy="{yy + 2:.0f}" r="{sh * .33:.0f}" fill="#eef2f4"/>' + _t(x, yy + 8, d, 23, "#6b7787", 500, "middle")
    return b


KINDS = {"columns": columns, "bars": bars, "slope": slope, "tablets": tablets, "month": month}


def tone(story) -> str:
    return TONES[story["art"]["tone"]]


def dark(story) -> bool:
    return story["art"]["tone"] in DARK


def art(story) -> str:
    a = story["art"]
    d = a["tone"] in DARK
    fg = "#fff" if d else INK
    hi = a.get("hi") or ("#ffc433" if d else RED)
    lo = a.get("lo") or ("#8296c9" if a["tone"] == "ink" else "#fff")
    return (f'<svg class="nart" viewBox="0 0 1200 675" role="img" aria-label="{a["label"]}" xmlns="http://www.w3.org/2000/svg"><rect width="1200" height="675" fill="{TONES[a["tone"]]}"/>{DEFS}'
            f'{KINDS[a["kind"]](a, fg, hi, lo)}</svg>')
