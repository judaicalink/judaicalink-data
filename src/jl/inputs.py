"""The inputs (decisions 0021, 0055): inputs of generators that are not published.

An input is <source>/<name>. Its description is a file of this repository, inputs/<source>/<name>/input.toml; its
files are in the inputs area (`inputs` in local.toml, not in git), <inputs>/<source>/<name>/, in any layout:

    title = "Compact Memory full text for the Solr core cm_meta (v2)"
    origin = "where it comes from: a URL where there is one, else text (who made or sent it, when)"
    description = "what it is: content, format, how it was made"
    date = "2026-10-05"                  # when it was made or received
    note = "optional: why it is not published, where else it is"

    [files."docs-0000.jsonl.gz"]
    bytes = 58723411
    sha256 = "…"
    description = "optional, for this file"

`jl add-input` puts the files into the inputs area and writes the description with its files table here; the texts
are edited by hand. `jl check-inputs` checks the files of the area against the descriptions. Generators name an input
as "inputs:<source>/<name>/" (all its files) or "inputs:<source>/<name>/<path>"; the run record copies the texts and
names every file by its path in the area and its checksum, never by a local path.
"""

import datetime
import json
import shutil
import tomllib
from pathlib import Path

from . import catalog
from .config import ROOT

DESCRIPTION = "input.toml"
TEXTS = ("title", "origin", "description", "date", "note")
IGNORED = {DESCRIPTION, ".DS_Store"}
DESCRIPTIONS = ROOT / "inputs"   # the descriptions, in this repository (0055)


class InputError(LookupError):
    pass


def toml_str(s):
    return json.dumps(str(s), ensure_ascii=False)


def files_of(folder):
    """The files of an input folder (relative POSIX paths), without input.toml."""
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*")
                  if p.is_file() and p.name not in IGNORED)


def descriptions(descs=None):
    """The folder of the descriptions (this repository's inputs/, or another one in tests)."""
    return Path(descs) if descs is not None else DESCRIPTIONS


def names(descs=None):
    """The names of all described inputs, sorted."""
    d = descriptions(descs)
    return sorted(p.parent.relative_to(d).as_posix() for p in d.rglob(DESCRIPTION)) if d.is_dir() else []


