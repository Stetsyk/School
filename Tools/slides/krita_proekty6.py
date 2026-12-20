"""Проєкти уроків Krita, 6 клас (переробка грудня 2026): одна сцена на урок, яку учні будують етапами.

    І-12 «Зимовий вечір»        — растр: градієнт, виділення з режимами «Додати / Відняти», заповнення, копія вікна.
    І-13 «Будинок із деревом»   — вектор: фігури, властивості (Штрих / Заповнення), група, градієнт, копії, «осінь».
    І-14 «Ферма: літо і зима»   — шари: кожне на своєму шарі, порядок, група шарів «Зима» вмикається одним оком.
    І-15 «Зимова листівка»      — текст: напис на векторному шарі, підкладка, читабельність.

Стиль — як у минулорічних прикладах учителя (будинок із деревом, зимовий будинок, ферма): пласкі кольори, темний
контур. Растрові частини малює cairo (згладжено), векторні — SVG (у Krita лишаються фігурами).
Усі геометрії винесені в константи, щоб скріни з виділеннями (kritashot select_shape) точно збігалися з малюнком."""
import math
import os
import random

import cairocffi as cairo
from PIL import Image

from grafika6 import ASSETS

W, H = 1200, 800


def _rgb(hexs, a=1.0):
    h = hexs.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def _surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def _save(surf, name):
    p = os.path.join(ASSETS, name)
    surf.write_to_png(p)
    return p


def _ell(cr, x, y, w, h):
    cr.save()
    cr.translate(x + w / 2, y + h / 2)
    cr.scale(w / 2, h / 2)
    cr.arc(0, 0, 1, 0, 2 * math.pi)
    cr.restore()


def _poly(cr, pts):
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.close_path()


def _fill(cr, col, a=1.0):
    cr.set_source_rgba(*_rgb(col, a))
    cr.fill()


# ============================================================================================================
# І-12 «Зимовий вечір» (растр, один шар, полотно 1200 × 800)
# ============================================================================================================
SKY_TOP, SKY_BOTTOM = "#1F2A5C", "#C7A6DA"
SNOW = "#F3F6FB"
HILLS = [(-260, 540, 980, 520), (430, 590, 1060, 460)]           # два еліпси — Дія «Додати»
WALL = (640, 430, 300, 210)
ROOF = [(605, 436), (790, 300), (975, 436)]
CHIMNEY = (880, 318, 40, 80)
DOOR = (760, 540, 64, 100)
WIN1 = (668, 470, 72, 58)
WIN2 = (842, 470, 72, 58)                                          # копія WIN1, зсунута на 174 вправо
MOON_A = (170, 90, 150, 150)                                       # коло
MOON_B = (222, 62, 150, 150)                                       # друге коло — Дія «Відняти»
SNOWMAN = [(360, 520, 92, 92), (343, 588, 126, 126)]               # голова, тулуб — Дія «Додати»
SNOWMAN_ALL = [(360, 452, 92, 92), (346, 528, 120, 120), (328, 622, 156, 156)]
TREE = [(150, 655), (215, 470), (280, 655)]
TREE2 = [(165, 560), (215, 410), (265, 560)]
COL = {"wall": "#E9C98F", "roof": "#B5452F", "chimney": "#7A4A3A", "door": "#6B4428", "win": "#FFD86B",
       "moon": "#F7E3A1", "tree": "#2F6B4F", "trunk": "#6B4428"}


def winter_png(stage=6, name=None):
    """1 небо · 2 + пагорби · 3 + будинок · 4 + вікна · 5 + місяць і сніговик · 6 + ялинка, сніжинки, обличчя."""
    surf, cr = _surface()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *_rgb(SKY_TOP)[:3])
    g.add_color_stop_rgb(1, *_rgb(SKY_BOTTOM)[:3])
    cr.rectangle(0, 0, W, H)
    cr.set_source(g)
    cr.fill()
    if stage >= 5:
        _ell(cr, *MOON_A)
        cr.set_source_rgba(*_rgb(COL["moon"]))
        cr.save()
        cr.clip()
        cr.paint()
        cr.set_operator(cairo.OPERATOR_SOURCE)
        g2 = cairo.LinearGradient(0, 0, 0, H)
        g2.add_color_stop_rgb(0, *_rgb(SKY_TOP)[:3])
        g2.add_color_stop_rgb(1, *_rgb(SKY_BOTTOM)[:3])
        _ell(cr, *MOON_B)
        cr.set_source(g2)
        cr.fill()
        cr.restore()
    if stage >= 2:
        for e in HILLS:
            _ell(cr, *e)
            _fill(cr, SNOW)
    if stage >= 3:
        cr.rectangle(*CHIMNEY)
        _fill(cr, COL["chimney"])
        cr.rectangle(*WALL)
        _fill(cr, COL["wall"])
        _poly(cr, ROOF)
        _fill(cr, COL["roof"])
        cr.rectangle(*DOOR)
        _fill(cr, COL["door"])
        _ell(cr, DOOR[0] + 48, DOOR[1] + 50, 9, 9)
        _fill(cr, COL["win"])
    if stage >= 4:
        for wx, wy, ww, wh in (WIN1, WIN2):
            cr.rectangle(wx, wy, ww, wh)
            _fill(cr, COL["win"])
            cr.set_source_rgba(*_rgb(COL["roof"]))
            cr.set_line_width(5)
            cr.move_to(wx + ww / 2, wy)
            cr.line_to(wx + ww / 2, wy + wh)
            cr.move_to(wx, wy + wh / 2)
            cr.line_to(wx + ww, wy + wh / 2)
            cr.stroke()
    if stage >= 5:
        for e in SNOWMAN_ALL:
            _ell(cr, *e)
            _fill(cr, "#FFFFFF")
    if stage >= 6:
        _poly(cr, TREE)
        _fill(cr, COL["tree"])
        _poly(cr, TREE2)
        _fill(cr, COL["tree"])
        cr.rectangle(203, 655, 24, 40)
        _fill(cr, COL["trunk"])
        # сніг на даху — пензель
        cr.set_source_rgba(1, 1, 1, 1)
        cr.set_line_width(12)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(612, 432)
        cr.line_to(790, 306)
        cr.line_to(968, 432)
        cr.stroke()
        # обличчя сніговика — пензель
        for ex in (393, 419):
            _ell(cr, ex - 6, 485, 12, 12)
            _fill(cr, "#2F3033")
        _poly(cr, [(404, 500), (446, 508), (404, 514)])
        _fill(cr, "#F0943A")
        for by in (570, 600):
            _ell(cr, 400, by, 12, 12)
            _fill(cr, "#2F3033")
        # сніжинки й зорі — пензель
        random.seed(12)
        for _ in range(70):
            x, y = random.uniform(0, W), random.uniform(0, 520)
            if MOON_A[0] - 10 < x < MOON_A[0] + 220 and y < 260:
                continue
            r = random.choice((2.5, 3.5, 4.5, 6))
            _ell(cr, x - r, y - r, 2 * r, 2 * r)
            cr.set_source_rgba(1, 1, 1, 0.9)
            cr.fill()
    return _save(surf, name or f"zymovyi_vechir_{stage}.png")


