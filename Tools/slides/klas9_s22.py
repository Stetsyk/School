"""9 клас, урок ІІ-22. CREATE TABLE, INSERT, UPDATE, DELETE. Своя база; WHERE, який рятує дані."""
from klas9_deck import *
from bazy_sql import Q, N, QE, ROWS, SQL, attach, path
from dbshot import dbshot, dk

B = "книжки"
d = NDeck("ІІ-22", "Створюємо й змінюємо базу")
F = attach(d, B, "книжки")
BOOM = "UPDATE books SET copies = 0;"
assert ROWS(B, BOOM) == 12
boom = dbshot(path(B), sql=BOOM)
d.cover("UPDATE", "Чотири команди, що змінюють базу", lambda s: s.pic(1060, 170, 732, dk(boom, parts=[(0, 66, 530, 205), (0, 560, 640, 640)]), h=560), size=215,
        notes="Гачок: покажіть запит на скріні. «Адміністратор хотів записати, що одну книжку загубили. Що він натиснув?» Наступний слайд — наслідки.")
s = d.slide("Один забутий рядок", "Питаємо: «Що сталося з бібліотекою?» → за документами книжок немає жодної.\nТаке трапляється й у справжніх компаніях, тому професіонали спершу пишуть SELECT.")
s.h2("Один забутий рядок — і бібліотека порожня")
s.sql(128, 220, 816, 130, BOOM, size=40), s.sql(976, 220, 816, 130, "UPDATE books SET copies = 0\nWHERE id = 7;", size=36)
s.res(128, 380, 816, Q(B, "SELECT id, title, copies FROM books", BOOM), size=30, maxr=7, label="ЗМІНЕНО 12 РЯДКІВ"), s.res(976, 380, 816, Q(B, "SELECT id, title, copies FROM books", "UPDATE books SET copies = 0 WHERE id = 7;"), size=30, maxr=7, label="ЗМІНЕНО 1 РЯДОК")
s.note(920, "<b>UPDATE</b> і <b>DELETE</b> без <b>WHERE</b> зачіпають усю таблицю.", size=38)

s = d.slide("CREATE TABLE", "Кожен рядок у дужках — одне поле: ім’я, тип, обмеження. Кома після кожного, крім останнього.\nПитаємо: «Що буде, якщо не вказати прізвище?» → база відмовить через NOT NULL.")
s.h2("CREATE TABLE: описуємо таблицю словами")
RD = "CREATE TABLE readers (\n  id       INTEGER PRIMARY KEY,\n  surname  TEXT NOT NULL,\n  class    TEXT,\n  has_debt INTEGER DEFAULT 0\n);"
s.sql(128, 230, 960, 520, RD, size=40)
for k, (t, b_) in enumerate([("PRIMARY KEY", "ключ, база сама ставить 1, 2, 3…"), ("NOT NULL", "порожнім лишити не можна"), ("DEFAULT 0", "якщо мовчиш — буде 0"), ("Кома", "після кожного поля, крім останнього")]):
    s.card(1120, 230 + k * 132, 672, 118, None, f"<b>{t}</b> — {b_}", kind="blue" if k % 2 else "light", body_size=32)
s.card(128, 790, 1664, 180, "Імена", "Латиницею, малими, без пробілів: <b>join_date</b>, а не «Дата запису». Так база не заплутається.", kind="orange", title_size=34, body_size=34)

s = d.slide("INSERT", "Порядок значень = порядок полів. Текст — в одинарних лапках.\nid не вказуємо — база поставить сама.")
INS = "INSERT INTO readers (surname, class)\nVALUES ('Коваль', '9-Б'),\n       ('Бондар', '9-А');"
s.h2("INSERT: додаємо записи")
s.sql(128, 230, 1000, 300, INS, size=38)
s.res(1168, 230, 624, Q(B, "SELECT * FROM readers", RD + INS), size=30, label="РЕЗУЛЬТАТ")
s.table(128, 590, [980, 684], [["Помилка", "Чому"], ["VALUES (Коваль, 9-Б)", "текст без лапок"], ["(surname, class) VALUES ('Коваль')", "полів два, значення одне"], ["INSERT INTO readers (class) VALUES ('9-А')", "surname — NOT NULL, а його немає"]], row_h=92, size=34)
assert "NOT NULL" in QE(B, "INSERT INTO readers (class) VALUES ('9-А')", RD)

