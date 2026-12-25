"""8 клас, ШІ (ІІ-26-27): власні малюнки для досліду «навчи машину» — коти й риби, та істоти для паперового класифікатора."""
import io
import math
import os
import random
import zipfile

import cairocffi as cairo

from deck import SHOT_CACHE

YEL, BLU = (.98, .82, .25), (.35, .66, .95)


def _c(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def animal(kind, bg, seed, size=320):
    """Кіт або риба простими фігурами: розмір, місце, колір і нахил — випадкові (seed)."""
    r = random.Random(seed)
    p = os.path.join(SHOT_CACHE, f"shi8-{kind}-{'%02x%02x%02x' % tuple(int(q * 255) for q in bg)}-{seed}-{size}.png")
    if os.path.exists(p):
        return p
    os.makedirs(SHOT_CACHE, exist_ok=True)
    S = cairo.ImageSurface(cairo.FORMAT_RGB24, size, size)
    c = cairo.Context(S)
    c.set_source_rgb(*bg), c.paint()
    c.scale(size / 100, size / 100)
    c.translate(50 + r.uniform(-9, 9), 50 + r.uniform(-7, 7)), c.rotate(r.uniform(-.25, .25))
    k = r.uniform(.8, 1.12)
    c.scale(k * (r.choice((-1, 1)) if kind == "riba" else 1), k)
    body = _c(r.choice(("#F2784B", "#8E8E93", "#5B4636", "#E9E4DA", "#3C3C46") if kind == "kit" else ("#E4572E", "#7A4FBF", "#2E8B57", "#F4A3B5", "#8E8E93")))
    ink = (.13, .13, .16)

    def shape(close=True, fill=body):
        c.close_path() if close else None
        c.set_source_rgb(*fill), c.fill_preserve(), c.set_source_rgb(*ink), c.set_line_width(1.6), c.stroke()

    def dot(x, y, q, f=ink):
        c.arc(x, y, q, 0, 7), c.set_source_rgb(*f), c.fill()
    c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == "kit":
        for m in (-1, 1):
            c.move_to(m * 22, -10), c.line_to(m * 20, -32), c.line_to(m * 5, -20), shape()
        c.arc(0, 0, 25, 0, 2 * math.pi), shape()
        for m in (-1, 1):
            dot(m * 9, -4, 4.4, (1, 1, 1)), dot(m * 9, -4, 2.4)
            for d in (-3, 1, 5):
                c.move_to(m * 13, 7 + d * .5), c.line_to(m * 31, 5 + d * 1.4), c.set_source_rgb(*ink), c.set_line_width(1), c.stroke()
        c.move_to(-3, 5), c.line_to(3, 5), c.line_to(0, 9), shape(fill=(.95, .55, .6))
    else:
        c.move_to(20, 0), c.line_to(38, -15), c.line_to(38, 15), shape()
        c.save(), c.scale(1.5, 1), c.arc(-2, 0, 18, 0, 2 * math.pi), c.restore(), shape()
        dot(-18, -4, 4, (1, 1, 1)), dot(-19, -4, 2.2)
        for x in (-6, 3, 12):
            c.arc(x, 0, 6, -1.1, 1.1), c.set_source_rgb(*ink), c.set_line_width(1.2), c.stroke()
        c.move_to(-4, -18), c.line_to(6, -27), c.line_to(12, -15), shape()
    S.write_to_png(p)
    return p


SETS = {  # тека: [(вид, тло, номер)]
    "1. Навчання/коти": [("kit", YEL, i) for i in range(20)],
    "1. Навчання/риби": [("riba", BLU, i) for i in range(20)],
    "2. Перевірка": [("kit", YEL, 101), ("riba", BLU, 102), ("kit", BLU, 103), ("riba", YEL, 104), ("kit", (.95, .95, .95), 105), ("riba", (.55, .8, .45), 106)],
    "3. Чесні дані/коти": [("kit", b, 200 + i) for i, b in enumerate([BLU, (.95, .95, .95), (.55, .8, .45), (.9, .5, .5)] * 5)],
    "3. Чесні дані/риби": [("riba", b, 200 + i) for i, b in enumerate([YEL, (.95, .95, .95), (.55, .8, .45), (.9, .5, .5)] * 5)],
}


def pack(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for d, L in SETS.items():
            for i, a in enumerate(L, 1):
                z.writestr(zipfile.ZipInfo(f"{d}/{i:02d}.png", (2026, 12, 25, 12, 0, 0)), open(animal(*a), "rb").read())
    return path


def istota(s, x, y, w, color, horns, legs, eyes, label=None):
    """Вигадана істота для паперового «навчання»: колір, роги, ноги, очі."""
    q = w / 100
    o = "#2B2B33"
    g = "".join(f'<line x1="{lx:.0f}" y1="78" x2="{lx:.0f}" y2="97" stroke="{o}" stroke-width="5" stroke-linecap="round"/>' for lx in [50 + (i - (legs - 1) / 2) * 13 for i in range(legs)])
    g += "".join(f'<path d="M{50 + m * 16} 28 L{50 + m * 25} 6 L{50 + m * 28} 32 Z" fill="#F6C795" stroke="{o}" stroke-width="3" stroke-linejoin="round"/>' for m in (-1, 1)) if horns else ""
    g += f'<ellipse cx="50" cy="54" rx="36" ry="29" fill="{color}" stroke="{o}" stroke-width="3.5"/>'
    g += "".join(f'<circle cx="{50 + (i - (eyes - 1) / 2) * 19:.0f}" cy="48" r="8" fill="#fff" stroke="{o}" stroke-width="2.5"/><circle cx="{50 + (i - (eyes - 1) / 2) * 19:.0f}" cy="49" r="3.4" fill="{o}"/>' for i in range(eyes))
    g += f'<path d="M40 65 Q50 73 60 65" fill="none" stroke="{o}" stroke-width="3" stroke-linecap="round"/>'
    s.add(f'<svg style="position:absolute;left:{x}px;top:{y}px" width="{w}" height="{w}" viewBox="0 0 100 100">{g}</svg>')
    if label:
        s.text(int(x), int(y + w + 2), int(w), 44, label, size=28, weight=700, align="center")
