"""Scratch для презентацій: українські блоки, справжній редактор і файли .sb3 — з одного тексту.

Скрипт пишемо звичайним текстом так, як він виглядає в українському Scratch (синтаксис scratchblocks):

    коли ⚑ натиснуто
    повторити (10)
      перемістити на (10) кроків
      якщо <торкається [межа v]?> то
        говорити [Ой!] (1) сек
      кінець
    кінець

З цього тексту:
  blocks_png(текст)          — картинка блоків (бібліотека scratchblocks, стиль Scratch 3);
  Project([...]).save(шлях)  — справжній .sb3, який відкривається у Scratch;
  run(проєкт, дії)           — запускає проєкт у справжньому редакторі Scratch (Chrome без вікна), виконує дії
                               (прапорець, клавіші, відповідь, клік) і повертає знімки екрана й змінні.

Дужки: (10) — число, [текст] — текст, [пункт v] — список у блоці, ([пункт v]) — круглий список, <…> — умова,
(змінна) — змінна, [#ff0000] — колір. Назви блоків і пунктів — офіційний переклад Scratch (scratch-l10n, uk).

Потрібно один раз поставити пакети Node (≈ 1 ГБ, у репо їх не кладемо):
    mkdir -p ~/scr && cd ~/scr && npm init -y && npm install --ignore-scripts scratchblocks @scratch/scratch-gui
    export SCRATCH_NODE=~/scr/node_modules        # і Python: pip install playwright (Chrome вже має бути)
"""
import hashlib
import io
import json
import os
import re
import tempfile
import wave
import zipfile

NODE = os.environ.get("SCRATCH_NODE", os.path.expanduser("/home/claude/scr/node_modules"))
GUI = os.path.join(NODE, "@scratch", "scratch-gui")
CACHE = os.path.join(os.environ.get("SLIDES_CACHE", os.path.join(tempfile.gettempdir(), "slides-cache")), "scratch")
CHROME = os.environ.get("CHROME", "/usr/bin/google-chrome")

# ---------------------------------------------------------------- таблиця блоків
# підпис (%s — місце аргументу) → (opcode, [аргументи]); аргумент: (вид, ім'я, …)
N, P, I, A, S = 4, 5, 6, 8, 10          # число, додатне, ціле, кут, текст
KEYS = {"пропуск": "space", "стрілка вгору": "up arrow", "стрілка вниз": "down arrow",
        "стрілка праворуч": "right arrow", "стрілка ліворуч": "left arrow", "будь-яка": "any"}
PLACE = {"вказівник": "_mouse_", "межа": "_edge_", "випадкова позиція": "_random_", "мене": "_myself_"}
EFFECT = {"колір": "COLOR", "роздуття": "FISHEYE", "закручування": "WHIRL", "пікселями": "PIXELATE",
          "мозаїка": "MOSAIC", "яскравість": "BRIGHTNESS", "привид": "GHOST"}
PENP = {"колір": "color", "насиченість": "saturation", "яскравість": "brightness", "прозорість": "transparency"}
ROT = {"зліва-направо": "left-right", "не обертати": "don't rotate", "навколо": "all around"}
STOP = {"все": "all", "цей скрипт": "this script", "інші скрипти цього спрайту": "other scripts in sprite"}
LAYER = {"передній": "front", "задній": "back"}
MATH = {"abs": "abs", "менше ціле": "floor", "більше ціле": "ceiling", "sqrt": "sqrt"}
CUR = {"година": "HOUR", "хвилина": "MINUTE", "секунда": "SECOND", "день тижня": "DAYOFWEEK", "рік": "YEAR",
       "місяць": "MONTH", "дата": "DATE"}
NUMNAME = {"номер": "number", "назва": "name"}


def v(t, name):
    return ("in", name, t)


def f(name, table=None):
    return ("field", name, table)


def m(name, op, field, table=None):
    return ("menu", name, op, field, table)


def b(name):
    return ("bool", name)


