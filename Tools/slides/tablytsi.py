"""Електронні таблиці для презентацій 6 класу: малюнок аркуша у стилі Google Таблиць і файли .xlsx з одного опису.

sheet = {"A1": "Товар", "B2": 25, "D2": "=B2*C2", …} — той самий словник:
  s.sheet(x, y, sheet, …)  — намальований аркуш: літери стовпців, номери рядків, рядок формул, виділення, рамки;
                             формули рахуються самі (calc), show="formulas" показує формули замість чисел;
  Book(шлях)               — справжній .xlsx (openpyxl), який відкривається в Google Таблицях і LibreOffice;
  check_xlsx(шлях)         — перераховує книжку в LibreOffice і звіряє числа зі слайдами.

Справжніх скрінів Google Таблиць тут немає (рішення вчителя, грудень 2026): шлях у меню пишемо словами,
а вигляд аркуша малюємо. Числа — з десятковою комою, як в українському інтерфейсі."""
import math
import os
import re
import subprocess
import tempfile

from deck import Slide, esc, DARK_BG, INK, INK2, BLUE, ORANGE, MONO

GREEN = "#188038"
UA = {"SUM": "SUM", "AVERAGE": "AVERAGE"}


def col(n):
    r = ""
    while n:
        n, k = divmod(n - 1, 26)
        r = chr(65 + k) + r
    return r


def cr(a):
    m = re.fullmatch(r"([A-Z]+)(\d+)", a)
    c = 0
    for ch in m[1]:
        c = c * 26 + ord(ch) - 64
    return c, int(m[2])


def rng(t):
    a, b = (t.split(":") + [t])[:2]
    (c0, r0), (c1, r1) = cr(a), cr(b)
    return [f"{col(c)}{r}" for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]