def load(name, descs=None):
    """The description of one input: its texts and files."""
    p = descriptions(descs) / name / DESCRIPTION
    if not p.is_file():
        raise InputError(f"inputs:{name}: not described (no inputs/{name}/{DESCRIPTION} in the repository)")
    try:
        data = tomllib.loads(p.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        raise InputError(f"inputs:{name}/{DESCRIPTION}: {e}") from None
    for k in ("title", "origin", "description"):
        if not isinstance(data.get(k), str) or not data[k].strip():
            raise InputError(f"inputs:{name}/{DESCRIPTION}: '{k}' is required")
    data["files"] = data.get("files") or {}
    return data


def find(ref, descs=None):
    """'<source>/<name>[/<path>]' -> (name, path or None): the longest leading part that is a described input."""
    d = descriptions(descs)
    parts = ref.strip("/").split("/")
    for i in range(len(parts), 0, -1):
        if (d / "/".join(parts[:i]) / DESCRIPTION).is_file():
            rest = "/".join(parts[i:])
            return "/".join(parts[:i]), (rest or None)
    raise InputError(f"inputs:{ref}: no such input (no description in inputs/ of the repository)")


def write(name, texts, files, descs=None):
    """Write the description: the texts in order, then the files (sorted)."""
    lines = [f"{k} = {toml_str(texts[k])}" for k in TEXTS if texts.get(k)]
    for path in sorted(files):
        f = files[path]
        lines += ["", f"[files.{toml_str(path)}]", f"bytes = {f['bytes']}", f"sha256 = {toml_str(f['sha256'])}"]
        if f.get("description"):
            lines.append(f"description = {toml_str(f['description'])}")
    p = descriptions(descs) / name / DESCRIPTION
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def add(root, name, paths, texts, move=False, descs=None):
    """Put files or folders into the input <name> of the inputs area <root> (created if new) and describe them in
    the repository. A folder keeps its contents' relative paths. Returns the files added."""
    if len(name.strip("/").split("/")) != 2:
        raise InputError(f"{name}: give <source>/<name>")
    folder = root / name
    existing = load(name, descs) if (descriptions(descs) / name / DESCRIPTION).is_file() else None
    if existing is None:
        for k in ("title", "origin", "description"):
            if not texts.get(k):
                raise InputError(f"a new input needs --{k}")
    folder.mkdir(parents=True, exist_ok=True)
    added = []
    for src in paths:
        src = Path(src).expanduser()
        if not src.exists():
            raise InputError(f"{src}: does not exist")
        dst = folder / src.name
        if dst.exists():
            raise InputError(f"{dst} exists already")
        if move:
            shutil.move(str(src), str(dst))
        elif src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copyfile(src, dst)
        added.append(src.name)
    data = existing or {}
    merged = {k: texts.get(k) or data.get(k) for k in TEXTS}
    if not merged.get("date"):
        merged["date"] = datetime.date.today().isoformat()
    files = dict(data.get("files", {}))
    for path in files_of(folder):
        if path not in files:
            p = folder / path
            files[path] = {"bytes": p.stat().st_size, "sha256": catalog.sha256(p)}
    write(name, merged, files, descs)
    return added


def check(root, verify=True, descs=None):
    """Check the inputs area <root> against the descriptions: the described files present (size, checksum), no file
    undescribed, no files without a description. An input whose description has no files table (its files are not
    kept, 0054) is not checked. Returns [(name, number of files, problems)]."""
    out = []
    described = names(descs)
    for name in described:
        try:
            data = load(name, descs)
        except InputError as e:
            out.append((name, 0, [str(e)]))
            continue
        folder = root / name if root else None
        if not data["files"]:
            out.append((name, 0, []))
            continue
        if folder is None or not folder.is_dir():
            out.append((name, len(data["files"]), ["files not in the inputs area"]))
            continue
        problems = []
        present = set(files_of(folder))
        for path, f in data["files"].items():
            p = folder / path
            if path not in present:
                problems.append(f"{path}: missing")
            elif p.stat().st_size != f.get("bytes"):
                problems.append(f"{path}: size differs")
            elif verify and catalog.sha256(p) != f.get("sha256"):
                problems.append(f"{path}: checksum differs")
        for path in sorted(present - set(data["files"])):
            problems.append(f"{path}: not described in {DESCRIPTION}")
        out.append((name, len(data["files"]), problems))
    for name in undescribed(root, described):
        out.append((name, 0, ["files in the inputs area, but no description in the repository"]))
    return sorted(out)


def undescribed(root, described):
    """The folders <source>/<name> of the inputs area that hold files but belong to no described input."""
    if not root or not root.is_dir():
        return []
    found = set()
    for p in root.rglob("*"):
        if not p.is_file() or p.name in IGNORED:
            continue
        rel = p.relative_to(root).parts
        if len(rel) < 2:   # files at the top (README.md)
            continue
        if not any(rel[:len(n.split("/"))] == tuple(n.split("/")) for n in described):
            found.add("/".join(rel[:2]))
    return sorted(found)


def resolve(root, ref, verify=True, descs=None):
    """An input reference 'inputs:<source>/<name>[/<path>]' as (texts of the input, [{ref, file, sha256, bytes,
    path}]); the files in the inputs area <root> are checked against the description."""
    if root is None:
        raise InputError("'inputs' is not configured in local.toml (decision 0021)")
    name, path = find(ref[len("inputs:"):], descs)
    data = load(name, descs)
    if not data["files"]:
        raise InputError(f"inputs:{name}: its files are not kept; it cannot be read")
    described = data["files"]
    if path:
        chosen = [p for p in described if p == path or p.startswith(path.rstrip("/") + "/")]
        if not chosen:
            raise InputError(f"{ref}: not a file of inputs:{name}")
    else:
        chosen = sorted(described)
    out = []
    for p in chosen:
        local = root / name / p
        f = described[p]
        if not local.is_file():
            raise InputError(f"inputs:{name}/{p} is missing in the inputs area")
        if local.stat().st_size != f.get("bytes") or (verify and catalog.sha256(local) != f.get("sha256")):
            raise InputError(f"inputs:{name}/{p} differs from its description ({DESCRIPTION})")
        out.append({"ref": f"inputs:{name}/{p}", "file": Path(p).name, "sha256": f["sha256"],
                    "bytes": f["bytes"], "path": local})
    texts = {k: data[k] for k in TEXTS if data.get(k)}
    texts["input"] = f"inputs:{name}"
    return texts, out
