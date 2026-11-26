# Judging again: the GeoNames place of an rujen article (second pass)

The first pass judged these articles by `instruction.md`, read that first. Four judges applied rules beyond it, and
differently; this pass judges again with the same rules for all. Each line of the chunk is one article with its
evidence (`header`, `why`, `candidates`, as in the first pass; the distances to the district seat are measured again,
the first pass sometimes measured from another place of the same name) and the first verdict with its reason
(`first`), which may be wrong. Rules:

1. **Only the evidence of the line.** Decide by the header and the candidates (names, kind, region, district,
   population, coordinates, distances). Do not use coordinates, distances or facts about places from your own
   knowledge. Facts the header states (a former uezd, a neighbouring place it names, the country a place belonged to)
   count. You may compute a distance from the coordinates of the candidates and of a place the line names.
2. **One place entered twice.** Two candidates with the same name less than 2 km apart are one place: choose the
   populated one (population > 0), else the one of a kind PPLA* or PPL over PPLQ, PPLH, PPLX, else the lower GeoNames
   id. More than 2 km apart they are two places.
3. **Status.** Choose a populated place (PPL, PPLA*) over an abandoned one (PPLQ), a historical record (PPLH) or a
   section of a city (PPLX), unless the header says the place is abandoned, historical, or a part of a city.
4. **Distance.** A village of a named district lies within 30 km of the district seat. Up to 45 km only if the
   candidate is the only place of that name in the region and the district is large (Siberia, the North, the Far
   East, Central Asia). Ukraine merged its districts in 2020: a candidate in the district that took over the named one
   counts as in it.
5. **Regions of the past.** Polish headers name the voivodeships of 1975–98, Lithuanian and Latvian headers often an
   uezd: a single place of that name in the country is accepted where the region differs only because of that, but
   not where the header's history (a former uezd, a neighbouring place) points elsewhere.
6. **Renamed places.** A candidate with a name the header gives (former or later) is the place; a renaming the header
   does not state does not count.
7. Otherwise `none` or `undecidable` as in `instruction.md`.

Read every line and judge it yourself; do not write a program that decides (you may compute distances). Keep the
reason short (at most about 15 words). Write one JSON object per line, in the order of the chunk, to the verdict file:
`{"i": <i>, "verdict": "<geonames id>" | "none" | "undecidable", "reason": "..."}`.
