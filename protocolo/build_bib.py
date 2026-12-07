"""Monta ../references.bib (versão completa: main_completo.tex + secoes/) e ../references_curta.bib (só as entradas citadas em main.tex)."""
import re, json, glob, sys
sys.path.insert(0, ".")
from gen_bib import entry, load
tex = open("../main_completo.tex").read() + "".join(open(f).read() for f in glob.glob("../secoes/*.tex"))
cited = set(k.strip() for grp in re.findall(r"\\cite[pt]?\{([^}]*)\}", tex) for k in grp.split(","))
static = open("../foundation.bib").read() + "\n" + open("related.bib").read()
have = set(re.findall(r"@\w+\{([^,]+),", static))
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
out, missing = [static], []
for k in sorted(cited - have):
    if k in inv: out.append(fix_names(entry(recs[inv[k]], key=k)[1]).replace("{{Desconhecido}}", "{" + AUTHOR_FIX.get(k, "{Desconhecido}") + "}"))
    else: missing.append(k)
open("../references.bib", "w").write("\n".join(out))
print("cited", len(cited), "static", len(cited & have), "corpus", len(cited - have) - len(missing), "MISSING", missing)

# versão curta: filtra references.bib pelas chaves citadas em main.tex (e nas tabelas que ele inclui)
short_tex = open("../main.tex").read()
for inc_f in re.findall(r"\\input\{([^}]*)\}", short_tex):
    short_tex += open(f"../{inc_f}.tex").read()
short = set(k.strip() for grp in re.findall(r"\\cite[pt]?\{([^}]*)\}", short_tex) for k in grp.split(","))
ents = {re.match(r"@\w+\{([^,]+),", e).group(1): e for e in re.split(r"\n(?=@)", "\n".join(out)) if re.match(r"@\w+\{([^,]+),", e)}
assert short <= set(ents), sorted(short - set(ents))
open("../references_curta.bib", "w").write("\n".join(ents[k].strip() + "\n" for k in sorted(short)))
print("versão curta:", len(short), "referências")
