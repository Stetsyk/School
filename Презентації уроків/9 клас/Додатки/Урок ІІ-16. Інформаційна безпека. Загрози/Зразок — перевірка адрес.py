адреси = ["https://lysytsia-bank.ua/vhid",
          "https://lysytsia-bank.ua.bonus7.top/vhid",
          "http://moya-lysytsia-bank.ua/karta",
          "https://lysytsia-bank.ua/novyny/top"]
справжній = "lysytsia-bank.ua"
for адреса in адреси:
    домен = адреса.split("/")[2]
    if домен == справжній or домен.endswith("." + справжній):
        print("OK      ", домен)
    else:
        print("ПАСТКА! ", домен)
