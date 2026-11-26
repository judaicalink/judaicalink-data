# Judging the GeoNames place of an rujen article

The Encyclopedia of Russian Jewry (rujen) describes places; each article begins with a header like "КУТКИ, село в
Славутском р-не Хмельницкой обл. (Украина)": the name (former names in parentheses), the kind of place, the district
(р-н), the region (обл., край, республика; in Poland a voivodeship of 1975–98, in Lithuania an uezd), and the country,
as they were around 2000. Each line of the chunk file is one article whose GeoNames place could not be found by rule:
`header` is the beginning of the article, `why` says why (`ambiguous`: several places of that name in the region;
`fuzzy`: no place of that name, but places with similar names in the region; `check`: one place of that name, but in
another district), `candidates` are GeoNames places with their names, kind (PPL a populated place, PPLA2 the seat of a
district, PPLA the seat of a region, PPLQ abandoned, PPLX a section of a city), region, district (GeoNames has the
districts of today: in Ukraine those of 2020, which merged the older ones), population, coordinates, and the distance
to the seat of the district the header names (`km_to_district_seat`, `district_seat`), where it was found.

Decide for every article which candidate is the place it describes:

- **a GeoNames id**: the place. The name agrees (Russian, Ukrainian, Belarusian, Polish, Lithuanian forms of one name;
  a former name the header gives; an old spelling), the region agrees, and the place fits what the header says: a
  district seat (`районный центр`) is a PPLA2, a town is not a hamlet; a village in a named district lies in that
  district or, where GeoNames has no or a newer district, near its seat (within about 30 km; districts are seldom
  wider). Among several places of the same name, choose one only if the evidence singles it out.
- **none**: no candidate is the place (other name, other region, too far from the district, another kind of place).
- **undecidable**: several candidates fit equally, or too little to tell.

A similar name alone is not enough: "Ивановка" and "Ивановское" are different places. Read every article and judge it
yourself; do not write a program that decides. Keep the reason short (at most about 15 words, naming the decisive
evidence). Write one JSON object per line, in the order of the chunk, to the verdict file:
`{"i": <i>, "verdict": "<geonames id>" | "none" | "undecidable", "reason": "..."}`.
