"""União de S1–S4, remoção de duplicatas (mesmo registro e versões do mesmo estudo) e geração da planilha de triagem."""
import json, re, csv, difflib, collections
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", (s or "").lower())).strip()
recs, by_id, raw_total = {}, collections.defaultdict(set), 0
for s in ("S1", "S2", "S3", "S4"):
    for l in open(f"raw_{s}.jsonl"):
        p = json.loads(l); raw_total += 1
        by_id[p["paperId"]].add(s); recs[p["paperId"]] = p
same_record = raw_total - len(recs)
# versões do mesmo estudo em registros distintos (título quase idêntico)
ids = sorted(recs, key=lambda i: (recs[i].get("year") or 0))
groups, seen = [], set()
for i, a in enumerate(ids):
    if a in seen: continue
    g = [a]
    for b in ids[i+1:]:
        if b in seen: continue
        if difflib.SequenceMatcher(None, norm(recs[a]["title"]), norm(recs[b]["title"])).ratio() >= 0.9:
            g.append(b); seen.add(b)
    seen.add(a); groups.append(g)
# Substituições manuais documentadas: versão completa > resumo estendido
OVERRIDE_KEEP = {"Confidential VMs Explained: An Empirical Analysis of AMD SEV-SNP and Intel TDX": "Proceedings of the ACM on Measurement and Analysis of Computing Systems"}
def score(p):  # prefere versão revisada por pares, depois com resumo, depois a mais recente
    ext = p.get("externalIds") or {}
    peer = bool(ext.get("DOI")) and "arxiv" not in (ext.get("DOI") or "").lower() and (p.get("venue") or "").lower() not in ("", "arxiv.org", "arxiv")
    return (peer, bool(p.get("abstract")), p.get("year") or 0)
dups, keep = [], []
for g in groups:
    g.sort(key=lambda i: score(recs[i]), reverse=True)
    ov = OVERRIDE_KEEP.get(recs[g[0]]["title"])
    if ov: g.sort(key=lambda i: (recs[i].get("venue") or "") != ov)
    keep.append(g[0])
    for d in g[1:]:
        dups.append({"kept": g[0], "kept_title": recs[g[0]]["title"], "kept_venue": recs[g[0]].get("venue"), "kept_year": recs[g[0]].get("year"),
                     "removed": d, "removed_title": recs[d]["title"], "removed_venue": recs[d].get("venue"), "removed_year": recs[d].get("year")})
        by_id[g[0]] |= by_id[d]
json.dump(dups, open("duplicates_versions.json", "w"), indent=2, ensure_ascii=False)
with open("screening.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["paperId", "strings", "year", "venue", "doi", "arxiv", "first_author", "title", "has_abstract", "decision", "criterion", "note"])
    for i in sorted(keep, key=lambda i: (recs[i].get("year") or 0, recs[i]["title"])):
        p, ext = recs[i], recs[i].get("externalIds") or {}
        w.writerow([i, "+".join(sorted(by_id[i])), p.get("year"), p.get("venue") or "", ext.get("DOI", ""), ext.get("ArXiv", ""),
                    (p.get("authors") or [{}])[0].get("name", ""), p["title"], "yes" if p.get("abstract") else "no", "", "", ""])
json.dump({i: {"title": recs[i]["title"], "abstract": recs[i].get("abstract") or "", "year": recs[i].get("year"), "venue": recs[i].get("venue"),
               "types": recs[i].get("publicationTypes"), "externalIds": recs[i].get("externalIds")} for i in keep},
          open("candidates.json", "w"), indent=1, ensure_ascii=False)
print(f"raw={raw_total} same_record_dups={same_record} unique_records={len(recs)} version_dups={len(dups)} to_screen={len(keep)}")
print("no_abstract", sum(1 for i in keep if not recs[i].get("abstract")))
for d in dups: print(" DUP:", d["removed_year"], d["removed_venue"], "|", d["removed_title"][:80], "->", d["kept_year"], d["kept_venue"])
