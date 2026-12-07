import json, time, urllib.request, urllib.parse, urllib.error
UA={"User-Agent":"lit-review-script"}
miss=["misono2024cvms","eisoldt2025sok","geppert2022tee","wang2024cpugpu","zobaed2023edge","mo2024sokml","li2023securecomp","andreoletti2026ppllm","lan2026hetero"]
seeds={s["k"]:s for s in json.load(open("seeds.json"))}
for k in miss:
    u="https://api.semanticscholar.org/graph/v1/paper/search/match?"+urllib.parse.urlencode({"query":seeds[k]["t"],"fields":"title,year,venue,abstract,externalIds"})
    for i in range(5):
        try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60)); break
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(10*(i+1)); continue
            r={"data":[]}; print(k,"HTTP",e.code); break
    time.sleep(3)
    for p in r.get("data",[])[:1]:
        a=p.get("abstract") or ""
        print(f'{k:22} year={p.get("year")} abs={"yes" if a else "NO "} | {p["title"][:70]}\n    {a[:400]}\n')
