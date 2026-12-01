# Decisions

One file per decision, numbered in order. A decision is changed by a new record that supersedes the old
one (the old one stays, with `Status: superseded by NNNN`). Each record: status, date, context, decision,
consequences. Short is better than complete; link to the documentation that has the details.

| No. | Decision | Date |
|---|---|---|
| [0001](0001-roles-and-hosts.md) | Roles: Frankfurt runs, Mannheim develops; mannheim.judaicalink.org as the Mannheim platform | 2026-10-07 |
| [0002](0002-uris.md) | We keep coining data.judaicalink.org URIs; demonstrators rewrite them | 2026-10-07 |
| [0003](0003-judaicalink-data-repository.md) | One universal repository `judaicalink-data` for generation, catalogue and decisions | 2026-10-07 |
| [0004](0004-complete-catalogue.md) | Our catalogue is complete, with changelog and the version identical to Frankfurt | 2026-10-07 |
| [0005](0005-dumps-archive-and-mannheim.md) | ~~Dumps: archive.judaicalink.org for preservation, mannheim.judaicalink.org/dumps for newer versions~~ (superseded by 0019) | 2026-10-07 |
| [0006](0006-graphs-and-meta.md) | One file = one named graph = dataset IRI; `-meta` files with provenance | 2026-10-05 |
| [0007](0007-complementary-and-superseding-datasets.md) | Prefer complementary datasets; fix by superseding, never by editing published dumps | 2026-10-05 |
| [0008](0008-facts-about-records.md) | Facts are stated about records and about the entity they concern | 2026-10-06 |
| [0009](0009-entity-pages.md) | Entity pages: one set at a time, core classes, precedence, IRI lifecycle (amended by 0022) | 2026-10-06 |
| [0010](0010-nli-exception.md) | ~~Exception: legacy NLI entity pages are not carried over~~ (superseded by 0022) | 2026-10-06 |
| [0011](0011-reproducible-generation.md) | Generators are deterministic and independent of their earlier output | 2026-10-06 |
| [0012](0012-language.md) | Everything in English | 2026-10-07 |
| [0013](0013-catalogue-format.md) | Catalogue entry format: datasets, versions (stable pointer), changelog; only slug, title, author, license required | 2026-10-08 |
| [0014](0014-locations-dataindex-finder.md) | Locations only as prefixes; `dataindex.json` and the dataset finder; entries reach catalogues by copying | 2026-10-08 |
| [0015](0015-dumps-clean-start.md) | Clean start of the dumps: dumps-clean versions plus richer earlier ones (stable), single files, built by checksum | 2026-10-09 |
| [0016](0016-data-access-outside.md) | SPARQL endpoint, demonstrators and data access are not part of judaicalink-data | 2026-10-10 |
| [0017](0017-slug-stolpersteine.md) | Slugs name the dataset (namespace chosen separately); `stolperstein` renamed to `stolpersteine` | 2026-10-10 |
| [0018](0018-generator-framework.md) | Generator framework (accepted 2026-10-12) | 2026-10-10 |
| [0019](0019-dumps-locations-equal.md) | Dumps locations are equal, none permanent; files of a version never change; the git history is the permanent record; pruning possible; public dumps lean, the rest in the store (amended by 0021) | 2026-10-11 |
| [0020](0020-kg-complements-into-the-framework.md) | The kg-complements datasets in the framework: groupings (15 → 7 datasets and a new compact-memory version), ontology terms as pull requests to judaicalink-ontology, `jl:occupationURI`, order | 2026-10-12 |
| [0021](0021-store-and-inputs-area.md) | The store is the dumps (only published files); inputs that are not published live in an inputs area `<source>/<name>/` with `input.toml` | 2026-10-12 |
| [0022](0022-entity-pages-in-the-framework.md) | Entity pages: sets are versions of `ep`; groups by a fresh closure of identity links (same key joins, no guards); merges (`jl:mergedInto`, oldest IRI kept) and splits by comparison with the previous set; deprecated record IRIs as closure nodes; no NLI exception | 2026-10-12 |
| [0023](0023-correction-datasets.md) | Correction datasets (kind `correction`): additions as data, deletions as SPARQL Update (`-deletions.ru.gz`), applied after all other datasets | 2026-10-12 |
| [0024](0024-which-fix-for-which-error.md) | Which fix for which error: a systematic error of one dataset → a new version of it (fixes as parameters); single findings → correction datasets; new facts → complements | 2026-10-12 |
| [0025](0025-record-classes-and-wikidata-links.md) | Classes of untyped records in a complement `record-classes` (automated; first the yivo articles, by their Wikidata class or life dates); yivo articles linked to Wikidata in the linkset `ls-yivo-wikidata` | 2026-10-12 |
| [0026](0026-haskala-from-the-database.md) | haskala made from the Drupal database of 2015, true to the database (all nodes, fields, terms and the schema; terms in `data/haskala/vocab/`, IRIs from the database keys); 2019 IRIs replaced, their GND links carried over | 2026-10-13 |
| [0027](0027-store-beside-the-old-dumps.md) | The store is published in `archive.judaicalink.org/store/`, beside the old `/dumps/`, which stays for now | 2026-10-13 |
| [0028](0028-user-agent.md) | One User-Agent `JudaicaLink-data (https://judaicalink.org)` for every request (`jl.fetch`); overrides by the generator or per host in `local.toml` (proposed) | 2026-10-15 |
| [0029](0029-identity-from-our-linksets.md) | Identity on the entity pages only from our linksets (by key, with rules); external sources (Wikidata, VIAF, LC, GeoNames, GND, DBpedia) kept on file as datasets, trusted and described; VIAF linked unless dates contradict (proposed) | 2026-10-16 |
| [0030](0030-dcterms-only.md) | Dublin Core: only `dcterms:`, also where a source uses the elements; a run that writes `dc:` fails | 2026-10-18 |
| [0031](0031-wikipedia-dbpedia-per-language.md) | Wikipedia and DBpedia are one source per language; one dataset `dbpedia` with `data/dbpedia/en/`, `data/dbpedia/de/`; other languages only as links | 2026-10-18 |
| [0032](0032-identity-declarations.md) | Identity declared per dataset in the catalogue (`identity`); link quality measured per dataset and property, a threshold for joining; identifier patterns, hub check, one record per dataset (proposed) | 2026-10-18 |
| [0033](0033-withdrawn-datasets.md) | A dataset with `withdrawn` is left out of the stable inputs, the cascade, the entity pages and the loaders; its versions stay; 2014links withdrawn | 2026-10-19 |
| [0034](0034-footprints-from-the-api.md) | footprints made from the Footprints API, true to the API (four levels, terms in `data/footprints/vocab/`, IRIs from the API ids); persons classed in `record-classes`; the 2024 IRIs replaced by the records they stood for (several: a split) | 2026-10-25 |
| [0035](0035-dates-edtf.md) | Normalised dates: `xsd:date`/`gYearMonth`/`gYear` where the value fits, else EDTF (LC datatype); a source's normalised form is stated by the record dataset | 2026-10-25 |
| [0036](0036-several-places-through-geonames.md) | Places joined through GeoNames may hold several records of one dataset (city and administrative unit); other unions keep one record per dataset | 2026-10-26 |
| [0037](0037-judged-linksets.md) | Links of a unit below the threshold may be judged one by one (rules, then an LLM); the correct ones form a linkset of their own (methods `rule-based`, `llm-judged`), which joins | 2026-10-26 |
| [0038](0038-facts-per-class.md) | The facts of an entity page per class (works, organisations, subjects), chosen as for persons: first record by precedence, values that belong together from one record | 2026-10-26 |
| [0039](0039-occupations-in-one-dataset.md) | Occupations are the GND's subject headings: `gnd` links them (`jl:occupationURI`), the dataset `occupations` describes them and the older `data/occupation/` IRIs (linked to them); no IRIs of our own, no entity pages | 2026-10-31 |
| [0040](0040-pictures-of-entries.md) | Pictures of entries are files of the catalogue (`catalog/pictures/<slug>/`); `picture` is a path relative to `catalog/`; the sites copy them with the entries | 2026-10-31 |
| [0041](0041-pruning.md) | Pruning: per dataset the oldest, the newest and one version per month stay published, with the stable version and the inputs of the newest versions; a pruned version leaves the catalogue entry (its changelog stays), its files move to the private pruned area | 2026-10-31 |
| [0042](0042-stated-place-links-first.md) | The place IRI of an entity page: a link stated by a source (Wikidata included) before one derived from the text of a place (geo-enriched, records-normalized); the text stays that of the first record | 2026-11-10 |
| [0043](0043-stable-inputs.md) | Generators read the stable versions of other datasets; a fixed version is declared in `PINNED` with its reason; `generate` warns about outdated inputs, `add-version` refuses them (`--allow-old-inputs`), `check-catalog` lists them and the stable versions made from them | 2026-11-10 |
| [0044](0044-place-texts-by-our-sources.md) | Place texts are linked to the places our sources state for them (two thirds of the records), else to the place our data names most often (three times the next); population only among places our data does not name; Wikidata is the benchmark, not evidence | 2026-11-10 |
| [0045](0045-conflicts.md) | Conflicting statements of the records of one person are quality annotations (`dcterms:type "conflict"`, `jl:onProperty`, the records as targets) in the dataset `conflicts`, made after ep; years more than a year apart, settlements more than 25 km apart | 2026-11-10 |
| [0046](0046-hebrew-dates.md) | Hebrew dates are normalised to the Gregorian calendar: the Hebrew year that puts the date into the given Gregorian year; without a day the month as an EDTF interval; only the year where the date is ambiguous (Tevet, Adar in a leap year) | 2026-11-11 |
| [0047](0047-haskala-net-a-dataset-of-its-own.md) | haskala.net is a dataset of its own (`haskala-net`, CC0), made from the current pages at Potsdam and the archived haskala.net; every resource links its pages; values and citations as given, of the biographies only the beginning, pictures linked; 2019 IRIs replaced, GND links carried over; `haskala` leaves the persons out (amends 0026) | 2026-11-12 |
| [0048](0048-unlisted-datasets.md) | Unlisted datasets (`unlisted` in the catalogue): versions in the store and the page on the sites, but in no list, sitemap, finder list or knowledge graph; reached only by a direct link | 2026-11-12 |
| [0049](0049-texts-and-images-with-attribution.md) | Texts and images with their own attribution are resources (`jl:Text`, `jl:Image`), linked by object properties named by role (`jl:hasText`, `jl:hasAbstractText`, `jl:hasImage`); never next to the value property for the same text or picture; where an image file is, is not part of the model (ours link the files at the source) | 2026-11-12 |
| [0050](0050-one-dataset-coins-a-namespace.md) | One dataset coins a namespace (among the current datasets; a replacement takes it over; the longest sub-path decides); `namespaces` lists only what a dataset coins; others only add to existing IRIs, except replacement statements (`dcterms:isReplacedBy`) | 2026-11-26 |
| [0051](0051-matched-links-for-sources-without-identifiers.md) | Sources without identifiers: we match their records to an authority (only against independent sources: the dumps of GeoNames, GND; never Wikidata), rules first, then judged; the result is a dataset `<source>-<authority>` that states `owl:sameAs` and is a linking input (cascade, `ls-<authority>`); first `rujen-geonames` | 2026-11-26 |
| [0052](0052-meta-only-from-committed-sources.md) | A `-meta` is rendered only from committed sources: `add-version` and `render-meta` refuse uncommitted changes to the entry (apart from the size, checksum and triples of its `-meta` files), `vocabulary.toml`, `agents.toml` and the run records, as before to the framework; `render-meta --force` corrects the commit a `-meta` names (amends 0018) | 2026-12-01 |
