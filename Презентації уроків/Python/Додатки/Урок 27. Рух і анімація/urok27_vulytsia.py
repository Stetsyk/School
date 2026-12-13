# Урок 27. Вулиця Сонячна з уроку 26 — готова до анімації.
# Вулиця, хмара й машинка вже намальовані. Ваше завдання — оживити їх:
# допишіть цикл анімації між рядками «ВАШ КОД» (зразок — на слайді).
# Полотно 1000 × 600: x від 0 до 1000 (праворуч), y від 0 до 600 (вниз).
import tkinter
import time
import random

вікно = tkinter.Tk()
вікно.title("Вулиця Сонячна")

полотно = tkinter.Canvas(вікно, width=1000, height=600, bg="white")
полотно.pack()


def хатинка(x, y, колір):
    полотно.create_rectangle(x, y, x + 100, y + 80, fill=колір)
    полотно.create_polygon(x - 10, y, x + 50, y - 50, x + 110, y,
                           fill="brown")
    полотно.create_rectangle(x + 40, y + 40, x + 60, y + 80,
                             fill="saddlebrown")
    полотно.create_rectangle(x + 10, y + 15, x + 30, y + 35,
                             fill="lightblue", tags="вікно")
    полотно.create_rectangle(x + 70, y + 15, x + 90, y + 35,
                             fill="lightblue", tags="вікно")


# небо й сонце — у змінних, щоб потім міняти колір (itemconfig) і рухати
небо = полотно.create_rectangle(0, 0, 1000, 400, fill="skyblue", outline="")
сонце = полотно.create_oval(820, 40, 920, 140, fill="gold", outline="")

# земля і дорога
полотно.create_rectangle(0, 400, 1000, 600, fill="lightgreen", outline="")
полотно.create_rectangle(0, 480, 1000, 560, fill="dimgray", outline="")

# п'ять хатинок
кольори_хат = ["lightyellow", "pink", "wheat", "lavender", "lightblue"]
for i in range(5):
    хатинка(60 + i * 190, 320, кольори_хат[i])

# хмара: три овали з одним тегом "хмара"
полотно.create_oval(100, 80, 200, 140, fill="white", tags="хмара")
полотно.create_oval(150, 50, 260, 130, fill="white", tags="хмара")
полотно.create_oval(210, 80, 310, 140, fill="white", tags="хмара")

# машинка: чотири фігури з одним тегом "машина" (кузов — перший!)
полотно.create_rectangle(40, 470, 220, 525, fill="red", tags="машина")
полотно.create_rectangle(80, 430, 180, 470, fill="tomato", tags="машина")
полотно.create_oval(60, 505, 110, 555, fill="black", tags="машина")
полотно.create_oval(150, 505, 200, 555, fill="black", tags="машина")

# ---------- ВАШ КОД ----------
# Підказка: for i in range(10000):
#               полотно.move("машина", 6, 0)
#               ...
#               полотно.update()
#               time.sleep(0.02)



# ---------- ВАШ КОД ----------

вікно.mainloop()
