"""Власні малюнки спрайтів і тла для зразків Scratch (5–6 клас). Усе намальовано простими фігурами SVG,
щоб заготовки відкривалися без інтернету й бібліотеки. Кожен спрайт — (svg, центр_x, центр_y)."""
import math

W = '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'


def _s(w, h, b, cx=None, cy=None):
    return W.format(w=w, h=h, b=b), w / 2 if cx is None else cx, h / 2 if cy is None else cy


def star_pts(cx, cy, r, r2, n=5, rot=-90):
    return " ".join(f"{cx + (r if i % 2 == 0 else r2) * math.cos(math.radians(rot + i * 180 / n)):.1f},"
                    f"{cy + (r if i % 2 == 0 else r2) * math.sin(math.radians(rot + i * 180 / n)):.1f}"
                    for i in range(2 * n))


def star(col="#FFC93C", d=50):
    return _s(d, d, f'<polygon points="{star_pts(d / 2, d / 2 + 1, d / 2 - 2, d / 4.6)}" fill="{col}" stroke="#8A5A00" '
              f'stroke-width="2.5" stroke-linejoin="round"/>')


def rocket(fire=False):
    fl = '<path d="M14 26 L-2 40 L14 54 Z" fill="#FF9F1C" transform="translate(4 0)"/><path d="M18 32 L8 40 L18 48Z" fill="#FFE66D"/>' if fire else ""
    return _s(110, 80, fl + '<path d="M20 22 H70 Q100 26 106 40 Q100 54 70 58 H20 Z" fill="#EEF2F7" stroke="#2F3033" stroke-width="3"/>'
              '<path d="M20 22 L10 4 H36 L48 22Z M20 58 L10 76 H36 L48 58Z" fill="#E4572E" stroke="#2F3033" stroke-width="3" stroke-linejoin="round"/>'
              '<path d="M80 24 Q100 28 106 40 Q100 52 80 56 Z" fill="#E4572E"/>'
              '<circle cx="62" cy="40" r="10" fill="#7CC6FE" stroke="#2F3033" stroke-width="3"/>')


def robot(k=0):
    arm = ["M18 62 L4 82 M82 62 L96 82", "M18 62 L4 40 M82 62 L96 40", "M18 62 L4 40 M82 62 L96 82", "M18 62 L4 82 M82 62 L96 40"][k % 4]
    leg = ["M38 98 V118 M62 98 V118", "M38 98 L28 118 M62 98 L72 118", "M38 98 V118 M62 98 L76 112", "M38 98 L24 112 M62 98 V118"][k % 4]
    mouth = ["M40 36 H60", "M38 34 Q50 46 62 34", "M42 36 a8 6 0 1 0 16 0 a8 6 0 1 0 -16 0", "M38 34 Q50 46 62 34"][k % 4]
    return _s(100, 122, f'<path d="{arm} {leg}" stroke="#4A5568" stroke-width="9" stroke-linecap="round" fill="none"/>'
              '<path d="M50 12 V4" stroke="#4A5568" stroke-width="4"/><circle cx="50" cy="5" r="5" fill="#E4572E"/>'
              '<rect x="24" y="12" width="52" height="38" rx="9" fill="#8ED1C6" stroke="#2F3033" stroke-width="3"/>'
              '<circle cx="39" cy="25" r="5" fill="#2F3033"/><circle cx="61" cy="25" r="5" fill="#2F3033"/>'
              f'<path d="{mouth}" stroke="#2F3033" stroke-width="3" fill="none"/>'
              '<rect x="20" y="54" width="60" height="44" rx="9" fill="#5FB3A5" stroke="#2F3033" stroke-width="3"/>'
              '<circle cx="38" cy="74" r="6" fill="#FFC93C"/><circle cx="54" cy="74" r="6" fill="#E4572E"/>')


def fish(col="#FF8C42", open_=False):
    m = '<path d="M84 34 L70 40 L84 46Z" fill="#7A2E0E"/>' if open_ else '<path d="M74 44 Q80 46 84 42" stroke="#7A2E0E" stroke-width="3" fill="none"/>'
    return _s(92, 74, f'<path d="M26 38 L2 16 V60 Z" fill="{col}" stroke="#2F3033" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M40 16 Q54 0 64 16Z" fill="{col}" stroke="#2F3033" stroke-width="3"/>'
              f'<ellipse cx="55" cy="38" rx="33" ry="23" fill="{col}" stroke="#2F3033" stroke-width="3"/>'
              '<path d="M44 18 Q34 38 44 58" stroke="#fff" stroke-width="6" fill="none" opacity=".75"/>'
              f'<circle cx="70" cy="32" r="7" fill="#fff"/><circle cx="72" cy="32" r="3.5" fill="#2F3033"/>{m}')


