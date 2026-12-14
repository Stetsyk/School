"""Спільне для перероблених колод Krita 6 класу (І-12 … І-15, грудень 2026).

Учитель просив: менше порожніх слайдів, більше теорії з підручника й більше роботи за комп’ютером. Тому кожна колода —
один проєкт уроку, зібраний етапами. Слайд «Етап N» (etap) сам містить усе: кроки з номерами, справжній скрін Krita
з такими самими номерами (окремий слайд «куди натискати» більше не потрібен) і мініатюру «Має вийти».

Місця кнопок — у точках екрана Krita 1366 × 768 (українська Krita 5.2, панель «Набори пензлів» схована, вкладку
«Параметри інструмента» відкриває крок сценарію {"raise_docker": "sharedtooldocker"})."""
import math
import os

import cairocffi as cairo

from deck import INK, INK2, ORANGE, BLUE, c, data_uri
import gdocs  # noqa: F401  — s.gshot, s.gsteps
from grafika6 import ASSETS, kwin
from kritakroky import kk, TOOL, LAYERS, FILE_MENU, MENU, box, row_box, AWAY

# --- «Параметри інструмента» (вкладка праворуч угорі) -----------------------------------------------------------
TOOLOPT = (1100, 82, 1366, 334)
DIYA_Y = 166
DIYA = {n: (x, DIYA_Y) for n, x in
        {"Замінити": 1158, "Перетнути": 1186, "Додати": 1214, "Відняти": 1242, "Симетрична різниця": 1270}.items()}
OPT_ROW1 = (1110, 118, 1362, 140)      # перший рядок параметрів: «Форма: Лінійний» / «Заповнення: …»
OPT_ROW2 = (1110, 143, 1362, 165)      # другий рядок: «Контур: Пензель»
FGBG = (170, 23, 208, 57)              # квадратики «колір переднього плану / тла»
TOOLBOX = (0, 76, 50, 570)             # уся панель інструментів
DOC_Z = 1.45                           # масштаб, за якого документ 1200 × 800 займає все полотно
DOC_O, DOC_K = (142.5, 116.0), 0.725   # де на екрані документ 1200 × 800 при DOC_Z


def P(x, y):
    """Точка документа 1200 × 800 → точка екрана Krita (масштаб DOC_Z)."""
    return DOC_O[0] + x * DOC_K, DOC_O[1] + y * DOC_K


def R(x, y, w, h, pad=4):
    """Прямокутник документа → рамка на екрані."""
    x0, y0 = P(x, y)
    x1, y1 = P(x + w, y + h)
    return (x0 - pad, y0 - pad, x1 + pad, y1 + pad)


def canvas_part(x, y, w, h, pad=14):
    """Шматок скріна з частиною документа."""
    a = R(x, y, w, h, pad)
    return tuple(int(v) for v in (max(a[0], 70), max(a[1], 86), min(a[2], 1030), min(a[3], 712)))


def base_steps(layers, zoom=DOC_Z, title="Мій малюнок"):
    """Документ 1200 × 800 з растровими шарами [(назва, png)] (знизу вгору) і відкритими «Параметрами інструмента»."""
    st = [{"new": [1200, 800, title]}, {"hide_docker": "PresetDocker"}, {"drop_bg": True}]
    for name, png in layers:
        st.append({"png_layer": [name, png]})
    st += [{"zoom": zoom}]
    return st


# --- типовий слайд «Етап» ------------------------------------------------------------------------------------
def snap_crop(png, box, name):
    """Шматок справжнього знімка Krita (box — у точках, знімок у масштабі 2) → окремий PNG."""
    from PIL import Image
    out = os.path.join(ASSETS, name)
    Image.open(png).crop(tuple(int(v * 2) for v in box)).save(out)
    return out


def etap(d, title, notes, steps, shot, result=None, minutes=4, w_steps=760, size=28, res_label="Має вийти",
         screen=None, screen_label="На екрані", shot_maxh=None, gap=16):
    """Етап проєкту — самодостатній слайд. Ліворуч: кроки (номери = номери на скріні) і внизу мініатюра «Має вийти».
    Праворуч: справжні кнопки Krita з номерами (shot), під ними — справжній шматок екрана посеред роботи (screen)."""
    from PIL import Image
    s = d.now(title, notes, minutes=minutes, title_size=56 if len(title) < 40 else 50)
    s.gsteps(steps, x=128, y=212, w=w_steps, size=size, gap=gap)
    x = 128 + w_steps + 50
    cw = 1792 - x
    top = 212
    if shot:
        mh = shot_maxh or (430 if screen else 790)
        _, _, _, hh = s.gshot(x, top, cw, shot, maxh=mh, align="center")
        top += int(hh) + 34
    if screen:
        iw, ih = Image.open(screen).size
        sw = cw
        sh = sw * ih / iw
        if top + 40 + sh > 1010:
            sh = 1010 - top - 40
            sw = sh * iw / ih
        sx = x + (cw - sw) / 2
        s.text(int(sx), top, int(sw), 36, screen_label, size=23, weight=700, color=INK2)
        kwin(s, int(sx), top + 38, int(sw), screen, shadow=False)
    if isinstance(result, (list, tuple)):          # кілька результатів поруч: [(png, підпис), …]
        n = len(result)
        rw = int((w_steps - 30 * (n - 1)) / n)
        for i, (png, lab) in enumerate(result):
            iw, ih = Image.open(png).size
            rh = int(rw * ih / iw)
            x0 = 128 + i * (rw + 30)
            s.text(x0, 1010 - rh - 42, rw, 40, lab, size=24, weight=700, color=INK2)
            kwin(s, x0, 1010 - rh, rw, png, shadow=False)
    elif result:
        rw = 430
        iw, ih = Image.open(result).size
        rh = int(rw * ih / iw)
        y = 1010 - rh
        s.text(128, y - 42, rw, 40, res_label, size=24, weight=700, color=INK2)
        kwin(s, 128, y, rw, result, shadow=False)
    return s


