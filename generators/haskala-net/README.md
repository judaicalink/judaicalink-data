# haskala-net: generator history

haskala.net, the online lexicon of the Jewish Enlightenment of the University of Potsdam (ed. Christoph Schulte).

## History

- 2019 (Maral Dadvar): a list of the 32 persons of haskala.net with their GND numbers (`haskalanet_01.csv`), turned
  into RDF by `CSV-to-RDF-Haskalanet.py` and enriched with GND data by hand; part of the dataset `haskala` (versions
  2019-07-01 and 2025-03-24, and kept in 2026-10-12 as `haskala-net.ttl.gz`). The scripts are in
  `generators/haskala/original/`. The list took the life dates from the pages, the enrichment added those of the GND,
  so a record could have both (Peter Beer: 1764 and 1758).
- 2026-11-12: a dataset of its own, made from the pages (decision 0047).

## The site

haskala.net went online about 2003 and had three generations, all archived by the Internet Archive:

- 2003-2005: a FrontPage site (`/autoren.htm`, `/<name>_navigate.htm`, texts by Euchel and others);
- 2005-2008: a CMS (`/content/autoren/index.php?catId=…&subCatId=…`);
- 2009-2018: `/autoren/<key>.html` with the subpages `biographie.html`, `bibliographie.html` (and some others), from
  2016 also `/de/autoren/…` and a few English pages (`/en/haskala-protagonists/…`).

Since 2018 it is part of the website of the University of Potsdam (<https://www.uni-potsdam.de/de/haskala/>, TYPO3),
with more persons (34 with a page), longer bibliographies, edited sources and the portraits ("Haskala in Bildern").
The English pages (`/en/haskala/…`) have the German content. haskala.net itself is a parked domain now.

## Framework generator (2026-11-12)

`generate.py` (details in the docstring and in decision 0047):

- `fetch.py potsdam` and `fetch.py wayback` put the pages into the inputs area; `pages.py` reads a page into blocks
  (headings, paragraphs, list items, figures).
- Persons from the pages of "Haskala in Biographien": name, Hebrew name and other names, life dates and places and
  occupations from the header line; the picture whose caption names the person and the beginning of the biography
  as resources with their own attribution (`jl:Image`, `jl:Text`, decision 0049).
- The entries of the bibliographies and of the literature, part by part (the headings vary from page to page); a
  paragraph in a bibliography counts as an entry if it looks like one (a bullet or a number first, or a year, a
  Hebrew year, or an author before a colon); the others are logged.
- The texts and portraits with a page of their own are listed in the generator (`TEXTS`, `PORTRAITS`), with the
  captions that are checked against the pages.
- The archived pages: the latest capture of every address. Pages of the 2009-2018 generation are matched to the
  persons by the name on the person's page, the others by the name in their headings; subpages with texts and the
  portrait pages by the lists `ARCHIVED_TEXTS` and `ARCHIVED_PORTRAITS`. Their entries are compared with the current
  ones (letters and digits, case folded; a close match counts); an entry that is not on the current site becomes a
  work of its own (`work/haskala.net/<old path>/<n>`). Life dates that differ from the current page are logged.

## Inputs

`inputs:haskala-net/potsdam-2026-11-12`, `inputs:haskala-net/wayback-2026-11-12`, and `haskala/2019-07-01`
(`Haskala_enriched.ttl.gz`: the IRIs and GND links of 2019, pinned).

## Reproduction

From 2026-11-12: **reproducible** from the inputs area.

## First run (2026-11-12)

34 persons with a page (31 with the beginning of their biography, 13 with a picture), 2 persons of the portraits and
1 person only on the archived pages (Christian Wilhelm von Dohm); 40 articles; works: 811 entries of bibliographies, 7 about the persons in them, 84 of the literature, 8 texts
and 6 portraits with a page of their own; from the archived pages, 55 entries and 5 texts that the current site does
not have. 246 archived pages linked (225 of persons, 21 of texts and portraits); 83 are about the project (start
page, imprint, staff, search) and not linked. Life dates of the archived pages that differ from the current ones:
Aaron Halle-Wolfssohn, 1754 (2005-2011) against 1756 now.