def shark():
    return _s(170, 90, '<path d="M30 48 L4 18 L14 50 L4 82 Z" fill="#6C8BA8" stroke="#2F3033" stroke-width="3" stroke-linejoin="round"/>'
              '<path d="M80 26 L96 2 L112 26Z" fill="#6C8BA8" stroke="#2F3033" stroke-width="3" stroke-linejoin="round"/>'
              '<path d="M22 50 Q70 10 130 24 Q160 32 166 46 Q150 74 100 74 Q56 74 22 50Z" fill="#6C8BA8" stroke="#2F3033" stroke-width="3"/>'
              '<path d="M60 66 Q110 80 150 60 Q120 60 60 66Z" fill="#E9F0F6"/><path d="M130 58 l5 8 l5 -8 l5 8 l5 -9" fill="#fff" stroke="#2F3033" stroke-width="2"/>'
              '<circle cx="138" cy="38" r="5" fill="#2F3033"/>')


def apple(d=50):
    return _s(d, d, f'<g transform="scale({d / 50})"><path d="M25 14 Q10 6 5 20 Q2 38 17 47 Q25 50 33 47 Q48 38 45 20 Q40 6 25 14Z" fill="#E63946" stroke="#7A1420" stroke-width="2.5"/>'
              '<path d="M25 14 Q24 6 28 2" stroke="#6B4226" stroke-width="3" fill="none"/><path d="M28 8 Q38 0 42 8 Q34 14 28 8Z" fill="#4CAF50"/></g>')


def basket():
    return _s(100, 62, '<path d="M14 22 Q50 -14 86 22" stroke="#8A5A2B" stroke-width="6" fill="none"/>'
              '<path d="M4 22 H96 L84 58 H16Z" fill="#D9A05B" stroke="#6B4226" stroke-width="3" stroke-linejoin="round"/>'
              '<path d="M10 34 H90 M14 46 H86 M32 22 L36 58 M50 22 V58 M68 22 L64 58" stroke="#6B4226" stroke-width="2"/>')


def gift(col="#E4572E", d=46):
    return _s(d, d, f'<g transform="scale({d / 46})"><rect x="4" y="16" width="38" height="28" rx="3" fill="{col}" stroke="#2F3033" stroke-width="2.5"/>'
              '<rect x="19" y="16" width="8" height="28" fill="#FFE66D"/><path d="M23 16 Q8 2 10 14 Q14 18 23 16 Q32 18 36 14 Q38 2 23 16Z" fill="#FFE66D" stroke="#2F3033" stroke-width="2"/></g>')


def coal():
    return _s(46, 40, '<path d="M6 28 L10 10 L26 3 L41 12 L43 28 L28 37 L12 36Z" fill="#3A3F47" stroke="#15181C" stroke-width="2.5"/><path d="M14 14 L24 10 L30 18" stroke="#7B8490" stroke-width="3" fill="none"/>')


def crystal(col="#6CC5F0"):
    return _s(40, 50, f'<polygon points="20,2 38,17 20,48 2,17" fill="{col}" stroke="#23557A" stroke-width="2.5" stroke-linejoin="round"/>'
              '<path d="M2 17 H38 M20 2 L13 17 L20 48 L27 17Z" stroke="#fff" stroke-width="1.6" fill="none" opacity=".85"/>')


def petal(col="#F06595"):
    return _s(90, 34, f'<ellipse cx="50" cy="17" rx="38" ry="14" fill="{col}" stroke="#862E4C" stroke-width="2"/>', 6, 17)


def tile(kind=0, d=48):
    """Плитка для килима й вишивки."""
    if kind == 0:
        b = f'<rect width="{d}" height="{d}" fill="#fff"/><path d="M{d / 2} 3 L{d - 3} {d / 2} L{d / 2} {d - 3} L3 {d / 2}Z" fill="#C92A2A"/><path d="M{d / 2} 14 L{d - 14} {d / 2} L{d / 2} {d - 14} L14 {d / 2}Z" fill="#212529"/>'
    else:
        b = f'<rect width="{d}" height="{d}" fill="#C92A2A"/><path d="M4 4 L{d - 4} {d - 4} M{d - 4} 4 L4 {d - 4}" stroke="#fff" stroke-width="7"/>'
    return _s(d, d, b)


def seat(col="#E4572E"):
    return _s(40, 40, f'<rect x="6" y="3" width="28" height="24" rx="7" fill="{col}" stroke="#2F3033" stroke-width="2.5"/><rect x="2" y="20" width="36" height="16" rx="6" fill="{col}" stroke="#2F3033" stroke-width="2.5"/>')


