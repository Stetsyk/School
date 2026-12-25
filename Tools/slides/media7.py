"""7 клас, розділ «Об’єкти мультимедіа»: навчальні фрагменти, намальовані й синтезовані самостійно (без чужих авторських прав).

    python3 Tools/slides/media7.py [тека]     — усі кліпи, музика й звуки в одну теку (типово — кеш слайдів)

Кліпи «Рудий летить на Марс» — 640 × 360, 24 кадри/с, дуже легкі, щоб OpenShot не гальмував на старих шкільних ПК.
На початку кожного кліпу — хлопавка (її треба відрізати), наприкінці — чорна пауза. Є зайвий кліп — «ляп».
Голос робота-диктора — espeak-ng (uk). Потрібні: ffmpeg, espeak-ng, cairocffi, numpy."""
import math
import os
import random
import subprocess
import sys
import tempfile
import wave

import numpy as np

W, H, FPS = 640, 360, 24
CACHE = os.environ.get("SLIDES_CACHE", os.path.join(tempfile.gettempdir(), "slides-cache"))
DIR = os.path.join(CACHE, "media7")
SR = 44100


# ---------------------------------------------------------------- малювання
def rgb(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def poly(c, pts, col):
    c.set_source_rgba(*rgb(col))
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.fill()


def circ(c, x, y, r, col, a=1.0):
    c.set_source_rgba(*rgb(col, a))
    c.arc(x, y, max(r, .01), 0, 2 * math.pi)
    c.fill()


def rect(c, x, y, w, h, col, a=1.0):
    c.set_source_rgba(*rgb(col, a))
    c.rectangle(x, y, w, h)
    c.fill()


def text(c, x, y, t, size, col="#FFFFFF", center=True, bold=True):
    c.select_font_face("DejaVu Sans", 0, 1 if bold else 0)
    c.set_font_size(size)
    e = c.text_extents(t)
    c.move_to(x - e[2] / 2 if center else x, y)
    c.set_source_rgba(*rgb(col))
    c.show_text(t)


def stars(c, dx=0, dy=0, n=90, seed=3):
    r = random.Random(seed)
    for _ in range(n):
        x, y, s = r.random() * W, r.random() * H, r.random()
        circ(c, (x + dx * (.3 + s)) % W, (y + dy * (.3 + s)) % H, .6 + 1.4 * s, "#FFFFFF", .35 + .6 * s)


def rocket(c, x, y, k=1.0, ang=0.0, fire=0.0, cat=True):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(k, k)
    if fire > 0:
        f = fire * (.85 + .3 * random.random())
        poly(c, [(-13, 44), (13, 44), (0, 44 + 62 * f)], "#FF8A1F")
        poly(c, [(-7, 44), (7, 44), (0, 44 + 36 * f)], "#FFE27A")
    poly(c, [(-20, 14), (-38, 48), (-18, 42)], "#D9432F")
    poly(c, [(20, 14), (38, 48), (18, 42)], "#D9432F")
    c.set_source_rgba(*rgb("#F2F5F9"))
    c.move_to(0, -66)
    c.curve_to(30, -36, 26, 10, 18, 44)
    c.line_to(-18, 44)
    c.curve_to(-26, 10, -30, -36, 0, -66)
    c.fill()
    c.set_source_rgba(*rgb("#D9432F"))
    c.move_to(0, -66)
    c.curve_to(13, -53, 19, -42, 21, -30)
    c.line_to(-21, -30)
    c.curve_to(-19, -42, -13, -53, 0, -66)
    c.fill()
    circ(c, 0, -8, 14, "#2F6FB7")
    circ(c, 0, -8, 11, "#BFE0FF")
    if cat:
        face(c, 0, -7, .42)
    c.restore()


def face(c, x, y, k):
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    poly(c, [(-20, -8), (-17, -27), (-5, -16)], "#E8842C")
    poly(c, [(20, -8), (17, -27), (5, -16)], "#E8842C")
    circ(c, 0, 0, 20, "#F29A3F")
    circ(c, -7, -3, 3.2, "#2B2B2B")
    circ(c, 7, -3, 3.2, "#2B2B2B")
    poly(c, [(-3, 4), (3, 4), (0, 8)], "#B8453A")
    c.restore()


def mars(c, top=250):
    g = ["#C8643A", "#B4532E", "#9E4526"]
    for i, (dy, amp, w, ph) in enumerate([(0, 14, 170, 0), (28, 10, 120, 2), (60, 8, 90, 4)]):
        pts = [(x, top + dy + amp * math.sin(x / w * 2 + ph)) for x in range(0, W + 20, 20)]
        poly(c, pts + [(W, H), (0, H)], g[i])
    for x, y, r in ((90, 325, 22), (520, 335, 30), (330, 345, 16)):
        c.save()
        c.translate(x, y)
        c.scale(1, .35)
        circ(c, 0, 0, r, "#8A3A20")
        c.restore()


def sky(c, a="#0B1230", b="#27396E"):
    import cairocffi as cairo
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *rgb(a))
    g.add_color_stop_rgba(1, *rgb(b))
    c.set_source(g)
    c.paint()


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def s_start(c, t, T):
    sky(c, "#0B1230", "#F2A25C")
    stars(c, n=40)
    rect(c, 0, 300, W, 60, "#39424F")
    rect(c, 380, 120, 16, 180, "#8C96A3")
    for y in range(130, 300, 24):
        rect(c, 396, y, 26, 4, "#8C96A3")
    n = 3 - int(t)
    up = max(0, t - 3)
    y = 256 - 90 * up ** 2.2
    if t > 2.4:
        for k in range(16):
            a = random.random()
            circ(c, 320 + (a - .5) * 300 * min(1, t - 2.2), 305 - random.random() * 22, 12 + 18 * random.random(), "#E8E3DC", .65)
    rocket(c, 320 + (random.random() * 4 - 2 if 2.4 < t < 3.6 else 0), y, 1.0, fire=0 if t < 2.4 else 1.3)
    if t < 3:
        text(c, 130, 190, str(n), 110, "#FFFFFF")
    elif t < 4.2:
        text(c, 130, 180, "ПУСК!", 48, "#FFE27A")


