"""The evidence for judging the GeoNames place of the rujen articles the rules do not decide (input of the judging,
not of the generator).

python3 evidence.py <store> <geonames dump dir> <out.jsonl>

For every rujen article about a place for which the rules of match.py leave several candidates (ambiguous), one in
another district (check), or none, the beginning of the article and the candidates: those of the rules, else the
populated places in the same region (and district) whose name is similar (a ratio of at least 0.75 between the folded
Cyrillic names, or between the transliterations), at most four. Per candidate its names, kind, region, district,
population, coordinates, and the distance to the seat of the district the header names (a seat of the region whose
name begins like the district). One JSON object per article, in the order of the record IRIs; "i" counts them.
"""

import difflib
import gzip
import importlib.util
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from jl.rdf import RDF, RDF_TYPE, read_triples  # noqa: E402
from jl.turtle import PREFIXES  # noqa: E402

_spec = importlib.util.spec_from_file_location("match", Path(__file__).with_name("match.py"))
match = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(match)

RUJEN = "rujen/2026-11-26/rujen.ttl.gz"
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяіїєґў",
              ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "i", "k", "l", "m", "n", "o", "p", "r", "s", "t",
               "u", "f", "h", "ts", "ch", "sh", "shch", "", "i", "", "e", "yu", "ya", "i", "i", "e", "g", "u"]))
LATIN = (("ł", "l"), ("sz", "sh"), ("cz", "ch"), ("rz", "zh"), ("ż", "zh"), ("w", "v"), ("y", "i"), ("j", "i"),
         ("kh", "h"), ("x", "ks"), ("’", ""), ("'", ""), ("-", " "))


def ratio(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio() if a and b else 0


def translit(s):
    return "".join(TR.get(c, c) for c in match.key(s))


def latin(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    for a, b in LATIN:
        s = s.replace(a, b)
    return s


def km(a, b, c, d):
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return round(6371 * 2 * math.asin(math.sqrt(h)))


def similar(gn, p):
    """Populated places in the region (and district) with a similar name; never linked by rule."""
    cc, feat = p["cc"], gn.feat
    regs = [w for k, w in p["terms"] if k == "region"]
    dists = [w for k, w in p["terms"] if k == "district"]
    if not regs and not dists:
        return []
    sk, lat, out = match.fold(p["name"]), translit(p["name"]), []
    for g in gn.by_cc.get(cc, ()):
        f = feat[g]
        units1 = gn.adm1.get((cc, f["a1"]), set())
        if regs and not match.adm_match(regs[0], units1):
            continue
        if dists and not match.adm_match(dists[0], units1 | gn.adm2.get((cc, f["a1"], f["a2"]), set())):
            continue
        best = max([ratio(sk, match.fold(n)) for n in f["cyr"]] + [ratio(lat, latin(f["name"])), ratio(lat, latin(f["ascii"]))])
        if best >= 0.75:
            out.append((-best, g))
    return sorted(g for _b, g in sorted(out)[:4])


def seat_of(gn, cc, a1, word):
    """The seat of the district the header names: a seat in the region whose name begins like the district; a district
    seat (PPLA2, then PPLA3) before a regional one, then the larger population."""
    w = match.fold(word)
    found = []
    for g in gn.by_cc.get(cc, ()):
        f = gn.feat[g]
        if f["a1"] != a1 or f["fcode"] not in ("PPLA", "PPLA2", "PPLA3", "PPLC"):
            continue
        for n in f["cyr"] + [f["name"]]:
            n = match.fold(n)
            k = 0
            while k < min(len(n), len(w)) and n[k] == w[k]:
                k += 1
            if len(n) >= 4 and k >= max(4, len(n) - 1):
                found.append((("PPLA2", "PPLA3", "PPLA", "PPLC").index(f["fcode"]), -f["pop"], g))
                break
    return gn.feat[min(found)[2]] if found else None


def unit_name(gn, cc, a1, a2=""):
    for g in gn.by_unit.get((cc, a1, a2), ()):
        f = gn.feat[g]
        return (f["ru"] or [f["name"]])[0]
    return ""


def main(store, dump, out):
    store, dump = Path(store), Path(dump)
    gn = match.GeoNames(dump / "allCountries.zip", dump / "alternateNamesV2.zip")
    gn.by_unit = {}
    for g in sorted(gn.feat):
        f = gn.feat[g]
        if f["fcode"] in ("ADM1", "ADM2"):
            gn.by_unit.setdefault((f["cc"], f["a1"], f["a2"] if f["fcode"] == "ADM2" else ""), []).append(g)
    typed, text_of, value = set(), {}, {}
    for s, p, o in read_triples(store / RUJEN):
        if p == RDF_TYPE and o == PREFIXES["schema"] + "Place":
            typed.add(str(s))
        elif p == PREFIXES["jl"] + "hasText":
            text_of[str(s)] = str(o)
        elif p == RDF + "value":
            value[str(s)] = o.value
    i = 0
    with open(out, "w", encoding="utf-8") as w:
        for s in sorted(typed):
            text = value.get(text_of.get(s))
            if text is None:
                continue
            p = match.parse(text)
            if p["kind"] != "place":
                continue
            outcome, cands, _via, _mismatch = match.match(gn, p)
            if outcome == "unique":
                continue
            why = outcome
            if outcome == "none":
                cands = similar(gn, p)
                why = "fuzzy"
                if not cands:
                    continue
            dist = [wd for k, wd in p["terms"] if k == "district"]
            cs = []
            for g in cands:
                f = gn.feat[g]
                c = {"geonames": g, "name": f["name"], "ru": sorted(set(f["ru"]))[:3], "kind": f["fcode"],
                     "region": unit_name(gn, f["cc"], f["a1"]), "district": unit_name(gn, f["cc"], f["a1"], f["a2"]) if f["a2"] else "",
                     "population": f["pop"], "lat": f["lat"], "lon": f["lon"]}
                if dist:
                    st = seat_of(gn, f["cc"], f["a1"], dist[0])
                    if st:
                        c["km_to_district_seat"] = km(f["lat"], f["lon"], st["lat"], st["lon"])
                        c["district_seat"] = st["name"]
                cs.append(c)
            w.write(json.dumps({"i": i, "record": s, "header": text[:320], "why": why, "candidates": cs},
                               ensure_ascii=False) + "\n")
            i += 1
    print(f"{i} articles to judge", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:])