def button(text, col="#2F6FB7", w=130):
    return _s(w, 46, f'<rect x="2" y="2" width="{w - 4}" height="42" rx="21" fill="{col}" stroke="#1B2A41" stroke-width="3"/>'
              f'<text x="{w / 2}" y="30" font-family="Sans Serif" font-size="19" fill="#fff" text-anchor="middle">{text}</text>')


def ball(col="#E4572E", d=36):
    return _s(d, d, f'<circle cx="{d / 2}" cy="{d / 2}" r="{d / 2 - 2}" fill="{col}" stroke="#2F3033" stroke-width="2.5"/><circle cx="{d * .36}" cy="{d * .34}" r="{d * .11}" fill="#fff" opacity=".8"/>')


def barrel(k):
    """Діжка, заповнена на k/10."""
    h = 13 * k
    return _s(140, 170, '<path d="M14 10 Q2 85 14 160 H126 Q138 85 126 10Z" fill="#C68B59" stroke="#5C3B1E" stroke-width="4"/>'
              f'<rect x="26" y="{152 - h}" width="88" height="{h}" fill="#4DABF7"/><rect x="26" y="22" width="88" height="130" fill="none" stroke="#5C3B1E" stroke-width="3"/>'
              '<path d="M9 45 H131 M9 128 H131" stroke="#5C3B1E" stroke-width="6" opacity=".55"/>')


def pig():
    return _s(120, 90, '<path d="M30 68 V84 M50 72 V86 M76 72 V86 M92 66 V84" stroke="#C2255C" stroke-width="9" stroke-linecap="round"/>'
              '<ellipse cx="62" cy="46" rx="44" ry="32" fill="#FAA2C1" stroke="#862E4C" stroke-width="3"/><path d="M50 14 H74" stroke="#862E4C" stroke-width="5"/>'
              '<ellipse cx="103" cy="50" rx="12" ry="14" fill="#F783AC" stroke="#862E4C" stroke-width="3"/><circle cx="100" cy="48" r="2.5" fill="#862E4C"/><circle cx="107" cy="48" r="2.5" fill="#862E4C"/>'
              '<circle cx="86" cy="32" r="4" fill="#2F3033"/><path d="M70 16 L78 2 L88 18Z" fill="#F783AC" stroke="#862E4C" stroke-width="3"/><path d="M18 44 Q4 40 10 30" stroke="#862E4C" stroke-width="4" fill="none"/>')


def bug():
    return _s(44, 34, '<path d="M10 26 l-6 6 M22 28 v6 M34 26 l6 6" stroke="#2F3033" stroke-width="3"/><path d="M4 26 Q6 4 22 4 Q38 4 40 26Z" fill="#E03131" stroke="#2F3033" stroke-width="2.5"/><path d="M22 4 V26" stroke="#2F3033" stroke-width="2"/><circle cx="14" cy="16" r="3" fill="#2F3033"/><circle cx="30" cy="16" r="3" fill="#2F3033"/>')


def umbrella(open_=True):
    if open_:
        return _s(100, 100, '<path d="M50 46 V84 q0 12 12 10" stroke="#5C3B1E" stroke-width="5" fill="none"/><path d="M4 48 Q10 6 50 6 Q90 6 96 48 Q84 38 73 48 Q62 38 50 48 Q38 38 27 48 Q16 38 4 48Z" fill="#7048E8" stroke="#2F3033" stroke-width="3"/>')
    return _s(100, 100, '<path d="M50 80 v8 q0 8 8 7" stroke="#5C3B1E" stroke-width="5" fill="none"/><path d="M50 8 Q62 50 54 82 H46 Q38 50 50 8Z" fill="#7048E8" stroke="#2F3033" stroke-width="3"/>')


# ---- тло 480 × 360 ----
def _bg(b, base):
    return W.format(w=480, h=360, b=f'<rect width="480" height="360" fill="{base}"/>{b}')


def _dots(n, col="#fff", h=360):
    return "".join(f'<circle cx="{(i * 97 + 31) % 480}" cy="{(i * 61 + 17) % h}" r="{1 + i % 3 * .6}" fill="{col}"/>' for i in range(n))


