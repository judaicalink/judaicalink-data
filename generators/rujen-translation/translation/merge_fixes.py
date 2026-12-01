"""Merge review/fix-N.out.txt (blocks `=== <package>/<name>`) into out/<package>.txt, replacing those blocks."""
import sys
from pathlib import Path
from check import blocks

D = Path(__file__).parent
fixes = {}
for f in sorted((D / "review").glob("fix-*.out.txt")):
    for key, text in blocks(f).items():
        p, n = key.split("/", 1)
        fixes.setdefault(p, {})[n] = text
done = 0
for p, fx in sorted(fixes.items()):
    order = [n for n in blocks(D / "packages" / (p + ".txt"))]
    cur = blocks(D / "out" / (p + ".txt"))
    for n, t in fx.items():
        if n not in order:
            sys.exit("unknown block %s/%s" % (p, n))
        if t.strip():
            cur[n] = t
            done += 1
    (D / "out" / (p + ".txt")).write_text("".join("=== %s\n%s\n" % (n, cur.get(n, "")) for n in order), encoding="utf-8")
print(done, "blocks merged into", len(fixes), "packages")
