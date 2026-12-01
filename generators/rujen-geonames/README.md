# rujen-geonames: generator

The places of rujen (Encyclopedia of Russian Jewry) linked to GeoNames (decision 0051): rujen names no identifiers,
so we match. New dataset (Kai Eckert, 2026-11-26).

## Files

- `match.py`: the rules (the header of an article: name, former names, kind, district, region, country; candidates
  in the GeoNames dump; region, district and seat decide). Shared by the two scripts below.
- `generate.py`: rules, then the verdicts of the judging; writes `rujen-geonames.ttl.gz` (`owl:sameAs`
  `https://sws.geonames.org/<id>/`) and `rujen-geonames-decisions.tsv.gz` (outcome and why for every place).
- `evidence.py`: the evidence for judging the articles the rules leave (several candidates, one in another district,
  or similar names only). Not run by the generator.
- `instruction.md`, `instruction-review.md`: the instructions of the two passes of the judging.

## Inputs

- `rujen/2026-11-26`: the places and the texts of their articles.
- `inputs:geonames/dump-2026-10-15`: `allCountries.zip`, `alternateNamesV2.zip` (GeoNames itself; never Wikidata or
  other sources that may have taken links from JudaicaLink, 0051).
- `inputs:rujen/geonames-verdicts-2026-11-26`: the judging (evidence, instructions, verdicts of both passes, the final
  verdicts).

## The judging (2026-11-26)

A prototype of the rules (`lokal/work/rujen-linking/`) found one candidate for 3,692 places and left 676; four LLM
agents (Claude Opus 5.5 in Claude Code) judged them by `instruction.md` (575 ids, 57 none, 44 undecidable). They applied rules beyond it, and
differently (remembered coordinates, entries a few km apart, distances over 30 km); the evidence also measured some
distances to the wrong seat. A second pass judged 247 articles again by `instruction-review.md` with the same rules
for all and the corrected evidence (two agents; 49 verdicts changed). `evidence.py` as committed compares regions
and districts by all Cyrillic names (the prototype by the Russian ones): 11 cases of the prototype are decided by the
rules now, 14 are new and were judged in the second pass. Final: 679 articles judged, 560 ids, 71 none, 48
undecidable. Not checked by people.

## Reproduction

**Reproducible** from the inputs (`jl generate rujen-geonames`, about five minutes: reading the GeoNames dump). The
judging is not repeated; `evidence.py` remakes its evidence.
