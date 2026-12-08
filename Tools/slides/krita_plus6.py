"""Нові практичні завдання й «Цікаво знати» для колод Krita 6 класу (уроки І-11…І-15), грудень 2026.

Учитель попросив урізноманітнити уроки Krita: більше практики за комп’ютером, трохи цікавої інформації, але без
нових складних тем. Кожне завдання тут спирається лише на те, що вже вивчено на уроці:

    І-11  «Шифровка»: малюнок 8 × 8 записано рядками «3Б 2З 3Б» (так стискають растр) — розшифрувати в Krita / зошиті.
    І-12  «Сніжинка мультипензлем»: інструмент «Мультипензель», тип «Сніжинка», 6 пензлів — один промінь, шість готових.
    І-13  «Дослід: хто переживе збільшення?»: растрове й векторне коло на полотні 100 × 100, потім
          «Зображення → Масштабувати зображення до нового розміру…» до 1000 × 1000 — растр розмився, вектор рівний.
    І-14  «Вимикач ночі»: над краєвидом шар «ніч» (заливка темно-синім, непрозорість 70 %) і шар «зорі»;
          очима шарів перемикаємо день і ніч.
    І-15  «Листівка-привітання»: напис інструментом «Текст» на своїй роботі (сніжинка, краєвид, листівка).

Усі скріни — справжня Krita з українським інтерфейсом (kritashot / kritakroky), сніжинку й заливку «ночі» малює
справжня мишка (xdotool). Готові файли «Зразок — …» до цих завдань збирає krita_dodatky6.py (функції plus_*).
Тексти: колоди klas6_i11.py … klas6_i15.py."""
import os
import random

from PIL import Image, ImageDraw, ImageFont

import grafika6 as g
import shary6 as h
from kritashot import kshot
from kritakroky import kk, box, row_box, TOOL, LAYERS, AWAY

BOLD = h.BOLD

# ================================================================ І-11 · шифровка
# Б — біле (порожнє), З — зелене, Ж — жовте, К — коричневе, Ч — червоне
COL = {"Б": (255, 255, 255, 255), "З": (46, 125, 79, 255), "Ж": (247, 206, 70, 255), "К": (122, 82, 48, 255),
       "Ч": (217, 52, 43, 255)}
COL_HEX = {k: "#%02X%02X%02X" % v[:3] for k, v in COL.items()}
COL_NAME = {"Б": "біле", "З": "зелене", "Ж": "жовте", "К": "коричневе", "Ч": "червоне"}
YALYNKA = ["БББЖЖБББ", "БББЗЗБББ", "ББЗЗЗЗББ", "БЗЗЗЗЗЗБ", "ББЗЗЗЗББ", "БЗЗЗЗЗЗБ", "ЗЗЗЗЗЗЗЗ", "БББККБББ"]
SERCE = ["ББББББББ", "БЧЧББЧЧБ", "ЧЧЧЧЧЧЧЧ", "ЧЧЧЧЧЧЧЧ", "БЧЧЧЧЧЧБ", "ББЧЧЧЧББ", "БББЧЧБББ", "ББББББББ"]


def rle(row):
    """«БББЖЖБББ» → «3Б 2Ж 3Б»."""
    out, k = [], 0
    while k < len(row):
        j = k
        while j < len(row) and row[j] == row[k]:
            j += 1
        out.append(f"{j - k}{row[k]}")
        k = j
    return " ".join(out)


def pairs(rows):
    return sum(len(rle(r).split()) for r in rows)


