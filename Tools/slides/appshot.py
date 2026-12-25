"""Справжні скріни Audacity та OpenShot з українським інтерфейсом (7 клас, розділ «Об’єкти мультимедіа»).

    from appshot import App
    with App("audacity", ["/шлях/звук.wav"]) as a:
        a.click(560, 86); snap = a.snap("ефекти")          # координати — у точках екрана 1366 × 768, PNG удвічі більший
Помаранчеві рамки з номерами — ak(png, parts, marks) (той самий kroky.compose, що й для Krita та Google Документів).
Потрібні: audacity, openshot-qt, openbox, xdotool, imagemagick, xvfb, language-pack-uk. Якщо меню англійською —
audacity.mo дістати з deb-пакета audacity-data (див. kritashot.py)."""
import hashlib
import json
import os
import subprocess
import tempfile
import time

from PIL import Image

from kroky import compose

CACHE = os.environ.get("SLIDES_CACHE", os.path.join(tempfile.gettempdir(), "slides-cache"))
CFG = {
    "audacity": "[Version]\nMajor=3\nMinor=4\nMicro=2\n[Locale]\nLanguage=uk\n[GUI]\nShowSplashScreen=0\n",
}


class App:
    def __init__(self, app, files=(), wait=None, disp=None, home=None):
        self.app, self.files = app, [os.path.abspath(f) for f in files]
        self.wait = wait or {"audacity": 12, "openshot": 22}[app]
        self.disp = disp or f":{90 + os.getpid() % 400}"
        self.home = home or tempfile.mkdtemp(prefix="appshot")

    def __enter__(self):
        os.makedirs(self.home + "/.config/audacity", exist_ok=True)
        os.makedirs(self.home + "/.audacity-data", exist_ok=True)
        os.makedirs(CACHE + "/app", exist_ok=True)
        if self.app == "audacity":
            open(self.home + "/.config/audacity/audacity.cfg", "w").write(CFG["audacity"])
        open(self.home + "/.asoundrc", "w").write("pcm.!default { type null }\nctl.!default { type null }\n")
        os.makedirs(self.home + "/.openshot_qt", exist_ok=True)
        st = json.load(open("/usr/lib/python3/dist-packages/openshot_qt/settings/_default.settings"))
        over = {"tutorial_enabled": False, "send_metrics": False, "default-language": "uk", "autosave-interval": 60, "hw-decoder": "0", "tutorial_ids": "", "unique_install_id": "x"}
        for q in st:
            if q.get("setting") in over:
                q["value"] = over[q["setting"]]
        json.dump(st, open(self.home + "/.openshot_qt/openshot.settings", "w"))
        self.env = dict(os.environ, HOME=self.home, DISPLAY=self.disp, LANG="uk_UA.UTF-8", LC_ALL="uk_UA.UTF-8", LANGUAGE="uk",
                        GDK_SCALE="2", QT_SCALE_FACTOR="2", QT_AUTO_SCREEN_SCALE_FACTOR="0", LIBGL_ALWAYS_SOFTWARE="1", XDG_RUNTIME_DIR=self.home, TMPDIR=self.home)
        self.env.pop("XDG_CONFIG_HOME", None)
        self.x = subprocess.Popen(["Xvfb", self.disp, "-screen", "0", "2732x1536x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
        self.wm = subprocess.Popen(["openbox"], env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cmd = ["audacity"] if self.app == "audacity" else ["/usr/bin/python3.12", "/usr/bin/openshot-qt"]
        self.p = subprocess.Popen(cmd + self.files, env=self.env, stdout=open(self.home + "/log", "w"), stderr=subprocess.STDOUT)
        time.sleep(self.wait)
        if self.app == "audacity":
            self.sh("wmctrl", "-c", "Ласкаво")
            time.sleep(1)
        self.maximize({"audacity": "Audacity", "openshot": "OpenShot"}[self.app])
        if self.files:
            self.maximize(os.path.splitext(os.path.basename(self.files[0]))[0])
        return self

    def __exit__(self, *a):
        for q in (self.p, self.wm, self.x):
            q.kill()
            q.wait()

    def sh(self, *a):
        return subprocess.run(a, env=self.env, capture_output=True, text=True).stdout

    def xdo(self, s, wait=.35):
        self.sh("xdotool", *s.split())
        time.sleep(wait)

    def move(self, x, y, wait=.3):
        self.xdo(f"mousemove {int(x * 2)} {int(y * 2)}", wait)

    def click(self, x, y, b=1, n=1, wait=.5):
        self.move(x, y, .15)
        self.xdo(f"click --repeat {n} --delay 90 {b}", wait)

    def drag(self, x0, y0, x1, y1, wait=.5, n=12):
        self.move(x0, y0, .2)
        self.xdo("mousedown 1", .15)
        for i in range(1, n + 1):
            self.move(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, .03)
        time.sleep(.15)
        self.xdo("mouseup 1", wait)

    def key(self, k, wait=.4):
        self.xdo("key " + k, wait)

    def type(self, t, wait=.4):
        """Кирилиця — через буфер обміну не йде, тому xdotool type з паузами."""
        self.sh("xdotool", "type", "--delay", "60", t)
        time.sleep(wait)

    def maximize(self, title=None):
        self.sh("wmctrl", "-r", title or ":ACTIVE:", "-b", "add,maximized_vert,maximized_horz")
        time.sleep(1)

    def windows(self):
        return self.sh("wmctrl", "-lG")

    def snap(self, name):
        p = os.path.join(CACHE, "app", f"{self.app}-{name}.png")
        self.sh("import", "-window", "root", p)
        return p


def ak(png, parts=((0, 0, 1366, 768),), marks=(), nums=None, row=False):
    """Скрін → шматки (у точках) → рамки з номерами → PNG."""
    h = hashlib.md5((json.dumps([list(parts), list(marks), nums, row]) + png + str(os.path.getmtime(png))).encode()).hexdigest()[:12]
    out = os.path.join(CACHE, "app", f"ak-{h}.png")
    im = Image.open(png).convert("RGB")
    compose([(tuple(p), im.crop(tuple(int(v * 2) for v in p))) for p in parts], list(marks), nums, row, out, os.path.basename(png))
    return out
