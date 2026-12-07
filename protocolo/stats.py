"""Gera, a partir dos dados da revisão, as macros com todas as contagens do artigo (../secoes/numeros.tex)
e as tabelas geradas (../secoes/tab_relacionados_resumo.tex, tab_duplicatas.tex e tab_nucleo.tex)."""
import csv, json, re, difflib, datetime, collections
C = collections.Counter
meta = json.load(open("search_meta.json"))
rows = list(csv.DictReader(open("screening_final.csv")))
inc = [r for r in rows if r["final"] == "INCLUIR"]
dups = json.load(open("duplicates_versions.json"))
qgs = json.load(open("seeds.json"))
rel = json.load(open("related_coverage_final.json"))
nuc = json.load(open("nucleo.json"))["estudos"]
bibkeys = json.load(open("bibkeys.json"))
key2inc = {bibkeys[r["paperId"]]: r for r in inc}

def preprint(r):
    v = (r["venue"] or "").lower()
    return v in ("", "arxiv.org", "arxiv") or "cryptology eprint" in v or "preprints" in v

# ---- busca, triagem e duplicatas ----
raw = sum(v["retrieved"] for k, v in meta["counts"].items() if k != "R")
uniq = len(set(json.loads(l)["paperId"] for s in ("S1", "S2", "S3", "S4") for l in open(f"raw_{s}.jsonl")))
stage = lambda st: sum(d["stage"] == st for d in dups)
extr = sum(r["note"].startswith("[extração]") for r in rows)
samp = json.load(open("triagem/r2_decisoes_amostra_excluidos.json"))
excl = C(r["final_criterion"] for r in rows if r["final"] == "EXCLUIR")
m = {
    "nSearchDate": datetime.datetime.fromisoformat(meta["executed_at"]).strftime("%d/%m/%Y"),
    "nSone": meta["counts"]["S1"]["retrieved"], "nStwo": meta["counts"]["S2"]["retrieved"],
    "nSthree": meta["counts"]["S3"]["retrieved"], "nSfour": meta["counts"]["S4"]["retrieved"], "nR": meta["counts"]["R"]["retrieved"],
    "nRaw": raw, "nDupSame": raw - uniq, "nDupPre": stage("pré-triagem"), "nDupPost": stage("pós-triagem"), "nDupSynth": stage("síntese"),
    "nScreened": len(rows), "nTriExcl": sum(r["final"] == "EXCLUIR" for r in rows) - extr, "nExtrExcl": extr,
    "nSecondary": sum(r["final"] == "SEC" for r in rows), "nIncluded": len(inc),
    "nSampExcl": len(samp), "nExclCIfour": excl.get("CI4", 0),
}
# o fluxo precisa fechar: triados - excluídos - secundários - duplicatas - síntese - extração = elegíveis
assert m["nScreened"] - m["nTriExcl"] - m["nSecondary"] - m["nDupPost"] - m["nDupSynth"] - m["nExtrExcl"] == len(inc), "fluxo da triagem não fecha"

# ---- mapeamento dos elegíveis ----
tee = C(t for r in inc for t in r["tee"].split(";") if t)
m.update({"nTeeSEV": tee["SEV-SNP"], "nTeeSGX": tee["SGX"], "nTeeTDX": tee["TDX"], "nGpuCC": tee["NVIDIA-CC"],
          "nYearFirst": sum(r["year"] == "2022" for r in inc), "nYearLast": sum(r["year"] == "2026" for r in inc),
          "nPreLast": sum(r["year"] == "2026" and preprint(r) for r in inc), "nRel": len(rel)})

# ---- conjunto de controle (mesma regra de recall.py) ----
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", (s or "").lower())
hits = set(norm(json.loads(l)["title"]) for s in ("S1", "S2", "S3", "S4", "R") for l in open(f"raw_{s}.jsonl"))
def found(t):
    t = norm(t); core = re.sub(r"^sok ", "", t)
    return any(k.startswith(t[:45]) or core[:40] in k or difflib.SequenceMatcher(None, t, k).ratio() > 0.85 for k in hits)
