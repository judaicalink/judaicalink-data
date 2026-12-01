# 0054 The data state of a version: the dates of its external inputs

Status: proposed (built 2026-12-01) · Date: 2026-12-01 · Amends [0018](0018-generator-framework.md), [0021](0021-store-and-inputs-area.md) · Needs [0055](0055-input-descriptions-in-the-repository.md)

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
    API answers, vocabularies of others). Its `date` is the state of the source: the date of the export or dump, the
    day of the crawl or of the requests; for archived pages, the times of the captures. An EDTF date or interval
    (`"2014"`, `"2018-02/2018-07"`, `"2026-10-19/2026-10-20"`).
  - `made`: made by us outside the framework (the full-text bundle, the list of OCR files, the cascades of the
    authority datasets, the verdicts of language models, the translation of rujen). It names what its content was
    made from, `from = [...]` (`inputs:<source>/<name>`, `<slug>/<version>`); what it only selected with is not
    named (the cascade names its answers, not the dumps it resolved identifiers in). Its date is part of the
    provenance but not of the data state: it can be made again at any time.
- **External inputs whose files we do not keep** are described all the same (no file table): the OCR XML of Compact
  Memory (`compact-memory/ocr-xml-2020-06-15`, `from` of the full-text bundle and the OCR list), and the Wikidata and
  Wikipedia answers of each cascade (`web-caches/cascade-<date>`, dated from the start of the lookups' cache to the
  day of the cascade; their files are part of the cascade input).
- **The bases of a version** are found from its run record: its external inputs, the external inputs reached
  through its made inputs (following `from`), and the versions of our datasets it read, directly or through made
  inputs. The walk stops at our datasets. Not bases:
  - the corrections applied to its inputs (0023): they only take statements away;
  - the inputs a generator reads only to choose records or to keep or replace IRIs: the generator declares them,
    `SELECTION = ("linked_*", "previous", …)` (patterns of input names), and the run record keeps them as
    `selection`. They stay in the provenance (`prov:used`). The run records made before this decision got their
    `selection` by hand, per version (a `previous` that a generator transformed stays a basis).
- **The data state of a version** is the interval from the earliest to the latest date of what it rests on: the
  dates of the external inputs reached and the data states given by hand, following the bases of the bases. If
  `compact-memory` rests on files of 2020, its state is 2020; a `cm-tagme` made in 2026 from a Wikipedia dump of
  2023 and that version of `compact-memory` has the state 2020/2023. Datasets made together that read each other
  (the authority datasets) share their bases.
- **In the `-meta`**: every input a version read, and the inputs reached through `from`, as a `prov:Entity`
  `http://data.judaicalink.org/inputs/<source>/<name>` (not dereferenceable) with its title, `dcterms:source` where
  its origin is a URL; an external input with its date as data state, a made input with `dcterms:created` and
  `prov:wasDerivedFrom` (inputs and versions). The generation `prov:used` the inputs it read; the comments stay. The
  kind is not stated as such: an external input has a data state, a made one `prov:wasDerivedFrom`. The data state of the version (and of an external
  input) as `jl:dataStateStart` and `jl:dataStateEnd`, typed by precision (`xsd:date`, `xsd:gYearMonth`,
  `xsd:gYear`); not `dcterms:temporal`, which is the time the content is about. `render-meta --all` renders in the
  order of the dependencies; correcting the date or kind of an input means a commit and `render-meta --all` (0053).
- **Versions without a run record that names their bases** (made before the framework) get their data state by hand
  in the version table of the entry, `data_state` (EDTF), with the evidence in a changelog entry. This is the only
  place where it is stored instead of derived; `jl check-catalog` warns when a run record names bases as well. Where
  only an upper bound is known (the date of the file), it is that date.
- **Display**: the catalogue page lists for every version its data state and its bases (external inputs with title
  and date, our dataset versions with their data state); the head of the page shows the data state of the stable
  version ("Data state: 2020-06-15"). Only dates: the state is not judged. Made inputs appear in the `-meta` and,
  later, in a view of the provenance (below).

## Consequences

- Done on 2026-12-01: `kind` for the 98 inputs (10 made: the five cascades, the full-text bundle and the OCR list,
  the two sets of verdicts, the rujen translation; the others external, among them the vocabularies of others and
  our ontology fetched at a commit), the dates of external inputs corrected to the state of the source where they
  were the day of the file or of receiving it (`rujen/crawl-2014`: 2014; the Wayback inputs: the capture times),
  six new external inputs without files, `SELECTION` in 13 generators and `selection` in 39 run records,
  `data_state` for 32 legacy versions (jre and ubffm-persons: the date of their files), all `-meta` rendered
  again.
- `jl check-inputs` requires `kind`, a valid date, `from` for made inputs with resolvable references (none for
  external ones); `jl check-catalog` checks `data_state` and that the state of every version can be computed.
- The ontology gets `jl:dataStateStart` and `jl:dataStateEnd` (judaicalink-ontology, branch `data-state`).
- `jl sync-site` writes `data/datastates.json` (state and bases of every version) for the catalogue pages of
  web.judaicalink.org. The dataset pages, the dataset list and the dashboard of mannheim.judaicalink.org show the
  data state of the loaded version from its `-meta`.
- Built in `src/jl/datastate.py` (`States`: `bases`, `state`, `closure`, `order`), `src/jl/meta.py`,
  `src/jl/inputs.py`, `src/jl/versions.py`; tests in `tests/test_datastate.py`.
- **Proposed, not built: a view of the provenance graph.** Per version (and per dataset, its stable version): our
  dataset versions as nodes, the made inputs between them, the external inputs as leaves with their dates; edges
  from `from`, from the inputs of the run records and from the dataset versions read, selection inputs drawn
  differently (dashed) and corrections left out. Data: the `-meta` files (inputs as `prov:Entity`, `prov:used`,
  `prov:wasDerivedFrom`), so it can be drawn from the loaded graph on mannheim.judaicalink.org (a page
  `/datasets/<slug>/provenance`, as a layered graph from the leaves at the left to the version at the right), or
  generated by `jl` as a static SVG per version for the catalogue pages. For `ep`, with about 40 datasets, it shows
  the datasets folded and only their states.
