"""Теми практикуму «Мої документи» (6 клас, урок І-10а) і мініатюра готового документа для слайдів.

Кожна тема — той самий каркас із п’яти «цеглинок» (заголовок, фото з підписом, маркований список,
нумерований список, таблиця), але дані учень вписує свої. Дані зразків звідси ж бере
`moi_dokumenty_docx.py`, який складає справжні .docx у «Додатки».
"""
from deck import INK, INK2
from dokument import ART

THEMES = [
    dict(key="recipe", letter="1", name="Мій рецепт", icon="home",
         who="страва, яку готують у вас удома",
         fname="Рецепт — Прізвище", title="Сирники від бабусі", art="plate", search="syrniki",
         caption="Сирники на сніданок. Фото: pexels.com",
         ul=("Що потрібно", ["сир — 500 г", "2 яйця", "3 ложки борошна", "2 ложки цукру", "олія для смаження"]),
         ol=("Як готувати", ["Розім’яти сир виделкою", "Додати яйця й цукор", "Всипати борошно й перемішати",
                             "Зліпити кружечки", "Підсмажити з двох боків"]),
         table=("Скільки коштує", [["Продукт", "Скільки", "Ціна, грн"], ["сир", "500 г", "90"], ["яйця", "2 шт.", "12"],
                                   ["борошно", "3 ложки", "5"], ["цукор", "2 ложки", "3"]]),
         own="Страва вашої родини. Ціни — з чека або сайту магазину, можна приблизно."),
    dict(key="week", letter="2", name="Мій тиждень", icon="clock",
         who="ваші гуртки, секції й справи",
         fname="Тиждень — Прізвище", title="Мій тиждень", art="ball", search="football training",
         caption="Тренування з футболу. Фото: pexels.com",
         ul=("Що беру на тренування", ["спортивна форма", "кросівки", "пляшка води", "рушник", "яблуко"]),
         ol=("Мій ранок", ["Прокидаюся о 7:00", "Зарядка й умивання", "Сніданок", "Збираю рюкзак", "Виходжу о 7:45"]),
         table=("Гуртки й справи", [["День", "Що", "Час", "Де"], ["Понеділок", "футбол", "16:00", "спортзал"],
                                    ["Вівторок", "англійська", "15:00", "каб. 8"], ["Середа", "футбол", "16:00", "спортзал"],
                                    ["Четвер", "басейн", "17:00", "басейн"], ["П’ятниця", "малювання", "15:00", "каб. 5"]]),
         order=("ul", "table", "ol"),
         own="Ваші справжні гуртки й ранок. Немає гуртка в якийсь день — пишіть, що робите вдома."),
    dict(key="pet", letter="3", name="Мій улюбленець", icon="star",
         who="ваша тварина або тварина мрії",
         fname="Улюбленець — Прізвище", title="Мій хом’як Пиріжок", art="hamster", search="hamster",
         caption="Сирійський хом’як. Фото: pexels.com",
         ul=("Що йому потрібно", ["клітка з колесом", "будиночок", "тирса", "поїлка", "зерновий корм"]),
         ol=("Як я доглядаю щодня", ["Міняю воду", "Насипаю корм", "Даю шматочок моркви", "Прибираю куточок",
                                     "Граюся 10 хвилин"]),
         table=("Анкета", [["Питання", "Відповідь"], ["Кличка", "Пиріжок"], ["Вік", "1 рік"], ["Вага", "120 г"],
                           ["Улюблена їжа", "морква"], ["Улюблене заняття", "бігати в колесі"]]),
         own="Немає тварини — опишіть тварину мрії: як би звали, що їсть, як доглядали б."),
    dict(key="survey", letter="4", name="Опитування в класі", icon="users",
         who="відповіді чотирьох однокласників",
         fname="Опитування — Прізвище", title="Що любить наш клас", art="school", search="school",
         caption="Наша школа. Фото: pexels.com",
         ul=("Що я з’ясував", ["Найбільше читала Дана — 6 книжок", "Двоє люблять вареники",
                               "Улюблені предмети в усіх різні"]),
         ol=("Як я опитував", ["Склав три запитання", "Опитав чотирьох однокласників", "Записав відповіді в зошит",
                               "Переніс у таблицю", "Написав висновки"]),
         table=("Відповіді однокласників", [["Ім’я", "Улюблений предмет", "Улюблена страва", "Книжок за літо"],
                                            ["Оля", "малювання", "піца", "3"], ["Марко", "фізкультура", "вареники", "1"],
                                            ["Дана", "інформатика", "вареники", "6"], ["Ігор", "математика", "млинці", "2"]]),
         order=("table", "ol", "ul"),
         own="Опитайте чотирьох сусідів по класу просто зараз. Пишемо лише імена, без прізвищ."),
    dict(key="trip", letter="5", name="Подорож мрії", icon="globe",
         who="місто чи місце, куди хочете поїхати",
         fname="Подорож — Прізвище", title="Подорож до Кам’янця-Подільського", art="castle",
         search="Kamianets-Podilskyi", caption="Кам’янець-Подільська фортеця. Фото: pexels.com",
         ul=("Що хочу побачити", ["стару фортецю", "Старе місто", "Смотрицький каньйон", "Ратушу", "Турецький міст"]),
         ol=("План дня", ["Приїзд потягом о 9:00", "Екскурсія фортецею", "Обід", "Прогулянка каньйоном",
                          "Потяг додому о 18:00"]),
         table=("Витрати", [["Що", "Скільки", "Ціна, грн"], ["квиток на потяг", "2", "600"], ["вхід у фортецю", "1", "150"],
                            ["обід", "1", "250"], ["сувенір", "1", "100"]]),
         own="Будь-яке місце: Карпати, море, Львів, інша країна. Ціни — приблизні, з інтернету."),
    dict(key="game", letter="6", name="Моя улюблена гра", icon="star",
         who="настільна, рухлива чи комп’ютерна гра",
         fname="Гра — Прізвище", title="Наша гра-ходилка", art="game", search="board game",
         caption="Настільна гра з кубиками. Фото: pexels.com",
         ul=("Що потрібно", ["ігрове поле", "кубик", "фішка для кожного", "від 2 до 4 гравців", "гарний настрій"]),
         ol=("Як грати", ["Ставимо фішки на «Старт»", "По черзі кидаємо кубик", "Ходимо на стільки клітинок, скільки випало",
                          "На червоній клітинці — пропускаєш хід", "Хто перший на «Фініші» — переміг"]),
         table=("Наш турнір", [["Гравець", "Зіграно ігор", "Перемог"], ["Оля", "5", "2"], ["Марко", "5", "1"],
                               ["Дана", "5", "2"], ["Ігор", "5", "0"]]),
         own="Будь-яка гра: настільна, рухлива, у дворі, комп’ютерна. Таблиця — ваші результати з друзями чи родиною."),
    dict(key="diy", letter="7", name="Зроби сам", icon="home",
         who="саморобка: годівничка, іграшка, оригамі",
         fname="Саморобка — Прізвище", title="Годівничка з пакета", art="feeder", search="bird feeder",
         caption="Синиця біля годівнички. Фото: pexels.com",
         ul=("Що потрібно", ["пакет з-під соку", "ножиці", "мотузка", "паличка для жердинки", "несолоне насіння соняшника"]),
         ol=("Як зробити", ["Вимити й висушити пакет", "Разом з дорослим вирізати віконце", "Проткнути паличку під віконцем",
                            "Прив’язати мотузку зверху", "Насипати насіння й повісити"]),
         table=("Хто прилітав", [["День", "Птах", "Скільки"], ["Понеділок", "синиця", "3"], ["Вівторок", "горобець", "5"],
                                 ["Середа", "синиця", "4"], ["Четвер", "снігур", "2"], ["П’ятниця", "синиця", "6"]]),
         own="Будь-яка саморобка: годівничка, ялинкова іграшка, оригамі. Таблиця — спостереження або «що й скільки "
             "знадобилося»."),
    dict(key="invite", letter="⭐", name="Запрошення на свято", icon="star", star=True,
         who="ваше свято: день народження, чаювання, турнір",
         fname="Запрошення — Прізвище", title="Запрошення на день народження", art="balloons", search="balloons",
         sub="Субота, 15:00 · кафе «Ромашка» · запрошує Марта",
         caption="Фото: openclipart.org",
         ul=("Що взяти з собою", ["гарний настрій", "змінне взуття", "костюм для квесту", "улюблену гру"]),
         ol=("Програма свята", ["15:00 — зустріч гостей", "15:30 — ігри й конкурси", "16:30 — торт",
                                "17:00 — квест", "18:00 — прощання"]),
         table=("Хто що приносить", [["Ім’я", "Що приносить"], ["Оля", "сік"], ["Марко", "серветки"], ["Дана", "кульки"],
                                     ["Ігор", "настільну гру"]]),
         landscape=True, order=("ol", "ul", "table"),
         own="Своє свято, справжнє чи вигадане. Домашню адресу й телефон не пишемо — лише «у кафе» чи «у школі»."),
]

