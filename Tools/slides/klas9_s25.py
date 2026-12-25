"""9 клас, урок ІІ-25. Практична робота № 9 «Пошук і узагальнення даних мовою SQL»: бібліотека + SQL-детектив."""
from klas9_deck import *
from bazy_sql import Q, N, attach, path
from dbshot import dbshot, dk

L, D = "бібліотека", "детектив"
d = NDeck("ІІ-25", "Практична робота № 9. SQL-детектив")
F, F2 = attach(d, L), attach(d, D)
E1 = "SELECT time, note FROM events\nWHERE day = '2026-05-15' AND place = 'Хол';"
d.cover("Справа № 9", "Зник кубок. Свідків багато. Є лише SQL", lambda s: s.pic(1060, 170, 732, dk(dbshot(path(D), sql=E1), parts=[(0, 176, 530, 235), (0, 362, 530, 480)]), h=560), size=128,
        notes="Гачок: «15 травня зі стенда в холі зник кубок за олімпіаду з інформатики. Поліцію не кличемо — у нас є база даних ліцею». Усі люди й події вигадані.\nУрок: 10 хв бібліотека, 20 хв детектив.")

s = d.slide("Запишіть у зошит", "Ліву колонку діти переписують. Лишіть цей слайд на екрані на хвилину або роздайте. На кожному слайді-завданні потрібне повторено.")
s.h2("Запишіть: порядок частин запиту"), s.pill("У зошиті · 4 хв")
for k, (a, b_) in enumerate([("SELECT", "поля або COUNT, AVG…"), ("FROM", "таблиця"), ("JOIN … ON", "друга таблиця, за яким ключем"), ("WHERE", "умова на рядки"), ("GROUP BY", "на які купки"), ("ORDER BY … DESC", "порядок"), ("LIMIT", "скільки рядків")]):
    s.box(128, 222 + k * 104, 900, 92, "light" if k % 2 else "blue"), s.text(156, 222 + k * 104, 380, 92, f'<span style="font-family:Roboto Mono;font-weight:700">{a}</span>', size=32, valign="center"), s.text(530, 222 + k * 104, 480, 92, b_, size=32, valign="center")
s.card(1060, 222, 732, 716, "П’ять пасток", ["<b>= NULL</b> → треба IS NULL.", "<b>JOIN без ON</b> → кожен із кожним.", "<b>AND і OR без дужок</b> → зайві рядки.", "<b>Текст без лапок</b> → «no such column».", "<b>UPDATE без WHERE</b> → зіпсовано все."], kind="orange", title_size=42, body_size=37, valign="flex-start")

T = [("Книжки після 1950 року: назва, рік, від найновішої.", "SELECT title, year FROM books\nWHERE year > 1950 ORDER BY year DESC;"), ("Скільки книжок у кожному жанрі?", "SELECT genre, COUNT(*) FROM books\nGROUP BY genre;"), ("Не повернуті: назва й дата видачі.", "SELECT books.title, loans.taken FROM loans\nJOIN books ON loans.book_id = books.id\nWHERE loans.returned IS NULL;"),
     ("Найпопулярніша книжка: назва й кількість видач.", "SELECT books.title, COUNT(*) FROM loans\nJOIN books ON loans.book_id = books.id\nGROUP BY books.title ORDER BY COUNT(*) DESC LIMIT 1;")]
