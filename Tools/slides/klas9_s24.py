"""9 клас, урок ІІ-24. Зв’язок таблиць: зовнішній ключ, JOIN. Підсумкові функції, GROUP BY."""
from klas9_deck import *
from bazy_sql import Q, N, QE, attach, path
from dbshot import dbshot, dk

L, K = "бібліотека", "космопорт"
d = NDeck("ІІ-24", "Зв’язок таблиць. JOIN і GROUP BY")
F, F2 = attach(d, L), attach(d, K)
CR = "SELECT crews.name, COUNT(*) AS гравців\nFROM players\nJOIN crews ON players.crew_id = crews.id\nGROUP BY crews.name\nORDER BY COUNT(*) DESC;"
d.cover("JOIN", "Дві таблиці — одна відповідь", lambda s: s.pic(1060, 170, 732, dk(dbshot(path(K), sql=CR), parts=[(0, 176, 530, 300), (0, 362, 530, 552)]), h=580), size=265,
        notes="Гачок: «Олена змінила номер телефону. Він записаний у 30 рядках. Виправили 29. Який номер правильний?» Наступний слайд.")

BIG = [("книжка", "читачка", "клас", "телефон"), ("Кобзар", "Коваль Олена", "9-Б", "050 111 22 33"), ("Маленький принц", "Коваль Олена", "9-Б", "050 111 22 33"), ("1984", "Бондар Олег", "9-Б", "067 555 01 02"), ("Місто", "Коваль Олена", "9-Б", "050 111 22 34 ?")]
s = d.slide("Одна велика таблиця", "Знайдіть помилку у таблиці: два різні телефони однієї Олени. Де правда — невідомо.\nПитаємо: «Скільки рядків виправляти, якщо Олена взяла 30 книжок?» → 30. «А якщо телефон в окремій таблиці?» → 1.")
s.h2("Чому не одна велика таблиця?")
s.res(128, 230, 1664, BIG, size=36, count=False, full=True)
cards3(s, [("Повтори", ["Телефон Олени записано тричі."]), ("Різнобій", ["Виправили не скрізь — тепер два номери."]), ("Втрата", ["Вилучили останню видачу — зникла й читачка."])], y=580, h=250, body_size=35)
s.note(870, "Правило баз даних: <b>один факт — в одному місці</b>.", size=40)

s = d.slide("Зовнішній ключ", "Пройдіть стрілками: видача № 4 → книжка 12 → «1984»; читач 3 → Бондар.\nПитаємо: «Хто взяв книжку у видачі № 3?» → Коваль, «Маленький принц».\nУ DB Browser перевірку зв’язків увімкнено; в інших програмах SQLite її вмикають командою PRAGMA foreign_keys = ON.")
s.h2("Зовнішній ключ: число, що веде в іншу таблицю")
s.res(128, 270, 460, Q(L, "SELECT id, title FROM books WHERE id IN (1, 11, 12)"), size=30, count=False, label="books"), s.res(660, 270, 640, Q(L, "SELECT id, book_id, reader_id, taken FROM loans WHERE id IN (1, 3, 4)"), size=30, count=False, label="loans — ВИДАЧІ"), s.res(1400, 270, 392, Q(L, "SELECT id, surname FROM readers"), size=28, count=False, label="readers")
s.raw('<svg style="position:absolute;left:0px;top:0px" width="1920" height="1080"><defs><marker id="ar" markerWidth="18" markerHeight="16" refX="14" refY="8" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L18,8 L0,16 z" fill="#F2711C"/></marker></defs>'
      '<path d="M795 245 C 700 205, 420 205, 200 262" stroke="#F2711C" stroke-width="5" fill="none" marker-end="url(#ar)"/><path d="M1000 245 C 1100 205, 1300 205, 1425 262" stroke="#F2711C" stroke-width="5" fill="none" marker-end="url(#ar)"/></svg>')
s.card(128, 640, 816, 300, "Зовнішній ключ", ["Поле, що зберігає <b>id</b> запису з іншої таблиці.", "<b>book_id</b> → books.id, <b>reader_id</b> → readers.id."], kind="blue", title_size=38, body_size=35)
s.card(976, 640, 816, 300, "База пильнує", ["Видати книжку № 99, якої немає?", f"<b>{QE(L, 'INSERT INTO loans VALUES (11,99,1,NULL,NULL)')}</b>"], kind="orange", title_size=38, body_size=35)

