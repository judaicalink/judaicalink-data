# 0048 Unlisted datasets: published, but reached only by a direct link

Status: accepted · Date: 2026-11-12 · Amends [0013](0013-catalogue-format.md), [0014](0014-locations-dataindex-finder.md)

## Context

A dataset may be ready before it should be announced: haskala-net is to be shown to the University of Potsdam,
which runs haskala.net, before it becomes part of the catalogue and the knowledge graph. Showing it needs its files
and its dataset page to be online.

## Decision

- **The catalogue field `unlisted`** (text: why). The versions go to the store and to the dumps locations as usual,
  and the dataset page is on the sites, but nothing lists or links it:
  - `jl sync-site` writes Hugo's build options into the copy of the entry (`[build] list = "never"`, `[sitemap]
    disable = true`): the page is rendered, but it is in no list of the site (catalogue, dataset cloud) and not in
    the sitemap; the page says that it is not listed yet, and asks search engines not to index it;
  - the data index marks the dataset (`"unlisted": true`); the finder does not list it, but answers a direct link
    (`?dataset=<slug>`);
  - the knowledge graph of mannheim.judaicalink.org leaves it out, and the generators of the pipeline do not read it
    until it is listed.
- **Listing it** is removing the field, then `jl sync-site` and the usual steps.

## Consequences

- The address of the page and of the files is public: unlisted is not secret.
- Frankfurt takes over entries by hand; an unlisted entry is not offered to them.