def calc(sh, a, _st=()):
    """Значення клітинки. Уміє + − * / ^, дужки, SUM, AVERAGE, MAX, MIN, COUNT, ROUND, IF (через ;)."""
    v = sh.get(a, "")
    if not (isinstance(v, str) and v.startswith("=")):
        return v
    if a in _st:
        return "#REF!"
    strs = []
    e = re.sub(r'"([^"]*)"', lambda m: strs.append(m[1]) or f"_s{len(strs) - 1}_", v[1:])
    m = re.fullmatch(r"IFERROR\((.*);\s*(_s\d+_|[\w.$]+)\)", e)
    if m:                                             # IFERROR лише зовні: якщо всередині код помилки — друге значення
        sub = lambda t: re.sub(r"_s(\d+)_", lambda q: '"' + strs[int(q[1])] + '"', t)
        r = calc({**sh, "_x": "=" + sub(m[1])}, "_x", _st + (a,))
        return calc({**sh, "_x": "=" + sub(m[2])}, "_x", _st + (a,)) if isinstance(r, str) and r.startswith("#") else r
    e = e.replace(";", ",").replace("^", "**").replace("<>", "!=").replace("$", "")
    for nm, ad in sh.get("_names", {}).items():      # іменовані клітинки й діапазони: {"Курс": "B1"}
        e = re.sub(rf"\b{nm}\b", ad.replace("$", ""), e)
    e = re.sub(r"(\d)%", r"\1/100", e)
    e = re.sub(r"(?<![<>!=])=(?!=)", "==", e)
    e = re.sub(r"\b([A-Z]+\d+):([A-Z]+\d+)\b", lambda m: "[" + ",".join(f"V('{c}')" for c in rng(m[0])) + "]", e)
    e = re.sub(r"(?<!['\w])([A-Z]{1,2}\d+)(?!['\w(])", r"N(V('\1'))", e)
    e = re.sub(r"(_s\d+_)\s*&\s*(N\(V\('[A-Z]+\d+'\)\)|[\d.]+)", r"J(\1, \2)", e)       # ">"&E1
    V = lambda c: calc(sh, c, _st + (a,))

    class T(str):
        """Текст у формулі: порівнювати можна, рахувати — ні (#VALUE!)."""
        def _no(self, *_):
            raise TypeError
        __add__ = __radd__ = __mul__ = __rmul__ = __sub__ = __rsub__ = __truediv__ = __rtruediv__ = __mod__ = __pow__ = _no

    def N(x):
        return 0 if x == "" else (T(x) if isinstance(x, str) else x)

    def flat(args):
        out = []
        for z in args:
            out += [q for q in z if isinstance(q, (int, float))] if isinstance(z, list) else [z]
        return out

    def crit(k):
        """Умова COUNTIF: ">5", "<>", "так" або число."""
        m = re.fullmatch(r"(>=|<=|<>|>|<|=)?(.*)", k) if isinstance(k, str) else None
        op, z = (m[1] or "=", m[2]) if m else ("=", k)
        try:
            z = float(str(z).replace(",", "."))
        except ValueError:
            pass
        f_ = {">": lambda p: p > z, "<": lambda p: p < z, ">=": lambda p: p >= z, "<=": lambda p: p <= z}
        if op in f_:
            return lambda p: isinstance(p, (int, float)) and f_[op](p)
        same = lambda p: (p == z) if isinstance(z, float) and isinstance(p, (int, float)) else str(p).lower() == str(z).lower()
        return same if op == "=" else (lambda p: not same(p))
    cells = lambda z: [q for l in z for q in (l if isinstance(l, list) else [l])]
    env = {"V": V, "N": N, "J": lambda p, q: p + num(q), "COUNTBLANK": lambda *z: sum(q == "" for q in cells(z)), "PRODUCT": lambda *z: math.prod(flat(z)),
           "SUBTOTAL": lambda n, *z: {9: sum, 1: lambda l: sum(l) / len(l), 2: len, 3: len}[n % 100](flat(z)), "SUMPRODUCT": lambda p, q: sum(i * j for i, j in zip(p, q)), "SUM": lambda *z: sum(flat(z)), "AVERAGE": lambda *z: sum(flat(z)) / len(flat(z)), "MAX": lambda *z: max(flat(z)),
           "MIN": lambda *z: min(flat(z)), "COUNT": lambda *z: len(flat(z)), "ROUND": lambda q, n=0: math.floor(q * 10 ** n + .5) / 10 ** n,
           "IF": lambda q, y, n: y if q else n, "AND": lambda *z: all(z), "OR": lambda *z: any(z), "NOT": lambda z: not z,
           "ABS": abs, "SQRT": lambda q: q ** .5, "POWER": lambda q, n: q ** n, "INT": math.floor, "MOD": lambda q, n: q % n,
           "ROUNDUP": lambda q, n=0: math.ceil(q * 10 ** n - 1e-9) / 10 ** n, "ROUNDDOWN": lambda q, n=0: math.floor(q * 10 ** n + 1e-9) / 10 ** n,
           "MEDIAN": lambda *z: __import__("statistics").median(flat(z)), "COUNTA": lambda *z: sum(1 for l in z for q in (l if isinstance(l, list) else [l]) if q != ""),
           "COUNTIF": lambda l, k: sum(map(crit(k), l)), "SUMIF": lambda l, k, m=None: sum(q for p, q in zip(l, m or l) if crit(k)(p) and isinstance(q, (int, float))),
           "AVERAGEIF": lambda l, k, m=None: (lambda r: sum(r) / len(r))([q for p, q in zip(l, m or l) if crit(k)(p) and isinstance(q, (int, float))]),
           "RANK": lambda q, l: 1 + sum(1 for p in l if isinstance(p, (int, float)) and p > q), "LARGE": lambda l, n: sorted(flat([l]), reverse=True)[int(n) - 1], "SMALL": lambda l, n: sorted(flat([l]))[int(n) - 1], **{f"_s{i}_": t for i, t in enumerate(strs)}}
    try:
        r = eval(e, {"__builtins__": {}}, env)
    except ZeroDivisionError:
        return "#DIV/0!"
    except TypeError:
        return "#VALUE!"
    except (NameError, SyntaxError):
        return "#NAME?"
    return round(r, 10) if isinstance(r, float) else r