BG = {
    "космос": _bg(_dots(70) + '<circle cx="410" cy="70" r="34" fill="#F2C38F"/><ellipse cx="410" cy="72" rx="56" ry="10" fill="none" stroke="#FBE8D3" stroke-width="5"/>'
                  '<circle cx="60" cy="330" r="80" fill="#4DABF7"/><path d="M10 300 q30 -30 60 -4 q20 20 50 0" stroke="#69DB7C" stroke-width="16" fill="none"/>', "#141B34"),
    "море": _bg('<rect y="0" width="480" height="60" fill="#74C0FC"/><path d="M0 330 q60 -24 120 0 t120 0 t120 0 t120 0 V360 H0Z" fill="#E9C46A"/>'
                '<path d="M60 336 q-14 -40 4 -70 q14 -24 0 -50 M76 336 q12 -34 -2 -60 M420 336 q14 -50 -2 -80 M404 336 q-10 -26 2 -50" stroke="#2B8A3E" stroke-width="8" fill="none" stroke-linecap="round"/>'
                + "".join(f'<circle cx="{120 + i * 57}" cy="{250 - i * 23}" r="{4 + i % 3}" fill="none" stroke="#D0EBFF" stroke-width="2"/>' for i in range(6)), "#339AF0"),
    "галявина": _bg('<circle cx="70" cy="64" r="32" fill="#FFD43B"/><path d="M280 70 a22 22 0 0 1 42 -8 a18 18 0 0 1 26 18 h-72 a14 14 0 0 1 4 -10Z" fill="#fff"/>'
                    '<rect y="250" width="480" height="110" fill="#8CE99A"/><path d="M0 250 Q120 200 240 250 T480 250 V262 H0Z" fill="#69DB7C"/>'
                    '<rect x="408" y="190" width="16" height="74" fill="#8A5A2B"/><circle cx="416" cy="168" r="42" fill="#37B24D"/>', "#C5E8FF"),
    "сцена": _bg('<path d="M0 270 H480 V360 H0Z" fill="#8A5A2B"/><path d="M0 0 Q40 150 0 280Z M0 0 H70 Q50 160 26 280 H0Z" fill="#C92A2A"/><path d="M480 0 H410 Q430 160 454 280 H480Z" fill="#C92A2A"/>'
                 '<path d="M170 0 L90 270 H250Z M310 0 L230 270 H390Z" fill="#FFF3BF" opacity=".28"/><path d="M0 0 H480 V26 Q440 48 400 26 T320 26 T240 26 T160 26 T80 26 T0 26Z" fill="#E03131"/>', "#4C3A6E"),
    "кімната": _bg('<rect y="250" width="480" height="110" fill="#D9A05B"/><rect x="290" y="50" width="130" height="100" fill="#A5D8FF" stroke="#fff" stroke-width="8"/><path d="M355 50 V150 M290 100 H420" stroke="#fff" stroke-width="6"/>'
                   '<rect x="40" y="70" width="90" height="70" fill="#FFF3BF" stroke="#8A5A2B" stroke-width="6"/><path d="M52 128 L80 92 L98 112 L108 100 L120 128Z" fill="#69DB7C"/>', "#FBE8D3"),
    "місто": _bg('<rect y="270" width="480" height="90" fill="#495057"/><path d="M0 315 H480" stroke="#FFE066" stroke-width="6" stroke-dasharray="36 24"/>'
                 + "".join(f'<rect x="{x}" y="{270 - h}" width="{w}" height="{h}" fill="{c}"/>' + "".join(f'<rect x="{x + 10 + i * 22}" y="{280 - h + j * 28}" width="11" height="14" fill="#FFF3BF"/>'
                           for i in range(int((w - 12) / 22)) for j in range(int((h - 20) / 28)))
                           for x, w, h, c in [(10, 80, 150, "#748FFC"), (100, 64, 200, "#4C6EF5"), (174, 90, 120, "#748FFC"), (276, 70, 220, "#5C7CFA"), (356, 110, 160, "#4C6EF5")]), "#D0EBFF"),
    "зима": _bg('<rect y="250" width="480" height="110" fill="#F8F9FA"/><path d="M0 250 Q120 210 240 250 T480 246 V270 H0Z" fill="#fff"/>'
                '<path d="M400 250 l-40 0 l24 -34 h-14 l24 -34 h-12 l28 -44 l28 44 h-12 l24 34 h-14 l24 34Z" fill="#2B8A3E"/>' + _dots(60, "#fff", 250), "#8DB6E8"),
    "темне": _bg("", "#1B2A41"),
}


def maze():
    """Лабіринт: чорні стіни на світлому, зелений фініш."""
    walls = [(0, 0, 480, 14), (0, 346, 480, 14), (0, 0, 14, 360), (466, 0, 14, 360),
             (96, 0, 14, 250), (192, 110, 14, 250), (288, 0, 14, 250), (384, 110, 14, 250)]
    return _bg("".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#1B2A41"/>' for x, y, w, h in walls)
               + '<rect x="402" y="292" width="60" height="50" fill="#40C057"/>', "#FFF9DB")


def one(name, art):
    """Один образ → список образів спрайта."""
    return [(name, *art)]


def many(prefix, arts):
    return [(f"{prefix}{i}", *a) for i, a in enumerate(arts, 1)]
