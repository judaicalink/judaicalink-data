# 0051 Sources without identifiers: matched links in a dataset of their own

Status: proposed · Date: 2026-11-26 · Extends [0037](0037-judged-linksets.md)

## Context

The entity pages join records through the identifiers the sources state (0029, 0032). rujen states none: its 7,446
places and 8,283 persons joined nothing but the 28 articles Wikidata links (P10278), since interlinks no longer counts.
0037 judges identifiers a source states; here there are none to judge, and the targets are not yet in our authority
datasets, so a linkset of 0037 (which only links what these have) cannot reach them.

## Decision

- **We match the records to an authority** and state the result in a dataset of its own, `<source>-<authority>`
  (kind `linkset`, methods `rule-based` and, where judged, `llm-judged`): `owl:sameAs` the authority's IRI, declared
  as identity in its catalogue entry. It is a linking input like the statements of a source: the cascade selects the
  targets, the linkset of the authority (`ls-geonames`, …) links them, and its unit is measured like any other (0032).
- **Only against independent sources.** We match against the authority's own data (the dumps of GeoNames, GND), never
  against Wikidata or other sources that may have taken their links from JudaicaLink.
- **Rules first, then judged** (as in 0037): the rules link where exactly one candidate fits; the cases they leave
  (several candidates, a contradiction, only similar names) are judged by an LLM by one instruction; "none" and
  "undecidable" are left out. The evidence, the instruction and the verdicts are an input (inputs area), so the
  generator is deterministic; the version holds a decisions file with the outcome and reason for every record.
- First: `rujen-geonames` (rujen places to GeoNames: name, country, region, district, the seat of a district or region).

## Consequences

- rujen places join the GeoNames places and, through them, the places of our other datasets.
- Cross-references of rujen ("…, см. …") are not matched; whether they are the same place as their target is open.
