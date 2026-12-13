# Рівень 2: замініть кожне ___ на потрібне число чи слово
import tkinter
import random
import time

вікно = tkinter.Tk()
вікно.title("Flappy Bird")
полотно = tkinter.Canvas(вікно, width=1000, height=600, bg="lightskyblue")
полотно.pack()

верх = полотно.create_rectangle(700, 0, 780, 200, fill="green")
низ = полотно.create_rectangle(700, 380, 780, 560, fill="green")
полотно.create_rectangle(0, 560, 1000, 600, fill="yellowgreen")
пташка = полотно.create_oval(150, 270, 200, 310, fill="gold")
табло = полотно.create_text(500, 60, text="0", font=("Arial", 48))

швидкість = 0
рахунок = 0
гра = True

def змах(подія):
    global швидкість
    швидкість = ___

полотно.bind("<space>", змах)
полотно.bind("<Button-1>", змах)
полотно.focus_set()

while гра:
    швидкість += ___
    полотно.move(пташка, 0, швидкість)
    полотно.move(верх, -6, 0)
    полотно.move(низ, ___, 0)

    т = полотно.coords(верх)
    if т[2] < 0:
        щілина = random.randint(80, 330)
        полотно.coords(верх, 1000, 0, 1080, щілина)
        полотно.coords(низ, 1000, щілина + ___, 1080, 560)
        рахунок += 1
        полотно.itemconfig(табло, text=___)

    п = полотно.coords(пташка)
    поруч = полотно.find_overlapping(п[0], п[1], п[2], п[3])
    if верх in поруч or ___ in поруч or п[3] > 560:
        гра = ___

    полотно.update()
    time.sleep(0.02)

полотно.create_text(500, 300, text="Кінець гри!",
                    font=("Arial", 60), fill="red")

вікно.mainloop()