def num(v, f=None):
    """Число так, як його показують Google Таблиці з українськими параметрами. f: "0", "0.0", "грн", "%"."""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if not isinstance(v, (int, float)):
        return str(v)
    if f == "дата":
        import datetime
        return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(v))).strftime("%d.%m.%Y")
    if f == "%":
        return f"{v * 100:.0f}%"
    if f == "грн":
        t = f"{v:,.2f}".replace(",", "\u00a0").replace(".", ",")
        return t + "\u00a0₴"
    if f and re.fullmatch(r"0\.0+", f):
        return f"{v:.{len(f) - 2}f}".replace(".", ",")
    if f == "0":
        return f"{v:.0f}"
    t = f"{v:.8f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
    return t.replace(".", ",")


def _sheet(self, x, y, sh, cols, rows, widths=None, rh=52, size=26, show="values", active=None, sel=None, fills=None, bold=(),
           fmt=None, align=None, color=None, bar=True, tabs=None, marks=None, head=44, borders=None, merge=None, plain=False):
    """Малює аркуш. cols — скільки стовпців, rows — рядків; widths — ширини; active — активна клітинка (рамка й рядок формул);
    sel — виділений діапазон; fills {"A1:C1": колір}; bold — діапазони жирним; fmt {"B2:B5": "грн"}; align {"A1": "center"};
    marks {"D2": "підказка"} — помаранчева рамка; borders — діапазони з чорними межами; merge {"A1:C1"}. Повертає (низ, {клітинка: (x, y, w, h)})."""
    widths = widths or [150] * cols
    ex = lambda d: {c: v for k, v in (d or {}).items() for c in rng(k)}
    fl, fm, al, co = ex(fills), ex(fmt), ex(align), ex(color)
    bd = {c for k in bold for c in rng(k)}
    br = {c for k in (borders or ()) for c in rng(k)}
    W = head + sum(widths)
    pos, parts = {}, []
    top = 0
    st = "position:absolute;box-sizing:border-box;"
    if bar and active:
        f = sh.get(active, "")
        parts.append(f'<div style="{st}left:0px;top:0px;width:{W}px;height:{rh}px;background:#fff;border-bottom:1px solid #C0C0C0;display:flex;flex-direction:row;align-items:center">'
                     f'<p style="width:{head + 60}px;text-align:center;font-size:{size - 3}px;color:#444;border-right:1px solid #C0C0C0">{active}</p>'
                     f'<p style="padding:0px 14px;font-size:{size - 3}px;font-style:italic;color:#80868B">fx</p>'
                     f'<p style="font-family:{MONO};font-size:{size - 2}px;color:#202124;white-space:nowrap">{esc(num(f))}</p></div>')
        top = rh
    hs = 36
    ac = cr(active) if active else (0, 0)
    selc = {cr(c)[0] for c in rng(sel)} if sel else {ac[0]}
    selr = {cr(c)[1] for c in rng(sel)} if sel else {ac[1]}
    if not plain:
        parts.append(f'<div style="{st}left:0px;top:{top}px;width:{head}px;height:{hs}px;background:#F8F9FA;border-right:3px solid #C7C7C7;border-bottom:3px solid #C7C7C7"></div>')
        cx = head
        for c in range(1, cols + 1):
            on = c in selc
            parts.append(f'<div style="{st}left:{cx}px;top:{top}px;width:{widths[c - 1]}px;height:{hs}px;background:{"#D3E3FD" if on else "#F8F9FA"};border-right:1px solid #C0C0C0;'
                         f'border-bottom:1px solid #C0C0C0;display:flex;flex-direction:row;align-items:center;justify-content:center"><p style="font-size:22px;color:#444;{"font-weight:700;" if on else ""}">{col(c)}</p></div>')
            cx += widths[c - 1]
    else:
        hs = 0
    mg = {}
    for m in (merge or ()):
        cs = rng(m)
        mg[cs[0]] = m
        for q in cs[1:]:
            mg[q] = None
    for r in range(1, rows + 1):
        ry = top + hs + (r - 1) * rh
        if not plain:
            on = r in selr
            parts.append(f'<div style="{st}left:0px;top:{ry}px;width:{head}px;height:{rh}px;background:{"#D3E3FD" if on else "#F8F9FA"};border-right:1px solid #C0C0C0;border-bottom:1px solid #C0C0C0;'
                         f'display:flex;flex-direction:row;align-items:center;justify-content:center"><p style="font-size:20px;color:#444;{"font-weight:700;" if on else ""}">{r}</p></div>')
        cx = head
        for c in range(1, cols + 1):
            a = f"{col(c)}{r}"
            w = widths[c - 1]
            h = rh
            pos[a] = (x + cx, y + ry, w, rh)
            if a in mg:
                if mg[a] is None:
                    cx += w
                    continue
                (c0, r0), (c1, r1) = [cr(q) for q in mg[a].split(":")]
                w = sum(widths[c0 - 1:c1])
                h = rh * (r1 - r0 + 1)
            raw = sh.get(a, "")
            isf = isinstance(raw, str) and raw.startswith("=")
            v = raw if (isf and show == "formulas") else calc(sh, a)
            t = esc(v) if (isf and show == "formulas") else esc(num(v, fm.get(a)))
            right = isinstance(v, (int, float)) and not (isf and show == "formulas")
            ha = al.get(a, "right" if right else "left")
            cc = co.get(a, "#C5221F" if isinstance(v, str) and v.startswith("#") else (GREEN if isf and show == "formulas" else "#202124"))
            edge = "border:2px solid #202124;" if a in br else "border-right:1px solid #E1E1E1;border-bottom:1px solid #E1E1E1;"
            parts.append(f'<div style="{st}left:{cx}px;top:{ry}px;width:{w}px;height:{h}px;background:{fl.get(a, "#fff")};{edge}overflow:hidden;display:flex;flex-direction:row;align-items:center;'
                         f'justify-content:{dict(left="flex-start", right="flex-end", center="center")[ha]}"><p style="padding:0px 10px;font-size:{size if not (isf and show == "formulas") else size - 3}px;white-space:nowrap;line-height:1.1;'
                         f'color:{cc};{"font-weight:700;" if a in bd else ""}{f"font-family:{MONO};" if isf and show == "formulas" else ""}">{t}</p></div>')
            cx += widths[c - 1]
    H = top + hs + rows * rh
    if sel:
        cs = rng(sel)
        p0, p1 = pos[cs[0]], pos[cs[-1]]
        parts.append(f'<div style="{st}left:{p0[0] - x}px;top:{p0[1] - y}px;width:{p1[0] + p1[2] - p0[0]}px;height:{p1[1] + p1[3] - p0[1]}px;background:rgba(26,115,232,0.12);border:2px solid #1A73E8"></div>')
    if active:
        p = pos[active]
        w = sum(widths[cr(active)[0] - 1:cr(mg[active].split(":")[1])[0]]) if mg.get(active) else p[2]
        parts.append(f'<div style="{st}left:{p[0] - x}px;top:{p[1] - y}px;width:{w}px;height:{p[3]}px;border:4px solid #1A73E8"></div>'
                     f'<div style="{st}left:{p[0] - x + w - 9}px;top:{p[1] - y + p[3] - 9}px;width:16px;height:16px;border-radius:50%;background:#1A73E8;border:2px solid #fff"></div>')
    for a in (marks or ()):
        cs = rng(a)
        p0, p1 = pos[cs[0]], pos[cs[-1]]
        parts.append(f'<div style="{st}left:{p0[0] - x - 3}px;top:{p0[1] - y - 3}px;width:{p1[0] + p1[2] - p0[0] + 6}px;height:{p1[1] + p1[3] - p0[1] + 6}px;border:5px solid #F2711C;border-radius:8px"></div>')
    if tabs:
        parts.append(f'<div style="{st}left:0px;top:{H}px;width:{W}px;height:44px;background:#F1F3F4;border-top:1px solid #C0C0C0;display:flex;flex-direction:row;align-items:center;gap:4px;padding:0px 14px">'
                     f'<p style="font-size:28px;color:#444;padding:0px 14px">+</p>'
                     + "".join(f'<p style="font-size:20px;height:100%;display:flex;flex-direction:row;align-items:center;padding:0px 20px;color:{"#0B57D0" if k == 0 else "#444"};background:{"#E1E9F7" if k == 0 else "transparent"};font-weight:{700 if k == 0 else 400}">{t}</p>' for k, t in enumerate(tabs)) + "</div>")
        H += 44
    self.add(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{W}px;height:{H}px;background:#fff;outline:3px solid {DARK_BG};border-radius:6px;overflow:hidden;'
             f'box-shadow:0 12px 32px rgba(30,40,60,0.18);font-family:Arial,sans-serif">' + "".join(parts) + "</div>")
    if size < 20:
        print(f"  ! дрібна таблиця ({size}) на слайді «{self.label}»")
    return y + H, pos


