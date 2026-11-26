"""rujen: the Encyclopedia of Russian Jewry (rujen.ru), from the crawl of 2020-09-28.

Transformation only: the RDF step of judaicalink-labs `1ac14f1` (`create_rdf`, `local`, `get_latin_string` in
original/judaicalink-labs@1ac14f1/.../generate_rujen.py), ported to the framework without changes to its logic,
including its quirks. The crawl (acquisition with Scrapy and BeautifulSoup) is the input, one JSON object per page;
it is published with the version.

Fixes (decision 0024), parameters with the fix as default; with all off the output has the triples of 2020-09-28:
- described_at_path: jl:describedAt was "http://rujen.ru/index.php/" + the page path, which already starts with
  "/index.php/", giving "/index.php//index.php/<page>" for every page; now "http://rujen.ru" + the page path.
- drop_main_page: the crawl holds the main page of the wiki ("Заглавная страница", id 1), which is not an article:
  a skos:Concept with an empty abstract, related to 31 "Служебная:Все_страницы/<letter>" pages, 2 categories and
  "mailto:mail@rujen.ru" (subject <mailto%3Amail%40rujen.ru>), which became records of their own through their
  skos:altLabel. The main page and these links are left out.
- entity_classes: persons foaf:Person and places schema:Place (jl:Person was never defined; jl:Place is deprecated).
- drop_category_pages: the crawl holds the two category pages ("Категория:География", "Категория:Персоналии"), which
  are not articles either; they are left out.

Additions (2026-11-26), parameters on by default:
- text_resources: the article is a text of its own (jl:hasText -> jl:Text, data/rujen/text/<name>: rdf:value, its page
  as dcterms:source), instead of jl:hasAbstract on the record (decision 0049; the encyclopedia is CC0 like the dataset).
  The crawl's "abstract" is the whole article: rujen.ru shows each article as one paragraph.
- archived_pages: the record also links the latest capture of its page in the Wayback Machine (jl:describedAt), from
  the Wayback index (inputs:rujen/wayback-cdx-2026-11-26): the plain page, else the printable one; status 200, HTML.
  The page address of 2020 (lower case, UTF-8) and older forms (cp1251, upper case, ё) are one page.
"""

import csv
import gzip
import json
import re
from urllib.parse import parse_qs, unquote, unquote_to_bytes, urlsplit

from jl import classes
from jl.rdf import IRI, RDF, RDF_TYPE, Literal
from jl.turtle import PREFIXES, Namespace

INPUTS = {"crawl": "rujen/2020-09-28/rujen.jsonl.gz", "wayback": "inputs:rujen/wayback-cdx-2026-11-26/wayback-cdx.tsv.gz"}
PARAMS = {"described_at_path": True, "drop_main_page": True, "entity_classes": True, "drop_category_pages": True,
          "text_resources": True, "archived_pages": True}

MAIN_PAGE = "Заглавная страница"
CATEGORY = "Категория:"

JLO = Namespace(PREFIXES["jl"])
SKOS = Namespace(PREFIXES["skos"])
DCTERMS = Namespace(PREFIXES["dcterms"])
TYPE = IRI(RDF_TYPE)

LATIN = ["a", "b", "v", "g", "d", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u", "f",
         "kh", "ts", "ch", "sh", "shch", "j", "y", "j", "e", "yu", "ya", "e", "e"]
CYRILLIC_A = 1072   # "а"


def latin(cyrillic):
    out = ""
    for char in cyrillic.lower():
        n = ord(char) - CYRILLIC_A
        out += LATIN[n] if 0 <= n < 34 else char
    return out


def local(uri):
    if "index.php" in uri:
        return IRI("http://data.judaicalink.org/data/rujen/" + latin(unquote(uri).replace("/index.php/", "")))
    return IRI(uri)


def page_key(title):
    """One key for the forms of a page title: spaces or underscores, case, ё."""
    return title.replace("_", " ").strip().lower().replace("ё", "е")


