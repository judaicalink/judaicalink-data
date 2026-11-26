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

With all off, all files are the same as in 2020-09-28.
"""

import shutil

from jl.rdf import IRI, RDF, RDF_TYPE, Literal
from jl.turtle import PREFIXES

INPUTS = {"previous": "rujen-translation/2020-09-28", "rujen": "rujen/2026-11-26"}
PARAMS = {"drop_untranslated": True, "drop_not_in_rujen": True, "text_resources": True}

DATA = "http://data.judaicalink.org/data/"
TEXT = IRI(PREFIXES["jl"] + "Text")
VALUE = IRI(RDF + "value")
TRANSLATION_OF = IRI(PREFIXES["schema"] + "translationOfWork")
HAS_TEXT = PREFIXES["jl"] + "hasText"

ABSTRACTS = {"rujen-en-abstract-translations.ttl", "rujen-de-abstract-translations.ttl"}


def generate(run):
    p = run.params
    records, texts = None, {}
    if p["drop_not_in_rujen"] or p["text_resources"]:
        records = set()
        for s, pr, o in run.triples("rujen"):
            records.add(s)
            if pr == HAS_TEXT:
                texts[s] = o
    if not p["drop_not_in_rujen"]:
        records = None
    for path in run.inputs("previous"):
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
