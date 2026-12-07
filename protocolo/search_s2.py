"""Executa as strings (strings.py) no Semantic Scholar /paper/search/bulk e grava resultados brutos."""
import sys, json, time, datetime, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, ".")
from strings import STRINGS, REVIEWS, YEARS
UA = {"User-Agent": "lit-review-script"}
FIELDS = "title,year,publicationDate,venue,externalIds,authors,abstract,publicationTypes"
def to_s2(q):  # sintaxe S2: + (AND), | (OR); frases entre aspas e parênteses são preservados
    return q.replace(" AND ", " + ").replace(" OR ", " | ")
def get(url, tries=6):
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90))
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(10 * (i + 1)); continue
            raise
    raise RuntimeError("429 persistente")
meta = {"executed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "source": "Semantic Scholar Academic Graph API, /paper/search/bulk (título e resumo)", "years": YEARS, "counts": {}, "strings": {}}
for name, q in {**STRINGS, **REVIEWS}.items():
    sq, out, token, total = to_s2(q), [], None, None
    while True:
        u = "https://api.semanticscholar.org/graph/v1/paper/search/bulk?" + urllib.parse.urlencode(
            {"query": sq, "year": YEARS, "fields": FIELDS, **({"token": token} if token else {})})
        r = get(u); time.sleep(2)
        total = r.get("total", total); out += r.get("data", [])
        token = r.get("token")
        if not token: break
    with open(f"raw_{name}.jsonl", "w") as f:
        for p in out: f.write(json.dumps(p, ensure_ascii=False) + "\n")
    meta["counts"][name] = {"reported_total": total, "retrieved": len(out)}; meta["strings"][name] = {"canonical": q, "s2_syntax": sq}
    print(name, total, len(out))
json.dump(meta, open("search_meta.json", "w"), indent=2, ensure_ascii=False)