def winter_sky_only():
    return winter_png(1)


# ============================================================================================================
# І-13 «Будинок із деревом» (вектор, SVG на векторному шарі)
# ============================================================================================================
OUT = "#5C3A21"


def _rect(id_, x, y, w, h, fill, stroke=OUT, sw=4, rx=0):
    st = f'stroke="{stroke}" stroke-width="{sw}"' if stroke else 'stroke="none"'
    return f'<rect id="{id_}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {st}/>'


def _ellipse(id_, cx, cy, rx, ry, fill, stroke=OUT, sw=4):
    st = f'stroke="{stroke}" stroke-width="{sw}"' if stroke else 'stroke="none"'
    return f'<ellipse id="{id_}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" {st}/>'


def _polygon(id_, pts, fill, stroke=OUT, sw=4):
    st = f'stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else 'stroke="none"'
    return f'<polygon id="{id_}" points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{fill}" {st}/>'


def tree_svg(dx=0, dy=0, k=1.0, crown="#4FA04A", crown_line="#2F6B35", tid="дерево"):
    """Дерево з чотирьох фігур (стовбур + три кола), можна зсунути й масштабувати (копії в «лісі»)."""
    def P(x, y):
        return dx + x * k, dy + y * k
    tx, ty = P(110, 370)
    parts = [_rect(f"{tid}-стовбур", tx, ty, 36 * k, 100 * k, "#6B4428", OUT, 4)]
    for i, (cx, cy, r) in enumerate([(130, 320, 62), (102, 345, 50), (160, 300, 45)]):
        x, y = P(cx, cy)
        parts.append(_ellipse(f"{tid}-крона{i + 1}", x, y, r * k, r * k, crown, crown_line, 4))
    return parts


def house_svg(stage=6, autumn=False, forest=False, sun_gradient=True):
    """1 небо+земля · 2 + будинок · 3 + дерево · 4 + сонце, хмари · 5/6 — повністю. autumn — помаранчеві крони."""
    p = []
    sky = "#AFD8E8" if not autumn else "#C9DDE6"
    grass = "#7CC665" if not autumn else "#B9B86A"
    p.append(_rect("небо", 0, 0, W, 530, sky, None))
    p.append(_rect("земля", 0, 520, W, 280, grass, None))
    defs = ('<defs><radialGradient id="sonce-grad" cx="50%" cy="50%" r="50%">'
            '<stop offset="0" stop-color="#FFF2A8"/><stop offset="1" stop-color="#F7B733"/></radialGradient></defs>')
    if stage >= 4:
        p.append(_ellipse("сонце", 960, 130, 70, 70, "url(#sonce-grad)" if sun_gradient else "#FFD23F", "#E8A21C", 4))
        for i, (cx, cy) in enumerate([(300, 140), (700, 200)]):
            p.append(_ellipse(f"хмара{i + 1}а", cx, cy, 80, 34, "#F4F8FB", None))
            p.append(_ellipse(f"хмара{i + 1}б", cx + 50, cy - 18, 60, 34, "#F4F8FB", None))
    if stage >= 2:
        p.append(_rect("димар", 690, 250, 40, 80, "#8E4E42"))
        p.append(_rect("стіни", 460, 400, 300, 230, "#F3DC9B"))
        p.append(_polygon("дах", [(430, 404), (610, 270), (790, 404)], "#CC4A3A", "#7A2A22"))
        p.append(_rect("двері", 580, 510, 64, 120, "#8B5A2B"))
        p.append(_rect("вікно1", 492, 450, 70, 56, "#A6D6F0"))
        p.append(_rect("вікно2", 670, 450, 70, 56, "#A6D6F0"))
    if stage >= 3:
        crown = "#E8892E" if autumn else "#4FA04A"
        line = "#A85A1A" if autumn else "#2F6B35"
        trees = [(35, -105, 1.5)]
        if forest:
            trees += [(770, 120, 1.0), (922, 184, 0.8), (-37, 241, 0.7)]
        for k_, (dx, dy, k) in enumerate(trees):
            body = "".join(tree_svg(dx, dy, k, crown, line, "дерево" if k_ == 0 else f"дерево{k_ + 1}"))
            p.append(f'<g id="{"дерево" if k_ == 0 else f"дерево{k_ + 1}"}">{body}</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + defs + "".join(p) + "</svg>")


def svg_png(svg, name, scale=1.0):
    """SVG → PNG для мініатюр на слайдах (cairosvg, якщо є; інакше rsvg-convert)."""
    out = os.path.join(ASSETS, name)
    src = out[:-4] + ".svg"
    open(src, "w", encoding="utf-8").write(svg)
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode(), write_to=out, output_width=int(W * scale))
    except ImportError:
        os.system(f'rsvg-convert -w {int(W * scale)} "{src}" -o "{out}"')
    return out


# ============================================================================================================
# І-14 «Ферма: літо і зима» (шари; кожен шар — прозорий PNG розміром із документ)
# ============================================================================================================
FARM_ORDER = ["сніжинки", "сніговик", "сніг на даху",                 # група «Зима зверху»
              "кіт", "курка", "паркан", "криниця", "будинок",
              "сніг", "зимове небо",                                     # група «Зима знизу»
              "грядки", "сонце", "хмари", "трава", "небо"]
WINTER_TOP = ["сніжинки", "сніговик", "сніг на даху"]
WINTER_LOW = ["сніг", "зимове небо"]
WINTER = WINTER_TOP + WINTER_LOW
SUMMER = [n for n in FARM_ORDER if n not in WINTER]
LINE = "#5C3A21"
PICKET = [(30 + i * 62, 640, 36, 130) for i in range(19)]
RAILS = [(0, 676, W, 12), (0, 740, W, 12)]


def _outline(cr, col=LINE, w=4):
    cr.set_source_rgba(*_rgb(col))
    cr.set_line_width(w)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke()


def _shape(cr, path, fill, line=LINE, w=4):
    path()
    cr.set_source_rgba(*_rgb(fill))
    cr.fill_preserve()
    _outline(cr, line, w)