def s_flight(c, t, T):
    sky(c, "#070B20", "#1A2450")
    stars(c, dx=-t * 160)
    x = 640 - t * 110
    circ(c, x, 100, 56, "#4F8FD9")
    c.save()
    c.arc(x, 100, 56, 0, 6.3)
    c.clip()
    circ(c, x - 22, 84, 24, "#5FBF6B")
    circ(c, x + 26, 124, 20, "#5FBF6B")
    c.restore()
    rocket(c, 260 + 30 * math.sin(t * 1.3), 210 + 16 * math.sin(t * 2.1), 1.15, math.pi / 2, fire=1)


def s_meteor(c, t, T):
    sky(c, "#12081E", "#3A1C3E")
    j = 5 if 1.6 < t < 3.2 else 0
    c.translate(random.uniform(-j, j), random.uniform(-j, j))
    stars(c, dx=-t * 260, seed=8)
    r = random.Random(5)
    for k in range(9):
        x = (760 + r.random() * 700 - t * (230 + 90 * r.random())) % 1100 - 160
        y, s = 20 + r.random() * 320, 10 + 20 * r.random()
        poly(c, [(x + 70 + s, y - 26), (x, y - s * .7), (x, y + s * .7)], "#FF9A3D")
        circ(c, x, y, s, "#7A6A63")
        circ(c, x - s * .3, y - s * .2, s * .25, "#5C4F4A")
    rocket(c, 230, 180 + 90 * math.sin(t * 2.2), .95, math.pi / 2 + .35 * math.cos(t * 2.2), fire=1.2)


def s_land(c, t, T):
    sky(c, "#2A1320", "#E0A070")
    stars(c, n=25)
    mars(c)
    y = 30 + 200 * ease(t / 3.4)
    if t > 2.4:
        for k in range(14):
            circ(c, 320 + (random.random() - .5) * 260 * min(1, (t - 2.2)), 285 - random.random() * 20, 8 + 16 * random.random(), "#D98A5A", .6 if t < 4 else .25)
    rocket(c, 320, y, 1.0, fire=1.0 if t < 3.4 else 0)


