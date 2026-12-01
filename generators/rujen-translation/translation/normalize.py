"""Deterministic clean-up of the translations: out/ (model output, unchanged) -> final/ (one file per package).

1. Headwords: the English headword (the capitals at the start of an article, or of part #1) is set to the
   transliteration of the Russian headword (translit.py, guidelines section 4) when both have the same number of
   words; its later mentions in the same article (in normal case) follow.
2. Cross-references (`X, см. Y.`): the target is written as the target article's English headword in normal case,
   when the target is a headword of rujen.
3. Corpus-wide forms: a name written with E- where the corpus also has the Ye- form of the same name (the rule:
   ye at the start of a word); "St. Petersburg" -> "Saint Petersburg"; "Erets Israel" -> "Eretz Israel".
Prints what it changed (counts) and writes final/changes.tsv (package, name, kind, old, new).
"""
import re
from collections import Counter
from pathlib import Path

from check import blocks
from translit import headword, word

D = Path(__file__).parent
HEAD_RU = re.compile(r"[А-ЯЁ][А-ЯЁ'’-]*(?: [А-ЯЁ][А-ЯЁ'’-]*)*(?=[ ,(]|$)")
HEAD_EN = re.compile(r"[A-Z][A-Z'’-]*(?: [A-Z][A-Z'’-]*)*(?=[ ,(]|$)")
XREF_RU = re.compile(r"^([А-ЯЁ][^,]*), см\. ([^.]+)\.?$")
KEEP_E = {"Erenburg", "Ehrenburg", "Er", "Elo", "Evsektsiya"}  # established English forms, not E/Ye variants
XREF_EN = re.compile(r"^(.*?), see (.+?)\.?$")


def title(s):
    return "-".join(" ".join(w.capitalize() for w in part.split(" ")) for part in s.split("-"))


def main():
    pkgs = sorted(p.stem for p in (D / "packages").glob("p*.txt"))
    ru = {p: blocks(D / "packages" / (p + ".txt")) for p in pkgs}
    en = {p: blocks(D / "out" / (p + ".txt")) for p in pkgs}
    changes = []

    # 1. headwords
    heads = {}  # Russian headword (as written) -> English headword
    for p in pkgs:
        for n, r in ru[p].items():
            if "#" in n and not n.endswith("#1"):
                continue
            mr, me = HEAD_RU.match(r), HEAD_EN.match(en[p].get(n, ""))
            if not mr or not me:
                continue
            new = headword(mr.group(0))
            old = me.group(0)
            if new != old and len(new.split()) == len(old.split()) and len(new.split("-")) == len(old.split("-")):
                e = new + en[p][n][len(old):]
                ot, nt = title(old), title(new)
                if ot != nt:
                    e = re.sub(r"\b%s\b" % re.escape(ot), nt, e)
                en[p][n] = e
                changes.append((p, n, "headword", old, new))
                old = new
            heads.setdefault(mr.group(0), old)

    # 2. cross-references
    for p in pkgs:
        for n, r in ru[p].items():
            mr = XREF_RU.match(r.strip())
            me = XREF_EN.match(en[p].get(n, "").strip())
            if not mr or not me:
                continue
            target = heads.get(mr.group(2).strip().upper())
            if target and title(target) != me.group(2).strip():
                en[p][n] = "%s, see %s." % (me.group(1), title(target))
                changes.append((p, n, "xref", me.group(2).strip(), title(target)))

    # 3. corpus-wide forms
    text = "\n".join(t for p in pkgs for t in en[p].values())
    words = Counter(re.findall(r"\b[A-Z][a-z]+\b", text))
    ru_e = set()
    for p in pkgs:
        for r in ru[p].values():
            for w in re.findall(r"\b[ЕЁ][а-яё]+", r):
                y = word(w).capitalize()           # Yefim
                ru_e.add("E" + y[2:])                # Efim
    e_forms = {w: "Ye" + w[1:] for w in words
               if w in ru_e and w not in KEEP_E and ("Ye" + w[1:]) in words}
    # variants of names from Russian words: й as i, -ий as -iy/-ii, е after a vowel as ye -> the canonical form
    variants = {}
    canonical = {word(w).capitalize() for p in pkgs for r in ru[p].values() for w in re.findall(r"\b[А-ЯЁ][а-яё]{2,}", r)}
    for p in pkgs:
        for r in ru[p].values():
            for w in set(re.findall(r"\b[А-ЯЁ][а-яё]{2,}", r)):
                canon = word(w).capitalize()
                lw = w.lower()
                alts = {
                    word(lw.replace("й", "\x00")).replace("\x00", "i").capitalize(),
                    word(re.sub(r"ий$", "\x01", lw)).replace("\x01", "iy").capitalize(),
                    word(re.sub(r"ий$", "\x01", lw)).replace("\x01", "ii").capitalize(),
                    re.sub(r"(?<=[aeiouy])e", "ye", canon, count=0),
                }
                for alt in alts:
                    if alt != canon and alt in words and canon in words and alt not in KEEP_E and alt not in canonical and words[canon] > words[alt]:
                        variants[alt] = canon
    for a_ in list(variants):
        if variants[a_] in variants:
            del variants[a_]
    fixed = [(re.compile(r"\bSt\. Petersburg\b"), "Saint Petersburg"), (re.compile(r"\bErets Israel\b"), "Eretz Israel"),
             (re.compile(r"\b([Tt])heatre(s?)\b"), r"\1heater\2")]
    if variants:
        fixed.append((re.compile(r"\b(%s)\b" % "|".join(map(re.escape, sorted(variants)))), lambda m: variants[m.group(1)]))
    if e_forms:
        fixed.append((re.compile(r"\b(%s)\b" % "|".join(map(re.escape, sorted(e_forms)))), lambda m: e_forms[m.group(1)]))
    for p in pkgs:
        for n, t in en[p].items():
            u = t
            for rx, rep in fixed:
                u = rx.sub(rep, u)
            if u != t:
                en[p][n] = u
                changes.append((p, n, "form", "", ""))

    out = D / "final"
    out.mkdir(exist_ok=True)
    for p in pkgs:
        (out / (p + ".txt")).write_text("".join("=== %s\n%s\n" % (n, en[p].get(n, "")) for n in ru[p]), encoding="utf-8")
    (out / "changes.tsv").write_text("".join("\t".join(c) + "\n" for c in changes), encoding="utf-8")
    print(Counter(c[2] for c in changes), "E->Ye names:", len(e_forms), "variants:", len(variants))
    (out / "variants.tsv").write_text("".join("%s\t%s\n" % kv for kv in sorted(variants.items())), encoding="utf-8")


if __name__ == "__main__":
    main()
