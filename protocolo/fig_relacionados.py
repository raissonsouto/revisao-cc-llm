"""Gera figuras alternativas à Tabela 1 (cobertura das revisões) em ../figuras_alternativas/."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

OUT = "../figuras_alternativas"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.edgecolor": "#888888"})

rel = {e["n"]: e for e in json.load(open("related_coverage_final.json"))}
DIMS = ["covers_cvm_platforms", "covers_orchestration", "covers_attestation_ops", "covers_gpu_accelerators",
        "covers_llm", "covers_perf_evidence", "covers_ops_lifecycle"]
DLAB = ["CVMs e\nplataformas", "Orquestração", "Atestação e\nsegredos", "GPUs e\naceleradores", "LLMs",
        "Evidência de\ndesempenho", "Ciclo de vida\noperacional"]
LEVEL = {"none": 0, "partial": 1, "full": 2}
COL = {0: "#efefef", 1: "#84b9f3", 2: "#1b64be"}   # ordinal azul validado (scripts/validate_palette.js --ordinal)
SYM = {0: "", 1: "◐", 2: "●"}                      # redundância para impressão P&B
LAB = {1: "SoK: limitações de CC via TEE", 2: "Abstração de TEEs", 4: "SoK: Confidential Quartet",
       9: "SoK: escolhas de projeto de TEEs", 14: "SoK: uso de TEEs (223 estudos)", 16: "SoK: TEEs com suporte de HW",
       17: "Panorama da computação confidencial", 3: "CC em sistemas CPU-GPU", 5: "CC da borda à nuvem para ML",
       6: "ML seguro em GPU", 7: "ML com computação confidencial", 10: "Execução confiável de redes neurais",
       15: "Computação segura com TEEs", 8: "Agentes e segredos", 13: "CC heterogênea para LLMs",
       19: "Inferência privada de LLMs", 12: "Wang et al. (SoK, sist.)", 11: "Díaz et al. (sist.)"}
GROUPS = [("Plataformas de TEE", [1, 2, 4, 9, 14, 16, 17]), ("ML e aceleradores", [3, 5, 6, 7, 10, 15]),
          ("LLMs e agentes", [8, 13, 19]), ("Sistemáticas", [12, 11])]
THIS = [1, 2, 2, 2, 2, 1, 2]  # mesma avaliação da linha "Este trabalho" da Tabela 1
leg = [Patch(fc=COL[2], label="● seção dedicada"), Patch(fc=COL[1], label="◐ discussão breve"),
       Patch(fc=COL[0], ec="#bbbbbb", label="ausente")]

def cell(ax, x, y, v, bold=False):
    ax.add_patch(plt.Rectangle((x + 0.04, y + 0.06), 0.92, 0.88, fc=COL[v], ec="white", lw=1.5))
    ax.text(x + 0.5, y + 0.52, SYM[v], ha="center", va="center", fontsize=7,
            color="white" if v == 2 else "#1d1d1d")

# ---- A: matriz completa (uma linha por revisão) ----
rows = []
for g, ns in GROUPS:
    rows.append(("g", g, None))
    rows += [("r", LAB[n], [LEVEL[rel[n][d]] for d in DIMS]) for n in ns]
rows.append(("g", "", None)); rows.append(("t", "Este trabalho (sist., 266)", THIS))
fig, ax = plt.subplots(figsize=(6.3, 5.6))
for i, (k, lab, vals) in enumerate(rows):
    y = len(rows) - 1 - i
    if k == "g":
        ax.text(-0.15, y + 0.3, lab, ha="right", va="center", fontweight="bold", fontsize=7.5)
        continue
    ax.text(-0.15, y + 0.5, lab, ha="right", va="center", fontweight="bold" if k == "t" else "normal")
    for j, v in enumerate(vals): cell(ax, j, y, v)
for j, d in enumerate(DLAB): ax.text(j + 0.35, len(rows) - 0.4, d.replace("\n", " "), ha="left", va="bottom", fontsize=7, rotation=40, rotation_mode="anchor")
ax.add_patch(plt.Rectangle((6, -0.05), 1, len(rows) - 0.9, fill=False, ec="#c0392b", lw=1.2, ls="--"))
ax.set_xlim(-6.2, 8.6); ax.set_ylim(-0.3, len(rows) + 3.2); ax.axis("off")
ax.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.0, -0.06), ncol=3, frameon=False, fontsize=7)
fig.savefig(f"{OUT}/A_matriz.pdf", bbox_inches="tight"); fig.savefig(f"{OUT}/A_matriz.png", dpi=200, bbox_inches="tight")

# ---- B: barras empilhadas por dimensão (contagem das 18 revisões) ----
fig, ax = plt.subplots(figsize=(6.3, 2.6))
for j, d in enumerate(DIMS):
    c = [sum(LEVEL[e[d]] == v for e in rel.values()) for v in (2, 1, 0)]
    left = 0
    for v, n in zip((2, 1, 0), c):
        if n:
            ax.barh(j, n - 0.08, left=left, color=COL[v], height=0.62, ec="#bbbbbb" if v == 0 else COL[v], lw=0.5)
            ax.text(left + n / 2, j, str(n), ha="center", va="center", fontsize=7, color="white" if v == 2 else "#1d1d1d")
        left += n
    ax.text(18.6, j, "●" if THIS[j] == 2 else "◐", ha="center", va="center", fontsize=9, color=COL[THIS[j]])
ax.text(18.6, -0.9, "este\ntrabalho", ha="center", va="center", fontsize=6.5)
ax.set_yticks(range(7)); ax.set_yticklabels([d.replace("\n", " ") for d in DLAB]); ax.invert_yaxis()
ax.set_xlim(0, 19.3); ax.set_xticks([0, 6, 12, 18]); ax.set_xlabel("Revisões existentes (de 18)")
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.45, -0.25), ncol=3, frameon=False, fontsize=7)
fig.savefig(f"{OUT}/B_barras.pdf", bbox_inches="tight"); fig.savefig(f"{OUT}/B_barras.png", dpi=200, bbox_inches="tight")

# ---- C: grade LLMs x orquestração (a lacuna em uma imagem) ----
fig, ax = plt.subplots(figsize=(4.6, 3.6))
pos = {}
for n, e in rel.items():
    pos.setdefault((LEVEL[e["covers_orchestration"]], LEVEL[e["covers_llm"]]), []).append(n)
for x in range(3):
    for y in range(3):
        ax.add_patch(plt.Rectangle((x, y), 1, 1, fc="#fafafa" if (x, y) != (2, 2) else "#fdecea", ec="#dddddd"))
        ns = pos.get((x, y), [])
        lines = ["Díaz" if n == 11 else "Wang" if n == 12 else None for n in ns]
        named = [l for l in lines if l]
        txt = f"{len(ns)} revisões" if len(ns) != 1 else "1 revisão"
        if ns: ax.text(x + 0.5, y + 0.62, txt, ha="center", va="center", fontsize=8)
        if named: ax.text(x + 0.5, y + 0.35, "inclui " + ", ".join(named), ha="center", va="center", fontsize=6.5, style="italic")
ax.text(2.5, 2.5, "Este trabalho", ha="center", va="center", fontsize=8, fontweight="bold", color="#c0392b")
ticks = ["ausente", "breve", "seção dedicada"]
ax.set_xticks([0.5, 1.5, 2.5]); ax.set_xticklabels(ticks); ax.set_yticks([0.5, 1.5, 2.5]); ax.set_yticklabels(ticks)
ax.set_xlabel("Cobertura de orquestração"); ax.set_ylabel("Cobertura de LLMs")
ax.set_xlim(0, 3); ax.set_ylim(0, 3); ax.set_aspect("equal")
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
fig.savefig(f"{OUT}/C_lacuna.pdf", bbox_inches="tight"); fig.savefig(f"{OUT}/C_lacuna.png", dpi=200, bbox_inches="tight")
print("ok")