def s_flag(c, t, T):
    sky(c, "#2A1320", "#E0A070")
    stars(c, n=25)
    mars(c)
    rocket(c, 120, 226, .9, cat=False)
    fy = 150 - 40 * ease(t / 1.5)
    rect(c, 470, fy, 6, 290 - fy, "#EDEDED")
    for i, col in ((0, "#2F6FD0"), (1, "#FFD83D")):
        pts = [(476 + x, fy + 4 + 26 * i + 5 * math.sin(x / 16 - t * 6)) for x in range(0, 90, 6)]
        poly(c, pts + [(x, y + 26) for x, y in reversed(pts)], col)
    # Рудий у скафандрі
    x, y = 385, 250 - (12 * abs(math.sin(t * 5)) if t > 1.6 else 0)
    rect(c, x - 20, y, 40, 42, "#EEF1F5")
    rect(c, x - 18, y + 40, 14, 16, "#C9D0D9")
    rect(c, x + 4, y + 40, 14, 16, "#C9D0D9")
    c.set_line_width(10)
    c.set_source_rgba(*rgb("#EEF1F5"))
    c.move_to(x + 18, y + 12)
    c.line_to(x + 48, y - 20 + 14 * math.sin(t * 9))
    c.stroke()
    circ(c, x, y - 16, 30, "#EEF1F5")
    circ(c, x, y - 16, 25, "#BFE0FF")
    face(c, x, y - 13, 1.0)


def s_lap(c, t, T):
    sky(c, "#070B20", "#1A2450")
    stars(c, dx=-t * 30)
    c.save()
    c.translate(W + 80 - t * 170, 180 + 30 * math.sin(t * 2))
    c.rotate(t * 1.6)
    c.scale(1.5, 1.5)
    rect(c, -40, -22, 80, 14, "#E3A857")
    rect(c, -44, -8, 88, 6, "#6DBB4F")
    rect(c, -42, -2, 84, 8, "#E8604C")
    rect(c, -42, 6, 84, 5, "#FFD766")
    rect(c, -40, 11, 80, 14, "#D8984A")
    c.restore()
    if 2 < t < 3.6:
        text(c, 320, 320, "Хто забув бутерброд?!", 28, "#FFFFFF")


CLIPS = [  # файл, що на хлопавці, сцена, тривалість сцени
    ("клип-1", 4, s_land, 5.0), ("клип-2", 1, s_start, 5.0), ("клип-3", 5, s_flag, 5.0),
    ("клип-4", 3, s_meteor, 5.0), ("клип-5", 2, s_flight, 5.0), ("клип-6", 6, s_lap, 4.0)]
ORDER = ["клип-2", "клип-5", "клип-4", "клип-1", "клип-3"]  # правильний порядок: старт, політ, метеорити, посадка, прапор
SLATE, TAIL = 1.0, 1.0


def slate(c, n, take, t):
    rect(c, 0, 0, W, H, "#2F3033")
    rect(c, 150, 110, 340, 190, "#111417")
    c.save()
    c.translate(150, 108)
    c.rotate(-.35 * (1 - ease((t - .3) / .15)))
    for k in range(8):
        rect(c, k * 42.5, -30, 42.5, 28, "#FFFFFF" if k % 2 else "#111417")
    c.restore()
    text(c, 320, 175, "РУДИЙ НА МАРСІ", 28)
    text(c, 320, 225, f"Кадр {n}", 34, "#FFD83D")
    text(c, 320, 268, f"дубль {take}", 24, "#BFC6D0")


def frame(scene, t, T):
    import cairocffi as cairo
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(sf)
    scene(c, t, T)
    b = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4)
    return b[:, :, 2::-1].copy()


def encode(frames, path, snd=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if snd:
        cmd += ["-i", snd, "-c:a", "aac", "-b:a", "96k", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "slow", "-g", "24", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    assert p.wait() == 0, path


# ---------------------------------------------------------------- звук
def save_wav(path, x, sr=SR):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32000).astype(np.int16).tobytes())


