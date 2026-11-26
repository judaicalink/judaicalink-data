"""The rules that find the GeoNames place of an rujen article (shared by generate.py and evidence.py).

An article about a place begins with a header: "КУТКИ, село в Славутском р-не Хмельницкой обл. (Украина)": the name
(former names in parentheses), the kind, the district (р-н), the region (обл., край, республика, uezd), the country.
Candidates are the populated places of GeoNames (feature class P) in that country with that name (Russian, Ukrainian,
Belarusian or any Cyrillic name of GeoNames; folded: ё/е, і/и, й/и, soft signs), else with a former name of the header.
- The region must agree where GeoNames knows it (the Cyrillic names of the first-level unit; adjective forms compared
  by their common prefix: Ставропольского / Ставропольский).
- The district decides between several candidates (second-level unit, or first-level where the district is one:
  Moldova, Latvia); a single candidate in another known district goes to judging (not in Ukraine, where GeoNames has
  the districts of 2020, which merged the older ones; not where GeoNames gives the candidate no district).
- "районный центр" is the seat of a district (PPLA2), "центр … обл.", "столица" that of a region (PPLA, PPLC): this
  decides between several candidates.
- Cross-references ("…, см. …"), places that no longer exist or are part of another ("ныне в составе") and headers
  without a country are not matched.
"""

import io
import re
import zipfile
from collections import defaultdict

COUNTRY = {"Украина": "UA", "Российская Федерация": "RU", "Республика Беларусь": "BY", "Республика Белоруссия": "BY",
           "Республика Польша": "PL", "Литовская Республика": "LT", "Грузия": "GE", "Республика Молдова": "MD",
           "Латвийская Республика": "LV", "Азербайджанская Республика": "AZ", "Республика Азербайджан": "AZ",
           "Республика Узбекистан": "UZ", "Республика Казахстан": "KZ", "Эстонская Республика": "EE",
           "Туркменистан": "TM", "Республика Туркменистан": "TM", "Кыргызская Республика": "KG",
           "Турецкая Республика": "TR", "Республика Армения": "AM", "Республика Таджикистан": "TJ", "КНР": "CN"}
COUNTRY_RE = re.compile(r"\((" + "|".join(map(re.escape, sorted(COUNTRY, key=len, reverse=True))) + r")\)")
CYRILLIC = re.compile("[а-яА-ЯёЁіїєґўІЇЄҐЎ]")
FOLD = str.maketrans({"ё": "е", "є": "е", "э": "е", "і": "и", "ї": "и", "ы": "и", "й": "и", "ґ": "г", "ў": "у",
                      "ь": None, "ъ": None, "'": None, "’": None, "ʼ": None})
ADMIN_WORDS = {"область", "раион", "краи", "республика", "автономная", "обл", "уезд", "воеводство", "округ"}
ADMIN = re.compile(r"([А-ЯЁ][а-яё]+(?:-[А-ЯЁа-яё][а-яё]+)*)\s+(обл\.|области|края|крае|р-не|районе|р-на|у\.|уезде|"
                   r"воеводстве|автономного|автономном|АО)|Республик[еи]\s+([А-ЯЁ][а-яё]+(?:-[А-ЯЁ][а-яё]+)*)")
REGION_WORDS = {"обл.", "области", "края", "крае", "автономного", "автономном", "АО", "у.", "уезде"}


def key(s):
    return re.sub(r"[\s\-–—]+", " ", s.lower().replace("ё", "е")).strip(" .,")


def fold(s):
    return key(s).translate(FOLD)


def same_word(a, b):
    """Two forms of one adjective (Ставропольского / Ставропольский): a common prefix of all but the endings."""
    a, b = fold(a), fold(b)
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n >= max(4, min(len(a), len(b)) - 3)


def adm_match(word, words):
    return any(same_word(word, w) for w in words)


