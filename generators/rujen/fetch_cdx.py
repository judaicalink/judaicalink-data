"""Fetch the Wayback CDX index of rujen.ru article pages (all captures), paged by resume key; retries on errors."""
import sys, time, urllib.request, urllib.parse
UA = {"User-Agent": "JudaicaLink data check (rujen.ru archive coverage)"}
def fetch(params):
    url = "https://web.archive.org/cdx/search/cdx?" + urllib.parse.urlencode(params)
    for attempt in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            print(f"retry {attempt}: {e}", file=sys.stderr, flush=True); time.sleep(20 * (attempt + 1))
    raise SystemExit("giving up: " + url)
for host in sys.argv[1:]:
    out = open(f"cdx-{host}.tsv", "w"); key = None; n = 0
    while True:
        p = {"url": f"{host}/index.php", "matchType": "prefix", "fl": "urlkey,timestamp,original,statuscode,mimetype,digest,length",
             "limit": "50000", "showResumeKey": "true"}
        if key: p["resumeKey"] = key
        lines = fetch(p).split("\n"); key = None
        rows = []
        for i, l in enumerate(lines):
            if not l.strip():
                key = lines[i + 1].strip() if i + 1 < len(lines) and lines[i + 1].strip() else None
                break
            rows.append(l)
        for r in rows: out.write("\t".join(r.split(" ")) + "\n")
        n += len(rows); print(f"{host}: {n:,} rows", file=sys.stderr, flush=True)
        if not key: break
        time.sleep(2)
    out.close()