def load_wav(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        return x, w.getframerate()


def say(t, speed=135, pitch=45):
    f = tempfile.mktemp(".wav")
    subprocess.run(["espeak-ng", "-v", "uk", "-s", str(speed), "-p", str(pitch), "-w", f, t], check=True)
    x, sr = load_wav(f)
    n = int(len(x) * SR / sr)
    x = np.interp(np.arange(n) * sr / SR, np.arange(len(x)), x)
    nz = np.nonzero(abs(x) > .01)[0]
    return x[nz[0]:nz[-1]] * .8 / max(abs(x))


sil = lambda s: np.zeros(int(SR * s))


def tone(f, s, a=.4, shape="sin", dec=3.0):
    t = np.arange(int(SR * s)) / SR
    w = np.sin(2 * np.pi * f * t) if shape == "sin" else (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * f * t))
    return a * w * np.exp(-dec * t) * np.minimum(1, t * 200)


def music(sec=40):
    """Проста бадьора мелодія: бас, акорди-арпеджіо, легкий ритм."""
    N = lambda n: 440 * 2 ** ((n - 69) / 12)
    beat = .25
    out = np.zeros(int(SR * (sec + 2)))
    prog = [(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62)]
    mel = [76, None, 72, 74, 76, None, 79, None, 77, None, 74, 72, 74, None, 71, None]
    put = lambda x, at: out.__setitem__(slice(at, at + len(x)), out[at:at + len(x)] + x)
    rng_ = np.random.default_rng(1)
    for i in range(int(sec / beat)):
        at = int(i * beat * SR)
        ch = prog[(i // 8) % 4]
        put(tone(N(ch[1 + i % 3] + 12), .5, .10, "tri", 6), at)
        if i % 4 == 0:
            put(tone(N(ch[0]), 1.0, .28, "tri", 2.5), at)
            put(tone(60, .18, .35, "sin", 22), at)
        if i % 4 == 2:
            put(rng_.normal(0, .06, int(SR * .08)) * np.exp(-np.arange(int(SR * .08)) / 700), at)
        m = mel[(i // 2) % 16] if i % 2 == 0 and i >= 32 else None
        if m:
            put(tone(N(m), .6, .16, "sin", 4), at)
    x = out[:int(SR * sec)]
    return x / max(abs(x)) * .7


PHR = ["Увага! Увага!", "Говорить шкільне радіо.", "У п'ятницю о третій годині", "у спортивній залі", "відбудеться шаховий турнір.", "Приходьте всі!"]
MIX = [3, 0, 5, 1, 4, 2]  # у такому порядку фрагменти лежать у заготовці


def rob_mix():
    """Переплутане оголошення: 6 фраз не по порядку, між ними довгі паузи, одна фраза тиха, посередині — гудіння «е-е-е»."""
    parts, marks, t = [], [], 0
    def add(x, name=None):
        nonlocal t
        if name:
            marks.append((round(t, 2), round(t + len(x) / SR, 2), name))
        parts.append(x)
        t += len(x) / SR
    add(sil(.8))
    for k, i in enumerate(MIX):
        x = say(PHR[i])
        add(x * (.18 if i == 1 else 1), PHR[i])
        add(sil(1.4 if k % 2 else .9))
        if k == 2:
            b = .5 * np.sign(np.sin(2 * np.pi * 120 * np.arange(int(SR * 1.2)) / SR)) * .6
            add(b, "Ш-ш! Зайве гудіння")
            add(sil(.8))
    return np.concatenate(parts), marks


def rob_ok():
    parts = [sil(.3)]
    for i, p in enumerate(PHR):
        parts += [say(p), sil(.35)]
    v = np.concatenate(parts)
    m = music(len(v) / SR + 3)
    g = np.full(len(m), .22)
    a = int(SR * 1.0)
    g[:a] *= np.linspace(0, 1, a)
    g[-2 * a:] *= np.linspace(1, 0, 2 * a)
    m = m * g
    m[a:a + len(v)] += v
    return m


def build(out=DIR):
    os.makedirs(out, exist_ok=True)
    P = lambda n: os.path.join(out, n)
    if not os.path.exists(P("оголошення-переплутане.wav")):
        x, marks = rob_mix()
        save_wav(P("оголошення-переплутане.wav"), x)
        open(P("marks.txt"), "w").write(repr(marks))
        save_wav(P("оголошення-готове.wav"), rob_ok())
        save_wav(P("музика.wav"), music())
        save_wav(P("голос-по-порядку.wav"), np.concatenate([q for p in PHR for q in (say(p), sil(.35))]))
    for f, n, sc, T in CLIPS:
        if os.path.exists(P(f + ".mp4")):
            continue
        random.seed(n)
        rng_ = np.random.default_rng(n)
        tt = np.arange(int(SR * (SLATE + T + TAIL))) / SR
        s = rng_.normal(0, .05, len(tt))
        s = np.convolve(s, np.ones(60) / 60, "same") * 4 * (tt > SLATE) * (tt < SLATE + T)
        i = int(SR * .42)
        s[i:i + 2000] += rng_.normal(0, .5, 2000) * np.exp(-np.arange(2000) / 300)
        save_wav(P("_s.wav"), s)
        def gen():
            for k in range(int(FPS * (SLATE + T + TAIL))):
                t = k / FPS
                if t < SLATE:
                    yield frame(lambda c, a, b: slate(c, n, 1 + n % 3, a), t, SLATE)
                elif t < SLATE + T:
                    yield frame(sc, t - SLATE, T)
                else:
                    yield np.zeros((H, W, 3), np.uint8)
        encode(gen(), P(f + ".mp4"), P("_s.wav"))
        os.remove(P("_s.wav"))
    return out


def film(out):
    """Зразок готового фільму: титр, 5 обрізаних кліпів із переходами, титри, музика з плавним кінцем."""
    build()
    P = lambda n: os.path.join(DIR, n)
    def card(lines, T, path):
        def g():
            for k in range(int(FPS * T)):
                def sc(c, t, _):
                    sky(c, "#2A1320", "#7A3B2A")
                    stars(c)
                    for i, (tx, sz, col) in enumerate(lines):
                        text(c, 320, 170 + i * 48, tx, sz, col)
                yield frame(sc, k / FPS, T)
        encode(g(), path)
    card([("РУДИЙ НА МАРСІ", 46, "#FFD83D"), ("Фільм 7-го класу", 22, "#FFFFFF")], 3, P("_t.mp4"))
    card([("КІНЕЦЬ", 46, "#FFD83D"), ("Монтаж: Прізвище Ім’я", 22, "#FFFFFF"), ("Музика: власна", 22, "#FFFFFF")], 3, P("_k.mp4"))
    I, F, src = [], [], [(P("_t.mp4"), 0, 3)] + [(P(n + ".mp4"), 1, 5) for n in ORDER] + [(P("_k.mp4"), 0, 3)]
    for p, a, d in src:
        I += ["-ss", str(a), "-t", str(d), "-i", p]
    prev, L = "0:v", 3.0
    for i in range(1, len(src)):
        F.append(f"[{prev}][{i}:v]xfade=transition=fade:duration=0.6:offset={L - .6:.2f}[v{i}]")
        prev, L = f"v{i}", L - .6 + src[i][2]
    F.append(f"[{len(src)}:a]atrim=0:{L:.2f},afade=t=out:st={L - 3:.2f}:d=3,volume=0.8[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + I + ["-i", P("музика.wav"), "-filter_complex", ";".join(F), "-map", f"[{prev}]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-movflags", "+faststart", out], check=True)
    return L


def still(name, t):
    """Кадр сцени (t — секунди сцени) як PNG, для слайдів."""
    from PIL import Image
    f, n, sc, T = next(q for q in CLIPS if q[0] == name)
    p = os.path.join(CACHE, f"m7_{name}_{t}.png")
    os.makedirs(CACHE, exist_ok=True)
    random.seed(4)
    Image.fromarray(frame(sc, t, T)).save(p)
    return p


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else DIR))
