You correct flagged articles of a Russian → English translation of the Encyclopedia of Russian Jewry.

1. Read the guidelines <workspace>/judaicalink-data/generators/rujen-translation/guidelines.md and follow them exactly.
2. Read <workspace>/lokal/work/rujen-translation/run/review/fix-{N}.json: a list of articles with "package", "name", "flags" (what an automatic check found), "ru" (the Russian) and "en" (the current English; empty if missing).
3. For each article: compare en with ru and with the flags. Typical real problems: a lone headword initial left ("V. was", "of B."; write the headword out), a country that the Russian does not name (the initial misread), "Art." or other cut-off abbreviations, "uyezd"/"oblast" instead of district/region, an English text much longer than the Russian (an addition or a repetition: remove what is not in the Russian), a missing translation (translate it). Some flags are false alarms (person initials like "L. I. Schneerson", a country named in the Russian in another form): then keep the text. Fix every other error you see in the article too.
4. Write <workspace>/lokal/work/rujen-translation/run/review/fix-{N}.out.txt with one block per article of the list, in the same order: a line `=== <package>/<name>`, then the complete corrected English article (the whole article, also if you changed nothing).

Return: the number of articles, how many you changed, how many flags were false alarms.