# --- схема дій виділення (як у підручнику: режими заміни, перетину, додавання, віднімання) ---------------------
def diya_png(mode, size=220):
    """Два кола: A — уже виділене (пунктир), B — нове. Помаранчеве — що стане виділенням після дії."""
    sc = 2
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size * sc, int(size * 0.72) * sc)
    cr = cairo.Context(s)
    cr.scale(sc, sc)
    cr.set_source_rgb(1, 1, 1)
    cr.paint()
    r = size * 0.24
    A = (size * 0.38, size * 0.36)
    B = (size * 0.62, size * 0.36)

    def circ(p):
        cr.new_sub_path()
        cr.arc(p[0], p[1], r, 0, 2 * math.pi)

    cr.set_source_rgb(0.95, 0.56, 0.23)
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    if mode == "Замінити":
        circ(B)
        cr.fill()
    elif mode == "Додати":
        cr.set_fill_rule(cairo.FILL_RULE_WINDING)
        circ(A)
        circ(B)
        cr.fill()
    elif mode == "Перетнути":
        cr.save()
        circ(A)
        cr.clip()
        circ(B)
        cr.fill()
        cr.restore()
    elif mode == "Відняти":
        circ(A)
        cr.save()
        cr.clip()
        cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        cr.rectangle(0, 0, size, size)
        circ(B)
        cr.clip()
        cr.paint()
        cr.restore()
        cr.new_path()
    else:  # симетрична різниця
        circ(A)
        circ(B)
        cr.fill()
    cr.set_line_width(2.5)
    for p, dash in ((A, True), (B, False)):
        cr.set_source_rgb(0.18, 0.19, 0.2)
        cr.set_dash([7, 5] if dash else [])
        circ(p)
        cr.stroke()
    cr.set_dash([])
    cr.set_source_rgb(0.18, 0.19, 0.2)
    cr.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(17)
    cr.move_to(A[0] - r - 4, A[1] - r + 4)
    cr.show_text("A")
    cr.move_to(B[0] + r - 6, B[1] - r + 4)
    cr.show_text("B")
    p = os.path.join(ASSETS, f"diya_{mode}.png")
    s.write_to_png(p)
    return p


def thumbs_row(s, x, y, w, pngs, labels, gap=26, size=24):
    """Ряд мініатюр із підписами (напр. етапи проєкту)."""
    from PIL import Image
    n = len(pngs)
    cw = (w - gap * (n - 1)) / n
    hmax = 0
    for k, (p, lab) in enumerate(zip(pngs, labels)):
        iw, ih = Image.open(p).size
        h = int(cw * ih / iw)
        kwin(s, int(x + k * (cw + gap)), y, int(cw), p, shadow=False)
        s.text(int(x + k * (cw + gap)), y + h + 8, int(cw), 60, lab, size=size, color=INK2, align="center", lh=1.2)
        hmax = max(hmax, h)
    return hmax


# --- справжні дії мишкою (xdotool) у документі 1200 × 800 при масштабі 1,0 -------------------------------------
Z1_O, Z1_K = (278.0, 206.0), 0.5        # де лежить документ 1200 × 800 при масштабі 1,0


def Q(x, y):
    """Точка документа → точка екрана при масштабі 1,0."""
    return Z1_O[0] + x * Z1_K, Z1_O[1] + y * Z1_K


def QR(x, y, w, h, pad=4):
    x0, y0 = Q(x, y)
    x1, y1 = Q(x + w, y + h)
    return (x0 - pad, y0 - pad, x1 + pad, y1 + pad)


def drag(a, b, n=8, mod=None):
    """Потягнути мишкою від точки документа a до b (mod="shift" — з затиснутою клавішею)."""
    (x0, y0), (x1, y1) = Q(*a), Q(*b)
    out = [f"mousemove {x0:.1f} {y0:.1f}"]
    if mod:
        out.append(f"keydown {mod}")
    out.append("mousedown 1")
    for t in range(1, n + 1):
        out += [f"mousemove {x0 + (x1 - x0) * t / n:.1f} {y0 + (y1 - y0) * t / n:.1f}", "sleep 0.04"]
    out += ["sleep 0.15", "mouseup 1"]
    if mod:
        out.append(f"keyup {mod}")
    return out + ["sleep 0.3"]


