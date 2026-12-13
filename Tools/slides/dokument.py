"""Спільні малюнки для колод про текстові документи (5–6 клас): умовні фото, хом'як, сторінки з обтіканням."""
import math

from deck import ORANGE

# ---------- умовні «фото» ----------

LANDSCAPE = ('<rect width="160" height="120" fill="#BFD8F5"/><circle cx="118" cy="34" r="16" fill="#F0A55E"/>'
             '<path d="M0 92 Q40 58 80 86 T160 78 V120 H0 Z" fill="#7FB07A"/>'
             '<path d="M0 104 Q50 84 100 100 T160 98 V120 H0 Z" fill="#5E9460"/>')

FOREST = ('<rect width="160" height="120" fill="#CFE3F7"/><rect y="96" width="160" height="24" fill="#7FB07A"/>'
          + "".join(f'<rect x="{x + 7}" y="78" width="6" height="22" fill="#7A4B2A"/>'
                    f'<polygon points="{x},84 {x + 10},{40 + (x * 7) % 18} {x + 20},84" fill="#3F7A4A"/>'
                    for x in (6, 30, 54, 78, 102, 126)))

# хом'як: еліпси (cx, cy, rx, ry, колір) у порядку малювання — потрібні і для SVG, і для «пікселів»
HAMSTER_PARTS = [
    ("rect", 0, 0, 160, 120, "#F6E0C6"),
    ("rect", 0, 100, 160, 20, "#E9C98F"),
    ("ell", 52, 44, 11, 11, "#C97F3C"), ("ell", 108, 44, 11, 11, "#C97F3C"),
    ("ell", 52, 44, 6, 6, "#F2B6A8"), ("ell", 108, 44, 6, 6, "#F2B6A8"),
    ("ell", 80, 82, 48, 30, "#D9944F"),
    ("ell", 80, 90, 28, 18, "#F5DDBF"),
    ("ell", 80, 60, 34, 27, "#D9944F"),
    ("ell", 60, 70, 10, 8, "#F5DDBF"), ("ell", 100, 70, 10, 8, "#F5DDBF"),
    ("ell", 68, 56, 4.5, 4.5, "#2F3033"), ("ell", 92, 56, 4.5, 4.5, "#2F3033"),
    ("ell", 69.5, 54.5, 1.5, 1.5, "#FFFFFF"), ("ell", 93.5, 54.5, 1.5, 1.5, "#FFFFFF"),
    ("ell", 80, 66, 3.5, 2.5, "#E58C8C"),
    ("ell", 64, 104, 7, 4, "#F2B6A8"), ("ell", 96, 104, 7, 4, "#F2B6A8"),
]


def _hamster_svg():
    out = []
    for p in HAMSTER_PARTS:
        if p[0] == "rect":
            _, x, y, w, h, col = p
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>')
        else:
            _, cx, cy, rx, ry, col = p
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{col}"/>')
    return "".join(out)


# ще кілька умовних «фото» для практикуму «Мої документи» (6 клас, І-10а)
PLATE = ('<rect width="160" height="120" fill="#E9D3B4"/><rect y="0" width="160" height="14" fill="#D8BC95"/>'
         '<ellipse cx="80" cy="66" rx="62" ry="44" fill="#FFFFFF"/><ellipse cx="80" cy="66" rx="50" ry="34" fill="#F1F3F6"/>'
         + "".join(f'<ellipse cx="{x}" cy="{y}" rx="17" ry="12" fill="#D9933F"/>'
                   f'<ellipse cx="{x}" cy="{y - 2}" rx="13" ry="8" fill="#EDB767"/>'
                   for x, y in ((62, 62), (98, 62), (80, 80)))
         + '<ellipse cx="80" cy="46" rx="11" ry="7" fill="#FFFDF5"/><circle cx="34" cy="100" r="5" fill="#C9344A"/>'
         '<circle cx="42" cy="104" r="4" fill="#C9344A"/>')

BALL = ('<rect width="160" height="120" fill="#BFD8F5"/><rect y="70" width="160" height="50" fill="#5E9460"/>'
        '<path d="M0 82 H160 M0 96 H160 M0 110 H160" stroke="#6FA672" stroke-width="5"/>'
        '<path d="M98 30 H150 V72 M98 30 V72" fill="none" stroke="#FFFFFF" stroke-width="3"/>'
        '<path d="M98 30 L106 38 H150 M106 38 V66" fill="none" stroke="#E3E8EE" stroke-width="1.5"/>'
        '<circle cx="56" cy="84" r="20" fill="#FFFFFF" stroke="#2F3033" stroke-width="2"/>'
        '<polygon points="56,76 64,82 61,91 51,91 48,82" fill="#2F3033"/>'
        '<path d="M56 64 V76 M64 82 L75 78 M61 91 L68 100 M51 91 L44 100 M48 82 L37 78" stroke="#2F3033" stroke-width="2"/>')

