"""9 клас, урок ІІ-23. Вибірка: WHERE, AND/OR, LIKE, BETWEEN, IN, IS NULL, ORDER BY, LIMIT. База «Космопорт» — 400 гравців."""
from klas9_deck import *
from bazy_sql import Q, N, attach, path
from dbshot import dbshot, dk

K, B = "космопорт", "книжки"
d = NDeck("ІІ-23", "Вибірка даних. WHERE і ORDER BY")
F = attach(d, K)
TOP = "SELECT nick, city, level\nFROM players\nORDER BY level DESC\nLIMIT 5;"
d.cover("WHERE", "400 гравців. Знайди потрібних за секунду", lambda s: s.pic(1060, 170, 732, dk(dbshot(path(K), sql=TOP), parts=[(0, 66, 530, 265), (0, 362, 530, 535)]), h=580), size=225,
        notes="Гачок: відкрийте в DB Browser таблицю players — 400 рядків. «Хто з Полтави має рівень понад 60? Знайдіть очима». Дайте 20 секунд. Тепер — запитом за секунду.")
HQ = "SELECT nick, level FROM players\nWHERE city = 'Полтава' AND level > 60;"
s = d.slide("Очима чи запитом", "Дайте 15 секунд знайти очима серед видимих рядків, а потім відкрийте запит.\nНаголосіть: база робить це саме для мільйона рядків.")
s.h2("Знайди: Полтава, рівень понад 60")
s.res(128, 230, 800, Q(K, "SELECT id, nick, city, level, coins FROM players"), size=28, maxr=12, label="ТАБЛИЦЯ players")
with s.frame():
    s.sql(976, 270, 816, 190, HQ, size=36)
    s.res(976, 490, 816, Q(K, HQ), size=32, label="ВІДПОВІДЬ БАЗИ")
s.note(930, "Гру «Космопорт» і всіх гравців вигадано — а запити справжні.", size=34)

W1 = [("level = 80", "дорівнює — <b>один</b> знак"), ("city &lt;&gt; 'Київ'", "не дорівнює"), ("coins &gt; 5000", "більше"), ("level BETWEEN 10 AND 20", "від 10 до 20, <b>разом із межами</b>"), ("city IN ('Луцьк', 'Суми')", "одне зі списку"), ("nick LIKE '%Вареник%'", "містить слово; % — будь-що"), ("crew_id IS NULL", "порожнє (екіпажу немає)")]
s = d.slide("Умови", "Останній стовпець — справжні числа з бази. Питаємо: «Чому = один, а в Python два?» → у SQL немає присвоювання в умові, плутати нема з чим.\n"
            "«= NULL» не працює ніколи: NULL — це «невідомо», а невідоме не дорівнює невідомому.")
s.h2("WHERE: умова відсіює рядки")
cnt = [N(K, "SELECT * FROM players WHERE " + w.replace("&lt;", "<").replace("&gt;", ">")) for w, _ in W1]
s.table(128, 224, [640, 700, 320], [["Умова", "Що означає", "Знайдено"]] + [[f'<span style="font-family:Roboto Mono;font-weight:600">{w}</span>', t, f"<b>{n}</b> із 400"] for (w, t), n in zip(W1, cnt)], row_h=86, size=33, aligns=["left", "left", "center"])
s.note(935, "Текст — в одинарних лапках, числа — без лапок.", size=36)

