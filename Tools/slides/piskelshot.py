"""Справжні скріни Piskel (7 клас, анімація). Інтерфейс Piskel лише англійський, тому поруч на слайді — переклад кнопок.

Збірка: git clone https://github.com/piskelapp/piskel && npm ci --ignore-scripts && npm run build → PISKEL=…/dest/prod
    pk = Piskel(); pk.load(frames, fps=8); png = pk.snap("ім’я")     — frames: список PIL-зображень однакового розміру
Координати — у точках вікна 1366 × 768, PNG удвічі більший; рамки з номерами — appshot.ak()."""
import base64
import http.server
import io
import os
import threading

from deck import SHOT_CACHE

ROOT = os.environ.get("PISKEL", "/home/claude/piskel/dest/prod")


class Piskel:
    def __init__(self):
        from playwright.sync_api import sync_playwright

        class H(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **k):
                super().__init__(*a, directory=ROOT, **k)

            def log_message(self, *a):
                pass
        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.pw = sync_playwright().start()
        self.br = self.pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        self.pg = self.br.new_page(viewport={"width": 1366, "height": 768}, device_scale_factor=2)
        self.pg.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url or r.request.url.startswith(("data:", "blob:")) else r.abort())
        self.pg.goto(f"http://127.0.0.1:{self.srv.server_address[1]}/index.html", wait_until="domcontentloaded")
        self.pg.wait_for_function("!!(window.pskl && pskl.app && pskl.app.piskelController)", timeout=20000)
        self.pg.wait_for_timeout(800)

    def load(self, frames, fps=8, names="Кадри"):
        w, h = frames[0].size
        from PIL import Image
        sheet = Image.new("RGBA", (w * len(frames), h))
        for i, f in enumerate(frames):
            sheet.paste(f, (i * w, 0))
        b = io.BytesIO()
        sheet.save(b, "PNG")
        self.pg.evaluate("""([src, w, h, n, fps]) => new Promise(ok => { const im = new Image(); im.onload = () => {
            const fr = []; for (let i = 0; i < n; i++) { const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(im, -i * w, 0); fr.push(pskl.utils.FrameUtils.createFromImage(c)); }
            const layer = pskl.model.Layer.fromFrames('Шар 1', fr);
            const p = pskl.model.Piskel.fromLayers([layer], fps, {name: "Моя анімація", description: "", isPublic: false});
            pskl.app.piskelController.setPiskel(p); pskl.app.piskelController.setFPS(fps); ok(1); }; im.src = src; })""",
                         ["data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), w, h, len(frames), fps])
        self.pg.wait_for_timeout(700)

    def js(self, s):
        r = self.pg.evaluate(s)
        self.pg.wait_for_timeout(400)
        return r

    def click(self, x, y, wait=500):
        self.pg.mouse.click(x, y)
        self.pg.wait_for_timeout(wait)

    def snap(self, name):
        p = os.path.join(SHOT_CACHE, f"piskel-{name}.png")
        self.pg.mouse.move(700, 760)
        self.pg.wait_for_timeout(300)
        self.pg.screenshot(path=p)
        return p

    def close(self):
        self.br.close()
        self.pw.stop()
        self.srv.shutdown()
