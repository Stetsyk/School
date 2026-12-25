"""Офлайн-тренажери до теми «Інформаційна безпека» (9 клас): один файл .html, без інтернету й установлення.
html(назва) — готовий текст сторінки (спільні стилі base.css вставлено всередину)."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def html(name):
    css = open(os.path.join(HERE, "base.css"), encoding="utf-8").read()
    return open(os.path.join(HERE, name + ".html"), encoding="utf-8").read().replace("/*BASE*/", css)


def shot(name, js=None, size=(1000, 640), clip=None, wait=0):
    """PNG сторінки-тренажера (справжній браузер, подвійна чіткість); js — дії на сторінці перед знімком."""
    import hashlib
    import tempfile
    from playwright.sync_api import sync_playwright
    cache = os.environ.get("SLIDES_CACHE", os.path.join(tempfile.gettempdir(), "slides-cache"))
    os.makedirs(cache, exist_ok=True)
    t = html(name)
    out = os.path.join(cache, "tren-" + hashlib.md5((t + str((js, size, clip, wait))).encode()).hexdigest()[:14] + ".png")
    if not os.path.exists(out):
        src = out[:-4] + ".html"
        open(src, "w", encoding="utf-8").write(t)
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
            pg = b.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=2, locale="uk-UA", timezone_id="Europe/Kyiv")
            pg.goto("file://" + src)
            if js:
                pg.evaluate(js)
                pg.wait_for_timeout(300 + wait)
            pg.screenshot(path=out, clip=dict(zip(("x", "y", "width", "height"), clip)) if clip else None)
            b.close()
    return out
