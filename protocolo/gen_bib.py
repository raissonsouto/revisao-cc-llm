"""Gera entradas BibTeX a partir dos registros do Semantic Scholar (metadados da API, sem digitação manual)."""
import html, json, re, sys, unicodedata
def load(files):
    d = {}
    for fn in files:
        for l in open(fn):
            p = json.loads(l); d[p["paperId"]] = p
    return d
def ascii_key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s.lower())
PROPER = ["Intel", "Kubernetes", "Blackwell", "Hopper", "Apache", "Spark", "Knative", "Llama", "Arm", "Azure", "Google", "Linux", "Ascend", "Kata", "Gramine", "Occlum", "Nvidia"]
def tex(s):
    while (u := html.unescape(s)) != s: s = u  # Crossref às vezes devolve entidades HTML duplamente escapadas
    s = s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
    s = re.sub(r"\b([A-Z]{2,}[A-Za-z0-9-]*|[A-Za-z]+[A-Z][A-Za-z0-9-]*)\b", r"{\1}", s)  # protege siglas/CamelCase
    s = re.sub(r"\b(%s)\b" % "|".join(PROPER), r"{\1}", s)  # nomes próprios que o estilo poria em minúsculas
    s = re.sub(r'(^|\s)"', r"\1``", s).replace('"', "''")  # aspas retas são shorthand ativo no babel português
    return re.sub(r"^(``|“|‘)([A-Za-z])", r"\1{\2}", s)  # 1ª letra após aspas iniciais
import os, time, urllib.request, urllib.error
CACHE = "crossref_cache.json"
_cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def crossref(doi):
    if doi in _cache: return _cache[doi]
    for i in range(5):
        try:
            time.sleep(3)
            m = json.load(urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/" + doi, headers={"User-Agent": "lit-review-script"}), timeout=60))["message"]
            break
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(15 * (i + 1)); continue
            m = None; break
    else: m = None
    keep = None
    if m:
        d = (m.get("published-print") or m.get("published-online") or m.get("issued"))["date-parts"][0]
        keep = {"type": m.get("type"), "container": (m.get("container-title") or [""])[0], "year": d[0], "volume": m.get("volume"),
                "issue": m.get("issue"), "page": m.get("page") or m.get("article-number"),
                "authors": [(a.get("given", "") + " " + a.get("family", "")).strip() for a in m.get("author", [])]}
    _cache[doi] = keep; json.dump(_cache, open(CACHE, "w"), indent=1, ensure_ascii=False)
    return keep
def entry(p, key=None):
    ext = p.get("externalIds") or {}
    au = " and ".join(a["name"] for a in p.get("authors") or []) or "{Desconhecido}"
    last = (p.get("authors") or [{"name": "anon"}])[0]["name"].split()[-1]
    word = next((w for w in re.findall(r"[A-Za-z]+", p["title"]) if len(w) > 3), "x")
    key = key or f"{ascii_key(last)}{p.get('year')}{ascii_key(word)}"
    venue = (p.get("venue") or "").strip()
    types = p.get("publicationTypes") or []
    doi = ext.get("DOI", "")
    arxiv = ext.get("ArXiv", "")
    preprint = (not venue) or venue.lower() in ("arxiv.org", "arxiv") or (doi.lower().startswith("10.48550"))
    cr = crossref(doi) if (doi and not preprint) else None
    if cr:
        if cr["authors"]: au = " and ".join(cr["authors"])
        typ = "inproceedings" if cr["type"] in ("proceedings-article", "book-chapter") else "article"
        vfield = ("booktitle" if typ == "inproceedings" else "journal", tex(cr["container"] or venue))
        f = [f"  author = {{{au}}}", f"  title = {{{tex(p['title'])}}}", f"  {vfield[0]} = {{{vfield[1]}}}", f"  year = {{{cr['year']}}}"]
        if typ == "article" and cr["volume"]: f.append(f"  volume = {{{cr['volume']}}}")
        if typ == "article" and cr["issue"]: f.append(f"  number = {{{cr['issue']}}}")
        if cr["page"]: f.append(f"  pages = {{{str(cr['page']).replace('-', '--')}}}")
        f.append(f"  note = {{doi:{doi.replace("_", r"\_")}}}")
        key = key or f"{ascii_key(last)}{cr['year']}{ascii_key(word)}"
        return key, f"@{typ}{{{key},\n" + ",\n".join(f) + "\n}\n"
    if preprint:
        typ, vfield = "misc", ("howpublished", f"arXiv:{arxiv}" if arxiv else "Preprint")
    elif "Conference" in types and "JournalArticle" not in types:
        typ, vfield = "inproceedings", ("booktitle", tex(venue))
    else:
        typ, vfield = "article", ("journal", tex(venue))
    f = [f"  author = {{{au}}}", f"  title = {{{tex(p['title'])}}}", f"  {vfield[0]} = {{{vfield[1]}}}", f"  year = {{{p.get('year')}}}"]
    if doi and not preprint: f.append(f"  note = {{doi:{doi.replace("_", r"\_")}}}")
    return key, f"@{typ}{{{key},\n" + ",\n".join(f) + "\n}\n"
if __name__ == "__main__":
    recs = load(sys.argv[2:])
    for pid in open(sys.argv[1]).read().split():
        m = [r for r in recs if r.startswith(pid)]
        if len(m) != 1: print(f"% NAO ENCONTRADO/AMBIGUO: {pid}", file=sys.stderr); continue
        print(entry(recs[m[0]])[1])
