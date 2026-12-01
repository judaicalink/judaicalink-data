"""rujen-translation: a new version made from the version 2020-09-28 with two systematic errors fixed (decision 0024).

Fix (parameter drop_untranslated, default on): 293 abstracts (147 en, 146 de) are not translations but the printed
result object of the translation client, "Translated(src=en, dest=de, text=<the Russian original>, ...)": the source
language was detected wrongly, nothing was translated (the bug fixed in the labs generator af59323, after the run).
They are dropped; the Russian original is in rujen. The translation caches that could make them again are not in the
inputs area (labs VM, private backup), and a new run of the service would not be reproducible.

Fix (parameter drop_not_in_rujen, default on): translations of resources that rujen does not have are dropped
(decision 0050: a complement only adds to existing IRIs). The 2020 run translated every label of the crawl of 2020,
which held the main page of the wiki (rujen/zaglavnaya_stranitsa, "Home page"); rujen leaves it out since 2026-10-16.

Change (parameter text_resources, default on, 2026-11-26): a translated article is a text of its own (decision 0049),
data/rujen-translation/text/<name>/<lang>: a jl:Text with rdf:value and schema:translationOfWork the text of rujen
(data/rujen/text/<name>), instead of jl:hasAbstract on the record. The translations of the labels stay on the records.

Change (parameter english_claude, default on, 2026-11-28, decision 0052): the English is the translation by Claude
(inputs:rujen/translation-en-2026-11-28, made with guidelines.md and translation/), not Google's: the texts of all
articles of rujen (parts <name>#N joined), and the labels derived from them: the headword at the start of the English
article in normal case, "Abakan", "Karabchievsky, Yuri Arkadyevich" (the given names that follow the headword in
capitals, up to the first bracket or comma); a record without a text or without a headword at the start of it gets
the transliteration of its Russian label (guidelines, section 4). German stays the translation of 2020.

With all off, all files are the same as in 2020-09-28.
"""

import gzip
import re

import shutil

from jl.rdf import IRI, RDF, RDF_TYPE, Literal
from jl.turtle import PREFIXES

INPUTS = {"previous": "rujen-translation/2020-09-28", "rujen": "rujen/2026-11-26",
          "english": "inputs:rujen/translation-en-2026-11-28/rujen-en.txt.gz"}
PARAMS = {"drop_untranslated": True, "drop_not_in_rujen": True, "text_resources": True, "english_claude": True}

DATA = "http://data.judaicalink.org/data/"
TEXT = IRI(PREFIXES["jl"] + "Text")
VALUE = IRI(RDF + "value")
TRANSLATION_OF = IRI(PREFIXES["schema"] + "translationOfWork")
HAS_TEXT = PREFIXES["jl"] + "hasText"
PREF_LABEL = PREFIXES["skos"] + "prefLabel"

# transliteration (guidelines.md, section 4; translation/translit.py)
T = dict(zip("абвгдежзиклмнопрстуфхцчшщыэюяё", "a b v g d e zh z i k l m n o p r s t u f kh ts ch sh shch y e yu ya e".split()))
CAPS = re.compile(r"[A-Z][A-Z'’.-]*[A-Z.](?: [A-Z][A-Z'’.-]*[A-Z.])*(?=[ ,(]|$)")
GIVEN = re.compile(r"((?: (?:[A-Z][a-z'’-]+|[A-Z]\.)){1,4})\s*(?=[(,]|$)")
ESTABLISHED = {"Ростов-на-Дону": "Rostov-on-Don"}   # Russian labels without a text whose English form is established
SMALL = {"and", "of", "the", "in", "on", "for", "de", "von", "van", "der", "la", "le", "du", "al"}

ABSTRACTS = {"rujen-en-abstract-translations.ttl", "rujen-de-abstract-translations.ttl"}


def translit_word(w):
    w = re.sub(r"[иы]й$", "y", w.lower())
    out = []
    for i, c in enumerate(w):
        if c in "её" and (i == 0 or w[i - 1] in "ьъ"):
            out.append("ye")
        elif c == "й":
            out.append("y")
        elif c in "ьъ":
            continue
        else:
            out.append(T.get(c, c))
    return "".join(out)


def normal_case(caps):
    """A headword in capitals in normal case: ABAKAN -> Abakan, BEN-GURION -> Ben-Gurion, D'ANNUNZIO -> D'Annunzio."""
    words = []
    for i, w in enumerate(caps.split(" ")):
        if i and w.lower() in SMALL:
            words.append(w.lower())
            continue
        words.append(re.sub(r"[A-Za-z]+", lambda m: m.group(0).capitalize(), w.lower()))
    return " ".join(words)


def english_label(text):
    """The label from the start of an English article, or None."""
    m = CAPS.match(text)
    if not m or not any(c.isalpha() for c in m.group(0)) or len(m.group(0)) < 2:
        return None
    head = normal_case(m.group(0).rstrip(" "))
    g = GIVEN.match(text, m.end())
    return f"{head}, {g.group(1).strip()}" if g else head


