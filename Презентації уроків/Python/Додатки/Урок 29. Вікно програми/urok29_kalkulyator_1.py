# Урок 29. Калькулятор на повзунках — заготовка 1 з 3 (рівень 2).
# Готово: вікно, повзунки, кнопки і функція плюс().
# Ваше завдання: допишіть мінус(), помножити() і поділити() за зразком плюса:
# взяти два числа — порахувати — показати в написі. Поки функцію не дописано, кнопка нічого не робить.
# Шукайте рядки «>>> ДОПИШІТЬ». Запускайте F5 і перевіряйте: 12 і 4 → 16, 8, 48, 3.
# Не вийшло? Візьміть заготовку 2 (urok29_kalkulyator_2.py) — у ній усі чотири дії вже є.
import tkinter

вікно = tkinter.Tk()
вікно.title("Калькулятор")
вікно.geometry("440x330")
вікно.option_add("*Font", ("Arial", 20))


def плюс():
    a = повзунок1.get()
    b = повзунок2.get()
    напис.config(text=f"{a} + {b} = {a + b}")


def мінус():
    pass    # >>> ДОПИШІТЬ за зразком плюс(), а рядок pass потім видаліть


def помножити():
    pass    # >>> ДОПИШІТЬ


def поділити():
    pass    # >>> ДОПИШІТЬ; ділення на нуль поки не перевіряємо — це заготовка 2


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

вікно.mainloop()
