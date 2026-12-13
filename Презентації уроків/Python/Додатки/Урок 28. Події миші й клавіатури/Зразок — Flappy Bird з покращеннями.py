# Рівень 3: око й дзьоб, прискорення, ніч після 5 труб, стеля, рахунок у кінці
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
пташка = полотно.create_oval(150, 270, 200, 310, fill="gold", tags="пташка")
полотно.create_oval(180, 280, 190, 290, fill="black", tags="пташка")      # око
полотно.create_polygon(198, 288, 216, 296, 198, 304, fill="orangered", tags="пташка")  # дзьоб
табло = полотно.create_text(500, 60, text="0", font=("Arial", 48))

швидкість = 0
рахунок = 0
темп = 6
гра = True

def змах(подія):
    global швидкість
    швидкість = -10

полотно.bind("<space>", змах)
полотно.bind("<Button-1>", змах)
полотно.focus_set()

while гра:
    швидкість += 1
    полотно.move("пташка", 0, швидкість)
    полотно.move(верх, -темп, 0)
    полотно.move(низ, -темп, 0)

    т = полотно.coords(верх)
    if т[2] < 0:
        щілина = random.randint(80, 330)
        полотно.coords(верх, 1000, 0, 1080, щілина)
        полотно.coords(низ, 1000, щілина + 180, 1080, 560)
        рахунок += 1
        темп += 0.5
        полотно.itemconfig(табло, text=рахунок)
        if рахунок == 5:
            полотно.config(bg="midnightblue")
            полотно.itemconfig(табло, fill="white")

    п = полотно.coords(пташка)
    поруч = полотно.find_overlapping(п[0], п[1], п[2], п[3])
    if верх in поруч or низ in поруч or п[3] > 560 or п[1] < 0:
        гра = False

    полотно.update()
    time.sleep(0.02)

полотно.create_text(500, 300, text=f"Кінець гри! Рахунок: {рахунок}",
                    font=("Arial", 44), fill="red")

вікно.mainloop()
