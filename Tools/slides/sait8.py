"""8 клас, розділ «Сайти»: наскрізний сайт клубу настільних ігор «Кубик» (вигаданий) — код етапів і справжній вигляд у Chrome.

page(html, css) підставляє style.css і картинки прямо в сторінку, тож код на слайдах — рівно той, що в «Додатках».
"""
import os
from k78 import webshot, SHOT_CACHE, data_uri

DICE = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 360"><rect width="600" height="360" fill="#FFE1B8"/><circle cx="500" cy="70" r="44" fill="#FFC46B"/>
<rect x="0" y="280" width="600" height="80" fill="#C98A4B"/><g transform="translate(120 110) rotate(-8 90 90)"><rect width="180" height="180" rx="28" fill="#fff" stroke="#2B3A55" stroke-width="7"/>
<g fill="#E4572E"><circle cx="45" cy="45" r="17"/><circle cx="135" cy="45" r="17"/><circle cx="90" cy="90" r="17"/><circle cx="45" cy="135" r="17"/><circle cx="135" cy="135" r="17"/></g></g>
<g transform="translate(340 160) rotate(11 60 60)"><rect width="130" height="130" rx="22" fill="#2F6FB7" stroke="#2B3A55" stroke-width="7"/><g fill="#fff"><circle cx="35" cy="35" r="13"/><circle cx="65" cy="65" r="13"/><circle cx="95" cy="95" r="13"/></g></g></svg>'''


def dice():
    return webshot(f'<body style="margin:0">{DICE}</body>', 600, 360, 1)


def head(css=False, title="Клуб «Кубик»"):
    return f'''<!DOCTYPE html>
<html lang="uk">
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
''' + ('  <link rel="stylesheet" href="style.css">\n' if css else "") + "</head>\n"


B1 = '''<body>
  <h1>Клуб «Кубик»</h1>
  <p>Граємо в <strong>настільні ігри</strong> щоп’ятниці.</p>
  <h2>Улюблені ігри</h2>
  <ul>
    <li>Каркасон</li>
    <li>Доміно</li>
    <li>Шахи</li>
  </ul>
</body>
</html>
'''
S11 = head() + B1
B2 = '''<body>
  <h1>Клуб «Кубик»</h1>
  <img src="kubyk.png" alt="Два гральні кубики">
  <p>Граємо в <strong>настільні ігри</strong> щоп’ятниці.</p>
  <h2>Улюблені ігри</h2>
  <ul>
    <li>Каркасон</li>
    <li>Доміно</li>
    <li>Шахи</li>
  </ul>
  <a href="https://uk.wikipedia.org/wiki/Шахи">Правила шахів</a>
</body>
</html>
'''
S12 = head(True) + B2
CSS12 = '''body {
  font-family: Arial, sans-serif;
  background: #FFF6EA;
  color: #2B3A55;
  max-width: 700px;
  margin: 30px auto;
}
h1 {
  color: #E4572E;
  text-align: center;
}
img {
  width: 100%;
  border-radius: 20px;
}
a {
  color: #2F6FB7;
}
a:hover {
  color: #E4572E;
}
'''


def page(html, css=None, w=760, h=640, hover=None, js=None, scale=2):
    if css is not None:
        html = html.replace('<link rel="stylesheet" href="style.css">', f"<style>{css}</style>")
    else:
        html = html.replace('<link rel="stylesheet" href="style.css">', "")
    html = html.replace("kubyk.png", data_uri(dice()))
    return webshot(html, w, h, scale, js=js, hover=hover)


# ---- тристорінковий сайт (практична № 6)
NAV = '''  <nav>
    <a href="index.html">Головна</a>
    <a href="igry.html">Ігри</a>
    <a href="rozklad.html">Розклад</a>
  </nav>
'''
FOOT = '''  <footer>© 2027 Клуб «Кубик». Навчальний сайт</footer>
</body>
</html>
'''
INDEX = head(True) + "<body>\n" + NAV + '''  <h1>Клуб «Кубик»</h1>
  <img src="kubyk.png" alt="Два гральні кубики">
  <p>Граємо в настільні ігри щоп’ятниці. Навчимо за 5 хвилин!</p>
''' + FOOT
IGRY = head(True, "Ігри — «Кубик»") + "<body>\n" + NAV + '''  <h1>Ігри клубу</h1>
  <div class="cards">
    <div class="card">
      <h2>♟️ Шахи</h2>
      <p>2 гравці, 30 хвилин</p>
    </div>
    <div class="card">
      <h2>🎲 Доміно</h2>
      <p>2–4 гравці, 15 хвилин</p>
    </div>
    <div class="card">
      <h2>🏰 Каркасон</h2>
      <p>2–5 гравців, 45 хвилин</p>
    </div>
  </div>
''' + FOOT
ROZ = head(True, "Розклад — «Кубик»") + "<body>\n" + NAV + '''  <h1>Розклад</h1>
  <table>
    <tr><th>Дата</th><th>Гра</th><th>Кабінет</th></tr>
    <tr><td>5 березня</td><td>Шахи</td><td>12</td></tr>
    <tr><td>12 березня</td><td>Доміно</td><td>12</td></tr>
    <tr><td>19 березня</td><td>Каркасон</td><td>бібліотека</td></tr>
  </table>