J = "SELECT readers.surname, loans.taken\nFROM loans\nJOIN readers ON loans.reader_id = readers.id;"
cross = N(L, "SELECT * FROM loans, readers")
s = d.slide("JOIN", "Читайте вголос: «візьми видачі, приєднай читачів, де номер читача збігається».\nПитаємо: «Що буде без ON?» → кожна видача з кожним читачем: 10 × 5 = 50 рядків нісенітниці.")
s.h2("JOIN: склеюємо таблиці за ключем")
s.sql(128, 230, 1100, 230, J, size=37)
s.res(1268, 230, 524, Q(L, J), size=30, maxr=5, count=False)
for k, (a, b_, kd) in enumerate([("FROM loans", "починаємо з видач", "light"), ("JOIN readers", "приєднуємо читачів", "blue"), ("ON loans.reader_id = readers.id", "правило: <b>за чим</b> склеювати", "orange")]):
    s.box(128, 500 + k * 116, 1100, 102, kd), s.text(160, 500 + k * 116, 560, 102, f'<span style="font-family:Roboto Mono;font-weight:700">{a}</span>', size=29, valign="center"), s.text(740, 500 + k * 116, 470, 102, b_, size=33, valign="center")
s.card(1268, 600, 524, 248, "Крапка", "<b>readers.id</b> — поле id саме з таблиці readers: id є в обох.", kind="light", title_size=34, body_size=32)
s.note(890, f"Забули ON? Кожен з кожним: 10 × 5 = <b>{cross}</b> рядків.", size=37)
assert cross == 50

G = "SELECT city, COUNT(*), MAX(level)\nFROM players\nGROUP BY city;"
s = d.slide("Підсумки й групи", "Аналогія: розкласти картки гравців на купки за містом, а тоді порахувати кожну купку.\nПитаємо: «Що буде, якщо прибрати GROUP BY?» → один рядок на всіх 400.")
s.h2("COUNT, AVG, GROUP BY: рахуємо купками")
s.table(128, 230, [330, 470], [["Функція", "Що рахує"], ["COUNT(*)", "скільки рядків"], ["SUM(поле)", "сума"], ["AVG(поле)", "середнє"], ["MIN, MAX", "найменше, найбільше"], ["ROUND(x, 1)", "округлити"]], row_h=78, size=33)
s.sql(976, 230, 816, 220, G, size=38), s.res(976, 480, 816, Q(K, G), size=30, maxr=5)
s.card(128, 740, 800, 230, "GROUP BY city", "Розклади рядки на купки за містом і порахуй <b>кожну окремо</b>.", kind="blue", title_size=38, body_size=35)
s.note(900, "", size=20) if False else None
s.card(976, 800, 816, 170, None, "У SELECT — лише поле групування й функції.", kind="orange", body_size=35)

d.zoshyt([("Зовнішній ключ", "поле, що зберігає id запису з іншої таблиці. Записують REFERENCES."), "<b>Один факт — в одному місці.</b>", "<b>FROM</b> loans <b>JOIN</b> readers <b>ON</b> loans.reader_id = readers.id", "Без <b>ON</b> кожен рядок з’єднається з кожним.", "<b>COUNT(*)</b>, <b>SUM</b>, <b>AVG</b>, <b>MIN</b>, <b>MAX</b> — підсумок за багатьма рядками.",
          "<b>GROUP BY</b> поле — підсумок для кожної групи окремо.", "Порядок: SELECT → FROM → JOIN … ON → WHERE → GROUP BY → ORDER BY → LIMIT"], notes="HAVING — у рівні 3, до зошита не обов’язково.", size=35)

