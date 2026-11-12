"""haskala-net: haskala.net, the online lexicon of the Jewish Enlightenment of the University of Potsdam (ed. Christoph
Schulte), made from its pages: the current site (www.uni-potsdam.de/de/haskala/) and the archived haskala.net
(Internet Archive, 2003-2018).

Sources: inputs:haskala-net/potsdam-2026-11-12 (every page below /de/haskala/ and /en/haskala/; the English pages
have the German content and are only checked to be the same) and inputs:haskala-net/wayback-2026-11-12 (the latest
capture of every address of haskala.net), both fetched by fetch.py; the persons of haskala.net in haskala 2019-07-01
for their IRIs and GND links.

What is stated (decision 0047):
- Persons: every person with a page in "Haskala in Biographien" (data/haskala-net/person/<page>), and the persons of
  the portraits without a page of their own (data/haskala-net/person/<key>): skos:prefLabel (the name as the page
  gives it), skos:altLabel (the Hebrew name, the other names of the "auch:" line), jl:birthDate, jl:birthLocation,
  jl:deathDate, jl:deathLocation and jl:occupation as the header line gives them (not normalised), jl:hasImage
  (the picture of the biography: its caption names the person, or it has none and is a portrait with the name in its
  file name), jl:hasAbstractText (the beginning of the biography, whole sentences up to 900 characters, as for djh),
  jl:describedAt (the page at Potsdam and the archived pages of haskala.net), jl:hasPublication (the works of the
  bibliography).
- Articles of the lexicon (data/haskala-net/article/<page path>): foaf:Document with dcterms:title, dcterms:creator
  (the authors as text), dcterms:bibliographicCitation (the "Zitierhinweis" as given), foaf:primaryTopic,
  jl:describedAt. The full texts of the articles (biographies, commentaries, notes) are not stated: they are the
  authors' texts; the pages are linked.
- Works: every entry of a bibliography (data/haskala-net/work/<page path>/<n>, numbered in the order of the page),
  the literature of the biographies, the texts presented on pages of their own (sources, letters, a plan, a patent;
  data/haskala-net/work/<page path>) and the portraits (data/haskala-net/work/haskala-in-bildern/<page>[/<n>]):
  schema:CreativeWork with skos:prefLabel, dcterms:bibliographicCitation (the entry as given), dcterms:type (the heading of its
  part of the bibliography, as given), rdfs:seeAlso (the links of the entry, e.g. digitised copies). Works of the
  bibliography are jl:hasPublication of the person; works about the person (literature, reviews, letters to the
  person, a work dedicated to the person) have the person as dcterms:subject.
- Texts and pictures with their own attribution (decision 0049): the beginning of a biography is a jl:Text
  (data/haskala-net/text/<page>: rdf:value, jl:abridged, its authors as dcterms:creator, its page as dcterms:source,
  the Zitierhinweis as dcterms:bibliographicCitation, dcterms:isPartOf the article); a picture is a jl:Image
  (data/haskala-net/image/<page path>: the file on the site as schema:contentUrl, linked, not copied; the smaller
  version as foaf:thumbnail; the caption as dcterms:description, the credit line as jl:credit, as given; the page as
  dcterms:source; foaf:depicts the person or the portrait).
- The IRIs of 2019 (data/haskala/<name>, the haskala.net persons of haskala 2019-07-01) are dcterms:isReplacedBy the
  persons; their GND links, from the 2019 working list and not on the pages, are carried over
  (haskala-net-gnd-2019.ttl.gz).
"""

import difflib
import html
import re
import unicodedata
from collections import Counter, defaultdict
from urllib.parse import unquote, urljoin, urlsplit

from jl import classes
from jl.generator import GeneratorError, load_shared
from jl.iris import canonical
from jl.rdf import IRI, RDF_TYPE, XSD, Literal
from jl.turtle import PREFIXES

pages = load_shared("haskala-net", "pages")

INPUTS = {
    "potsdam": "inputs:haskala-net/potsdam-2026-11-12",
    "wayback": "inputs:haskala-net/wayback-2026-11-12",
    "previous": "haskala/2019-07-01/Haskala_enriched.ttl.gz",
}
PINNED = {"previous": "the haskala.net persons of 2019, whose IRIs this dataset replaces and whose GND links it "
                      "carries over"}
PARAMS = {}

NS = "http://data.judaicalink.org/data/haskala-net/"
OLD = "http://data.judaicalink.org/data/haskala/"
SITE = "https://www.uni-potsdam.de"
BIO = "/de/haskala/haskala-in-biographien/"
PICS = "/de/haskala/haskala-in-bildern/"
JLO, SKOS, RDFS, FOAF, OWL, DCT = (PREFIXES[p] for p in ("jl", "skos", "rdfs", "foaf", "owl", "dcterms"))
RDF, SCHEMA = PREFIXES["rdf"], PREFIXES["schema"]

DASH = r"\s+[-–—]\s+"
MONTH = (r"(?:Jan(?:uar)?|Feb(?:ruar)?|März|Apr(?:il)?|Mai|Juni?|Juli?|Aug(?:ust)?|Sept?(?:ember)?|Okt(?:ober)?"
         r"|Nov(?:ember)?|Dez(?:ember)?)\.?")
DATE = (rf"(?:(?:\d{{1,2}}\.\s*)?(?:{MONTH}\s+)?\d{{3,4}}(?:\s+oder\s+\d{{3,4}})?\??|\d{{1,2}}\.\d{{1,2}}\.\d{{4}}"
        rf"|Anf\.\s*\d+\.\s*Jh(?:d|dt)?\.|\?)")
LIT = ("literatur", "internetquellen", "sekundärquellen")
OWN = ("primärquellen",)   # a part of the literature that lists the writings of the person
NOTES = ("anmerkungen", "fußnoten")
# parts of a bibliography whose works are about the person, not by the person (the heading as given, lower case)
ABOUT = re.compile(r"rezension|gewidmet|^an \w+$|literatur|sekundär")

