# The descriptions of the inputs

One `input.toml` per input of the inputs area (decisions 0021, 0055): `inputs/<source>/<name>/input.toml` describes
the input whose files are in the inputs area at `<source>/<name>/` (`inputs` in `local.toml`, not in git).

- Texts: `title`, `origin` (a URL where there is one, else text), `description`, `date`, an optional `note`.
- A table of the files with size, sha256 and an optional description, written by `jl add-input`.

`jl add-input` puts the files into the inputs area and writes the description here; the texts are edited by hand.
`jl check-inputs` checks the files of the inputs area against these descriptions.
