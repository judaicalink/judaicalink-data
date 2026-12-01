# Link quality: rujen-geonames 2026-11-26

The links of rujen-geonames (decision 0051: rujen places matched to GeoNames by rules and judged), measured as in
`2026-10-18-link-quality.md`: `jl sample-links --dataset rujen-geonames --seed 2026`, 100 of 4,249 links, on the run
of rujen-geonames and the geonames run of the cascade of 2026-11-26. The generic evidence shows only the IRI of an
rujen place, so each line was given the article's header (name, kind, district, region, country) and the GeoNames
place's region, district, kind, population and coordinates. Judged by one agent (Claude Opus 5.5 in Claude Code): correct, wrong or undecidable, by
the evidence of the line only. The sample, evidence and verdicts are in `lokal/work/link-quality-2026-11-26/`.

| Dataset | Property | Target | Links | Sample | Correct | Wrong | Undecidable | Accuracy (95% interval) |
|---|---|---|--:|--:|--:|--:|--:|---|
| rujen-geonames | sameAs | geonames | 4,249 | 100 | 100 | 0 | 0 | 100% (96%–100%) |

84 of the sampled links were made by the rules, 16 by the judging (as in the whole: 3,689 and 560). Accepted
differences: districts in Ukraine (merged in 2020), former names found among GeoNames' alternative names, Polish
voivodeships of 1975–98, a Moldovan county against today's district. Least certain: a village split into numbered
parts in GeoNames (Buivydžiai I), two places where GeoNames gives no district or no population. The unit joins.
