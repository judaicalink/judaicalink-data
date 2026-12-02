# 0056 Links are judged on the terms of the linked sources

Status: accepted · Date: 2026-12-02 · Applies to the judging of linksets (0037) and the link-quality reports

## Context

Sources decide differently what one entity is, and none is bound to rules of ours; at best a source is consistent
with its own rules. Judging links for the ESWC paper (2026-12-02) met two such cases:

- The GND keeps a pseudonym as a record of its own, linked to the person by `gndo:realIdentity`.
- Footprints names printers as the imprint does: a person record with the label "דפוס X" (press of X, in effect
  a printer's mark) and the full name as alternative name, in line with our own rule to take names as the sources
  give them. Imprints with that name may be later than the printer's death (heirs printing under the name):
  Footprints then states that the person stands for the press, a brand of sorts (like Disney and Walt Disney).
  VIAF lists the press forms as variants of the printer; the GND has no press records for these printers.

## Decision

- A link is judged on the terms of the sources it connects: it is correct when it connects what each source means
  by its record, not what common rules of ours would say the entity is. We do not remodel a source in a linkset
  (no imprint resources coined to separate a printer from the press after his death); we believe the sources.
- A person and the GND record of their pseudonym: correct.
- A person record named by a press under the printer's name and the authority record of that printer: correct when
  it is that printer (place and years fit), also for imprints after his death; wrong for another person of the
  same name. A link to a record of the press where an authority has no person record: correct.
- The rules of each source that a judge needs are written down (`docs/source-conventions.md`), and people and models
  judging links get them with the items.

## Consequences

- Annotation guidelines and judge prompts carry the conventions of the sources of the items.
- Conventions found while judging are added there; a case that the conventions do not cover is reported, not
  decided by a common rule.
