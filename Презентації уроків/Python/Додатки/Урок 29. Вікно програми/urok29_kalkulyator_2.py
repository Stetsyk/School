# Урок 29. Калькулятор на повзунках — заготовка 2 з 3 (рівень 3).
# Готово: усі чотири дії. Спробуйте 9 ÷ 0 — у консолі з'явиться червона помилка ZeroDivisionError.
# Ваше завдання: 1) захист від ділення на нуль — вікно-попередження; 2) кнопка «Очистити».
# Шукайте рядки «>>> ДОПИШІТЬ». Запускайте F5 після кожного кроку.
# Не вийшло? Візьміть заготовку 3 (urok29_kalkulyator_3.py) — у ній це вже зроблено.
import tkinter
from tkinter import messagebox      # вікна-попередження: showinfo, showwarning, showerror

вікно = tkinter.Tk()
вікно.title("Калькулятор")
вікно.geometry("440x390")           # вікно вище, ніж у заготовці 1, — щоб влізла кнопка «Очистити»
вікно.option_add("*Font", ("Arial", 20))


def плюс():
    a = повзунок1.get()
    b = повзунок2.get()
    напис.config(text=f"{a} + {b} = {a + b}")


def мінус():
    a = повзунок1.get()
    b = повзунок2.get()
    напис.config(text=f"{a} − {b} = {a - b}")


def помножити():
    a = повзунок1.get()
    b = повзунок2.get()
    напис.config(text=f"{a} × {b} = {a * b}")


def поділити():
    a = повзунок1.get()
    b = повзунок2.get()
    # >>> ДОПИШІТЬ 1: якщо b дорівнює нулю — вікно-попередження і вихід з функції:
    #     if b == 0:
    #         messagebox.showerror("Помилка", "На нуль ділити не можна")
    #         return
    #     (return одразу виходить з функції — рядок нижче вже не виконається)
    напис.config(text=f"{a} ÷ {b} = {round(a / b, 2)}")


# >>> ДОПИШІТЬ 2: функція очистити() — обидва повзунки на 0, напис — знову «Оберіть числа»:
#     повзунок1.set(0)
#     повзунок2.set(0)
#     напис.config(text="Оберіть числа")


повзунок1 = tkinter.Scale(вікно, from_=0, to=20, orient="horizontal", length=360)
повзунок1.pack()
повзунок2 = tkinter.Scale(вікно, from_=0, to=20, orient="horizontal", length=360)
повзунок2.pack()

рядок = tkinter.Frame(вікно)
рядок.pack(pady=10)
tkinter.Button(рядок, text="+", command=плюс).pack(side="left")
tkinter.Button(рядок, text="−", command=мінус).pack(side="left")
tkinter.Button(рядок, text="×", command=помножити).pack(side="left")
tkinter.Button(рядок, text="÷", command=поділити).pack(side="left")

напис = tkinter.Label(вікно, text="Оберіть числа")
напис.pack(pady=10)

# >>> ДОПИШІТЬ 3: кнопка «Очистити» під написом, яка кличе очистити() (без дужок!):
#     tkinter.Button(вікно, text="Очистити", command=очистити).pack()

вікно.mainloop()
