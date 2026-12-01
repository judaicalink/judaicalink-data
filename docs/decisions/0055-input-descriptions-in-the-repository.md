# 0055 The descriptions of the inputs are in the repository

Status: proposed (built 2026-12-01) · Date: 2026-12-01 · Amends [0021](0021-store-and-inputs-area.md); basis of [0054](0054-data-state-from-external-inputs.md)

## Context

An input of the inputs area is a folder `lokal/inputs/<source>/<name>/` with its files and an `input.toml` that
describes them (0021). `lokal/` is not in git. What reaches git is a copy: a run copies `title`, `origin`,
`description`, `date` and `note` of each input it reads into its run record, with path, size and checksum of the
files it read; the `-meta` of the version has only a comment made from them. On 2026-12-01 that was not enough:

- 65 of the 97 inputs are in no committed run record (all vocabularies, most cascade inputs, `rujen/crawl-2014`,
  `hirsch-family/csv-2018-10-30`, …): their descriptions exist only in `lokal/`.
- The descriptions of files, and the files of an input a generator did not read, are in no run record.
- A run record is a copy of its time: a corrected description (the Compact Memory inputs, 2026-12-01) reaches no
  existing version.
- 0054 reads `kind` and `from` of the inputs when it renders the `-meta` of every version, also of old ones whose
  run records do not have them: the `-meta` would depend on files outside git, which 0053 rules out for the
  catalogue.

## Decision

- **The descriptions are files of the repository:** `inputs/<source>/<name>/input.toml` in judaicalink-data, in the
  layout of the inputs area and in the format of 0021 (with `kind` and `from` of 0054). The files stay in the inputs
  area at `<source>/<name>/`; no `input.toml` there any more. Not next to the generators: an input belongs to a
  source and often serves several datasets (the cascade inputs, `compact-memory/mods-2020-06-15`).
- The framework reads the description from the repository and the files from the inputs area. `jl add-input` puts
  the files into the inputs area and writes the description into the repository (to be committed); `jl
  check-inputs` checks the files of the inputs area against the descriptions (size, checksum), and reports files
  that no description names, files of a description that are not there, and descriptions whose files are not in the
  inputs area at all. An external input whose files are not kept (0054) has no file table; it is not reported, and a
  generator cannot read it.
- Run records go on copying the texts (they record what a run saw); the `-meta` is rendered from the descriptions in
  the repository (the copy of the run record only where a description is gone). `add-version` and `render-meta`
  count uncommitted changes to the descriptions of the inputs of a version, and of everything its data state rests
  on (0054), as uncommitted sources (0053).

## Consequences

- Migration on 2026-12-01: the 98 descriptions of the inputs area committed in one commit, the framework changed in
  the next; then the `input.toml` files were removed from the inputs area. Its `README.md` says where the
  descriptions are.
- The descriptions of external inputs whose files we do not keep (the OCR XML of Compact Memory, the answers of the
  cascades, 0054) exist only in the repository.
- Built in `src/jl/inputs.py` (`DESCRIPTIONS`, `load`, `find`, `write`, `add`, `check`, `resolve`) and
  `src/jl/versions.py` (`record_inputs`, `inputs_state`, `closure_state`); tests in `tests/test_generator.py`.
