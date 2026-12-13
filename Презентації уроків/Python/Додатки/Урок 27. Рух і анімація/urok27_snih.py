# Урок 27, рівень 3. Сніг падає безкінечно.
# Спробуйте змінити: кількість сніжинок (60), швидкість (3), розмір (8), колір і фон.
# Полотно 1000 × 600, як у презентаціях.
import tkinter
import random
import time

вікно = tkinter.Tk()
вікно.title("Сніг")

полотно = tkinter.Canvas(вікно, width=1000, height=600, bg="midnightblue")
полотно.pack()

сніжинки = []
for i in range(60):
    x = random.randint(0, 1000)
    y = random.randint(-600, 0)
    s = полотно.create_oval(x, y, x + 8, y + 8, fill="white")
    сніжинки.append(s)

for i in range(10000):
    for s in сніжинки:
        полотно.move(s, 0, 3)
        if полотно.coords(s)[1] > 600:      # упала за низ —
            полотно.move(s, 0, -610)        # повертаємо нагору
    полотно.update()
    time.sleep(0.03)
