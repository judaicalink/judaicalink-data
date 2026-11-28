"""Collect the result of the run as one input of the generator rujen-translation (decision 0021): staging/.

rujen-en.txt.gz: final/ (normalised), all packages in order, blocks `=== <name>` (parts `<name>#N`);
rujen-en-model-output.txt.gz: out/ (the model output after the fix pass, before normalize.py), same format;
changes.tsv, variants.tsv: the log of normalize.py; unsure.tsv: the articles the translators were unsure about
(package, name, note; from the workflow journal); review/: the Opus reviews and the checks; method/: the
guidelines, prompts, scripts and the workflow script as used.
"""
import gzip, json, shutil, sys
from pathlib import Path

D = Path(__file__).parent
S = D / "staging"
JOURNAL = Path(sys.argv[1])
WORKFLOW = Path(sys.argv[2])
GUIDE = D.parents[3] / "judaicalink-data/generators/rujen-translation/guidelines.md"

shutil.rmtree(S, ignore_errors=True)
(S / "review").mkdir(parents=True)
(S / "method").mkdir()
for src, name in (("final", "rujen-en.txt.gz"), ("out", "rujen-en-model-output.txt.gz")):
    with gzip.GzipFile(S / name, "wb", mtime=0) as z:
        for p in sorted((D / src).glob("p*.txt")):
            z.write(p.read_bytes())
for f in ("changes.tsv", "variants.tsv"):
    shutil.copy(D / "final" / f, S / f)
rows = []
for line in JOURNAL.open():
    d = json.loads(line)
    r = d.get("result") if d["type"] == "result" else None
    if isinstance(r, dict) and "package" in r:
        for u in r.get("unsure") or []:
            rows.append((r["package"], u.get("name", ""), " ".join(str(u.get("why", "")).split())))
(S / "unsure.tsv").write_text("".join("\t".join(r) + "\n" for r in sorted(set(rows))), encoding="utf-8")
for f in ("wave1-review.md", "final-review.md", "accepted-flags.txt", "check-final.txt"):
    shutil.copy(D / "review" / f, S / "review" / f)
for f in ("prepare.py", "check.py", "translit.py", "merge_fixes.py", "normalize.py", "make_input.py",
          "agent-prompt.md", "fix-prompt.md"):
    shutil.copy(D / f, S / "method" / f)
shutil.copy(GUIDE, S / "method" / "guidelines.md")
shutil.copy(WORKFLOW, S / "method" / "workflow.js")
print(len(rows), "unsure notes")