VAR, LST = ("var", "VARIABLE"), ("list", "LIST")
B = {
    # рух
    "перемістити на %s кроків": ("motion_movesteps", [v(N, "STEPS")]),
    "поворот ↻ на %s градусів": ("motion_turnright", [v(N, "DEGREES")]),
    "поворот ↺ на %s градусів": ("motion_turnleft", [v(N, "DEGREES")]),
    "повернути в напрямку %s": ("motion_pointindirection", [v(A, "DIRECTION")]),
    "слідувати за %s": ("motion_pointtowards", [m("TOWARDS", "motion_pointtowards_menu", "TOWARDS", PLACE)]),
    "перемістити в x: %s y: %s": ("motion_gotoxy", [v(N, "X"), v(N, "Y")]),
    "перейти до %s": ("motion_goto", [m("TO", "motion_goto_menu", "TO", PLACE)]),
    "ковзати %s сек до x: %s y: %s": ("motion_glidesecstoxy", [v(N, "SECS"), v(N, "X"), v(N, "Y")]),
    "ковзати %s сек до %s": ("motion_glideto", [v(N, "SECS"), m("TO", "motion_glideto_menu", "TO", PLACE)]),
    "змінити x на %s": ("motion_changexby", [v(N, "DX")]),
    "задати x %s": ("motion_setx", [v(N, "X")]),
    "змінити y на %s": ("motion_changeyby", [v(N, "DY")]),
    "задати y %s": ("motion_sety", [v(N, "Y")]),
    "якщо на межі, відбити": ("motion_ifonedgebounce", []),
    "стиль обертання %s": ("motion_setrotationstyle", [f("STYLE", ROT)]),
    "значення x": ("motion_xposition", []),
    "значення y": ("motion_yposition", []),
    "напрям": ("motion_direction", []),
    # вигляд
    "говорити %s %s сек": ("looks_sayforsecs", [v(S, "MESSAGE"), v(N, "SECS")]),
    "говорити %s": ("looks_say", [v(S, "MESSAGE")]),
    "подумати %s %s сек": ("looks_thinkforsecs", [v(S, "MESSAGE"), v(N, "SECS")]),
    "подумати %s": ("looks_think", [v(S, "MESSAGE")]),
    "показати": ("looks_show", []),
    "сховати": ("looks_hide", []),
    "змінити образ на %s": ("looks_switchcostumeto", [m("COSTUME", "looks_costume", "COSTUME")]),
    "наступний образ": ("looks_nextcostume", []),
    "змінити тло на %s": ("looks_switchbackdropto", [m("BACKDROP", "looks_backdrops", "BACKDROP")]),
    "наступне тло": ("looks_nextbackdrop", []),
    "змінити ефект %s на %s": ("looks_changeeffectby", [f("EFFECT", EFFECT), v(N, "CHANGE")]),
    "встановити ефект %s в %s": ("looks_seteffectto", [f("EFFECT", EFFECT), v(N, "VALUE")]),
    "очистити графічні ефекти": ("looks_cleargraphiceffects", []),
    "змінити розмір на %s": ("looks_changesizeby", [v(N, "CHANGE")]),
    "задати розмір %s": ("looks_setsizeto", [v(N, "SIZE")]),
    "помістити на %s план": ("looks_gotofrontback", [f("FRONT_BACK", LAYER)]),
    "образ %s": ("looks_costumenumbername", [f("NUMBER_NAME", NUMNAME)]),
    "розмір": ("looks_size", []),
    # звук
    "відтворити звук %s": ("sound_play", [m("SOUND_MENU", "sound_sounds_menu", "SOUND_MENU")]),
    "відтворити звук %s до кінця": ("sound_playuntildone", [m("SOUND_MENU", "sound_sounds_menu", "SOUND_MENU")]),
    # події
    "коли ⚑ натиснуто": ("event_whenflagclicked", []),
    "коли клавішу %s натиснуто": ("event_whenkeypressed", [f("KEY_OPTION", KEYS)]),
    "коли спрайт натиснуто": ("event_whenthisspriteclicked", []),
    "коли тло зміниться на %s": ("event_whenbackdropswitchesto", [f("BACKDROP")]),
    "коли я отримую %s": ("event_whenbroadcastreceived", [("bfield", "BROADCAST_OPTION")]),
    "оповістити %s": ("event_broadcast", [("bcast", "BROADCAST_INPUT")]),
    "оповістити %s і чекати": ("event_broadcastandwait", [("bcast", "BROADCAST_INPUT")]),
    # керування
    "чекати %s секунд": ("control_wait", [v(P, "DURATION")]),
    "чекати поки %s": ("control_wait_until", [b("CONDITION")]),
    "зупинити %s": ("control_stop", [f("STOP_OPTION", STOP)]),
    "коли я починаю як клон": ("control_start_as_clone", []),
    "створити клон з %s": ("control_create_clone_of", [m("CLONE_OPTION", "control_create_clone_of_menu",
                                                          "CLONE_OPTION", PLACE)]),
    "вилучити цей клон": ("control_delete_this_clone", []),
    # датчики
    "торкається %s?": ("sensing_touchingobject", [m("TOUCHINGOBJECTMENU", "sensing_touchingobjectmenu",
                                                    "TOUCHINGOBJECTMENU", PLACE)]),
    "торкається кольору %s?": ("sensing_touchingcolor", [v(9, "COLOR")]),
    "відстань до %s": ("sensing_distanceto", [m("DISTANCETOMENU", "sensing_distancetomenu", "DISTANCETOMENU",
                                                PLACE)]),
    "запитати %s і чекати": ("sensing_askandwait", [v(S, "QUESTION")]),
    "відповідь": ("sensing_answer", []),
    "клавішу %s натиснуто?": ("sensing_keypressed", [m("KEY_OPTION", "sensing_keyoptions", "KEY_OPTION", KEYS)]),
    "мишку натиснуто?": ("sensing_mousedown", []),
    "мишка x": ("sensing_mousex", []),
    "мишка y": ("sensing_mousey", []),
    "таймер": ("sensing_timer", []),
    "перезапустити таймер": ("sensing_resettimer", []),
    "сьогодні %s": ("sensing_current", [f("CURRENTMENU", CUR)]),
    # оператори
    "%s + %s": ("operator_add", [v(N, "NUM1"), v(N, "NUM2")]),
    "%s - %s": ("operator_subtract", [v(N, "NUM1"), v(N, "NUM2")]),
    "%s * %s": ("operator_multiply", [v(N, "NUM1"), v(N, "NUM2")]),
    "%s / %s": ("operator_divide", [v(N, "NUM1"), v(N, "NUM2")]),
    "випадкове від %s до %s": ("operator_random", [v(N, "FROM"), v(N, "TO")]),
    "%s < %s": ("operator_lt", [v(S, "OPERAND1"), v(S, "OPERAND2")]),
    "%s = %s": ("operator_equals", [v(S, "OPERAND1"), v(S, "OPERAND2")]),
    "%s > %s": ("operator_gt", [v(S, "OPERAND1"), v(S, "OPERAND2")]),
    "%s і %s": ("operator_and", [b("OPERAND1"), b("OPERAND2")]),
    "%s або %s": ("operator_or", [b("OPERAND1"), b("OPERAND2")]),
    "не %s": ("operator_not", [b("OPERAND")]),
    "з'єднати %s %s": ("operator_join", [v(S, "STRING1"), v(S, "STRING2")]),
    "остача %s на %s": ("operator_mod", [v(N, "NUM1"), v(N, "NUM2")]),
    "округлити %s": ("operator_round", [v(N, "NUM")]),
    # змінні
    "надати %s значення %s": ("data_setvariableto", [VAR, v(S, "VALUE")]),
    "змінити %s на %s": ("data_changevariableby", [VAR, v(N, "VALUE")]),
    "показати змінну %s": ("data_showvariable", [VAR]),
    "сховати змінну %s": ("data_hidevariable", [VAR]),
    # олівець
    "очистити все": ("pen_clear", []),
    "штамп": ("pen_stamp", []),
    "опустити олівець": ("pen_penDown", []),
    "підняти олівець": ("pen_penUp", []),
    "надати олівцю колір %s": ("pen_setPenColorToColor", [v(9, "COLOR")]),
    "змінити %s олівця на %s": ("pen_changePenColorParamBy",
                                [m("COLOR_PARAM", "pen_menu_colorParam", "colorParam", PENP), v(N, "VALUE")]),
    "надати %s олівця значення %s": ("pen_setPenColorParamTo",
                                     [m("COLOR_PARAM", "pen_menu_colorParam", "colorParam", PENP), v(N, "VALUE")]),
    "змінити розмір олівця на %s": ("pen_changePenSizeBy", [v(N, "SIZE")]),
    "задати розмір олівця %s": ("pen_setPenSizeTo", [v(N, "SIZE")]),
}
C_BLOCKS = {
    "повторити %s": ("control_repeat", [v(I, "TIMES")]),
    "завжди": ("control_forever", []),
    "якщо %s то": ("control_if", [b("CONDITION")]),
    "повторити до %s": ("control_repeat_until", [b("CONDITION")]),
}


