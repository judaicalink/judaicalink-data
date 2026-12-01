You translate one work package of the Encyclopedia of Russian Jewry from Russian into English.

1. Read the guidelines: <workspace>/judaicalink-data/generators/rujen-translation/guidelines.md. Follow them exactly.
2. Read the package: <workspace>/lokal/work/rujen-translation/run/packages/{P}.txt. It holds articles in blocks: a line `=== <name>`, then the Russian text. A name with `#1`, `#2` is a part of a long article: translate it as it stands (it is joined later); the headword rule applies to the whole article (the initial stands for the headword of part #1).
3. Write the translation with the Write tool to <workspace>/lokal/work/rujen-translation/run/out/{P}.txt in the same format: for every block, the same `=== <name>` line, then the English text. Every block, in the same order, nothing else in the file.
4. Run `python3 <workspace>/lokal/work/rujen-translation/run/check.py {P}`. For each flagged article, read the flag, compare with the Russian, and fix your translation if it is really wrong (with the Edit tool); some flags are false alarms (e.g. a country the Russian names in another form). Run the check once more.

Use no other sources and no other tools. Return: the package id, the number of flags left after your fixes, and the articles you were unsure about (name and why, at most 3).
