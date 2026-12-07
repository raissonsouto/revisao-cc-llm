"""Executa as strings no OpenAlex e grava resultados brutos (JSONL) + metadados da execução."""
import sys, json, time, datetime
sys.path.insert(0, ".")
from oa import get, works_url
from strings import STRINGS, YEARS
SEL = "id,doi,title,publication_year,publication_date,type,language,primary_location,locations,authorships,abstract_inverted_index,ids"
def abstract(inv):
    if not inv: return ""
    pos = {p: w for w, ps in inv.items() for p in ps}
    return " ".join(pos[i] for i in sorted(pos))
def rec(w):
    pl = w.get("primary_location") or {}
    src = (pl.get("source") or {}).get("display_name", "")
    arx = next((l.get("landing_page_url") for l in w.get("locations", []) if "arxiv.org" in (l.get("landing_page_url") or "")), "")
    au = [a["author"]["display_name"] for a in w.get("authorships", [])]
    return {"openalex": w["id"].rsplit("/",1)[-1], "doi": (w.get("doi") or "").replace("https://doi.org/","").lower(),
            "title": w.get("title") or "", "year": w.get("publication_year"), "date": w.get("publication_date"),
            "type": w.get("type"), "lang": w.get("language"), "venue": src, "arxiv": arx,
            "first_author": au[0] if au else "", "n_authors": len(au), "abstract": abstract(w.get("abstract_inverted_index"))}
meta = {"executed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "source": "OpenAlex API (title_and_abstract.search)", "years": YEARS, "counts": {}}
for name, q in STRINGS.items():
    out, cursor = [], "*"
    while cursor:
        r = get(works_url(q, YEARS, 200, cursor, SEL)); time.sleep(1.5)
        out += [rec(w) for w in r["results"]]; cursor = r["meta"].get("next_cursor")
    with open(f"raw_{name}.jsonl", "w") as f:
        for o in out: f.write(json.dumps(o, ensure_ascii=False) + "\n")
    meta["counts"][name] = len(out); meta[name] = q
    print(name, len(out))
json.dump(meta, open("search_meta.json", "w"), indent=2, ensure_ascii=False)
