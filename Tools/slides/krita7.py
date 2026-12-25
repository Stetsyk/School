"""Krita: анімація (7 клас, ІІ-20-21). Справжня Krita робить анімацію «Ракета й комета»: 8 кадрів, шари «небо», «комета», «ракета»."""
import math
import os
import random
import shutil

import cairocffi as cairo

import media7 as M
from anim7 import A, gif
from deck import SHOT_CACHE
from kritashot import kshot

N = 8


def _im(draw, name):
    p = os.path.join(A, name + ".png")
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 640, 360)
    draw(cairo.Context(sf))
    sf.write_to_png(p)
    return p


def frames():
    def sky(c):
        M.sky(c)
        M.stars(c)
        M.circ(c, 560, 70, 34, "#F4F1DE")
        M.circ(c, 546, 60, 30, "#141D45")
    S = _im(sky, "k_sky")
    R, K = [], []
    for i in range(N):
        random.seed(i)
        R.append(_im(lambda c: M.rocket(c, 90 + i * 66, 300 - i * 30, .9, .95, 1.1), f"k_r{i}"))
        def comet(c, i=i):
            x, y = 610 - i * 70, 60 + i * 30
            M.poly(c, [(x + 90, y - 44), (x - 4, y - 13), (x + 6, y + 13)], "#8FD3FF")
            M.circ(c, x, y, 15, "#E8F6FF")
        K.append(_im(comet, f"k_c{i}"))
    return S, R, K


LOAD = """
from PyQt5.QtGui import QImage
def put(node, path):
    im = QImage(path).convertToFormat(QImage.Format_ARGB32); p = im.constBits(); p.setsize(im.byteCount())
    node.setPixelData(bytes(p), 0, 0, 640, 360)
"""


def shots(kra=None):
    """Знімки: старт (по 1 кадру), калька (3 кадри з восковою калькою), готово (8 кадрів), меню; збережений .kra."""
    P = {n: os.path.join(SHOT_CACHE, f"krita7-{n}.png") for n in ("старт", "калька", "готово")}
    S, R, K = frames()
    if all(os.path.exists(p) for p in P.values()) and (kra is None or os.path.exists(kra)):
        return P
    step = lambda i, onion=False: {"py": LOAD + f"""
for n, path in (('ракета', {R[i]!r}), ('комета', {K[i]!r})):
    node = doc.nodeByName(n); doc.setActiveNode(node); doc.setCurrentTime({i})
    k.action('add_blank_frame').trigger(); doc.waitForDone(); QApplication.processEvents(); put(node, path)
doc.setActiveNode(doc.nodeByName('ракета')); doc.refreshProjection()""", "delay": 900}
    onion = {"py": "\nfor n in ('ракета', 'комета'):\n    doc.setActiveNode(doc.nodeByName(n)); k.action('toggle_onion_skin').trigger()\ndoc.setActiveNode(doc.nodeByName('ракета')); doc.refreshProjection()", "delay": 900}
    sc = [{"new": [640, 360, "Ракета й комета"]}, {"py": """
for d in k.dockers():
    if d.objectName() in ('PresetDocker', 'sharedtooldocker', 'OverviewDocker'): d.hide()
    if d.objectName() == 'TimelineDocker': d.show(); d.raise_()
doc.setFramesPerSecond(8); doc.setFullClipRangeStartTime(0); doc.setFullClipRangeEndTime(7)"""}, {"png_layer": ["небо", S]}, {"layer": "комета"}, {"layer": "ракета"},
          {"py": LOAD + f"\nput(doc.nodeByName('ракета'), {R[0]!r}); put(doc.nodeByName('комета'), {K[0]!r})\nfor n in ('комета', 'ракета'):\n    doc.setActiveNode(doc.nodeByName(n)); k.action('pin_to_timeline').trigger()\ndoc.refreshProjection()"}, {"action": "zoom_to_fit"}, {"tool": "KisToolMove"}]
    xdo = ["mousemove 1300 760", "sleep 1", {"snap": "старт"}, step(1), step(2), onion, "sleep 1.5", {"snap": "калька"}] + [step(i) for i in range(3, N)] + [onion, {"py": "doc.setCurrentTime(6)"}, "sleep 1.5", {"snap": "готово"}]
    save = [{"save_kra": kra}] if kra else None
    kshot(sc, xdo=xdo, scale=2, **({"save": save} if save else {}))
    for n in P:
        shutil.copy(kshot.snaps[n], P[n])
    return P


def sample():
    from PIL import Image
    S, R, K = frames()
    fr = []
    for i in range(N):
        b = Image.open(S).convert("RGBA")
        b.alpha_composite(Image.open(K[i]).convert("RGBA")), b.alpha_composite(Image.open(R[i]).convert("RGBA"))
        fr.append(b)
    return gif(fr, "raketa", 8, bg=(0, 0, 0, 255)), fr


if __name__ == "__main__":
    print(shots("/tmp/kr/a.kra"))
