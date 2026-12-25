"""Типові слайди колод Scratch (5–6 клас): блоки, сцена, «умова → умова + розв’язок», зошит, рівні, «без світла»."""
import os

from deck import Deck, Slide, REPO, INK, INK2, ORANGE, BLUE, DARK_BG, PAPER, data_uri
import scratch_sk as K

CAT_COL = {"Рух": "#4C97FF", "Вигляд": "#9966FF", "Звук": "#CF63CF", "Події": "#FFBF00", "Керування": "#FFAB19",
           "Датчики": "#5CB1D6", "Оператори": "#59C059", "Змінні": "#FF8C1A", "Олівець": "#0FBD8C"}


def _img(self, x, y, w, h, png, extra=""):
    self.add(f'<img alt="" src="{data_uri(png)}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;'
             f'height:{h:.0f}px;display:block;{extra}">')


def _blocks(self, x, y, text, w=800, h=780, k=1.0, align="left", valign="top"):
    """Скрипт справжніми блоками, вписаний у прямокутник w × h (не більше масштабу k). Повертає (ширина, висота)."""
    png, bw, bh = K.blocks_png(text)
    q = min(k, w / bw, h / bh)
    px = x + (w - bw * q) / 2 if align == "center" else x
    py = y + (h - bh * q) / 2 if valign == "center" else y
    self.min_blocks = min(getattr(self, "min_blocks", 9), q)
    if q < 0.95:
        print(f"  ! дрібні блоки ({q:.2f}) на слайді «{self.label}»")
    _img(self, px, py, bw * q, bh * q, png)
    return bw * q, bh * q


def _stage(self, x, y, w, png, label=None):
    """Сцена Scratch у рамці; label — підпис над нею."""
    if label:
        self.text(x, y, w, 40, label, size=24, weight=700, color=self.ink2, extra=";letter-spacing:2px")
        y += 42
    h = w * 3 / 4
    _img(self, x, y, w, h, png, f"border:3px solid {DARK_BG};border-radius:14px;box-sizing:border-box;"
                                "box-shadow:0 12px 32px rgba(30,40,60,0.2);background:#fff")
    return y + h


def _shot(self, x, y, w, png, crop=None):
    """Шматок знімка редактора: crop = (x0, y0, x1, y1) у точках 1366 × 768. Повертає (x, y, масштаб)."""
    from PIL import Image
    im = Image.open(png).convert("RGB")
    crop = crop or (0, 0, 1366, 768)
    S = K.SCALE
    im = im.crop(tuple(int(c * S) for c in crop))
    out = png[:-4] + "_%d_%d_%d_%d.png" % tuple(crop)
    im.save(out)
    k = w / (crop[2] - crop[0])
    h = (crop[3] - crop[1]) * k
    _img(self, x, y, w, h, out, f"border:3px solid {DARK_BG};border-radius:14px;box-sizing:border-box;"
                                "box-shadow:0 12px 32px rgba(30,40,60,0.2)")
    return x - crop[0] * k, y - crop[1] * k, k


def _marks(self, o, items, num=True):
    """Помаранчеві рамки з номерами поверх знімка: items = [(x0, y0, x1, y1[, сторона])] у точках редактора."""
    ox, oy, k = o
    for i, it in enumerate(items, 1):
        x0, y0, x1, y1 = [v for v in it[:4]]
        side = it[4] if len(it) > 4 else "tl"
        X, Y, W, H = ox + x0 * k, oy + y0 * k, (x1 - x0) * k, (y1 - y0) * k
        self.add(f'<div style="position:absolute;left:{X:.0f}px;top:{Y:.0f}px;width:{W:.0f}px;height:{H:.0f}px;'
                 f'border:5px solid #F2711C;border-radius:12px;box-sizing:border-box"></div>')
        if num:
            cx = {"tl": X, "tr": X + W, "bl": X, "br": X + W, "c": X + W / 2, "l": X - 22, "r": X + W + 22}[side]
            cy = {"tl": Y, "tr": Y, "bl": Y + H, "br": Y + H, "c": Y + H / 2, "l": Y + H / 2, "r": Y + H / 2}[side]
            self.add(f'<div style="position:absolute;left:{cx - 24:.0f}px;top:{cy - 24:.0f}px;width:48px;height:48px;'
                     f'border-radius:50%;background:#F2711C;border:3px solid #fff;box-sizing:border-box;display:flex;'
                     f'align-items:center;justify-content:center"><p style="font-size:26px;font-weight:800;color:#fff;'
                     f'line-height:1">{i}</p></div>')


