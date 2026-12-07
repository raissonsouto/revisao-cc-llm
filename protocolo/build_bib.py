"""Monta ../references.bib com as entradas citadas em main.tex (e nas tabelas que ele inclui)."""
import re, json, sys
sys.path.insert(0, ".")
from gen_bib import entry, load
tex = open("../main.tex").read()
for f in re.findall(r"\\input\{([^}]*)\}", tex):
    tex += open(f"../{f}.tex").read()
cited = set(k.strip() for grp in re.findall(r"\\cite[pt]?\{([^}]*)\}", tex) for k in grp.split(","))
# entradas fora do corpus (fundamentação, revisões relacionadas, reprodução do autor)
static = {re.match(r"@\w+\{([^,]+),", e).group(1): e.strip()
          for e in re.split(r"\n(?=@)", open("../foundation.bib").read() + "\n" + open("related.bib").read())
          if re.match(r"@\w+\{([^,]+),", e)}
keys = json.load(open("bibkeys.json")); inv = {v: k for k, v in keys.items()}
recs = load([f"raw_{s}.jsonl" for s in ("S1", "S2", "S3", "S4", "R")])
# autores ausentes no índice, conferidos no PDF
AUTHOR_FIX = {"ramcharan2025container": "Harold Ramcharan"}
# nomes compostos/acentos corrompidos nos metadados, conferidos manualmente
NAME_FIX = {"Antonio Martínez Ibarra": "Martínez Ibarra, Antonio", "Aurora Gonzáalez Vidal": "González Vidal, Aurora",
            "Antonio Fernando Skarmeta Góomez": "Skarmeta Gómez, Antonio Fernando", "Li-qin Tian": "{Li-qin} Tian"}
def fix_names(e):
    for a, b in NAME_FIX.items(): e = e.replace(a, b)
    return e
out, missing = [], []
for k in sorted(cited):
    if k in static: out.append(static[k])
    elif k in inv: out.append(fix_names(entry(recs[inv[k]], key=k)[1]).replace("{{Desconhecido}}", "{" + AUTHOR_FIX.get(k, "{Desconhecido}") + "}").strip())
    else: missing.append(k)
assert not missing, f"citações sem entrada: {missing}"
open("../references.bib", "w").write("\n\n".join(out) + "\n")
print("referências:", len(out))