def _tdeck():
    from scratch_deck import SDeck

    class TDeck(SDeck):
        """Колода про таблиці: та сама розкладка, що й у Scratch, але праворуч — аркуш."""

        def xlsx(self, book, name):
            book.save(os.path.join(self.add_dir, name + ".xlsx"))
            self.files.append(name + ".xlsx")
            return name + ".xlsx"

        def cover(self, big, line1, draw, notes, size=170):
            s = self.title(big, "", "", big_size=size, big_top=700, text_left=1060, text_top=800, notes=notes)
            s.raw(f'<div style="position:absolute;left:1060px;top:800px;width:732px;display:flex;flex-direction:row;flex-direction:column;gap:12px">'
                  f'<p style="font-size:46px;font-weight:600;line-height:1.15;color:{INK}">{line1}</p>'
                  f'<p style="font-size:26px;line-height:1.35;color:{INK2}">Урок {self.num} · {self.klas} клас</p></div>')
            draw(s)
            return s

        def umova(self, label, steps, draw, notes="", minutes=8, file=None, star=None, lw=760, size=32):
            s = self.now(label, notes=notes, minutes=minutes, title_size=54)
            s.steps(steps, x=128, y=212, w=lw, size=size, gap=18)
            draw(s, 128 + lw + 50, 212, 1664 - lw - 50)
            self._foot(s, file, star, lw)
            return s

        def rozv(self, label, steps, draw, notes="", lw=560, size=28, where="Умова + розв’язок"):
            s = self.slide(label, notes, blobs=0)
            s.h2(label, size=50, top=104)
            s.pill(where)
            s.steps(steps, x=128, y=212, w=lw, size=size, gap=14)
            draw(s, 128 + lw + 50, 212, 1664 - lw - 50)
            return s
    return TDeck