A1, A2 = "WHERE (city = 'Луцьк' OR city = 'Суми')\n  AND level > 40", "WHERE city = 'Луцьк' OR city = 'Суми'\n  AND level > 40"
n1, n2 = [N(K, "SELECT * FROM players " + a) for a in (A1, A2)]
assert n1 < n2
s = d.slide("І та АБО", "Без дужок база спершу виконує AND — як множення перед додаванням. Тож лучани потрапили всі, навіть із рівнем 2.\nПитаємо: «Кого зайвого взяв другий запит?»")
s.h2("AND, OR — і дужки, які все змінюють")
s.text(128, 222, 1664, 60, "Потрібні: гравці з <b>Луцька або Сум</b>, рівень <b>понад 40</b>.", size=37)
for x, t, q, n, kd in ((128, "✅ З дужками", A1, n1, "blue"), (976, "❌ Без дужок", A2, n2, "orange")):
    s.card(x, 300, 816, 90, None, f"<b>{t}</b> — {rows_word(n)}", kind=kd, body_size=38)
    s.sql(x, 410, 816, 170, q, size=34)
s.res(128, 600, 816, Q(K, "SELECT nick, city, level FROM players " + A1 + " ORDER BY level"), size=29, maxr=5, count=False), s.res(976, 600, 816, Q(K, "SELECT nick, city, level FROM players " + A2 + " ORDER BY level"), size=29, maxr=5, count=False)
s.note(930, "Є і AND, і OR? <b>Став дужки.</b> NOT — заперечення: NOT city = 'Київ'.", size=36)

s = d.slide("Порядок і кількість", "Порядок частин жорсткий. Мнемоніка: «Сьогодні Федір Важить Огірки Ліктем» — нехай клас придумає свою.\nDESC — спадання, ASC — зростання (можна не писати).")
s.h2("ORDER BY і LIMIT: рейтинг за один запит")
s.sql(128, 230, 800, 330, "SELECT nick, coins\nFROM players\nWHERE city = 'Одеса'\nORDER BY coins DESC\nLIMIT 3;", size=40)
s.res(976, 230, 816, Q(K, "SELECT nick, coins FROM players WHERE city = 'Одеса' ORDER BY coins DESC LIMIT 3"), size=36, label="ТРОЄ НАЙБАГАТШИХ ОДЕСИТІВ")
for k, (a, b_) in enumerate([("SELECT", "що показати"), ("FROM", "звідки"), ("WHERE", "які рядки"), ("ORDER BY", "за чим упорядкувати"), ("LIMIT", "скільки взяти")]):
    s.card(128 + k * 336, 640, 320, 190, a, b_, kind="blue" if k % 2 == 0 else "light", title_size=40, body_size=32)
s.note(870, "Частини переставляти <b>не можна</b>. Непотрібні просто пропускаємо.", size=37)

d.zoshyt(["<b>SELECT</b> поля <b>FROM</b> таблиця <b>WHERE</b> умова <b>ORDER BY</b> поле <b>DESC LIMIT</b> n<b>;</b>", "= &nbsp; &lt;&gt; &nbsp; &gt; &nbsp; &lt; &nbsp; &gt;= &nbsp; &lt;= &nbsp;&nbsp; Текст — в одинарних лапках.", "<b>AND</b> — обидві умови, <b>OR</b> — хоч одна. Разом — лише з <b>дужками</b>.", "<b>BETWEEN</b> 10 <b>AND</b> 20 — разом із межами. <b>IN</b> (…) — зі списку.",
          "<b>LIKE</b> 'К%' — починається на К; '%кіт%' — містить; <b>_</b> — рівно один символ.", "<b>IS NULL</b> — порожнє. «= NULL» не працює!", "<b>DESC</b> — від більшого, <b>ASC</b> — від меншого."], notes="Питаємо: «Як знайти ніки, що закінчуються на 9?» → LIKE '%9'.", size=34)

T1 = [("Гравці з Ужгорода.", "SELECT * FROM players\nWHERE city = 'Ужгород';"), ("Рівень від 50 до 60.", "SELECT * FROM players\nWHERE level BETWEEN 50 AND 60;"), ("Київ, рівень понад 50.", "SELECT * FROM players\nWHERE city = 'Київ' AND level > 50;"),
      ("Нік містить «Кіт».", "SELECT * FROM players\nWHERE nick LIKE '%Кіт%';"), ("Без екіпажу, а рівень 40 і вище.", "SELECT * FROM players\nWHERE crew_id IS NULL AND level >= 40;")]