# ---------------------------------------------------------------- розбір тексту
def _split(line):
    """Рядок → (підпис з %s, [сирі аргументи разом із дужками])."""
    sig, args, i = "", [], 0
    n = len(line)
    while i < n:
        ch = line[i]
        opener = ch in "([" or (ch == "<" and i + 1 < n and line[i + 1] != " ")
        if not opener:
            sig += ch
            i += 1
            continue
        j = i
        if ch == "[":
            j = line.index("]", i)
        else:
            depth = 0
            while j < n:
                cj = line[j]
                if cj == "[":
                    j = line.index("]", j)
                elif cj == "(" or (cj == "<" and j + 1 < n and line[j + 1] != " "):
                    depth += 1
                elif cj == ")" or (cj == ">" and line[j - 1] != " "):
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            else:
                raise ValueError("незакрита дужка: " + line)
        args.append(line[i:j + 1])
        sig += "%s"
        i = j + 1
    return re.sub(r"\s+", " ", sig).strip(), args


class _Comp:
    def __init__(self, prefix, proj, target):
        self.k, self.prefix, self.proj, self.target = 0, prefix, proj, target
        self.blocks = {}

    def new(self, op, parent, top=False):
        self.k += 1
        bid = f"{self.prefix}{self.k}"
        self.blocks[bid] = {"opcode": op, "next": None, "parent": parent, "inputs": {}, "fields": {},
                            "shadow": False, "topLevel": top}
        return bid

    def fill(self, bid, spec, args, line):
        bl = self.blocks[bid]
        if len(spec) != len(args):
            raise ValueError("не та кількість аргументів: " + line)
        for sp, raw in zip(spec, args):
            kind = sp[0]
            if kind == "in":
                bl["inputs"][sp[1]] = self.value(raw, sp[2], bid)
            elif kind == "bool":
                inner = raw[1:-1].strip()
                if inner:
                    bl["inputs"][sp[1]] = [2, self.reporter(inner, bid)]
            elif kind == "field":
                bl["fields"][sp[1]] = [self.opt(raw, sp[2]), None]
            elif kind == "menu":
                _, name, op, field, table = sp
                lit = self.menu(raw)
                sh = self.new(op, bid)
                self.blocks[sh]["shadow"] = True
                self.blocks[sh]["fields"][field] = [(table or {}).get(lit, lit) if lit is not None else "", None]
                if lit is None:
                    bl["inputs"][name] = [3, self.rep_input(raw, bid), sh]
                else:
                    bl["inputs"][name] = [1, sh]
            elif kind == "var":
                nm = self.opt(raw)
                bl["fields"]["VARIABLE"] = [nm, self.proj.var_id(nm)]
            elif kind == "bfield":
                nm = self.opt(raw)
                bl["fields"][sp[1]] = [nm, self.proj.bcast_id(nm)]
            elif kind == "bcast":
                nm = self.menu(raw)
                bl["inputs"][sp[1]] = [1, [11, nm, self.proj.bcast_id(nm)]]

    @staticmethod
    def opt(raw, table=None):
        t = raw[1:-1].strip()
        t = re.sub(r"\s*v$", "", t)
        return (table or {}).get(t, t)

    @staticmethod
    def menu(raw):
        t = raw.strip()
        if t.startswith("(") and t[1:].lstrip().startswith("["):
            t = t[1:-1].strip()
        if t.startswith("[") and t.endswith(" v]"):
            return t[1:-3]
        if t.startswith("(") and t.endswith(" v)"):
            return t[1:-3]
        return None

    def rep_input(self, raw, bid):
        inner = raw[1:-1].strip()
        if inner in self.proj.vars:
            return [12, inner, self.proj.var_id(inner)]
        return self.reporter(inner, bid)

    def value(self, raw, t, bid):
        inner = raw[1:-1]
        if raw[0] == "[":
            return [1, [t, inner]]
        s = inner.strip()
        if re.fullmatch(r"-?\d*[.,]?\d*", s):
            return [1, [t, s.replace(",", ".")]]
        dflt = {S: "", 9: "#ff0000"}.get(t, "10")
        return [3, self.rep_input(raw, bid), [t, dflt]]

    def reporter(self, inner, parent):
        sig, args = _split(inner)
        if sig not in B:
            raise ValueError(f"невідомий блок-значення: «{inner}» ({sig})")
        op, spec = B[sig]
        bid = self.new(op, parent)
        self.fill(bid, spec, args, inner)
        return bid

    def script(self, text, x, y):
        lines = [l.strip() for l in text.strip("\n").split("\n") if l.strip()]
        pos = [0]

        def seq(parent, top=False):
            first = prev = None
            while pos[0] < len(lines):
                line = lines[pos[0]]
                if line in ("кінець", "інакше"):
                    return first
                pos[0] += 1
                sig, args = _split(line)
                if sig in C_BLOCKS:
                    op, spec = C_BLOCKS[sig]
                elif sig in B:
                    op, spec = B[sig]
                else:
                    raise ValueError(f"невідомий блок: «{line}» ({sig})")
                bid = self.new(op, prev or parent, top and first is None)
                if first is None:
                    first = bid
                    if top:
                        self.blocks[bid]["x"], self.blocks[bid]["y"] = x, y
                else:
                    self.blocks[prev]["next"] = bid
                self.fill(bid, spec, args, line)
                if op == "control_stop":
                    self.blocks[bid]["mutation"] = {
                        "tagName": "mutation", "children": [],
                        "hasnext": "true" if self.blocks[bid]["fields"]["STOP_OPTION"][0].startswith("other") else "false"}
                if sig in C_BLOCKS:
                    sub = seq(bid)
                    if sub:
                        self.blocks[bid]["inputs"]["SUBSTACK"] = [2, sub]
                    if pos[0] < len(lines) and lines[pos[0]] == "інакше":
                        self.blocks[bid]["opcode"] = "control_if_else"
                        pos[0] += 1
                        sub = seq(bid)
                        if sub:
                            self.blocks[bid]["inputs"]["SUBSTACK2"] = [2, sub]
                    if pos[0] >= len(lines) or lines[pos[0]] != "кінець":
                        raise ValueError("немає «кінець» для: " + line)
                    pos[0] += 1
                prev = bid
            return first
        seq(None, True)
        return len(lines)