PAL = ["#4285F4", "#EA4335", "#FBBC04", "#34A853", "#FF6D01", "#46BDC6", "#7BAAF7"]


def _bars(self, x, y, w, h, labels, values, title=None, color=None, vmin=0, legend=None, unit="", show_values=False, size=22, ytitle=None):
    """Стовпчаста діаграма (values — список або список списків для кількох рядів)."""
    ser = values if isinstance(values[0], (list, tuple)) else [values]
    mx = max(max(q) for q in ser)
    step = 10 ** math.floor(math.log10(mx - vmin or 1))
    for k in (.2, .5, 1, 2, 5):
        if (mx - vmin) / (step * k) <= 6:
            step *= k
            break
    vmax = vmin + math.ceil((mx - vmin) / step - 1e-9) * step
    if show_values and mx > vmax - step * .15:  # місце для числа над стовпчиком
        vmax += step
    L, T, R, Bm = 92, 74 if title else 24, 24, 64 + (44 if legend else 0)
    pw, ph = w - L - R, h - T - Bm
    b = f'<rect width="{w}" height="{h}" rx="10" fill="#fff" stroke="{DARK_BG}" stroke-width="3"/>'
    if title:
        b += f'<text x="28" y="46" font-size="{size + 8}" fill="#3C4043" font-weight="600">{esc(title)}</text>'
    v = vmin
    while v <= vmax + 1e-9:
        yy = T + ph * (1 - (v - vmin) / (vmax - vmin))
        b += f'<path d="M{L} {yy:.1f} H{L + pw}" stroke="{"#5F6368" if v == vmin else "#DADCE0"}" stroke-width="2"/><text x="{L - 12}" y="{yy + 7:.1f}" font-size="{size - 2}" fill="#5F6368" text-anchor="end">{num(round(v, 6))}</text>'
        v += step
    gw = pw / len(labels)
    bw = gw * .7 / len(ser)
    for i, lb in enumerate(labels):
        for j, q in enumerate(ser):
            hh = ph * (q[i] - vmin) / (vmax - vmin)
            xx = L + gw * i + gw * .15 + j * bw
            c_ = (color[i] if isinstance(color, list) else color) if color else PAL[j]
            b += f'<rect x="{xx:.1f}" y="{T + ph - hh:.1f}" width="{bw - 4:.1f}" height="{hh:.1f}" fill="{c_}"/>'
            if show_values:
                b += f'<text x="{xx + bw / 2 - 2:.1f}" y="{T + ph - hh - 8:.1f}" font-size="{size}" font-weight="700" fill="#3C4043" text-anchor="middle">{num(q[i])}{unit}</text>'
        b += f'<text x="{L + gw * (i + .5):.1f}" y="{T + ph + 34}" font-size="{size}" fill="#3C4043" text-anchor="middle">{esc(lb)}</text>'
    if legend:
        for j, t in enumerate(legend):
            b += f'<rect x="{L + j * 220}" y="{h - 42}" width="24" height="24" fill="{PAL[j]}"/><text x="{L + 34 + j * 220}" y="{h - 22}" font-size="{size}" fill="#3C4043">{esc(t)}</text>'
    self.add(f'<svg style="position:absolute;left:{x}px;top:{y}px;font-family:Arial,sans-serif" width="{w}" height="{h}">{b}</svg>')