# Pages that present a text (a source) of their own: the person of the page is its author ("creator") or its
# subject. Read from the pages (title, "aus:" line); checked against them.
TEXTS = {
    "bendavid/material/quelle": "creator",                 # Bendavid's autobiography (1806)
    "bendavid/material/guttmann1917": "subject",           # Jacob Guttmann on Bendavid (1917)
    "david-oppenheimer/frankel1917": "creator",            # Oppenheimer: Plan zur Errichtung einer Krankenwärterschule
    "friedlaender/frankel1917": "subject",                 # Ernst Fraenkel on Friedländer
    "gumpertz/briefe": "creator",                          # Gumpertz's letters to Gottsched
    "sabattia-j-wolff/freymuethige-gedanken": "creator",   # Wolff: Freymüthige Gedanken (1792)
    "isaac-daniel-itzig/das-itzig-palais": "subject",      # Nicolai's description of the Itzig palace
    "isaac-daniel-itzig/naturalisationspatent": "subject",  # the patent of naturalisation of the Itzig family
}
# Pages that comment on a text: the article is about the work of the text page.
COMMENTARIES = {"sabattia-j-wolff/freymuethige-gedanken/quellenkommentar": "sabattia-j-wolff/freymuethige-gedanken"}
# Pages that continue the bibliography of a person.
BIBLIOGRAPHIES = {"bendavid/material/bourel-bibliographie": "bendavid",
                  "isaac-daniel-itzig/bibliographie": "isaac-daniel-itzig",
                  "levi-1/bibliographie": "levi-1"}

# The portraits ("Haskala in Bildern"): the paintings the pages are about, as their captions give them, with the
# persons they depict (pages of persons, or persons of the portraits without a page: PORTRAIT_PERSONS). The image is
# the first figure of the page with this caption.
PORTRAITS = {
    "portrait-isaac-daniel-itzig": [("Johann Ch. Frisch, Portrait Isaac D. Itzig [Ausschnitt], Berlin 1777",
                                     ["isaac-daniel-itzig"])],
    "portrait-marcus-herz": [("Friedrich Georg Weitsch, Porträt Marcus Herz [Ausschnitt], Berlin 1795", ["mherz"])],
    "portraitherz": [("Anna D. Therbusch: Portrait der Henriette Herz [Ausschnitt], Berlin 1778",
                      ["henriette-herz"])],
    "portraititzigs": [("Joseph F. A. Darbes: Portrait Miriam Itzig [Ausschnitt], 1787", ["miriam-itzig"]),
                       ("J.F.A. Darbes, Portrait Daniel Itzig, Berlin, um 1787, Öl auf Leinwand", ["daniel-itzig"])],
    "portraitlevi": [("[Ausschnitt] unbekannter Maler: Porträt Raphael Levi, nach 1760", ["levi"])],
}
# key: (name, birth, death, the text of the page that gives them)
PORTRAIT_PERSONS = {
    "miriam-itzig": ("Miriam Itzig", "1727", "1788", "Miriam Itzig, geb. Wulff (1727-1788)"),
    "daniel-itzig": ("Daniel Itzig", "1722", "1799", "Daniel Itzig (1722-1799)"),
}


# The archived haskala.net (2009-2018): /autoren/<key>[/<subpage>] and /de/autoren/<key>; the key of a person is read
# from the name on its page.
OLD_PAGE = re.compile(r"^/(?:de/)?autoren/([a-z]+\d\d)(?:\.html|/(.*))?$", re.I)
WB = "https://web.archive.org/web/"
# subpages that present a text: the work of its current page
ARCHIVED_TEXTS = {
    "bendavid01/autobiographie": "bendavid/material/quelle",
    "bendavid01/biographie": "bendavid/material/quelle",       # 2009: the page of the autobiography
    "bendavid01/guttmann-bendavid": "bendavid/material/guttmann1917",
    "bendavid01/guttmann": "bendavid/material/guttmann1917",
    "friedlaender01/ernstfraenkel-friedlaender": "friedlaender/frankel1917",
    "oppenheimer01/plan": "david-oppenheimer/frankel1917",
}
# subpages about no resource of the dataset: a conference, an empty template
ARCHIVED_SKIP = {"tagung", "etexte"}
# 2003-2005: pages of texts edited on the site (the relation of the person, its title as the page gives it), a
# biography whose heading names the person differently, a person no longer on the site (key, name, birth, death)
OLD_TEXTS = {
    "/euchel_medabrim_heb.htm": ("euchel", "creator", "דבר אל המדברים"),
    "/euchel_nutzen_heb.htm": ("euchel", "creator", "דבר אל הקורא מתועלת דברי הימים הקדמונים והידיעות המחוברות להם"),
    "/Worte an den Leser.htm": ("euchel", "creator", "Ein Wort an den Leser über den Nutzen der Geschichte"),
    "/Ist nach dem juedischen Gesetz.htm": ("euchel", "creator",
                                            "Ist nach dem jüdischen Gesetze das Übernachten der Toten wirklich verboten?"),
    "/schreiben_eines_deutschen_juden_.htm": ("mendelssohn", "editor",
                                              "Schreiben eines deutschen Juden an den amerikanischen Präsidenten O**"),
}
OLD_PERSON_PAGES = {"/Euchel/euchel_bio.htm": "euchel", "/wessely_navigate.htm": "hwessely"}   # Naftali Hartwig Wessely
OLD_PERSONS = {"/dohm_navigate.htm": ("dohm", "Christian K. Wilhelm von Dohm", "1751", "1820")}
# the archived portrait pages: the current page
ARCHIVED_PORTRAITS = {"portraethenrietteherz": "portraitherz", "portraetmarcusherz": "portrait-marcus-herz",
                      "portraetraphaellevi": "portraitlevi", "miriamunddanielitzig": "portraititzigs",
                      "isaacdanielitzig": "portrait-isaac-daniel-itzig"}


