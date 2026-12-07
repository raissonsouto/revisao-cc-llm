"""Gera ../secoes/numeros.tex (macros com todas as contagens) e ../secoes/tab_duplicatas.tex a partir dos dados."""
import csv, json, collections, datetime
C = collections.Counter
meta = json.load(open("search_meta.json"))
rows = list(csv.DictReader(open("screening_final.csv")))
inc = [r for r in rows if r["final"] == "INCLUIR"]
dups = json.load(open("duplicates_versions.json"))
raw = sum(v["retrieved"] for k, v in meta["counts"].items() if k != "R")
uniq = len(set(json.loads(l)["paperId"] for s in ("S1", "S2", "S3", "S4") for l in open(f"raw_{s}.jsonl")))
pre = [d for d in dups if d["stage"] == "pré-triagem"]; post = [d for d in dups if d["stage"] == "pós-triagem"]; synth = [d for d in dups if d["stage"] == "síntese"]
r1 = C(r["r1"] for r in rows)
import glob
r1o = C(d["decision"] for fn in glob.glob("triagem/decisoes_lote*.json") for d in json.load(open(fn)))  # decisões originais da 1ª passada
stage2 = [r for r in rows if r["r2"]]
t3 = json.load(open("triagem/terceiro_julgamento.json"))
excl = C(r["final_criterion"] for r in rows if r["final"] == "EXCLUIR")
def preprint(r):
    v = (r["venue"] or "").lower()
    return v in ("", "arxiv.org", "arxiv") or "cryptology eprint" in v or "preprints" in v
op = [r for r in inc if r["operational_core"] == "true"]
qgs = json.load(open("seeds.json"))
samp_path = "triagem/r2_decisoes_amostra_excluidos.json"
try:
    samp = json.load(open(samp_path)); samp_inc = sum(d["decision"] in ("INCLUIR", "INCERTO") for d in samp)
except FileNotFoundError:
    samp, samp_inc = [], 0
