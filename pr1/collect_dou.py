"""Завантаження і нормалізація зарплатних опитувань DOU.ua (2015–2026).

Сирі анкети публікуються у відкритому репозиторії github.com/devua/csv. Структура файлів між
хвилями різна (мова заголовків, роздільник, кодування, назви колонок), тому для кожної хвилі
задано, де шукати зарплату, посаду, рівень, мову програмування і місце проживання. На виході –
одна таблиця: хвиля, дата, зарплата ($ на місяць «чистими»), ознака розробника, рівень, мова.

Запуск: python collect_dou.py <каталог для сирих файлів>
"""
import csv
import io
import subprocess
import sys
from pathlib import Path

RESULTS = Path(__file__).parent / "results"
BASE = "https://raw.githubusercontent.com/devua/csv/master/salaries/"
RU_DEV = {"Junior Software Engineer": "Junior", "Software Engineer": "Middle",
          "Senior Software Engineer": "Senior", "Technical Lead": "Lead"}

# хвиля, дата, файл, колонки: зарплата, посада, рівень, мова, місце проживання, ознака розробника.
# Колонку задано номером або початком назви заголовка; None – колонки немає.
WAVES = [
    ("2015-05", "2015_may_raw", "Зарплата в месяц", "Должность", None, "Язык программирования", None, "ru"),
    ("2016-05", "2016_may_raw", "Зарплата в месяц", "Должность", None, "Язык программирования", None, "ru"),
    ("2016-12", "2016_dec_raw", "Зарплата в месяц", "Должность", None, "Язык программирования", None, "ru"),
    ("2017-06", "2017_jun_raw", "Зарплата в месяц", "Должность", None, "Язык программирования", None, "ru"),
    ("2017-12", "2017_dec_raw", "Зарплата в месяц", "Должность", None, "Язык программирования", None, "ru"),
    ("2018-06", "2018_june_raw", "Зарплата в месяц", "Должность", None, "Язык программирования", None, "ru"),
    ("2018-12", "2018_dec_raw", "Зарплата в месяц", "Должность", None, "Язык программирования", None, "ru"),
    ("2019-06", "2019_june_raw", "Зарплата в месяц", "Должность", None, "Язык программирования", None, "ru"),
    ("2019-12", "2019_dec_raw", 15, 1, None, 2, None, "ru"),
    ("2020-06", "2020_june_mini", "Зарплата.в.месяц", "Должность", None, "Язык.программирования", None, "ru"),
    ("2020-12", "2020_dec_raw", 40, 9, 10, 12, None, "Software Engineer"),
    ("2021-06", "2021_june_raw", 38, 8, 9, 11, None, "Software Engineer"),
    ("2021-12", "2021_dec_raw", 40, 9, 10, 30, None, "Software Engineer"),
    ("2022-06", "2022_june_dev", "salary", None, "position", "tech", None, "all"),
    ("2022-12", "2022_dec_raw", 4, 10, 11, 23, 2, "Software Engineer"),
    ("2023-06", "2023_june_raw", 2, 3, 4, "Основна мова програмування", 27, "Software Engineer"),
    ("2023-12", "2023_dec_raw", 2, 3, 4, 19, 27, "Software Engineer"),
    ("2024-06", "2024_june_raw", 2, 3, 4, 20, None, "Software Engineer"),
    ("2024-12", "2024_dec_raw", 2, 4, 3, 7, 11, "SE"),
    ("2025-06", "2025_june_raw", 2, 5, 4, 10, 15, "SE"),
    ("2025-12", "2025_dec_raw", 2, 5, 4, "Основна мова програмування", 17, "Software Engineer"),
    ("2026-06", "2026_june_raw", 2, 5, 6, 9, 39, "Software Engineering"),
]


def read_csv(path: Path) -> list[list[str]]:
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "cp1251"):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    first = text.split("\n", 1)[0]
    delimiter = ";" if first.count(";") > first.count(",") else ","
    return list(csv.reader(io.StringIO(text), delimiter=delimiter))


def column(header: list[str], spec) -> int | None:
    if spec is None or isinstance(spec, int):
        return spec
    return next(i for i, name in enumerate(header) if name.strip().startswith(spec))


def level_of(title: str) -> str | None:
    t = title.lower()
    for key, level in (("junior", "Junior"), ("middle", "Middle"), ("senior", "Senior"),
                       ("lead", "Lead"), ("architect", "Lead")):
        if key in t:
            return level
    return None


def in_ukraine(value: str) -> bool:
    """З грудня 2022 року DOU питає, де живе респондент; рахуються ті, хто в Україні."""
    return not value.startswith("За кордоном")


def parse_salary(value: str) -> float | None:
    try:
        return float(value.replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def main() -> None:
    raw_dir = Path(sys.argv[1]).expanduser().resolve()
    raw_dir.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    out = []
    for wave, name, sal, pos, lvl, lang, loc, dev_rule in WAVES:
        path = raw_dir / f"{name}.csv"
        if not path.exists():
            subprocess.run(["curl", "-s", "-L", "-m", "120", "-o", str(path), f"{BASE}{name}.csv"],
                           check=True)
        rows = read_csv(path)
        header = rows[0]
        idx = {k: column(header, s) for k, s in
               (("sal", sal), ("pos", pos), ("lvl", lvl), ("lang", lang), ("loc", loc))}
        kept = 0
        for row in rows[1:]:
            get = lambda k: row[idx[k]].strip() if idx[k] is not None and idx[k] < len(row) else ""
            salary = parse_salary(get("sal"))
            if salary is None or not 50 <= salary <= 25000:  # явні помилки введення
                continue
            if idx["loc"] is not None and not in_ukraine(get("loc")):
                continue
            position = get("pos")
            if dev_rule == "ru":
                level = RU_DEV.get(position)
                is_dev = level is not None
            elif dev_rule == "all":
                level, is_dev = level_of(get("lvl")), True
            else:
                is_dev = position.startswith(dev_rule)
                level = level_of(get("lvl")) if is_dev else None
            out.append({"wave": wave, "salary": salary, "is_dev": int(is_dev), "level": level or "",
                        "language": get("lang") if is_dev else ""})
            kept += 1
        print(f"{wave} {name:16} анкет {len(rows) - 1:6}  враховано {kept:6}")
    with open(RESULTS / "dou_normalized.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)


if __name__ == "__main__":
    main()
