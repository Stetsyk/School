"""Бази для уроків SQL (9 клас, ІІ-21…ІІ-25) і справжнє виконання запитів.

Q(база, sql) → [назви стовпців, рядок, рядок…]; QE — текст помилки; X — кілька команд поспіль у копії бази (база не псується).
Бази будуються тут же (build): «бібліотека» (12 книжок, 5 читачів, 10 видач — як у конспектах уроків), «космопорт» — 400
вигаданих гравців, «детектив» — вигаданий ліцей для практичної № 9. Файли: .db (для DB Browser) і .sql (для sqliteonline.com)."""
import os
import random
import shutil
import sqlite3
import tempfile

DIR = os.path.join(tempfile.gettempdir(), "slides-cache", "sql")
os.makedirs(DIR, exist_ok=True)

BOOKS_SQL = """CREATE TABLE books (
  id     INTEGER PRIMARY KEY,
  title  TEXT    NOT NULL,
  author TEXT    NOT NULL,
  year   INTEGER,
  genre  TEXT,
  pages  INTEGER,
  copies INTEGER
);

INSERT INTO books VALUES
 (1,'Кобзар','Шевченко Т.',1840,'Поезія',320,5),
 (2,'Собор','Гончар О.',1968,'Проза',410,2),
 (3,'Лісова пісня','Українка Леся',1911,'Драма',180,4),
 (4,'Місто','Підмогильний В.',1928,'Проза',350,3),
 (5,'Тіні забутих предків','Коцюбинський М.',1911,'Проза',120,6),
 (6,'Інтернат','Жадан С.',2017,'Проза',336,2),
 (7,'Записки українського самашедшого','Костенко Л.',2010,'Проза',416,1),
 (8,'Танці з кістками','Сем’янків А.',2022,'Трилер',368,3),
 (9,'Гаррі Поттер і філософський камінь','Ролінг Дж.',1997,'Фентезі',320,8),
 (10,'Володар Перснів','Толкін Дж.',1954,'Фентезі',1178,2),
 (11,'Маленький принц','Сент-Екзюпері А.',1943,'Казка',96,7),
 (12,'1984','Орвелл Дж.',1949,'Антиутопія',328,4);
"""

READERS_SQL = """CREATE TABLE readers (
  id      INTEGER PRIMARY KEY,
  surname TEXT NOT NULL,
  name    TEXT NOT NULL,
  class   TEXT
);

INSERT INTO readers VALUES
 (1,'Коваль','Олена','9-Б'),
 (2,'Ткаченко','Юрій','9-А'),
 (3,'Бондар','Олег','9-Б'),
 (4,'Лисенко','Тарас','8-А'),
 (5,'Марчук','Анна','9-В');

CREATE TABLE loans (
  id        INTEGER PRIMARY KEY,
  book_id   INTEGER NOT NULL REFERENCES books(id),
  reader_id INTEGER NOT NULL REFERENCES readers(id),
  taken     DATE,
  returned  DATE
);

INSERT INTO loans VALUES
 (1,1,1,'2026-02-02','2026-02-16'),
 (2,9,2,'2026-02-03',NULL),
 (3,11,1,'2026-02-05','2026-02-12'),
 (4,12,3,'2026-02-05',NULL),
 (5,9,4,'2026-02-09','2026-02-20'),
 (6,5,2,'2026-02-10',NULL),
 (7,3,5,'2026-02-11','2026-02-18'),
 (8,9,3,'2026-02-14',NULL),
 (9,1,4,'2026-02-16',NULL),
 (10,11,5,'2026-02-17','2026-02-24');
"""


def rows_sql(table, rows):
    def v(x):
        return "NULL" if x is None else (str(x) if isinstance(x, (int, float)) else "'" + x.replace("'", "’") + "'")
    return f"INSERT INTO {table} VALUES\n" + ",\n".join(" (" + ",".join(v(x) for x in r) + ")" for r in rows) + ";\n"