both_inc = sum(1 for r in stage2 if r["r1"] == "INCLUIR" and r["r2"] == "INCLUIR")
r1inc = sum(1 for r in stage2 if r["r1"] == "INCLUIR")
m = {
 "nSearchDate": datetime.datetime.fromisoformat(meta["executed_at"]).strftime("%d/%m/%Y"),
 "nSone": meta["counts"]["S1"]["retrieved"], "nStwo": meta["counts"]["S2"]["retrieved"],
 "nSthree": meta["counts"]["S3"]["retrieved"], "nSfour": meta["counts"]["S4"]["retrieved"], "nR": meta["counts"]["R"]["retrieved"],
 "nRaw": raw, "nDupSame": raw - uniq, "nUnique": uniq, "nDupPre": len(pre), "nDupPost": len(post), "nDupVersions": len(dups),
 "nScreened": len(rows), "nRoneExcl": r1o["EXCLUIR"], "nRoneSec": r1o["SEC"], "nRoneInc": r1o["INCLUIR"], "nRoneUnc": r1o["INCERTO"],
 "nRoneIncUnc": r1o["INCLUIR"] + r1o["INCERTO"],
 "nDupPostIncl": (r1o["INCLUIR"] + r1o["INCERTO"]) - len(stage2), "nDupPostSec": len(post) - ((r1o["INCLUIR"] + r1o["INCERTO"]) - len(stage2)), "nStageTwoOut": len(stage2) - len(inc) - len(synth) - sum(r["note"].startswith("[extração]") for r in rows), "nExtrExcl": sum(r["note"].startswith("[extração]") for r in rows), "nDupSynth": len(synth),
 "nStageTwo": len(stage2), "nAgreeInc": both_inc, "nRoneIncTotal": r1inc,
 "nRtwoResolved": sum(1 for r in stage2 if r["r1"] == "INCERTO" and r["r2"] in ("INCLUIR", "EXCLUIR", "SEC")),
 "nThird": len(t3), "nThirdInc": sum(d["decision"] == "INCLUIR" for d in t3),
 "nExcluded": sum(1 for r in rows if r["final"] == "EXCLUIR"), "nSecondary": sum(1 for r in rows if r["final"] == "SEC"),
 "nIncluded": len(inc), "nPreprint": sum(preprint(r) for r in inc), "nPeer": len(inc) - sum(preprint(r) for r in inc),
 "nOpCore": len(op), "nNewHw": sum(r["new_hw"] == "true" for r in inc), "nNoAbstract": sum(r["has_abstract"] == "no" for r in inc),
 "nHwReal": sum(r["evaluation"] == "hardware-real" for r in inc), "nEvalNI": sum(r["evaluation"] == "nao-informado" for r in inc),
 "nEmul": sum(r["evaluation"] == "emulacao" for r in inc),
 "nQPone": sum("QP1" in r["qp"] for r in inc), "nQPtwo": sum("QP2" in r["qp"] for r in inc), "nQPthree": sum("QP3" in r["qp"] for r in inc),
 "nOpQPone": sum("QP1" in r["qp"] for r in op), "nOpQPtwo": sum("QP2" in r["qp"] for r in op), "nOpQPthree": sum("QP3" in r["qp"] for r in op),
 "nQGS": len(qgs), "nQGSfound": 18, "nQGSrecall": "90\\%",
 "nSampExcl": len(samp), "nSampExclInc": samp_inc, "nExclPool": r1["EXCLUIR"],
}
for k in ("CE1", "CE2", "CE3", "CE4", "CE5", "CE6", "CI1", "CI4"): m["nExcl" + k.replace("1","one").replace("2","two").replace("3","three").replace("4","four").replace("5","five").replace("6","six")] = excl.get(k, 0)
m["nRel"] = 18
tee_all = C(t for r in inc for t in r["tee"].split(";") if t)
m["nTeeSEV"], m["nTeeSGX"], m["nTeeTDX"] = tee_all["SEV-SNP"], tee_all["SGX"], tee_all["TDX"]
m["nYearFirst"] = sum(r["year"] == "2022" for r in inc); m["nYearLast"] = sum(r["year"] == "2026" for r in inc)
m["nPreLast"] = sum(r["year"] == "2026" and preprint(r) for r in inc)
m["nGpuCC"] = sum("NVIDIA-CC" in r["tee"].split(";") for r in inc)
acc = [r for r in inc if "Accel-outro" in r["tee"].split(";")]
m["nAccelOther"] = len(acc); m["nAccelOtherProto"] = sum(r["evaluation"] == "emulacao" or r["new_hw"] == "true" for r in acc)
cca = [r for r in inc if "CCA" in r["tee"].split(";")]
m["nCCA"] = len(cca); m["nCCAhw"] = sum(r["evaluation"] == "hardware-real" for r in cca)
with open("../secoes/numeros.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py -- não editar à mão\n")
    for k, v in m.items(): f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