def decode(raw):
    """The text of an archived page: UTF-8, else Windows-1252 (the pages of 2003-2008)."""
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


TEXT_LIMIT = 900   # characters of the beginning of a biography (as djh)


def biography(bs, authors):
    """The text of the biography of a person's page: the paragraphs after the heading "Biographie" (and the line
    naming its author) up to the literature, the notes, the bibliography or another section; subheadings left out,
    note marks ([1]) removed."""
    out, inside = [], False
    for b in bs:
        t = heading_text(b).lower()
        if b.kind == "figure":
            continue
        if t == "biographie" and (b.kind in ("h", "p")):
            inside = True
            continue
        if not inside:
            continue
        if b.text.startswith(("Zitierhinweis", "Portrait:", "[")) or t in LIT + OWN or t.startswith(NOTES) \
                or "bibliographie" in t or (b.kind == "h" and b.level <= 2) or t == "haskala in bildern":
            if out:
                break
            continue
        if is_heading(b):
            continue
        text = b.text
        for a in authors:
            text = re.sub(rf"^von {re.escape(a)}\s*", "", text)
        if text.startswith(("von ", "zusammengestellt")) and len(text) < 80:
            continue
        text = re.sub(r"\s*\[\d+\]", "", text).strip()
        if text:
            out.append(text)
    return " ".join(out)


def shorten(text, limit):
    """The beginning of a text: whole sentences up to limit characters (at least the first sentence, cut at a word
    with "…" if it is longer), "[…]" where the text goes on."""
    if len(text) <= limit:
        return text
    cut = max((m.end() for m in re.finditer(r"[.!?]\s", text[:limit + 1])), default=0)
    if cut >= limit // 3:
        return text[:cut].rstrip() + " […]"
    return text[:limit].rsplit(" ", 1)[0] + " …"


def citations(bs):
    """The texts of the Zitierhinweise of a page (in the same paragraph or the next one)."""
    out = []
    for i, b in enumerate(bs):
        if b.text.startswith("Zitierhinweis"):
            t = re.sub(r"^Zitierhinweis:?\s*", "", b.text) or (bs[i + 1].text if i + 1 < len(bs) else "")
            if t:
                out.append(t)
    return out


def target_article(slug):
    return f"{NS}article/haskala-in-bildern/{slug}"


def cms_content(bs):
    """The content of a page of 2005-2008: after the link "Impressum" of the head, up to "zum Autor" or the
    copyright line."""
    start = [i for i, b in enumerate(bs) if b.text in ("Impressum", "Imprint") and b.links]
    out = []
    for b in bs[start[0] + 1 if start else 0:]:
        if not out and b.text in ("Autoren", "Authors"):
            continue
        if b.text.startswith(("zum Autor", "©", "about author")):
            break
        if b.kind != "figure":
            out.append(b)
    return out


def lit(v):
    return Literal(unicodedata.normalize("NFC", v))


def key(s):
    return unicodedata.normalize("NFC", s).casefold()


def heading_text(b):
    return b.text.rstrip(":").strip()


def is_heading(b):
    """A heading block: a heading element, or a short paragraph in bold (some pages set their headings so)."""
    if b.kind == "h":
        return True
    return b.kind == "p" and b.bold and len(b.text) < 90 and not b.text.startswith("zusammengestellt")


def entry_like(text):
    """A paragraph that is an entry of a bibliography (the pages set some entries as paragraphs, between notes and
    prose): a bullet or a number first, or short with a year (also a Hebrew year) or an author and title."""
    if re.match(r"^(?:•|\d{1,3}\.\s|https?://)", text):
        return True
    return len(text) < 700 and bool(re.search(r"\b(?:1[5-9]\d\d|20[0-2]\d)\b|ת[קרש]\S*[\"״]", text)
                                    or ": " in text[:120])


def cite_key(text):
    """A citation for comparison: without a bullet or number first, letters and digits only, case folded."""
    text = re.sub(r"^(?:•|\[?\d{1,3}[.\]])\s*", "", unicodedata.normalize("NFC", text))
    text = re.sub(r"^\((?:anonym|[^)]{1,6})\)\s*", "", text).casefold()   # '(anonym) Lesebuch …', '(Wg.) …'
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):   # 'Ruecksicht' and 'Rücksicht'
        text = text.replace(a, b)
    return re.sub(r"\W+", "", text)


def entries(bs, mode, skipped):
    """The entries of the bibliography and the literature of a page: (mode "bib" or "lit", heading of the part,
    block). mode: the mode at the start (a page that continues a bibliography). skipped(block): a paragraph in a
    bibliography that is not an entry."""
    cat = None
    for b in bs:
        if b.kind == "figure":
            continue
        t = heading_text(b)
        tl = t.lower()
        if b.text.startswith(("Zitierhinweis", "Navigation:", "Haskala Akteure »", "Haskala Autoren »")):
            mode = None
            continue
        if b.text == "Druckansicht":
            continue
        if b.text.startswith("zusammengestellt"):
            if mode is None:   # a compiler: a bibliography (Ignaz Jeitteles: under the heading "Biographie")
                mode, cat = "bib", None
            continue
        if b.kind == "p" and b.bold and tl.startswith("von ") and mode != "bib":
            continue   # the author of the biography
        if is_heading(b) or (b.kind == "p" and not b.links and tl in LIT + ("biographie", "bibliographie")) or \
                (mode == "bib" and b.kind == "p" and not b.links and len(t) < 60 and not re.search(r"\d", t)
                 and not t.endswith(".")):
            if "bibliographie" in tl:
                mode, cat = "bib", None
            elif tl == "biographie" or tl.endswith(" - biographie"):
                mode, cat = None, None
            elif tl in LIT:
                mode, cat = "lit", t
            elif tl in OWN + ("texte",):
                mode, cat = "bib", t
            elif tl.startswith(NOTES) or tl in ("haskala in bildern", "kontakt"):
                mode, cat = None, None
            elif mode == "bib":
                cat = t
            elif mode == "lit" and b.kind == "h" and b.level <= 2:
                mode, cat = None, None
            continue
        if mode is None or b.kind not in ("li", "p"):
            continue
        if b.text.startswith("[") or len(b.text) < 8:
            continue
        if b.kind == "p" and not entry_like(b.text) or is_header_line(b.text) or re.match(r"^\[?\d{1,3}\]", b.text):
            skipped(b)   # prose, the header line of the person, a footnote
            continue
        yield mode, cat, b