def kosmoport():
    """400 вигаданих гравців вигаданої гри й 8 екіпажів."""
    R = random.Random(906)
    a = "Зоряний Тихий Рудий Залізний Швидкий Космічний Нічний Дикий Мудрий Сонний Веселий Срібний Гострий Синій Крижаний Вогняний".split()
    b = "Лис Кіт Вовк Борсук Їжак Яструб Дракон Кавун Пельмень Вареник Кактус Робот Пінгвін Бобер Тигр Крук Сом Гриб".split()
    cities = ["Київ"] * 7 + ["Львів"] * 5 + ["Харків"] * 5 + ["Одеса"] * 5 + ["Дніпро"] * 4 + ["Полтава"] * 3 + ["Луцьк"] * 2 + ["Чернігів"] * 2 + ["Ужгород", "Суми"]
    crews = [(1, "Комета", "Полтава"), (2, "Чумацький Шлях", "Київ"), (3, "Гравітація", "Харків"), (4, "Нульовий кисень", "Львів"),
             (5, "Орбіта 7", "Одеса"), (6, "Тихий вакуум", "Дніпро"), (7, "Кротові нори", "Київ"), (8, "Останній вареник", "Луцьк")]
    names, pl = set(), []
    for i in range(1, 401):
        while True:
            n = R.choice(a) + R.choice(b) + (str(R.randint(2, 99)) if R.random() < .55 else "")
            if n not in names:
                names.add(n)
                break
        lv = min(80, max(1, int(R.gammavariate(2.1, 11))))
        hours = max(1, int(lv * R.uniform(1.5, 9)))
        coins = max(0, int(lv * R.uniform(5, 160)))
        crew = R.randint(1, 8) if R.random() < .82 else None
        y, m = R.choice([2023, 2024, 2024, 2025, 2025, 2025]), R.randint(1, 12)
        pl.append((i, n, R.choice(cities), lv, coins, hours, crew, f"{y}-{m:02d}-{R.randint(1, 28):02d}"))
    return ("""CREATE TABLE crews (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  base TEXT
);

""" + rows_sql("crews", crews) + """
CREATE TABLE players (
  id      INTEGER PRIMARY KEY,
  nick    TEXT NOT NULL,
  city    TEXT,
  level   INTEGER,
  coins   INTEGER,
  hours   INTEGER,
  crew_id INTEGER REFERENCES crews(id),
  joined  DATE
);

""" + rows_sql("players", pl))


