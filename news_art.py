"""Chart art for the stories: every picture on the site is drawn from the numbers in the text. 1200 x 675, inline SVG."""
import math

from news_data import APPROVALS, CLIFF, DEALS, MFP

NAVY, RED, TEAL, GOLD, PALE, MUT = "#0f1b2d", "#e5484d", "#57b8ac", "#f0c05a", "#eef2f5", "#9fb0c1"


def _t(x, y, s, size=26, fill="#fff", w=500, a="start", f="sans"):
    fam = "var(--serif,Georgia,serif)" if f == "serif" else "var(--sans,Archivo,Arial,sans-serif)"
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}" style="font-family:{fam}">{s}</text>'


def _svg(label, bg, body):
    return f'<svg class="nart" viewBox="0 0 1200 675" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg"><rect width="1200" height="675" fill="{bg}"/>{body}</svg>'


def cross():
    y = lambda v: 590 - (v - 12) / 20 * 480
    x0, x1 = 330, 860
    b = "".join(f'<line x1="{x}" x2="{x}" y1="86" y2="600" stroke="#2c3d54" stroke-width="2"/>' for x in (x0, x1))
    b += f'<line x1="{x0}" y1="{y(23.3):.0f}" x2="{x1}" y2="{y(25.0):.0f}" stroke="{MUT}" stroke-width="9"/><line x1="{x0}" y1="{y(15.6):.0f}" x2="{x1}" y2="{y(29.3):.0f}" stroke="{RED}" stroke-width="15"/>'
    for v, x, c, r in ((23.3, x0, MUT, 13), (25.0, x1, MUT, 13), (15.6, x0, RED, 18), (29.3, x1, RED, 18)):
        b += f'<circle cx="{x}" cy="{y(v):.0f}" r="{r}" fill="{c}"/>'
    b += _t(x0 - 34, y(23.3) + 13, "$23.3bn", 42, MUT, 700, "end") + _t(x0 - 34, y(15.6) + 13, "$15.6bn", 42, RED, 700, "end")
    b += _t(x1 + 36, y(29.3) + 4, "$29.3bn", 62, "#fff", 800) + _t(x1 + 36, y(29.3) + 44, "Mounjaro", 32, RED, 700) + _t(x1 + 36, y(25.0) + 12, "$25.0bn", 42, MUT, 700) + _t(x1 + 36, y(25.0) + 48, "Keytruda", 32, MUT, 600)
    b += _t(x0, 645, "Jan to Sep 2025", 27, MUT, 500, "middle") + _t(x1, 645, "Jan to Sep 2026", 27, MUT, 500, "middle")
    return _svg("Line chart. Mounjaro rises from 15.6 to 29.3 billion dollars and passes Keytruda, which rises from 23.3 to 25.0", NAVY, b)


def prices():
    rows = sorted(MFP, key=lambda r: r[3] / r[2])
    b, h, top = "", 36.4, 70
    for i, (n, _, c, d, _v) in enumerate(rows):
        y = top + i * h
        hot = n.startswith("Ozempic")
        b += _t(372, y + 21, n.split(",")[0], 24, "#fff" if hot else "#c9d4de", 700 if hot else 500, "end")
        b += f'<rect x="392" y="{y:.0f}" width="640" height="27" fill="#25364c"/><rect x="392" y="{y:.0f}" width="{640 * d / c:.0f}" height="27" fill="{GOLD if hot else TEAL}"/>'
        b += _t(1052, y + 22, f"-{round((1 - d / c) * 100)}%", 25, GOLD if hot else "#fff", 700)
    b += _t(392, 50, "New price as a share of the 2024 list price", 25, MUT)
    return _svg("Bar chart of 15 medicines: the new Medicare price as a share of the list price. Cuts run from 38 to 85 percent", NAVY, b)


def columns():
    b = f'<line x1="70" x2="1130" y1="590" y2="590" stroke="{NAVY}" stroke-width="3"/>'
    for i, (y, n) in enumerate(APPROVALS):
        x, h, hot = 84 + i * 117, n * 7.6, y == 2026
        b += f'<rect x="{x}" y="{590 - h:.0f}" width="88" height="{h:.0f}" fill="{"#c8232c" if hot else "#9db3c4"}"/>' + _t(x + 44, 590 - h - 16, n, 56 if hot else 34, "#c8232c" if hot else NAVY, 800 if hot else 600, "middle") + _t(x + 44, 632, y, 27, NAVY, 700 if hot else 500, "middle")
    return _svg("Column chart of new medicines approved by the FDA each year from 2018 to 2026. 2026 is highest with 61", PALE, b)


def month():
    marks = {21: "Duchenne", 28: "Lung infection", 29: "Tremor", 30: "Immune"}
    b = _t(64, 82, "January 2027", 50, NAVY, 600, f="serif")
    for i, d in enumerate("Mon Tue Wed Thu Fri Sat Sun".split()):
        b += _t(64 + i * 155, 138, d, 24, "#56657a", 600)
    for d in range(1, 32):
        c, r = (d + 3) % 7, (d + 3) // 7
        x, y = 64 + c * 155, 156 + r * 99
        on = d in marks
        b += f'<rect x="{x}" y="{y}" width="145" height="89" fill="{"#c8232c" if on else "#fff"}"/>' + _t(x + 13, y + 38, d, 33 if on else 27, "#fff" if on else "#7d8b9b", 800 if on else 500)
        if on:
            b += _t(x + 13, y + 73, marks[d], 19, "#fff", 600)
    return _svg("Calendar of January 2027 with four FDA target dates marked: 21, 28, 29 and 30 January", "#dfe7ec", b)


def cliff():
    b = f'<line x1="80" x2="1120" y1="590" y2="590" stroke="#3a4d66" stroke-width="3"/>'
    for i, (y, v, n) in enumerate(CLIFF):
        x, h, hot = 100 + i * 172, v * 5.75, y == 2029
        b += f'<rect x="{x}" y="{590 - h:.0f}" width="136" height="{h:.0f}" fill="{GOLD if hot else "#47617f"}"/>' + _t(x + 68, 590 - h - 18, f"${v:.0f}bn", 62 if hot else 36, GOLD if hot else "#fff", 800 if hot else 600, "middle") + _t(x + 68, 636, y, 30, GOLD if hot else MUT, 700 if hot else 500, "middle")
    return _svg("Column chart of 2025 sales by year of losing US protection. 2029 is highest with 81 billion dollars", NAVY, b)


ART = {"cross": cross, "prices": prices, "columns": columns, "month": month, "cliff": cliff}


def _deal_art():
    k = 205 / math.sqrt(41)          # one scale for all circles, so areas compare
    b = f'<circle cx="235" cy="338" r="205" fill="#c8232c"/>' + _t(235, 346, "$41bn", 94, "#fff", 800, "middle") + _t(235, 392, "Insmed", 34, "#fff", 600, "middle")
    xs = [592, 832, 1072]
    for i, (_, tgt, v) in enumerate(DEALS[1:]):
        x, y = xs[i % 3], 176 if i < 3 else 480
        b += f'<circle cx="{x}" cy="{y}" r="{k * math.sqrt(v):.0f}" fill="#2f5d7c"/>' + _t(x, y + 2, f"${v:.3g}bn", 41, "#fff", 700, "middle") + _t(x, y + 37, tgt, 26, "#fff", 500, "middle")
    return _svg("Circles sized by deal value. Insmed at 41 billion dollars is far larger than six others between 10 and 12.4 billion", PALE, b)


ART["bubbles"] = _deal_art


def art(story) -> str:
    return ART[story["art"]]()
