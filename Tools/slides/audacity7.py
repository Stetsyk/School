"""Скріни Audacity для уроків ІІ-07-08 та ІІ-09 (кешуються; видаліть PNG у кеші, щоб перезняти)."""
import os
import time

from appshot import App, CACHE
from media7 import DIR, build

NAMES = ["огляд", "виділено", "буфер", "меню-гучність", "дві", "хвіст", "меню-згасання", "експорт", "файл"]


def shots():
    P = {n: os.path.join(CACHE, "app", f"audacity-{n}.png") for n in NAMES}
    if all(os.path.exists(p) for p in P.values()):
        return P
    build()
    X = lambda t: 131 + t * 55.3                       # час (с) → точка екрана для 17-секундного запису
    with App("audacity", [DIR + "/оголошення-переплутане.wav"]) as a:
        a.snap("огляд")
        a.click(23, 22), a.snap("файл"), a.key("Escape")
        a.drag(X(4.0), 230, X(5.25), 230), a.snap("виділено")
        a.key("Escape"), a.drag(X(2.55), 230, X(3.98), 230), a.snap("буфер")
        a.drag(X(8.95), 230, X(10.15), 230)
        a.click(508, 22), a.move(560, 122, 1), a.key("Right", 1), a.snap("меню-гучність"), a.key("Escape"), a.key("Escape"), a.key("Escape")
        a.key("ctrl+shift+e", 2.5), a.snap("експорт")
    import shutil
    shutil.copy(DIR + "/музика.wav", "/tmp/muzyka.wav")
    with App("audacity", [DIR + "/голос-по-порядку.wav"]) as a:
        a.key("ctrl+shift+i", 2), a.type("/tmp/muzyka.wav"), a.key("Return", 3)
        a.click(640, 700), a.key("ctrl+f", 1)                       # увесь проєкт у вікні
        a.drag(53, 372, 44, 372)                                    # гучність другої доріжки тихіше
        a.snap("дві")
        a.drag(480, 400, 1200, 400), a.snap("хвіст")
        a.click(508, 22), a.move(560, 147, 1), a.key("Right", 1), a.snap("меню-згасання")
    return P


if __name__ == "__main__":
    print(shots())