# tabela de duplicatas: rótulos curtos conferidos manualmente (evita truncar títulos, veículos e justificativas)
DUPS = {  # removed paperId -> (versão removida, versão mantida, justificativa)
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
STAGES = [("pré-triagem", "pré-triagem"), ("pós-triagem", "pós-triagem"), ("síntese", "síntese")]
groups = []
for st, _ in STAGES:
    g = [DUPS[d["removed"]] for d in dups if d["stage"] == st]
    if g: groups.append("\n".join(f"{rem} & {kept} & {why} \\\\" for rem, kept, why in g))
cap_groups = ", ".join(f"{lab} ({sum(d['stage'] == st for d in dups)})" for st, lab in STAGES[:-1]) + f" e {STAGES[-1][1]} ({sum(d['stage'] == STAGES[-1][0] for d in dups)})"
with open("../secoes/tab_duplicatas.tex", "w") as f:
    f.write("\\begin{table}[ht]\n\\centering\n\\caption{Duplicatas removidas por etapa: " + cap_groups + ". Mantida a revisada por pares ou a mais completa.}\\label{tab:duplicatas}\n\\scriptsize\n\\setlength{\\tabcolsep}{4pt}\n")
    f.write("\\begin{tabularx}{\\textwidth}{@{}>{\\raggedright\\arraybackslash}p{5.9cm}>{\\raggedright\\arraybackslash}p{4.2cm}>{\\raggedright\\arraybackslash}X@{}}\n\\toprule\nVersão removida & Versão mantida & Justificativa \\\\\n\\midrule\n")
    f.write("\n\\midrule\n".join(groups) + "\n\\bottomrule\n\\end{tabularx}\n\\end{table}\n")
for k, v in m.items(): print(k, v)

# ---- figuras e tabela do mapeamento ----
years = sorted(set(r["year"] for r in inc))
peer_y = {y: sum(1 for r in inc if r["year"] == y and not preprint(r)) for y in years}
pre_y = {y: sum(1 for r in inc if r["year"] == y and preprint(r)) for y in years}
TEE_LABEL = {"SEV-SNP": "AMD SEV", "TDX": "TDX", "SGX": "SGX", "CCA": "Arm CCA", "NVIDIA-CC": "GPU NVIDIA CC", "Accel-outro": "Outro acelerador", "TrustZone": "TrustZone", "Generico": "Não específico"}
tee_c = C(t for r in inc for t in r["tee"].split(";") if t)
order = [t for t, _ in tee_c.most_common()]
with open("../secoes/fig_mapa.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py\n\\begin{figure}[ht]\n\\centering\n\\begin{tikzpicture}\n")
    f.write("\\begin{axis}[ybar stacked, width=0.47\\textwidth, height=5cm, bar width=9pt, symbolic x coords={%s}, xtick=data, ymin=0, ylabel={Estudos}, legend style={font=\\scriptsize, at={(0.02,0.98)}, anchor=north west}, tick label style={font=\\scriptsize}, label style={font=\\scriptsize}, title={\\scriptsize (a) Estudos por ano}]\n" % ",".join(years))
    f.write("\\addplot[fill=black!55] coordinates {%s};\n" % " ".join(f"({y},{peer_y[y]})" for y in years))
    f.write("\\addplot[fill=black!15] coordinates {%s};\n" % " ".join(f"({y},{pre_y[y]})" for y in years))
    f.write("\\legend{Revisado por pares, Preprint}\n\\end{axis}\n\\end{tikzpicture}\\hfill\n\\begin{tikzpicture}\n")
    f.write("\\begin{axis}[xbar, width=0.47\\textwidth, height=5cm, bar width=6pt, symbolic y coords={%s}, ytick=data, xmin=0, xlabel={Estudos}, y dir=reverse, tick label style={font=\\scriptsize}, label style={font=\\scriptsize}, nodes near coords, nodes near coords style={font=\\tiny}, title={\\scriptsize (b) Tecnologia de TEE}, enlarge y limits=0.08]\n" % ",".join(TEE_LABEL[t] for t in order))
    f.write("\\addplot[fill=black!40] coordinates {%s};\n" % " ".join(f"({tee_c[t]},{TEE_LABEL[t]})" for t in order))
    f.write("\\end{axis}\n\\end{tikzpicture}\n\\caption{Mapeamento dos %d estudos primários. Em (b), um estudo pode usar mais de uma tecnologia.}\\label{fig:mapa}\n\\end{figure}\n" % len(inc))
CONTRIB = {"sistema": "Sistema/arquitetura", "caracterizacao": "Caracterização empírica", "protocolo-formal": "Protocolo/análise formal", "relato": "Relato/estudo de caso", "estudo-empirico": "Estudo empírico (práticas/vulnerab.)"}
with open("../secoes/tab_mapa.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py\n\\begin{table}[ht]\n\\centering\n\\caption{Perfil do corpus por questão de pesquisa (um estudo pode responder a mais de uma QP).}\\label{tab:mapa}\n\\footnotesize\n\\begin{tabular}{@{}lrrrr@{}}\n\\toprule\n & QP1 & QP2 & QP3 & Corpus \\\\\n\\midrule\n")
    groups = {q: [r for r in inc if q in r["qp"].split(";")] for q in ("QP1", "QP2", "QP3")}; groups["Corpus"] = inc
    pct = lambda n, d: f"{100*n/d:.0f}\\%" if d else "--"
    f.write("Estudos & " + " & ".join(str(len(g)) for g in groups.values()) + " \\\\\n")
    f.write("Contribuição operacional & " + " & ".join(pct(sum(r['operational_core']=='true' for r in g), len(g)) for g in groups.values()) + " \\\\\n")
    f.write("Preprint & " + " & ".join(pct(sum(preprint(r) for r in g), len(g)) for g in groups.values()) + " \\\\\n")
    f.write("Avaliação em hardware real & " + " & ".join(pct(sum(r['evaluation']=='hardware-real' for r in g), len(g)) for g in groups.values()) + " \\\\\n")
    f.write("Avaliação em emulação & " + " & ".join(pct(sum(r['evaluation']=='emulacao' for r in g), len(g)) for g in groups.values()) + " \\\\\n")
    f.write("Avaliação não informada no resumo & " + " & ".join(pct(sum(r['evaluation']=='nao-informado' for r in g), len(g)) for g in groups.values()) + " \\\\\n")
    f.write("Exige hardware inexistente & " + " & ".join(pct(sum(r['new_hw']=='true' for r in g), len(g)) for g in groups.values()) + " \\\\\n\\midrule\n")
    for k, lab in CONTRIB.items():
        f.write(lab + " & " + " & ".join(pct(sum(r['contribution']==k for r in g), len(g)) for g in groups.values()) + " \\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n\\end{table}\n")

# ---- avaliação de qualidade (amostra em texto completo) ----
import os
inc_keys = {json.load(open("bibkeys.json"))[r["paperId"]] for r in inc}
qa = {q: json.load(open(f"sintese/qa_{q}.json")) for q in ("QP1", "QP2", "QP3") if os.path.exists(f"sintese/qa_{q}.json")}
if len(qa) == 3:
    QS = [f"Q{i}" for i in range(1, 7)]
    drawn = [(q, e) for q, es in qa.items() for e in es]
    in_corpus = [(q, e) for q, e in drawn if e["key"] in inc_keys]
    assessed = [(q, e) for q, e in in_corpus if e["status"] == "assessed"]
    inacc = [(q, e) for q, e in in_corpus if e["status"] != "assessed"]
    mean = {k: sum(e[k] for _, e in assessed) / len(assessed) for k in QS}
    tot = [sum(e[k] for k in QS) for _, e in assessed]
    fmt = lambda x: f"{x:.2f}".replace(".", ",")
    qm = {"nQaDrawn": len(drawn), "nQaOut": len(drawn) - len(in_corpus), "nQaInCorpus": len(in_corpus),
          "nQaAssessed": len(assessed), "nQaInacc": len(inacc),
          "nQaPeer": sum(e["peer_reviewed"] is True for _, e in assessed),
          "nQaVendor": sum(e["vendor_affiliation"] is True for _, e in assessed),
          "nQaMean": fmt(sum(tot) / len(tot)), "nQaMin": fmt(min(tot)).replace(",00", ""), "nQaMax": fmt(max(tot)).replace(",00", ""),
          "nQaArtifacts": sum(e["Q6"] == 1 for _, e in assessed), "nQaReproFull": sum(e["Q3"] == 1 for _, e in assessed)}
    for q in ("QP1", "QP2", "QP3"):
        sfx = {"QP1": "one", "QP2": "two", "QP3": "three"}[q]
        qm["nQaAssessed" + sfx] = sum(1 for qq, _ in assessed if qq == q)
        qm["nQaInacc" + sfx] = sum(1 for qq, _ in inacc if qq == q)
    for k in QS: qm["nQaMean" + k.replace("Q", "Q").replace("1", "one").replace("2", "two").replace("3", "three").replace("4", "four").replace("5", "five").replace("6", "six")] = fmt(mean[k])
    with open("../secoes/numeros.tex", "a") as f:
        f.write("% avaliação de qualidade\n")
        for k, v in qm.items(): f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
    sc = lambda x: {1: "1", 0.5: "\\textonehalf", 0: "0"}[x]
    yn = lambda b: "S" if b is True else ("N" if b is False else "?")
    with open("../secoes/tab_qa.tex", "w") as f:
        f.write("% Gerado por protocolo/stats.py\n\\begin{table}[ht]\n\\centering\n\\caption{Avaliação de qualidade da amostra aleatória lida em texto completo (0, \\textonehalf{} ou 1 por critério). RP: revisado por pares; AF: autor afiliado a fabricante de hardware ou provedor de nuvem.}\\label{tab:qa}\n\\scriptsize\n")
        f.write("\\begin{tabular}{@{}llccccccrcc@{}}\n\\toprule\nQP & Estudo & Q1 & Q2 & Q3 & Q4 & Q5 & Q6 & Total & RP & AF \\\\\n\\midrule\n")
        last = None
        for q, e in sorted(assessed, key=lambda t: (t[0], -sum(t[1][k] for k in QS), t[1]["key"])):
            if last and q != last: f.write("\\midrule\n")
            last = q
            f.write(f"{q} & \\cite{{{e['key']}}} & " + " & ".join(sc(e[k]) for k in QS) + f" & {f'{sum(e[k] for k in QS):.1f}'.replace('.', ',').replace(',0', '')} & {yn(e['peer_reviewed'])} & {yn(e['vendor_affiliation'])} \\\\\n")
        f.write("\\midrule\n\\multicolumn{2}{@{}l}{Média} & " + " & ".join(fmt(mean[k]) for k in QS) + f" & {qm['nQaMean']} & {qm['nQaPeer']}/{len(assessed)} & {qm['nQaVendor']}/{len(assessed)} \\\\\n")
        f.write("\\bottomrule\n\\end{tabular}\n\\end{table}\n")
    for k, v in qm.items(): print(k, v)
    print("inacessíveis:", [(q, e["key"]) for q, e in inacc])

# ---- temas da síntese por QP ----
SHORT = {
 "QP1": ["Modelos de implantação e orquestração", "Arquitetura de contêineres confidenciais", "Provisionamento atestado e monitoramento",
         "\\emph{Serverless} e \\emph{cold start}", "Ciclo de vida de CVMs (elasticidade, migração)", "E/S, rede e armazenamento",
         "Caracterização de desempenho de CVMs", "Cargas de IA/LLM em TEEs de CPU e GPU"],
 "QP2": ["\\emph{Attestation} de CVMs, vTPM e nuvem pública", "\\emph{Attestation} em tempo de execução", "TLS atestado e identidade de \\emph{workload}",
         "Liberação de segredos e KMS", "\\emph{Attestation} em contêineres, K8s e \\emph{serverless}", "Verificação heterogênea e descentralizada",
         "Builds atestáveis e valores de referência", "\\emph{Attestation} em IA/LLM e GPUs"],
 "QP3": ["Caracterização de GPUs confidenciais", "Otimizações de \\emph{serving} em GPU", "Inferência em TEEs de CPU",
         "Treinamento e ML distribuído", "Integridade e \\emph{attestation} de LLMs", "RAG, agentes e \\emph{pipelines}", "Plataformas e orquestração para IA"],
}
key2row = {json.load(open("bibkeys.json"))[r["paperId"]]: r for r in inc}
with open("../secoes/tab_temas.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py\n\\begin{table}[ht]\n\\centering\n\\caption{Temas da síntese por QP (estudos operacionais). $n$: estudos no tema (um estudo pode estar em mais de um tema); HW: avaliados em hardware real segundo o resumo.}\\label{tab:temas}\n\\scriptsize\n")
    f.write("\\begin{tabular}{@{}lrr@{\\hspace{4mm}}lrr@{}}\n\\toprule\nTema & $n$ & HW & Tema & $n$ & HW \\\\\n\\midrule\n")
    cells = []
    for q in ("QP1", "QP2", "QP3"):
        th = json.load(open(f"sintese/{q}_sintese.json"))["themes"]
        assert len(th) == len(SHORT[q]), q
        cells.append([f"\\multicolumn{{3}}{{@{{}}l}}{{\\textbf{{{q}}}}}"])
        for name, t in zip(SHORT[q], th):
            ks = [k for k in t["keys"] if k in key2row]
            cells[-1].append(f"{name} & {len(ks)} & {sum(key2row[k]['evaluation']=='hardware-real' for k in ks)}")
    left = cells[0] + cells[2]; right = cells[1]
    right += [" & & "] * (len(left) - len(right))
    for a, b in zip(left, right): f.write(f"{a} & {b} \\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n\\end{table}\n")

# ---- versão curta: cobertura das revisões por grupo e qualidade por QP ----
rel = json.load(open("related_coverage_final.json"))
DIMS = ["covers_cvm_platforms", "covers_orchestration", "covers_attestation_ops", "covers_gpu_accelerators", "covers_llm", "covers_perf_evidence", "covers_ops_lifecycle"]
GROUP = {1: "P", 2: "P", 4: "P", 9: "P", 14: "P", 16: "P", 17: "P", 3: "M", 5: "M", 6: "M", 7: "M", 10: "M", 15: "M", 13: "L", 8: "L", 19: "L", 11: "diaz2026security", 12: "wang2026analysis"}
assert {e["n"] for e in rel} == set(GROUP), "revisão sem grupo"
SYM = {"full": "\\cF", "partial": "\\cP", "none": "\\cN"}
relmap = {e["n"]: e for e in rel}
SHORT = {1: "SoK: limitações da computação confidencial", 2: "Abstração de TEEs", 4: "SoK: Confidential Quartet",
         9: "SoK: escolhas de projeto de TEEs", 14: "SoK: uso de TEEs", 16: "SoK: TEEs com suporte de hardware",
         17: "Panorama da computação confidencial", 3: "Computação confidencial em CPU-GPU", 5: "Computação confidencial da borda à nuvem",
         6: "ML seguro em GPU", 7: "ML com computação confidencial", 10: "Execução confiável de redes neurais",
         15: "Computação segura com TEEs", 8: "Agentes e segredos", 13: "CPU e GPU confidenciais para LLMs",
         19: "Inferência privada de LLMs", 12: "SoK: TEEs para aceleradores~\\cite{wang2026analysis}", 11: "Inferência de LLMs em TEEs~\\cite{diaz2026security}"}
ORDER = [("Revisões não sistemáticas sobre plataformas de TEE", [1, 2, 4, 9, 14, 16, 17]),
         ("Revisões não sistemáticas sobre ML e aceleradores", [3, 5, 6, 7, 10, 15]),
         ("Revisões não sistemáticas sobre LLMs e agentes", [8, 13, 19]),
         ("Revisões sistemáticas", [12, 11])]
assert sorted(n for _, ns in ORDER for n in ns) == sorted(GROUP), "revisão fora da tabela"
HEAD = ["CVMs e\\\\plataformas", "Orques-\\\\tração", "Atestação\\\\e segredos", "GPUs e\\\\aceleradores", "LLMs", "Dados de\\\\desempenho", "Ciclo de vida\\\\operacional"]
with open("../secoes/tab_relacionados_resumo.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py\n\\begin{table}[ht]\n\\centering\n\\caption{Quais temas desta revisão as " + str(len(rel)) + " revisões existentes cobrem. \\cF{} seção dedicada ao tema, \\cP{} menção breve, \\cN{} não aborda.}\\label{tab:relacionados}\n\\scriptsize\n\\setlength{\\tabcolsep}{2pt}\n\\renewcommand{\\arraystretch}{0.95}\n")
    f.write("\\begin{tabular}{@{}l*{7}{c}@{}}\n\\toprule\n\\textbf{Revisão} & " + " & ".join(f"\\shortstack{{{h}}}" for h in HEAD) + " \\\\\n")
    for title, ns in ORDER:
        f.write("\\midrule\n\\multicolumn{8}{@{}l}{\\textit{" + title + "}} \\\\\n")
        for n in ns:
            f.write(SHORT[n] + " & " + " & ".join(SYM[relmap[n][d]] for d in DIMS) + " \\\\\n")
    tot = [sum(e[d] == "full" for e in rel) for d in DIMS]
    f.write("\\midrule\n\\textbf{Revisões com seção dedicada (de " + str(len(rel)) + ")} & " + " & ".join(f"\\textbf{{{t}}}" for t in tot) + " \\\\\n")
    f.write("\\midrule\n\\textbf{Este trabalho} & \\cP & \\cF & \\cF & \\cF & \\cF & \\cP & \\cF \\\\\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")
if len(qa) == 3:
    with open("../secoes/tab_qa_resumo.tex", "w") as f:
        f.write("% Gerado por protocolo/stats.py\n\\begin{table}[ht]\n\\centering\n\\caption{Avaliação de qualidade da amostra lida em texto completo: média por critério (0 a 1) e total (0 a 6).}\\label{tab:qa}\n\\scriptsize\n")
        f.write("\\begin{tabular}{@{}lccccccccc@{}}\n\\toprule\nQP & Lidos & Inacess. & Q1 & Q2 & Q3 & Q4 & Q5 & Q6 & Total \\\\\n\\midrule\n")
        for q in ("QP1", "QP2", "QP3", None):
            a = [e for qq, e in assessed if q in (None, qq)]; n_in = sum(1 for qq, _ in inacc if q in (None, qq))
            f.write(f"{q or 'Todas'} & {len(a)} & {n_in} & " + " & ".join(fmt(sum(e[k] for e in a) / len(a)) for k in QS) + f" & {fmt(sum(sum(e[k] for k in QS) for e in a) / len(a))} \\\\\n" + ("\\midrule\n" if q == "QP3" else ""))
        f.write("\\bottomrule\n\\end{tabular}\n\\end{table}\n")

# ---- versão curta: conjunto de controle final e núcleo analisado em profundidade ----
import re, difflib
_norm = lambda s: re.sub(r"[^a-z0-9 ]", "", (s or "").lower())
_hits = set(_norm(json.loads(l)["title"]) for s in ("S1", "S2", "S3", "S4", "R") for l in open(f"raw_{s}.jsonl"))
def _found(t):  # mesma regra de recall.py
    t = _norm(t); core = re.sub(r"^sok ", "", t)
    return any(k.startswith(t[:45]) or core[:40] in k or difflib.SequenceMatcher(None, t, k).ratio() > 0.85 for k in _hits)
ctrl = [s for s in qgs if s.get("controle_final")]
ctrl_found = sum(_found(s["t"]) for s in ctrl)
nuc = json.load(open("nucleo.json"))["estudos"]
qa_all = {e["key"]: e for q in ("QP1", "QP2", "QP3") for e in json.load(open(f"sintese/qa_{q}.json"))}
qa_all.update({e["key"]: e for e in json.load(open("sintese/qa_nucleo.json"))})
assert all(n["key"] in inc_keys for n in nuc), "estudo do núcleo fora dos elegíveis"
QS = [f"Q{i}" for i in range(1, 7)]
done = [n for n in nuc if qa_all.get(n["key"], {}).get("status") == "assessed"]
tot_n = [sum(qa_all[n["key"]][k] for k in QS) for n in done]
f2 = lambda x: f"{x:.2f}".replace(".", ",")
key2inc = {json.load(open("bibkeys.json"))[r["paperId"]]: r for r in inc}
cm = {"nQGSctrl": len(ctrl), "nQGSctrlFound": ctrl_found, "nQGSctrlRecall": f"{round(100 * ctrl_found / len(ctrl))}\\%",
      "nQGSprop": sum(s.get("origem") == "proposta" for s in qgs),
      "nCore": len(nuc), "nCoreQPone": sum(n["qp"] == "QP1" for n in nuc), "nCoreQPtwo": sum(n["qp"] == "QP2" for n in nuc),
      "nCoreQPthree": sum(n["qp"] == "QP3" for n in nuc), "nCorePre": sum(preprint(key2inc[n["key"]]) for n in nuc),
      "nCoreAssessed": len(done), "nCorePending": len(nuc) - len(done), "nCoreMean": f2(sum(tot_n) / len(tot_n)),
      "nCoreArtifacts": sum(qa_all[n["key"]]["Q6"] == 1 for n in done),
      "nCoreVendor": sum(qa_all[n["key"]].get("vendor_affiliation") is True for n in done),
      "nCoreNoThreat": sum(qa_all[n["key"]]["Q2"] == 0 for n in done),
      "nNotCore": len(inc) - len(nuc), "nTriExcl": sum(r["final"] == "EXCLUIR" for r in rows) - m["nExtrExcl"]}
for k in QS: cm["nCoreMean" + {"1": "Qone", "2": "Qtwo", "3": "Qthree", "4": "Qfour", "5": "Qfive", "6": "Qsix"}[k[1]]] = f2(sum(qa_all[n["key"]][k] for n in done) / len(done))
# o fluxo da versão curta precisa fechar: triados - excluídos - secundários - duplicatas - síntese - extração = elegíveis
assert m["nScreened"] - cm["nTriExcl"] - m["nSecondary"] - m["nDupPost"] - m["nDupSynth"] - m["nExtrExcl"] == len(inc), "fluxo da triagem não fecha"
with open("../secoes/numeros.tex", "a") as f:
    f.write("% versão curta: conjunto de controle final e núcleo\n")
    for k, v in cm.items(): f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
sc = lambda x: {1: "1", 0.5: "\\textonehalf", 0: "0"}[x]
with open("../secoes/tab_nucleo.tex", "w") as f:
    f.write("% Gerado por protocolo/stats.py\n\\begin{table}[ht]\n\\centering\n\\caption{Os " + str(len(nuc)) + " estudos do núcleo e sua avaliação de qualidade no texto completo (0, \\textonehalf{} ou 1 por critério, total de 0 a 6).}\\label{tab:nucleo}\n\\scriptsize\n\\setlength{\\tabcolsep}{3pt}\n")
    f.write("\\begin{tabular}{@{}lllccccccc@{}}\n\\toprule\n\\textbf{QP} & \\textbf{Estudo} & \\textbf{Tipo de contribuição} & Q1 & Q2 & Q3 & Q4 & Q5 & Q6 & \\textbf{Total} \\\\\n")
    last = None
    for n in nuc:
        if n["qp"] != last: f.write("\\midrule\n")
        e = qa_all.get(n["key"], {})
        lab = n["qp"] if n["qp"] != last else ""
        last = n["qp"]
        cells = (" & ".join(sc(e[k]) for k in QS) + f" & {f'{sum(e[k] for k in QS):.1f}'.replace('.', ',').replace(',0', '')}") if e.get("status") == "assessed" else "\\multicolumn{7}{c}{\\textit{texto completo pendente}}"
        f.write(f"{lab} & \\cite{{{n['key']}}} & {n['tipo']} & {cells} \\\\\n")
    f.write("\\midrule\n\\multicolumn{3}{@{}l}{\\textbf{Média dos " + str(len(done)) + " avaliados}} & " + " & ".join(f2(sum(qa_all[n['key']][k] for n in done) / len(done)) for k in QS) + f" & \\textbf{{{cm['nCoreMean']}}} \\\\\n\\bottomrule\n\\end{{tabular}}\n\\end{{table}}\n")
for k, v in cm.items(): print(k, v)
