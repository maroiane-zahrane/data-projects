"""Run world.sql, one query per country. Save the data, draw the chart."""
import pathlib, re, json, os, duckdb
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = pathlib.Path(__file__).resolve().parent; os.chdir(H.parent)
blocks = dict(re.findall(r"^-- (SETUP|[A-Z]{3})\n(.*?)(?=^-- [A-Z]{3,5}\n|\Z)", (H / "world.sql").read_text(), re.S | re.M))
c = duckdb.connect(); c.execute(blocks.pop("SETUP")); out = {}
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
for iso, sql in blocks.items():
    d = c.sql(sql.strip().rstrip(";")).df(); assert len(d), iso
    d.to_csv(H / f"results/{iso}.csv", index=False, float_format="%.3f")
    fig, ax = plt.subplots(figsize=(9, 5))
    if d.serie.is_unique:
        ax.barh(d.x, d.y, color=["#e0562b"] + ["#c9d3cd"] * (len(d) - 1)); ax.invert_yaxis()
        ax.bar_label(ax.containers[0], fmt="%.0f", padding=5)
    else:
        for i, (s, g) in enumerate(d.groupby("serie", sort=False)): ax.plot(g.x, g.y, label=s, lw=3.5 if i == 0 else 2, color=["#e0562b", "#3f5a4e", "#93a69c", "#c2cdc7"][i])
        ax.legend(frameon=False)
    fig.text(.99, .01, "Maroiane Zahrane", ha="right", fontsize=10, color="#6b7a72"); fig.tight_layout(); fig.savefig(H / f"charts/{iso}.svg"); plt.close(fig)
    out[iso] = dict(sql=sql.strip(), serie=d.serie.tolist(), x=[v.item() if hasattr(v, "item") else v for v in d.x], y=[round(float(v), 3) for v in d.y])
json.dump(out, open(H / "results/all.json", "w"), ensure_ascii=False)
