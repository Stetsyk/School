"""Каркас колод 7–8 класу (ІІ семестр): той самий стиль, що й у 5–6 класі (scratch_deck, tablytsi), плюс спільні слайди.

    from k78 import *
    k = K(7, "ІІ-01-02", "Презентації з розгалуженнями")
    k.cover("Квест", "Презентація, у якій обираєш шлях", lambda s: …, "нотатки")
    s = k.th("Заголовок", "нотатки");  s.cols([("Назва", "текст"), …]);  s.btm("висновок")
    k.quiz("Правда чи міф?", [("твердження", "відповідь"), …], "нотатки")
    k.shot("Куди натискати", png, ["крок 1", …], "нотатки")            — скрін із номерами + ті самі кроки
    k.umova(…) → k.rozv(…)   — пара «умова» → «умова + розв’язок» (правило скіла)
    k.zoshyt, k.levels, k.paper, k.rubric, k.done — як у scratch_deck.SDeck
Скріни: Audacity/OpenShot — appshot.py, Krita — kritashot.py, Piskel — piskelshot.py, вебсторінки — webshot() тут."""
import hashlib
import os

from tablytsi import *            # s.sheet, s.bars, s.pie, Book, calc, path_, fx
from tablytsi import TDeck, PAL
from deck import (Slide, REPO, esc, c, INK, INK2, ORANGE, BLUE, DARK_BG, PAPER, MONO, SHOT_CACHE, data_uri)
from scratch_deck import cards3

HAI = "#F2711C"


def _wt(self, x, y, widths, rows, size=28, pad=14, header=True, fills=None, aligns=None, minh=0, head_bg=DARK_BG, bold0=False):
    """Таблиця з переносом рядків: висоту рахує браузер. fills {(рядок, стовпець|None): колір}."""
    out = []
    for r, row in enumerate(rows):
        for ci, v in enumerate(row):
            h = header and r == 0
            bg = head_bg if h else (fills or {}).get((r, ci), (fills or {}).get((r, None), "rgba(248,250,252,0.9)"))
            b = ("" if ci == len(row) - 1 else f"border-right:2px solid {DARK_BG};") + ("" if r == len(rows) - 1 else f"border-bottom:2px solid {DARK_BG};")
            al = (aligns or ["left"] * len(row))[ci]
            out.append(f'<div style="background:{bg};{b}padding:{pad}px 20px;box-sizing:border-box;min-height:{minh}px;display:flex;flex-direction:column;justify-content:center">'
                       f'<p style="font-size:{size}px;line-height:1.25;text-align:{al};color:{PAPER if h else INK};font-weight:{700 if h or (bold0 and ci == 0) else 400}">{v}</p></div>')
    self.add(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{sum(widths) + 4}px;display:grid;grid-template-columns:{" ".join(f"{w}px" for w in widths)};'
             f'border:2px solid {DARK_BG};border-radius:12px;overflow:hidden;box-shadow:0 10px 26px rgba(30,40,60,0.14)">' + "".join(out) + "</div>")


def _pic(self, x, y, w, h, png, border=True, valign="top", align="center", radius=12):
    """Картинка, вписана в прямокутник (без спотворення). Повертає (x, y, w, h) — куди лягла."""
    from PIL import Image
    iw, ih = Image.open(png).size
    q = min(w / iw, h / ih)
    pw, ph = iw * q, ih * q
    px = x + (w - pw) / 2 if align == "center" else x
    py = y + (h - ph) / 2 if valign == "center" else y
    ext = os.path.splitext(png)[1][1:].lower()
    uri = data_uri(png)
    if ext in ("gif", "webp", "jpg", "jpeg"):
        uri = uri.replace("image/png", "image/" + ext.replace("jpg", "jpeg"), 1)
    bd = f"border:3px solid {DARK_BG};box-shadow:0 12px 32px rgba(30,40,60,0.2);" if border else ""
    pix = "image-rendering:pixelated;" if q > 2 else ""
    self.add(f'<img alt="" src="{uri}" style="position:absolute;left:{px:.0f}px;top:{py:.0f}px;width:{pw:.0f}px;height:{ph:.0f}px;display:block;box-sizing:border-box;border-radius:{radius}px;{bd}{pix}">')
    return px, py, pw, ph