J1 = "SELECT books.title, loans.taken\nFROM loans\nJOIN books ON loans.book_id = books.id;"
J2 = "SELECT books.title, loans.taken\nFROM loans\nJOIN books ON loans.book_id = books.id\nWHERE loans.returned IS NULL;"
J3 = "SELECT books.title, readers.surname, readers.class\nFROM loans\nJOIN books   ON loans.book_id = books.id\nJOIN readers ON loans.reader_id = readers.id\nWHERE loans.returned IS NULL;"
assert (N(L, J1), N(L, J2), N(L, J3)) == (10, 5, 5)
d.umova("Що зараз на руках?", ["Виведіть <b>назву книжки</b> й <b>дату видачі</b> для всіх видач. Має бути <b>10</b> рядків.", "Лише ті, що <b>не повернуто</b>: returned порожнє. Має бути <b>5</b>.", "⭐ Додайте <b>прізвище</b> й <b>клас</b>: ще один JOIN."],
        lambda s, x, y, w: (s.res(x, y, w, Q(L, "SELECT * FROM loans WHERE id < 6"), size=30, count=False, label="loans (10 ЗАПИСІВ)"), s.card(x, y + 400, w, 210, "Зв’язки", ["loans.<b>book_id</b> → books.<b>id</b> (title, author…)", "loans.<b>reader_id</b> → readers.<b>id</b> (surname, class…)"], kind="blue", title_size=34, body_size=33)), minutes=11, file=F, lw=800, size=37,
        notes="Вийшло 120 рядків? Забули ON.\n«ambiguous column name: id» — не вказали таблицю перед крапкою.")
d.rozv("Що на руках — розв’язок", ["Спершу JOIN, тоді WHERE.", "Порожнє — IS NULL.", "Третя таблиця — ще один JOIN … ON."], lambda s, x, y, w: (s.sql(x, y, w, 230, J2, size=33, label="ПУНКТ 2"), s.sql(x, y + 246, w, 270, J3, size=31, label="⭐ ТРИ ТАБЛИЦІ"), s.res(x, y + 532, w, Q(L, J3), size=25, count=False)), lw=440, notes="Це справжнє питання бібліотекарки: що й у кого зараз на руках.")
C1 = "SELECT city, COUNT(*) AS гравців\nFROM players\nGROUP BY city\nORDER BY COUNT(*) DESC;"
C3 = "SELECT crews.name, ROUND(AVG(level), 1) AS середній\nFROM players\nJOIN crews ON players.crew_id = crews.id\nGROUP BY crews.name\nORDER BY AVG(level) DESC;"
win = Q(K, C3)[1]
d.umova("Битва екіпажів", ["Скільки гравців у кожному <b>місті</b>? Від найбільшого.", "Скільки гравців у кожному <b>екіпажі</b> (crews.name)? Потрібен JOIN.", "У якого екіпажу найвищий <b>середній рівень</b>? Округліть до десятих.", "Хто переміг у вашій битві?"],
        lambda s, x, y, w: (s.res(x, y, w, Q(K, "SELECT nick, level, crew_id FROM players WHERE crew_id IS NOT NULL LIMIT 4"), size=30, count=False, label="players (400 ЗАПИСІВ)"), s.res(x, y + 330, w, Q(K, "SELECT * FROM crews"), size=27, count=False, label="crews")), minutes=10, file=F2, lw=800, size=37,
        notes=f"Перемогли: {win[0]}, {win[1]}.\nПитаємо: «Чому сума гравців в екіпажах менша за 400?» → у декого crew_id порожній, JOIN їх пропускає.")
d.rozv("Битва екіпажів — розв’язок", ["1: групуємо за city.", "2: той самий запит, що й 3, лише COUNT(*).", f"3: перемогли «<b>{win[0]}</b>», {win[1]}.", "Гравці без екіпажу в JOIN не потрапляють."], lambda s, x, y, w: (s.sql(x, y, w, 240, C1, size=32, label="ПУНКТ 1"), s.sql(x, y + 252, w, 290, C3, size=31, label="ПУНКТ 3"), s.res(x, y + 558, w, Q(K, C3), size=26, maxr=4, count=False)), lw=460, notes="Стандартна форма: JOIN → GROUP BY → ORDER BY.")

