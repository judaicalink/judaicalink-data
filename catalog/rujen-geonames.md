+++
slug = "rujen-geonames"
title = "The places of the Encyclopedia of Russian Jewry in GeoNames"
author = "Kai Eckert"
date = "2026-11-26"
example = "http://data.judaicalink.org/data/rujen/bondarevo"
kind = "linkset"
method = ["rule-based", "llm-judged"]
inputs = ["rujen"]

[identity]   # the properties that state identity, and towards which sources (decision 0032)
"owl:sameAs" = ["geonames"]

[license]
name = "CC0"
uri = "https://creativecommons.org/publicdomain/zero/1.0/"
image = "https://mirrors.creativecommons.org/presskit/buttons/88x31/png/cc-zero.png"

[generator]
repo = "https://github.com/judaicalink/judaicalink-data"
path = "generators/rujen-geonames"

[files]
"rujen-geonames-decisions.tsv.gz" = "For every place of rujen: linked or not, the GeoNames id, and why (the rule, or the judgement with its reason)."
+++

The places of the Encyclopedia of Russian Jewry (rujen) linked to GeoNames by rules and, where the rules leave
several candidates, by a large language model: automatic linking, not checked by people.

<!--more-->

rujen gives no identifiers for its places. Every article about a place begins with its name, kind, district, region
and country ("КУТКИ, село в Славутском р-не Хмельницкой обл. (Украина)"). A place is linked to the GeoNames place of
that name in that country and region (and district, where GeoNames knows it) if there is exactly one; a district or
region seat is the one GeoNames marks as such. Where several places remain, or the name differs slightly, a language
model read the article's header and the candidates (names, region, district, population, distance to the district
seat) and chose one, or none (decision 0051). Matched against GeoNames only, never against Wikidata or other sources
that may have taken links from JudaicaLink. Cross-references and places that no longer exist are not linked. The file
of decisions gives the outcome and the reason for every place.