def detektyv():
    """Вигаданий ліцей: зник кубок. Розв’язок — рівно одна людина (перевіряє klas9_s25.py)."""
    R = random.Random(2605)
    fem = "Анна Софія Марія Дарина Злата Соломія Єва Поліна Вікторія Олена Ірина Юлія Катерина Мирослава Оксана".split()
    mas = "Максим Артем Данило Матвій Іван Богдан Назар Тимофій Олег Юрій Остап Роман Андрій Захар Лев".split()
    sur = ("Бондаренко Коваленко Шевчук Кравчук Ткачук Мельник Поліщук Савчук Гончаренко Лисенко Руденко Марченко Мороз Кравець Павленко Клименко "
           "Левчук Петрик Дяченко Панченко Гнатюк Романюк Ващук Яценко Кузьменко Білик Захарчук Гаврилюк Костюк Данилюк Харчук Сидоренко Журба Стельмах "
           "Вовк Соловей Зозуля Гайовий Чорний Дорошенко Тимчук Осадчук Жук Приходько Кухар Скиба Заєць Кобзар Лопата Горобець").split()
    clubs = ["Робототехніка", "Театр", "Шахи", "Волейбол", "Хор", None]
    classes = ["8-А", "8-Б", "9-А", "9-Б", "10-А", "11-А"]
    R.shuffle(sur)
    ppl = []
    for i in range(48):
        nm = R.choice(fem if i % 2 else mas)
        ppl.append([i + 1, sur[i], nm, classes[i % 6], R.choice(clubs)])
    b9 = [p for p in ppl if p[3] == "9-Б"]            # 8 учнів 9-Б: рівно четверо — робототехніки
    for k, p in enumerate(b9):
        p[4] = "Робототехніка" if k in (1, 2, 4, 7) else R.choice(["Театр", "Шахи", "Хор"])
    s1, s2, s3, s4 = [b9[k] for k in (1, 2, 4, 7)]
    s2[1], s2[2] = "Зоряна", "Ліна"
    s2[1], s2[2] = "Стельмах", "Ліна"
    for p in ppl:
        if p is not s2 and p[1] == "Стельмах":
            p[1] = "Верес"
    wit = next(p for p in ppl if p[3] == "8-А")       # чергова
    wit[1], wit[2], wit[4] = "Марчук", "Анна", "Хор"
    lock = {}
    for p in ppl:
        lock[p[0]] = R.choice([1, 3, 4]) * 100 + p[0]
    lock[s2[0]] = 214
    lock[s1[0]] = 100 + s1[0]
    lock[s3[0]] = 227
    lock[s4[0]] = 300 + s4[0]
    for p in R.sample([q for q in ppl if q not in (s1, s2, s3, s4)], 9):
        lock[p[0]] = 240 + p[0]
    gates, gid = [], 0
    for day in ("2026-05-13", "2026-05-14", "2026-05-15"):
        for p in R.sample(ppl, 48):
            if R.random() < .08 and p not in (s1, s2, s3, s4, wit):
                continue
            gid += 1
            h, m = R.choice([(13, 0), (14, 0), (14, 0), (15, 0), (15, 0), (16, 0)])[0], R.randint(0, 59)
            if day == "2026-05-15":
                h, m = {s1[0]: (16, 10), s2[0]: (16, 25), s3[0]: (15, 5), s4[0]: (16, 40)}.get(p[0], (h, m))
            gates.append((gid, p[0], day, f"{R.choice([7, 8, 8]):02d}:{R.randint(10, 55):02d}", f"{h:02d}:{m:02d}"))
    ev = [("2026-05-13", "09:20", "Актова зала", "Репетиція хору."), ("2026-05-13", "11:40", "Їдальня", "Скінчилися булочки з маком."),
          ("2026-05-14", "10:15", "Хол", "До стенда поставили кубок за перемогу в олімпіаді з інформатики."), ("2026-05-14", "13:05", "Спортзал", "Знайдено чужий рюкзак."),
          ("2026-05-14", "15:30", "Кабінет 12", "Гурток робототехніки: робот утік у коридор."), ("2026-05-15", "08:05", "Хол", "Кубок на місці."),
          ("2026-05-15", "12:20", "Їдальня", "Знову скінчилися булочки з маком."), ("2026-05-15", "15:20", "Хол", "Кубок на місці. Чергує Марчук Анна."),
          ("2026-05-15", "15:50", "Хол", "Стенд порожній! Кубок зник. Запитати чергову."), ("2026-05-15", "16:55", "Двір", "Двірник знайшов рукавичку.")]
    ev = [(i + 1, *e) for i, e in enumerate(ev)]
    other = R.sample([p for p in ppl if p not in (s1, s2, s3, s4, wit)], 5)
    te = [(wit[0], "Бачила зі спини: хтось із 9-Б у кофті гуртка «Робототехніка». Побіг до шафок."),
          (s3[0], "Я пішов раніше, о третій. Кубка не бачив." if s3[2] in mas else "Я пішла раніше, о третій. Кубка не бачила."),
          (s4[0], "Після уроків паяли робота. Виходили всі пізно."),
          (other[0][0], "Моя шафка в крилі «200». Там хтось гримів чимось металевим!"),
          (other[1][0], "Булочки були смачні."), (other[2][0], "Нічого не знаю, грав у шахи." if other[2][2] in mas else "Нічого не знаю, грала в шахи."),
          (other[3][0], "Бачив рукавичку на подвір’ї." if other[3][2] in mas else "Бачила рукавичку на подвір’ї."), (other[4][0], "О котрій дзвоник?")]
    te = [(i + 1, *t) for i, t in enumerate(te)]
    ver = [(p[0], "Ні. Є алібі: шукайте далі.") for p in ppl]
    ver[s2[0] - 1] = (s2[0], "Так, це я! Кубок у шафці 214. Хотіла відполірувати його до свята — сюрприз :)")
    return """CREATE TABLE people (
  id      INTEGER PRIMARY KEY,
  surname TEXT NOT NULL,
  name    TEXT NOT NULL,
  class   TEXT,
  club    TEXT
);
""" + rows_sql("people", ppl) + """
CREATE TABLE events (
  id    INTEGER PRIMARY KEY,
  day   DATE,
  time  TEXT,
  place TEXT,
  note  TEXT
);
""" + rows_sql("events", ev) + """
CREATE TABLE testimony (
  id        INTEGER PRIMARY KEY,
  person_id INTEGER REFERENCES people(id),
  words     TEXT
);
""" + rows_sql("testimony", te) + """
CREATE TABLE gates (
  id        INTEGER PRIMARY KEY,
  person_id INTEGER REFERENCES people(id),
  day       DATE,
  time_in   TEXT,
  time_out  TEXT
);
""" + rows_sql("gates", gates) + """
CREATE TABLE lockers (
  number    INTEGER PRIMARY KEY,
  person_id INTEGER REFERENCES people(id)
);
""" + rows_sql("lockers", sorted((n, p) for p, n in lock.items())) + """
CREATE TABLE verdict (
  person_id INTEGER PRIMARY KEY REFERENCES people(id),
  answer    TEXT
);
""" + rows_sql("verdict", ver)