A = [N(L, q) for _, q in T]
hit = Q(L, T[3][1])[1]
assert hit[1] == 3
d.umova("Частина 1. Бібліотека", ["Створіть документ " + c("ПР9 — Прізвище") + ". До кожного пункту — запит і скільки рядків."] + [t for t, _ in T], lambda s, x, y, w: (s.card(x, y, w, 330, "Таблиці", ["<b>books</b>: id, title, author, year, genre, pages, copies", "<b>readers</b>: id, surname, name, class", "<b>loans</b>: id, book_id, reader_id, taken, returned"], kind="light", title_size=36, body_size=31), s.card(x, y + 350, w, 190, "Зв’язки", ["loans.book_id = books.id", "loans.reader_id = readers.id"], kind="blue", title_size=36, body_size=33)), minutes=10, file=F, lw=820, size=36, notes=f"Рядків: {A}. Хіт: {hit[0]}, {hit[1]} видачі.")
d.rozv("Частина 1 — розв’язок", ["Після 1950 — від найновішої.", "Купки за жанром.", "Порожня дата — IS NULL.", f"Хіт: {hit[0]}."], lambda s, x, y, w: s.qsql(x, y, w, [(q, f"<b>{rows_word(n)}</b>") for (_, q), n in zip(T, A)], aw=210, size=29), lw=400, notes="По 1 балу за пункт.")

s = d.slide("Справа про кубок", "Прочитайте справу вголос, повільно, як диктор. Питаємо: «З якої таблиці почнете?» → events.\nНехай діти кажуть, що може дізнатися слідчий із кожної таблиці.")
s.h2("Справа про кубок: що є в базі ліцею")
cards3(s, [("people", ["48 учнів: id, surname, name, class, club"]), ("events", ["Журнал чергових: day, time, place, note"]), ("testimony", ["Свідчення: person_id, words"])], y=230, h=200, body_size=33)
cards3(s, [("gates", ["Турнікет: person_id, day, time_in, time_out"]), ("lockers", ["Шафки: number, person_id"]), ("verdict", ["Перевірка здогаду: person_id, answer"])], y=460, h=200, body_size=33, kinds=("blue", "orange", "light"))
s.card(128, 690, 1664, 250, "Відомо", ["<b>15 травня 2026</b>, <b>хол</b>. Зранку кубок стояв на стенді, а після уроків його не стало.", "У всіх таблицях <b>person_id</b> веде на <b>people.id</b>."], kind="orange", title_size=38, body_size=37)

E2 = "SELECT people.surname, testimony.words\nFROM testimony\nJOIN people ON testimony.person_id = people.id;"
E3 = "SELECT * FROM people\nWHERE class = '9-Б' AND club = 'Робототехніка';"
E4 = "SELECT people.id, people.surname, gates.time_out\nFROM gates\nJOIN people ON gates.person_id = people.id\nWHERE people.class = '9-Б'\n  AND people.club = 'Робототехніка'\n  AND gates.day = '2026-05-15'\n  AND gates.time_out > '15:50';"
E5 = "SELECT people.surname, lockers.number\nFROM lockers\nJOIN people ON lockers.person_id = people.id\nWHERE people.id IN (10, 16, 46);"
ids = [r[0] for r in Q(D, E4)[1:]]
assert sorted(ids) == [10, 16, 46] and N(D, E3) == 4 and N(D, E1) == 3
last = [r for r in Q(D, E5)[1:] if 200 <= r[1] < 300]
assert len(last) == 1 and last[0][0] == "Стельмах"
V = "SELECT answer FROM verdict\nWHERE person_id = 16;"
assert Q(D, V)[1][0].startswith("Так")
assert N(D, "SELECT * FROM verdict WHERE answer LIKE 'Так%'") == 1
d.umova("Частина 2. Слідство: перші докази", ["Що сталося в <b>холі</b> <b>2026-05-15</b>? Таблиця events. О котрій зник кубок і хто чергував?", "Прочитайте <b>свідчення</b> разом із прізвищами: testimony + people. Хто бачив щось важливе?", "Знайдіть усіх, хто підходить під опис: <b>клас</b> і <b>гурток</b>. Скільки підозрюваних?"],
        lambda s, x, y, w: (s.card(x, y, w, 330, "Поля", ["<b>events</b>: day, time, place, note", "<b>testimony</b>: person_id, words", "<b>people</b>: id, surname, name, class, club"], kind="light", title_size=36, body_size=34), s.card(x, y + 350, w, 270, "Протокол", ["Час зникнення: ______", "Прикмети: ______", "Підозрюваних: ______"], kind="orange", title_size=36, body_size=34)), minutes=10, file=F2, lw=840, size=37,
        notes="Не підказуйте прізвищ. Якщо застрягли: «Що сказала чергова?»\nРозв’язки показуйте, коли більшість дійшла до підозрюваних.")
