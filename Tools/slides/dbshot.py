"""Справжні скриншоти DB Browser for SQLite з українським інтерфейсом (9 клас, тема «Бази даних», SQL).

Як працює: Xvfb 2732 × 1536 → sqlitebrowser (Qt, масштаб 2 — тобто екран 1366 × 768 «точок») відкриває копію бази,
закриває зайві панелі праворуч, відкриває вкладку, вставляє SQL через буфер обміну й натискає Ctrl + Enter.

    from dbshot import dbshot, dk
    png = dbshot("biblioteka.db", sql="SELECT * FROM books;")          # вкладка «Виконати SQL» з результатом
    png = dbshot("biblioteka.db", tab="дані", table="books")             # вкладка «Переглянути дані»
    png = dk(png, parts=[(0, 0, 900, 500)], marks=[(…, "right")])        # шматки з рамками й номерами

Потрібно: sqlitebrowser, xvfb, xdotool, xclip, imagemagick (усе є в apt)."""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time

from PIL import Image

from kroky import compose

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("SLIDES_CACHE", os.path.join(tempfile.gettempdir(), "slides-cache"))
SCREEN = (1366, 768)
# вкладки (центри в точках екрана, вікно розгорнуте на весь екран, панелі праворуч закрито)
TAB = {"структура": (60, 80), "дані": (186, 80), "прагма": (318, 80), "sql": (440, 80)}
CONF = "[General]\nlanguage=uk_UA\n[checkversion]\nenabled=false\n[editor]\nfont=Roboto Mono\nfontsize={fs}\n[log]\nfontsize=11\n"


def dbshot(db, sql=None, tab="sql", xdo=None, fs=15, wait=0.8, run=True, split=None):
    """PNG усього вікна (2732 × 1536). db — файл бази (працюємо з копією). xdo — додаткові дії в точках екрана."""
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5(json.dumps([hashlib.md5(open(db, "rb").read()).hexdigest(), sql, tab, xdo, fs, run, split, TAB, CONF, 6],
                                 ensure_ascii=False).encode()).hexdigest()[:16]
    png = os.path.join(CACHE, "db-" + key + ".png")
    if os.path.exists(png):
        return png
    home = tempfile.mkdtemp(prefix="dbshot-")
    os.makedirs(home + "/.config/sqlitebrowser")
    open(home + "/.config/sqlitebrowser/sqlitebrowser.conf", "w").write(CONF.format(fs=fs))
    work = os.path.join(home, os.path.basename(db))
    shutil.copy(db, work)
    disp = ":%d" % (700 + int(key[:4], 16) % 250)
    env = dict(os.environ, HOME=home, DISPLAY=disp, QT_SCALE_FACTOR="2", LANG="uk_UA.UTF-8", XDG_RUNTIME_DIR=home)
    null = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    xv = subprocess.Popen(["Xvfb", disp, "-screen", "0", "2732x1536x24", "-nolisten", "tcp"], **null)
    time.sleep(1)
    app = subprocess.Popen(["sqlitebrowser", work], env=env, cwd=home, **null)

    def x(*a):
        subprocess.run(["xdotool", *map(str, a)], env=env, check=False, **null)

    def click(px, py, n=1):
        x("mousemove", int(px * 2), int(py * 2))
        x("click", "--repeat", n, "--delay", 80, 1)
        time.sleep(0.35)

    try:
        for _ in range(60):
            time.sleep(0.4)
            r = subprocess.run(["xdotool", "search", "--name", "DB Browser for SQLite - "], env=env, capture_output=True, text=True)
            if r.stdout.split():
                break
        win = r.stdout.split()[-1]
        time.sleep(1.2)
        x("windowmove", win, 0, 0), x("windowsize", win, 2732, 1536), x("windowfocus", win)
        time.sleep(1.2)
        # панелі праворуч закриває «Вид»: клацаємо хрестики, доки вони є (правий верхній кут і нижня панель)
        close_docks(env, click)
        click(*TAB[tab])
        time.sleep(0.6)
        if sql:
            p = subprocess.Popen(["xclip", "-selection", "clipboard"], stdin=subprocess.PIPE, env=env, **null)
            p.stdin.write(sql.encode()), p.stdin.close()
            time.sleep(0.4)
            click(700, 220)
            x("key", "ctrl+a"), x("key", "ctrl+v")
            time.sleep(0.5)
            if run:
                x("key", "ctrl+Return")
                time.sleep(1.0)
        for c in xdo or []:
            q = c.split()
            if q[0] == "sleep":
                time.sleep(float(q[1]))
            elif q[0] == "click":
                click(float(q[1]), float(q[2]), int(q[3]) if len(q) > 3 else 1)
            elif q[0] == "move":
                x("mousemove", int(float(q[1]) * 2), int(float(q[2]) * 2))
            elif q[0] == "drag":
                a = [int(float(v) * 2) for v in q[1:5]]
                x("mousemove", a[0], a[1]), x("mousedown", 1)
                for k in (.3, .6, 1):
                    x("mousemove", int(a[0] + (a[2] - a[0]) * k), int(a[1] + (a[3] - a[1]) * k))
                    time.sleep(.1)
                x("mouseup", 1)
            else:
                x(*q)
            time.sleep(0.3)
        if not xdo:
            x("mousemove", 2700, 1500)
        time.sleep(wait)
        subprocess.run(["import", "-window", "root", png], env=env, check=True)
    finally:
        app.kill(), xv.kill()
        app.wait(), xv.wait()
        shutil.rmtree(home, ignore_errors=True)
    return png


def close_docks(env, click):
    """Закрити панелі праворуч («Редагування комірки БД», «Віддалений», «Схема БД»…): хрестик завжди в тому самому кутку."""
    for _ in range(5):
        click(1357, 71)
        time.sleep(0.25)


def dk(png, parts=((0, 0, 1366, 768),), marks=(), nums=None, layout=None):
    """Справжній скрін → шматки (у точках) → помаранчеві рамки з номерами."""
    h = hashlib.md5(json.dumps([png, list(parts), list(marks), nums, layout], ensure_ascii=False).encode()).hexdigest()[:14]
    out = os.path.join(CACHE, f"dkroky-{h}.png")
    if not os.path.exists(out):
        im = Image.open(png).convert("RGB")
        compose([(tuple(p), im.crop(tuple(int(v * 2) for v in p))) for p in parts], list(marks), nums, layout == "row", out, "db")
    open(out + ".title", "w").write("DB Browser")
    return out
