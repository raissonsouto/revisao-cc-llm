"""2ª passada de duplicatas (após triagem): versões do mesmo estudo com títulos diferentes,
identificadas por mesmo 1º autor + título/resumo equivalentes e verificadas manualmente."""
import csv, json
PAIRS = [  # (removido, mantido, justificativa)
 ("7e10e2c9", "3db3c686", "NestedSGX (arXiv) é a versão preliminar de 'The Road to Trust' (NDSS 2025): mesmos autores e sistema"),
 ("9a1dabad", "9322e9d5", "sNVMe-oF (arXiv) foi renomeado Hazel: mesmo 1º autor e subtítulo idêntico"),
 ("3f19d7c8", "5b8baa63", "Ascend-CC (arXiv 2024) é a versão preliminar de Guardain (IEEE S&P 2025): resumos quase idênticos"),
 ("8705558e", "85622e89", "Dois registros do mesmo trabalho 'Confidential Prompting' (sistema Petridish); mantido o registro com resumo"),
 ("5acc2e27", "04b67975", "Versão arXiv de 'Attestation Mechanisms for TEEs Demystified' (IFIP DAIS 2022)"),
 ("d9c6bc42", "30e758ce", "Versão arXiv (2024) estendida em IEEE TNSM (2026): mesmo 1º autor e proposta (trust proof via vTPM)"),
 ("7b98cba7", "8d079791", "Versão arXiv do artigo publicado em Proc. ACM Softw. Eng. (FSE 2026)"),
 ("12cfa4c9", "2ef499db", "Versão arXiv anterior do survey publicado em ACM Computing Surveys"),
]
rows = list(csv.DictReader(open("screening.csv")))
idx = {r["paperId"][:8]: r for r in rows}
dups = json.load(open("duplicates_versions.json"))
for rem, kept, why in PAIRS:
    r, k = idx[rem], idx[kept]
    r["decision"], r["criterion"], r["note"] = "DUPLICADA", "DUP", f"versão de {k['paperId'][:8]}: {why}"
    k["strings"] = "+".join(sorted(set(k["strings"].split("+")) | set(r["strings"].split("+"))))
    if not any(d["removed"].startswith(rem) for d in dups):
        dups.append({"kept": k["paperId"], "kept_title": k["title"], "kept_venue": k["venue"], "kept_year": k["year"],
                     "removed": r["paperId"], "removed_title": r["title"], "removed_venue": r["venue"], "removed_year": r["year"],
                     "stage": "pós-triagem", "justification": why})
for d in dups: d.setdefault("stage", "pré-triagem")
json.dump(dups, open("duplicates_versions.json", "w"), indent=2, ensure_ascii=False)
with open("screening.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print("version duplicates total:", len(dups))