s = d.slide("Змінити й вилучити", "Правило трьох кроків повторіть хором. Діти показують пальцями крок.\nПитаємо: «Чому спершу SELECT?» → побачити, які саме рядки зачепить.")
s.h2("UPDATE і DELETE: безпечно в три кроки")
for k, (t, q, n_) in enumerate([("1. Подивись", "SELECT * FROM books WHERE year < 1900;", "Ті самі рядки? Скільки їх?"), ("2. Зміни", "UPDATE books SET copies = copies + 1 WHERE year < 1900;", "Та сама умова WHERE!"), ("3. Перевір", "SELECT * FROM books WHERE year < 1900;", "Скільки рядків змінено?")]):
    y = 230 + k * 160
    s.box(128, y, 1664, 144, "light" if k % 2 == 0 else "blue"), s.text(164, y, 330, 144, f"<b>{t}</b>", size=40, valign="center"), s.sql(470, y + 20, 880, 104, q, size=30), s.text(1380, y, 400, 144, n_, size=31, valign="center")
s.sql(128, 740, 1000, 120, "DELETE FROM books WHERE id = 5;", size=38), s.text(1168, 740, 624, 120, "Вилучає <b>цілий запис</b>, а не клітинку.", size=35, valign="center")
s.note(900, "«copies = copies + 1» — як у Python: старе значення плюс один.", size=36)

s = d.slide("Записати чи скасувати", "Справжній скрін. У DB Browser зміни спершу «чернеткові»: доки не натиснуто «Записати зміни», їх можна скасувати. Це називається транзакція.\n"
            "«Рядків постраждало» — справжній переклад програми. Посмійтеся разом: іноді воно справді так.")
s.h2("DB Browser: записати чи скасувати")
s.gsteps(["Скільки рядків змінено — <b>завжди читай</b>.", "<b>Скасувати зміни</b> — усе, як було.", "<b>Записати зміни</b> — назавжди. Після цього скасувати не можна!"], x=128, y=230, w=560, size=36)
s.gshot(740, 206, 1052, dk(boom, parts=[(340, 28, 660, 56), (0, 176, 400, 206), (345, 578, 660, 602)], marks=[(438, 580, 634, 600, "left"), (494, 31, 626, 53, "right"), (350, 31, 474, 53, "left")]), maxh=790, align="center")

d.zoshyt(["<b>CREATE TABLE</b> ім’я (поле ТИП, поле ТИП, …)<b>;</b>", "<b>INSERT INTO</b> таблиця (поля) <b>VALUES</b> (значення)<b>;</b>", "<b>UPDATE</b> таблиця <b>SET</b> поле = значення <b>WHERE</b> умова<b>;</b>", "<b>DELETE FROM</b> таблиця <b>WHERE</b> умова<b>;</b>",
          "Текст — в одинарних лапках, числа — без.", "<b>Без WHERE зміниться вся таблиця!</b> Спершу SELECT із тією самою умовою.", ("Обмеження", "PRIMARY KEY, NOT NULL, DEFAULT.")], notes="Питаємо: «Чим DELETE відрізняється від UPDATE … SET … = NULL?» → зникає запис / лише значення.", size=35)