def split_name(h1):
    """'Peter Beer - פטר באר' -> ('Peter Beer', 'פטר באר'); 'Henriette Herz, geb. de Lemos' -> name, None."""
    parts = re.split(DASH, h1, maxsplit=1)
    name = parts[0].strip()
    hebrew = parts[1].strip() if len(parts) > 1 and re.search(r"[֐-׿]", parts[1]) else None
    return name, hebrew


def date_place(part):
    """'17. August 1722 Regensburg' -> ('17. August 1722', 'Regensburg'); 'Berlin 19.06.1761' -> date, place."""
    part = re.sub(r"^(?:geb\.|gest\.)\s*(?:in\s+)?", "", part.strip())
    m = re.fullmatch(rf"({DATE})(?:\s+(.+))?", part)
    if m:
        return m.group(1), m.group(2)
    m = re.fullmatch(rf"(.+?)\s+({DATE})", part)
    if m:
        return m.group(2), m.group(1)
    return None, part or None


def header(text):
    """The header line '[prefix] (birth - death), occupation, ...' -> dict, or None if it is none."""
    m = re.search(r"\((.*)\)(.*)$", text)
    if not m or not re.search(DASH, m.group(1)):
        return None
    prefix = text[:m.start()].strip()
    life = re.split(DASH, m.group(1))
    if len(life) != 2:
        return None
    (bd, bp), (dd, dp) = date_place(life[0]), date_place(life[1])
    occ = [o.strip() for o in m.group(2).lstrip(",").split(",") if o.strip()]
    return {"prefix": prefix, "birthDate": bd, "birthLocation": bp, "deathDate": dd, "deathLocation": dp,
            "occupation": occ}


def is_header_line(text):
    """The header line of a person ('Wolf Davidson (2.7.1772-19.8.1800)'), not a citation with dates in
    parentheses: at most a short name before the parentheses."""
    if re.fullmatch(r"[^\d(:,]{3,60}\([^)]*\d{4}[^)]*\)", text.strip()):
        return True   # 'Wolf Davidson (2.7.1772-19.8.1800)'
    hd = header(text)
    return bool(hd) and len(hd["prefix"].split()) <= 4 and not re.search(r"[:.,\d]", hd["prefix"])


def other_names(text):
    """'auch: A, B sowie mit veränderter Schreibweise: C' -> [A, B, C] (remarks in parentheses left out)."""
    text = re.sub(r"^auch:\s*", "", text)
    text = re.sub(r"\s*\([^)]*\)", "", text)
    out = []
    for part in re.split(r",\s*|\s+sowie\s+", text):
        part = re.sub(r"^(?:weitere Namensformen|mit veränderter Schreibweise:?)\s*", "", part).strip(" :")
        if part:
            out.append(part)
    return out


def citation_parts(text):
    """The Zitierhinweis 'A und B: Title (Version II, 2017), in: haskala.net. ...' -> (authors, title)."""
    m = re.match(r"(.+?):\s*(.+?),\s*in:\s*haskala\.net", text)
    if not m:
        return [], None
    authors = [a.strip() for a in re.split(r"\s+und\s+|,\s*", m.group(1)) if a.strip()]
    title = re.sub(r"\s*\(Version [^)]*\)\s*$", "", m.group(2)).strip()
    return authors, title


def link_iri(href, base):
    href = html.unescape(href).strip()
    if href.startswith(("#", "mailto:", "javascript:")):
        return None
    u = iri(urljoin(base, href))
    return u if u.startswith(("http://", "https://")) else None


def iri(u):
    """A URL of a page as an IRI: the characters that IRIs do not allow percent-encoded (UTF-8)."""
    return re.sub(r'[\x00-\x20<>"{}|\\^`]', lambda m: "".join(f"%{b:02X}" for b in m.group().encode()), u)


