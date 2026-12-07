"""Consolida as decisões de triagem (título/resumo) em screening.csv e imprime contagens."""
import csv, json, glob, collections
dec = {}
for fn in sorted(glob.glob("triagem/decisoes_lote*.json")):
    for d in json.load(open(fn)): dec[d["id"]] = d
rows = list(csv.DictReader(open("screening.csv")))
missing = [r["paperId"] for r in rows if r["paperId"] not in dec]
for r in rows:
    d = dec.get(r["paperId"])
    if d: r["decision"], r["criterion"], r["note"] = d["decision"], d["criterion"], d["note"]
with open("screening.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
c = collections.Counter(r["decision"] for r in rows if r["decision"])
ce = collections.Counter(r["criterion"] for r in rows if r["decision"] == "EXCLUIR")
print("screened", sum(c.values()), "of", len(rows), "| missing", len(missing))
print(dict(c)); print("exclusions by criterion", dict(sorted(ce.items())))
print("by year (INCLUIR+INCERTO):", dict(sorted(collections.Counter(r["year"] for r in rows if r["decision"] in ("INCLUIR","INCERTO")).items())))