d.rozv("Перші докази — розв’язок", ["Зник між <b>15:20</b> і <b>15:50</b>, чергувала Марчук Анна.", "Вона бачила когось із <b>9-Б</b>, гурток «<b>Робототехніка</b>».", "Підозрюваних — <b>4</b>.", "Хтось чув гуркіт у крилі шафок «<b>200</b>»."], lambda s, x, y, w: (s.sql(x, y, w, 120, E1, size=30), s.sql(x, y + 132, w, 160, E2, size=30), s.card(x, y + 304, w, 90, None, "<b>Марчук:</b> «…хтось із 9-Б у кофті гуртка «Робототехніка». Побіг до шафок»", kind="light", body_size=29, pad=22), s.card(x, y + 404, w, 90, None, "<b>Павленко:</b> «Моя шафка в крилі «200». Там хтось гримів чимось металевим!»", kind="light", body_size=29, pad=22), s.sql(x, y + 510, w, 120, E3, size=30), s.res(x, y + 645, w, Q(D, "SELECT surname, name, club FROM people WHERE class='9-Б' AND club='Робототехніка'"), size=24, count=False, row_h=28)), lw=500, size=31, notes="Зверніть увагу: не всі свідчення корисні — справжнє слідство теж таке.")
d.umova("Частина 2. Хто це зробив?", ["Хто з підозрюваних вийшов <b>після 15:50</b> того дня? gates + people. Час — текст: " + c("'15:50'") + ".", "Чия <b>шафка</b> в крилі «200»: номер від 200 до 299? lockers.", "Перевірте здогад: verdict за номером <b>person_id</b>. Одна спроба на команду!"],
        lambda s, x, y, w: (s.card(x, y, w, 420, "Відомо", ["9-Б, гурток «Робототехніка» — 4 підозрювані.", "Кубок зник о 15:50, 2026-05-15.", "Гуркіт — у шафках крила «200»."], kind="orange", title_size=36, body_size=34), s.card(x, y + 440, w, 200, "Поля", ["<b>gates</b>: person_id, day, time_in, time_out", "<b>lockers</b>: number, person_id"], kind="light", title_size=36, body_size=34)), minutes=10, file=F2, lw=840, size=37,
        star="Одним запитом: people + gates + lockers — і одне прізвище у відповіді.", notes="Час у вигляді тексту '16:25' порівнюється правильно, бо завжди дві цифри.\nХтось здогадається: SELECT * FROM verdict WHERE answer LIKE 'Так%'. Похваліть за кмітливість, але попросіть довести доказами.")
d.rozv("Розв’язка", ["Після 15:50 вийшли <b>троє</b>.", "Шафка 2__ — лише в однієї.", "Це <b>Стельмах Ліна</b>, шафка <b>214</b>.", "Вона не вкрала: полірувала кубок до свята!"], lambda s, x, y, w: (s.sql(x, y, w, 330, E4, size=29), s.sql(x, y + 342, 700, 210, E5, size=27), s.res(x + 716, y + 342, w - 716, Q(D, E5), size=28, count=False), s.sql(x, y + 566, 700, 120, V, size=29), s.card(x + 716, y + 566, w - 716, 200, None, "«" + Q(D, V)[1][0] + "»", kind="orange", body_size=25, pad=20)), lw=440, size=31, notes="Обговоріть: чи можна було звинуватити після першого доказу? Ні — підозрюваних було четверо.")

