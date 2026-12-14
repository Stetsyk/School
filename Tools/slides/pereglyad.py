"""Перегляд колоди: кожен слайд HTML-презентації → PNG (усе, що з’являється по кліку, уже показано).
Для перевірки після збирання: чи нічого не налазить, чи читається текст, чи на практичних слайдах усе потрібне.

    python3 Tools/slides/pereglyad.py "Презентації уроків/6 клас/Урок І-12. ….html" [тека] [--sheet]

--sheet — ще й один аркуш-огляд з мініатюрами всіх слайдів (_ogliad.png). Потрібен Chrome (/usr/bin/google-chrome)."""
import os
import re
import sys
import tempfile

from playwright.sync_api import sync_playwright


def render(html_path, out_dir=None, scale=0.5):
    src = open(html_path, encoding="utf-8").read()
    head = src[:src.find("<main")]
    head = re.sub(r"<script\b.*?</script>", "", head, flags=re.S)
    slides = re.findall(r'(<div class="slide" data-canvas-width.*?)</div></div></section>', src, flags=re.S)
    out_dir = out_dir or os.path.join(tempfile.gettempdir(), "pereglyad", os.path.basename(html_path)[:-5])
    os.makedirs(out_dir, exist_ok=True)
    css = ("<style>html,body{margin:0;padding:0;background:#fff}[data-frame-id]{opacity:1!important;"
           "transform:none!important;visibility:visible!important}</style>")
    paths = []
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=scale)
        for i, sl in enumerate(slides, 1):
            page = os.path.join(out_dir, "_slide.html")
            open(page, "w", encoding="utf-8").write(head + css + "</head><body>" + sl + "</body></html>")
            pg.goto("file://" + page)
            pg.wait_for_timeout(250)
            png = os.path.join(out_dir, f"{i:02d}.png")
            pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": 1920, "height": 1080})
            paths.append(png)
        br.close()
    return paths


def sheet(paths, out, cols=3, w=640):
    from PIL import Image
    h = w * 9 // 16
    rows = (len(paths) + cols - 1) // cols
    im = Image.new("RGB", (cols * (w + 10), rows * (h + 10)), "#888")
    for k, p in enumerate(paths):
        im.paste(Image.open(p).convert("RGB").resize((w, h)), ((k % cols) * (w + 10), (k // cols) * (h + 10)))
    im.save(out)
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ps = render(args[0], args[1] if len(args) > 1 else None)
    print(os.path.dirname(ps[0]), len(ps))
    if "--sheet" in sys.argv:
        print(sheet(ps, os.path.join(os.path.dirname(ps[0]), "_ogliad.png")))
