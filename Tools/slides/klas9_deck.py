"""Каркас колод 9 класу (теми 5 «Інформаційна безпека» і 6 «Бази даних», SQL): ті самі «умова → умова + розв’язок»,
«Запишіть у зошит», «Без світла», рівні, рубрика (сума 12), що й у scratch_deck, але праворуч — будь-що (draw).

    d = NDeck("ІІ-21", "Бази даних. Перший SELECT")
    d.umova("Назва", кроки, lambda s, x, y, w: s.sql(x, y, w, 300, "SELECT …"), notes=…, file=…, star=…)
    d.rozv(…)
Слайд: s.sql(x, y, w, h, текст) — код SQL з підсвіткою; s.res(x, y, w, рядки) — таблиця-результат;
s.pic(x, y, w, png) — знімок у рамці; s.qa(x, y, w, [(питання, відповідь)]) — рядки, відповідь з’являється по кліку."""
import html
import os
import re
import shutil

from deck import Slide, REPO, INK, INK2, DARK_BG, PAPER, MONO, fit, esc, c, data_uri  # noqa: F401
from scratch_deck import SDeck, cards3, flow  # noqa: F401
import gdocs  # noqa: F401  — s.gshot, s.gsteps

KW = ("SELECT FROM WHERE AND OR NOT ORDER BY GROUP HAVING LIMIT OFFSET JOIN LEFT ON AS INSERT INTO VALUES UPDATE SET DELETE CREATE "
      "TABLE DROP ALTER ADD COLUMN PRIMARY KEY NULL IS IN BETWEEN LIKE DISTINCT DESC ASC DEFAULT REFERENCES CHECK INTEGER TEXT "
      "REAL DATE COUNT SUM AVG MIN MAX ROUND").split()
_TOK = re.compile(r"(--[^\n]*)|('[^'\n]*')|(\b\d+(?:\.\d+)?\b)|(\b[A-Z]+\b)|(___+|…)")


def hl(sql):
    """SQL → HTML з підсвіткою (для темного тла)."""
    out, i = [], 0
    for m in _TOK.finditer(sql):
        out.append(html.escape(sql[i:m.start()], quote=False))
        t = html.escape(m.group(0), quote=False)
        if m.group(1):
            t = f'<span style="color:#9AA3AF">{t}</span>'
        elif m.group(2):
            t = f'<span style="color:#A8E0A0">{t}</span>'
        elif m.group(3):
            t = f'<span style="color:#FFC78A">{t}</span>'
        elif m.group(4) and m.group(0) in KW:
            t = f'<span style="color:#8FC1FF;font-weight:700">{t}</span>'
        elif m.group(5):
            t = f'<span style="color:#FFB067;font-weight:700">{t}</span>'
        out.append(t)
        i = m.end()
    out.append(html.escape(sql[i:], quote=False))
    return "".join(out)


def _sql(self, x, y, w, h, text, size=30, label=None, valign="center", lh=1.5):
    """Темне вікно з SQL. Шрифт сам зменшується, щоб рядки влізли в ширину й висоту."""
    self.box(x, y, w, h, "screen")
    top = 46 if label else 0
    n = text.count("\n") + 1
    size = min(fit(text, w - 72, size), int((h - 44 - top) / (n * lh)))
    if size < 22:
        print(f"  ! дрібний SQL ({size}) на слайді «{self.label}»")
    if label:
        self.text(x + 36, y + 16, w - 72, 36, label, size=22, weight=700, color="#9AA3AF", extra=";letter-spacing:2px")
    self.add(f'<div style="position:absolute;left:{x + 36}px;top:{y + 22 + top}px;width:{w - 72}px;height:{h - 44 - top}px;display:flex;'
             f'flex-direction:column;justify-content:{valign}"><p style="font-family:{MONO};font-size:{size}px;line-height:{lh};'
             f'color:{PAPER};white-space:pre">{hl(text)}</p></div>')
    return size


def _fmt(v):
    if v is None:
        return '<span style="color:#9AA3AF">NULL</span>'
    if isinstance(v, float):
        return ("%.10g" % v).replace(".", ".")
    return html.escape(str(v), quote=False)


def _res(self, x, y, w, rows, size=28, row_h=None, maxr=None, label=None, count=True, full=False):
    """Результат запиту: rows[0] — назви стовпців. Ширина стовпців — за вмістом; w — найбільша ширина. Повертає y низу."""
    head, body = rows[0], rows[1:]
    total = len(body)
    cut = maxr and total > maxr
    if cut:
        body = body[:maxr]
    if label:
        self.text(x, y, w, 36, label, size=22, weight=700, color=INK2, extra=";letter-spacing:2px")
        y += 40
    cw = [max([len(str(head[i])) * 1.06] + [len("NULL" if r[i] is None else str(r[i])) for r in body]) for i in range(len(head))]
    while True:
        px = [v * size * 0.60 + 36 for v in cw]
        if sum(px) <= w or size <= 15:
            break
        size -= 1
    if size < 21:
        print(f"  ! дрібна таблиця ({size}) на слайді «{self.label}»")
    if full:
        k = w / sum(px)
        px = [p * k for p in px]
    row_h = row_h or int(size * 1.72)
    num = [all(isinstance(r[i], (int, float)) or r[i] is None for r in body) and bool(body) for i in range(len(head))]
    W = sum(px)
    out = [f'<div style="position:absolute;left:{x}px;top:{y}px;width:{W + 4:.0f}px;border:2px solid {DARK_BG};border-radius:10px;'
           f'overflow:hidden;background:#fff;box-shadow:0 8px 24px rgba(30,40,60,0.14)">']
    for k, r in enumerate([head] + body):
        bg = "#DCE9FA" if k == 0 else ("#FFFFFF" if k % 2 else "#F4F6FA")
        out.append(f'<div style="display:flex;flex-direction:row;background:{bg};border-top:{0 if k == 0 else 1}px solid #C9D1DC">')
        for i, v in enumerate(r):
            out.append(f'<p style="flex:none;width:{px[i]:.0f}px;box-sizing:border-box;padding:0px 16px;font-size:{size}px;line-height:{row_h}px;'
                       f'height:{row_h}px;white-space:nowrap;overflow:hidden;color:{INK};font-weight:{700 if k == 0 else 400};'
                       f'text-align:{"right" if num[i] and k else "left"}">{_fmt(v)}</p>')
        out.append("</div>")
    out.append("</div>")
    self.add("".join(out))
    yb = y + row_h * (len(body) + 1) + 6
    if count:
        t = rows_word(total)
        self.text(x, yb + 4, w, 36, ("… " if cut else "") + "усього " + t, size=22, color=INK2)
        yb += 38
    return yb


