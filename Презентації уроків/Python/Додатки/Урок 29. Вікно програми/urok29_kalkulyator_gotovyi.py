# Урок 29. Калькулятор на повзунках — готовий (зразок до рівнів 2 і 3).
# Одна функція порахувати(дія) на всі кнопки, захист від ділення на нуль, кнопка «Очистити», ⭐ степінь xʸ.
import tkinter
from tkinter import messagebox

вікно = tkinter.Tk()
вікно.title("Калькулятор")
вікно.geometry("440x390")
вікно.option_add("*Font", ("Arial", 20))


def порахувати(дія):
    a = повзунок1.get()
    b = повзунок2.get()
    if дія == "+":
        результат = a + b
    elif дія == "−":
        результат = a - b
    elif дія == "×":
        результат = a * b
    elif дія == "^":
        результат = a ** b
    else:
        if b == 0:
            messagebox.showerror("Помилка", "На нуль ділити не можна")
            return
        результат = round(a / b, 2)
    напис.config(text=f"{a} {дія} {b} = {результат}")


def плюс():
    порахувати("+")


def мінус():
    порахувати("−")


def помножити():
    порахувати("×")


def поділити():
    порахувати("÷")


def степінь():
    порахувати("^")


def очистити():
    повзунок1.set(0)
    повзунок2.set(0)
    напис.config(text="Оберіть числа")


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
tkinter.Button(рядок, text="xʸ", command=степінь).pack(side="left")

напис = tkinter.Label(вікно, text="Оберіть числа", wraplength=420)   # wraplength — довге число переноситься
напис.pack(pady=10)

tkinter.Button(вікно, text="Очистити", command=очистити).pack()

вікно.mainloop()
