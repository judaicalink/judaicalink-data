# rujen-translation: generator history

English and German translations of the rujen labels and abstracts (Google Translate), by Kai Eckert.

## History

- 2020-09-28: judaicalink-labs command `generate_rujen_translation.py` (unofficial Google Translate client, with CSV
  caches), last change before the run `39f04c2`; a fix (`af59323`, 2020-09-29) exists only on branch `scraping`.

## Kept version 2020-09-28

**Exact** `39f04c2`: the generator's self-description (`rujen-translation-metadata.ttl`, written 2020-09-28T15:59:16Z; removed from the version 2026-10-11, 0018) recorded the commit; rebuilding from the caches on the kept rujen gives all 15,733
labels and 15,583 abstracts per language. The only differences are 293 broken literals
`"Translated(src=…, text=…)"` (147 en, 146 de) in the kept file, the bug fixed in `af59323`.

## Inputs

The kept rujen 2020-09-28 and the translation caches (four CSV files; not in the dumps since 0015, kept on the labs
VM and in the private backup). Google Translate is external.

## Reproduction

**Reproducible from the caches** (backup); not from scratch (non-deterministic service).

## Original files

`original/` holds copies of the files below, unchanged unless noted, under `<repository>@<commit>/<path>`. They are the record of what was used; they are not run from here.

| File | Repository | Commit (date, author) | Note |
|---|---|---|---|
| [`labs/data/management/commands/generate_rujen_translation.py`](https://github.com/judaicalink/judaicalink-labs/blob/39f04c243cacadc2d12e602a8b1b0929d115413a/labs/data/management/commands/generate_rujen_translation.py) | judaicalink-labs | `39f04c2` (2020-09-28, Kai Eckert) |  |
| [`labs/data/management/commands/_dataset_command.py`](https://github.com/judaicalink/judaicalink-labs/blob/39f04c243cacadc2d12e602a8b1b0929d115413a/labs/data/management/commands/_dataset_command.py) | judaicalink-labs | `39f04c2` (2020-09-28, Kai Eckert) | file last changed in `af44b31` (2020-09-28) |

## Framework generator (2026-10-12)

`generate.py` makes a new version from 2020-09-28 (decision 0024). Fix `drop_untranslated` (default on): the 293
broken abstracts are the printed result object of the client, `"Translated(src=en, dest=de, text=<the Russian
original>, …)"`, nothing was translated (wrong source language); they are dropped, 15,583 abstracts per language
remain. The caches are not in the inputs area (labs VM, private backup), so the translations are not made again. The
label files are copied unchanged; with the fix off, the version has the same 62,925 triples as 2020-09-28 (checked).

Fix `drop_not_in_rujen` (default on, 2026-11-26, decision 0050): translations of resources that rujen does not have
are dropped. The 2020 run translated every label of the crawl of 2020, which held the main page of the wiki
(`Заглавная_страница`, `rujen/zaglavnaya_stranitsa`: "Home page", "Startseite"). rujen leaves the main page out since
2026-10-16 (`drop_main_page`), but rujen-translation 2026-10-12 was made from the translations of 2020 alone, without
rujen as an input, so nothing removed its labels. The generator now reads rujen (`rujen/2026-10-18`) and keeps only its
resources: 2 triples less (62,630), the abstracts were not affected.

## Version 2026-11-26

`text_resources` (default on): a translated article is a text of its own (decision 0049), as the article is in rujen
2026-11-26: `data/rujen-translation/text/<name>/<lang>`, a `jl:Text` with `rdf:value` (`@en`, `@de`) and
`schema:translationOfWork` the text of rujen (`data/rujen/text/<name>`), instead of `jl:hasAbstract` on the record. The
translations of the labels stay on the records (`skos:prefLabel`). The dataset coins the namespace
`rujen-translation` (decision 0050). Made together with rujen 2026-11-26, which it reads.

## Version 2026-11-28

`english_claude` (default on, decision 0052): the English is a new translation by Claude, made in the workspace on
2026-11-27/28 (`PLAN-2026-11-27-rujen-translation.md`) and stored as the input `inputs:rujen/translation-en-2026-11-28`.

- **How:** the 15,729 texts of rujen 2026-11-26 in 494 work packages of up to 24,000 characters (articles over 12,000
  characters in parts, joined by the generator); Claude Haiku 5.5 subagents translated each package following
  [`guidelines.md`](guidelines.md) (task, headwords, abbreviation tables, transliteration, Jewish terms, recurring
  sentences) and ran the check (`translation/check.py`: missing blocks, Cyrillic, length ratio, forbidden variants, a
  country the Russian does not name, a lone initial, the headword); 119 articles still flagged were corrected by
  Claude Sonnet 5.5; `translation/normalize.py` set the headwords and the targets of "see …" to the transliteration of
  the Russian and made name forms uniform across the corpus (logged in the input). Prompts, scripts and the workflow
  are in [`translation/`](translation/) (paths shortened to `<workspace>`).
- **Quality:** blind review by Claude Opus 5.5 against the Russian, 30 random articles: 4.2 of 5, 2 with an error
  of meaning; Google 2020 on 20 articles: 1.6, 18 with an error.
- **Labels:** derived from the English texts (`english_label`): the headword in capitals at the start, in normal
  case, with the given names that follow it up to the first bracket or comma ("Karabchievsky, Yuri Arkadyevich").
  4 records get the transliteration of their Russian label (no text, or no headword at the start: `obl.`,
  `rostov-na-donu` as Rostov-on-Don, `zabluduv`, a stray `soch.:…`).
- **German** is unchanged (Google 2020).