CASTLE = ('<rect width="160" height="120" fill="#CFE3F7"/><circle cx="132" cy="24" r="11" fill="#F0A55E"/>'
          '<path d="M0 96 Q40 74 80 88 T160 84 V120 H0 Z" fill="#7FB07A"/>'
          '<rect x="38" y="56" width="84" height="40" fill="#C9B79C"/>'
          + "".join(f'<rect x="{x}" y="50" width="8" height="8" fill="#C9B79C"/>' for x in range(38, 122, 14))
          + "".join(f'<rect x="{x}" y="{y}" width="20" height="{96 - y}" fill="#B8A587"/>'
                    f'<polygon points="{x - 3},{y} {x + 10},{y - 22} {x + 23},{y}" fill="#B6543C"/>'
                    f'<rect x="{x + 7}" y="{y + 10}" width="6" height="10" fill="#4A4E55"/>'
                    for x, y in ((26, 40), (70, 30), (114, 44)))
          + '<path d="M72 96 V80 Q80 70 88 80 V96 Z" fill="#4A4E55"/>')

BALLOONS = ('<rect width="160" height="120" fill="#F7EEDF"/>'
            + "".join(f'<path d="M{x} {y + 18} Q{x - 6} {y + 50} {x + 4} 118" fill="none" stroke="#7C8591" stroke-width="1.5"/>'
                      f'<ellipse cx="{x}" cy="{y}" rx="16" ry="20" fill="{c}"/>'
                      f'<ellipse cx="{x - 6}" cy="{y - 8}" rx="4" ry="6" fill="#FFFFFF" opacity="0.5"/>'
                      for x, y, c in ((52, 40, "#E0574F"), (82, 30, "#2F6FB7"), (112, 44, "#F0A55E"), (68, 58, "#7FB07A")))
            + "".join(f'<rect x="{x}" y="{y}" width="5" height="5" fill="{c}" transform="rotate(25 {x} {y})"/>'
                      for x, y, c in ((16, 20, "#2F6FB7"), (138, 18, "#E0574F"), (24, 86, "#F0A55E"),
                                      (140, 90, "#7FB07A"), (128, 64, "#2F6FB7"), (14, 52, "#E0574F"))))

SCHOOL = ('<rect width="160" height="120" fill="#CFE3F7"/><rect y="98" width="160" height="22" fill="#7FB07A"/>'
          '<rect x="30" y="44" width="100" height="56" fill="#E7C9A0"/><polygon points="24,46 80,22 136,46" fill="#B6543C"/>'
          + "".join(f'<rect x="{x}" y="{y}" width="12" height="12" fill="#A8CBF3" stroke="#FFFFFF" stroke-width="1.5"/>'
                    for x in (40, 60, 96, 116) for y in (54, 76))
          + '<rect x="72" y="72" width="16" height="28" fill="#7A4B2A"/><rect x="79" y="6" width="2" height="22" fill="#4A4E55"/>'
          '<rect x="81" y="6" width="16" height="6" fill="#2F6FB7"/><rect x="81" y="12" width="16" height="6" fill="#F2C94C"/>'
          '<circle cx="146" cy="84" r="12" fill="#3F7A4A"/><rect x="144" y="92" width="4" height="8" fill="#7A4B2A"/>')