MY = "CREATE TABLE games (\n  id     INTEGER PRIMARY KEY,\n  title  TEXT NOT NULL,\n  genre  TEXT,\n  rating REAL,\n  hours  INTEGER\n);"
MI = "INSERT INTO games (title, genre, rating, hours)\nVALUES ('Шахи', 'логіка', 9.5, 120),\n       ('Тетріс', 'аркада', 8.8, 40),\n       ('Скрабл', 'слова', 9.1, 15);"
d.umova("Своя база", ["<b>Нова база даних</b> → " + c("Моя база — Прізвище.db") + ". Віконце «Створити таблицю» — <b>Скасувати</b>.", "Оберіть тему: ігри, серіали, пісні, книжки, кросівки, рецепти.", "<b>Виконати SQL</b>: CREATE TABLE — ключ і ще <b>4 поля</b>: текст, текст, дріб (оцінка), ціле.",
        "INSERT — <b>три</b> свої записи одним запитом.", "SELECT * — перевірте. <b>Записати зміни</b>."], lambda s, x, y, w: s.res(x, y, w, Q(B, "SELECT * FROM games", MY + MI), size=30, label="НАПРИКЛАД, МАЄ ВИЙТИ"), minutes=12, lw=900, size=33,
        notes="Зарахувати: таблиця існує, ключ заповнився сам, три записи. Дріб — з крапкою: 9.5.\nЦя база знадобиться вдома й на наступних уроках.")
d.rozv("Своя база — зразок", ["id не вказуємо: база ставить 1, 2, 3.", "Дріб — із крапкою.", "Останнє поле — <b>без</b> коми.", "Назви полів — латиницею."], lambda s, x, y, w: (s.sql(x, y, w, 390, MY, size=34), s.sql(x, y + 410, w, 260, MI, size=32)), lw=480, notes="Учні пишуть своє — зразок лише для порівняння структури.")

T2 = [("Загубили один примірник «Маленького принца».", "UPDATE books SET copies = copies - 1\nWHERE title = 'Маленький принц';"), ("Прийшла книжка: «Тигролови», Багряний І., 1944, Проза, 480 с., 2 шт.", "INSERT INTO books (title, author, year, genre, pages, copies)\nVALUES ('Тигролови', 'Багряний І.', 1944, 'Проза', 480, 2);"),
      ("Жанр «Казка» тепер зветься «Казка для всіх».", "UPDATE books SET genre = 'Казка для всіх'\nWHERE genre = 'Казка';"), ("Списали всі книжки, старші за 1900 рік.", "DELETE FROM books WHERE year < 1900;")]
CN = [ROWS(B, q) for _, q in T2]
assert CN == [1, 1, 1, 1]
d.umova("Бібліотекар на зміні", ["Для кожної справи: спершу <b>SELECT</b> з умовою, потім команда."] + [t for t, _ in T2] + ["Наприкінці: SELECT * — скільки записів?"],
        lambda s, x, y, w: s.res(x, y, w, Q(B, "SELECT id, title, year, genre, copies FROM books WHERE id IN (1,2,3,5,6,10,11,12)"), size=28, count=False, label="ШМАТОК ТАБЛИЦІ books (УСЬОГО 12 ЗАПИСІВ)"), minutes=10, file=F, lw=780, size=33,
        star="Зробіть «катастрофу»: UPDATE без WHERE. А тоді — «Скасувати зміни».", notes="Після всіх справ записів 12: додали одну, списали одну («Кобзар», 1840).\nКожна команда має зачепити рівно 1 рядок.")
left = N(B, "SELECT * FROM books", "".join(q for _, q in T2))
assert left == 12
d.rozv("Бібліотекар — розв’язок", ["Кожна команда зачепила <b>1 рядок</b>.", "Списали «Кобзар» 1840 року.", f"Записів знову <b>{left}</b>: +1 і −1.", "Імена полів у INSERT пишемо явно."], lambda s, x, y, w: s.qsql(x, y, w, [(q, None) for _, q in T2], size=31, bottom=900), lw=440, notes="Питаємо: «Чи варто списувати найдавніший «Кобзар»?» — і поговоріть про те, що база виконає будь-який наказ.")

