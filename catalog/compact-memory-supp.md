+++
slug = "compact-memory-supp"
title = "Compact Memory page metadata"
author = "Kai Eckert"
date = "2021-01-19"
stable = "2021-01-19"
kind = "support"
method = ["converted"]

[license]
name = "CC0"
uri = "https://creativecommons.org/publicdomain/zero/1.0/"
image = "https://mirrors.creativecommons.org/presskit/buttons/88x31/png/cc-zero.png"

[generator]
repo = "https://github.com/judaicalink/judaicalink-data"
path = "generators/compact-memory-supp"

[files]
"CM_Seiten_Metadaten.csv.gz" = "Original metadata (pagewise) for Compact Memory."

[[versions]]
version = "2021-01-19"
rests_on = ["inputs:compact-memory/pages-xlsx-2020-06-15"]
issued = "2021-01-19"
author = "Marco Rovera"
description = "The original page metadata of the Visual Library (input of cm-structure and cm-journals); the pickle file of that catalogue state duplicated compact-memory and is not kept."

  [[versions.files]]
  path = "CM_Seiten_Metadaten.csv.gz"
  bytes = 13111336
  sha256 = "7affff32c1da8451ffc536db0cb526d39b09848dfcb59fa70b820493616fcd08"

  [[versions.files]]
  path = "compact-memory-supp-meta.ttl.gz"
  bytes = 1609
  sha256 = "5e8a6d22c957209eb54cc7dc618d483e93d1e491e6f08ba48e106b9e96c9e521"
  triples = 52

[[changelog]]
date = "2026-12-01"
author = "Kai Eckert"
text = "What the version made before the framework rests on (decision 0054, `rests_on`), with the dates of its sources: 2021-01-19: 2020-06-15, the export of UB Frankfurt of 2020-06-15."

[[changelog]]
date = "2025-12-31"
author = "Benjamin Schnabel"
text = "The original xlsx export and the conversion notebook added to the workflow repository."
+++
Support data for Compact Memory - JL linking (pages).

<!--more-->
