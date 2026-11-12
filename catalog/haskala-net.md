+++
slug = "haskala-net"
title = "haskala.net – Haskala in Biographies"
author = "Kai Eckert"
date = "2026-11-12"
website = "https://www.uni-potsdam.de/de/haskala/"
example = "http://data.judaicalink.org/data/haskala-net/person/beer"
namespaces = ["haskala-net", "haskala"]
stable = "2026-11-12"
kind = "records"
method = ["scraped", "rule-based", "curated"]

[identity]   # the properties that state identity, and towards which sources (decision 0032)
"owl:sameAs" = ["gnd"]

[license]
name = "CC0"
uri = "https://creativecommons.org/publicdomain/zero/1.0/"
image = "https://mirrors.creativecommons.org/presskit/buttons/88x31/png/cc-zero.png"

[generator]
repo = "https://github.com/judaicalink/judaicalink-data"
path = "generators/haskala-net"

[[versions]]
version = "2026-11-12"
issued = "2026-11-12"
author = "Kai Eckert"
commit = "b3e68f8f0708bf21deb73fece2a7c246e8703757"
description = "First version: made from the pages of haskala.net at the University of Potsdam and the archived haskala.net (2003-2018): 37 persons, 40 articles, about 1,000 works, the portraits; the beginnings of the biographies; pictures linked."

  [[versions.files]]
  path = "haskala-net-gnd-2019.ttl.gz"
  bytes = 632
  sha256 = "4adc224fe2a7cb9f7342016b4a1f475b64ef27dc2cd9204cb255028f4948b863"
  triples = 32

  [[versions.files]]
  path = "haskala-net.ttl.gz"
  bytes = 110714
  sha256 = "faa46080db126bfd6c7172408dade11e37867832887c4e3a0be7a94a0940e2ee"
  triples = 7614

  [[versions.files]]
  path = "haskala-net-meta.ttl.gz"
  bytes = 2968
  sha256 = "a6963f6d0677db1c59e2a43cf14f5bd12f55cbc1735e71d4759860d7d01c5054"
  triples = 90

[[changelog]]
date = "2026-11-12"
version = "2026-11-12"
author = "Kai Eckert"
text = "First version (decision 0047): the persons of haskala.net with life dates as the pages give them, the bibliographies and literature (811 and 84 entries), the texts and portraits with a page of their own, the 40 articles with their authors and citations, the beginning of each biography (up to 900 characters), the pictures linked; every resource links its page at Potsdam and its archived pages of haskala.net (246); 55 entries and 5 texts only on the archived pages. Replaces the 32 haskala.net persons of haskala (2019 IRIs), GND links carried over."
+++

The persons of haskala.net, the online lexicon of the Jewish Enlightenment of the University of Potsdam, with their
life dates, the bibliographies of their writings, the literature about them, the texts and portraits presented on the
site, and the articles of the lexicon.

<!--more-->

haskala.net (ed. Christoph Schulte, University of Potsdam) presents the protagonists of the Haskala in biographies
and bibliographies written by members of the project, together with sources edited on the site (autobiographies,
letters, essays) and portraits ("Haskala in Bildern"). It went online about 2003 at haskala.net; the site is now part
of the website of the University of Potsdam (<https://www.uni-potsdam.de/de/haskala/>), and the earlier versions are
archived by the Internet Archive.

The dataset is made from the pages of the current site, and the archived pages of haskala.net are linked. Persons,
works and portraits link the pages that describe them: the current page at Potsdam and the archived pages of
haskala.net. Of the biographies, the data holds only the beginning (at most about 900 characters), not the full
text; the articles name their authors and how to cite them. The pictures are linked where the site shows them, not
copied.

The 32 persons of haskala.net were part of the dataset `haskala` until its version 2026-10-12 (from a list of 2019);
their IRIs are replaced by the persons of this dataset, and their GND links carried over.
