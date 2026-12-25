"""7 клас, розділ «Комп’ютерна анімація»: піксельні малюнки й GIF, намальовані самостійно (без чужих авторських прав)."""
import math
import os

from PIL import Image, ImageDraw

from deck import SHOT_CACHE

A = os.path.join(SHOT_CACHE, "anim7")
os.makedirs(A, exist_ok=True)


def gif(frames, name, fps=8, k=1, bg=None, webp=False):
    """Список кадрів → GIF (k — збільшення без розмиття)."""
    p = os.path.join(A, name + (".webp" if webp else ".gif"))
    fr = []
    for f in frames:
        f = f.convert("RGBA").resize((f.width * k, f.height * k), Image.NEAREST)
        if bg:
            b = Image.new("RGBA", f.size, bg)
            b.alpha_composite(f)
            f = b
        fr.append(f)
    if webp:
        fr[0].save(p, save_all=True, append_images=fr[1:], duration=int(1000 / fps), loop=0, quality=80)
        return p
    pal = [f.convert("RGB").quantize(160, method=1, dither=0) if bg else f for f in fr]
    pal[0].save(p, save_all=True, append_images=pal[1:], duration=int(1000 / fps), loop=0, disposal=2)
    return p


def pix(rows, pal):
    """Піксельний малюнок рядками символів: '.' — прозоро."""
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        assert len(r) == len(rows[0]), (y, r)
        for x, ch in enumerate(r):
            if ch != ".":
                im.putpixel((x, y), tuple(int(pal[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im


HP = {"k": "#4A0F1A", "r": "#E0263C", "l": "#FF8A95", "d": "#A81428"}
HEART = ["................", "..kkkk....kkkk..", ".krrrrk..krrrrk.", "krllrrrkkrrrrrdk", "krlrrrrrrrrrrrdk", "krrrrrrrrrrrrrdk", "krrrrrrrrrrrrrdk", ".krrrrrrrrrrrdk.",
         "..krrrrrrrrrdk..", "...krrrrrrrdk...", "....krrrrrdk....", ".....krrrdk.....", "......krdk......", ".......kk.......", "................", "................"]


def scaled(im, w, h, ox=None, oy=None, size=None):
    size = size or im.size
    o = Image.new("RGBA", size)
    s = im.resize((w, h), Image.NEAREST)
    o.paste(s, ((size[0] - w) // 2 if ox is None else ox, (size[1] - h) // 2 if oy is None else oy))
    return o


def heart():
    """Чотири кадри: велике, середнє, маленьке, середнє — кожне з власним рівним контуром."""
    full = [[ch != "." for ch in r] for r in HEART]

    def one(n):
        im = Image.new("RGBA", (16, 16))
        o = (16 - n) // 2
        on = lambda x, y: 0 <= x < n and 0 <= y < n and full[min(15, int((y + .5) * 16 / n))][int((min(x, n - 1 - x) + .5) * 16 / n)]
        edge = lambda x, y: on(x, y) and not all(on(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for y in range(n):
            for x in range(n):
                if on(x, y):
                    c = "k" if edge(x, y) else ("d" if edge(x + 1, y) and x > n / 2 else "r")
                    im.putpixel((x + o, y + o), tuple(int(HP[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        q = max(2, round(n * .19))
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            im.putpixel((o + q + dx, o + q + dy), (255, 138, 149, 255))
        return im
    a, b, c = one(16), one(14), one(12)
    return [a, b, c, b]


def ball(n=8, size=32, squash=True):
    """М’яч стрибає: 8 кадрів, унизу сплющується, у русі витягується."""
    out = []
    for i in range(n):
        t = i / n
        y = abs(math.cos(math.pi * t)) ** 0.9        # 1 — угорі, 0 — на землі
        r = 5
        sx, sy = (1, 1)
        if squash:
            sx, sy = (1.45, .6) if y < .15 else ((.85, 1.15) if .15 < y < .85 else (1, 1))
        im = Image.new("RGBA", (size, size))
        d = ImageDraw.Draw(im)
        cy = size - 3 - r * sy - y * (size - 14)
        d.ellipse((size / 2 - 6 * (1.2 - y * .6), size - 3, size / 2 + 6 * (1.2 - y * .6), size - 1), fill="#8FA3B8")
        d.ellipse((size / 2 - r * sx, cy - r * sy, size / 2 + r * sx, cy + r * sy), fill="#E8672C", outline="#5A2410")
        d.point((size / 2 - 2, cy - 2), fill="#FFD9B0")
        out.append(im)
    return out


def big_ball(fps, sec=2.0, w=420, h=300):
    """Плавний м’яч для порівняння частоти кадрів."""
    n = max(2, int(fps * sec))
    fr = []
    for i in range(n):
        t = i / n * 2
        im = Image.new("RGB", (w * 2, h * 2), "#EAF1F9")
        d = ImageDraw.Draw(im)
        d.rectangle((0, h * 2 - 60, w * 2, h * 2), fill="#BFD0E0")
        x = 70 + (w * 2 - 140) * (1 - abs(1 - t))
        y = h * 2 - 100 - 360 * abs(math.sin(math.pi * t * 2))
        d.ellipse((x - 42, y - 42, x + 42, y + 42), fill="#E8672C", outline="#5A2410", width=6)
        fr.append(im.resize((w, h), Image.LANCZOS))
    return fr


def lerp_poly(a, b, t):
    return [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for (x0, y0), (x1, y1) in zip(a, b)]


def ring(kind, n=120, r=90, cx=110, cy=110):
    """Контур із n точок: коло, квадрат, зірка, серце — однакова кількість точок, тому їх можна морфити."""
    P = []
    for i in range(n):
        a = -math.pi / 2 + 2 * math.pi * i / n
        if kind == "circle":
            q = r
        elif kind == "square":
            q = r * .86 / max(abs(math.cos(a)), abs(math.sin(a)))
        elif kind == "star":
            u = (i / n * 10) % 2
            u = u if u <= 1 else 2 - u
            q = r * 1.1 * (1 - .55 * u)
        elif kind == "heart":
            s = a + math.pi / 2
            P.append((cx + r * .062 * 16 * math.sin(s) ** 3, cy - r * .062 * (13 * math.cos(s) - 5 * math.cos(2 * s) - 2 * math.cos(3 * s) - math.cos(4 * s))))
            continue
        P.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return P


def morph(a, b, n=12, ca=(47, 111, 183), cb=(224, 38, 60), size=220, back=True, dots=False):
    A_, B_ = ring(a), ring(b)
    fr = []
    ts = [i / (n - 1) for i in range(n)]
    for t in ts:
        e = t * t * (3 - 2 * t)
        im = Image.new("RGB", (size * 2, size * 2), "#F4F7FB")
        d = ImageDraw.Draw(im)
        p = [(x * 2, y * 2) for x, y in lerp_poly(A_, B_, e)]
        d.polygon(p, fill=tuple(int(u + (v - u) * e) for u, v in zip(ca, cb)), outline="#2F3033")
        d.line(p + [p[0]], fill="#2F3033", width=7, joint="curve")
        if dots:
            for q in p[::12]:
                d.ellipse((q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9), fill="#F2711C", outline="#fff", width=3)
        fr.append(im.resize((size, size), Image.LANCZOS))
    return fr + ([fr[-1]] * 4 + fr[::-1] + [fr[0]] * 4 if back else [])


def still(im, name, k=1):
    p = os.path.join(A, name + ".png")
    im.convert("RGBA").resize((im.width * k, im.height * k), Image.NEAREST).save(p)
    return p