def box_drag(x, y, w, h):
    return drag((x, y), (x + w, y + h))


def click_at(x, y, double=False):
    sx, sy = Q(x, y)
    return [f"mousemove {sx:.1f} {sy:.1f}", "click --repeat 2 --delay 120 1" if double else "click 1", "sleep 0.25"]


def tool(name):
    """Клік по значку інструмента на панелі ліворуч (як роблять учні)."""
    x, y = TOOL[name]
    return [f"mousemove {x} {y}", "click 1", "sleep 0.4"]


def diya(name):
    x, y = DIYA[name]
    return [f"mousemove {x} {y}", "click 1", "sleep 0.3"]


def polygon(pts):
    """Інструмент «Багатокутник»: клік у кожній вершині, подвійний клік в останній — фігура готова."""
    out = []
    for p in pts[:-1]:
        out += click_at(*p)
    return out + click_at(*pts[-1], double=True) + ["sleep 0.5"]


# --- палітра зразків, що відкривається кліком по смужці «Колір:» у вкладках «Штрих» / «Заповнити» -------------
PALETTE_ROWS = {226: ["#FFFFFF", "#F2F2F2", "#E6E6E6", "#D9D9D9", "#CCCCCC", "#BFBFBF", "#B2B2B2", "#A6A6A6", "#999999",
                      "#8C8C8C", "#808080", "#737373", "#666666", "#595959", "#4C4C4C", "#404040", "#333333", "#262626",
                      "#1A1A1A", "#000000"],
                238: ["#2B0000", "#780422", "#A81F3D", "#D00000", "#FE3521", "#FB3B02", "#FE8B68", "#FEA711", "#FFEA00",
                      "#F2FC24", "#0E0E25", "#003052", "#2F4476", "#0046AA", "#1E74FD", "#77B3FE", "#AAC7FE", "#CFE6FE",
                      "#E9F7FF", "#F6FDFF"],
                250: ["#34120C", "#6B2833", "#63352D", "#A2402B", "#BD6340", "#D88F57", "#FEC28E", "#FEDABB", "#FEE4B3",
                      "#F1E2C5", "#0F1C21", "#1D3239", "#2E4E4E", "#49675C", "#007F7F", "#42A9AF", "#6CADC6", "#ACD8B9",
                      "#D6E5DE", "#EEF5F0"],
                262: ["#3B2300", "#5F3E1D", "#B74100", "#FF6A00", "#FE8B00", "#FFB100", "#D7980B", "#C1B17F", "#D1B38B",
                      "#E7CB8F", "#122E1D", "#2A3C37", "#1F512B", "#468768", "#409B68", "#358757", "#76C578", "#AECCB5",
                      "#B8F4F5", "#D8FFF4"]}
SHAPE_TAB = {"Геометрія": (1126, 119), "Штрих": (1172, 119), "Заповнити": (1216, 119)}
STYLE_BTN = {"Жодного": (1130, 152), "Суцільний": (1154, 152), "Градієнтний": (1178, 152)}
COLOR_BAR = (1166, 172, 1347, 188)
WIDTH_FIELD = (1177, 260, 1320, 276)


def swatch(hexcol):
    """Клік по зразку палітри, найближчому до кольору hexcol. Повертає (точка, справжній колір зразка)."""
    def rgb(h):
        return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    t = rgb(hexcol)
    best = min(((sum((a - b) ** 2 for a, b in zip(t, rgb(c))), y, i, c) for y, row in PALETTE_ROWS.items()
                for i, c in enumerate(row)))
    _, y, i, c = best
    return (1107 + 12.1 * i, y), c


def pick_color(hexcol):
    """Клік по смужці «Колір:», потім по зразку палітри."""
    (x, y), _ = swatch(hexcol)
    cx = (COLOR_BAR[0] + COLOR_BAR[2]) / 2
    return [f"mousemove {cx:.0f} {(COLOR_BAR[1] + COLOR_BAR[3]) / 2:.0f}", "click 1", "sleep 0.9",
            f"mousemove {x:.0f} {y:.0f}", "click 1", "sleep 0.6"]


def shape_tab(name):
    x, y = SHAPE_TAB[name]
    return [f"mousemove {x} {y}", "click 1", "sleep 0.5"]


def right_click(x, y):
    sx, sy = Q(x, y)
    return [f"mousemove {sx:.0f} {sy:.0f}", "click 3", "sleep 0.8"]


def pick_shape(x, y):
    """Виділити фігуру кліком «Вибором фігур». Перший клік після іншого інструмента чи спливної палітри Krita
    інколи лише забирає фокус — тому пауза й ще один клік у ту саму точку (повторний клік виділення не знімає)."""
    return ["sleep 0.5"] + click_at(x, y) + ["sleep 0.4"] + click_at(x, y) + ["sleep 0.3"]
