"""Додатки до колод 6 класу (Krita, уроки І-11…І-15): готові зразки виконаних завдань — справжні файли Krita.

Кожен зразок збирає справжня Krita під Xvfb (kritashot.kshot(..., save=[...])): створює документ, кладе шари
(растрові — з малюнків grafika6/shary6, векторні — з SVG, тож у .kra вони лишаються фігурами), а коло-заливку й
мазки пензля робить мишкою (xdotool), і сама зберігає робочий .kra та експортує PNG.
Учитель відкриває файл у Krita й показує учням, яким має бути результат.

Запуск: python3 Tools/slides/krita_dodatky6.py [І-11] — зразки уроку І-11; «plus» — зразок «Шифровки» (krita_plus6).
Зразки уроків І-12…І-15 (переробка грудня 2026) зберігає сама колода — python3 Tools/slides/klas6_i12.py … i15.py.
Файли: «Презентації уроків/6 клас/Додатки/Урок І-xx. …/Зразок — ….kra | .png»."""
import os
import sys

from PIL import Image, ImageDraw

from deck import REPO
import grafika6 as g
import shary6 as h
from kritashot import kshot

OUT = os.path.join(REPO, "Презентації уроків", "6 клас", "Додатки")
LESSON = {
    "І-11": "Урок І-11. Растрова та векторна графіка",
    "І-12": "Урок І-12. Растрові зображення в Krita",
    "І-13": "Урок І-13. Векторні зображення в Krita",
    "І-14": "Урок І-14. Шари в Krita",
    "І-15": "Урок І-15. Текст у зображеннях. Підсумок",
}
AWAY = "mousemove 1300 740"


def make(lesson, name, steps, xdo=None):
    """Справжня Krita виконує кроки (і мишку), потім зберігає «Зразок — name».kra і .png."""
    d = os.path.join(OUT, LESSON[lesson])
    os.makedirs(d, exist_ok=True)
    base = os.path.join(d, f"Зразок — {name}")
    for ext in (".kra", ".png"):
        if os.path.exists(base + ext):
            os.remove(base + ext)
    kshot(steps, (xdo or []) + [AWAY], save=[{"save_kra": base + ".kra"}, {"export_png": base + ".png"}])
    ok = os.path.exists(base + ".kra") and os.path.exists(base + ".png")
    print(("✓ " if ok else "✗ ") + base)
    return base