''' + FOOT
CSS14 = '''body {
  font-family: Arial, sans-serif;
  background: #FFF6EA;
  color: #2B3A55;
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}
nav {
  background: #2B3A55;
  border-radius: 12px;
  padding: 14px;
}
nav a {
  color: white;
  margin-right: 24px;
  text-decoration: none;
}
nav a:hover { color: #FFC46B; }
h1 { color: #E4572E; }
img {
  width: 100%;
  border-radius: 20px;
}
.cards {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}
.card {
  background: white;
  flex: 1 1 200px;
  padding: 16px;
  border-radius: 16px;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.15);
}
table { width: 100%; border-collapse: collapse; background: white; }
th { background: #FFC46B; }
th, td { border: 1px solid #C9B79C; padding: 10px; }
footer { margin-top: 30px; font-size: 14px; }
'''

# ---- «хворий» сайт для уроку про дизайн і його вилікувана версія
BAD = '''<!DOCTYPE html>
<html lang="uk"><head><meta charset="UTF-8"><title>Untitled</title>
<style>
body{background:#FFEE00;font-family:"Comic Sans MS","Comic Neue",cursive;font-size:13px;margin:6px;width:1250px}
h1{color:#FF00C8;font-size:20px;font-style:italic} p{color:#B9B500} .r{color:red;font-size:34px;animation:b .6s steps(2) infinite}
@keyframes b{50%{opacity:.15}} .c{color:#00D9FF} a{color:#B9B500;text-decoration:none}
</style></head><body>
<h1>ласкаво просимо на наш сайт!!!!!</h1>
<p>Ми працюємо з 2011 року і дуже любимо піцу. Наша піцерія є найкращою піцерією з піцою. Ми готуємо піцу. Піца в нас дуже смачна. Приходьте до нас по піцу. У нас є різна піца для різних людей. Піцу готує кухар. Кухар дуже старається. Також є сік.</p>
<span class="r">АКЦІЯ!!! 🔥🔥🔥 АКЦІЯ!!! 🔥🔥🔥</span>
<p class="c">Маргарита сто сорок гривень, Чотири сири сто дев’яносто гривень, Гавайська сто шістдесят гривень, доставка від трьохсот гривень безкоштовна, до трьохсот — сорок гривень, ми відчинені з 10 до 22</p>
<p>🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕🍕</p>
<span class="r">НАТИСНИ!!! ТУТ!!! НІ, ТУТ!!!</span>
<p>щоб зателефонувати натисніть <a href="#">сюди</a> а щоб замовити <a href="#">сюди</a></p>
</body></html>
'''
GOOD = '''<!DOCTYPE html>
<html lang="uk"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Піцерія «Скоринка»</title>
<style>
*{box-sizing:border-box} body{margin:0;font-family:Arial,sans-serif;color:#2A2A2A;background:#FFF9F2;font-size:18px}
nav{display:flex;flex-wrap:wrap;gap:20px;align-items:center;padding:14px 28px;background:#fff;border-bottom:1px solid #EADFD2} nav b{font-size:22px;margin-right:auto;color:#B3261E} nav a{color:#2A2A2A;text-decoration:none}
.hero{padding:34px 28px;background:#B3261E;color:#fff} .hero h1{margin:0 0 8px;font-size:38px} .btn{display:inline-block;margin-top:12px;background:#FFD166;color:#2A2A2A;padding:12px 24px;border-radius:26px;font-weight:bold;text-decoration:none}
.cards{display:flex;flex-wrap:wrap;gap:16px;padding:24px 28px} .card{flex:1 1 200px;background:#fff;border-radius:16px;padding:18px;box-shadow:0 3px 12px rgba(0,0,0,.12)} .card div{font-size:46px} .card h2{margin:6px 0;font-size:22px} .card b{color:#B3261E}
@media (prefers-color-scheme: dark){}
.dark{background:#1B1B1F;color:#EEE} .dark nav{background:#26262C;border-color:#333} .dark nav a{color:#EEE} .dark nav b{color:#FFB4AB} .dark .card{background:#26262C} .dark .card b{color:#FFD166}
</style></head><body>
<nav><b>Скоринка</b><a href="#">Меню</a><a href="#">Доставка</a><a href="#">Контакти</a></nav>
<div class="hero"><h1>Піца за 30 хвилин</h1>Щодня з 10:00 до 22:00. Від 300 грн — доставка безкоштовна.<br><a class="btn" href="#">Замовити</a></div>
<div class="cards"><div class="card"><div>🍅</div><h2>Маргарита</h2>томати, моцарела<br><b>140 грн</b></div><div class="card"><div>🧀</div><h2>Чотири сири</h2>для сирних душ<br><b>190 грн</b></div><div class="card"><div>🍍</div><h2>Гавайська</h2>так, з ананасом<br><b>160 грн</b></div></div>
</body></html>
'''


def contrast(a, b):
    """Контраст за WCAG 2: 1…21."""
    def L(c):
        v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [q / 12.92 if q <= .03928 else ((q + .055) / 1.055) ** 2.4 for q in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((L(a), L(b)), reverse=True)
    return (x + .05) / (y + .05)