def farm_layer(name):
    surf, cr = _surface()
    if name == "небо":
        cr.rectangle(0, 0, W, H)
        _fill(cr, "#B2D7E8")
    elif name == "трава":
        cr.rectangle(0, 560, W, 240)
        _fill(cr, "#87B866")
        cr.rectangle(0, 560, W, 6)
        _fill(cr, "#6E9E50")
    elif name == "хмари":
        for cx, cy in ((310, 135), (760, 215)):
            _ell(cr, cx - 95, cy - 32, 190, 64)
            _fill(cr, "#F7FAFC")
            _ell(cr, cx - 40, cy - 60, 120, 70)
            _fill(cr, "#F7FAFC")
    elif name == "сонце":
        cx, cy = 1040, 150
        cr.set_line_width(8)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        for a in range(0, 360, 45):
            t = math.radians(a)
            cr.move_to(cx + 80 * math.cos(t), cy + 80 * math.sin(t))
            cr.line_to(cx + 112 * math.cos(t), cy + 112 * math.sin(t))
        cr.set_source_rgba(*_rgb("#EBAA3A"))
        cr.stroke()
        _shape(cr, lambda: _ell(cr, cx - 60, cy - 60, 120, 120), "#F7C84E", "#E5A93A", 4)
    elif name == "будинок":
        _shape(cr, lambda: cr.rectangle(780, 240, 44, 90), "#8E4E42")
        _shape(cr, lambda: cr.rectangle(500, 360, 360, 290), "#F2DDAA", "#A08050")
        _shape(cr, lambda: _poly(cr, [(470, 364), (680, 190), (890, 364)]), "#BE4F3D", "#6E2A22")
        for wx in (550, 730):
            _shape(cr, lambda: cr.rectangle(wx, 420, 80, 74), "#A9D3EC", "#A08050")
            cr.move_to(wx + 40, 420)
            cr.line_to(wx + 40, 494)
            cr.move_to(wx, 457)
            cr.line_to(wx + 80, 457)
            _outline(cr, "#A08050", 4)
        _shape(cr, lambda: cr.rectangle(645, 525, 74, 125), "#865A33", "#4A3020")
        _ell(cr, 700, 585, 9, 9)
        _fill(cr, "#E8B33E")
    elif name == "грядки":
        for y0, kind in ((690, "капуста"), (745, "морква")):
            _shape(cr, lambda: _ell(cr, 900, y0 - 26, 230, 56), "#7A5030", "#5A3820")
            for i in range(4):
                x = 935 + i * 48
                if kind == "капуста":
                    _shape(cr, lambda: _ell(cr, x - 18, y0 - 44, 36, 36), "#7FBF5E", "#4E8A3A", 3)
                else:
                    for dx in (-8, 0, 8):
                        _shape(cr, lambda: _poly(cr, [(x + dx - 6, y0 - 8), (x + dx, y0 - 38), (x + dx + 6, y0 - 8)]),
                               "#5FA04A", "#3E7A30", 2)
    elif name == "криниця":
        _shape(cr, lambda: _ell(cr, 90, 690, 150, 34), "#8D8E91", "#55575B")
        _shape(cr, lambda: cr.rectangle(90, 600, 150, 106), "#B4B6BA", "#55575B")
        for yy in (630, 662):
            cr.move_to(92, yy)
            cr.line_to(238, yy)
            _outline(cr, "#7D7F83", 3)
        _shape(cr, lambda: _ell(cr, 92, 584, 146, 34), "#4C79B8", "#55575B")
        for xx in (104, 214):
            _shape(cr, lambda: cr.rectangle(xx, 470, 12, 130), "#6B4428", "#3E2817")
        _shape(cr, lambda: _poly(cr, [(70, 478), (165, 420), (260, 478)]), "#8A5A3C", "#4A3020")
        cr.move_to(165, 478)
        cr.line_to(165, 560)
        _outline(cr, "#2F3033", 3)
        _shape(cr, lambda: cr.rectangle(150, 556, 30, 28), "#A0784C", "#4A3020", 3)
    elif name == "паркан":
        for r in RAILS:
            _shape(cr, lambda: cr.rectangle(*r), "#B98A5C", "#7A5434", 3)
        for x, y, w, h in PICKET:
            if 270 < x < 470 or x > 880:
                continue        # ворота ліворуч і місце для грядок
            _shape(cr, lambda: _poly(cr, [(x, y + 14), (x + w / 2, y - 6), (x + w, y + 14), (x + w, y + h), (x, y + h)]),
                   "#D9A877", "#8A5E38", 3)
    elif name == "курка":
        cx, cy = 360, 735
        _shape(cr, lambda: _ell(cr, cx - 55, cy - 40, 110, 80), "#FFFFFF", "#3A3A3A", 3)
        _shape(cr, lambda: _ell(cr, cx - 78, cy - 78, 52, 52), "#FFFFFF", "#3A3A3A", 3)
        _shape(cr, lambda: _poly(cr, [(cx - 66, cy - 82), (cx - 58, cy - 96), (cx - 48, cy - 80)]), "#D9342B", "#9A2018", 2)
        _shape(cr, lambda: _poly(cr, [(cx - 82, cy - 54), (cx - 98, cy - 48), (cx - 82, cy - 44)]), "#F0A030", "#A06010", 2)
        _ell(cr, cx - 62, cy - 62, 8, 8)
        _fill(cr, "#2F3033")
        for lx in (cx - 15, cx + 15):
            cr.move_to(lx, cy + 38)
            cr.line_to(lx, cy + 62)
            _outline(cr, "#E39A2C", 4)
    elif name == "кіт":
        cx, cy = 690, 735
        cr.move_to(cx - 70, cy)
        cr.curve_to(cx - 120, cy - 10, cx - 120, cy - 70, cx - 95, cy - 70)
        _outline(cr, "#D9923A", 12)
        _shape(cr, lambda: _ell(cr, cx - 80, cy - 34, 140, 66), "#E2A548", "#9A6420", 3)
        _shape(cr, lambda: _ell(cr, cx + 34, cy - 76, 70, 64), "#E2A548", "#9A6420", 3)
        for ex in (cx + 42, cx + 84):
            _shape(cr, lambda: _poly(cr, [(ex - 10, cy - 64), (ex, cy - 92), (ex + 10, cy - 64)]), "#E2A548", "#9A6420", 3)
        for ex in (cx + 56, cx + 80):
            _ell(cr, ex - 4, cy - 50, 8, 8)
            _fill(cr, "#2F3033")
        for px in (cx - 40, cx + 20):
            _shape(cr, lambda: _ell(cr, px - 12, cy + 22, 24, 18), "#E2A548", "#9A6420", 3)
    elif name == "зимове небо":
        g = cairo.LinearGradient(0, 0, 0, 560)
        g.add_color_stop_rgb(0, *_rgb("#9FB0C8")[:3])
        g.add_color_stop_rgb(1, *_rgb("#DCE3EC")[:3])
        cr.rectangle(0, 0, W, 570)
        cr.set_source(g)
        cr.fill()
        # блідий диск зимового сонця
        _ell(cr, 980, 100, 110, 110)
        cr.set_source_rgba(1, 0.98, 0.88, 0.85)
        cr.fill()
    elif name == "сніг":
        cr.rectangle(0, 556, W, 244)
        _fill(cr, "#F2F5F9")
        for cx, cy, w in ((180, 660, 260), (560, 690, 300), (1000, 700, 320)):
            _ell(cr, cx - w / 2, cy - 18, w, 36)
            _fill(cr, "#E3E9F1")
    elif name == "сніг на даху":
        _poly(cr, [(466, 366), (680, 186), (894, 366), (870, 372), (680, 214), (490, 372)])
        _fill(cr, "#FFFFFF")
        cr.rectangle(776, 232, 52, 14)
        _fill(cr, "#FFFFFF")
        for x in range(520, 860, 70):
            _ell(cr, x, 366, 40, 18)
            _fill(cr, "#FFFFFF")
    elif name == "сніговик":
        cx = 1010
        for cy, r in ((560, 34), (616, 46), (700, 62)):
            _shape(cr, lambda: _ell(cr, cx - r, cy - r, 2 * r, 2 * r), "#FFFFFF", "#B8C2CE", 3)
        _shape(cr, lambda: cr.rectangle(cx - 26, 506, 52, 30), "#2F3033", "#2F3033", 2)
        _shape(cr, lambda: cr.rectangle(cx - 36, 532, 72, 8), "#2F3033", "#2F3033", 2)
        for ex in (cx - 12, cx + 12):
            _ell(cr, ex - 4, 552, 8, 8)
            _fill(cr, "#2F3033")
        _poly(cr, [(cx, 562), (cx + 30, 568), (cx, 574)])
        _fill(cr, "#F0943A")
    elif name == "сніжинки":
        random.seed(5)
        for _ in range(60):
            x, y = random.uniform(0, W), random.uniform(0, 640)
            r = random.choice((3, 4, 5, 6))
            _ell(cr, x - r, y - r, 2 * r, 2 * r)
            cr.set_source_rgba(1, 1, 1, 0.95)
            cr.fill()
    return _save(surf, "ferma_" + name.replace(" ", "_") + ".png")