C1 = [N(K, q) for _, q in T1]
PEEK = "SELECT id, nick, city, level, crew_id FROM players WHERE id IN (1,2,3,4,5,7,9)"
d.umova("Перепис гравців", ["Відкрийте файл, вкладка <b>Виконати SQL</b>. Для кожного пункту — запит і <b>кількість рядків</b>."] + [f"{t}" for t, _ in T1], lambda s, x, y, w: (s.res(x, y, w, Q(K, PEEK), size=30, count=False, label="ШМАТОК players (УСЬОГО 400 ЗАПИСІВ)"),
        s.card(x, y + 490, w, 200, "Перевірка", "Сума п’яти відповідей: <b>%d</b>. Збіглося — усе правильно!" % sum(C1), kind="blue", title_size=34, body_size=34)), minutes=10, file=F, lw=700, size=36,
        notes="Самоперевірка сумою: якщо не збіглося, хай шукають помилку в парах.\nВідповіді: " + ", ".join(map(str, C1)) + ".\nТипова хиба: літери ніка в іншому регістрі — SQLite для кирилиці регістр розрізняє.")
d.rozv("Перепис — розв’язок", ["Скрізь та сама будова: SELECT, FROM, WHERE.", "Межі BETWEEN входять.", "Порожнє — лише IS NULL.", "Разом: <b>%d</b>." % sum(C1)], lambda s, x, y, w: s.qsql(x, y, w, [(q, f"<b>{rows_word(n)}</b>") for (_, q), n in zip(T1, C1)], aw=230, size=31), lw=440, notes="Покажіть лише ті, де класові було важко.")
T2 = [("П’ятеро з найвищим рівнем: нік, рівень.", "SELECT nick, level FROM players\nORDER BY level DESC LIMIT 5;"), ("Найбідніший гравець із рівнем понад 40.", "SELECT nick, coins FROM players\nWHERE level > 40 ORDER BY coins LIMIT 1;"), ("Троє львів’ян, які награли найбільше годин.", "SELECT nick, hours FROM players\nWHERE city = 'Львів' ORDER BY hours DESC LIMIT 3;"), ("Перший, хто приєднався до гри.", "SELECT nick, joined FROM players\nORDER BY joined LIMIT 1;")]
R2 = [Q(K, q)[1] for _, q in T2]
srt = Q(K, "SELECT joined, COUNT(*) FROM players GROUP BY joined ORDER BY joined LIMIT 1")[1]
assert srt[1] == 1, srt
d.umova("Рейтинги", ["Складіть запит до кожного питання. Запишіть <b>перший рядок</b> відповіді."] + [t for t, _ in T2], lambda s, x, y, w: (s.sql(x, y, w, 330, "SELECT ___\nFROM players\nWHERE ___\nORDER BY ___ DESC\nLIMIT ___;", size=38, label="КАРКАС"), s.text(x, y + 350, w, 120, "Поля: id, nick, city, level, coins, hours, crew_id, joined", size=32)), minutes=9, file=F, lw=800, size=37,
        star="Друге місце за монетами — одним рядком. Підказка: LIMIT 1 OFFSET 1.", notes="Дати впорядковуються правильно, бо записані РРРР-ММ-ДД.\n⭐ OFFSET 1 — пропустити перший.")
d.rozv("Рейтинги — розв’язок", ["DESC — від більшого.", "Без DESC — від меншого.", "WHERE завжди перед ORDER BY.", "⭐ " + Q(K, "SELECT nick FROM players ORDER BY coins DESC LIMIT 1 OFFSET 1")[1][0]], lambda s, x, y, w: s.qsql(x, y, w, [(q, f"<b>{r[0]}</b><br>{r[1]}") for (_, q), r in zip(T2, R2)], aw=330, size=31, bottom=960), lw=420, notes="Питаємо: «Що вийде, якщо забути DESC у першому?» → п’ятеро новачків.")