def pixel_png(rows, name, scale=1, transparent_b=False):
    hh, w = len(rows), len(rows[0])
    im = Image.new("RGBA", (w, hh), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == "Б" and transparent_b:
                continue
            im.putpixel((x, y), COL[ch])
    if scale > 1:
        im = im.resize((w * scale, hh * scale), Image.NEAREST)
    p = g.path(name)
    im.save(p)
    return p


# емодзі 12 × 12 (своє, у дусі перших емодзі 1999 року): Y — жовтий, K — чорний
EMOJI12 = ["...YYYYYY...", "..YYYYYYYY..", ".YYYYYYYYYY.", "YYYKYYYYKYYY", "YYYKYYYYKYYY", "YYYYYYYYYYYY",
           "YYYYYYYYYYYY", "YYKYYYYYYKYY", "YYYKYYYYKYYY", ".YYYKKKKYYY.", "..YYYYYYYY..", "...YYYYYY..."]
EMOJI12_COL = {"Y": "#F7CE46", "K": "#2F3033"}


# ================================================================ І-12 · сніжинка мультипензлем
SNIG_TOOL = (36, 235)                 # значок «Мультипензель» на панелі інструментів
SNIG_TAB = (1248, 62, 1362, 82)       # вкладка «Параметри інструмента»
SNIG_TYPE = (1184, 203, 1352, 224)    # «Тип:» → «Сніжинка»
SNIG_ORIGIN = (1180, 233, 1318, 251)  # «Показувати початок»
SNIG_HANDS = (1184, 321, 1352, 342)   # «Пензлі:» 6
CX, CY = 579, 405                     # центр полотна на екрані (полотно 800 × 800, масштаб 1,4 під HiDPI = 0,7)
SNIG_DOC = (299, 125, 859, 685)

# вкладка параметрів → «Тип» → третій пункт униз («Сніжинка») → «Показувати початок» → «Пензлі» 4 → 6
SNIG_SET = ["mousemove 1305 71", "click 1", "sleep 0.8", "mousemove 1266 213", "click 1", "sleep 0.6", "key Down",
            "key Down", "key Down", "key Return", "sleep 0.6", "mousemove 1190 242", "click 1", "sleep 0.3",
            "mousemove 1344 327", "click 1", "sleep 0.2", "click 1", "sleep 0.4"]


def _line(p, q, n=8):
    (x0, y0), (x1, y1) = p, q
    c = [f"mousemove {CX + x0} {CY + y0}", "mousedown 1"]
    for i in range(1, n + 1):
        t = i / n
        c.append(f"mousemove {int(CX + x0 + (x1 - x0) * t)} {int(CY + y0 + (y1 - y0) * t)}")
    return c + ["mouseup 1", "sleep 0.3"]


# один промінь угору з трьома гілочками — решту домальовує «Сніжинка» (6 променів, кожен ще й віддзеркалений)
SNIG_DRAW = (_line((0, -8), (0, -230)) + _line((0, -110), (-45, -160)) + _line((0, -170), (-35, -205))
             + _line((0, -60), (-30, -85)))
SNIG_ONE = _line((0, -8), (0, -230))


def snig_scene(bg=True, zoom=1.4):
    """zoom=1.4 — для чітких скрінів (scale=2); для зразків (kshot без scale) — zoom=0.7: те саме місце на екрані."""
    st = [{"new": [800, 800, "Сніжинка — Прізвище"] + ([] if bg else ["transparent"])},
          {"hide_docker": ["PresetDocker", "KisLayerBox"]}, {"zoom": zoom}, {"tool": "KisToolMultiBrush"},
          {"fg": "#2F6FB7"}, {"size": 14}]
    return st


def snig_how():
    """Куди натискати: інструмент, вкладка, тип «Сніжинка», початок, 6 пензлів, промінь від центру."""
    return kk(snig_scene(), SNIG_SET + SNIG_ONE + [AWAY], layout="row",
              parts=[(CX - 200, CY - 250, CX + 200, CY + 250), (0, 200, 62, 270), (1100, 56, 1366, 350)],
              marks=[(CX - 16, CY - 236, CX + 16, CY + 4, "right"), box(SNIG_TOOL, "right"), box(SNIG_TAB, "left"),
                     box(SNIG_TYPE, "left"), box(SNIG_ORIGIN, "left"), box(SNIG_HANDS, "bottom")],
              nums=(5, 1, 2, 3, 3, 4))


def snig_done():
    """Готова сніжинка — повний чіткий скрін (2732 × 1536); для kwin crop множте на 2."""
    return kshot(snig_scene(), SNIG_SET + SNIG_DRAW + [AWAY], scale=2)


# ================================================================ І-13 · дослід зі збільшенням
EXP_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">'
           '<circle cx="71" cy="50" r="19" fill="#2F6FB7"/></svg>')


