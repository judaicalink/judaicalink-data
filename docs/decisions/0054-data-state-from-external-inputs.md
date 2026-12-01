# 0054 The data state of a version: the dates of its external inputs

Status: accepted · Date: 2026-12-01 · Amends [0018](0018-generator-framework.md), [0021](0021-store-and-inputs-area.md) · Needs [0055](0055-input-descriptions-in-the-repository.md)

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
    day of the crawl or of the requests. Pages fetched from a web archive (the Wayback Machine) are a crawl of the
    archive: their date is the day we fetched them; the times of the captures belong to the content, like the date of
    an article, and stay in the manifest and in the archived IRIs (changed on 2026-12-01: first the times of the
    captures, which dated haskala-net back to 2005). An EDTF date or interval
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
  through its made inputs (following `from`), and the versions of our other datasets it read, directly or through
  made inputs. The walk stops at other datasets. Not bases:
  - the corrections applied to its inputs (0023): they only take statements away;
  - the inputs a generator reads only to choose records or to keep or replace IRIs: the generator declares them,
    `SELECTION = ("linked_*", "previous", …)` (patterns of input names), and the run record keeps them as
    `selection`. They stay in the provenance (`prov:used`). The run records made before this decision got their
    `selection` by hand, per version;
  - an earlier version of the same dataset. If the generator only read it for its IRIs (it is in `selection`), it
    is no basis at all; if the version was made from it (rujen from the crawl in rujen 2020-09-28, sosy from its
    API answers of 2022), the bases of that version are the bases of this one. Either way the page notes it ("Made
    from version …", "Reads version … to keep its IRIs"), so that a dataset never rests on itself.
- **The data state of a version** is the interval from the earliest to the latest date of what it rests on: the
  dates of the external inputs reached, following the bases of the bases. If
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
- **Versions without a run record that names their inputs** (made before the framework) name what they rest on in
  the version table of the entry, `rests_on = [...]` (the references of `from`: `inputs:<source>/<name>`,
  `<slug>/<version>`). Their sources are described as external inputs like any other, also when nothing of them is
  on file (a live API on the day of the run, a local Fuseki of 2018): every version rests on external inputs or
  other datasets, and its data state is derived, never stored. `jl check-catalog` warns when a run record names
  inputs as well. Where only an upper bound is known (the date of the file), the input has that date. Not resting
  on anything: our ontology, vocabulary and agents (no data state).
- **Display**: the catalogue page lists for every version its data state and its bases (external inputs with title
  and date, our dataset versions with their data state); the head of the page shows the data state of the stable
  version, for an interval only its years ("Data state: 2020-06-15", "Data state: 2014 – 2026"). Only dates: the state is not judged. Made inputs appear in the `-meta` and,
  later, in a view of the provenance (below).

## Consequences

- Done on 2026-12-01: `kind` for the 98 inputs (10 made: the five cascades, the full-text bundle and the OCR list,
  the two sets of verdicts, the rujen translation; the others external, among them the vocabularies of others and
  our ontology fetched at a commit), the dates of external inputs corrected to the state of the source where they
  were the day of the file or of receiving it (`rujen/crawl-2014`: 2014; the Wayback inputs: the capture times),
  six new external inputs without files, `SELECTION` in 13 generators and `selection` in 39 run records,
  the data state of 32 legacy versions, all `-meta` rendered again. The same day, after a first look at the pages:
  the legacy versions got `rests_on` instead of a date by hand, with 27 new external inputs (the crawls of rujen,
  yivo and stolpersteine of 2020 as files, copied from their versions; the other sources without files), the earlier
  versions of the same dataset became no bases, and `ep` declares its previous version as `SELECTION`. Changed by
  it: the GND in the local Fuseki of 2017/18 is dated 2017 (the snapshot is unknown), so dbpedia-persons and
  gnd-persons start in 2017, not 2017-03 and 2017-04; the NLI export is dated 2019-01 (at hand by 2019-01-04).
- `jl check-inputs` requires `kind`, a valid date, `from` for made inputs with resolvable references (none for
  external ones); `jl check-catalog` checks `rests_on` and that the state of every version can be computed.
- The ontology gets `jl:dataStateStart` and `jl:dataStateEnd` (judaicalink-ontology, branch `data-state`).
- `jl sync-site` writes `data/datastates.json` (state, bases and notes of every version) for the catalogue pages of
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
