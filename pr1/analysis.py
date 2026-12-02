"""Динаміка заробітних плат фахівців індустрії ПЗ: розрахунок показників і графіки.

Вхід: results/dou_normalized.csv (collect_dou.py), індекс споживчих цін США CPI-U (BLS, серія
CUUR0000SA0) і медіанна річна зарплата розробників ПЗ у США (BLS OEWS).
Показники: медіанна, середня (усічена) зарплата, квартилі, медіани за рівнями й мовами,
реальна зарплата в доларах червня 2026 року, річний приріст, середньорічний темп (CAGR),
співвідношення Senior/Junior, відношення до США.

Запуск: python analysis.py <файл cpi.json з помісячними значеннями CPI-U>
"""
import csv
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

RESULTS = Path(__file__).parent / "results"
LEVELS = ("Junior", "Middle", "Senior", "Lead")
BASE_WAVE = "2026-06"
SNAPSHOTS = ("2016-12", "2021-12", "2026-06")
# BLS OEWS, медіанна річна зарплата розробників ПЗ у США (травень відповідного року), $.
# 2016–2018: 15-1132 Software Developers, Applications; 2021–2025: 15-1252 Software Developers.
# 2019–2020 BLS публікував лише ширшу групу 15-1256 (разом з тестувальниками), тому їх немає.
US_MEDIAN = {2016: 100080, 2017: 101790, 2018: 103620, 2021: 120730, 2022: 127260, 2023: 132270,
             2025: 135980}
LANGUAGE_ALIASES = {"c#/.net": "C#/.NET", "c# / .net": "C#/.NET", "javascript": "JavaScript",
                    "typescript": "TypeScript", "python": "Python", "java": "Java", "php": "PHP",
                    "golang": "Go", "go": "Go", "c++": "C++", "ruby/rails": "Ruby", "ruby": "Ruby",
                    "swift": "Swift", "kotlin": "Kotlin", "scala": "Scala", "rust": "Rust",
                    "dart": "Dart", "flutter": "Dart"}


def comma(value: float, digits: int = 0) -> str:
    return f"{value:,.{digits}f}".replace(",", " ").replace(".", ",")


def trimmed_mean(values: list[float], share: float = 0.05) -> float:
    values = sorted(values)
    cut = int(len(values) * share)
    return st.mean(values[cut:len(values) - cut])


def quartiles(values: list[float]) -> tuple[float, float]:
    q = st.quantiles(values, n=4)
    return q[0], q[2]


