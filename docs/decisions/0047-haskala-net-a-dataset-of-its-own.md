# 0047 haskala.net is a dataset of its own, made from its pages

Status: accepted · Date: 2026-11-12 · Amends [0026](0026-haskala-from-the-database.md)

## Context

The dataset `haskala` held two sources: the database of the Library of Haskala and the 32 persons of haskala.net, the
online lexicon of the Jewish Enlightenment of the University of Potsdam (ed. Christoph Schulte), from a list of 2019
with GND data added by hand. Nothing showed which statement came from which: Peter Beer had the birth years 1758 (the
GND enrichment of 2019) and 1764 (haskala.net) in one record. haskala.net is a site of its own with much more than the
list: biographies by named authors, bibliographies (about 900 entries), literature, edited sources and portraits. It
moved from haskala.net (2003-2018, three generations of the site, archived by the Internet Archive) to the website of
the University of Potsdam.

## Decision

- **A dataset `haskala-net`** (kind records), made from the pages: the current site at Potsdam and the archived
  haskala.net. Not several graphs in `haskala`: a graph is the unit of provenance (0006, 0018), and a second source
  with its own authors, licence situation and generation is a dataset.
- **Namespace `data/haskala-net/`**, IRIs from the addresses of the current site: persons `person/<page>`, articles
  `article/<page path>`, works of a page `work/<page path>/<n>` (in the order of the page), texts and portraits with a
  page of their own `work/<page path>`. The 2019 IRIs (`data/haskala/<name>`) are `dcterms:isReplacedBy` the persons;
  their GND links are carried over in a file of their own, as for the library persons (0026).
- **Every resource links its pages:** `jl:describedAt` the page at Potsdam (the German one: the English pages have
  the same content) and the archived pages of haskala.net (the latest capture of each address). Works link the pages
  that list them.
- **As the pages give it:** life dates, places and occupations as in the header line of a person's page (normalising
  is left to records-normalized), each bibliography entry as its citation (`dcterms:bibliographicCitation`, also the
  label: the entries follow several citation styles, titles are not cut out), the heading of its part of the
  bibliography as `dcterms:type`. The current site is the source; the archived pages add what it no longer has, and
  differences are logged, not stated.
- **Not the full texts:** biographies, commentaries and notes are their authors' texts. Of a biography, the person has
  the beginning (whole sentences up to 900 characters, as for djh) as a text with its authors and citation
  (`jl:hasAbstractText`, [0049](0049-texts-and-images-with-attribution.md)); the articles name the authors and the
  citation the site asks for, and link the pages.
- **Pictures are linked, not copied:** `jl:hasImage` ([0049](0049-texts-and-images-with-attribution.md)), the image
  file on the site at Potsdam with its caption and credit line as given.
- **Licence CC0** for the data (facts, citations, links and the beginnings of the biographies), decided 2026-11-12;
  the University of Potsdam is asked first, also whether the full texts may be included (under CC0, or under a
  licence of the site such as CC BY).
- **The relation of a work to a person** follows the part of the page: the bibliography gives `jl:hasPublication`;
  literature, reviews, letters to the person and a work dedicated to the person give `dcterms:subject`. The few
  pages that present a text or a portrait are listed in the generator with the person as author or subject, and
  checked against the pages.
- `haskala` leaves out the haskala.net persons from its next version on.

## Consequences

- records-normalized, the entity pages, conflicts and the showcase Library of Haskala (jlma-haskala, which reads
  `haskala-net.ttl.gz` of haskala) read `haskala-net` in addition.
- Peter Beer: haskala-net gives 1764 (as haskala.net does), the GND 1758; the conflict is between two named sources.
