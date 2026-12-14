import json
import math


def read_film(filename):
    with open(filename, "r", encoding="utf-8") as file:
        settings = json.load(file)

    if type(settings) is not dict:
        raise ValueError("Неверная структура настроек")

    frames = settings.get("frames")
    step_hours = settings.get("step_hours")
    tolerance_mm = settings.get("tolerance_mm")

    if type(frames) is not int or frames < 2 or frames > 24:
        raise ValueError("Неверное количество кадров")
    if type(step_hours) is not int or step_hours < 1 or step_hours > 12:
        raise ValueError("Неверный интервал съемки")
    if type(tolerance_mm) is not int or tolerance_mm < 0 or tolerance_mm > 100:
        raise ValueError("Неверная погрешность")

    return frames, step_hours, tolerance_mm


def read_marks(filename, frames):
    readings = [None] * frames
    accepted = 0
    skipped = 0

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            parts = line.split()
            if len(parts) != 2:
                skipped += 1
                continue
            try:
                frame = int(parts[0])
                level = int(parts[1])
            except ValueError:
                skipped += 1
                continue

            if frame < 1 or frame > frames or readings[frame - 1] is not None:
                skipped += 1
                continue

            readings[frame - 1] = level
            accepted += 1

    if accepted == 0:
        raise ValueError("Нет принятых показаний")

    return readings, accepted, skipped


def read_tides(filename):
    with open(filename, "r", encoding="utf-8") as file:
        archive = json.load(file)

    if type(archive) is not dict:
        raise ValueError("Неверная структура архива")

    data = archive.get("data")
    if type(data) is not list or len(data) == 0:
        raise ValueError("Пустой список наблюдений")

    records = []
    for item in data:
        if type(item) is not dict:
            raise ValueError("Неверная запись архива")
        timestamp = item.get("t")
        value_text = item.get("v")
        if type(timestamp) is not str or timestamp == "":
            raise ValueError("Неверная дата наблюдения")
        if type(value_text) is not str:
            raise ValueError("Неверный формат уровня")
        meters = float(value_text)
        if not math.isfinite(meters):
            raise ValueError("Неконечное значение уровня")
        records.append((timestamp, round(meters * 1000)))

    return records


def find_matches(readings, step_hours, tolerance_mm, records):
    frames = len(readings)
    span = (frames - 1) * step_hours
    matches = []

    for start in range(len(records) - span):
        ok = True
        for frame_index in range(frames):
            reading = readings[frame_index]
            if reading is None:
                continue
            archive_level = records[start + frame_index * step_hours][1]
            if abs(reading - archive_level) > tolerance_mm:
                ok = False
                break

        if ok:
            levels_mm = []
            for frame_index in range(frames):
                levels_mm.append(records[start + frame_index * step_hours][1])
            matches.append({"start": records[start][0], "levels_mm": levels_mm})

    return matches


def write_matches(filename, matches):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(matches, file, ensure_ascii=False, indent=2)


def main():
    try:
        frames, step_hours, tolerance_mm = read_film("film.json")
    except (OSError, ValueError):
        print("Ошибка: film.json")
        return

    try:
        readings, accepted, skipped = read_marks("marks.txt", frames)
    except (OSError, ValueError):
        print("Ошибка: marks.txt")
        return

    formatted = []
    for value in readings:
        if value is None:
            formatted.append("?")
        else:
            formatted.append(str(value))
    print("Показания, мм:", " ".join(formatted))
    print("Принято показаний:", accepted)
    print("Пропущено строк:", skipped)

    try:
        records = read_tides("tides.json")
    except (OSError, ValueError):
        print("Ошибка: tides.json")
        return

    matches = find_matches(readings, step_hours, tolerance_mm, records)

    try:
        write_matches("matches.json", matches)
    except OSError:
        print("Ошибка: matches.json")


if __name__ == "__main__":
    main()
