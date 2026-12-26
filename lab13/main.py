import json
from pathlib import Path


def check_number(value, field):
    minimum = 0 if field == "stock_g" else 1
    if type(value) is not int or value < minimum:
        raise ValueError(f"{field} — нужно целое число от {minimum}")


def check_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} — нужна непустая строка")


def check_size(size):
    if not isinstance(size, list) or len(size) != 3:
        raise ValueError("size_mm — нужны три размера")
    for value in size:
        check_number(value, "size_mm")


def check_data(data):
    if not isinstance(data, dict):
        raise ValueError("В начале файла должен быть объект JSON")

    groups = {"printers": "принтера", "spools": "катушки", "orders": "заказа"}
    for group in groups:
        rows = data.get(group)
        if not isinstance(rows, list):
            raise ValueError(f"Нужен список {group}")
        if group != "orders" and not rows:
            raise ValueError(f"Список {group} пуст")

        numbers = set()
        for i, row in enumerate(rows, 1):
            if not isinstance(row, dict):
                raise ValueError(f"{group}, запись {i} — нужен объект")
            number = row.get("id")
            check_number(number, "id")
            if number in numbers:
                raise ValueError(f"Повтор номера {groups[group]} {number}")
            numbers.add(number)

            if group != "spools":
                check_size(row.get("size_mm"))
            if group == "printers":
                materials = row.get("materials")
                if not isinstance(materials, list) or not materials:
                    raise ValueError("Нужен непустой список materials")
                for name in materials:
                    check_text(name, "materials")
                check_number(row.get("speed_g_h"), "speed_g_h")
                check_number(row.get("rub_min"), "rub_min")
            else:
                check_text(row.get("material"), "material")
                if group == "spools":
                    check_number(row.get("stock_g"), "stock_g")
                    check_number(row.get("rub_g"), "rub_g")
                else:
                    check_text(row.get("name"), "name")
                    check_number(row.get("mass_g"), "mass_g")
                    check_number(row.get("deadline_min"), "deadline_min")


def load_data(filename):
    path = Path(filename)
    if not path.exists() and path.name == filename:
        path = Path("data") / filename
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    check_data(data)
    return data