def rows_word(n):
    q = "рядків" if 11 <= n % 100 <= 14 or n % 10 in (0, 5, 6, 7, 8, 9) else ("рядок" if n % 10 == 1 else "рядки")
    return f"{n} {q}"


def _pic(self, x, y, w, png, label=None, h=None, radius=14):
    from PIL import Image
    if label:
        self.text(x, y, w, 40, label, size=24, weight=700, color=INK2, extra=";letter-spacing:2px")
        y += 42
    im = Image.open(png)
    k = w / im.width
    if h and im.height * k > h:
        k = h / im.height
    W, H = im.width * k, im.height * k
    x += (w - W) / 2
    self.add(f'<img alt="" src="{data_uri(png)}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{W:.0f}px;height:{H:.0f}px;'
             f'display:block;border:3px solid {DARK_BG};border-radius:{radius}px;box-sizing:border-box;box-shadow:0 12px 32px rgba(30,40,60,0.2)">')
    return y + H


def _qa(self, x, y, w, rows, qw=None, h=96, gap=16, size=32, click=True, kind="light"):
    """Рядки «питання — відповідь»; відповіді з’являються по кліку."""
    qw = qw or int(w * .6)
    for q, a in rows:
        self.box(x, y, qw, h, kind)
        self.text(x + 28, y, qw - 56, h, q, size=size, valign="center", lh=1.2)
        if a is not None:
            if click:
                with self.frame():
                    self.card(x + qw + 20, y, w - qw - 20, h, None, a, kind="orange", body_size=size, pad=24)
            else:
                self.card(x + qw + 20, y, w - qw - 20, h, None, a, kind="orange", body_size=size, pad=24)
        y += h + gap
    return y


Slide.sql, Slide.res, Slide.pic, Slide.qa = _sql, _res, _pic, _qa


class NDeck(SDeck):
    def __init__(self, num, title, topic=None, klas=9):
        super().__init__(klas, num, title, topic)

    def attach(self, name, src=None, data=None):
        """Покласти файл у «Додатки/<урок>/»: копія src або вміст data."""
        os.makedirs(self.add_dir, exist_ok=True)
        p = os.path.join(self.add_dir, name)
        if src:
            shutil.copy(src, p)
        else:
            open(p, "wb" if isinstance(data, bytes) else "w", **({} if isinstance(data, bytes) else {"encoding": "utf-8"})).write(data)
        self.files.append(name)
        return p

    def cover(self, big, line1, draw, notes, size=170):
        s = self.title(big, "", "", big_size=size, big_top=700, text_left=1060, text_top=800, notes=notes)
        s.raw(f'<div style="position:absolute;left:1060px;top:800px;width:732px;display:flex;flex-direction:column;gap:12px">'
              f'<p style="font-size:46px;font-weight:600;line-height:1.15;color:{INK}">{line1}</p>'
              f'<p style="font-size:26px;line-height:1.35;color:{INK2}">Урок {self.num} · {self.klas} клас</p></div>')
        draw(s)
        return s

    def umova(self, label, steps, draw=None, notes="", minutes=8, file=None, star=None, lw=760, size=32, gap=18, where=None):
        s = self.now(label, notes=notes, minutes=minutes, title_size=54)
        s.steps(steps, x=128, y=212, w=lw if draw else 1664, size=size, gap=gap)
        if draw:
            draw(s, 128 + lw + 50, 212, 1664 - lw - 50)
        self._foot(s, file, star, lw if draw else 1664)
        return s

    def rozv(self, label, steps, draw, notes="", lw=560, size=28, where="Умова + розв’язок", gap=14):
        s = self.slide(label, notes, blobs=0)
        s.h2(label, size=50, top=104)
        s.pill(where)
        if steps:
            s.steps(steps, x=128, y=212, w=lw, size=size, gap=gap)
            draw(s, 128 + lw + 50, 212, 1664 - lw - 50)
        else:
            draw(s, 128, 212, 1664)
        return s


def _qsql(self, x, y, w, rows, h=None, aw=300, size=28, gap=14, bottom=1000, click=False):
    """Розв’язки-запити стовпчиком: rows = [(sql, відповідь)] — темна смужка з кодом і плашка «що вийшло»."""
    tot = bottom - y - gap * (len(rows) - 1)
    ln = [q.count("\n") + 1.7 for q, _ in rows]
    for (q, a), k in zip(rows, ln):
        hh = h or min(tot * k / sum(ln), 62 + (k - .7) * size * 1.5)
        self.sql(x, y, w - (aw + 16 if a is not None else 0), int(hh), q, size=size)
        if a is not None:
            self.card(x + w - aw, y, aw, int(hh), None, a, kind="orange", body_size=26, pad=20)
        y += hh + gap
    return y


Slide.qsql = _qsql
