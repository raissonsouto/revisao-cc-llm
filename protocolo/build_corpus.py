"""Consolida triagem (R1, R2, 3º julgamento) em decisão final e gera corpus.csv com facetas."""
import csv, json, glob
rows = list(csv.DictReader(open("screening.csv")))
byid = {r["paperId"]: r for r in rows}
r2 = {}
for fn in sorted(glob.glob("triagem/r2_decisoes_lote*.json")):
    for d in json.load(open(fn)): r2[d["id"]] = d
t3 = {}
for d in json.load(open("triagem/terceiro_julgamento.json")):
    full = [k for k in byid if k.startswith(d["id"])]; assert len(full) == 1, d["id"]; t3[full[0]] = d
# Exclusões aplicadas na extração (informação não visível em título/resumo)
EXTR = {"0828e63b": ("CE4", "Whitepaper de fornecedor (Confidential.ai), conforme metadados do arXiv:2604.26974; não revisado por pares"),
        "88927c5b": ("CE4", "Resumo de uma página em workshop, constatado na leitura do texto completo")}
for r in rows:
    r["r1"] = r["decision"] if r["decision"] != "DUPLICADA" or "identificado na síntese" not in r["note"] else "INCLUIR"; r["r2"] = r2.get(r["paperId"], {}).get("decision", ""); r["t3"] = t3.get(r["paperId"], {}).get("decision", "")
    if r["r1"] in ("EXCLUIR", "SEC", "DUPLICADA") or r["decision"] == "DUPLICADA":
        r["final"] = r["decision"] if r["decision"] == "DUPLICADA" else r["r1"]; r["final_criterion"] = r["criterion"]
    elif r["paperId"] in t3:
        r["final"] = t3[r["paperId"]]["decision"]; r["final_criterion"] = t3[r["paperId"]]["criterion"]
    else:
        assert r["r2"] == "INCLUIR", r["paperId"]; r["final"] = "INCLUIR"; r["final_criterion"] = "CI"
    if r["paperId"][:8] in EXTR and r["final"] == "INCLUIR":
        r["final"], r["final_criterion"] = "EXCLUIR", EXTR[r["paperId"][:8]][0]; r["note"] = "[extração] " + EXTR[r["paperId"][:8]][1]
    src = t3.get(r["paperId"]) if r["paperId"] in t3 else r2.get(r["paperId"])
    if r["final"] == "INCLUIR":
        for k in ("qp", "tee"): r[k] = ";".join(src.get(k) or [])
        for k in ("contribution", "evaluation"): r[k] = src.get(k, "")
        for k in ("new_hw", "operational_core"): r[k] = str(bool(src.get(k))).lower()
    else:
        for k in ("qp", "tee", "contribution", "evaluation", "new_hw", "operational_core"): r[k] = ""
with open("screening_final.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
inc = [r for r in rows if r["final"] == "INCLUIR"]
with open("corpus.csv", "w", newline="") as f:
    keys = ["paperId", "year", "venue", "doi", "arxiv", "first_author", "title", "has_abstract", "strings", "qp", "tee", "contribution", "evaluation", "new_hw", "operational_core"]
    w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(inc)
import collections
print("final:", dict(collections.Counter(r["final"] for r in rows)))
print("op_core:", sum(r["operational_core"] == "true" for r in inc), "new_hw:", sum(r["new_hw"] == "true" for r in inc))