def path_title(path):
    raw = unquote_to_bytes(path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1251", "replace")


def archived_pages(path):
    """page key -> the Wayback URL of its latest capture (plain page preferred over printable; status 200, HTML)."""
    best = {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for row in csv.reader(f, delimiter="\t"):
            _urlkey, ts, orig, status, mime = row[:5]
            if status != "200" or mime != "text/html":
                continue
            u = urlsplit(orig)
            q = parse_qs(u.query)
            if u.path.startswith("/index.php/") and not u.query:
                k, rank = page_key(path_title(u.path[len("/index.php/"):])), 1
            elif u.path == "/index.php" and set(q) == {"title", "printable"}:
                k, rank = page_key(q["title"][0]), 0
            else:
                continue
            cand = (rank, ts, orig)
            if k not in best or cand > best[k]:
                best[k] = cand
    return {k: f"https://web.archive.org/web/{ts}/{orig}" for k, (_r, ts, orig) in best.items()}


def page_triples(d, log, prm, archived=None):
    subject = local(d["uri"])
    page = IRI(f"http://rujen.ru{d['uri']}" if prm["described_at_path"] else f"http://rujen.ru/index.php/{d['uri']}")
    t = [(subject, TYPE, SKOS.Concept),
         (subject, SKOS.prefLabel, Literal(d["title"])),
         (subject, JLO.describedAt, page)]
    if archived is not None:
        a = archived.get(page_key(unquote(d["uri"][len("/index.php/"):])))
        if a:
            t.append((subject, JLO.describedAt, IRI(a)))
    identifier = unquote(d["uri"].replace("/index.php/", ""))
    t.append((subject, DCTERMS.identifier, Literal(identifier)))
    for link in d["links"]:
        t.append((subject, SKOS.related, local(link["href"])))
        if len(link["text"]) > 0:
            t.append((local(link["href"]), SKOS.altLabel, Literal(link["text"])))
    for cat in d.get("categories", []):
        if cat == "Персоналии":
            t.append((subject, TYPE, IRI(classes.PERSON) if prm["entity_classes"] else JLO.Person))
        elif cat == "География":
            t.append((subject, TYPE, IRI(classes.PLACE) if prm["entity_classes"] else JLO.Place))
        else:
            log("Unknown category: " + cat)
    if "abstract" in d:
        if prm["text_resources"]:
            text = IRI(str(subject).replace("/data/rujen/", "/data/rujen/text/", 1))
            t += [(subject, JLO.hasText, text), (text, TYPE, JLO.Text),
                  (text, IRI(RDF + "value"), Literal(d["abstract"], None, "ru")), (text, DCTERMS.source, page)]
        else:
            t.append((subject, JLO.hasAbstract, Literal(d["abstract"], None, "ru")))
        refer = re.search(r"^(.+), см\. (\S+)\.$", d["abstract"])
        if refer:
            source, target = refer.group(1), refer.group(2)
            target_check = False
            for link in d.get("links", []):
                if f"/{unquote(target).lower()}" in unquote(link["href"]).lower():
                    target_check = link["href"]
            source_check = identifier == source.lower().replace(" ", "_")
            if not source_check or not target_check:
                log(f"{source} -> {target} ({identifier}<>{source.lower().replace(' ', '_')}) ({target_check})")
            else:
                t.append((subject, JLO.referTo, local(target_check)))
    else:
        t.append((subject, SKOS.scopeNote,
                  Literal("The article describing this concept does not (yet) exist in the encyclopedia.", None, "en")))
    return t


def generate(run):
    triples = []
    archived = archived_pages(run.input("wayback")) if run.params["archived_pages"] else None
    with gzip.open(run.input("crawl"), "rt", encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if run.params["drop_main_page"] and d["title"] == MAIN_PAGE:
                continue
            if run.params["drop_category_pages"] and d["title"].startswith(CATEGORY):
                continue
            triples += page_triples(d, run.log, run.params, archived)
    if archived is not None:
        linked = {s for s, p, o in triples if p == JLO.describedAt and str(o).startswith("https://web.archive.org/")}
        records = {s for s, p, o in triples if p == TYPE and o == SKOS.Concept}
        run.note(f"archived pages: {len(linked):,} of {len(records):,} records link a capture")
    run.write_turtle("rujen.ttl.gz", triples)
    run.copy_input("crawl")
