# 0049 Texts and images with their own attribution are resources (jl:Text, jl:Image)

Status: accepted · Date: 2026-11-12

## Context

A text or a picture may need an attribution that differs from that of the dataset stating it: the biographies of
haskala-net are written by named authors and belong to them, its pictures carry credit lines of museums and
libraries, and a dataset may be CC0 while a text in it is not. As a literal (`jl:hasAbstract`) or a bare link
(`foaf:depiction`) the text or picture is shown without its attribution. Annotating the statement (RDF-star) would
describe the claim "this person has this abstract", not the text, and puts a core need of JudaicaLink on the meta
level.

## Decision

- **A text or an image is a resource** with its attribution: `jl:Text` (the text as `rdf:value`, its authors
  `dcterms:creator`, its page `dcterms:source`, how to cite it `dcterms:bibliographicCitation`, `jl:abridged` when it
  is only the beginning, `dcterms:license` where it differs from the dataset's); `jl:Image` (the file
  `schema:contentUrl`, `foaf:thumbnail`, the caption `dcterms:description`, the credit line as given `jl:credit`,
  its page `dcterms:source`, what it shows `foaf:depicts`).
- **Where the image file is** is not part of the model: at the source or a file of a dataset. Our datasets link the
  files at their sources and do not copy them (so far a practice, not a rule of the ontology).
- **Object properties link them**, coined as needed and named by role: `jl:hasText` the most general,
  `jl:hasAbstractText` (subproperty) the abstract; `jl:hasImage`. They are distinguished from the value properties,
  which stay as they are.
- **One or the other, never both** for the same text or picture: a value property next to its object property would
  publish the text again without its attribution. The value properties remain for texts and pictures whose
  attribution is that of the dataset (djh, yivo, footprints).
- Pages that show a record render the text or image in place, with its attribution; a renderer falls back to the
  dataset's source and licence where the text or image has none of its own.
- First used by haskala-net; other datasets move only where they need it. The terms are in judaicalink-ontology
  (section "Texts and images").

## Consequences

- The entity pages, the platform and the showcases learn `jl:hasAbstractText` and `jl:hasImage` before haskala-net
  is listed.
- A text can carry another licence than its dataset (e.g. CC BY for the full biographies of haskala.net, if the
  University of Potsdam agrees, in a CC0 dataset).
