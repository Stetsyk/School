"""8 клас, тема 6 «Опрацювання даних у таблицях» (ІІ-15…ІІ-24): спільне для колод. Дані — ті самі, що в уроках з «Уроки/8 клас»."""
import datetime
import re
from k78 import *

H = "#C9DAF8"
RED, GRN, YEL, DRK = "#F4C7C3", "#CDE8D3", "#FFF2B3", "#5B2333"
D0 = lambda d, m, y=2026: (datetime.date(y, m, d) - datetime.date(1899, 12, 30)).days


def shift(f, dr, dc):
    """Формула після копіювання на dr рядків униз і dc стовпців праворуч ($ лишається на місці)."""
    out = []
    for i, part in enumerate(re.split(r'("[^"]*")', f)):
        out.append(part if i % 2 else re.sub(r"(?<![A-Za-z_])(\$?)([A-Z]{1,2})(\$?)(\d+)(?![\w(])",
                   lambda m: f"{m[1]}{m[2] if m[1] else col(cr(m[2] + '1')[0] + dc)}{m[3]}{m[4] if m[3] else int(m[4]) + dr}", part))
    return "".join(out)


def fill(sh, src, to):
    """Маркер заповнення: протягнути формулу з клітинки src на діапазон to."""
    c0, r0 = cr(src)
    for a in rng(to):
        c, r = cr(a)
        sh[a] = shift(sh[src], r - r0, c - c0)
    return sh


def tab(rows, at="A1"):
    """Список рядків → словник клітинок. None — порожньо."""
    c0, r0 = cr(at)
    return {f"{col(c0 + j)}{r0 + i}": v for i, r in enumerate(rows) for j, v in enumerate(r) if v is not None}


def S(s, x, y, sh, cols, rows, widths, rh=48, size=25, head_row="1", **q):
    """Аркуш без рядка формул, шапка жирна й блакитна."""
    if head_row:
        h = f"A{head_row}:{col(cols)}{head_row}"
        q["fills"] = {h: H, **(q.get("fills") or {})}
        q["bold"] = [h, *(q.get("bold") or [])]
    q.setdefault("bar", bool(q.get("active")))
    return s.sheet(x, y, sh, cols, rows, widths, rh=rh, size=size, **q)


def V(sh, a, f=None):
    return num(calc(sh, a), f)


def sol(k, label, sub, notes):
    """Порожній слайд «умова + розв’язок» із заголовком і коротким повтором умови."""
    s = k.slide(label, notes, blobs=0)
    s.h2(label, size=54, top=104), s.pill("Умова + розв’язок"), s.sub(sub, top=190, size=30)
    return s


def ftable(s, x, y, w, rows, size=30, pad=15, cw=(.42, .38, .2), head=("Показник", "Формула", "Результат"), **q):
    """Таблиця «показник — формула — результат»: рядки (назва, формула, значення)."""
    n = len(rows[0])
    ws = [int(w * c / sum(cw[:n])) for c in cw[:n]]
    return s.wt(x, y, ws, [list(head[:n])] + [[a, fx(b), *c] for a, b, *c in rows], size=size, pad=pad, **q)
