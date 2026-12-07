import json, re, sys, difflib
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", (s or "").lower())
hits = {}
for s in ("S1","S2","S3","S4","R"):
    for l in open(f"raw_{s}.jsonl"):
        p = json.loads(l); hits.setdefault(norm(p["title"]), set()).add(s)
keys = list(hits)
found = 0
for sd in json.load(open("seeds.json")):
    t = norm(sd["t"])
    core = re.sub(r"^sok ", "", t)  # títulos às vezes indexados sem o prefixo "SoK:"
    m = [k for k in keys if k.startswith(t[:45]) or core[:40] in k or difflib.SequenceMatcher(None, t, k).ratio() > 0.85]
    where = sorted(set().union(*[hits[k] for k in m])) if m else []
    found += bool(m)
    print(f'{"OK " if m else "-- "} {sd["g"]:14} {sd["k"]:24} {",".join(where)}')
print("recall", found, "/", len(json.load(open("seeds.json"))))