L2 = "ALTER TABLE books ADD COLUMN shelf TEXT;\nUPDATE books SET shelf = 'А'\nWHERE genre = 'Проза';"
L3 = "CREATE TABLE books_backup AS SELECT * FROM books;\nDELETE FROM books;\nINSERT INTO books SELECT * FROM books_backup;"
assert N(B, "SELECT * FROM books", L3) == 12
nA = N(B, "SELECT * FROM books WHERE shelf='А'", L2)
d.levels([("Зміни", "своя база", ["Додай ще <b>два</b> записи.", "Зміни оцінку в одному з них за <b>id</b>.", "Вилучи один запис."]), ("Допиши", "полиця", ["<b>ALTER TABLE books ADD COLUMN shelf TEXT;</b>", "Постав полицю «А» всій прозі: UPDATE ___ SET ___ WHERE ___", "Скільки рядків змінено?"]),
          ("Вигадай", "страховка", ["Зроби копію таблиці: <b>CREATE TABLE … AS SELECT …</b>", "Видали всі книжки.", "Поверни їх із копії однією командою."])], notes=f"Рівень 2: {nA} рядків. Рівень 3: резервна копія — те, що рятує справжні компанії.", bottom="Рівень 1 — у своїй базі, 2 і 3 — у файлі «книжки».")
d.rozv("Рівні — розв’язки", ["Рівень 1: UPDATE і DELETE — лише з <b>WHERE id = …</b>", f"Рівень 2: прози — <b>{nA}</b> книжок.", "Рівень 3: INSERT … SELECT копіює записи з іншої таблиці."], lambda s, x, y, w: (s.sql(x, y, w, 250, L2, size=36, label="РІВЕНЬ 2"), s.sql(x, y + 280, w, 250, L3, size=36, label="РІВЕНЬ 3")), lw=460, notes="Питаємо: «Чому копію роблять ДО змін?»")

PB = ["UPDATE books SET copies = 3", "INSERT INTO books VALUES ('Нова', 'Автор', 2024);", "UPDATE books SET title = Кобзар WHERE id = 1;", "DELETE books WHERE id = 5;", "CREATE TABLE t (id INTEGER, name TEXT,);", "DELETE FROM books WHERE year = 1911 OR 1928;"]
PA = ["немає WHERE — зміняться всі 12", "значень 3, а полів 7: перелічи поля", "текст без лапок: 'Кобзар'", "бракує FROM", "зайва кома перед дужкою", "треба year = 1911 OR year = 1928"]
assert "7 columns" in QE(B, PB[1]) and "syntax" in QE(B, PB[3]) and "syntax" in QE(B, PB[4]) and "no such column" in QE(B, PB[2])
for ans in (0, 1):
    s = d.paper("Без світла: знайди помилку" + (" — відповіді" if ans else ""), None if ans else ["У кожній команді одна помилка. Що не так? Запишіть правильно."], size=36, minutes=9, where="У зошиті · відповіді" if ans else None,
                notes="По 2 бали: 1 — знайдено, 1 — виправлено.\n№ 6 підступна: OR 1928 — завжди правда, тож видаляться ВСІ книжки." if ans else "№ 1 і № 6 база виконає без помилки — вони найнебезпечніші!")
    for k, q in enumerate(PB):
        y = (220 if ans else 300) + k * (126 if ans else 116)
        s.sql(128, y, 980 if ans else 1664, 108 if ans else 100, q, size=33)
        if ans:
            s.card(1128, y, 664, 108, None, PA[k], kind="orange", body_size=31, pad=24)
assert ROWS(B, PB[5]) == 12

d.rubric([("Своя база", "таблиця з ключем, три записи", 4), ("Бібліотекар", "чотири зміни, скрізь WHERE", 3), ("Рівень 1", "зміни у своїй базі", 1), ("Рівень 2", "нове поле й UPDATE", 2), ("Рівень 3", "резервна копія", 2)], notes="Без світла: по 2 бали за команду, разом 12.")
d.done()