def cat(name):
    """Назва категорії блоків кольоровою плашкою просто в тексті."""
    return (f'<span style="background:{CAT_COL[name]};color:#fff;font-weight:700;border-radius:10px;padding:1px 12px;'
            f'white-space:nowrap">{name}</span>')


Slide.img, Slide.blocks, Slide.stage, Slide.editor, Slide.marks = _img, _blocks, _stage, _shot, _marks


_h2 = Slide.h2


def h2(self, text, size=76, width=1664, **k):
    """Заголовок в один рядок: довгий сам стає дрібнішим."""
    import re
    n = len(re.sub("<[^>]+>", "", text))
    _h2(self, text, size=min(size, int(width / (0.535 * max(1, n)))), width=width, **k)


Slide.h2 = h2


class SDeck(Deck):
    """Колода Scratch: klas 5/6, код уроку «ІІ-08», назва файлу й тема."""

    def __init__(self, klas, num, title, topic=None):
        super().__init__(f"{title}. {klas} клас", kind="info", topic=topic or title)
        self.klas, self.num, self.short = klas, num, title
        self.fname = f"Урок {num}. {title}"
        self.add_dir = os.path.join(REPO, "Презентації уроків", f"{klas} клас", "Додатки", self.fname)
        self.files = []

    # --- файли .sb3 ---
    def sb3(self, project, name):
        project.save(os.path.join(self.add_dir, name + ".sb3"))
        self.files.append(name + ".sb3")
        return name + ".sb3"

    def done(self):
        p = self.save(os.path.join(REPO, "Презентації уроків", f"{self.klas} клас", self.fname + ".html"))
        print(f"{self.fname}: {len(self.slides)} слайдів, додатки: {len(self.files)}")
        return p

    # --- слайди ---
    def cover(self, big, line1, stage, notes, size=170, line2=None):
        s = self.title(big, "", "", big_size=size, big_top=700, text_left=1060, text_top=800, notes=notes)
        s.raw(f'<div style="position:absolute;left:1060px;top:770px;width:732px;display:flex;flex-direction:column;gap:12px">'
              f'<p style="font-size:46px;font-weight:600;line-height:1.15;color:{INK}">{line1}</p>'
              f'<p style="font-size:26px;line-height:1.35;color:{INK2}">{line2 or f"Урок {self.num} · {self.klas} клас"}</p></div>')
        s.stage(1060, 170, 732, stage)
        return s

    def zoshyt(self, items, notes="", title="Запишіть у зошит", pic=None, w=None, size=36):
        """Аркуш у клітинку з тим, що діти переписують: [(термін, означення)] або рядки."""
        s = self.slide(title, notes, blobs=1)
        s.h2(title, size=64, top=104)
        s.pill("У зошиті · 4 хв")
        w = w or (1664 if not pic else 1040)
        rows = "".join(
            f'<p style="font-size:{size}px;line-height:44px;margin-bottom:22px;color:#1F3A6E">'
            + (f'<b>{it[0]}</b> — {it[1]}' if isinstance(it, tuple) else it) + "</p>" for it in items)
        s.raw(f'<div style="position:absolute;left:128px;top:206px;width:{w}px;height:794px;background-color:#FDFEFF;'
              f'background-image:linear-gradient(#CFE0F3 1px, transparent 1px),linear-gradient(90deg,#CFE0F3 1px, transparent 1px);'
              f'background-size:44px 44px;border:2px solid {DARK_BG};border-radius:10px;box-sizing:border-box;'
              f'box-shadow:0 10px 30px rgba(30,40,60,0.18)"><div style="position:absolute;left:88px;top:0px;width:3px;'
              f'height:100%;background:#F19A9A"></div><div style="padding:40px 44px 0px 120px">{rows}</div></div>')
        if pic:
            pic(s, 128 + w + 40, 206, 1664 - w - 40, 794)
        return s

    def umova(self, label, steps, stage=None, notes="", minutes=6, give=None, give_label="ЗНАДОБЛЯТЬСЯ БЛОКИ", file=None,
              stage_label="МАЄ ВИЙТИ", size=34, star=None, sw=700):
        """Слайд «лише умова»: кроки ліворуч, праворуч сцена-результат і, за потреби, дані (блоки без порядку)."""
        s = self.now(label, notes=notes, minutes=minutes, title_size=54)
        lw = 1664 - sw - 60
        s.steps(steps, x=128, y=212, w=lw, size=size, gap=18)
        y = 212
        x = 1792 - sw
        if stage:
            y = s.stage(x, y, sw, stage, stage_label) + 24
        if give:
            s.text(x, y, sw, 40, give_label, size=24, weight=700, color=INK2, extra=";letter-spacing:2px")
            s.blocks(x, y + 40, give, w=sw, h=1010 - y - 40, k=1.15)
        self._foot(s, file, star, lw)
        return s

    def _foot(self, s, file, star, w):
        y = 1000
        if star:
            y -= 104
            s.card(128, y, w, 96, None, "⭐ " + star, kind="orange", body_size=26, pad=24)
            y -= 14
        if file:
            y -= 66
            s.card(128, y, w, 58, None, "Відкрийте файл: <b>" + file + "</b>", kind="blue",
                   body_size=min(25, int((w - 48) / (0.6 * (len(file) + 15)))), pad=24)

    def rozv(self, label, steps, scripts, stage=None, notes="", size=25, lw=560, sw=None, cols=None, where="Умова + розв’язок", bk=1.5):
        """«Умова + розв’язок»: коротка умова й сцена ліворуч, справжні блоки праворуч.
        scripts = [(ім'я спрайта або None, текст)] — кожен у своїй колонці (кілька скриптів розділяє порожній рядок)."""
        s = self.slide(label, notes, blobs=0)
        s.h2(label, size=50, top=104)
        s.pill(where)
        s.steps(steps, x=128, y=206, w=lw, size=size, gap=12)
        if stage:
            sw = sw or min(lw, 480)
            s.stage(128, 1000 - sw * 3 / 4 - 42, sw, stage, "МАЄ ВИЙТИ")
        x0, W = 128 + lw + 44, 1664 - lw - 44
        s.box(x0, 206, W, 794, "light", radius=24)
        n = len(scripts)
        cols = cols or [1 / n] * n
        x = x0 + 24
        usable = W - 48 - 24 * (n - 1)
        for (name, text), c in zip(scripts, cols):
            w = usable * c
            y = 226
            if name:
                s.text(x, y, w, 40, name, size=26, weight=700, color=INK2)
                y += 44
            s.blocks(x, y, text, w=w, h=984 - y, k=bk)
            x += w + 24
        return s

    def rubric(self, rows, notes="", total=12, **k):
        assert sum(r[2] for r in rows) == total, f"{self.fname}: бали в сумі не {total}"
        return super().rubric(rows, notes=notes, total=total, **k)

    def paper(self, label, steps, notes="", minutes=6, where=None, size=31, w=1664):
        s = self.slide(label, notes, blobs=3)
        s.h2(label, size=54, top=104)
        s.pill(where or f"У зошиті · {minutes} хв")
        if steps:
            s.steps(steps, x=128, y=212, w=w, size=size, gap=18)
        return s