def _pie(self, x, y, w, h, labels, values, title=None, size=24, pct=True):
    tot = sum(values)
    b = f'<rect width="{w}" height="{h}" rx="10" fill="#fff" stroke="{DARK_BG}" stroke-width="3"/>'
    T = 64 if title else 16
    if title:
        b += f'<text x="28" y="46" font-size="{size + 6}" fill="#3C4043" font-weight="600">{esc(title)}</text>'
    r = min((h - T - 30) / 2, w * .29)
    cx, cy = 34 + r, T + (h - T) / 2 - 4
    a = -math.pi / 2
    for i, q in enumerate(values):
        a2 = a + 2 * math.pi * q / tot
        big = 1 if a2 - a > math.pi else 0
        b += (f'<path d="M{cx:.1f} {cy:.1f} L{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f} A{r:.1f} {r:.1f} 0 {big} 1 {cx + r * math.cos(a2):.1f} {cy + r * math.sin(a2):.1f}Z" '
              f'fill="{PAL[i % 7]}" stroke="#fff" stroke-width="3"/>')
        if pct and q / tot > .05:
            m_ = (a + a2) / 2
            b += f'<text x="{cx + r * .66 * math.cos(m_):.1f}" y="{cy + r * .66 * math.sin(m_) + 8:.1f}" font-size="{size}" font-weight="700" fill="#fff" text-anchor="middle">{num(round(q / tot * 100, 1))}%</text>'
        a = a2
        ly = T + 20 + i * min(48, (h - T - 20) / len(labels))
        b += f'<circle cx="{cx + r + 48}" cy="{ly + 14}" r="12" fill="{PAL[i % 7]}"/><text x="{cx + r + 72}" y="{ly + 23}" font-size="{size}" fill="#3C4043">{esc(labels[i])}</text>'
    self.add(f'<svg style="position:absolute;left:{x}px;top:{y}px;font-family:Arial,sans-serif" width="{w}" height="{h}">{b}</svg>')


def path_(*items):
    """Шлях у меню: Вставити → Діаграма — плашками."""
    return ' <span style="color:#5F6368">→</span> '.join(f'<span style="background:#fff;border:2px solid #C7CDD5;border-radius:8px;padding:1px 12px;font-weight:600;white-space:nowrap">{t}</span>' for t in items)


def fx(t):
    """Формула в тексті: зеленим моноширинним."""
    return f'<span style="font-family:{MONO};font-weight:700;color:{GREEN};white-space:nowrap">{esc(t)}</span>'


Slide.sheet, Slide.bars, Slide.pie = _sheet, _bars, _pie