def exp_raster():
    """Растрове коло 100 × 100 (як після еліптичного виділення й заливки) — ліворуч."""
    im = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((40, 124, 192, 276), fill="#F7CE46")
    p = g.path("doslid_rastr_100.png")
    im.resize((100, 100), Image.LANCZOS).save(p)
    return p


def exp_scene(scale=None, zoom=8):
    st = [{"new": [100, 100, "Дослід — Прізвище"]}, {"hide_docker": "PresetDocker"},
          {"png_layer": ["растрове коло", exp_raster()]}, {"svg": EXP_SVG, "name": "векторне коло"}]
    if scale:
        # «Фільтр: Авто» у вікні для такого збільшення бере «Найближчий сусідній» — растр стає сходинками
        st.append({"scale": [scale, scale], "filter": "NearestNeighbor"})
    return st + [{"zoom": zoom}]


IMG_MENU = (183, 1, 268, 20)              # меню «Зображення»
IMG_SCALE = (190, 281, 676, 304)          # «Масштабувати зображення до нового розміру…  Ctrl+Alt+I»
DLG_W = (594, 175, 694, 198)              # поле «Ширина» в «Розміри у пікселях»
DLG_OK = (744, 523, 826, 549)             # «Гаразд»


def exp_menu():
    return kk(exp_scene(), ["mousemove 225 10", "click 1", "sleep 1"], parts=[(170, 0, 690, 440)],
              marks=[box(IMG_MENU, "bottom"), box(IMG_SCALE, "right")], nums=(1, 2))


def exp_dialog():
    return kk(exp_scene() + [{"action": "imagesize", "async": True, "delay": 3000}],
              ["key ctrl+a", "type 1000", "key Tab", "sleep 0.8"], parts=[(408, 128, 940, 562)],
              marks=[box(DLG_W, "top"), box(DLG_OK, "left")], nums=(3, 4))


def exp_before():
    """Полотно 100 × 100 до збільшення: два кола поруч (повний чіткий скрін)."""
    return kshot(exp_scene(zoom=8), [AWAY], scale=2)


def exp_after():
    """Після «Масштабувати … 1000 × 1000»: растрове коло розмите, векторне рівне (повний чіткий скрін)."""
    return kshot(exp_scene(scale=1000, zoom=1.4), [AWAY], scale=2)


# ================================================================ І-14 · вимикач ночі
NIGHT_ORDER = [n for n in h.LAND if n != "підпис"]   # небо … дерево (без підпису)
NIGHT_BLUE = "#14204A"
Z14 = 0.7                                            # як у klas6_i14_shots: полотно + панель «Шари»


def stars_png():
    """Шар «зорі»: білі крапки-зорі в небі й місяць (як намалював би учень пензлем і заливкою)."""
    W, H = h.W, h.H
    im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for _ in range(40):
        x, y, r = rnd.randint(20, 2380), rnd.randint(20, 1050), rnd.choice([6, 7, 9, 11])
        if 1500 < x < 2200 and 380 < y < 620:
            continue                                  # не на хмарі
        d.ellipse((x - r, y - r, x + r, y + r), fill="#FFFFFF")
    d.ellipse((1880, 130, 2140, 390), fill="#F4E9B0")
    d.ellipse((1960, 110, 2200, 350), fill=(0, 0, 0, 0))  # серпик: вирізали кружечок
    p = g.path("zori.png")
    im.resize((W, H), Image.LANCZOS).save(p)
    return p


def night_steps(night=True, zoom=Z14, active="ніч", filled=False):
    """Краєвид із сімох шарів (без підпису) + «ніч» + «зорі». night=False — день (очі «ніч» і «зорі» вимкнено).
    filled=True — шар «ніч» уже залитий (для зразків); інакше заливку робить мишка (night_fill)."""
    paths = h.land_layers()
    st = [{"new": [h.W, h.H, "Краєвид — Прізвище"]}, {"hide_docker": "PresetDocker"}, {"drop_bg": True}]
    st += [{"png_layer": [n, paths[n]]} for n in NIGHT_ORDER]
    if filled:
        p = g.path("nich.png")
        Image.new("RGBA", (h.W, h.H), NIGHT_BLUE).save(p)
        st.append({"png_layer": ["ніч", p]})
    else:
        st.append({"layer": "ніч"})
    st += [{"opacity": ["ніч", 70]}, {"png_layer": ["зорі", stars_png()]}]
    st += [{"hide": "сонце"}] if night else [{"hide": "ніч"}, {"hide": "зорі"}]
    return st + [{"zoom": zoom}, {"active": active}, {"fg": NIGHT_BLUE}, {"tool": "KritaFill/KisToolFill"}]


