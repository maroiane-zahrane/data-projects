"""Run the query of each country in world.sql, save the result and draw the chart."""

import json
import os
import re
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
COLORS = ["#e0562b", "#3f5a4e", "#93a69c", "#c2cdc7"]

os.chdir(HERE.parent)  # world.sql reads the files in data/
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
plt.rcParams["svg.hashsalt"] = "world"  # same file at every run


def read_queries():
    """Split world.sql on its titles, a line such as '-- FRA' before each query."""
    text = (HERE / "world.sql").read_text()
    parts = re.split(r"^-- (SETUP|[A-Z]{3})\n", text, flags=re.MULTILINE)
    return dict(zip(parts[1::2], parts[2::2]))


def draw(data, path):
    fig, ax = plt.subplots(figsize=(9, 5))
    if data.serie.is_unique:  # one value per country, a ranking
        colors = [COLORS[0]] + ["#c9d3cd"] * (len(data) - 1)
        bars = ax.barh(data.x, data.y, color=colors)
        ax.bar_label(bars, fmt="%.0f", padding=5)
        ax.invert_yaxis()
    else:  # several years, one line per serie
        for i, (name, group) in enumerate(data.groupby("serie", sort=False)):
            ax.plot(group.x, group.y, label=name, color=COLORS[i], lw=3.5 if i == 0 else 2)
        ax.legend(frameon=False)
    fig.text(0.99, 0.01, "Maroiane Zahrane", ha="right", fontsize=10, color="#6b7a72")
    fig.tight_layout()
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


queries = read_queries()
con = duckdb.connect()
con.execute(queries.pop("SETUP"))

everything = {}
for country, query in queries.items():
    data = con.sql(query.strip().rstrip(";")).df()
    data.to_csv(HERE / f"results/{country}.csv", index=False, float_format="%.3f")
    draw(data, HERE / f"charts/{country}.svg")
    everything[country] = data.round(3).to_dict("list")
    print(country, len(data), "rows")

(HERE / "results/all.json").write_text(json.dumps(everything, ensure_ascii=False, default=int))