def pixel_art(rows, colors, name):
    """Піксель-арт 1:1 (рядки символів → пікселі), прозоре тло."""
    hgt, w = len(rows), len(rows[0])
    im = Image.new("RGBA", (w, hgt), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in colors:
                im.putpixel((x, y), colors[ch])
    p = g.path(name)
    im.save(p)
    return p


SMILE16 = ["................",
           ".....######.....",
           "...##YYYYYY##...",
           "..#YYYYYYYYYY#..",
           ".#YYYYYYYYYYYY#.",
           ".#YYYKYYYYKYYY#.",
           "#YYYYKYYYYKYYYY#",
           "#YYYYYYYYYYYYYY#",
           "#YYYYYYYYYYYYYY#",
           "#YYPYYYYYYYYPYY#",
           "#YYYKYYYYYYKYYY#",
           ".#YYYKKKKKKYYY#.",
           ".#YYYYYYYYYYYY#.",
           "..#YYYYYYYYYY#..",
           "...##YYYYYY##...",
           ".....######....."]
CAT16 = ["................",
         "..#..........#..",
         "..##........##..",
         "..#O#......#O#..",
         "..#OO######OO#..",
         "..#OOOOOOOOOO#..",
         ".#OOGOOOOOOGOO#.",
         ".#OOGOOOOOOGOO#.",
         ".#OOOOOPPOOOOO#.",
         ".#OOOOOOOOOOOO#.",
         "..#OOO#OO#OOO#..",
         "...##OOOOOO##...",
         "....#OOOOOO#....",
         "...#OO#OO#OO#...",
         "...##########...",
         "................"]
PX = {"#": (47, 48, 51, 255), "Y": (247, 206, 70, 255), "K": (47, 48, 51, 255), "P": (242, 140, 150, 255),
      "O": (232, 136, 54, 255), "G": (78, 143, 74, 255)}


def new_with(w, hgt, title, layers, bg=True):
    """Новий документ і растрові шари з картинок [(назва, шлях)]."""
    st = [{"new": [w, hgt, title] + ([] if bg else ["transparent"])}]
    if not bg:
        st.append({"drop_bg": True})
    st += [{"png_layer": [n, p]} for n, p in layers]
    return st + [{"zoom": 1.0}]


def full(w, hgt, src, name):
    """Картинку src (меншу) кладемо на прозорий аркуш w × hgt у ту саму точку — для png_layer."""
    im = Image.new("RGBA", (w, hgt), (0, 0, 0, 0))
    im.alpha_composite(Image.open(src).convert("RGBA"))
    p = g.path(name)
    im.save(p)
    return p


# ---------------------------------------------------------------- І-11
def i11():
    heart = g.pixel_heart()                         # 8 × 8, біле тло, червоне сердечко за диктантом
    make("І-11", "піксельне сердечко 8 × 8", new_with(8, 8, "Сердечко", [("сердечко", heart)], bg=False))

    make("І-11", "смайлик 16 × 16 (рівень 2)",
         new_with(16, 16, "Смайлик", [("смайлик", pixel_art(SMILE16, PX, "pix_smile16.png"))], bg=False))
    make("І-11", "піксельний кіт 16 × 16 (рівень 3)",
         new_with(16, 16, "Кіт", [("кіт", pixel_art(CAT16, PX, "pix_cat16.png"))], bg=False))
    # 8 × 8 і 16 × 16 на проєкторі — крихітні; поруч збільшена копія для показу (піксель → квадрат)
    d = os.path.join(OUT, LESSON["І-11"])
    for n in ("піксельне сердечко 8 × 8", "смайлик 16 × 16 (рівень 2)", "піксельний кіт 16 × 16 (рівень 3)"):
        im = Image.open(os.path.join(d, f"Зразок — {n}.png"))
        k = 480 // im.width
        im.resize((im.width * k, im.height * k), Image.NEAREST).save(os.path.join(d, f"Зразок — {n} — збільшено.png"))


# ---------------------------------------------------------------- І-12 … І-15
# З грудня 2026 зразки уроків І-12…І-15 робить сама колода: увесь проєкт уроку проходить справжня Krita мишкою
# (krita_proekty6.winter_run / house_run / farm_run / card_run), і в тому самому прогоні зберігає «Зразок — ….kra»
# і PNG (а для І-14 ще «Заготовка — Ферма.kra»). Запуск: python3 Tools/slides/klas6_i12.py (… i15.py).


# ---------------------------------------------------------------- нові завдання (krita_plus6.py, грудень 2026)
def plus_i11():
    import krita_plus6 as P
    name = "піксельна ялинка 8 × 8 (шифровка)"
    make("І-11", name, new_with(8, 8, "Ялинка", [("ялинка", P.pixel_png(P.YALYNKA, "yalynka_8.png"))], bg=False))
    d = os.path.join(OUT, LESSON["І-11"])
    im = Image.open(os.path.join(d, f"Зразок — {name}.png"))
    im.resize((480, 480), Image.NEAREST).save(os.path.join(d, f"Зразок — {name} — збільшено.png"))


PLUS = {"І-11": plus_i11}
ALL = {"І-11": i11}            # І-12…І-15 — див. вище: зразки робить сама колода

if __name__ == "__main__":
    # python3 krita_dodatky6.py [І-12 …] — усі зразки уроку; «plus» — лише зразки нових завдань (krita_plus6)
    args = sys.argv[1:]
    if args == ["plus"]:
        for f in PLUS.values():
            f()
    else:
        for k in (args or ALL):
            ALL[k]()
            PLUS[k]()


def zrazky_slide(d, lesson, notes=""):
    """Слайд «Готові зразки»: мініатюри PNG із «Додатків» і назви файлів (.kra відкривається в Krita з усіма шарами).
    Ставимо перед «Як оцінюємо». Якщо зразків ще не зроблено — слайда немає."""
    import glob
    from deck import data_uri, INK2
    folder = os.path.join(OUT, LESSON[lesson])
    pngs = [p for p in sorted(glob.glob(os.path.join(folder, "Зразок — *.png"))) if "збільшено" not in p and "порожніх" not in p]
    if not pngs:
        return None
    s = d.slide("Готові зразки",
                (notes or "Готові файли, зроблені в Krita, — у сховищі: «Презентації уроків/6 клас/Додатки/"
                 + LESSON[lesson] + "». Відкрийте .kra у Krita (Файл → Відкрити) — видно всі шари, можна показати, "
                 "як зроблено. PNG — просто картинка результату.\nПоказуємо зразок перед самостійною роботою або "
                 "наприкінці для самоперевірки."))
    s.h2("Готові зразки")
    s.sub("Файли — у папці <b>Додатки / " + LESSON[lesson] + "</b>: .kra (з шарами) і .png")
    n = len(pngs)
    cols = min(n, 4 if n > 3 else n)
    rows = (n + cols - 1) // cols
    cw = (1664 - 40 * (cols - 1)) // cols
    chh = (700 - 30 * (rows - 1)) // rows
    for i, p in enumerate(pngs[:8]):
        x = 128 + (i % cols) * (cw + 40)
        y = 290 + (i // cols) * (chh + 30)
        big = p[:-4] + " — збільшено.png"
        src = big if os.path.exists(big) else p
        ih = chh - 70
        pix = "image-rendering:pixelated;" if os.path.exists(big) else ""
        s.raw(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{cw}px;height:{ih}px;'
              f'background:repeating-conic-gradient(#e6e8ec 0% 25%, #fff 0% 50%) 50%/24px 24px;'
              f'border:2px solid #2F3033;border-radius:10px;overflow:hidden;box-sizing:border-box;display:flex;'
              f'align-items:center;justify-content:center"><img alt="" src="{data_uri(src)}" '
              f'style="max-width:100%;max-height:100%;{pix}"></div>')
        name = os.path.basename(p)[len("Зразок — "):-4]
        s.text(x, y + ih + 8, cw, 60, name, size=22 if cols > 3 else 25, color=INK2, align="center", lh=1.15)
    return s