def farm_layers():
    return {n: farm_layer(n) for n in FARM_ORDER}


def farm_flat(season="літо", hidden=(), name=None):
    """Пласка картинка ферми: season = «літо» (група «Зима» вимкнена) або «зима»."""
    L = farm_layers()
    im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    for n in reversed(FARM_ORDER):
        if n in hidden or (season == "літо" and n in WINTER):
            continue
        im.alpha_composite(Image.open(L[n]).convert("RGBA"))
    p = os.path.join(ASSETS, name or f"ferma_{season}_{len(hidden)}.png")
    im.convert("RGB").save(p)
    return p


def farm_steps(names, zoom=1.45, active=None, hidden=(), group_winter=False, collapsed=False):
    """Сценарій kritashot: документ 1200 × 800 і шари names (згори вниз) зі справжніми назвами."""
    L = farm_layers()
    st = [{"new": [W, H, "Ферма"]}, {"hide_docker": "PresetDocker"}, {"drop_bg": True}]
    for n in reversed(names):
        st.append({"png_layer": [n, L[n]]})
    for n in hidden:
        st.append({"hide": n})
    if group_winter:
        for gname, part in (("Зима зверху", WINTER_TOP), ("Зима знизу", WINTER_LOW)):
            kids = [n for n in names if n in part]
            if kids:
                st.append({"group": [gname, kids], "collapsed": collapsed})
    if active:
        st.append({"active": active})
    st.append({"zoom": zoom})
    return st


