"""Справжні скриншоти налаштувань Chrome з українським інтерфейсом (9 клас, «Інформаційна безпека»).

    from chromeshot import cshot, ck
    png = cshot("chrome://settings/security")                      # 2732 × 1536, координати в точках 1366 × 768
    png = ck(png, parts=[(0, 0, 700, 400)], marks=[(x0, y0, x1, y1, "right")])
xdo — дії в точках екрана: "click x y", "move x y", "scroll n", "key ctrl+h", "sleep 1". Також знімає будь-який .html (file://…)."""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time

from PIL import Image

from kroky import compose

CACHE = os.environ.get("SLIDES_CACHE", os.path.join(tempfile.gettempdir(), "slides-cache"))


def cshot(url, xdo=None, wait=3.0, size=(1366, 768), app=False):
    os.makedirs(CACHE, exist_ok=True)
    extra = hashlib.md5(open(url[7:], "rb").read()).hexdigest() if url.startswith("file://") else ""
    key = hashlib.md5(json.dumps([url, xdo, wait, size, app, extra, 5], ensure_ascii=False).encode()).hexdigest()[:16]
    png = os.path.join(CACHE, "chrome-" + key + ".png")
    if os.path.exists(png):
        return png
    home = tempfile.mkdtemp(prefix="cshot-")
    disp = ":%d" % (1000 + int(key[:4], 16) % 400)
    env = dict(os.environ, HOME=home, DISPLAY=disp, LANG="uk_UA.UTF-8", LANGUAGE="uk", XDG_RUNTIME_DIR=home)
    null = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    W, H = size[0] * 2, size[1] * 2
    xv = subprocess.Popen(["Xvfb", disp, "-screen", "0", f"{W}x{H}x24", "-nolisten", "tcp"], **null)
    time.sleep(1)
    cmd = ["google-chrome", "--no-sandbox", "--no-first-run", "--no-default-browser-check", "--disable-search-engine-choice-screen", "--lang=uk", "--accept-lang=uk",
           "--force-device-scale-factor=2", "--window-position=0,0", f"--window-size={size[0]},{size[1]}", "--test-type", "--disable-features=Translate,TranslateUI",
           "--user-data-dir=" + home + "/p", ("--app=" + url) if app else ("about:blank" if url.startswith("chrome://") else url)]
    app_ = subprocess.Popen(cmd, env=env, **null)

    def x(*a):
        subprocess.run(["xdotool", *map(str, a)], env=env, check=False, **null)
    try:
        time.sleep(6)
        if url.startswith("chrome://"):      # службові сторінки Chrome відкриває лише з адресного рядка
            x("key", "ctrl+l"), time.sleep(.3)
            x("type", "--delay", 30, url), x("key", "Return")
        time.sleep(wait)
        for c in xdo or []:
            q = c.split()
            if q[0] == "sleep":
                time.sleep(float(q[1]))
            elif q[0] in ("click", "move"):
                x("mousemove", int(float(q[1]) * 2), int(float(q[2]) * 2))
                if q[0] == "click":
                    time.sleep(.2)
                    x("click", 1)
            elif q[0] == "scroll":
                x("click", "--repeat", abs(int(q[1])), "--delay", 40, 5 if int(q[1]) > 0 else 4)
            else:
                x(*q)
            time.sleep(0.7)
        time.sleep(0.6)
        subprocess.run(["import", "-window", "root", png], env=env, check=True)
    finally:
        app_.kill(), xv.kill()
        app_.wait(), xv.wait()
        subprocess.run(["pkill", "-f", home], check=False)
        time.sleep(.3)
        shutil.rmtree(home, ignore_errors=True)
    return png


def ck(png, parts=((0, 0, 1366, 768),), marks=(), nums=None, layout=None):
    h = hashlib.md5(json.dumps([png, list(parts), list(marks), nums, layout], ensure_ascii=False).encode()).hexdigest()[:14]
    out = os.path.join(CACHE, f"ckroky-{h}.png")
    if not os.path.exists(out):
        im = Image.open(png).convert("RGB")
        compose([(tuple(p), im.crop(tuple(int(v * 2) for v in p))) for p in parts], list(marks), nums, layout == "row", out, "chrome")
    open(out + ".title", "w").write("Chrome")
    return out
