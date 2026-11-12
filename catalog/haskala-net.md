+++
slug = "haskala-net"
title = "haskala.net – Haskala in Biographies"
author = "Kai Eckert"
date = "2026-11-12"
website = "https://www.uni-potsdam.de/de/haskala/"
example = "http://data.judaicalink.org/data/haskala-net/person/beer"
namespaces = ["haskala-net", "haskala"]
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
