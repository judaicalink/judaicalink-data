"""Check translated packages against their input: python3 check.py [p0001 ...] (default: all with output).

Reads packages/pNNNN.txt and out/pNNNN.txt, prints per package the problems, and a summary. Flags:
missing/extra names, Cyrillic, length ratio, cut-off abbreviations, a country not in the Russian, a lone initial,
untransliterated or translated headword (first word differs from the transliteration), forbidden variants.
"""
import re, sys
from pathlib import Path

D = Path(__file__).parent
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
              "a b v g d e e zh z i y k l m n o p r s t u f kh ts ch sh shch - y - e yu ya".split()))
COUNTRIES = {"Armenia": "Армени", "Byelorussia": "Белорус|Беларус", "Belorussia": "Белорус|Беларус", "Belarus": "Белорус|Беларус",
             "Kazakhstan": "Казах", "Georgia": "Груз|Грузи", "Azerbaijan": "Азерб", "Uzbekistan": "Узбек",
             "Moldova": "Молд", "Moldavia": "Молдав", "Lithuania": "Литв|Литов", "Latvia": "Латв|Латыш", "Estonia": "Эстон|Эстл",
             "Kyrgyzstan": "Кирги", "Tajikistan": "Таджик", "Turkmenistan": "Туркм", "Bulgaria": "Болгар",
             "Hungary": "Венгр", "Romania": "Румын", "Poland": "Польш|Польск", "Ukraine": "Украин|Укр"}
FORBIDDEN = [r"\bguberniya", r"\boblast", r"\buyezd", r"\braion\b", r"\bcentre", r"\bMain in\b", r"\blips\.",
             r"\bEvil medal", r"\bECO\b", r"\bave\.", r"\bArt\. ", r"\bCit\.", r"\[sic\]", r"\bHebrew (?:population|community|school)"]


def blocks(p):
    out, name, buf = {}, None, []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.startswith("=== "):
            if name:
                out[name] = "\n".join(buf).strip()
            name, buf = line[4:].strip(), []
        else:
            buf.append(line)
    if name:
        out[name] = "\n".join(buf).strip()
    return out


def translit(w):
    w, out = w.lower(), []
    for i, c in enumerate(w):
        if c == "е" and (i == 0 or w[i - 1] in "аеёиоуыэюяьъ- "):
            out.append("ye")
        else:
            out.append(TR.get(c, c))
    return "".join(out).replace("-", "")


def check(pid):
    ru, en = blocks(D / "packages" / (pid + ".txt")), blocks(D / "out" / (pid + ".txt"))
    probs = []
    for n in ru:
        if n not in en or not en[n]:
            probs.append((n, "missing"))
            continue
        r, e = ru[n], en[n]
        if re.search("[А-Яа-яЁё]", e):
            probs.append((n, "cyrillic: " + re.search(".{0,20}[А-Яа-яЁё]+.{0,10}", e).group(0)))
        ratio = len(e) / max(len(r), 1)
        if len(r) > 80 and not 0.85 <= ratio <= 1.7:
            probs.append((n, "length ratio %.2f" % ratio))
        for f in FORBIDDEN:
            m = re.search(f, e)
            if m:
                probs.append((n, "forbidden: " + m.group(0)))
        for c, stem in COUNTRIES.items():
            if re.search(r"\b%s\b" % c, e) and not re.search(stem, r):
                probs.append((n, "country not in Russian: " + c))
        m = re.search(r"\b(?:in|from|of|to) [A-Z]\.(?!-)(?! ?[A-Z]\.)(?! ?[A-Z][a-z])", e)
        m = m or re.search(r"(?:^|[.;] )[A-Z]\. [a-z]|\b[A-Z]\.'s\b|\b[A-Z]\. (?:was|were|had|has|became|wrote|translated|completed|worked|took|lived|studied|died|graduated|published|left|moved|taught|served|emigrated|founded|received)\b|(?:Lieutenant|Captain|Major|Colonel|General|Professor|Rabbi) [A-Z]\.(?! ?[A-Z])", e)
        if m:
            probs.append((n, "lone initial: " + m.group(0)))
        if "#" not in n or n.endswith("#1"):
            hw = re.match(r"[А-ЯЁ][А-ЯЁ-]+", r)
            ew = re.match(r"[A-Z][A-Z'-]+", e)
            if hw and ew and len(hw.group(0)) > 3:
                from translit import headword
                a, b = headword(hw.group(0)).lower().replace("-", ""), ew.group(0).lower().replace("-", "")
                if a[:3] != b[:3]:
                    probs.append((n, "headword: %s -> %s" % (hw.group(0), ew.group(0))))
    extra = [n for n in en if n not in ru]
    probs += [(n, "extra") for n in extra]
    return len(ru), probs


def main():
    ids = sys.argv[1:] or sorted(p.stem for p in (D / "out").glob("p*.txt"))
    total = flagged = 0
    for pid in ids:
        n, probs = check(pid)
        total += n
        names = {p[0] for p in probs}
        flagged += len(names)
        print("%s: %d units, %d flagged" % (pid, n, len(names)))
        for name, msg in probs:
            print("   %s: %s" % (name, msg))
    print("total %d units, %d flagged" % (total, flagged))


if __name__ == "__main__":
    main()