E6 = "SELECT people.surname\nFROM people\nJOIN gates   ON gates.person_id = people.id\nJOIN lockers ON lockers.person_id = people.id\nWHERE people.class = '9-Б' AND people.club = 'Робототехніка'\n  AND gates.day = '2026-05-15' AND gates.time_out > '15:50'\n  AND lockers.number BETWEEN 200 AND 299;"
assert Q(D, E6)[1:] == [("Стельмах",)]
E7 = "SELECT club, COUNT(*) FROM people\nWHERE club IS NOT NULL\nGROUP BY club ORDER BY COUNT(*) DESC;"
d.levels([("Зміни", "архів ліцею", ["Події <b>14 травня</b>.", "Учні 11-А за абеткою.", "Скільки учнів у кожному класі?"]), ("Допиши", "гуртки", ["Скільки учнів у кожному гуртку?", "Без тих, у кого гуртка немає.", "Від найбільшого."]), ("Вигадай", "один запит", ["Усі докази — <b>одним</b> запитом: три таблиці, одне прізвище.", "Або: придумай власну справу на цій базі й дай сусідові."])], notes="Рівень 3: три таблиці, два JOIN.", bottom="Файл: «" + F2 + "».")
d.rozv("Рівні — розв’язки", ["Рівень 1: WHERE day = …; ORDER BY surname; GROUP BY class.", "Рівень 2: IS NOT NULL.", "Рівень 3: два JOIN поспіль."], lambda s, x, y, w: (s.sql(x, y, 660, 200, E7, size=28, label="РІВЕНЬ 2"), s.res(x + 676, y, w - 676, Q(D, E7), size=26, count=False), s.sql(x, y + 330, w, 400, E6, size=29, label="РІВЕНЬ 3")), lw=440, notes="Рівень 3 — той самий доказ, лише за один крок.")

d.paper("Без світла: слідство на папері", ["Хтось із гуртка <b>«Шахи»</b> після <b>15:00</b> переставив фігури. Шафка — в крилі <b>«300»</b>. Хто це?", "Запишіть запит до першої таблиці: шахісти.", "Запишіть запит із JOIN: прізвище й час виходу після 15:00.", "Як порахувати, скільки людей у кожному гуртку?"], w=820, size=35, minutes=10, notes="Відповідь: Клим.")
s = d.slides[-1]
PP = [("id", "surname", "club"), (1, "Гай", "Шахи"), (2, "Клим", "Шахи"), (3, "Рута", "Хор"), (4, "Сич", "Шахи")]
PG_ = [("person_id", "time_out"), (1, "14:20"), (2, "15:35"), (3, "16:00"), (4, "15:10")]
PL_ = [("number", "person_id"), (301, 1), (312, 2), (207, 3), (118, 4)]
s.res(990, 212, 802, PP, size=32, count=False, label="people"), s.res(990, 560, 390, PG_, size=30, count=False, label="gates"), s.res(1410, 560, 382, PL_, size=30, count=False, label="lockers")
s = d.paper("Без світла — відповіді", None, where="У зошиті · відповіді", notes="Бали: відповідь із поясненням — 4, запити — 3 + 3 + 2.")
s.card(128, 220, 1664, 170, None, "Шахісти: Гай, Клим, Сич. Після 15:00 вийшли Клим і Сич. Шафка 3__ — у <b>Клима</b> (312). Це він!", kind="orange", body_size=39)
s.sql(128, 420, 1664, 110, "SELECT * FROM people WHERE club = 'Шахи';", size=38), s.sql(128, 550, 1664, 210, "SELECT people.surname, gates.time_out FROM gates\nJOIN people ON gates.person_id = people.id\nWHERE gates.time_out > '15:00';", size=38), s.sql(128, 780, 1664, 160, "SELECT club, COUNT(*) FROM people\nGROUP BY club;", size=38)

d.rubric([("Бібліотека", "чотири запити, по 1 балу", 4), ("Перші докази", "події, свідчення, 4 підозрювані", 3), ("Хто це зробив", "JOIN за часом і шафкою", 2), ("Рівень 1 або 2", "архів чи гуртки", 1), ("Рівень 3", "усе одним запитом", 2)], notes="Без світла: відповідь — 4, запити — 8.")
d.done()