# ---------------------------------------------------------------- .xlsx
NF = {"дата": "dd.mm.yyyy", "текст": "@", "грн": '#,##0.00\\ "₴"', "%": "0%", "0": "0", "0.0": "0.0", "0.00": "0.00"}


class Book:
    def __init__(self):
        import openpyxl
        self.wb = openpyxl.Workbook()
        self.wb.remove(self.wb.active)
        self.data = {}

    def sheet(self, name, sh, widths=None, fills=None, bold=(), fmt=None, align=None, borders=(), merge=(), hide_formulas=False, size=None):
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        ws = self.wb.create_sheet(name)
        self.data[name] = sh
        for nm, ad in sh.get("_names", {}).items():
            from openpyxl.workbook.defined_name import DefinedName
            self.wb.defined_names[nm] = DefinedName(nm, attr_text=f"'{name}'!" + ad)
        for a, v in sh.items():
            if a == "_names":
                continue
            ws[a] = v.replace(";", ",") if isinstance(v, str) and v.startswith("=") else v
        for i, w in enumerate(widths or [], 1):
            ws.column_dimensions[col(i)].width = w
        for k, c_ in (fills or {}).items():
            for a in rng(k):
                ws[a].fill = PatternFill("solid", fgColor="FF" + c_.lstrip("#"))
        for k in bold:
            for a in rng(k):
                ws[a].font = Font(bold=True, size=size or 11)
        for k, f in (fmt or {}).items():
            for a in rng(k):
                ws[a].number_format = NF.get(f, f)
        for k, h in (align or {}).items():
            for a in rng(k):
                ws[a].alignment = Alignment(horizontal=h, vertical="center", wrap_text=True)
        sd = Side(style="thin", color="FF202124")
        for k in borders:
            for a in rng(k):
                ws[a].border = Border(sd, sd, sd, sd)
        for k in merge:
            ws.merge_cells(k)
        return ws

    def bar(self, ws, cats, vals, title, at, legend=False):
        from openpyxl.chart import BarChart
        return self._chart(BarChart(), ws, cats, vals, title, at, legend)

    def pie(self, ws, cats, vals, title, at):
        from openpyxl.chart import PieChart
        from openpyxl.chart.label import DataLabelList
        ch = self._chart(PieChart(), ws, cats, vals, title, at, True)
        ch.dataLabels = DataLabelList()
        ch.dataLabels.showPercent = True
        for k in ("showVal", "showCatName", "showSerName", "showLeaderLines"):
            setattr(ch.dataLabels, k, False)
        return ch

    def _chart(self, ch, ws, cats, vals, title, at, legend):
        from openpyxl.chart import Reference
        q = lambda t: (lambda c: Reference(ws, min_col=cr(c[0])[0], min_row=cr(c[0])[1], max_col=cr(c[-1])[0], max_row=cr(c[-1])[1]))(rng(t))
        ch.add_data(q(vals), titles_from_data=True)
        ch.set_categories(q(cats))
        ch.title = title
        if not legend:
            ch.legend = None
        for ax in ("x_axis", "y_axis"):
            if hasattr(ch, ax):
                getattr(ch, ax).delete = False
        ch.width, ch.height = 17, 9
        ws.add_chart(ch, at)
        return ch

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.wb.save(path)
        check_xlsx(path, self.data)
        return path


def check_xlsx(path, data):
    """Відкриває книжку в LibreOffice, перераховує й звіряє кожну формулу з calc()."""
    import openpyxl
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{t}/p", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", t + "/o", path],
                       capture_output=True, timeout=180, check=True)
        wb = openpyxl.load_workbook(os.path.join(t, "o", os.path.basename(path)), data_only=True)
        for name, sh in data.items():
            for a, v in sh.items():
                if a != "_names" and isinstance(v, str) and v.startswith("="):
                    got, want = wb[name][a].value, calc(sh, a)
                    got = "" if got is None else got
                    ok = abs(got - want) < 1e-6 if isinstance(got, (int, float)) and isinstance(want, (int, float)) else str(got) == str(want)
                    assert ok, f"{os.path.basename(path)} {name}!{a}: {v} → LibreOffice {got}, calc {want}"


TDeck = _tdeck()