# ---------------------------------------------------------------- проєкт
def _md5(data):
    return hashlib.md5(data).hexdigest()


def tone(freqs, dur=0.12, rate=11025, vol=0.4):
    """Коротка мелодія з тонів (Гц) — звук для зразків."""
    import math
    import struct
    out = b""
    for fr in freqs:
        k = int(rate * dur)
        for i in range(k):
            env = min(1, i / 60, (k - i) / 200)
            out += struct.pack("<h", int(32767 * vol * env * math.sin(2 * math.pi * fr * i / rate)))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(out)
    return buf.getvalue()


def _pkg(name):
    return open(os.path.join(GUI, "src", "lib", "default-project", name), "rb").read()


CAT = [("образ1", "bcf454acf82e4504149f7ffe07081dbc.svg", 48, 50), ("образ2", "0fb9be3e8397c983338cb71dc84d0b25.svg", 46, 53)]


class Sprite:
    """costumes: "cat" або [(назва, svg-рядок, центр_x, центр_y)]; scripts: список текстів або один текст
    (кілька скриптів розділяє порожній рядок)."""

    def __init__(self, name, costumes="cat", scripts="", x=0, y=0, size=100, direction=90, visible=True, sounds=None,
                 costume=0, rot="all around", draggable=False):
        self.name, self.x, self.y, self.size, self.direction = name, x, y, size, direction
        self.visible, self.costume, self.rot, self.draggable = visible, costume, rot, draggable
        self.scripts = [t for t in re.split(r"\n\s*\n", scripts)] if isinstance(scripts, str) else list(scripts)
        self.scripts = [t for t in self.scripts if t.strip()]
        self.costumes = [(n, _pkg(fn), cx, cy) for n, fn, cx, cy in CAT] if costumes == "cat" else \
            [(n, svg.encode() if isinstance(svg, str) else svg, cx, cy) for n, svg, cx, cy in costumes]
        snd = {"Meow": _pkg("83c36d806dc92327b9e7049a565c6bff.wav")} if costumes == "cat" else {}
        snd["pop"] = _pkg("83a9787d4cb6f3b7632b4ddfebf74367.wav")
        snd.update(sounds or {})
        self.sounds = snd