def save_data(data):
    with open("save.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def fits(size, area):
    #сравниваем короткую сторону с короткой, длинную с длинной
    size = sorted(size)
    area = sorted(area)
    for i in range(3):
        if size[i] > area[i]:
            return False
    return True


def make_plan(data):
    free = {}
    queues = {}
    stock = {}
    rejected = []
    for printer in data["printers"]:
        free[printer["id"]] = 0
        queues[printer["id"]] = []
    for spool in data["spools"]:
        stock[spool["id"]] = spool["stock_g"]

    #если срок один и тот же, первым идет меньший номер
    orders = sorted(data["orders"], key=lambda x: (x["deadline_min"], x["id"]))
    for order in orders:
        number = order["id"]
        mass = order["mass_g"]
        material = order["material"]
        printers = [p for p in data["printers"] if material in p["materials"]]
        if not printers:
            rejected.append((number, "материал"))
            continue

        printers = [p for p in printers if fits(order["size_mm"], p["size_mm"])]
        if not printers:
            rejected.append((number, "габариты"))
            continue

        spools = []
        for spool in data["spools"]:
            if spool["material"] == material and stock[spool["id"]] >= mass:
                spools.append(spool)
        if not spools:
            rejected.append((number, "запас"))
            continue

        #берем самую пустую катушку, которой хватит на всю деталь
        spool = min(spools, key=lambda s: (stock[s["id"]], s["id"]))
        options = []
        for printer in printers:
            pid = printer["id"]
            speed = printer["speed_g_h"]
            #если осталась часть минуты, считаем ее за целую
            duration = 5 + (60 * mass + speed - 1) // speed
            options.append((free[pid] + duration, pid, printer["rub_min"]))

        #сначала сравнивается время, потом номер принтера
        end, pid, rate = min(options)
        if end > order["deadline_min"]:
            rejected.append((number, "срок"))
            continue

        start = free[pid]
        price = mass * spool["rub_g"] + (end - start) * rate
        queues[pid].append((number, spool["id"], start, end, price))
        free[pid] = end
        stock[spool["id"]] -= mass

    return queues, rejected, stock


def show_plan(queues, rejected, stock):
    total = 0
    count = 0
    finish = 0
    print("Принтер  Заказ  Катушка  Начало  Конец  Цена, руб")
    for pid in sorted(queues):
        if not queues[pid]:
            print(f"{pid:7}  свободен")
        for number, sid, start, end, price in queues[pid]:
            print(f"{pid:7}{number:7}{sid:9}{start:8}{end:7}{price:11}")
            total += price
            count += 1
            finish = max(finish, end)

    print("Отклонены" if rejected else "Отказов нет")
    for number, reason in rejected:
        print(number, reason)
    print("Остатки на катушках, г")
    for sid in sorted(stock):
        print(f"№{sid} — {stock[sid]}")
    print(f"Принято {count}, отклонено {len(rejected)}")
    print(f"Стоимость {total} руб.")
    print(f"Завершение на {finish}-й минуте")


def show_data(data):
    print("Принтеры (размеры в мм)")
    for p in data["printers"]:
        print(p["id"], p["size_mm"], ", ".join(p["materials"]),
              p["speed_g_h"], "г/ч,", p["rub_min"], "руб/мин")
    print("Катушки")
    for s in data["spools"]:
        print(s["id"], s["material"], s["stock_g"], "г,", s["rub_g"], "руб/г")
    print("Заказы (размеры в мм)")
    for o in data["orders"]:
        print(o["id"], o["name"], o["size_mm"], o["material"],
              o["mass_g"], "г, срок", o["deadline_min"], "мин")


def read_number(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value > 0:
                return value
        except ValueError:
            pass
        print("Введите целое число больше нуля")


def change_orders(orders, action):
    number = read_number("Номер заказа: ")
    order = None
    for item in orders:
        if item["id"] == number:
            order = item
            break

    if action == "3":
        if order:
            print("Такой номер уже есть, выберите другой")
            return
        order = {"id": number}
    elif not order:
        print("Нет заказа с таким номером")
        return
    elif action == "5":
        orders.remove(order)
        print("Заказ удален")
        return
    else:
        print("Enter оставляет старое значение")

    fields = {"name": "Название", "material": "Материал",
              "size_mm": "Три размера в мм через пробел",
              "mass_g": "Масса, г", "deadline_min": "Срок, мин"}
    for field, title in fields.items():
        if action == "4":
            title += f" ({order[field]})"
        while True:
            value = input(title + ": ")
            if action == "4" and value == "":
                break
            try:
                if field == "size_mm":
                    value = list(map(int, value.split()))
                    check_size(value)
                elif field in ("mass_g", "deadline_min"):
                    value = int(value)
                    check_number(value, field)
                else:
                    check_text(value, field)
                order[field] = value
                break
            except ValueError:
                print("Введите непустой текст или положительные целые числа")
    if action == "3":
        orders.append(order)
    print("Заказ записан")


def main():
    data = None
    while True:
        print("\n1 — загрузить   2 — посмотреть данные   3 — добавить заказ")
        print("4 — изменить    5 — удалить   6 — план   7 — сохранить   0 — выход")
        action = input("Выбор: ").strip()
        if action == "0":
            break
        if action not in ("1", "2", "3", "4", "5", "6", "7"):
            print("Выберите пункт от 0 до 7")
        elif action == "1":
            filename = input("Имя файла (например, test.json): ").strip()
            try:
                #старые данные заменятся только после всех проверок
                data = load_data(filename)
                print("Загружено заказов:", len(data["orders"]))
            except (OSError, ValueError, RecursionError) as error:
                print("Ошибка:", filename, error)
        elif data is None:
            print("Сначала загрузите файл через пункт 1")
        elif action == "2":
            show_data(data)
        elif action in ("3", "4", "5"):
            change_orders(data["orders"], action)
        elif action == "6":
            queues, rejected, stock = make_plan(data)
            show_plan(queues, rejected, stock)
        elif action == "7":
            try:
                save_data(data)
                print("Сохранено в save.json")
            except (OSError, ValueError) as error:
                print("Ошибка: save.json", error)


if __name__ == "__main__":
    main()
