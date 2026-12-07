"""Cliente mínimo da API OpenAlex com backoff (sem e-mail no User-Agent)."""
import json, time, urllib.request, urllib.parse, urllib.error
UA = {"User-Agent": "lit-review-script"}
def get(url, tries=8):
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90))
        except urllib.error.HTTPError as e:
            if e.code in (401, 429, 503): time.sleep(5 * (i + 1)); continue
            raise
    raise RuntimeError("rate limited: " + url)
def works_url(q, years="2022-2026", per_page=200, cursor="*", select=None):
    f = f"title_and_abstract.search:{q},publication_year:{years}"
    u = "https://api.openalex.org/works?per-page=%d&cursor=%s&filter=%s" % (per_page, cursor, urllib.parse.quote(f, safe=":,"))
    if select: u += "&select=" + select
    return u
def count(q, years="2022-2026"):
    time.sleep(1.5)
    return get(works_url(q, years, per_page=1))["meta"]["count"]