L2 = "SELECT nick, city, level FROM players\nWHERE (city = 'Харків' OR city = 'Дніпро')\n  AND level BETWEEN 30 AND 35\nORDER BY level DESC, nick;"
L3 = "SELECT nick, coins / hours AS швидкість\nFROM players\nWHERE hours >= 50\nORDER BY coins / hours DESC\nLIMIT 3;"
d.levels([("Зміни", "твої умови", ["Візьми запит про Київ і рівень.", "Зміни місто на своє (або найближче), рівень — на свій вік.", "Скільки знайшлося?"]), ("Допиши", "турнір сходу", ["Харків <b>або</b> Дніпро, рівень від 30 до 35.", "Спершу вищі рівні, однакові — за ніком.", "Дужки!"]),
          ("Вигадай", "хто заробляє швидше", ["Обчисли <b>монети за годину</b>: coins / hours.", "Лише ті, хто грав від 50 годин. Трійка найкращих.", "Придумай власний рейтинг."])], notes=f"Рівень 2: {rows_word(N(K, L2))}. Рівень 3: {', '.join(str(r[0]) for r in Q(K, L3)[1:])}.", bottom="Файл: «" + F + "».")
d.rozv("Рівні — розв’язки", ["Рівень 1: відповідь у кожного своя.", "Рівень 2: два поля в ORDER BY — через кому.", "Рівень 3: у ORDER BY можна писати вираз."], lambda s, x, y, w: (s.sql(x, y, w, 250, L2, size=34, label="РІВЕНЬ 2 · " + rows_word(N(K, L2)).upper()), s.sql(x, y + 270, 660, 290, L3, size=30, label="РІВЕНЬ 3"), s.res(x + 680, y + 270, w - 680, Q(K, L3), size=30, count=False)), lw=440, notes="Для точного ділення: coins * 1.0 / hours.")

PB = [("SELECT title FROM books WHERE year > 2000;", None), ("SELECT title FROM books WHERE pages < 200;", None), ("SELECT title FROM books WHERE title LIKE 'М%';", None), ("SELECT title FROM books\nWHERE genre IN ('Казка', 'Драма');", None), ("SELECT title FROM books\nORDER BY pages DESC LIMIT 2;", None), ("SELECT title FROM books WHERE year = NULL;", None)]
for ans in (0, 1):
    s = d.paper("Без світла: будь базою даних" + (" — відповіді" if ans else ""), None, minutes=9, where="У зошиті · відповіді" if ans else None, notes="По 2 бали за запит." if ans else "Діти виконують запити «вручну». № 6 — пастка.")
    if not ans:
        s.text(128, 204, 1664, 50, "Випишіть назви книжок, які поверне кожен запит. Один запит — пастка!", size=33)
        s.res(128, 262, 850, Q(B, "SELECT title, year, genre, pages FROM books"), size=27, count=False, row_h=54)
        for k, (q, _) in enumerate(PB):
            s.sql(1000, 262 + k * 121, 792, 110, f"{q}", size=27)
    else:
        for k, (q, _) in enumerate(PB):
            r = [x[0] for x in Q(B, q)[1:]]
            s.sql(128, 220 + k * 130, 830, 114, q, size=29)
            s.card(980, 220 + k * 130, 812, 114, None, ("<b>Нічого!</b> Треба IS NULL." if not r else ", ".join(r)), kind="orange", body_size=30, pad=24)

d.rubric([("Перепис", "п’ять запитів із WHERE, сума збіглася", 4), ("Рейтинги", "ORDER BY і LIMIT, порядок частин", 3), ("Рівень 1", "свої умови", 1), ("Рівень 2", "дужки й два сортування", 2), ("Рівень 3", "обчислюваний рейтинг", 2)], notes="Без світла: по 2 бали за запит, разом 12.")
d.done()
