"""Product master data: from a raw sales export to one trusted record per product."""
import json, pathlib, duckdb
from difflib import SequenceMatcher
ICI = pathlib.Path(__file__).parent; RACINE = ICI.parent
c = duckdb.connect(); c.execute(f"create view source as select * from '{RACINE}/data/retail.parquet'")
c.execute((ICI / "audit.sql").read_text()); un = lambda s: c.sql(s).df().iloc[0].to_dict()
d = c.sql("select * from golden_record").df()
d[["n1","n2","nb_labels","codes_same_label","spellings"]] = d[["n1","n2","nb_labels","codes_same_label","spellings"]].fillna(0).astype(int)
def statut(x):
    if x.chosen_label is None or x.chosen_label != x.chosen_label: return "rejected"            # never sold, no credible label
    if x.codes_same_label > 1: return "review_duplicate"                                           # same label under several codes
    if x.n2 >= 5 and SequenceMatcher(None, x.chosen_label, x.second_label).ratio() < .75: return "review_recoded"  # code reused
    return "trusted"
d["statut"] = d.apply(statut, axis=1)
propre = (d.nb_labels == 1) & (d.spellings == 1) & (d.codes_same_label == 1) & d.chosen_label.notna()
r = un("""select count(*) lignes, count(distinct StockCode) codes_bruts, count(distinct Description) libelles_bruts, sum(Quantity*Price) ca,
  sum((label is null)::int) sans_libelle, sum((CustomerID is null)::int) sans_client from raw_rows""")
r["doublons"] = r["lignes"] - c.sql("select count(*) from deduplicated").fetchall()[0][0]
r["ca_doublons"] = r["ca"] - c.sql("select sum(Quantity*Price) from deduplicated").fetchall()[0][0]
r["dec2010"] = {"raw_rows": c.sql("select sum(Quantity*Price) from raw_rows where strftime(InvoiceDate,'%Y-%m')='2010-12'").fetchall()[0][0],
                "net": c.sql("select sum(Quantity*Price) from deduplicated where strftime(InvoiceDate,'%Y-%m')='2010-12'").fetchall()[0][0]}
r["codes_normalises"] = c.sql("select count(*) from codes").fetchall()[0][0]
r["hors_articles"] = c.sql("select count(*) from codes where not is_product").fetchall()[0][0]
r["graphies_fusionnees"] = r["codes_bruts"] - r["codes_normalises"]
r["commentaires"] = c.sql("select count(*) from labels l join codes using(code) where is_product and n_sold=0").fetchall()[0][0]
r["lignes_commentaires"] = c.sql("select sum(l.n) from labels l join codes using(code) where is_product and n_sold=0").fetchall()[0][0]
r["articles"] = len(d); r["multi_libelles"] = int((d.nb_labels > 1).sum())
r["conformes_avant"] = int(propre.sum()); r["statuts"] = d.statut.value_counts().to_dict()
r["ca_par_statut"] = d.groupby("statut").ca.sum().to_dict()
r["exemples"] = {k: c.sql(f"select Description lib, count(*) n, count(*) filter(Price>0) v from deduplicated where code='{k}' and Description is not null group by 1 order by 2 desc").df().to_dict("records") for k in ("20713","22423","23084","22734","85175","22384")}
r["exemples_ref"] = d[d.code.isin(["20713","22423","23084","22734","85175","22384"])][["code","chosen_label","statut"]].to_dict("records")
d.sort_values("ca", ascending=False).drop(columns=["n1","n2"]).to_csv(RACINE / "04-erp-duplicate-detection/product_master.csv", index=False)
json.dump(r, open(RACINE / "04-erp-duplicate-detection/results.json", "w"), ensure_ascii=False, indent=1, default=float)
print(json.dumps({k: v for k, v in r.items() if k != "exemples"}, indent=1, default=float, ensure_ascii=False)); print(d[d.statut=="review_recoded"].sort_values("ca",ascending=False)[["code","chosen_label","second_label","n1","n2"]].head(15).to_string())
