"""Скріни OpenShot (уроки ІІ-10-11, ІІ-12, ІІ-14-15) і зразок проєкту .osp. Проєкт-основу зібрано мишкою в самій програмі
(media7/base.osp поруч), тут міняємо лише порядок, обрізку й масштаб — щоб таймлайн на скрінах був охайний."""
import copy
import json
import os
import shutil

from appshot import App, CACHE
from media7 import DIR, ORDER, build

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(CACHE, "osp")
NAMES = ["вікно", "сирі", "обрізка", "меню", "зріз", "готово", "перехід", "переходи", "титри", "титри2", "згасання", "експорт", "ефекти"]


def project(path, cut, scale, music=False, play=1):
    d = json.load(open(os.path.join(HERE, "media7-base.osp"), encoding="utf-8"))
    C = {c["title"].split(".")[0]: c for c in d["clips"]}
    out, p = [], 0
    for n in ORDER:
        c = C[n]
        c["start"], c["end"] = (1, 6) if cut else (0, 7)
        c["position"], c["layer"] = p, 3000000
        p += c["end"] - c["start"]
        out.append(c)
    d["files"] = [f for f in d["files"] if any(c["title"].split(".")[0] in f["path"] for c in out) or "музика" in f["path"]]
    if music:
        m = C["музика"]
        m["position"], m["end"], m["layer"] = 0, p, 2000000
        out.append(m)
    d["clips"], d["scale"], d["playhead_position"] = out, scale, play
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)   # кирилиця без \\u — інакше OpenShot не знайде файли


def shots():
    P = {n: os.path.join(CACHE, "app", f"openshot-{n}.png") for n in NAMES}
    if all(os.path.exists(p) for p in P.values()):
        return P
    build()
    os.makedirs(WORK, exist_ok=True)
    for f in os.listdir(DIR):
        if f.endswith((".mp4", ".wav")):
            shutil.copy(os.path.join(DIR, f), WORK)
    project(WORK + "/a.osp", False, 3)
    project(WORK + "/b.osp", True, 2.5, True, 40)
    up = lambda a: (a.drag(683, 488, 683, 330), a.drag(1355, 512, 1355, 512))
    with App("openshot", [f"{DIR}/кліп-{i}.mp4" for i in range(1, 7)]) as a:
        up(a), a.snap("вікно")
    with App("openshot", [WORK + "/a.osp"]) as a:
        a.maximize("OpenShot"), up(a), a.snap("сирі")
        a.click(300, 632, wait=1), a.click(300, 632, 3, wait=1.5), a.snap("меню")
        a.click(345, 508, wait=1.2), a.snap("зріз"), a.key("Escape"), a.key("Escape")
        a.move(149, 632, .8), a.drag(149, 632, 183, 632, wait=1.5, n=20), a.snap("обрізка")
    with App("openshot", [WORK + "/b.osp"]) as a:
        a.maximize("OpenShot"), up(a), a.click(320, 440, wait=2), a.snap("готово")
        a.drag(480, 632, 440, 632, wait=2, n=24), a.snap("перехід")
        a.click(176, 311, wait=1.5), a.snap("переходи")
        a.click(261, 311, wait=1.5), a.snap("ефекти")
        a.click(1090, 632, wait=.6), a.click(1090, 632, 3, wait=1.2), a.click(1130, 344, wait=1.2), a.snap("згасання"), a.key("Escape"), a.key("Escape")
        a.key("ctrl+t", 4), a.snap("титри"), a.click(356, 560, wait=2.5), a.snap("титри2"), a.key("Escape", 1)
        a.key("ctrl+e", 4), a.snap("експорт")
    return P


if __name__ == "__main__":
    shots()