class Project:
    def __init__(self, sprites, backdrops=None, vars=None, scripts="", show=None, backdrop=0):
        """vars: {назва: початкове}; show: [(назва, x, y[, вигляд])] — видимі на сцені змінні; вигляд large / slider."""
        self.sprites, self.vars = sprites, dict(vars or {})
        white = ('<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360"><rect width="480" height="360" '
                 'fill="#fff"/></svg>')
        self.backdrops = backdrops or [("тло1", white)]
        self.stage = Sprite("Stage", [(n, s, 240, 180) for n, s in self.backdrops], scripts)
        self.show = show
        self.backdrop = backdrop
        self.bcasts = {}

    def var_id(self, name):
        if name not in self.vars:
            raise ValueError(f"немає змінної «{name}»")
        return "v" + _md5(name.encode())[:12]

    def bcast_id(self, name):
        return self.bcasts.setdefault(name, "b" + _md5(name.encode())[:12])

    def build(self):
        files, targets = {}, []
        for k, sp in enumerate([self.stage] + self.sprites):
            comp = _Comp(f"s{k}_", self, sp)
            yy, xx = 40, 40
            for t in sp.scripts:
                n = comp.script(t, xx, yy)
                yy += 90 + n * 62
                if yy > 900:
                    xx, yy = xx + 520, 40
            cs = []
            for n, data, cx, cy in sp.costumes:
                ext = "svg" if data.lstrip()[:1] == b"<" else "png"
                h = _md5(data)
                files[f"{h}.{ext}"] = data
                d = {"name": n, "assetId": h, "md5ext": f"{h}.{ext}", "dataFormat": ext, "rotationCenterX": cx,
                     "rotationCenterY": cy}
                cs.append(d if ext == "svg" else {**d, "bitmapResolution": 2})
            sn = []
            for n, data in sp.sounds.items():
                h = _md5(data)
                files[f"{h}.wav"] = data
                try:
                    with wave.open(io.BytesIO(data)) as w:
                        rate, cnt = w.getframerate(), w.getnframes()
                except wave.Error:
                    rate, cnt = 11025, 1000
                sn.append({"name": n, "assetId": h, "dataFormat": "wav", "format": "", "rate": rate,
                           "sampleCount": cnt, "md5ext": f"{h}.wav"})
            t = {"isStage": k == 0, "name": sp.name, "variables": {}, "lists": {}, "broadcasts": {},
                 "blocks": comp.blocks, "comments": {}, "currentCostume": self.backdrop if k == 0 else sp.costume,
                 "costumes": cs, "sounds": sn, "volume": 100, "layerOrder": k}
            if k == 0:
                t.update(tempo=60, videoTransparency=50, videoState="on", textToSpeechLanguage=None)
            else:
                t.update(visible=sp.visible, x=sp.x, y=sp.y, size=sp.size, direction=sp.direction,
                         draggable=sp.draggable, rotationStyle=sp.rot)
            targets.append(t)
        targets[0]["variables"] = {self.var_id(n): [n, val] for n, val in self.vars.items()}
        targets[0]["broadcasts"] = {i: n for n, i in self.bcasts.items()}
        show = self.show if self.show is not None else [(n, 5, 5 + 27 * i) for i, n in enumerate(self.vars)]
        shown = {s[0]: s for s in show}
        mons = []
        for n, val in self.vars.items():
            s = shown.get(n, (n, 5, 5))
            mons.append({"id": self.var_id(n), "mode": s[3] if len(s) > 3 else "default", "opcode": "data_variable",
                         "params": {"VARIABLE": n}, "spriteName": None, "value": val, "width": 0, "height": 0,
                         "x": s[1], "y": s[2], "visible": n in shown, "sliderMin": 0, "sliderMax": 100,
                         "isDiscrete": True})
        pen = any("pen_" in json.dumps(t["blocks"]) for t in targets)
        proj = {"targets": targets, "monitors": mons, "extensions": ["pen"] if pen else [],
                "meta": {"semver": "3.0.0", "vm": "2.3.4", "agent": "School"}}
        return proj, files

    def bytes(self):
        proj, files = self.build()
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in [("project.json", json.dumps(proj, ensure_ascii=False).encode())] + sorted(files.items()):
                zi = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, data)
        return buf.getvalue()

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(self.bytes())
        return path


