"""rujen-geonames: the GeoNames place of each rujen article about a place, by rules and judged (decision 0051).

rujen names no identifiers for its places. This dataset states owl:sameAs <https://sws.geonames.org/<id>/> for an
rujen place where
- the rules of match.py find exactly one GeoNames place with its name in its country, region and district (seat of
  a district or region where the header says so), or
- the judging chose a candidate (inputs:rujen/geonames-verdicts-2026-11-26: the articles the rules leave with several
  candidates, with one in another district, or with similar names only, made by evidence.py and judged by an LLM by
  instruction.md; "none" and "undecidable" are left out).
Matched only against GeoNames itself, not against Wikidata or other sources that may have taken our data.
Writes the links and rujen-geonames-decisions.tsv.gz: for every rujen place the outcome and why.
"""

import csv
import gzip
import io
import json
from collections import Counter

from jl.generator import GeneratorError, load_shared
from jl.rdf import IRI, RDF, RDF_TYPE
from jl.turtle import PREFIXES

match = load_shared("rujen-geonames", "match")

GEONAMES = "inputs:geonames/dump-2026-10-15/"
INPUTS = {"rujen": "rujen/2026-11-26", "all_countries": GEONAMES + "allCountries.zip",
          "alternate_names": GEONAMES + "alternateNamesV2.zip",
          "verdicts": "inputs:rujen/geonames-verdicts-2026-11-26/verdicts.jsonl"}
PARAMS = {}

PLACE = PREFIXES["schema"] + "Place"
SAME_AS = IRI(PREFIXES["owl"] + "sameAs")
HAS_TEXT = PREFIXES["jl"] + "hasText"
VALUE = RDF + "value"


def places(run):
    """rujen place -> the text of its article."""
    typed, text_of, value = set(), {}, {}
    for s, p, o in run.triples("rujen"):
        if p == RDF_TYPE and o == PLACE:
            typed.add(str(s))
        elif p == HAS_TEXT:
            text_of[str(s)] = str(o)
        elif p == VALUE:
            value[str(s)] = o.value
    return {s: value[text_of[s]] for s in sorted(typed) if s in text_of and text_of[s] in value}


def generate(run):
    gn = match.GeoNames(run.input("all_countries"), run.input("alternate_names"))
    run.log(f"GeoNames: {len(gn.feat):,} places and units")
    verdicts = {}
    with open(run.input("verdicts"), encoding="utf-8") as f:
        for line in f:
            v = json.loads(line)
            verdicts[v["record"]] = v
    links, rows, stats, used = [], [], Counter(), set()
    for s, text in places(run).items():
        p = match.parse(text)
        if p["kind"] != "place":
            reason = {"see": "a cross-reference", "gone": "no longer a place of its own",
                      "nocountry": "no country in the header"}[p["kind"]]
            rows.append((s, "not matched", "", reason))
            stats[f"not matched: {reason}"] += 1
            continue
        outcome, cands, via, mismatch = match.match(gn, p)
        if outcome == "unique":
            g = cands[0]
            how = "rule: " + ("the former name" if via == "former name" else "the name") + " in its country and region"
            links.append((s, g))
            rows.append((s, "linked", g, how))
            stats["linked by rule"] += 1
            continue
        v = verdicts.get(s)
        if v is not None:
            used.add(s)
        if v is None:
            rows.append((s, "left out", "", f"rule: {outcome}, not judged"))
            stats[f"left out: {outcome}, not judged"] += 1
            continue
        if v["verdict"] in ("none", "undecidable"):
            rows.append((s, "left out", "", f"judged {v['verdict']}: {v['reason']}"))
            stats[f"left out: judged {v['verdict']}"] += 1
            continue
        g = v["verdict"]
        f = gn.feat.get(g)
        if f is None or f["fc"] != "P" or f["cc"] != p["cc"]:
            raise GeneratorError(f"{s}: the verdict {g} is no populated place in {p['cc']}")
        links.append((s, g))
        rows.append((s, "linked", g, f"judged ({outcome}): {v['reason']}"))
        stats["linked by judging"] += 1
    unused = sorted(set(verdicts) - used)
    if unused:
        run.log(f"{len(unused)} verdicts for places the rules now decide or that are gone, e.g. {unused[0]}")
    run.write_turtle("rujen-geonames.ttl.gz",
                     [(IRI(s), SAME_AS, IRI(f"https://sws.geonames.org/{g}/")) for s, g in links])
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(["place", "outcome", "geonames", "why"])
    w.writerows(rows)
    with gzip.GzipFile(run.path("rujen-geonames-decisions.tsv.gz"), "wb", mtime=0) as f:
        f.write(buf.getvalue().encode("utf-8"))
    for k, n in sorted(stats.items()):
        run.note(f"{k}: {n:,}")