def generate(run):
    n = Counter()
    data, gnd = set(), set()

    def add(s, p, o, out=data):
        out.add((IRI(s), IRI(p), o if isinstance(o, Literal) else IRI(o)))

    # --- the pages of Potsdam ---------------------------------------------------------------------------------
    by_path = {}
    for p in run.inputs("potsdam"):
        if p.suffix != ".html":
            continue
        parts = p.parts
        i = max(k for k, x in enumerate(parts) if x in ("de", "en"))
        by_path["/" + "/".join(parts[i:])[:-5]] = p
    de = {k: v for k, v in by_path.items() if k.startswith("/de/haskala/")}
    en = {k: v for k, v in by_path.items() if k.startswith("/en/haskala/")}
    for k, p in sorted(en.items()):
        d = de.get("/de" + k[3:])
        if d is None:
            run.log(f"English page without a German one: {k}")
            n["English pages without a German one"] += 1
        elif [b.text for b in pages.potsdam(p.read_text(encoding="utf-8"))] != \
                [b.text for b in pages.potsdam(d.read_text(encoding="utf-8"))]:
            run.log(f"English page differs from the German one: {k}")
            n["English pages different from the German"] += 1
        else:
            n["English pages the same as the German"] += 1

    blocks = {k: pages.potsdam(p.read_text(encoding="utf-8")) for k, p in de.items()}

    def page_url(path):
        return SITE + path

    person_iri, person_name = {}, {}

    def person(slug):
        return person_iri[slug]

    # --- persons -----------------------------------------------------------------------------------------------
    for path in sorted(de):
        if not path.startswith(BIO) or "/" in path[len(BIO):]:
            continue
        slug = path[len(BIO):]
        bs = blocks[path]
        h1 = [i for i, b in enumerate(bs) if b.kind == "h" and b.level == 1]
        if not h1:
            raise GeneratorError(f"{path}: no name")
        name, hebrew = split_name(bs[h1[0]].text)
        s = NS + "person/" + slug
        person_iri[slug], person_name[slug] = s, name
        add(s, RDF_TYPE, classes.PERSON)
        pref = re.sub(r",\s*geb\..*$", "", name)
        add(s, SKOS + "prefLabel", lit(pref))
        if pref != name:
            add(s, SKOS + "altLabel", lit(name))
        if hebrew:
            add(s, SKOS + "altLabel", lit(hebrew))
        add(s, JLO + "describedAt", page_url(path))
        n["persons with a page"] += 1
        found = None
        for b in bs[h1[0] + 1:h1[0] + 4]:
            if b.kind not in ("h", "p"):
                continue
            if b.text.startswith("auch:") and not header(b.text):
                for a in other_names(b.text):
                    add(s, SKOS + "altLabel", lit(a))
                continue
            hd = header(b.text)
            if hd:
                found = hd
                break
            if b.text.startswith("ab ") or re.match(r"^[A-ZÄÖÜ][\w ,]+$", b.text) and len(b.text) < 60 \
                    and b.kind == "p" and b.bold:
                # 'ab 1803 Christian Moritz Herschel': a later name
                for a in other_names(re.sub(r"^ab \d{4}\s+", "", b.text)):
                    add(s, SKOS + "altLabel", lit(a))
        if not found:
            run.log(f"{path}: no header line with life dates")
            n["persons without life dates"] += 1
            continue
        prefix = found.pop("prefix")
        if prefix and key(prefix) != key(name) and key(prefix) != key(pref):
            for a in other_names(prefix):
                add(s, SKOS + "altLabel", lit(a))
        for p, v in found.items():
            for x in ([v] if isinstance(v, str) else v or []):
                if x and x != "?":
                    add(s, JLO + p, lit(x))
                    n[f"person {p}"] += 1

    # --- the persons of 2019 -------------------------------------------------------------------------------------
    old = defaultdict(list)
    for t in run.triples("previous"):
        if str(t[0]).startswith(OLD) and "/" not in str(t[0])[len(OLD):]:
            old[str(t[0])].append(t)
    by_label = {key(v): k for k, v in person_name.items()}
    for s, ts in sorted(old.items()):
        if any(p == OWL + "sameAs" and "haskala-library.net/" in str(o) for _s, p, o in ts):
            continue   # a person of the library (dataset haskala)
        slug = None
        for _s, p, o in ts:
            m = re.search(r"uni-potsdam\.de/(?:de/)?haskala/haskala-in-biographien/([^/.]+)", str(o))
            if p == OWL + "sameAs" and m:
                slug = m.group(1)
        if slug is None:
            pref = [o.value for _s, p, o in ts if p == SKOS + "prefLabel"]
            if pref and "," in pref[0]:
                last, first = (x.strip() for x in pref[0].split(",", 1))
                slug = by_label.get(key(f"{first} {last}"))
        if slug not in person_iri:
            raise GeneratorError(f"{s}: no person of the pages")
        add(s, DCT + "isReplacedBy", person(slug))
        n["2019 persons replaced"] += 1
        for _s, p, o in ts:
            m = re.fullmatch(r"https?://d-nb\.info/gnd/([0-9X-]+)", str(o)) if p == OWL + "sameAs" else None
            if m:
                add(person(slug), OWL + "sameAs", canonical("http://d-nb.info/gnd/" + m.group(1)), gnd)

    # --- articles, bibliographies, literature, texts ---------------------------------------------------------
    work_count = Counter()
    works_of = defaultdict(dict)   # person -> {citation key: work}
    years_of = {}

    def new_work(page_rel, slug, text, kind, links, base, about):
        work_count[page_rel] += 1
        w = f"{NS}work/{page_rel}/{work_count[page_rel]}"
        add(w, RDF_TYPE, classes.WORK)
        add(w, SKOS + "prefLabel", lit(text))
        add(w, DCT + "bibliographicCitation", lit(text))
        if kind:
            add(w, DCT + "type", lit(kind))
        for href, _t in links:
            u = link_iri(href, base)
            if u:
                add(w, RDFS + "seeAlso", u)
                n["links of works"] += 1
        add(w, JLO + "describedAt", base)
        if about:
            add(w, DCT + "subject", person(slug))
        else:
            add(person(slug), JLO + "hasPublication", w)
        works_of[slug].setdefault(cite_key(text), w)
        years_of[w] = set(re.findall(r"\b1[5-9]\d\d\b", text))
        return w

    def figures(bs, base):
        return [b.figure for b in bs if b.kind == "figure" and (b.figure["caption"] or b.figure["credit"])]

    def image(fig, base, key, depicts):
        """The picture as the page shows it (jl:Image, decision 0049): the file linked, not copied, with its caption
        and credit line as given."""
        im = f"{NS}image/{key}"
        add(im, RDF_TYPE, JLO + "Image")
        file = iri(urljoin(base, fig["original"] or fig["src"]))
        add(im, SCHEMA + "contentUrl", file)
        if fig["src"] and iri(urljoin(base, fig["src"])) != file:
            add(im, FOAF + "thumbnail", iri(urljoin(base, fig["src"])))
        if fig["caption"]:
            add(im, DCT + "description", Literal(unicodedata.normalize("NFC", fig["caption"]), lang="de"))
        if fig["credit"]:
            add(im, JLO + "credit", lit(fig["credit"]))
        add(im, DCT + "source", base)
        add(im, FOAF + "depicts", depicts)
        return im

    for path in sorted(de):
        if not path.startswith(BIO):
            continue

        def skipped(b, path=path):
            n["paragraphs in bibliographies left out (not an entry)"] += 1
            run.log(f"{path}: left out: {b.text[:100]}")

        rel = path[len(BIO):]
        bs = blocks[path]
        base = page_url(path)
        top = rel.split("/")[0]
        owner = person(top) if top in person_iri else None
        if owner is None:
            raise GeneratorError(f"{path}: below no person")
        sub = rel if "/" in rel else None
        # the Zitierhinweis
        cits = citations(bs)
        # the article
        if sub in TEXTS:
            # a text presented on its own page: a work
            w = f"{NS}work/{rel}"
            titles = [b.text for b in bs if b.kind == "h" and b.level in (1, 2)]
            title = titles[1] if len(titles) > 1 and titles[0] == person_name[top] else titles[0]
            add(w, RDF_TYPE, classes.WORK)
            add(w, SKOS + "prefLabel", lit(title))
            src = [b.text for b in bs if re.match(r"^(aus|zitiert nach|Zitiert nach):", b.text)]
            if src:
                add(w, DCT + "bibliographicCitation", lit(re.sub(r"^(aus|[Zz]itiert nach):\s*", "", src[0])))
            for b in bs[:6]:
                if b.text.startswith("Eine digitalisierte Version"):
                    for href, _t in b.links:
                        u = link_iri(href, base)
                        if u:
                            add(w, RDFS + "seeAlso", u)
            add(w, JLO + "describedAt", base)
            if TEXTS[sub] == "creator":
                add(w, DCT + "creator", owner)
                add(owner, JLO + "hasPublication", w)
            else:
                add(w, DCT + "subject", owner)
            n["texts with a page"] += 1
            continue
        a = f"{NS}article/{rel}"
        if cits:
            title = citation_parts(cits[0])[1]
            add(a, RDF_TYPE, FOAF + "Document")
            add(a, DCT + "title", lit(title or person_name[top]))
            for cit in cits:
                for x in citation_parts(cit)[0]:
                    add(a, DCT + "creator", lit(x))
                add(a, DCT + "bibliographicCitation", lit(cit))
            add(a, FOAF + "primaryTopic", f"{NS}work/{COMMENTARIES[sub]}" if sub in COMMENTARIES else owner)
            add(a, JLO + "describedAt", base)
            n["articles"] += 1
        elif sub is None and len(bs) > 4:   # noqa
            run.log(f"{path}: no Zitierhinweis")
        if sub in COMMENTARIES:
            continue
        # bibliography and literature
        for mode, cat, b in entries(bs, "bib" if sub in BIBLIOGRAPHIES else None, skipped):
            text = re.sub(r"^•\s*", "", b.text)
            about = mode == "lit" or (cat is not None and ABOUT.search(cat.lower()))
            new_work(rel, top, text, cat, b.links, base, about)
            n["works: literature" if mode == "lit" else
              "works: about the person" if about else "works: bibliography"] += 1
        # the picture of the person: the caption names the person, or (without a caption) the file is a portrait
        # with the name in its file name
        if sub is None:
            last = re.sub(r",\s*geb\..*$", "", person_name[top]).split()[-1].lower()
            figs = [b.figure for b in bs if b.kind == "figure" and (b.figure["original"] or b.figure["src"])]
            for fig in figs:
                file = unquote((fig["original"] or fig["src"]).rsplit("/", 1)[-1]).lower()
                if last in fig["caption"].lower() or not fig["caption"] and last[:6] in file and \
                        ("portr" in file or "portait" in file or fig["alt"].startswith(("Porträt", "Portrait"))):
                    add(owner, JLO + "hasImage", image(fig, base, rel, owner))
                    n["pictures of persons"] += 1
                    break
            else:
                if figures(bs, base):
                    run.log(f"{path}: no picture of the person: "
                            + "; ".join(f["caption"] or f["credit"] for f in figures(bs, base)))
            # the beginning of the biography (decision 0047: abbreviated, as for djh)
            # the citation of the biography where the page has one for each part (Mendelssohn), else all
            bio_cits = [c for c in cits if "Biographie" in (citation_parts(c)[1] or "")] or cits
            authors = sorted({x for c in bio_cits for x in citation_parts(c)[0]})
            text = biography(bs, authors)
            if text:
                # a text with its own attribution (jl:Text, decision 0049): its authors, page and citation
                t = f"{NS}text/{rel}"
                short = shorten(text, TEXT_LIMIT)
                add(owner, JLO + "hasAbstractText", t)
                add(t, RDF_TYPE, JLO + "Text")
                add(t, RDF + "value", Literal(unicodedata.normalize("NFC", short), lang="de"))
                if short != text:
                    add(t, JLO + "abridged", Literal("true", XSD + "boolean"))
                for x in authors:
                    add(t, DCT + "creator", lit(x))
                add(t, DCT + "source", base)
                for c in bio_cits:
                    add(t, DCT + "bibliographicCitation", lit(c))
                add(t, DCT + "isPartOf", f"{NS}article/{rel}")
                n["persons with the beginning of the biography"] += 1

    # --- portraits -----------------------------------------------------------------------------------------------
    for k, (name, birth, death, evidence) in PORTRAIT_PERSONS.items():
        s = NS + "person/" + k
        person_iri[k] = s
        add(s, RDF_TYPE, classes.PERSON)
        add(s, SKOS + "prefLabel", lit(name))
        add(s, JLO + "birthDate", lit(birth))
        add(s, JLO + "deathDate", lit(death))
        n["persons of the portraits"] += 1
    for slug, paintings in PORTRAITS.items():
        path = PICS + slug
        if path not in blocks:
            raise GeneratorError(f"{path}: page missing")
        bs, base = blocks[path], page_url(path)
        text = " ".join(b.text for b in bs)
        for k, (_name, _b, _d, evidence) in PORTRAIT_PERSONS.items():
            if any(k in deps for _c, deps in paintings) and evidence not in text:
                raise GeneratorError(f"{path}: '{evidence}' not on the page")
        cit = (citations(bs) or [None])[0]
        a = f"{NS}article/haskala-in-bildern/{slug}"
        h1 = next(b.text for b in bs if b.kind == "h" and b.level == 1)
        authors, title = citation_parts(cit) if cit else ([], None)
        add(a, RDF_TYPE, FOAF + "Document")
        add(a, DCT + "title", lit(title or h1))
        for x in authors:
            add(a, DCT + "creator", lit(x))
        if cit:
            add(a, DCT + "bibliographicCitation", lit(cit))
        add(a, JLO + "describedAt", base)
        n["articles"] += 1
        figs = {f["caption"]: f for f in figures(bs, base)}
        for i, (caption, depicted) in enumerate(paintings, 1):
            if caption not in figs:
                raise GeneratorError(f"{path}: no picture with the caption '{caption}'")
            w = f"{NS}work/haskala-in-bildern/{slug}" + (f"/{i}" if len(paintings) > 1 else "")
            add(w, RDF_TYPE, classes.WORK)
            add(w, SKOS + "prefLabel", lit(caption))
            add(w, DCT + "type", lit("Portrait"))
            add(w, JLO + "hasImage", image(figs[caption], base, w[len(NS + "work/"):], w))
            add(w, JLO + "describedAt", base)
            add(a, FOAF + "primaryTopic", w)
            for d in depicted:
                add(w, DCT + "subject", person_iri[d])
                if d in PORTRAIT_PERSONS:
                    add(person_iri[d], JLO + "describedAt", base)
            n["portraits"] += 1

    # --- the archived haskala.net --------------------------------------------------------------------------------
    slug_of = {v: k for k, v in person_iri.items()}
    label_slug = defaultdict(set)
    for s_, p_, o_ in data:
        if str(s_) in slug_of and str(p_) in (SKOS + "prefLabel", SKOS + "altLabel"):
            label_slug[key(o_.value)].add(slug_of[str(s_)])
    archived_works = {}   # (slug, citation key) -> work only on archived pages

    letters = {re.sub(r"\W+", "", k): v for k, v in label_slug.items()}

    def named(text):
        """The person whose name the text is (a heading 'Name', 'Name - Biographie', 'Name [Bril] (1762-1802)');
        a spelling close to a name counts (Wolffsohn, Wolfssohn)."""
        name = re.split(DASH + r"|:\s", text, maxsplit=1)[0]
        name = re.sub(r"\s*[(\[].*$", "", name).strip()
        found = label_slug.get(key(name), set())
        if not found and len(name) > 6:
            close = difflib.get_close_matches(re.sub(r"\W+", "", key(name)), list(letters), n=2, cutoff=0.9)
            found = set().union(*(letters[c] for c in close)) if close else set()
        return next(iter(found)) if len(found) == 1 else None

    wb = run.inputs("wayback")
    wdir = wb[0].parent
    rows = []
    with open(wdir / "manifest.tsv", encoding="utf-8") as f:
        next(f)
        for line in f:
            num, urlkey, ts, original, _archived, _sha = line.rstrip("\n").split("\t")
            rows.append((int(num), urlkey, ts, original))
    key_slug = {}
    parsed = {}
    for num, urlkey, ts, original in rows:
        original = re.sub(r"^(https?://[^/]+):80/", r"\1/", original)
        text = decode((wdir / f"page-{num}.html").read_bytes())
        bs = pages.blocks(text)
        parsed[num] = (original, ts, bs)
        m = OLD_PAGE.match(urlsplit(original).path)
        if m and not m.group(2):
            heads = [b.text for b in bs if b.kind == "h" and b.level == 2]
            found = [named(h) for h in heads if named(h)]
            if found:
                key_slug.setdefault(m.group(1), found[0])
    for k, slug in sorted(key_slug.items()):
        run.log(f"haskala.net {k} = {slug}")
    for num, urlkey, ts, original in rows:
        original, ts, bs = parsed[num]
        path = urlsplit(original).path
        query = urlsplit(original).query
        archived = iri(f"{WB}{ts}/{original}")
        rel = (path + ("?" + query if query else "")).strip("/")
        m = OLD_PAGE.match(path)
        target, slug, article = None, None, None
        if m:
            sub = (m.group(2) or "").lower().removesuffix(".html").strip("/")
            if f"{m.group(1)}/{sub}" in ARCHIVED_TEXTS:
                target = f"{NS}work/{ARCHIVED_TEXTS[m.group(1) + '/' + sub]}"
            elif sub not in ARCHIVED_SKIP:
                # the name on the page first (the keys were not always the same person), else the key
                own = [named(b.text) for b in bs if b.kind == "h" and b.level == 2 and named(b.text)]
                slug = own[0] if own else key_slug.get(m.group(1))
                if sub in ("biographie", "bibliographie", "druckausgaben"):
                    article = f"{NS}article/{slug}"
        elif re.match(r"^/en/haskala-protagonists/([^/]+)", path):
            slug = re.match(r"^/en/haskala-protagonists/([^/]+)", path).group(1)
            slug = slug if slug in person_iri else None
        elif re.match(r"^/(?:de/)?portraits/([^/.]+)", path):
            pk = re.match(r"^/(?:de/)?portraits/([^/.]+)", path).group(1)
            if pk in ARCHIVED_PORTRAITS:
                target = [f"{NS}article/haskala-in-bildern/{ARCHIVED_PORTRAITS[pk]}"] + \
                    [str(o) for s_, p_, o in data if str(s_) == target_article(ARCHIVED_PORTRAITS[pk])
                     and str(p_) == FOAF + "primaryTopic"]
        elif unquote(path) in OLD_TEXTS:
            who, rel_, title = OLD_TEXTS[unquote(path)]
            if title not in " ".join(b.text for b in bs[:4]):
                raise GeneratorError(f"{path}: '{title}' not on the page")
            target = f"{NS}work/haskala.net/" + re.sub(r"\W+", "-", unquote(path).strip("/").removesuffix(".htm")).lower()
            add(target, RDF_TYPE, classes.WORK)
            add(target, SKOS + "prefLabel", lit(title))
            if rel_ == "creator":
                add(target, DCT + "creator", person(who))
                add(person(who), JLO + "hasPublication", target)
            else:
                add(target, PREFIXES["gndo"] + "editor", person(who))
            n["texts only on archived pages"] += 1
        elif path in OLD_PERSON_PAGES:
            slug = OLD_PERSON_PAGES[path]
        elif path in OLD_PERSONS:
            slug, name, birth, death = OLD_PERSONS[path]
            if not any(b.text.startswith(f"{name} (") and f"{birth}-{death}" in b.text for b in bs[:4]):
                raise GeneratorError(f"{path}: '{name} ({birth}-{death})' not on the page")
            person_iri[slug] = NS + "person/" + slug
            add(person(slug), RDF_TYPE, classes.PERSON)
            add(person(slug), SKOS + "prefLabel", lit(name))
            add(person(slug), JLO + "birthDate", lit(birth))
            add(person(slug), JLO + "deathDate", lit(death))
            n["persons only on archived pages"] += 1
        elif path.startswith("/content/"):
            # 2005-2008: the content follows the links of the head (the last of them "Impressum"); the name first
            bs = cms_content(bs)
            slug = named(bs[0].text) if bs else None
        else:
            heads = [b.text for b in bs if b.kind == "h" and b.level <= 3] + \
                    [b.text for b in [b for b in bs if b.kind != "figure"][:3] if b.kind == "p"]
            found = {named(h) for h in heads} - {None}
            if len(found) == 1:
                slug = found.pop()
            elif found:
                run.log(f"{rel}: several persons named: {sorted(found)}")
        if target:
            for t in ([target] if isinstance(target, str) else target):
                add(t, JLO + "describedAt", archived)
            n["archived pages of texts and portraits"] += 1
            continue
        if not slug:
            n["archived pages about no person, text or portrait"] += 1
            run.log(f"archived page about no person: {rel}")
            continue
        add(person(slug), JLO + "describedAt", archived)
        n["archived pages of persons"] += 1
        run.log(f"archived page of {slug}: {rel}")
        if article:
            add(article, JLO + "describedAt", archived)
        # the header line of the person, compared
        for b in bs:
            hd = header(b.text) if b.kind in ("p", "h") else None
            if hd and (not hd["prefix"] or named(hd["prefix"]) == slug):
                for p_ in ("birthDate", "deathDate"):
                    cur = [str(o.value) for s_, pp, o in data if str(s_) == person(slug) and str(pp) == JLO + p_]
                    years = lambda v: set(re.findall(r"\d{4}", v or ""))
                    if years(hd[p_]) != years(" ".join(cur)):
                        run.log(f"{rel}: {p_} {hd[p_]!r}, the current page: {cur}")
                        n["archived pages with other life dates"] += 1
                break

        def skipped_old(b, rel=rel):
            run.log(f"{rel}: left out: {b.text[:100]}")

        for mode, cat, b in entries(bs, None, skipped_old):
            k = cite_key(b.text)
            w = works_of[slug].get(k) or archived_works.get((slug, k))
            if not w:
                # the same title (the entries were reformatted: numbers, publishers, pages): the first 20 letters,
                # among several the same year, then the first 25 letters
                title = cite_key(re.split(r"\. |, | \[| \(", b.text.strip(), maxsplit=1)[0])
                same = [x for x in works_of[slug] if len(k) >= 12 and x[:20] == k[:20]] or \
                    [x for x in works_of[slug] if len(title) >= 10 and x.startswith(title)]
                ys = set(re.findall(r"\b1[5-9]\d\d\b", b.text))
                if len(same) > 1 and ys:
                    same = [x for x in same if years_of[works_of[slug][x]] & ys] or same
                if len(same) > 1:
                    same = [x for x in same if x[:25] == k[:25]] or same
                close = same or difflib.get_close_matches(k, list(works_of[slug]), n=1, cutoff=0.9)
                if close and len({x[:25] for x in close}) == 1:
                    # one work, or the same work in two bibliographies of the person (Bendavid: the current one and
                    # Bourel's): all of them
                    for x in close[1:]:
                        add(works_of[slug][x], JLO + "describedAt", archived)
                    w = works_of[slug][close[0]]
                    n["archived entries close to a current one"] += 1
                    run.log(f"close: {b.text[:70]!r} = {close[0][:50]!r}")
            if w:
                add(w, JLO + "describedAt", archived)
                n["archived entries of current works"] += 1
                continue
            about = mode == "lit" or (cat is not None and ABOUT.search(cat.lower()))
            w = new_work("haskala.net/" + rel.removesuffix(".html"), slug, re.sub(r"^•\s*", "", b.text), cat,
                         [], archived, about)
            archived_works[(slug, k)] = w
            n["works only on archived pages"] += 1

    for k, c in sorted(n.items()):
        run.log(f"{k}: {c:,}")
    run.note(f"{n['persons with a page']} persons with a page and {n['persons of the portraits']} of the portraits; "
             f"{n['articles']} articles; works: {n['works: bibliography']} of bibliographies, "
             f"{n['works: about the person']} about the persons in the bibliographies, {n['works: literature']} of "
             f"the literature, {n['texts with a page']} texts with a page, {n['portraits']} portraits. 2019: "
             f"{n['2019 persons replaced']} persons replaced, {len(gnd)} GND links carried over. Archived pages: "
             f"{n['archived pages of persons']} of persons, {n['archived pages of texts and portraits']} of texts and "
             f"portraits; {n['archived entries of current works']:,} entries of current works, "
             f"{n['works only on archived pages']} works, {n['texts only on archived pages']} texts and "
             f"{n['persons only on archived pages']} person only there.")
    run.write_turtle("haskala-net.ttl.gz", data)
    run.write_turtle("haskala-net-gnd-2019.ttl.gz", gnd)