def cards3(s, items, y=250, h=560, kinds=("light", "blue", "orange"), title_size=38, body_size=30, x=128, w=1664, gap=32):
    n = len(items)
    cw = (w - gap * (n - 1)) / n
    for i, (t, b) in enumerate(items):
        s.card(int(x + i * (cw + gap)), y, int(cw), h, t, b, kind=kinds[i % len(kinds)], title_size=title_size,
               body_size=body_size, valign="flex-start")


def flow(s, x, y, nodes, w=420, h=84, gap=44, size=26):
    """Проста вертикальна блок-схема: nodes = [("start"|"io"|"do"|"if", текст)]. Для "if" — третім текст гілки «Ні» (праворуч),
    четвертим — гілки «Так» (донизу); без четвертого гілка «Так» одразу йде далі.
    Повертає y низу."""
    parts = []
    cy = y
    cx = x + w / 2
    n = len(nodes)
    for i, nd in enumerate(nodes):
        kind, t = nd[0], nd[1]
        hh = h if kind != "if" else h * 1.5
        st = 'stroke="#2F3033" stroke-width="3"'
        if kind == "start":
            parts.append(f'<rect x="{x + w * .14}" y="{cy}" width="{w * .72}" height="{hh}" rx="{hh / 2}" fill="#C3E6CB" {st}/>')
        elif kind == "io":
            parts.append(f'<polygon points="{x + 34},{cy} {x + w},{cy} {x + w - 34},{cy + hh} {x},{cy + hh}" fill="#FBE8D3" {st}/>')
        elif kind == "if":
            parts.append(f'<polygon points="{cx},{cy} {x + w},{cy + hh / 2} {cx},{cy + hh} {x},{cy + hh / 2}" fill="#FFF3BF" {st}/>')
            if len(nd) > 2:
                rx = x + w + 90
                parts.append(f'<path d="M{x + w} {cy + hh / 2} H{rx}" {st} fill="none" marker-end="url(#fa)"/>'
                             f'<rect x="{rx}" y="{cy + hh / 2 - h / 2}" width="{w * .82}" height="{h}" rx="8" fill="#DCE9FA" {st}/>')
                _ft.append((rx + 8, cy + hh / 2 - h / 2, w * .82 - 16, h, nd[2]))
                _ft.append((x + w + 8, cy + hh / 2 - 44, 70, 36, "<b>Ні</b>"))
                _ft.append((cx - 92, cy + hh + 4, 80, 36, "<b>Так</b>"))
                if i + 1 < n:  # «Ні»-гілка повертається перед наступним кроком: він спільний для обох доріг
                    back = cy + hh + (gap + 26) * .62 + ((gap + 26 + h) if len(nd) > 3 else 0) - (13 if len(nd) > 3 else 0)
                    parts.append(f'<path d="M{rx + w * .41} {cy + hh / 2 + h / 2} V{back} H{cx + 4}" {st} fill="none" marker-end="url(#fa)"/>')
        else:
            parts.append(f'<rect x="{x}" y="{cy}" width="{w}" height="{hh}" rx="8" fill="#DCE9FA" {st}/>')
        pad = 60 if kind == "if" else (40 if kind == "io" else 12)
        _ft.append((x + pad, cy, w - 2 * pad, hh, t))
        cy += hh
        if kind == "if" and len(nd) > 3:  # четвертий елемент — дія гілки «Так»
            parts.append(f'<path d="M{cx} {cy} V{cy + gap + 23}" {st} marker-end="url(#fa)"/>'
                         f'<rect x="{x}" y="{cy + gap + 26}" width="{w}" height="{h}" rx="8" fill="#DCE9FA" {st}/>')
            _ft.append((x + 12, cy + gap + 26, w - 24, h, nd[3]))
            cy += gap + 26 + h
        if i < n - 1:
            g = gap + (26 if kind == "if" and len(nd) > 2 else 0)
            parts.append(f'<path d="M{cx} {cy} V{cy + g - 3}" {st} marker-end="url(#fa)"/>')
            cy += g
    s.raw('<svg style="position:absolute;left:0px;top:0px;overflow:visible" width="1920" height="1080"><defs>'
          '<marker id="fa" markerWidth="16" markerHeight="14" refX="13" refY="7" orient="auto" markerUnits="userSpaceOnUse">'
          '<path d="M0,0 L16,7 L0,14 z" fill="#2F3033"/></marker></defs>' + "".join(parts) + "</svg>")
    for tx, ty, tw, th, t in _ft:
        s.text(tx, ty, tw, th, t, size=size, align="center", valign="center", lh=1.15, color=INK)
    _ft.clear()
    return cy


_ft = []