SQL = {"бібліотека": BOOKS_SQL + "\n" + READERS_SQL, "книжки": BOOKS_SQL, "космопорт": kosmoport(), "детектив": detektyv()}


def path(name):
    """Шлях до .db (будується щоразу наново — вміст той самий)."""
    p = os.path.join(DIR, name + ".db")
    t = SQL[name]
    m = p + ".sql"
    if not os.path.exists(p) or open(m, encoding="utf-8").read() != t:
        if os.path.exists(p):
            os.remove(p)
        con = sqlite3.connect(p)
        con.executescript(t)
        con.commit(), con.close()
        open(m, "w", encoding="utf-8").write(t)
    return p


def _open(db):
    con = sqlite3.connect(":memory:")
    con.executescript(SQL[db])
    con.execute("PRAGMA foreign_keys = ON")
    return con


def Q(db, sql, before=None):
    """Справжній результат запиту; before — команди, виконані перед ним."""
    con = _open(db)
    if before:
        con.executescript(before)
        con.execute("PRAGMA foreign_keys = ON")
    cur = con.execute(sql)
    return [tuple(q[0] for q in cur.description)] + cur.fetchall()


def N(db, sql, before=None):
    return len(Q(db, sql, before)) - 1


def QE(db, sql, before=None):
    """Справжнє повідомлення про помилку."""
    con = _open(db)
    try:
        if before:
            con.executescript(before)
            con.execute("PRAGMA foreign_keys = ON")
        con.execute(sql)
    except sqlite3.Error as e:
        return str(e)
    raise AssertionError("помилки немає: " + sql)


def ROWS(db, sql, before=None):
    """Скільки рядків зачепила команда UPDATE / DELETE / INSERT."""
    con = _open(db)
    if before:
        con.executescript(before)
    return con.execute(sql).rowcount


def attach(d, name, title=None):
    """«Заготовка — name.db» і «.sql» у «Додатки» уроку."""
    t = title or name
    d.attach(f"Заготовка — {t}.db", src=path(name))
    d.attach(f"Заготовка — {t}.sql", data=SQL[name])
    return f"Заготовка — {t}.db"