BY = {t["key"]: t for t in THEMES}


def _art(art, w, h):
    return (f'<div style="width:{w}px;height:{h}px;border:2px solid #3E3F42;border-radius:4px;overflow:hidden;'
            f'box-sizing:border-box;flex:none"><svg width="100%" height="100%" viewBox="0 0 160 120" '
            f'preserveAspectRatio="xMidYMid slice">{ART[art]}</svg></div>')


def _ul(t, fs):
    title, items = t["ul"]
    return (f'<div><p style="font-size:{fs}px;font-weight:700">{title}</p>'
            + "".join(f'<p style="font-size:{fs}px;line-height:1.3">•&nbsp; {x}</p>' for x in items) + '</div>')


def _ol(t, fs):
    title, items = t["ol"]
    return (f'<div><p style="font-size:{fs}px;font-weight:700">{title}</p>'
            + "".join(f'<p style="font-size:{fs}px;line-height:1.3">{i}.&nbsp; {x}</p>' for i, x in enumerate(items, 1))
            + '</div>')


def _table(t, fs, k):
    title, rows = t["table"]
    n = len(rows[0])
    cells = "".join(
        f'<div style="padding:{int(2 * k)}px {int(8 * k)}px;font-size:{fs}px;line-height:1.3;'
        f'{"font-weight:700;background:#DCE4EE;" if r == 0 else ""}'
        f'border-right:{"0" if ci == n - 1 else "1.5px solid #3E3F42"};'
        f'border-bottom:{"0" if r == len(rows) - 1 else "1.5px solid #3E3F42"}">{v}</div>'
        for r, row in enumerate(rows) for ci, v in enumerate(row))
    return (f'<div><p style="font-size:{fs}px;font-weight:700;margin-bottom:4px">{title}</p>'
            f'<div style="display:grid;grid-template-columns:repeat({n},auto);width:fit-content;'
            f'border:1.5px solid #3E3F42;border-radius:6px;overflow:hidden">{cells}</div></div>')