def _btm(self, text, y=890, h=110, kind="blue", size=34):
    self.card(128, y, 1664, h, None, text, kind=kind, body_size=size, align="center")


def _cols(self, items, y=230, h=620, x=128, w=1664, gap=28, ts=38, bs=30, kinds=("light", "blue", "orange", "light")):
    """Картки в ряд; перший рядок заголовка може бути емодзі: «🎧|Назва»."""
    n = len(items)
    cw = (w - gap * (n - 1)) / n
    for i, (t, b) in enumerate(items):
        X = int(x + i * (cw + gap))
        self.box(X, y, int(cw), h, kinds[i % len(kinds)])
        em, t = t.split("|") if "|" in t else ("", t)
        top = y + 24
        if em:
            self.text(X + 30, top, int(cw) - 60, 90, em, size=68, lh=1.15)
            top += 92
        body = b if isinstance(b, list) else [b]
        self.add(f'<div style="position:absolute;left:{X + 30}px;top:{top}px;width:{int(cw) - 60}px;display:flex;flex-direction:column;gap:12px">'
                 f'<p style="font-size:{ts}px;font-weight:700;line-height:1.15;color:{INK}">{t}</p>'
                 + "".join(f'<p style="font-size:{bs}px;line-height:1.32;color:{INK2}">{q}</p>' for q in body) + "</div>")


def _arr(self, x0, y0, x1, y1, col=DARK_BG, w=5, dash=False, bend=0):
    mid = f"ar{self.index}_{len(self.parts)}_{int(x0)}_{int(y0)}_{int(x1)}"
    d = f"M{x0} {y0} L{x1} {y1}" if not bend else f"M{x0} {y0} Q{(x0 + x1) / 2 + (y0 - y1) * bend / 300} {(y0 + y1) / 2 + (x1 - x0) * bend / 300} {x1} {y1}"
    self.add(f'<svg style="position:absolute;left:0px;top:0px;overflow:visible" width="1920" height="1080"><defs><marker id="{mid}" markerWidth="26" markerHeight="22" refX="21" refY="11" '
             f'orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L26,11 L0,22 z" fill="{col}"/></marker></defs><path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"'
             f'{" stroke-dasharray=" + chr(34) + "14 10" + chr(34) if dash else ""} marker-end="url(#{mid})"/></svg>')


def _num(self, x, y, n, size=52):
    self.add(f'<div style="position:absolute;left:{x - size / 2:.0f}px;top:{y - size / 2:.0f}px;width:{size}px;height:{size}px;border-radius:50%;background:{HAI};border:3px solid #fff;'
             f'box-sizing:border-box;display:flex;align-items:center;justify-content:center"><p style="font-size:{size * .54:.0f}px;font-weight:800;color:#fff;line-height:1">{n}</p></div>')


def _codebox(self, x, y, w, h, code, label=None, size=26, hl=()):
    """Код із підписом; hl — номери рядків (з 1), які підсвітити."""
    L = code.split("\n")
    t0 = 60 if label else 18
    size = min(size, int((w - 60) / (0.61 * max(len(q) for q in L))), int((h - 14 - t0) / 1.45 / len(L)))
    if size < 20:
        print(f"  ! дрібний код ({size}) на слайді «{self.label}»")
    h = min(h, int(t0 + len(L) * size * 1.45 + 26))          # рамка — по коду, без порожнього низу
    self.box(x, y, w, h, "screen", radius=18)
    top = y + 18
    if label:
        self.text(x + 30, top, w - 60, 34, label, size=22, weight=700, color="#BFC6D0", extra=";letter-spacing:2px")
        top += 42
    lh = size * 1.45
    rows = "".join(f'<p style="font-family:{MONO};font-size:{size}px;line-height:{lh:.1f}px;color:{PAPER};white-space:pre;padding:0px 30px;'
                   f'{"background:rgba(242,113,28,0.35);" if i in hl else ""}">{esc(q) or " "}</p>' for i, q in enumerate(L, 1))
    self.add(f'<div style="position:absolute;left:{x + 2}px;top:{top}px;width:{w - 4}px;display:flex;flex-direction:column">{rows}</div>')
    return y + h