DOC14 = h.doc_rect(Z14)
NIGHT_CLICK = (DOC14[0] + 90, DOC14[1] + 60)
night_fill = [f"mousemove {NIGHT_CLICK[0]} {NIGHT_CLICK[1]}", "click 1", "sleep 1.5", AWAY]
PANEL14 = (1100, 336, 1366, 742)


def night_how(zoom=1.0):
    """Куди натискати: полотно (масштаб 1,0 — більше) + панель «Шари» з номерами кроків."""
    doc = h.doc_rect(zoom)
    click = (doc[0] + 120, doc[1] + 80)
    fill = [f"mousemove {click[0]} {click[1]}", "click 1", "sleep 1.5", AWAY]
    # рядки панелі зверху вниз: 0 зорі · 1 ніч · 2 дерево · 3 будинок · 4 хмара · 5 сонце · 6 трава · 7 небо
    return kk(night_steps(zoom=zoom), fill, layout="row",
              parts=[doc, (0, 350, 62, 384), PANEL14],
              marks=[(click[0] - 16, click[1] - 16, click[0] + 16, click[1] + 16, "bottom"),
                     box(TOOL["Заливка"], "right"), box(LAYERS["+"], "top"), row_box(1, "name", "right"),
                     box(LAYERS["Непрозорість"], "left"), row_box(0, "name", "right"), row_box(5, "eye", "left")],
              nums=(2, 2, 1, 1, 3, 4, 5))


def night_doc(night=True):
    """Лише полотно (день або ніч) — для «до і після»."""
    if night:
        return kk(night_steps(), night_fill, parts=[DOC14])
    return kk(night_steps(night=False, active="дерево"), [AWAY], parts=[DOC14])


# ================================================================ І-15 · листівка-привітання
CARD_BASE = ["фон", "сніг", "ялинка", "сніжинки"]   # шари листівки з І-14 (krita_dodatky6.card_layers), без напису


def greeting_svg(line1="З Новим роком!", line2="Бабусі й дідусеві — від Олі"):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="900" viewBox="0 0 1200 900">'
            f'<text x="600" y="150" text-anchor="middle" style="font-family:DejaVu Sans;font-weight:bold;'
            f'font-size:100px;fill:#F7CE46;stroke:#1F2A44;stroke-width:6px;paint-order:stroke">{line1}</text>'
            f'<text x="600" y="830" text-anchor="middle" style="font-family:DejaVu Sans;font-size:52px;'
            f'fill:#1F2A44">{line2}</text></svg>')


def card_steps(zoom=Z14, active="привітання"):
    from krita_dodatky6 import card_layers
    cl = card_layers()
    st = [{"new": [1200, 900, "Листівка — Прізвище"]}, {"hide_docker": "PresetDocker"}, {"drop_bg": True}]
    st += [{"png_layer": [n, cl[n]]} for n in CARD_BASE]
    st += [{"opacity": ["сніжинки", 70]}, {"svg": greeting_svg(), "name": "привітання"}]
    return st + [{"zoom": zoom}, {"active": active}]


def card_shot(zoom=1.0):
    """Листівка з написом: (полотно, рядки панелі «Шари» з позначеним шаром «привітання»)."""
    st = card_steps(zoom=zoom)
    return (kk(st, [AWAY], parts=[h.doc_rect(zoom)]),
            kk(st, [AWAY], parts=[(1100, 425, 1366, 560)], marks=[row_box(0, "row", "right")], nums=False))


if __name__ == "__main__":
    print("ялинка:", [rle(r) for r in YALYNKA], pairs(YALYNKA))
    print("сердечко:", [rle(r) for r in SERCE], pairs(SERCE))
    for f in (snig_how, snig_done, exp_menu, exp_dialog, exp_before, exp_after, night_how,
              lambda: night_doc(True), lambda: night_doc(False), card_shot):
        print(f())
