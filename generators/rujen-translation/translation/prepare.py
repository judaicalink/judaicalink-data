"""Split the Russian articles of rujen into work packages for the translators.

Package format (input and output alike): one block per article, `=== <name>` on a line of its own, then the text.
Articles longer than LONG characters are split at sentence ends into parts `<name>#1`, `<name>#2`, … (joined again
after translation). Packages hold up to SIZE characters, in the order of the names (deterministic).
"""
import gzip, json, re, sys
from pathlib import Path

STORE = Path(__file__).resolve().parents[3] / "store"
SRC = STORE / "rujen/2026-11-26/rujen.ttl.gz"
OUT = Path(__file__).parent / "packages"
SIZE, LONG = 24000, 12000

subj = re.compile(r'^<http://data\.judaicalink\.org/data/rujen/text/([^>/]+)>\s*$')
val = re.compile(r'^\s+rdf:value "((?:[^"\\]|\\.)*)"@ru')


def articles():
    out, cur = {}, None
    for line in gzip.open(SRC, "rt", encoding="utf-8"):
        m = subj.match(line)
        if m:
            cur = m.group(1)
            continue
        m = val.match(line)
        if m and cur:
            out[cur] = json.loads('"' + m.group(1) + '"').replace("\n", " ").strip()
            cur = None
    return out


def split(text):
    parts, cur = [], ""
    for s in re.split(r"(?<=[.;])(?=\s*[А-ЯЁA-Z«(0-9])", text):
        if cur and len(cur) + len(s) > LONG:
            parts.append(cur)
            cur = ""
        cur += s
    return parts + [cur] if cur else parts


def main():
    arts = articles()
    units = []
    for name in sorted(arts):
        t = arts[name]
        if len(t) > LONG:
            units += [("%s#%d" % (name, i), p.strip()) for i, p in enumerate(split(t), 1)]
        else:
            units.append((name, t))
    OUT.mkdir(exist_ok=True)
    pk, size, n = [], 0, 0
    def flush():
        nonlocal pk, size, n
        if pk:
            n += 1
            (OUT / ("p%04d.txt" % n)).write_text("".join("=== %s\n%s\n" % u for u in pk), encoding="utf-8")
        pk, size = [], 0
    for u in units:
        if size and size + len(u[1]) > SIZE:
            flush()
        pk.append(u)
        size += len(u[1])
    flush()
    print(len(arts), "articles,", len(units), "units,", n, "packages")


if __name__ == "__main__":
    main()