GAME = ('<rect width="160" height="120" fill="#C79A6B"/><rect y="0" width="160" height="10" fill="#B4885A"/>'
        '<rect x="14" y="14" width="96" height="96" rx="4" fill="#FBF6EA" stroke="#2F3033" stroke-width="1.5"/>'
        + "".join(f'<rect x="{18 + 11 * (i % 8)}" y="{18 if i < 8 else 95}" width="11" height="11" '
                  f'fill="{("#E0574F", "#2F6FB7", "#F2C94C", "#7FB07A")[i % 4]}" stroke="#FBF6EA" stroke-width="1"/>'
                  for i in range(16))
        + "".join(f'<rect x="{18 if j < 6 else 95}" y="{29 + 11 * (j % 6)}" width="11" height="11" '
                  f'fill="{("#7FB07A", "#E0574F", "#2F6FB7", "#F2C94C")[j % 4]}" stroke="#FBF6EA" stroke-width="1"/>'
                  for j in range(12))
        + '<circle cx="62" cy="62" r="15" fill="#F2C94C" stroke="#B85F1E" stroke-width="2"/>'
        '<path d="M55 62 L60 67 L70 56" fill="none" stroke="#B85F1E" stroke-width="3"/>'
        '<path d="M24 33 a4 4 0 1 1 0.1 0 Z M21 46 L27 46 L25 36 L23 36 Z" fill="#2F6FB7"/>'
        '<path d="M101 89 a4 4 0 1 1 0.1 0 Z M98 102 L104 102 L102 92 L100 92 Z" fill="#E0574F"/>'
        '<g transform="rotate(-12 132 44)"><rect x="118" y="30" width="28" height="28" rx="5" fill="#FFFFFF" '
        'stroke="#2F3033" stroke-width="1.5"/>'
        + "".join(f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="#2F3033"/>' for cx, cy in ((125, 37), (132, 44), (139, 51)))
        + '</g><g transform="rotate(14 136 86)"><rect x="122" y="72" width="28" height="28" rx="5" fill="#FFFFFF" '
        'stroke="#2F3033" stroke-width="1.5"/>'
        + "".join(f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="#2F3033"/>'
                  for cx, cy in ((129, 79), (143, 79), (129, 93), (143, 93)))
        + '</g>')

FEEDER = ('<rect width="160" height="120" fill="#D8E6F3"/><rect y="98" width="160" height="22" fill="#FFFFFF"/>'
          '<path d="M0 24 Q60 18 160 30" stroke="#6B4A33" stroke-width="7" fill="none"/>'
          '<path d="M118 28 Q130 14 146 10" stroke="#6B4A33" stroke-width="4" fill="none"/>'
          '<path d="M0 20 Q60 13 160 25" stroke="#FFFFFF" stroke-width="3" fill="none"/>'
          '<path d="M80 22 V40" stroke="#4A4E55" stroke-width="1.5"/>'
          '<polygon points="56,52 80,38 104,52" fill="#2F6FB7"/>'
          '<rect x="58" y="52" width="44" height="52" fill="#F7F9FB" stroke="#2F3033" stroke-width="1.5"/>'
          '<rect x="58" y="58" width="44" height="8" fill="#F2C94C"/>'
          '<rect x="66" y="70" width="28" height="22" rx="3" fill="#6B4A33"/>'
          + "".join(f'<ellipse cx="{x}" cy="90" rx="2.2" ry="1.4" fill="#2F3033"/>' for x in (71, 76, 81, 86, 89))
          + '<rect x="48" y="94" width="64" height="3" fill="#A0703E"/>'
          '<ellipse cx="44" cy="86" rx="11" ry="9" fill="#F2C94C"/><ellipse cx="38" cy="78" rx="7" ry="7" fill="#2F3033"/>'
          '<ellipse cx="38.5" cy="79" rx="4.2" ry="3.6" fill="#FFFFFF"/><circle cx="36.5" cy="77.5" r="1.3" fill="#2F3033"/>'
          '<path d="M46 84 Q58 82 60 92 L50 92 Z" fill="#6E9CC9"/><path d="M33 80 L28 82 L33 82 Z" fill="#2F3033"/>'
          '<path d="M41 84 Q43 90 44 95" stroke="#2F3033" stroke-width="2.4" fill="none"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="1.8" fill="#FFFFFF"/>'
                    for x, y in ((14, 44), (30, 60), (122, 46), (140, 66), (112, 78), (20, 92), (148, 40), (128, 90))))

ART = {"landscape": LANDSCAPE, "hamster": _hamster_svg(), "forest": FOREST, "plate": PLATE, "ball": BALL,
       "castle": CASTLE, "balloons": BALLOONS, "school": SCHOOL,
       "game": GAME, "feeder": FEEDER}


def pic(s, x, y, w, h, art="landscape", squash=False, handles=False, corner_hl=False, side_hl=False, border=True):
    """Умовне фото. squash=True — розтягнуте без збереження пропорцій (як боковим маркером)."""
    par = "none" if squash else "xMidYMid slice"
    bd = "border:2px solid #3E3F42;" if border else ""
    s.raw(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;{bd}box-sizing:border-box;'
          f'overflow:hidden;border-radius:4px"><svg width="100%" height="100%" viewBox="0 0 160 120" '
          f'preserveAspectRatio="{par}">{ART[art]}</svg></div>')
    if handles:
        pts = [(0, 0), (.5, 0), (1, 0), (0, .5), (1, .5), (0, 1), (.5, 1), (1, 1)]
        for px, py in pts:
            corner = px in (0, 1) and py in (0, 1)
            hl = (corner and corner_hl) or (not corner and side_hl)
            col = ORANGE if hl else "#FFFFFF"
            sz = 26 if hl else 18
            s.raw(f'<div style="position:absolute;left:{x + px * w - sz / 2}px;top:{y + py * h - sz / 2}px;'
                  f'width:{sz}px;height:{sz}px;background:{col};border:3px solid #2F6FB7;box-sizing:border-box"></div>')


