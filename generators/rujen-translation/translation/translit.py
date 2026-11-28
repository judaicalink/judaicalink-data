"""The transliteration of the guidelines (section 4), for headwords."""
import re

T = dict(zip("абвгдежзиклмнопрстуфхцчшщыэюяё",
             "a b v g d e zh z i k l m n o p r s t u f kh ts ch sh shch y e yu ya e".split()))
VOW = "аеёиоуыэюяьъ"


def word(w):
    w = w.lower()
    w = re.sub(r"[иы]й$", "y", w)           # endings -ий, -ый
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


def headword(ru):
    """Transliterate a capitalized Russian headword (words, hyphens kept), result in capitals."""
    return re.sub(r"[А-ЯЁа-яё]+", lambda m: word(m.group(0)), ru.replace("’", "").replace("'", "")).upper()
