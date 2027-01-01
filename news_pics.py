"""Story pictures: flat editorial illustrations drawn here, one per subject. 1200 x 675, four colours.
A story gets its picture from art["pic"], else from its chart kind (a month chart gets the calendar), else from its first topic.
Pictures: pen, bottle, deal, stamp, calendar, cliff, flask, gavel."""
INK, RED, GREY, PALE, BG = "#15181d", "#d0112b", "#9aa3af", "#dfe3e8", "#eef0f3"
BY_TOPIC = {"markets": "pen", "pricing": "bottle", "deals": "deal", "launches": "stamp", "legal": "cliff"}


def _r(x, y, w, h, f, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" {extra}/>'


def _pill(x, y, a=0, s=1.0, c=RED):
    return (f'<g transform="translate({x} {y}) rotate({a}) scale({s})"><rect x="-70" y="-26" width="140" height="52" rx="26" fill="#fff" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M0 -26H-44a26 26 0 0 0 0 52H0z" fill="{c}" stroke="{INK}" stroke-width="6"/></g>')


FLOOR = _r(0, 520, 1200, 155, INK)


def pen():
    def one(x, y, a, cap, body="#fff"):
        return (f'<g transform="translate({x} {y}) rotate({a})">{_r(-330, -52, 520, 104, body, 18, f"stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}8{chr(34)}")}'
                f'{_r(190, -52, 170, 104, cap, 18, f"stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}8{chr(34)}")}{_r(-120, -24, 150, 48, PALE, 8)}{_r(-96, -8, 60, 16, INK)}'
                f'{_r(-372, -34, 46, 68, GREY, 8, f"stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}8{chr(34)}")}{_r(360, -6, 70, 12, INK)}</g>')
    return _r(620, 0, 580, 675, PALE) + one(520, 250, -24, GREY, "#fff") + one(640, 420, -24, RED, "#fff") + _r(0, 600, 1200, 75, INK)


def bottle():
    s = f'stroke="{INK}" stroke-width="8"'
    tag = (f'<g transform="translate(820 300) rotate(14)"><path d="M-150 -90H110L190 0 110 90H-150z" fill="{RED}" {s} stroke-linejoin="round"/><circle cx="118" cy="0" r="17" fill="{BG}" {s}/>'
           f'<path d="M-60 -38H30M-60 0H0M-60 38H30" stroke="#fff" stroke-width="16" stroke-linecap="round"/><path d="M-118 52 -78 -52" stroke="#fff" stroke-width="12" stroke-linecap="round"/></g>')
    return (_r(0, 0, 1200, 675, BG) + FLOOR + _r(250, 200, 250, 320, "#fff", 14, s) + _r(228, 120, 294, 86, INK, 12) + _r(250, 290, 250, 150, PALE) + _r(280, 322, 150, 16, INK) + _r(280, 358, 190, 12, GREY) + _r(280, 388, 120, 12, GREY)
            + tag + _pill(660, 494, -8) + _pill(840, 500, 12, 1, GREY))


def deal():
    def tower(x, w, h, f, win):
        b = _r(x, 520 - h, w, h, f)
        for r in range(int(h // 62)):
            for c in range(int(w // 58)):
                b += _r(x + 22 + c * 58, 520 - h + 26 + r * 62, 30, 32, win)
        return b
    s = f'stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return (_r(0, 0, 1200, 675, BG) + f'<circle cx="930" cy="170" r="92" fill="{PALE}"/>' + tower(170, 260, 400, INK, "#fff") + tower(700, 200, 270, RED, "#fff") + tower(930, 130, 170, GREY, "#fff")
            + f'<path d="M455 300H665M615 252l52 48-52 48" {s}/>' + FLOOR)


def stamp():
    s = f'stroke="{INK}" stroke-width="8"'
    sheet = "".join(_r(250, y, w, 14, GREY if i else INK) for i, (y, w) in enumerate(((150, 300), (200, 420), (236, 380), (272, 420), (308, 260), (370, 420), (406, 340))))
    return (_r(0, 0, 1200, 675, BG) + _r(0, 560, 1200, 115, INK) + f'<g transform="rotate(-4 460 340)">{_r(190, 80, 540, 520, "#fff", 0, s)}{sheet}</g>'
            + f'<g transform="translate(830 330) rotate(-12)"><circle r="170" fill="none" stroke="{RED}" stroke-width="22"/><circle r="128" fill="none" stroke="{RED}" stroke-width="8"/>'
              f'<path d="M-70 4-18 58 78-52" fill="none" stroke="{RED}" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/></g>')


def calendar():
    s = f'stroke="{INK}" stroke-width="8"'
    cells = ""
    for r in range(4):
        for c in range(6):
            hot = (r, c) in ((2, 1), (3, 2), (3, 3), (3, 4))
            cells += _r(340 + c * 90, 270 + r * 68, 66, 48, RED if hot else PALE)
    rings = "".join(_r(x, 86, 22, 74, INK, 11) for x in (400, 520, 668, 788))
    return (_r(0, 0, 1200, 675, BG) + _r(0, 590, 1200, 85, INK) + _r(330, 150, 590, 440, GREY, 0) + _r(300, 120, 600, 440, "#fff", 0, s) + _r(300, 120, 600, 110, RED, 0, s) + rings + cells)


def cliff():
    return (_r(0, 0, 1200, 675, BG) + f'<circle cx="980" cy="150" r="80" fill="{PALE}"/>' + f'<path d="M0 260H640V675H0z" fill="{INK}"/><path d="M640 560H1200V675H640z" fill="{GREY}"/>'
            + f'<path d="M640 260V560" stroke="{RED}" stroke-width="10" stroke-dasharray="4 22" stroke-linecap="round"/>'
            + "".join(_r(90 + i * 130, 260 - h, 84, h, "#fff" if i < 4 else RED) for i, h in enumerate((70, 100, 130, 160))) + _pill(560, 232, 0, 1.15) + _pill(760, 420, 58, 1.15, GREY) + _pill(930, 530, 6, 1.15, GREY))


def flask():
    s = f'stroke="{INK}" stroke-width="8" stroke-linejoin="round"'
    return (_r(0, 0, 1200, 675, BG) + FLOOR + f'<path d="M500 130V280L350 520H770L620 280V130z" fill="#fff" {s}/><path d="M432 390 350 520H770L688 390z" fill="{RED}" {s}/>{_r(476, 104, 168, 34, INK, 8)}'
            + f'<circle cx="540" cy="450" r="16" fill="#fff"/><circle cx="610" cy="480" r="10" fill="#fff"/>' + "".join(_r(x, 250, 56, 270, "#fff", 28, s) + _r(x + 4, 390 + i * 40, 48, 126 - i * 40, c, 24) for i, (x, c) in enumerate(((860, GREY), (950, INK)))))


def gavel():
    s = f'stroke="{INK}" stroke-width="8"'
    return (_r(0, 0, 1200, 675, BG) + FLOOR + _r(240, 450, 380, 70, GREY, 8, s) + _r(200, 500, 460, 40, "#fff", 8, s)
            + f'<g transform="translate(560 300) rotate(-32)">{_r(-40, -24, 520, 48, "#fff", 24, s)}{_r(-220, -100, 260, 200, RED, 16, s)}{_r(-250, -112, 50, 224, INK, 10)}{_r(20, -112, 50, 224, INK, 10)}</g>')


PICS = {"pen": pen, "bottle": bottle, "deal": deal, "stamp": stamp, "calendar": calendar, "cliff": cliff, "flask": flask, "gavel": gavel}


def key(story) -> str:
    a = story["art"]
    return a.get("pic") or ("calendar" if a["kind"] == "month" else BY_TOPIC.get(story["topics"][0], "flask"))


def _txt(x, y, t, size, w=800, fill="#fff"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" style="font-family:var(--sans,Arial,sans-serif);letter-spacing:-.03em">{t}</text>'


def _wrap(t: str, n: int) -> list:
    out, line = [], ""
    for w in t.split():
        if line and len(line) + 1 + len(w) > n:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line]


def pic(story) -> str:
    """The illustration, with the story's key figure beside it when art has big= and cap=."""
    a, scene = story["art"], PICS[key(story)]()
    head = f'<svg class="nart" viewBox="0 0 1200 675" role="img" aria-label="{a.get("big", "")} {a.get("cap", "Illustration")}" xmlns="http://www.w3.org/2000/svg">'
    if not a.get("big"):
        return head + _r(0, 0, 1200, 675, BG) + scene + "</svg>"
    big, lines = a["big"], _wrap(a["cap"], 18)[:4]
    size = min(210, int(410 / (.6 * len(big))))
    cap = "".join(_txt(52, 410 + i * 52, ln, 42, 600) for i, ln in enumerate(lines))
    return (head + _r(0, 0, 1200, 675, BG) + f'<svg x="500" y="0" width="700" height="675" viewBox="250 0 700 675">{_r(0, 0, 1200, 675, BG)}{scene}</svg>'
            + _r(0, 0, 500, 675, INK) + _r(52, 110, 90, 12, RED) + _txt(46, 330, big, size, 900) + cap + "</svg>")