# ============================================================================================================
# І-15 «Зимова листівка» — текст на векторному шарі
# ============================================================================================================
def card_text_svg(title="З Новим роком!", wish="Мир, тепло і світло у вашому домі", plaque=True, outline=True):
    stroke = 'stroke="#1F2A5C" stroke-width="5" paint-order="stroke"' if outline else ""
    parts = []
    if plaque:
        parts.append('<rect id="підкладка" x="250" y="690" width="700" height="78" rx="22" fill="#1F2A5C" '
                     'fill-opacity="0.65" stroke="none"/>')
    parts.append(f'<text id="заголовок" x="600" y="330" text-anchor="middle" font-family="Noto Sans" font-weight="bold" '
                 f'font-size="96" fill="#FFF3C4" {stroke}>{title}</text>')
    parts.append(f'<text id="побажання" x="600" y="742" text-anchor="middle" font-family="Noto Sans" '
                 f'font-size="40" fill="#FFFFFF">{wish}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + "".join(parts) + "</svg>")


# ============================================================================================================
# І-12: увесь «Зимовий вечір» справжньою мишкою в Krita — знімки етапів і справжні PNG кожного етапу
# ============================================================================================================
HILLS_Z = [(-200, 560, 900, 440), (420, 600, 1000, 380)]
FLAKES = [(60, 60), (110, 300), (420, 70), (520, 210), (610, 120), (720, 60), (860, 180), (1010, 90), (1130, 40),
          (1100, 250), (980, 330), (480, 360), (300, 300), (40, 420), (560, 470), (1150, 420), (700, 250),
          (360, 160), (900, 40), (1060, 480), (250, 520), (50, 200), (1170, 150), (640, 380)]


def winter_run(dodatky=None):
    """Повертає (snaps, етапи): знімки екрана Krita посеред роботи і справжні PNG після кожного етапу.
    dodatky — тека, куди Krita збереже «Зразок — Зимовий вечір.kra/.png» (у тому самому прогоні)."""
    from kritashot import kshot
    from krita_uroky6 import tool, diya, drag, box_drag, polygon, click_at
    st = [{"new": [W, H, "Зимовий вечір"]}, {"hide_docker": "PresetDocker"}, {"zoom": 1.0},
          {"raise_docker": "sharedtooldocker"}]
    E = {n: os.path.join(ASSETS, f"zv_etap{n}.png") for n in range(1, 7)}
    x = []
    # 1 — тло бузкове (колір тла + Backspace), небо — градієнт від кольору переднього плану
    x += [{"bg": SKY_BOTTOM}, {"action": "fill_selection_background_color"}, "sleep 0.5", {"fg": SKY_TOP}]
    x += tool("Градієнт") + drag((600, 2), (600, 760)) + ["mousemove 1300 760", {"snap": "e1"},
                                                                     {"export_png": E[1]}]
    # 2 — пагорби: еліптичне позначення, Дія «Додати», два овали, білий, Shift+Backspace
    x += tool("Еліптичне виділення") + diya("Додати")
    for e in HILLS_Z:
        x += box_drag(*e)
    x += ["mousemove 1300 760", {"snap": "e2"}, {"fg": SNOW}, "key shift+BackSpace", "sleep 0.5", "key ctrl+shift+a",
          {"export_png": E[2]}]
    # 3 — будинок: прямокутний вибір + заповнення; дах — «Багатокутник»
    x += tool("Прямокутне виділення") + diya("Замінити")
    for rect, col in ((CHIMNEY, COL["chimney"]), (WALL, COL["wall"]), (DOOR, COL["door"])):
        x += box_drag(*rect) + [{"fg": col}, "key shift+BackSpace", "sleep 0.4"]
    x += ["key ctrl+shift+a"]
    x += tool("Багатокутник") + [{"combo": "Колір переднього плану"}, {"combo": "Без контуру"}, {"fg": COL["roof"]}]
    x += polygon(ROOF) + ["mousemove 1300 760", {"snap": "e3"}, {"export_png": E[3]}]
    # 4 — вікно, хрестик лінією, копія вікна: Ctrl+C, Ctrl+V, «Пересування», Ctrl+E
    x += tool("Прямокутне виділення") + box_drag(*WIN1) + [{"fg": COL["win"]}, "key shift+BackSpace", "sleep 0.4",
                                                            "key ctrl+shift+a"]
    x += tool("Лінія") + [{"size": 5}, {"fg": COL["roof"]}]
    x += drag((WIN1[0] + WIN1[2] / 2, WIN1[1] + 2), (WIN1[0] + WIN1[2] / 2, WIN1[1] + WIN1[3] - 2))
    x += drag((WIN1[0] + 2, WIN1[1] + WIN1[3] / 2), (WIN1[0] + WIN1[2] - 2, WIN1[1] + WIN1[3] / 2))
    x += tool("Прямокутне виділення") + box_drag(WIN1[0] - 2, WIN1[1] - 2, WIN1[2] + 4, WIN1[3] + 4)
    x += ["key ctrl+c", "sleep 0.4", "key ctrl+v", "sleep 1.2"]
    cx, cy = WIN1[0] + WIN1[2] / 2, WIN1[1] + WIN1[3] / 2
    x += tool("Переміщення") + drag((cx, cy), (cx + WIN2[0] - WIN1[0], cy))
    x += ["mousemove 1300 760", {"snap": "e4"}, "key ctrl+e", "sleep 0.6", "key ctrl+shift+a", {"export_png": E[4]}]
    # 5 — місяць-серп (Дія «Відняти») і сніговик (Дія «Додати»)
    x += tool("Еліптичне виділення") + diya("Замінити") + box_drag(*MOON_A) + diya("Відняти") + box_drag(*MOON_B)
    x += ["mousemove 1300 760", {"snap": "e5"}, {"fg": COL["moon"]}, "key shift+BackSpace", "sleep 0.4",
          "key ctrl+shift+a"]
    x += diya("Додати")
    for e in SNOWMAN_ALL:
        x += box_drag(*e)
    x += ["mousemove 1300 760", {"snap": "e5b"}, {"fg": "#FFFFFF"}, "key shift+BackSpace", "sleep 0.4",
          "key ctrl+shift+a", {"export_png": E[5]}]
    # 6 — деталі: ялинка (багатокутник), сніг на даху (лінія), обличчя й сніжинки (пензель)
    x += tool("Багатокутник") + [{"fg": COL["tree"]}] + polygon(TREE) + polygon(TREE2)
    x += ["sleep 0.8", {"fg": "#F0943A"}] + polygon([(402, 498), (452, 507), (402, 516)]) + ["sleep 0.5"]
    x += tool("Прямокутне виділення") + box_drag(203, 655, 24, 40) + [{"fg": COL["trunk"]}, "key shift+BackSpace",
                                                                      "sleep 0.3", "key ctrl+shift+a"]
    x += tool("Лінія") + [{"size": 12}, {"fg": "#FFFFFF"}] + drag((612, 432), (790, 306)) + drag((790, 306), (968, 432))
    x += tool("Пензель") + [{"size": 12}, {"fg": "#2F3033"}]
    for p in ((393, 491), (419, 491), (406, 565), (406, 600)):
        x += click_at(*p)
    x += [{"size": 9}, {"fg": "#FFFFFF"}]
    for p in FLAKES:
        x += click_at(*p)
    x += ["mousemove 1300 760", {"snap": "e6"}, {"export_png": E[6]}]
    x += ["mousemove 25 10", "click 1", "sleep 0.8", {"snap": "file"}, "key Escape", "sleep 0.3"]
    if dodatky:
        os.makedirs(dodatky, exist_ok=True)
        base = os.path.join(dodatky, "Зразок — Зимовий вечір")
        x += [{"save_kra": base + ".kra"}, {"export_png": base + ".png"}]
    kshot(st, x, scale=2)
    return dict(kshot.snaps), E


# ============================================================================================================
# І-13: «Будинок із деревом» справжньою мишкою — растрове тло + векторний шар з фігурами
# ============================================================================================================
V = {"sky": "#AFD8E8", "grass": "#7CC665", "wall": "#F3DC9B", "roof": "#CC4A3A", "door": "#8B5A2B",
     "win": "#A6D6F0", "chimney": "#8E4E42", "trunk": "#6B4428", "crown": "#4FA04A", "sun": "#FFD23F",
     "cloud": "#F4F8FB"}
V_WALL, V_DOOR = (460, 400, 300, 230), (580, 510, 64, 120)
V_WINS = [(492, 450, 70, 56), (660, 450, 70, 56)]
V_CHIM = (690, 250, 40, 90)
V_ROOF = [(430, 404), (610, 270), (790, 404)]
V_TRUNK = (195, 400, 46, 190)
V_CROWNS = [(110, 240, 170, 170), (200, 210, 150, 150), (150, 150, 140, 140)]
V_SUN = (930, 60, 140, 140)
V_CLOUDS = [(250, 90, 170, 60), (320, 65, 110, 60), (640, 140, 150, 54), (700, 118, 100, 54)]


def house_run(dodatky=None):
    """Повертає (snaps, етапи) векторного проєкту. Усе — справжні дії в Krita."""
    from kritashot import kshot
    from krita_uroky6 import (tool, drag, box_drag, polygon, click_at, shape_tab, pick_color, right_click,
                              STYLE_BTN, WIDTH_FIELD, Q, LAYERS, pick_shape)
    st = [{"new": [W, H, "Будинок із деревом"]}, {"hide_docker": "PresetDocker"}, {"zoom": 1.0},
          {"raise_docker": "sharedtooldocker"}]
    E = {n: os.path.join(ASSETS, f"bd_etap{n}.png") for n in range(1, 7)}
    shape_opts = [{"combo": "Колір переднього плану"}, {"combo": "Без контуру"}]
    x = []
    # 1 — тло растром (як у І-12) і векторний шар
    x += [{"bg": V["sky"]}, {"action": "fill_selection_background_color"}, "sleep 0.4"]
    x += tool("Прямокутне виділення") + box_drag(-20, 520, 1240, 300) + [{"fg": V["grass"]}, "key shift+BackSpace",
                                                                          "sleep 0.4", "key ctrl+shift+a"]
    bx = (LAYERS["▾ біля +"][0] + LAYERS["▾ біля +"][2]) / 2
    x += [f"mousemove {bx:.0f} 720", "click 1", "sleep 0.8", "mousemove 1100 491", "sleep 0.4", {"snap": "menu"},
          "click 1", "sleep 0.8"]
    # 2 — будинок фігурами
    x += tool("Прямокутник") + shape_opts
    for rect, col in ((V_CHIM, V["chimney"]), (V_WALL, V["wall"]), (V_DOOR, V["door"]), (V_WINS[0], V["win"]),
                      (V_WINS[1], V["win"])):
        x += [{"fg": col}] + box_drag(*rect)
    x += tool("Багатокутник") + shape_opts + [{"fg": V["roof"]}] + polygon(V_ROOF)
    x += ["mousemove 1300 760", {"snap": "e2"}, {"export_png": E[1]}]
    # 3 — властивості після малювання: контур стін, колір даху
    x += tool("Вибір фігур") + pick_shape(520, 600) + shape_tab("Штрих")
    sx, sy = STYLE_BTN["Суцільний"]
    wx, wy = (WIDTH_FIELD[0] + WIDTH_FIELD[2]) / 2, (WIDTH_FIELD[1] + WIDTH_FIELD[3]) / 2
    x += [f"mousemove {sx} {sy}", "click 1", "sleep 0.5", f"mousemove {wx:.0f} {wy:.0f}", "click 1",
          "key ctrl+a", "type 4", "key Return", "sleep 0.4"] + pick_color("#5F3E1D") + ["mousemove 1300 760", {"snap": "e3a"}]
    x += pick_shape(610, 360) + shape_tab("Заповнити") + pick_color("#1E74FD")
    x += ["mousemove 1300 760", {"snap": "e3"}, {"export_png": E[2]}]
    # 4 — дерево з чотирьох фігур і група
    x += tool("Прямокутник") + [{"fg": V["trunk"]}] + box_drag(*V_TRUNK)
    x += tool("Еліпс") + shape_opts + [{"fg": V["crown"]}]
    for e in V_CROWNS:
        x += box_drag(*e)
    x += tool("Вибір фігур") + ["sleep 0.5"] + click_at(60, 700) + drag((70, 120), (380, 620))
    x += right_click(200, 300) + ["mousemove %.0f %.0f" % (Q(200, 300)[0] + 40, Q(200, 300)[1] + 286), "sleep 0.6",
                                  {"snap": "e4"}, "click 1", "sleep 0.6", {"export_png": E[3]}]
    # 5 — копія дерева, менша, за будинком
    x += pick_shape(220, 260) + ["key ctrl+c", "sleep 0.3", "key ctrl+v", "sleep 0.8"]
    x += drag((235, 310), (235 + 520, 310))
    x += ["mousemove 1300 760", {"snap": "e5a"}]
    x += right_click(760, 300) + ["sleep 0.4", {"snap": "e5"}, "key Escape", "sleep 0.3", "key ctrl+shift+bracketleft",
                                  "sleep 0.6", {"export_png": E[4]}]
    # 6 — сонце й хмари
    x += tool("Еліпс") + [{"fg": V["sun"]}] + box_drag(*V_SUN) + [{"fg": V["cloud"]}]
    for e in V_CLOUDS:
        x += box_drag(*e)
    x += tool("Вибір фігур") + pick_shape(1000, 130) + ["mousemove 1300 760", {"snap": "e6"}, {"export_png": E[5]}]
    x += ["key ctrl+shift+a", "mousemove 25 10", "click 1", "sleep 0.8", {"snap": "file"}, "key Escape", "sleep 0.3"]
    if dodatky:
        os.makedirs(dodatky, exist_ok=True)
        base = os.path.join(dodatky, "Зразок — Будинок із деревом")
        x += [{"save_kra": base + ".kra"}, {"export_png": base + ".png"}]
    kshot(st, x, scale=2)
    return dict(kshot.snaps), E


# ============================================================================================================
# І-14: «Ферма: літо і зима» — заготовка з 6 шарів, учні додають паркан і зиму, складають зиму в групи
# ============================================================================================================
F_RAILS = [(0, 676, 1200, 12), (0, 740, 1200, 12)]
F_PICKETS = [(x, 640, 36, 130) for x in (30, 92, 154, 216, 526, 588, 650, 712, 774, 836)]
F_SNOWMAN = [(976, 526, 68, 68), (964, 576, 92, 92), (948, 648, 124, 124)]
F_ROOF = [(476, 362), (680, 192), (884, 362)]
STARTER = ["будинок", "криниця", "грядки", "трава", "кіт", "небо"]        # згори вниз, як у панелі «Шари»


def farm_sky_png():
    im = Image.new("RGBA", (W, H))
    for n in ("небо", "хмари", "сонце"):
        im.alpha_composite(Image.open(farm_layer(n)).convert("RGBA"))
    p = os.path.join(ASSETS, "ferma_nebo_sonce.png")
    im.save(p)
    return p


STARTER_ZYMA = ["будинок", "криниця", "сніговик", "сніг", "кіт", "небо"]  # зимова заготовка, згори вниз


def farm_winter_png(name):
    """Шари зимової заготовки. «небо» — суцільне (зимове небо + сіруваті хмари + бліде сонце),
    «будинок» — разом зі снігом на даху; решта — як у farm_layer."""
    if name == "небо":
        surf, cr = _surface()
        g = cairo.LinearGradient(0, 0, 0, 560)
        g.add_color_stop_rgb(0, *_rgb("#9FB0C8")[:3])
        g.add_color_stop_rgb(1, *_rgb("#DCE3EC")[:3])
        cr.rectangle(0, 0, W, H)
        cr.set_source(g)
        cr.fill()
        for cx, cy in ((310, 135), (760, 215)):
            _ell(cr, cx - 95, cy - 32, 190, 64)
            _fill(cr, "#E4E9F0")
            _ell(cr, cx - 40, cy - 60, 120, 70)
            _fill(cr, "#E4E9F0")
        _ell(cr, 980, 100, 110, 110)
        cr.set_source_rgba(1, 0.98, 0.88, 0.85)
        cr.fill()
        return _save(surf, "ferma_zyma_nebo.png")
    if name == "будинок":
        surf, cr = _surface()
        _poly(cr, [(466, 366), (680, 186), (894, 366), (870, 372), (680, 214), (490, 372)])   # сніг на даху
        _fill(cr, "#FFFFFF")
        _shape(cr, lambda: cr.rectangle(774, 228, 56, 16), "#FFFFFF", "#C9D3E2", 2)        # шапка на димарі
        snow = _save(surf, "ferma_zyma_snig_dakh.png")
        im = Image.open(farm_layer("будинок")).convert("RGBA")
        im.alpha_composite(Image.open(snow).convert("RGBA"))
        p = os.path.join(ASSETS, "ferma_zyma_budynok.png")
        im.save(p)
        return p
    return farm_layer(name)


def farm_winter_run(dodatky):
    """«Заготовка — Ферма взимку.kra»: та сама ферма взимку, 6 шарів, як у літній заготовці
    (кіт так само схований під «снігом» — урок іде тими самими етапами)."""
    from kritashot import kshot
    os.makedirs(dodatky, exist_ok=True)
    st = [{"new": [W, H, "Ферма взимку"]}, {"hide_docker": "PresetDocker"}, {"drop_bg": True}]
    for n in reversed(STARTER_ZYMA):
        st.append({"png_layer": [n, farm_winter_png(n)]})
    st += [{"zoom": 1.0}, {"active": "будинок"}]
    kshot(st, ["mousemove 1300 760", {"snap": "zyma"}],
          save=[{"save_kra": os.path.join(dodatky, "Заготовка — Ферма взимку.kra")}])
    return dict(kshot.snaps)


def farm_run(dodatky=None):
    """Повертає (snaps, картинки). Справжня Krita: око, стрілка ∧, малювання, Ctrl + клік, Ctrl + G, перейменування
    подвійним кліком. Новий шар над потрібним створює крок {"layer_above"} — точнісінько те, що «+» над активним
    шаром (клік по рядку перед «+» Krita під Xvfb інколи не зараховує, і шар лягав не туди)."""
    from kritashot import kshot
    from krita_uroky6 import tool, diya, drag, box_drag, LAYERS
    from kritakroky import row_y
    png = {n: farm_layer(n) for n in ("кіт", "трава", "грядки", "криниця", "будинок")}
    png["небо"] = farm_sky_png()
    st = [{"new": [W, H, "Ферма"]}, {"hide_docker": "PresetDocker"}, {"drop_bg": True}]
    for n in reversed(STARTER):
        st.append({"png_layer": [n, png[n]]})
    st += [{"zoom": 1.0}, {"raise_docker": "sharedtooldocker"}]
    E = {k_: os.path.join(ASSETS, f"ferma_{k_}.png") for k_ in ("zagotovka", "kit", "parkan", "zyma", "lito")}
    L = list(STARTER)

    def row(name, dbl=False):
        y = row_y(L.index(name))
        return [f"mousemove 1240 {y}", "click --repeat 2 --delay 100 1" if dbl else "click 1", "sleep 0.5"]

    def eye(name):
        return [f"mousemove 1117 {row_y(L.index(name))}", "click 1", "sleep 0.5"]

    def new_layer(after, name):
        """Клік по шару after → «+» → новий шар над ним → подвійний клік → назва → Enter."""
        i = L.index(after)
        L.insert(i, name)
        return [{"layer_above": [after, name]}, "sleep 0.4"]

    x = [{"export_png": E["zagotovka"]}]
    if dodatky:
        os.makedirs(dodatky, exist_ok=True)
        x += [{"save_kra": os.path.join(dodatky, "Заготовка — Ферма.kra")}]
    x += ["mousemove 1300 760", {"snap": "e0"}]
    # 1 — око: де кіт?
    x += eye("трава") + ["mousemove 1300 760", {"snap": "e1"}] + eye("трава")
    # 2 — порядок: кота нагору стрілкою ∧
    x += row("кіт")
    up = (LAYERS["Вище"][0] + LAYERS["Вище"][2]) / 2
    for _ in range(L.index("кіт")):
        x += [f"mousemove {up:.0f} 720", "click 1", "sleep 0.4"]
    L.remove("кіт")
    L.insert(0, "кіт")
    x += ["mousemove 1300 760", {"snap": "e2"}, {"export_png": E["kit"]}]
    # 3 — паркан на новому шарі над будинком
    x += new_layer("будинок", "паркан") + ["mousemove 1300 760", {"snap": "e3a"}]
    x += tool("Прямокутне виділення") + diya("Додати")
    for r in F_RAILS + F_PICKETS:
        x += box_drag(*r)
    x += ["mousemove 1300 760", {"snap": "e3"}, {"fg": "#C8945E"}, {"action": "fill_selection_foreground_color"},
          "sleep 0.5", {"action": "deselect"}, {"export_png": E["parkan"]}]
    # 4 — зима знизу: «зимове небо» (85 %) і «сніг» над грядками
    x += new_layer("грядки", "зимове небо") + [{"bg": "#C9D3E2"}, {"action": "fill_selection_background_color"},
                                                "sleep 0.5", {"opacity": ["зимове небо", 85]}]
    x += new_layer("зимове небо", "сніг") + tool("Прямокутне виділення") + diya("Замінити")
    x += box_drag(-20, 556, 1240, 264) + [{"fg": "#F2F5F9"}, {"action": "fill_selection_foreground_color"},
                                          "sleep 0.5", {"action": "deselect"}]
    x += row("зимове небо") + ["mousemove 1300 760", {"snap": "e4"}] + row("сніг")
    # 5 — зима зверху: «сніг на даху» (лінія) і «сніговик» (дія «Додати»)
    x += new_layer("кіт", "сніг на даху") + tool("Лінія") + [{"size": 14}, {"fg": "#FFFFFF"}]
    x += drag(F_ROOF[0], F_ROOF[1]) + drag(F_ROOF[1], F_ROOF[2])
    x += new_layer("сніг на даху", "сніговик") + tool("Еліптичне виділення") + diya("Додати")
    for e in F_SNOWMAN:
        x += box_drag(*e)
    x += ["mousemove 1300 760", {"snap": "e5"}, {"fg": "#FFFFFF"}, {"action": "fill_selection_foreground_color"},
          "sleep 0.5", {"action": "deselect"}, {"export_png": E["zyma"]}]
    # 6 — групи: Ctrl + клік по двох шарах → Ctrl + G → назва
    for top, low, gname in (("сніговик", "сніг на даху", "Зима зверху"), ("сніг", "зимове небо", "Зима знизу")):
        i = L.index(top)
        x += row(top) + [f"mousemove 1240 {row_y(L.index(low))}", "keydown ctrl", "click 1", "keyup ctrl", "sleep 0.4",
                         "key ctrl+g", "sleep 1.0"]
        L.insert(i, gname)
        x += row(gname, dbl=True) + [{"type_text": gname}, "key Return", "sleep 0.5"]
    x += ["mousemove 1300 760", {"snap": "e6"}]
    x += eye("Зима зверху") + eye("Зима знизу") + ["mousemove 1300 760", {"snap": "e6b"}, {"export_png": E["lito"]}]
    if dodatky:
        x += [{"save_kra": os.path.join(dodatky, "Зразок — Ферма літо і зима.kra")},
              {"export_png": os.path.join(dodatky, "Зразок — Ферма влітку.png")}]
    x += eye("Зима зверху") + eye("Зима знизу")
    if dodatky:
        x += [{"export_png": os.path.join(dodatky, "Зразок — Ферма взимку.png")}]
    x += ["mousemove 25 10", "click 1", "sleep 0.8", {"snap": "file"}, "key Escape", "sleep 0.3"]
    kshot(st, x, scale=2)
    return dict(kshot.snaps), E


# ============================================================================================================
# І-15: «Зимова листівка» — напис інструментом «Текст» на «Зимовому вечорі», підкладка на окремому шарі
# ============================================================================================================
TEXT_COLOR_GRID = (1085.9, 258.7, 12.03, 11.95)     # палітра кольору тексту: x0, y0, крок x, крок y (точки)
TXT_DLG = {"area": (680, 330), "size": (1040, 209), "bold": (247, 249), "center": (380, 249), "color": (1088, 209)}
TXT_SAVE, TXT_CLOSE = (986, 617), (1075, 617)


def text_swatch(hexcol):
    from krita_uroky6 import PALETTE_ROWS
    rows = list(PALETTE_ROWS.values())
    x0, y0, dx, dy = TEXT_COLOR_GRID
    for r, row in enumerate(rows):
        if hexcol in row:
            return x0 + dx * row.index(hexcol), y0 + dy * r
    raise ValueError(hexcol)


def card_run(dodatky=None, title="З Новим роком!", wish="Миру, тепла і світла вашому дому!"):
    """Повертає (snaps, картинки) листівки. Справжня Krita: інструмент «Текст», вікно «Редагування тексту»,
    новий векторний шар «підкладка» з непрозорістю, експорт."""
    from kritashot import kshot
    from krita_uroky6 import tool, drag, box_drag, LAYERS
    from kritakroky import row_y
    snaps, et = winter_run()
    st = [{"new": [W, H, "Листівка"]}, {"hide_docker": "PresetDocker"}, {"drop_bg": True},
          {"png_layer": ["Зимовий вечір", et[6]]}, {"zoom": 1.0}, {"raise_docker": "sharedtooldocker"}]
    E = {k_: os.path.join(ASSETS, f"lystivka_{k_}.png") for k_ in ("title", "white", "final", "small")}

    def text(a, b, words, size, color, snap=None, frame_snap=None):
        x = tool("Текст")
        if frame_snap:                      # знімок посеред перетягування: видно рамку майбутнього напису
            dd = drag(a, b)
            up = dd.index("mouseup 1")
            x += dd[:up] + [{"snap": frame_snap}] + dd[up:]
        else:
            x += drag(a, b)
        x += ["sleep 2.0"]
        ax, ay = TXT_DLG["area"]
        x += [f"mousemove {ax} {ay}", "click 1", "key ctrl+a", {"type_text": words}, "key ctrl+a"]
        sx, sy = TXT_DLG["size"]
        x += [f"mousemove {sx} {sy}", "click --repeat 3 1", f"type {size}", "key Return", "sleep 0.3"]
        if size >= 60:
            x += ["mousemove %d %d" % TXT_DLG["bold"], "click 1"]
        x += ["mousemove %d %d" % TXT_DLG["center"], "click 1", "sleep 0.3",
              "mousemove %d %d" % TXT_DLG["color"], "click 1", "sleep 1.0"]
        cx, cy = text_swatch(color)
        x += [f"mousemove {cx:.0f} {cy:.0f}", "click 1", "sleep 0.6", "key Escape", "sleep 0.3"]
        if snap:
            x += [{"snap": snap}]
        x += ["mousemove %d %d" % TXT_SAVE, "click 1", "sleep 1.0", "mousemove %d %d" % TXT_CLOSE, "click 1",
              "sleep 1.0"]
        return x

    x = text((380, 196), (1150, 300), title, 80, "#FEE4B3", snap="dlg", frame_snap="frame")
    x += ["key ctrl+shift+a", "mousemove 1300 760", {"snap": "t1"}, {"export_png": E["title"]}]
    x += text((170, 712), (1030, 790), wish, 40, "#FFFFFF")
    x += ["key ctrl+shift+a", "mousemove 1300 760", {"snap": "t2"}, {"export_png": E["white"]}]
    # підкладка: новий векторний шар над «Зимовий вечір» (під написами), прямокутник, непрозорість шару 65 %
    x += [f"mousemove 1240 {row_y(1)}", "click 1", "sleep 0.5"]
    bx = (LAYERS["▾ біля +"][0] + LAYERS["▾ біля +"][2]) / 2
    x += [f"mousemove {bx:.0f} 720", "click 1", "sleep 0.8", "mousemove 1100 491", "click 1", "sleep 0.8"]
    x += [f"mousemove 1240 {row_y(1)}", "click --repeat 2 --delay 100 1", "sleep 0.5", {"type_text": "підкладка"},
          "key Return", "sleep 0.5"]
    x += tool("Прямокутник") + [{"combo": "Колір переднього плану"}, {"combo": "Без контуру"}, {"fg": SKY_TOP}]
    x += box_drag(140, 682, 750, 96) + [{"opacity": ["підкладка", 65]}, "sleep 0.5", "key ctrl+shift+a"]
    x += ["mousemove 1300 760", {"snap": "t3"}, {"export_png": E["final"]}]
    x += [{"zoom": 0.35}, "sleep 0.8", "mousemove 1300 760", {"snap": "small"}, {"zoom": 1.0}, "sleep 0.5"]
    x += ["mousemove 25 10", "click 1", "sleep 0.8", {"snap": "file"}, "key Escape", "sleep 0.3"]
    if dodatky:
        os.makedirs(dodatky, exist_ok=True)
        base = os.path.join(dodatky, "Зразок — Зимова листівка")
        x += [{"save_kra": base + ".kra"}, {"export_png": base + ".png"}]
    kshot(st, x, scale=2)
    return dict(kshot.snaps), E