ctrl = [s for s in qgs if s.get("controle_final")]
ctrl_found = sum(found(s["t"]) for s in ctrl)
m.update({"nQGSctrl": len(ctrl), "nQGSctrlFound": ctrl_found, "nQGSctrlRecall": f"{round(100 * ctrl_found / len(ctrl))}\\%"})

# ---- núcleo e avaliação de qualidade ----
QS = [f"Q{i}" for i in range(1, 7)]
qa = {e["key"]: e for q in ("QP1", "QP2", "QP3") for e in json.load(open(f"sintese/qa_{q}.json"))}
qa.update({e["key"]: e for e in json.load(open("sintese/qa_nucleo.json"))})
assert all(n["key"] in key2inc for n in nuc), "estudo do núcleo fora dos elegíveis"
assert all(qa.get(n["key"], {}).get("status") == "assessed" for n in nuc), "estudo do núcleo sem avaliação"
f2 = lambda x: f"{x:.2f}".replace(".", ",")
total = lambda e: sum(e[k] for k in QS)
m.update({"nCore": len(nuc), "nCoreQPone": sum(n["qp"] == "QP1" for n in nuc), "nCoreQPtwo": sum(n["qp"] == "QP2" for n in nuc),
          "nCoreQPthree": sum(n["qp"] == "QP3" for n in nuc), "nCorePre": sum(preprint(key2inc[n["key"]]) for n in nuc),
          "nCoreMean": f2(sum(total(qa[n["key"]]) for n in nuc) / len(nuc)),
          "nCoreArtifacts": sum(qa[n["key"]]["Q6"] == 1 for n in nuc),
          "nCoreVendor": sum(qa[n["key"]].get("vendor_affiliation") is True for n in nuc)})

with open("../secoes/numeros.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py -- não editar à mão\n")
    for k, v in m.items(): f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
for k, v in m.items(): print(k, v)

# ---- Tabela 1: cobertura das revisões existentes ----
DIMS = ["covers_cvm_platforms", "covers_orchestration", "covers_attestation_ops", "covers_gpu_accelerators", "covers_llm", "covers_perf_evidence", "covers_ops_lifecycle"]
SYM = {"full": "\\cF", "partial": "\\cP", "none": "\\cN"}
relmap = {e["n"]: e for e in rel}
LABEL = {1: "SoK: limitações da computação confidencial", 2: "Abstração de TEEs", 4: "SoK: Confidential Quartet",
         9: "SoK: escolhas de projeto de TEEs", 14: "SoK: uso de TEEs", 16: "SoK: TEEs com suporte de hardware",
         17: "Panorama da computação confidencial", 3: "Computação confidencial em CPU-GPU", 5: "Computação confidencial da borda à nuvem",
         6: "ML seguro em GPU", 7: "ML com computação confidencial", 10: "Execução confiável de redes neurais",
         15: "Computação segura com TEEs", 8: "Agentes e segredos", 13: "CPU e GPU confidenciais para LLMs",
         19: "Inferência privada de LLMs", 12: "SoK: TEEs para aceleradores~\\cite{wang2026analysis}", 11: "Inferência de LLMs em TEEs~\\cite{diaz2026security}"}
ORDER = [("Revisões não sistemáticas sobre plataformas de TEE", [1, 2, 4, 9, 14, 16, 17]),
         ("Revisões não sistemáticas sobre ML e aceleradores", [3, 5, 6, 7, 10, 15]),
         ("Revisões não sistemáticas sobre LLMs e agentes", [8, 13, 19]),
         ("Revisões sistemáticas", [12, 11])]