Slide.wt, Slide.pic, Slide.btm, Slide.cols, Slide.arr, Slide.num, Slide.codebox = _wt, _pic, _btm, _cols, _arr, _num, _codebox


class K(TDeck):
    def __init__(self, klas, num, title, topic=None):
        super().__init__(klas, num, title, topic or (title.split(". ", 1)[-1] if len(title) > 42 else title))

    def cover(self, big, line1, draw, notes, size=170):
        return super().cover(big, line1, draw, notes, size=min(size, int(900 / (0.6 * len(big)))))

    def zoshyt(self, items, notes="", **q):
        """Чим менше тексту, тим більші літери: аркуш заповнений і видно з останньої парти."""
        import re
        n = sum(len(re.sub("<[^>]+>", "", " ".join(i) if isinstance(i, tuple) else i)) + 45 for i in items)
        size = q.pop("size", 44 if n < 520 else (40 if n < 680 else 36))
        s = super().zoshyt(items, notes, size=size, **q)
        s.parts[-1] = s.parts[-1].replace("line-height:44px;margin-bottom:22px", f"line-height:{size * 1.24:.0f}px;margin-bottom:{size * .6:.0f}px")
        return s

    def th(self, title, notes="", sub=None, pill=None, dark=False, size=66):
        s = self.slide(title, notes, dark=dark)
        s.h2(title, size=size, top=108, width=1290 if pill else 1664)
        if sub:
            s.sub(sub, top=192, size=33)
        if pill:
            s.pill(pill)
        return s

    def quiz(self, title, qs, notes, sub=None, size=32, lw=980):
        """Твердження ліворуч, відповідь праворуч — по кліку."""
        s = self.th(title, notes, sub or "Голосуємо руками, потім відкриваємо відповідь.")
        n = len(qs)
        h = min(150, (760 - 16 * (n - 1)) // n)
        for i, (q, a) in enumerate(qs):
            y = 256 + i * (h + 16)
            s.card(128, y, lw, h, None, f"<b>{i + 1}.</b> {q}", kind="light", body_size=size)
            with s.frame("pop"):
                s.card(128 + lw + 20, y, 1644 - lw, h, None, a, kind="blue", body_size=size - 3)
        return s

    def shot(self, title, png, steps, notes, lw=560, size=31, h=790, sub=None, where=None):
        """Справжній скрін із номерами + кроки з тими самими номерами."""
        s = self.slide(title, notes, blobs=1)
        s.h2(title, size=54, top=104, width=1290 if where else 1664)
        if where:
            s.pill(where)
        s.steps(steps, x=128, y=216, w=lw, size=size, gap=18)
        if png:
            s.pic(128 + lw + 40, 210, 1664 - lw - 40, h, png)
        return s

    def answers(self, label, rows, widths, notes, size=28, where="У зошиті · відповіді", y=212, header=True, **q):
        s = self.slide(label, notes, blobs=3)
        s.h2(label, size=54, top=104)
        s.pill(where)
        s.wt(128, y, widths, rows, size=size, header=header, **q)
        return s

    def lev(self, L, notes="", notes2="", bottom=None, subs=("до 6 балів", "до 9 балів", "до 12 балів")):
        """Три рівні й одразу слайд «умова + на що дивитися»: L = [(умова (список), готово якщо)] ×3."""
        N = ("Зміни", "Допиши", "Вигадай")
        self.levels([(n, b, t if isinstance(t, list) else [t]) for n, b, (t, _) in zip(N, subs, L)], notes, **({"bottom": bottom} if bottom else {}))
        s = self.th("Рівні — на що дивитися", notes2 or notes, pill="Умова + розв’язок", size=54)
        s.wt(128, 214, [230, 690, 740], [["Рівень", "Умова", "Готово, якщо"]] + [[f"<b>{i + 1}. {n}</b>", "<br/>".join(t if isinstance(t, list) else [t]), g] for i, (n, (t, g)) in enumerate(zip(N, L))], size=32, pad=26)
        return s

    def add_file(self, src, name):
        import shutil
        os.makedirs(self.add_dir, exist_ok=True)
        shutil.copyfile(src, os.path.join(self.add_dir, name))
        self.files.append(name)
        return name

    def add_text(self, txt, name):
        os.makedirs(self.add_dir, exist_ok=True)
        open(os.path.join(self.add_dir, name), "w", encoding="utf-8").write(txt)
        self.files.append(name)
        return name


_br = None


def webshot(html, w=1000, h=640, scale=2, js=None, full=False, hover=None):
    """Справжній вигляд HTML-сторінки в Chrome → PNG (кешується за вмістом)."""
    global _br
    p = os.path.join(SHOT_CACHE, "web-" + hashlib.md5(f"{html}|{w}|{h}|{scale}|{js}|{full}|{hover}".encode()).hexdigest()[:14] + ".png")
    if os.path.exists(p):
        return p
    os.makedirs(SHOT_CACHE, exist_ok=True)
    if _br is None:
        from playwright.sync_api import sync_playwright
        _br = sync_playwright().start().chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = _br.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
    f = p[:-4] + ".html"
    open(f, "w", encoding="utf-8").write(html)
    pg.goto("file://" + f)
    pg.wait_for_timeout(200)
    if js:
        pg.evaluate(js)
        pg.wait_for_timeout(200)
    if hover:
        pg.hover(hover)
        pg.wait_for_timeout(200)
    pg.screenshot(path=p, full_page=full)
    pg.close()
    return p


def browser(s, x, y, w, h, png, url="index.html", title=None):
    """Знімок сторінки в рамці браузера."""
    bar = 52
    s.add(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#fff;border:3px solid {DARK_BG};border-radius:14px;box-sizing:border-box;overflow:hidden;'
          f'box-shadow:0 14px 36px rgba(30,40,60,0.22)"><div style="position:absolute;left:0px;top:0px;width:100%;height:{bar}px;background:#DEE3EA;display:flex;flex-direction:row;align-items:center;gap:9px;padding:0px 16px;box-sizing:border-box">'
          + "".join(f'<div style="width:14px;height:14px;border-radius:50%;background:{q}"></div>' for q in ("#E8857A", "#EFC56E", "#8FC78A"))
          + f'<p style="margin-left:12px;flex:1;background:#fff;border-radius:16px;padding:3px 18px;font-size:20px;color:#444;white-space:nowrap;overflow:hidden">{esc(url)}</p></div>'
          f'<img alt="" src="{data_uri(png)}" style="position:absolute;left:0px;top:{bar}px;width:100%;display:block"></div>')


# ---------------------------------------------------------------- Canva: намальовані сторінки й кнопки
def cpage(s, x, y, w, title, body=None, buttons=(), bg="#FFFFFF", fg="#2F3033", emoji=None, n=None, bs=None, ts=None):
    """Сторінка дизайну 16:9 (намальована): заголовок, емодзі, текст, кнопки [(текст, колір)]. Повертає центри кнопок."""
    h = w * 9 / 16
    q = w / 640
    ts = ts or 40
    plain = not (body or buttons or emoji)
    s.add(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h:.0f}px;background:{bg};border:3px solid {DARK_BG};border-radius:12px;box-sizing:border-box;box-shadow:0 10px 26px rgba(30,40,60,0.2)"></div>')
    top = y + 22 * q
    if emoji:
        s.text(x, int(top), int(w), int(90 * q), emoji, size=int(76 * q), align="center", lh=1.1)
        top += 94 * q
    s.text(int(x + 20 * q), int(y if plain else top), int(w - 40 * q), int(h) if plain else None, title, size=max(19, int(ts * q)), weight=800, color=fg, align="center", lh=1.12,
           valign="center" if plain else "flex-start")
    if body and int((bs or 25) * q) >= 17:   # на мініатюрі дрібний текст не показуємо
        s.text(int(x + 30 * q), int(top + (ts * 1.3 + 14) * q), int(w - 60 * q), None, body, size=max(19, int((bs or 25) * q)), color=fg, align="center", lh=1.25)
    out = []
    if buttons:
        m = len(buttons)
        gap = 16 * q
        bw = (w - 56 * q - gap * (m - 1)) / m
        bh = max(62 * q, 34)
        for i, (t, col) in enumerate(buttons):
            X, Y = x + 28 * q + i * (bw + gap), y + h - bh - 22 * q
            s.add(f'<div style="position:absolute;left:{X:.0f}px;top:{Y:.0f}px;width:{bw:.0f}px;height:{bh:.0f}px;border-radius:{bh / 2:.0f}px;background:{col};display:flex;align-items:center;justify-content:center">'
                  f'<p style="font-size:{max(19, int(23 * q))}px;font-weight:700;color:#fff;line-height:1.0;text-align:center;padding:0px 8px">{t}</p></div>')
            out.append((X + bw / 2, Y + bh))
    if n:
        s.num(x + 4, y + 4, n, size=max(38, int(46 * q)))
    return out


def canva_link(s, x, y, w=700):
    """Схема: плаваюча панель → ⋯ → Посилання → Сторінки в цьому документі (намальовано за довідкою Canva)."""
    q = w / 700
    P = lambda t, **k: s.text(k["x"], k["y"], k.get("w", 400), k.get("h", 50), t, size=int(k.get("size", 27) * q), color=k.get("col", "#1B1F27"), weight=k.get("wt", 500), valign="center")
    s.add(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{int(690 * q)}px;background:#EDEFF3;border:3px solid {DARK_BG};border-radius:16px;box-sizing:border-box"></div>')
    wh = lambda X, Y, W, H, r=14, bg="#fff", ex="": s.add(f'<div style="position:absolute;left:{x + X * q:.0f}px;top:{y + Y * q:.0f}px;width:{W * q:.0f}px;height:{H * q:.0f}px;background:{bg};border-radius:{r}px;box-shadow:0 6px 18px rgba(20,30,50,0.18);box-sizing:border-box;{ex}"></div>')
    wh(60, 34, 300, 58, 30)
    for i, t in enumerate(["💬", "🔒", "⧉", "🗑"]):
        P(t, x=int(x + (86 + i * 50) * q), y=int(y + 38 * q), w=50)
    P("•••", x=int(x + 296 * q), y=int(y + 38 * q), w=60, wt=800)
    wh(80, 120, 260, 84, 42, "#7D2AE8", "border:4px solid #B38BFF;")
    s.text(int(x + 80 * q), int(y + 120 * q), int(260 * q), int(84 * q), "До їдальні", size=int(30 * q), weight=700, color="#fff", align="center", valign="center")
    wh(390, 34, 280, 250)
    for i, t in enumerate(["⧉  Дублювати", "🔗  Посилання", "🔒  Заблокувати"]):
        if i == 1:
            wh(398, 34 + 14 + i * 74, 264, 70, 10, "#E9E1FB", "box-shadow:none;")
        P(t, x=int(x + 414 * q), y=int(y + (58 + i * 74) * q), w=260)
    wh(60, 320, 610, 340)
    wh(84, 340, 562, 58, 10, "#fff", "border:2px solid #9AA3AE;box-shadow:none;")
    P("Введіть посилання або знайдіть", x=int(x + 106 * q), y=int(y + 344 * q), w=520, col="#8A93A0")
    P("Сторінки в цьому документі", x=int(x + 90 * q), y=int(y + 412 * q), w=560, wt=800, size=25)
    for i, t in enumerate(["1 — Початок", "2 — Їдальня", "3 — Спортзал"]):
        if i == 1:
            wh(84, 462 + i * 62, 562, 58, 10, "#E9E1FB", "box-shadow:none;")
        P(t, x=int(x + 110 * q), y=int(y + (466 + i * 62) * q), w=500)
    for n, X, Y in ((1, 66, 162), (2, 372, 62), (3, 684, 156), (4, 60, 556)):
        s.num(x + X * q, y + Y * q, n)
