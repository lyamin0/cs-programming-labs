import json
import math


def read_fireballs(filename):
    with open(filename, "r", encoding="utf-8") as file:
        catalog = json.load(file)

    if type(catalog) is not dict:
        raise ValueError("Неверная структура каталога")

    fields = catalog.get("fields")
    data = catalog.get("data")

    if type(fields) is not list:
        raise ValueError("Неверный список полей")
    for name in fields:
        if type(name) is not str:
            raise ValueError("Неверный список полей")
    if "date" not in fields or "energy" not in fields:
        raise ValueError("Отсутствуют нужные поля")
    if type(data) is not list or len(data) == 0:
        raise ValueError("Пустой список событий")

    date_index = fields.index("date")
    energy_index = fields.index("energy")
    expected_len = len(fields)

    events = []
    for row in data:
        if type(row) is not list or len(row) != expected_len:
            raise ValueError("Неверная строка данных")
        date_text = row[date_index]
        energy_text = row[energy_index]
        if type(date_text) is not str or len(date_text) < 4:
            raise ValueError("Неверная дата события")
        if type(energy_text) is not str:
            raise ValueError("Неверный формат энергии")
        energy_value = float(energy_text)
        if not math.isfinite(energy_value) or energy_value <= 0:
            raise ValueError("Некорректное значение энергии")
        events.append((date_text, round(energy_value * 100)))

    return events


def find_leaders(events):
    by_year = {}
    for date_text, energy in events:
        year = date_text[:4]
        if year not in by_year:
            by_year[year] = []
        by_year[year].append((date_text, energy))

    leaders = []
    for year in sorted(by_year):
        total = 0
        best_date = ""
        best_energy = -1
        for date_text, energy in by_year[year]:
            total += energy
            if energy > best_energy:
                best_energy = energy
                best_date = date_text

        if best_energy > total - best_energy:
            share = best_energy / total * 100
            leaders.append((best_date, share))

    return leaders


def write_leaders(filename, leaders):
    with open(filename, "w", encoding="utf-8") as file:
        if not leaders:
            file.write("Нет совпадений\n")
            return
        for date_text, share in leaders:
            file.write(f"{date_text} {share:.2f}%\n")


def main():
    try:
        events = read_fireballs("fireballs.json")
    except (OSError, ValueError):
        print("Ошибка: fireballs.json")
        return

    leaders = find_leaders(events)

    try:
        write_leaders("leaders.txt", leaders)
    except OSError:
        print("Ошибка: leaders.txt")


if __name__ == "__main__":
    main()