# ---------------------------------------------------------------- браузер
_pw = _br = None
PORT_URL = None


def _browser():
    global _pw, _br
    if _br is None:
        from playwright.sync_api import sync_playwright
        import atexit
        _pw = sync_playwright().start()
        _br = _pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--use-gl=angle",
                                                                "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                                                                "--autoplay-policy=no-user-gesture-required"])
        atexit.register(lambda: (_br.close(), _pw.stop()))
    return _br


def _start_server():
    """Локальний сервер, що роздає файли редактора (з file:// він не працює)."""
    global PORT_URL
    import functools
    import http.server
    import threading

    class H(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/":
                return super().do_GET()
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def end_headers(self):
            self.send_header("Access-Control-Allow-Origin", "*")
            super().end_headers()

        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=os.path.join(GUI, "dist")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    PORT_URL = f"http://localhost:{srv.server_port}"


PAGE = """<!doctype html><meta charset=utf-8><style>html,body,#app{width:100%;height:100%;margin:0;overflow:hidden}
#app>div{width:100%;height:100%}[class*=alerts_]{display:none!important}</style><div id=app></div><script src="/scratch-gui-standalone.js"></script>"""

_ctx = _page = None
SCALE = 2


def _editor_page():
    """Одна сторінка редактора на весь запуск: проєкти завантажуємо в неї по черзі."""
    global _ctx, _page
    if _page is None:
        _ctx = _browser().new_context(viewport={"width": 1366, "height": 768}, device_scale_factor=SCALE,
                                      locale="uk-UA")
        _start_server()
        _page = _ctx.new_page()
        _page.goto(PORT_URL + "/")
        if os.environ.get("SK_DEBUG"):
            _page.on("requestfailed", lambda r: print("не завантажилося:", r.url[:160], r.failure))
            _page.on("console", lambda m: print(m.text[:300]) if m.type == "error" else None)
        _page.wait_for_function("Object.values(window).some(o=>o&&o.createStandaloneRoot)||window.GUI", timeout=60000)
        _page.evaluate("""() => {
          const G = window.GUI || Object.values(window).find(o => o && o.createStandaloneRoot);
          const app = document.getElementById('app');
          G.setAppElement(app);
          const st = new G.EditorState({locale: 'uk'});
          window.__state = st;
          const root = G.createStandaloneRoot(st, app);
          root.render({projectId: '0', canEditTitle: true, canSave: false, canCreateNew: true,
              canManageFiles: true, backpackVisible: false, showComingSoon: false,
              onVmInit: vm => { window.vm = vm; }, onProjectLoaded: () => { window.__loaded = 1; }});
        }""")
        _page.wait_for_function("window.vm && window.vm.runtime && window.vm.runtime.targets.length>0", timeout=60000)
        _page.wait_for_timeout(1500)
    return _page


KEYNAME = {"вгору": "ArrowUp", "вниз": "ArrowDown", "праворуч": "ArrowRight", "ліворуч": "ArrowLeft", "пропуск": "Space"}


def run(project, actions=(), sprite=None, tab=None, title="Мій проєкт", cache=True, seed=None):
    """Виконує дії над проєктом у справжньому редакторі й повертає {"shots": {ім'я: png}, "vars": {...}, "say": [...]}.

    Дії: ("flag",) · ("stop",) · ("wait", с) · ("key", "праворуч", с) · ("press", "a") · ("answer", "Оля") ·
         ("click", x, y) — клік по сцені в координатах Scratch · ("mouse", x, y) · ("shot", ім'я) — увесь редактор ·
         ("stage", ім'я) — лише сцена · ("tap", css або (x, y)) — клік по редактору · ("js", код)."""
    data = project.bytes()
    key = _md5(data + json.dumps([actions, sprite, tab, title, seed, SCALE], ensure_ascii=False).encode() + b"v4")
    d = os.path.join(CACHE, key)
    meta = os.path.join(d, "meta.json")
    if cache and os.path.exists(meta):
        r = json.load(open(meta))
        r["shots"] = {k: os.path.join(d, k + ".png") for k in r["shots"]}
        return r
    os.makedirs(d, exist_ok=True)
    pg = _editor_page()
    import base64
    pg.keyboard.press("Escape")
    pg.evaluate("""async ([b64, sprite, seed]) => {
      const raw = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      vm.stopAll();
      if (seed !== null) { let a = seed >>> 0; Math.random = () => { a = (a + 0x6D2B79F5) | 0;
        let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
      await vm.loadProject(raw.buffer);
      window.__say = [];
      if (!window.__hook) { window.__hook = 1;
        vm.runtime.on('SAY', (t, type, text) => { if (text !== '') window.__say.push([t.sprite.name, String(text)]); }); }
      const t = vm.runtime.targets.find(t => !t.isStage && t.isOriginal && (!sprite || t.sprite.name === sprite))
             || vm.runtime.targets[0];
      vm.setEditingTarget(sprite === 'Stage' ? vm.runtime.targets[0].id : t.id);
    }""", [base64.b64encode(data).decode(), sprite, seed])
    pg.wait_for_timeout(500)
    ti = pg.locator('input[class*="title-field"]')
    if ti.count():
        ti.first.fill(title)
        ti.first.press("Enter")
    tabs = pg.locator('li[role="tab"]')
    tabs.nth({"code": 0, "costumes": 1, "sounds": 2}.get(tab or "code", 0)).click()
    pg.wait_for_timeout(500)

    def rect():
        return pg.evaluate("""() => { const c = [...document.querySelectorAll('canvas')].map(c => c.getBoundingClientRect())
           .filter(r => Math.abs(r.width / r.height - 4 / 3) < .02 && r.width > 200).sort((a, b) => b.width - a.width)[0];
           return [c.x, c.y, c.width, c.height]; }""")

    def pt(x, y):
        rx, ry, rw, rh = rect()
        return rx + (x + 240) * rw / 480, ry + (180 - y) * rh / 360
    shots = []
    for a in actions:
        k = a[0]
        if k == "flag":
            pg.evaluate("vm.greenFlag()")
        elif k == "stop":
            pg.evaluate("vm.stopAll()")
        elif k == "wait":
            pg.wait_for_timeout(int(a[1] * 1000))
        elif k == "key":
            kn = KEYNAME.get(a[1], a[1])
            scr = {"ArrowUp": "ArrowUp", "Space": " "}.get(kn, kn)
            pg.evaluate("k => vm.postIOData('keyboard', {key: k, isDown: true})", scr)
            pg.wait_for_timeout(int(a[2] * 1000) if len(a) > 2 else 80)
            pg.evaluate("k => vm.postIOData('keyboard', {key: k, isDown: false})", scr)
            pg.wait_for_timeout(40)
        elif k == "answer":
            inp = pg.locator('[class*="question-input"] input')
            inp.wait_for(timeout=8000)
            inp.fill(str(a[1]))
            inp.press("Enter")
            pg.wait_for_timeout(120)
        elif k == "type":
            inp = pg.locator('[class*="question-input"] input')
            inp.wait_for(timeout=8000)
            inp.fill(str(a[1]))
        elif k == "click":
            pg.mouse.move(*pt(a[1], a[2]))
            pg.mouse.down()
            pg.wait_for_timeout(90)
            pg.mouse.up()
            pg.wait_for_timeout(60)
        elif k == "mouse":
            pg.mouse.move(*pt(a[1], a[2]))
            pg.wait_for_timeout(60)
        elif k == "tap":
            if isinstance(a[1], (list, tuple)):
                pg.mouse.click(*a[1])
            else:
                pg.locator(a[1]).first.click()
            pg.wait_for_timeout(500)
        elif k == "js":
            pg.evaluate(a[1])
        elif k == "shot":
            pg.screenshot(path=os.path.join(d, a[1] + ".png"))
            shots.append(a[1])
        elif k == "stage":
            x, y, w, h = rect()
            pg.screenshot(path=os.path.join(d, a[1] + ".png"), clip={"x": x, "y": y, "width": w, "height": h})
            shots.append(a[1])
        else:
            raise ValueError(a)
    r = pg.evaluate("""() => { const o = {}; const s = vm.runtime.targets[0];
       for (const v of Object.values(s.variables)) if (v.type === '') o[v.name] = v.value;
       const p = {}; for (const t of vm.runtime.targets) if (!t.isStage && t.isOriginal)
         p[t.sprite.name] = [Math.round(t.x * 10) / 10, Math.round(t.y * 10) / 10, t.direction, t.visible, t.currentCostume + 1];
       return {vars: o, pos: p, say: window.__say, clones: vm.runtime.targets.length}; }""")
    pg.evaluate("vm.stopAll()")
    r["shots"] = shots
    json.dump(r, open(meta, "w"), ensure_ascii=False)
    r["shots"] = {k: os.path.join(d, k + ".png") for k in shots}
    return r


# ---------------------------------------------------------------- картинка блоків
_bctx = _bpage = None


def blocks_png(text, scale=2.4):
    """Скрипт українською → (шлях до PNG, ширина, висота у точках)."""
    global _bctx, _bpage
    text = "\n".join(l.rstrip() for l in text.strip("\n").split("\n"))
    key = _md5((text + str(scale) + "b4").encode())
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, "b" + key + ".png")
    if not os.path.exists(p):
        if _bpage is None:
            _bctx = _browser().new_context(viewport={"width": 1800, "height": 2400}, device_scale_factor=scale)
            _bpage = _bctx.new_page()
            _bpage.set_content("<body style='margin:0;background:transparent'><div id=o style='display:inline-block'></div>")
            _bpage.add_script_tag(path=os.path.join(NODE, "scratchblocks", "build", "scratchblocks.min.js"))
            uk = open(os.path.join(NODE, "scratchblocks", "locales", "uk.json"), encoding="utf-8").read()
            _bpage.evaluate("uk => { uk.aliases = {}; uk.commands && 0; window.scratchblocks.loadLanguages({uk}); }",
                            json.loads(uk))
        src = text.replace("↻", "@turnRight").replace("↺", "@turnLeft").replace("⚑", "@greenFlag")
        src = re.sub(r"(?m)^(\s*)кінець$", r"\1end", src)
        bad = _bpage.evaluate("""src => { const sb = window.scratchblocks;
          const doc = sb.parse(src, {languages: ['en', 'uk']});
          const v = sb.newView ? sb.newView(doc, {style: 'scratch3', scale: 1}) : null;
          const svg = v ? v.render() : sb.render(doc, {style: 'scratch3', scale: 1});
          const o = document.getElementById('o'); o.innerHTML = ''; o.appendChild(svg);
          const bad = []; const walk = x => { if (!x || typeof x !== 'object') return;
             if (x.info && x.info.category === 'obsolete') bad.push(x.stringify ? x.stringify() : '?');
             (x.scripts || x.blocks || x.children || []).forEach(walk); };
          walk(doc); return bad; }""", src)
        if bad:
            raise ValueError("scratchblocks не впізнав: " + "; ".join(bad))
        _bpage.locator("#o svg").screenshot(path=p, omit_background=True)
    from PIL import Image
    w, h = Image.open(p).size
    return p, w / scale, h / scale