def load() -> dict[str, list[dict]]:
    waves = defaultdict(list)
    with open(RESULTS / "dou_normalized.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["salary"] = float(row["salary"])
            waves[row["wave"]].append(row)
    return dict(sorted(waves.items()))


def cagr(first: float, last: float, years: float) -> float:
    return (last / first) ** (1 / years) - 1


def main() -> None:
    cpi = json.loads(Path(sys.argv[1]).read_text())
    waves = load()
    base_cpi = cpi[BASE_WAVE]

    series = []
    for wave, rows in waves.items():
        dev = [r["salary"] for r in rows if r["is_dev"] == "1"]
        everyone = [r["salary"] for r in rows]
        q1, q3 = quartiles(dev)
        levels = {lvl: st.median([r["salary"] for r in rows if r["level"] == lvl])
                  for lvl in LEVELS if any(r["level"] == lvl for r in rows)}
        median = st.median(dev)
        series.append({
            "wave": wave, "respondents": len(everyone), "developers": len(dev),
            "median_all": st.median(everyone) if wave != "2022-06" else None,
            "median": median, "mean": trimmed_mean(dev), "q1": q1, "q3": q3,
            "real": median * base_cpi / cpi[wave], "levels": levels,
            "senior_junior": levels["Senior"] / levels["Junior"],
        })

    by_wave = {s["wave"]: s for s in series}
    june = [s for s in series if s["wave"].endswith(("-05", "-06"))]
    yearly = []
    for prev, cur in zip(june, june[1:]):
        yearly.append({"wave": cur["wave"], "nominal": cur["median"] / prev["median"] - 1,
                       "real": cur["real"] / prev["real"] - 1})
    first, last = series[0], series[-1]
    years = 11 + 1 / 12  # травень 2015 – червень 2026
    periods = {
        "2015–2019 (до пандемії)": ("2015-05", "2019-12"),
        "2020–2022 (ковідний бум)": ("2020-06", "2022-06"),
        "2022–2026 (війна)": ("2022-06", "2026-06"),
    }
    phase = {}
    for name, (a, b) in periods.items():
        span = (int(b[:4]) + int(b[5:]) / 12) - (int(a[:4]) + int(a[5:]) / 12)
        phase[name] = {"from": a, "to": b, "nominal": by_wave[b]["median"] / by_wave[a]["median"] - 1,
                       "real": by_wave[b]["real"] / by_wave[a]["real"] - 1,
                       "cagr": cagr(by_wave[a]["median"], by_wave[b]["median"], span)}

    languages = {}
    for wave in SNAPSHOTS:
        groups = defaultdict(list)
        for r in waves[wave]:
            name = LANGUAGE_ALIASES.get(r["language"].strip().lower())
            if r["is_dev"] == "1" and name:
                groups[name].append(r["salary"])
        languages[wave] = {k: {"n": len(v), "median": st.median(v)}
                           for k, v in groups.items() if len(v) >= 30}

    us = []
    for year, annual in US_MEDIAN.items():
        wave = next((s for s in series if s["wave"].startswith(str(year)) and s["wave"][5:] in ("05", "06")),
                    None)
        if wave:
            us.append({"year": year, "us_monthly": annual / 12, "ua": wave["median"],
                       "ratio": wave["median"] * 12 / annual})

    summary = {"series": series, "yearly": yearly, "phases": phase, "languages": languages, "us": us,
               "cagr_nominal": cagr(first["median"], last["median"], years),
               "cagr_real": cagr(first["real"], last["real"], years),
               "growth_nominal": last["median"] / first["median"] - 1,
               "growth_real": last["real"] / first["real"] - 1, "base_wave": BASE_WAVE,
               "respondents_total": sum(s["respondents"] for s in series)}
    (RESULTS / "salary_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))

    lines = ["Хвиля    анкет  розроб.  медіана  реальна  Q1–Q3       Junior Middle Senior Lead"]
    for s in series:
        lv = s["levels"]
        lines.append(f"{s['wave']}  {s['respondents']:6} {s['developers']:7}  {s['median']:7.0f}  "
                     f"{s['real']:7.0f}  {s['q1']:5.0f}–{s['q3']:<5.0f} "
                     + " ".join(f"{lv.get(k, 0):6.0f}" for k in LEVELS))
    lines.append(f"CAGR номінальний {summary['cagr_nominal']:.2%}, реальний {summary['cagr_real']:.2%}")
    for name, p in phase.items():
        lines.append(f"{name}: {p['nominal']:+.1%} номінально, {p['real']:+.1%} реально")
    for u in us:
        lines.append(f"США {u['year']}: {u['us_monthly']:.0f} $/міс; Україна {u['ua']:.0f}; {u['ratio']:.1%}")
    text = "\n".join(lines)
    (RESULTS / "salary_summary.txt").write_text(text + "\n")
    print(text)
    plot(series, languages, us)


def wave_label(wave: str) -> str:
    return ("VI" if wave[5:] in ("05", "06") else "XII") + "." + wave[2:4]


def money(axis) -> None:
    axis.yaxis.set_major_formatter(FuncFormatter(lambda v, _: comma(v)))


def plot(series: list[dict], languages: dict, us: list[dict]) -> None:
    x = list(range(len(series)))
    labels = [wave_label(s["wave"]) for s in series]

    fig, axis = plt.subplots(figsize=(10, 4.4))
    axis.fill_between(x, [s["q1"] for s in series], [s["q3"] for s in series], color="#c6dbef",
                      label="Міжквартильний розмах (Q1–Q3)")
    axis.plot(x, [s["median"] for s in series], marker="o", color="#08519c", label="Медіана, номінальна")
    axis.plot(x, [s["real"] for s in series], marker="s", markersize=4, color="#e6550d",
              label="Медіана в цінах червня 2026 р.")
    axis.set_xticks(x, labels, rotation=60, fontsize=8)
    axis.set_ylabel("$ на місяць «чистими»")
    money(axis)
    axis.grid(alpha=0.3)
    axis.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(RESULTS / "median_dynamics.png", dpi=200)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(10, 4.4))
    for level, color in zip(LEVELS, ("#9ecae1", "#4292c6", "#08519c", "#08306b")):
        points = [(i, s["levels"][level]) for i, s in enumerate(series) if level in s["levels"]]
        axis.plot([p[0] for p in points], [p[1] for p in points], marker="o", markersize=4,
                  color=color, label=level)
    axis.set_xticks(x, labels, rotation=60, fontsize=8)
    axis.set_ylabel("Медіана, $ на місяць")
    money(axis)
    axis.grid(alpha=0.3)
    axis.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(RESULTS / "levels.png", dpi=200)
    plt.close(fig)

    common = sorted(set.intersection(*(set(v) for v in languages.values())),
                    key=lambda k: -languages[SNAPSHOTS[-1]][k]["median"])
    fig, axis = plt.subplots(figsize=(10, 4.2))
    width = 0.27
    for i, (wave, color) in enumerate(zip(SNAPSHOTS, ("#c6dbef", "#6baed6", "#08519c"))):
        axis.bar([j + (i - 1) * width for j in range(len(common))],
                 [languages[wave][k]["median"] for k in common], width, color=color,
                 label=wave_label(wave))
    axis.set_xticks(range(len(common)), common)
    axis.set_ylabel("Медіана, $ на місяць")
    money(axis)
    axis.grid(axis="y", alpha=0.3)
    axis.legend()
    fig.tight_layout()
    fig.savefig(RESULTS / "languages.png", dpi=200)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(9, 3.8))
    years = [u["year"] for u in us]
    axis.plot(years, [u["us_monthly"] for u in us], marker="o", label="США, BLS (до оподаткування)")
    axis.plot(years, [u["ua"] for u in us], marker="o", label="Україна, DOU (після оподаткування)")
    for u in us:
        axis.annotate(f"{u['ratio']:.0%}".replace(".", ","), (u["year"], u["ua"]), xytext=(0, 8),
                      textcoords="offset points", ha="center", fontsize=8)
    axis.set_ylabel("Медіана, $ на місяць")
    money(axis)
    axis.grid(alpha=0.3)
    axis.legend()
    fig.tight_layout()
    fig.savefig(RESULTS / "ua_vs_us.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
