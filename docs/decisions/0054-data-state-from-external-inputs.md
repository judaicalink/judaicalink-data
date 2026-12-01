# 0054 The data state of a version: the dates of its external inputs

Status: proposed · Date: 2026-12-01 · Amends [0018](0018-generator-framework.md), [0021](0021-store-and-inputs-area.md) · Needs [0055](0055-input-descriptions-in-the-repository.md)

## Context

The id and date of a version say when we made it, not of when its data is. A new version often only means a better
generator: `compact-memory` 2026-10-12 holds the state of Compact Memory of 2020-06-15 (one delivery of UB Frankfurt:
MODS records, page table, OCR XML). Its inputs do not show this either: the full-text bundle and the list of OCR files
are dated 2026-10-05, the day we made them from that delivery, and the OCR XML (about 1 TB) is no input at all.

The provenance is recorded, but it ends in prose: the `-meta` describes each input of the inputs area in a comment,
and an input made by us names what it was made from only in its `origin` text. Between our own datasets the
provenance is structured (`prov:wasDerivedFrom` the versions used).

A reader should see at a glance of when the data of a version is. The date says that by itself; we neither judge the
state (no "outdated") nor promise updates.

## Decision

- **Two kinds of inputs** (`kind` in `input.toml`, required):
  - `external`: content that comes from outside, delivered, crawled or fetched from an API (exports, dumps, crawls,
    API caches, vocabularies of others). Its `date` is the state of the source: the date of the export or dump, the
    day of the crawl or of the requests.
  - `made`: made by us outside the framework (the full-text bundle, the list of OCR files, the cascade of the
    authority datasets). It names what it was made from, `from = [...]`, in the reference forms of generator inputs
    (`inputs:<source>/<name>/`, `<slug>/<version>`). Its date is part of the provenance but not of the data state:
    it can be made again at any time.
- **External inputs whose files we do not keep** are described all the same (`input.toml` without a file table; the
  description says where the files are): the OCR XML of Compact Memory becomes `compact-memory/ocr-xml-2020-06-15`,
  external, and the inputs made from it name it in `from`.
- **The bases of a version** are what it rests on, found from its run record: its external inputs, the external
  inputs reached through its made inputs (following `from`), and the versions of our datasets it used, directly or
  through made inputs. The walk stops at our datasets: `ep` lists datasets, `cm-tagme` lists `compact-memory`, and
  `compact-memory` lists its external inputs.
- **The data state of a version** is the interval from the earliest to the latest date of its bases: the dates of the
  external inputs and the data states of the dataset versions. It goes up the chain: if `compact-memory` rests on
  files of 2020 and 2021, its state is 2020/2021; a `cm-tagme` made in 2026 from a Wikipedia dump of 2023 and that
  version of `compact-memory` has the state 2020/2023.
- **In the `-meta`**: every input of a version as a `prov:Entity` with an IRI (`http://data.judaicalink.org/inputs/
  <source>/<name>`, not dereferenceable for unpublished inputs), title, kind, date and `prov:wasDerivedFrom` for made
  inputs; the generation `prov:used` them (the comments stay). The data state as two properties of the ontology on
  the version (start and end, `xsd:date`); not `dcterms:temporal`, which is the time the content is about.
  `render-meta --all` renders in the order of the dependencies, so that every version finds the state of the versions
  it used; correcting the date or kind of an input means `render-meta --all` again (0053).
- **Versions without a run record of their inputs** (legacy versions: djh, jre, yivo, ubffm-persons, cm-tagme 2021,
  …) get their data state by hand in the version table of the entry, `data_state`, an EDTF date or interval
  (`"2018-10-22"`, `"2020-06-15/2021-01-19"`), with the evidence in the changelog or the description. This is the
  only place where it is stored instead of derived; `import-files` with a run record that names described inputs
  replaces it.
- **Display**: the catalogue page lists for every version its bases (external inputs with title and date, our datasets
  with their data state) and the data state of the version; the head of the page shows the data state of the stable
  version ("Data state: 2020"). Made inputs appear only in a view of the provenance graph: our datasets as nodes, the
  external inputs as leaves with their dates, the made inputs between them.

## Consequences

- Once: `kind` for the inputs of the inputs area (most are external; made are at least the Compact Memory full-text
  bundle and OCR file list and the cascade inputs, whose Wikidata and Wikipedia answers come from the API caches),
  `from` for the made ones, the external input for the OCR XML, `data_state` for the legacy versions; then
  `render-meta --all`.
- `jl check-inputs` requires `kind`, `from` for made inputs and resolvable references in it; `jl check-catalog`
  checks `data_state`.
- The ontology gets the two properties of the data state; the dashboard of mannheim.judaicalink.org can show the data
  state per dataset from the `-meta`.
- Not built yet.
