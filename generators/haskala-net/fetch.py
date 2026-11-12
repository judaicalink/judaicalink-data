"""Fetch the pages of haskala.net: the current site at the University of Potsdam and the archived haskala.net.

python3 fetch.py potsdam <out dir>
python3 fetch.py wayback <out dir>

potsdam: every page below /de/haskala/ and /en/haskala/ on www.uni-potsdam.de, found from the two site maps by
following the links within these two paths; saved as <path>.html (e.g. de/haskala/haskala-in-biographien/beer.html)
with manifest.tsv (path, URL, sha256).

wayback: the captures of haskala.net (www and without, all paths) in the Wayback Machine of the Internet Archive
(CDX API, saved as cdx.json); for every address (the archive's url key) the latest capture with status 200 and type
text/html, saved as archived (the "id_" form, without the archive's frame) as page-<n>.html, numbered in the order of
the url keys, with manifest.tsv (n, url key, capture time, original URL, archived URL, sha256).

One request per second; the User-Agent is the framework's (decision 0028).
"""

import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from jl.fetch import get  # noqa: E402

BASE = "https://www.uni-potsdam.de"
ROOTS = ("/de/haskala/", "/en/haskala/")
CDX = ("https://web.archive.org/cdx/search/cdx?url=haskala.net&matchType=domain&output=json"
       "&fl=urlkey,timestamp,original,statuscode,mimetype")
HREF = re.compile(r'href="([^"#?]*)')


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def potsdam(out):
    todo = ["/de/haskala/sitemap", "/en/haskala/sitemap"]
    seen = set(todo)
    rows = []
    while todo:
        path = todo.pop(0)
        file = out / (path.strip("/") + ".html")
        if not file.exists():
            try:
                body = get(BASE + path)
            except urllib.error.HTTPError as e:
                print(f"{path}: {e.code}", flush=True)
                time.sleep(1)
                continue
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(body)
            time.sleep(1)
        rows.append((path, BASE + path, sha(file)))
        print(path, flush=True)
        for h in HREF.findall(file.read_text(encoding="utf-8", errors="replace")):
            h = html.unescape(h)
            if h.startswith(BASE):
                h = h[len(BASE):]
            h = h.rstrip("/")
            if (h.startswith(ROOTS) and h not in seen and not re.search(r"\.\w{2,4}$", h)):
                seen.add(h)
                todo.append(h)
    with open(out / "manifest.tsv", "w", encoding="utf-8") as f:
        f.write("path\turl\tsha256\n")
        for row in sorted(rows):
            f.write("\t".join(row) + "\n")
    print(f"{len(rows)} pages")


def wayback(out):
    cdx = out / "cdx.json"
    if not cdx.exists():
        cdx.write_bytes(get(CDX))
        time.sleep(1)
    rows = json.loads(cdx.read_text(encoding="utf-8"))[1:]
    latest = {}
    for urlkey, ts, original, status, mime in rows:
        if status == "200" and mime == "text/html" and (urlkey not in latest or ts > latest[urlkey][0]):
            latest[urlkey] = (ts, original)
    manifest = []
    for n, urlkey in enumerate(sorted(latest), 1):
        ts, original = latest[urlkey]
        url = f"https://web.archive.org/web/{ts}id_/{original}"
        path = out / f"page-{n}.html"
        if not path.exists():
            try:
                path.write_bytes(get(url))
            except urllib.error.HTTPError as e:
                print(f"{url}: {e.code}", flush=True)
                time.sleep(1)
                continue
            time.sleep(1)
        manifest.append((n, urlkey, ts, original, url, sha(path)))
        print(n, ts, original, flush=True)
    with open(out / "manifest.tsv", "w", encoding="utf-8") as f:
        f.write("n\turlkey\tcapture\toriginal\tarchived_url\tsha256\n")
        for row in manifest:
            f.write("\t".join(map(str, row)) + "\n")
    print(f"{len(rows)} captures, {len(latest)} addresses, {len(manifest)} pages")


if __name__ == "__main__":
    what, out = sys.argv[1:]
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    {"potsdam": potsdam, "wayback": wayback}[what](out)