L2 = "SELECT readers.surname, COUNT(*) AS книжок\nFROM loans\nJOIN readers ON loans.reader_id = readers.id\nGROUP BY readers.surname;"
L3 = "SELECT books.title, COUNT(*) AS видач\nFROM loans\nJOIN books ON loans.book_id = books.id\nGROUP BY books.title\nHAVING COUNT(*) > 1;"
d.levels([("Зміни", "інші підсумки", ["Візьми запит про міста.", "Замість кількості — <b>найбільше монет</b> у кожному місті.", "Потім — середні години."]), ("Допиши", "читачі", ["Скільки книжок узяв кожен читач?", "SELECT ___, COUNT(*) FROM loans JOIN ___ ON ___ GROUP BY ___;"]),
          ("Вигадай", "хіти бібліотеки", ["Книжки, які брали <b>більше ніж раз</b>.", "WHERE фільтрує рядки <b>до</b> групування, а групи — <b>HAVING COUNT(*) &gt; 1</b> після GROUP BY."])], notes="Рівень 2: кожен узяв по 2 книжки. Рівень 3: " + ", ".join(f"{a} — {b_}" for a, b_ in Q(L, L3)[1:]) + ".", bottom="Рівень 1 — «космопорт», 2 і 3 — «бібліотека».")
d.rozv("Рівні — розв’язки", ["Рівень 1: MAX(coins), AVG(hours).", "Рівень 2: усі взяли порівну — по 2.", "Рівень 3: HAVING — умова для груп."], lambda s, x, y, w: (s.sql(x, y, w, 230, L2, size=33, label="РІВЕНЬ 2"), s.sql(x, y + 250, w, 270, L3, size=31, label="РІВЕНЬ 3"), s.res(x, y + 540, w, Q(L, L3), size=28, count=False)), lw=440, notes="LEFT JOIN — для допитливих: показує й книжки, яких не брали жодного разу.")

SP = "SELECT students.surname, grades.subject, grades.mark\nFROM grades\nJOIN students ON grades.student_id = students.id;"
SG = "SELECT students.surname, AVG(grades.mark)\nFROM grades\nJOIN students ON grades.student_id = students.id\nGROUP BY students.surname;"
BEF = "CREATE TABLE students(id INTEGER PRIMARY KEY, surname TEXT, class TEXT);CREATE TABLE grades(id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES students(id), subject TEXT, mark INTEGER);INSERT INTO students VALUES (1,'Гай','9-А'),(2,'Лис','9-А'),(3,'Мак','9-Б');INSERT INTO grades VALUES (1,1,'Алгебра',10),(2,1,'Хімія',8),(3,2,'Алгебра',7),(4,3,'Хімія',11),(5,2,'Хімія',9);"
for ans in (0, 1):
    s = d.paper("Без світла: журнал" + (" — відповіді" if ans else ""), None if ans else ["Намалюйте стрілку від зовнішнього ключа до первинного.", "Випишіть результат JOIN: прізвище, предмет, бал (5 рядків).", "Обчисліть середній бал кожного учня — це GROUP BY.", "Напишіть обидва запити."], w=800, size=35, minutes=10, where="У зошиті · відповіді" if ans else None,
                notes="Бали: стрілка — 1, JOIN — 4, середні — 3, запити — 4." if ans else "Дані маленькі навмисне: усе рахується усно.")
    x = 980
    if ans:
        s.res(128, 220, 560, Q(L, SP, BEF), size=31, count=False, label="JOIN"), s.res(128, 620, 560, Q(L, SG, BEF), size=31, count=False, label="GROUP BY")
        s.sql(740, 260, 1052, 230, SP, size=33), s.sql(740, 660, 1052, 260, SG, size=33)
        s.text(740, 510, 1052, 90, "Стрілка: grades.<b>student_id</b> → students.<b>id</b>", size=35)
    else:
        s.res(x, 212, 812, Q(L, "SELECT * FROM students", BEF), size=34, count=False, label="students"), s.res(x, 530, 812, Q(L, "SELECT * FROM grades", BEF), size=34, count=False, label="grades")
        s.sql(128, 700, 800, 270, "SELECT ___.surname, ___\nFROM grades\nJOIN ___ ON ___ = ___\nGROUP BY ___;", size=36, label="КАРКАС")

d.rubric([("Що на руках", "JOIN … ON, 10 і 5 рядків", 4), ("Битва екіпажів", "GROUP BY і JOIN разом", 3), ("Рівень 1", "інша функція", 1), ("Рівень 2", "книжки кожного читача", 2), ("Рівень 3", "HAVING", 2)], notes="Без світла: стрілка — 1, JOIN — 4, середні — 3, запити — 4.")
d.done()