def doc_html(t, k=1.0, fname=True):
    """Вміст мініатюри документа (без рамки)."""
    fs = int(19 * k)
    photo = (f'<div style="display:flex;flex-direction:column;gap:3px">{_art(t["art"], int(160 * k), int(120 * k))}'
             f'<p style="font-size:{max(12, int(14 * k))}px;font-style:italic;color:{INK2};max-width:{int(170 * k)}px;'
             f'line-height:1.25">{t["caption"]}</p></div>')
    blocks = {"ul": _ul(t, fs), "ol": _ol(t, fs), "table": _table(t, fs, k)}
    order = t.get("order", ("ul", "ol", "table"))
    head = (f'<p style="font-size:{int(30 * k)}px;font-weight:700;text-align:center;line-height:1.15">{t["title"]}</p>')
    if t.get("sub"):
        head += f'<p style="font-size:{fs}px;text-align:center">{t["sub"]}</p>'
    if t.get("landscape"):
        # альбомна: ліворуч фото й списки, праворуч таблиця
        left = (f'<div style="display:flex;flex-direction:row;gap:{int(14 * k)}px;align-items:flex-start">{photo}'
                f'{blocks["ol"]}</div>' + blocks["ul"])
        return head + (f'<div style="display:flex;flex-direction:row;gap:{int(22 * k)}px;align-items:flex-start">'
                       f'<div style="display:flex;flex-direction:column;gap:{int(8 * k)}px">{left}</div>'
                       f'{blocks["table"]}</div>')
    first = next(b for b in order if b in ("ul", "ol"))  # фото — поруч із першим списком
    blocks[first] = (f'<div style="display:flex;flex-direction:row;gap:{int(14 * k)}px;align-items:flex-start">'
                     f'{photo}{blocks[first]}</div>')
    return head + "".join(blocks[b] for b in order)


def doc_box(s, x, y, w, h, t, k=1.0, label=None, pad=22):
    """Аркуш документа зі смужкою назви файлу; праворуч угорі — бирка «ЗРАЗОК»."""
    name = t["fname"].replace("Прізвище", "Коваль") + ".docx"
    s.raw(f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#FBFCFD;'
          f'border:2px solid #3E3F42;border-radius:8px;box-sizing:border-box;overflow:hidden;'
          f'box-shadow:0 10px 30px rgba(30,40,60,0.18);color:{INK}">'
          f'<div style="background:#E6EAF0;border-bottom:2px solid #3E3F42;padding:6px 16px;font-size:{max(16, int(19 * k))}px;'
          f'font-weight:600;white-space:nowrap;overflow:hidden">{name}</div>'
          f'<div style="padding:{int(pad * k)}px {int((pad + 4) * k)}px;display:flex;flex-direction:column;'
          f'gap:{int(9 * k)}px">{doc_html(t, k)}</div></div>')
    if label:
        s.raw(f'<div style="position:absolute;left:{x + w - 190}px;top:{y - 18}px;width:170px;height:40px;'
              f'background:#B85F1E;color:#fff;border-radius:20px;font-size:22px;font-weight:800;letter-spacing:2px;'
              f'display:flex;align-items:center;justify-content:center">{label}</div>')