assert sorted(n for _, ns in ORDER for n in ns) == sorted(relmap), "revisão fora da tabela"
HEAD = ["CVMs e\\\\plataformas", "Orques-\\\\tração", "Atestação\\\\e segredos", "GPUs e\\\\aceleradores", "LLMs", "Dados de\\\\desempenho", "Ciclo de vida\\\\operacional"]
with open("../secoes/tab_relacionados_resumo.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py\n\\begin{table}[ht]\n\\centering\n\\caption{Quais temas desta revisão as " + str(len(rel)) + " revisões existentes cobrem. \\cF{} seção dedicada ao tema, \\cP{} menção breve, \\cN{} não aborda.}\\label{tab:relacionados}\n\\scriptsize\n\\setlength{\\tabcolsep}{2pt}\n\\renewcommand{\\arraystretch}{0.95}\n")
    f.write("\\begin{tabular}{@{}l*{7}{c}@{}}\n\\toprule\n\\textbf{Revisão} & " + " & ".join(f"\\shortstack{{{h}}}" for h in HEAD) + " \\\\\n")
    for title, ns in ORDER:
        f.write("\\midrule\n\\multicolumn{8}{@{}l}{\\textit{" + title + "}} \\\\\n")
        for n in ns:
            f.write(LABEL[n] + " & " + " & ".join(SYM[relmap[n][d]] for d in DIMS) + " \\\\\n")
    tot = [sum(e[d] == "full" for e in rel) for d in DIMS]
    f.write("\\midrule\n\\textbf{Revisões com seção dedicada (de " + str(len(rel)) + ")} & " + " & ".join(f"\\textbf{{{t}}}" for t in tot) + " \\\\\n")
    f.write("\\midrule\n\\textbf{Este trabalho} & \\cP & \\cF & \\cF & \\cF & \\cF & \\cP & \\cF \\\\\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

# ---- Tabela 3: duplicatas (rótulos curtos conferidos manualmente) ----
DUPS = {  # paperId removido -> (versão removida, versão mantida, justificativa)
    "0a8f32e7bab501fc35ecc8fde4944117fcb60306": ("COCOAEXPO (arXiv 2023)", "Parma (arXiv 2023)", "mesmo trabalho, renomeado"),
    "a5b16b00b215737a64170f53d07e3c163cd2a3ee": ("virtCCA (arXiv 2023)", "virtCCA (2023)", "registro repetido no índice"),
    "af2fe12d7fbe25e0413ac70fcbb2bb32784222c5": ("Confidential Container Groups (ACM Queue 2024)", "idem (CACM 2024)", "mesmo artigo, republicado na CACM"),
    "66af72df0d8e1462e60ee4ccb6705161cdcc8c85": ("Confidential VMs Explained (SIGMETRICS 2025)", "idem (POMACS 2024)", "resumo estendido do artigo"),
    "91b94ee6db334a0c45c3ed7018e23462cd71f32f": ("OTRO (arXiv 2026)", "OTRO (2026)", "registro repetido no índice"),
    "7e10e2c9ce766233c3dcd396abf19ddbdfc47da9": ("NestedSGX (arXiv 2024)", "The Road to Trust (NDSS 2025)", "versão preliminar, mesmo sistema"),
    "9a1dabaded798a7fd716bb4dec26ef9a5f7b6abb": ("sNVMe-oF (arXiv 2025)", "Hazel (2025)", "renomeado, 1º autor e subtítulo iguais"),
    "3f19d7c8047ef5ca1cf0ff004a14c13475d796fc": ("Ascend-CC (arXiv 2024)", "Guardain (IEEE S\\&P 2025)", "versão preliminar, resumo quase igual"),
    "8705558e33383a347d25174c5198f3c61eaff504": ("Confidential Prompting: Protecting User Prompts (arXiv 2024)", "Confidential Prompting: Privacy-preserving LLM Inference (2024)", "mesmo sistema, mantido o registro com resumo"),
    "5acc2e27da364c91447838a18f4da4fd245f0773": ("An Exploratory Study of Attestation Mechanisms (arXiv 2022)", "Attestation Mechanisms for TEEs Demystified (DAIS 2022)", "versão arXiv do artigo publicado"),
    "d9c6bc42308860d0906020f075922ddb5e5163aa": ("Towards Trust Proof for Secure CVMs (arXiv 2024)", "Towards Verifiable Trust Proof for CVMs (IEEE TNSE 2026)", "versão estendida em periódico"),
    "7b98cba7411311c2601a432634d81028dbdb0a9e": ("Characterizing Trust Boundary Vulnerabilities (arXiv 2025)", "idem (Proc. ACM Softw. Eng. 2025)", "versão arXiv do artigo publicado"),
    "12cfa4c9b756d41519a0ea7b08d3486113406ee3": ("CC on Heterogeneous Systems (arXiv 2024)", "CC on Heterogeneous CPU-GPU Systems (ACM CSUR 2024)", "versão arXiv do survey publicado"),
    "527d9e2dc30a1d7ad0b0021c188cb67652490f0c": ("SOTERIA (SAC 2023)", "PPML on Apache Spark (IEEE Access 2023)", "extensão em periódico"),
}
assert {d["removed"] for d in dups} == set(DUPS), "duplicata sem rótulo curado em DUPS"
STAGES = ["pré-triagem", "pós-triagem", "síntese"]
groups = ["\n".join(f"{rem} & {kept} & {why} \\\\" for rem, kept, why in (DUPS[d["removed"]] for d in dups if d["stage"] == st)) for st in STAGES if stage(st)]
cap = ", ".join(f"{st} ({stage(st)})" for st in STAGES[:-1]) + f" e {STAGES[-1]} ({stage(STAGES[-1])})"
with open("../secoes/tab_duplicatas.tex", "w") as f:
    f.write("\\begin{table}[ht]\n\\centering\n\\caption{Duplicatas removidas por etapa: " + cap + ". Mantida a revisada por pares ou a mais completa.}\\label{tab:duplicatas}\n\\scriptsize\n\\setlength{\\tabcolsep}{4pt}\n")
    f.write("\\begin{tabularx}{\\textwidth}{@{}>{\\raggedright\\arraybackslash}p{5.9cm}>{\\raggedright\\arraybackslash}p{4.2cm}>{\\raggedright\\arraybackslash}X@{}}\n\\toprule\nVersão removida & Versão mantida & Justificativa \\\\\n\\midrule\n")
    f.write("\n\\midrule\n".join(groups) + "\n\\bottomrule\n\\end{tabularx}\n\\end{table}\n")

# ---- Tabela 5: núcleo e avaliação de qualidade ----
sc = lambda x: {1: "1", 0.5: "\\textonehalf", 0: "0"}[x]
with open("../secoes/tab_nucleo.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py\n\\begin{table}[ht]\n\\centering\n\\caption{Os " + str(len(nuc)) + " estudos do núcleo e sua avaliação de qualidade no texto completo (0, \\textonehalf{} ou 1 por critério, total de 0 a 6).}\\label{tab:nucleo}\n\\scriptsize\n\\setlength{\\tabcolsep}{3pt}\n")
    f.write("\\begin{tabular}{@{}lllccccccc@{}}\n\\toprule\n\\textbf{QP} & \\textbf{Estudo} & \\textbf{Tipo de contribuição} & Q1 & Q2 & Q3 & Q4 & Q5 & Q6 & \\textbf{Total} \\\\\n")
    last = None
    for n in nuc:
        if n["qp"] != last: f.write("\\midrule\n")
        e = qa[n["key"]]
        f.write(f"{n['qp'] if n['qp'] != last else ''} & \\cite{{{n['key']}}} & {n['tipo']} & " + " & ".join(sc(e[k]) for k in QS)
                + f" & {f'{total(e):.1f}'.replace('.', ',').replace(',0', '')} \\\\\n")
        last = n["qp"]
    f.write("\\midrule\n\\multicolumn{3}{@{}l}{\\textbf{Média dos " + str(len(nuc)) + " avaliados}} & " + " & ".join(f2(sum(qa[n['key']][k] for n in nuc) / len(nuc)) for k in QS)
            + f" & \\textbf{{{m['nCoreMean']}}} \\\\\n\\bottomrule\n\\end{{tabular}}\n\\end{{table}}\n")
