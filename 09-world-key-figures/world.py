"""Run the query of each country in world.sql, save the result and draw the chart."""

import csv
import json
import os
import re
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ACCENT, DARK, GREY, LIGHT = "#ff5429", "#16161b", "#6b6876", "#d5d2de"
OTHER_LINES = ["#4a4657", "#8d889b", "#b9b5c5"]
NAMES = {
    "Congo (Kinshasa)": "DR Congo",
    "Democratic Republic of the Congo": "DR Congo",
    "Republic of Korea": "South Korea",
    "Côte d'Ivoire": "Ivory Coast",
    "Viet Nam": "Vietnam",
    "Türkiye": "Turkey",
    "Solar power in China": "Solar, China",
    "All electricity in France": "All sources, France",
    "Alphabet, Amazon, Meta, Microsoft": "",
}

os.chdir(HERE.parent)  # world.sql reads the files in data/
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Liberation Sans", "DejaVu Sans"]
plt.rcParams["svg.hashsalt"] = "world"  # same file at every run


def read_queries():
    """Split world.sql on its titles, a line such as '-- FRA' before each query."""
    text = (HERE / "world.sql").read_text()
    parts = re.split(r"^-- (SETUP|[A-Z]{3})\n", text, flags=re.MULTILINE)
    return dict(zip(parts[1::2], parts[2::2]))


def label(value, unit):
    """Short numbers, with one decimal only when the value is small."""
    text = f"{value:,.0f}" if abs(value) >= 10 or value == int(value) else f"{value:.1f}"
    return text.replace("-", "\u2212") + unit


def draw_ranking(ax, data, unit, highlight):
    main = list(data.x).index(highlight)
    names = [NAMES.get(name, name) for name in data.x]
    bars = ax.barh(names, data.y, height=0.72, color=LIGHT)
    bars[main].set_color(ACCENT)
    texts = ax.bar_label(bars, labels=[label(v, unit) for v in data.y], padding=7, fontsize=14, color=DARK)
    texts[main].set(fontweight="bold", color=ACCENT)
    ax.invert_yaxis()
    ax.tick_params(length=0, labelsize=14, labelcolor=DARK)
    ax.set_xticks([])
    ax.margins(x=0.1)
    if data.y.min() < 0:
        ax.axvline(0, color=GREY, lw=1)
        ax.tick_params(axis="y", pad=34)


def draw_lines(ax, data, unit):
    ends = []
    for i, (name, line) in enumerate(data.groupby("serie", sort=False)):
        color = ACCENT if i == 0 else OTHER_LINES[i - 1]
        ax.plot(line.x, line.y, color=color, lw=4 if i == 0 else 2.2, solid_capstyle="round", zorder=5 - i)
        ax.plot(line.x.iloc[-1], line.y.iloc[-1], "o", color=color, ms=9 if i == 0 else 6, zorder=6)
        ends.append(
            [line.y.iloc[-1], f"{label(line.y.iloc[-1], unit)}  {NAMES.get(name, name)}", color, i == 0]
        )

    # The name of each line is written at its end, with a minimum gap between two names
    low, high = ax.get_ylim()
    gap = (high - low) * 0.075
    position = None
    for end in sorted(ends, key=lambda e: e[0]):
        position = end[0] if position is None else max(end[0], position + gap)
        ax.annotate(
            end[1].strip(),
            (data.x.max(), position),
            xytext=(13, 0),
            textcoords="offset points",
            va="center",
            fontsize=14,
            color=end[2],
            fontweight="bold" if end[3] else "normal",
            annotation_clip=False,
        )
    ax.grid(axis="y", color="#ebe9f0", lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, labelsize=13, labelcolor=GREY)
    ax.xaxis.set_major_locator(plt.MaxNLocator(6, integer=True))
    ax.yaxis.set_major_locator(plt.MaxNLocator(5))
    ax.yaxis.set_major_formatter(lambda value, _: f"{value:,.10g}".replace("-", "\u2212"))


def draw(data, text, path):
    fig = plt.figure(figsize=(11, 6.2), facecolor="white")
    ranking = data.serie.is_unique
    ax = fig.add_axes([0.17, 0.11, 0.78, 0.68] if ranking else [0.065, 0.15, 0.71, 0.62])
    ax.spines[:].set_visible(False)
    if ranking:
        draw_ranking(ax, data, text["unit"], text["highlight"])
    else:
        draw_lines(ax, data, text["unit"])

    fig.text(0.03, 0.925, text["title"], fontsize=20, fontweight="bold", color=DARK)
    fig.text(0.03, 0.865, text["subtitle"], fontsize=13.5, color=GREY)
    fig.text(0.03, 0.035, f"Source {text['source']}", fontsize=11, color=GREY)
    fig.text(0.97, 0.035, "Chart by Maroiane Zahrane", fontsize=11, color=GREY, ha="right")
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


queries = read_queries()
with open(HERE / "charts.csv", encoding="utf-8") as file:
    texts = {row["country"]: row for row in csv.DictReader(file, delimiter=";")}

con = duckdb.connect()
con.execute(queries.pop("SETUP"))

everything = {}
for country, query in queries.items():
    data = con.sql(query.strip().rstrip(";")).df()
    data.to_csv(HERE / f"results/{country}.csv", index=False, float_format="%.3f")
    draw(data, texts[country], HERE / f"charts/{country}.svg")
    everything[country] = data.round(3).to_dict("list")
    print(country, len(data), "rows")

(HERE / "results/all.json").write_text(json.dumps(everything, ensure_ascii=False, default=int))
