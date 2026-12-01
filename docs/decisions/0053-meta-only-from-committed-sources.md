# 0053 A -meta is rendered only from committed sources

Status: accepted · Date: 2026-12-01 · Amends [0018](0018-generator-framework.md)

## Context

The `-meta` of a version names the commit it was rendered from (`prov:used` of the metadata activity, 0018).
`add-version` and `render-meta` refused only uncommitted changes to the framework (`src/jl`, `jl`). But the
`-meta` is rendered mostly from the catalogue entry (kind, method, title, description, license, files), and also
from the kind and method values (`catalog/vocabulary.toml`), the agents registry (`catalog/agents.toml`) and the
run record of the version (`generators/<slug>/runs/<version>.json`). An uncommitted change to these went into the
`-meta` while it named the commit before the change.

It happened on 2026-12-01: `kind` of `cm-ocr-quality`, `conflicts` and `quality-annotations` changed to `support`,
rendered before the change was committed; the seven `-meta` files name `3a51330` instead of `ba509b1`. Rendering
again after the commit did not help: `render-meta` compares the content without the provenance of the metadata
and so found nothing to write.

## Decision

- **Both commands refuse uncommitted changes to everything the `-meta` is rendered from** (except `--dry-run`,
  `render-meta --out`): the framework as before, the catalogue entries of the datasets concerned, compared with
  `HEAD`, `catalog/vocabulary.toml`, `catalog/agents.toml` and `generators/<slug>/runs/`.
- The entry is compared **without the size, checksum and triples of its `-meta` files**: the commands write these
  themselves, so `render-meta --all` can render several versions of one dataset in a row, and an entry where only
  they changed does not block the next run.
- **`render-meta --force`** writes the `-meta` also when only the provenance of the metadata would change, to
  correct the commit and time it names.

## Consequences

- Changing an entry and rendering its `-meta` are two commits: the change, then the rendered `-meta` (with its
  new size and checksum in the entry). `docs/process.md` says so.
- Built in `src/jl/versions.py` (`catalog_state`, `entry_changed`, `uncommitted_sources`); tests in
  `tests/test_versions.py`.
- The seven `-meta` files of 2026-12-01 were rendered again with `--force` after this decision.