def russian_label(label):
    """The transliteration of a Russian label: АБЕЛЕВ Гарри Израилевич -> Abelev, Garri Izrailevich."""
    if label in ESTABLISHED:
        return ESTABLISHED[label]
    words = label.split()
    caps = [w for w in words if sum(c.isalpha() for c in w) > 1 and w == w.upper()]
    tr = lambda w: re.sub(r"[А-ЯЁа-яё]+", lambda m: translit_word(m.group(0)).capitalize(), w)
    if caps and words[:len(caps)] == caps and len(caps) < len(words):
        return " ".join(tr(w) for w in caps) + ", " + " ".join(tr(w) for w in words[len(caps):])
    return " ".join(tr(w) for w in words)


def read_blocks(path):
    """The English texts of the input: name -> text, the parts <name>#N joined."""
    parts = {}
    name, buf = None, []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in list(f) + ["=== \n"]:
            if line.startswith("=== "):
                if name:
                    base, _, n = name.partition("#")
                    parts.setdefault(base, []).append((int(n or 0), " ".join(buf).strip()))
                name, buf = line[4:].strip(), []
            else:
                buf.append(line.strip())
    return {k: " ".join(t for _, t in sorted(v)) for k, v in parts.items()}


def generate(run):
    p = run.params
    records, texts, ru_labels = None, {}, {}
    if p["drop_not_in_rujen"] or p["text_resources"] or p["english_claude"]:
        records = set()
        for s, pr, o in run.triples("rujen"):
            records.add(s)
            if pr == HAS_TEXT:
                texts[s] = o
            elif pr == PREF_LABEL:
                ru_labels[s] = o.value
    english = read_blocks(run.input("english")) if p["english_claude"] else None
    if not p["drop_not_in_rujen"]:
        records = None
    for path in run.inputs("previous"):
        if english is not None and path.name.startswith("rujen-en-"):
            english_file(run, path, english, texts, ru_labels, records if p["drop_not_in_rujen"] else None)
            continue
        untranslated = p["drop_untranslated"] and path.name in ABSTRACTS
        as_text = p["text_resources"] and path.name in ABSTRACTS
        if not untranslated and not as_text and records is None:
            shutil.copyfile(path, run.path(path.name))
            continue
        out, dropped, unknown = set(), 0, set()
        for s, pr, o in run.triples("previous", file=path.name):
            if untranslated and isinstance(o, Literal) and o.value.startswith("Translated(src="):
                dropped += 1
                continue
            if records is not None and s not in records:
                unknown.add(s)
                continue
            if as_text:
                original = texts.get(s)
                if original is None:
                    unknown.add(s)
                    continue
                t = IRI(DATA + "rujen-translation/text/" + str(original).split("/data/rujen/text/", 1)[1] + "/" + o.lang)
                out |= {(t, IRI(RDF_TYPE), TEXT), (t, VALUE, o), (t, TRANSLATION_OF, original)}
                continue
            out.add((s, pr, o))
        run.note(f"{path.name}: {dropped} untranslated abstracts dropped, {len(unknown)} resources not in rujen "
                 f"dropped ({', '.join(sorted(unknown)) or 'none'}), {len(out):,} triples kept.")
        run.write_turtle(path.name, out)


def english_file(run, path, english, texts, ru_labels, records):
    """The English texts or labels by Claude, for the resources the file of 2020 has (as text resources)."""
    out, derived, fallback = set(), 0, []
    if "abstract" in path.name:
        for record, original in sorted(texts.items()):
            name = str(original).split("/data/rujen/text/", 1)[1]
            if name not in english:
                fallback.append(name)
                continue
            t = IRI(DATA + "rujen-translation/text/" + name + "/en")
            out |= {(t, IRI(RDF_TYPE), TEXT), (t, VALUE, Literal(english[name], lang="en")), (t, TRANSLATION_OF, original)}
        run.note(f"{path.name}: the English texts of {len(out) // 3:,} articles (Claude); "
                 f"texts of rujen without an English one: {', '.join(fallback) or 'none'}.")
    else:
        for s, pr, o in run.triples("previous", file=path.name):
            if records is not None and s not in records:
                continue
            original = texts.get(s)
            name = str(original).split("/data/rujen/text/", 1)[1] if original else None
            label = english_label(english[name]) if name in english else None
            if label:
                derived += 1
            else:
                label = russian_label(ru_labels.get(s, ""))
                fallback.append(f"{s.rsplit('/', 1)[1]} ({label})")
            if label:
                out.add((s, IRI(PREF_LABEL), Literal(label, lang="en")))
        run.note(f"{path.name}: {derived:,} labels from the English articles, {len(fallback)} transliterated from the "
                 f"Russian label: {', '.join(fallback) or 'none'}.")
    run.write_turtle(path.name, out)