def _hamster_at(fx, fy):
    col = None
    for p in HAMSTER_PARTS:
        if p[0] == "rect":
            _, x, y, w, h, c = p
            if x <= fx <= x + w and y <= fy <= y + h:
                col = c
        else:
            _, cx, cy, rx, ry, c = p
            if ((fx - cx) / rx) ** 2 + ((fy - cy) / ry) ** 2 <= 1:
                col = c
    return col


def _landscape_at(fx, fy):
    hill1 = 92 - 22 * math.sin(math.pi * fx / 80) if fx < 80 else 86 - 8 * math.sin(math.pi * (fx - 80) / 80)
    hill2 = 104 - 12 * math.sin(math.pi * fx / 100)
    if (fx - 118) ** 2 + (fy - 34) ** 2 < 16 ** 2:
        return "#F0A55E"
    if fy > hill2:
        return "#5E9460"
    if fy > hill1:
        return "#7FB07A"
    return "#BFD8F5"


def pix(s, x, y, w, h, art="landscape", cols=16, rows=12):
    """Те саме «фото», розтягнуте з маленького: видно квадратики."""
    at = _hamster_at if art == "hamster" else _landscape_at
    cells = []
    for r in range(rows):
        for cc in range(cols):
            fx, fy = (cc + .5) / cols * 160, (r + .5) / rows * 120
            cells.append(f'<div style="background:{at(fx, fy)}"></div>')
    s.raw(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:grid;'
          f'grid-template-columns:repeat({cols},1fr);grid-template-rows:repeat({rows},1fr);border:2px solid #3E3F42;'
          f'box-sizing:border-box;overflow:hidden">' + "".join(cells) + "</div>")


# ---------- сторінки ----------

def line(s, lx, ly, ww, col="#AEB6C1", h=10):
    s.raw(f'<div style="position:absolute;left:{lx}px;top:{ly}px;width:{ww}px;height:{h}px;border-radius:{h // 2}px;'
          f'background:{col}"></div>')


def sheet(s, x, y, w, h):
    s.raw(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FBFCFD;'
          f'border:2px solid #3E3F42;border-radius:8px;box-sizing:border-box;box-shadow:0 10px 30px rgba(30,40,60,0.18)"></div>')


def wrap_page(s, x, y, w, h, mode, title=True, art="landscape", caption=False):
    """Мініатюра сторінки з фото та одним із видів розташування: inline, around, topbottom, behind."""
    sheet(s, x, y, w, h)
    m = 26
    lw = w - 2 * m
    cy = y + m
    if title:
        line(s, x + m + lw * .25, cy, lw * .5, "#4A4E55", 18)
        cy += 36
    step = 22
    if mode == "inline":
        for i in range(3):
            line(s, x + m, cy, lw * (0.95 if i < 2 else .6)); cy += step
        line(s, x + m, cy + 30, lw * .3)
        pic(s, x + m + lw * .32, cy, 60, 44, art)
        line(s, x + m + lw * .32 + 70, cy + 30, lw - lw * .32 - 70)
        cy += 56
        while cy < y + h - m - 10:
            line(s, x + m, cy, lw * .95); cy += step
    elif mode == "around":
        pw, ph = int(lw * .42), 110
        pic(s, x + m, cy, pw, ph, art)
        yy = cy
        if caption:
            line(s, x + m + pw * .15, cy + ph + 8, pw * .7, "#7C8591", 7)
        while yy < cy + ph + (16 if caption else 0):
            line(s, x + m + pw + 16, yy, lw - pw - 16); yy += step
        while yy < y + h - m - 10:
            line(s, x + m, yy, lw); yy += step
    elif mode == "topbottom":
        for i in range(2):
            line(s, x + m, cy, lw); cy += step
        ph = 100
        pic(s, x + m + lw * .15, cy + 4, lw * .7, ph, art)
        cy += ph + 16
        while cy < y + h - m - 10:
            line(s, x + m, cy, lw); cy += step
    elif mode == "behind":
        pic(s, x + m + 10, cy + 10, lw - 20, h - (cy - y) - m - 20, art, border=False)
        s.raw(f'<div style="position:absolute;left:{x + m + 10}px;top:{cy + 10}px;width:{lw - 20}px;'
              f'height:{h - (cy - y) - m - 20}px;background:rgba(251,252,253,0.55)"></div>')
        while cy < y + h - m - 10:
            line(s, x + m, cy, lw, "#5C626B"); cy += step
    elif mode == "text":
        while cy < y + h - m - 10:
            line(s, x + m, cy, lw); cy += step
