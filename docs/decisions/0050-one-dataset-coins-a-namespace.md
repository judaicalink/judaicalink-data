# 0050 One dataset coins a namespace; others only add to its IRIs

Status: proposed · Date: 2026-11-26 (amends 0013)

## Context

The catalogue field `namespaces` names the namespaces a dataset coins (0013), but nothing says that only one
dataset coins a namespace, and nothing checks it. Two entries list a namespace they only add to: `rujen-translation`
(`rujen`; 15,732 of its 15,733 subjects are rujen records) and `haskala-net` (`haskala`; its 32 subjects there are
the 2019 IRIs of the haskala.net persons, about which it states only `dcterms:isReplacedBy`, 0047). `gnd` and
`dbpedia` are shared with datasets they replace. To say which datasets are about the records of another, an IRI must
lead to one dataset.

## Decision

- **One dataset coins a namespace.** Among the current datasets (not replaced, not withdrawn), every namespace
  belongs to exactly one. A dataset that replaces another takes over its namespaces. A sub-path is a namespace of its
  own (`nli/record`); the longest matching namespace decides.
- **`namespaces` lists only what a dataset coins.** Complements and linksets coin nothing, unless they make
  resources of their own (the annotations of `conflicts` and `quality-annotations`).
- **Other datasets only add to existing IRIs.** A statement about an IRI of another namespace is about a resource
  that the coining dataset has.
- **Except replacement statements.** `dcterms:isReplacedBy` may be stated about any IRI of another namespace, also
  one that its dataset no longer has. This is how IRIs that were coined in the wrong namespace are cleaned up.

## Consequences

- `rujen-translation` and `haskala-net` no longer list `rujen` and `haskala`; their `-meta` files, whose
  `void:uriSpace` follows `namespaces`, are rendered again.
- `check-catalog` checks that every namespace has one current dataset, and warns about a namespace of a replaced
  dataset that no current dataset took over. `check-catalog --subjects` reads the stable versions in the store and
  warns about subjects outside a dataset's own namespaces that the coining dataset does not have (replacement
  statements aside) and about subjects in no namespace. Published versions that fail keep their warning until their
  next version is fixed. The first one fixed: `rujen/zaglavnaya_stranitsa`, the main page of the wiki, translated in
  2020 and left out of `rujen` since 2026-10-16, dropped from `rujen-translation` 2026-11-26.
- An IRI leads to its dataset by its namespace alone, which is what a derived relation "which datasets are about the
  records of this one" needs.