class GeoNames:
    """The populated places and administrative units of the countries rujen names, from the GeoNames dump."""

    def __init__(self, all_countries, alternate_names):
        self.feat = {}
        self.names = defaultdict(set)    # key -> ids
        self.fnames = defaultdict(set)   # folded key -> ids
        ccs = set(COUNTRY.values())
        with zipfile.ZipFile(all_countries) as z:
            for line in io.TextIOWrapper(z.open("allCountries.txt"), encoding="utf-8"):
                f = line.rstrip("\n").split("\t")
                if f[8] not in ccs or not (f[6] == "P" or f[7] in ("ADM1", "ADM2")):
                    continue
                gid, name, alts = f[0], f[1], f[3].split(",") if f[3] else []
                cyr = sorted({n for n in [name] + alts if CYRILLIC.search(n)})
                self.feat[gid] = {"name": name, "ascii": f[2], "fc": f[6], "fcode": f[7], "cc": f[8], "a1": f[10],
                                  "a2": f[11], "pop": int(f[14] or 0), "lat": float(f[4]), "lon": float(f[5]),
                                  "cyr": cyr, "ru": []}
                for n in cyr:
                    self.names[key(n)].add(gid)
                    self.fnames[fold(n)].add(gid)
        with zipfile.ZipFile(alternate_names) as z:
            for line in io.TextIOWrapper(z.open("alternateNamesV2.txt"), encoding="utf-8"):
                f = line.rstrip("\n").split("\t")
                if f[1] in self.feat and f[2] in ("ru", "uk", "be"):
                    g = self.feat[f[1]]
                    self.names[key(f[3])].add(f[1])
                    self.fnames[fold(f[3])].add(f[1])
                    g["cyr"].append(f[3])
                    if f[2] == "ru":
                        g["ru"].append(f[3])
        self.adm1, self.adm2 = defaultdict(set), defaultdict(set)   # (cc, a1[, a2]) -> words of their names
        for g in self.feat.values():
            g["cyr"] = sorted(set(g["cyr"]))
            if g["fcode"] in ("ADM1", "ADM2"):
                words = {fold(w) for n in g["cyr"] for w in re.split(r"[\s\-]+", n)
                         if len(w) > 3 and fold(w) not in ADMIN_WORDS}
                if g["fcode"] == "ADM1":
                    self.adm1[(g["cc"], g["a1"])] |= words
                else:
                    self.adm2[(g["cc"], g["a1"], g["a2"])] |= words
        self.adm_words = defaultdict(set)   # cc -> words of all its units
        for (cc, *_), ws in list(self.adm1.items()) + list(self.adm2.items()):
            self.adm_words[cc] |= ws
        self.by_cc = defaultdict(list)
        for gid in sorted(self.feat):
            if self.feat[gid]["fc"] == "P":
                self.by_cc[self.feat[gid]["cc"]].append(gid)

    def lookup(self, name, cc):
        ids = self.names.get(key(name), set()) or self.fnames.get(fold(name), set())
        return {g for g in ids if self.feat[g]["cc"] == cc and self.feat[g]["fc"] == "P"}

    def known(self, word, cc):
        return adm_match(word, self.adm_words.get(cc, ()))


def parse(text):
    """The header of an article about a place: kind of article, name, former names, country, admin terms, seat."""
    head = text[:600]
    if re.match(r"^[^,]{1,80},\s*см\.", head):
        return {"kind": "see"}
    if re.match(r"^[^,]{1,80},\s*ныне (в составе|не существует|часть|район|территория)", head):
        return {"kind": "gone"}
    m = COUNTRY_RE.search(head)
    if not m:
        return {"kind": "nocountry"}
    pre = head[:m.start()]
    paren = re.match(r"^([^,(]+?)\s*\(([^)]*)\)", pre)
    name = (paren.group(1) if paren else pre.split(",", 1)[0]).strip()
    former = re.findall(r"[–—-]\s*([А-ЯЁ][а-яё]+(?:[\s\-][А-ЯЁа-яё][а-яё]+)*)", paren.group(2)) if paren else []
    terms = []
    for a in ADMIN.finditer(pre):
        if a.group(3):
            terms.append(("region", a.group(3)))
        else:
            terms.append(("region" if a.group(2) in REGION_WORDS else "district", a.group(1)))
    seat = ("PPLA2" if re.search(r"районный центр|райцентр", pre) else
            "PPLA" if re.search(r"(?:обл\.|областной) центр|центр [А-ЯЁ][а-яё]+ (?:обл|края)|столица", pre) else None)
    return {"kind": "place", "name": name, "former": former, "cc": COUNTRY[m.group(1)], "terms": terms, "seat": seat}


def match(gn, p):
    """The candidates the rules leave for a parsed header: (outcome, ids, via, mismatch); outcome is unique, check
    (one candidate, in another known district), ambiguous or none."""
    cc = p["cc"]
    cands, via = gn.lookup(p["name"], cc), "name"
    if not cands:
        for f in p["former"]:
            c = gn.lookup(f, cc)
            if c:
                cands, via = c, "former name"
                break
    feat, mismatch = gn.feat, []
    for kind, word in p["terms"]:
        if kind == "region":
            if gn.known(word, cc):   # the region must agree where GeoNames knows it
                cands = {g for g in cands if adm_match(word, gn.adm1.get((cc, feat[g]["a1"]), ()))}
            continue
        inside = {g for g in cands if adm_match(word, gn.adm1.get((cc, feat[g]["a1"]), set())
                                                | gn.adm2.get((cc, feat[g]["a1"], feat[g]["a2"]), set()))}
        if inside and len(cands) > 1:
            cands = inside           # the district decides between candidates
        elif (cands and not inside and cc != "UA" and gn.known(word, cc)
              and all(feat[g]["a2"] for g in cands)):
            mismatch.append(word)    # the candidates are in another district that GeoNames knows
    if len(cands) > 1 and p["seat"]:
        codes = (p["seat"], "PPLA", "PPLC") if p["seat"] == "PPLA" else (p["seat"],)
        seats = {g for g in cands if feat[g]["fcode"] in codes}
        if len(seats) == 1:
            cands = seats
    outcome = ("check" if mismatch else "unique") if len(cands) == 1 else "ambiguous" if cands else "none"
    return outcome, sorted(cands), via, mismatch
