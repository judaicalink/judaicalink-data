"""The data state of a version: the dates of its external inputs (decision 0054).

An input of the inputs area is external (content from outside: exports, dumps, crawls, API answers, vocabularies of
others; its date is the state of the source) or made (made by us outside the framework; it names what it was made
from, `from`, and its date is not part of the data state). What a version used directly is in its run record, or, for
a version made outside the framework (legacy versions), in `rests_on` of its version table (the same references as
`from`). The bases of a version are its external inputs, the external inputs reached through its made inputs, and the
versions of other datasets it used, directly or through made inputs (the walk stops at other datasets). An earlier
version of the same dataset is never a basis: if the version was made from it, its bases are those of the version;
if the generator only read it for its IRIs, it is no basis at all; either way it is noted. The data state is the
interval from the earliest to the latest date of everything reachable, so it goes up the chain.

Dates are a subset of EDTF (level 0): YYYY, YYYY-MM, YYYY-MM-DD, or an interval of two of them, "A/B".
"""

import calendar
import fnmatch
import re

from . import inputs, runs

DATE = re.compile(r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$")


class StateError(ValueError):
    pass


def bounds(d):
    """(first day, last day) of one EDTF date (YYYY, YYYY-MM or YYYY-MM-DD) as ISO strings."""
    m = DATE.match(d) if isinstance(d, str) else None
    if not m:
        raise StateError(f"{d!r}: not a date (YYYY, YYYY-MM, YYYY-MM-DD)")
    y, mo, da = m.groups()
    if mo and not 1 <= int(mo) <= 12:
        raise StateError(f"{d!r}: no such month")
    if da:
        if not 1 <= int(da) <= calendar.monthrange(int(y), int(mo))[1]:
            raise StateError(f"{d!r}: no such day")
        return d, d
    if mo:
        return f"{y}-{mo}-01", f"{y}-{mo}-{calendar.monthrange(int(y), int(mo))[1]:02d}"
    return f"{y}-01-01", f"{y}-12-31"


def parse(s):
    """An EDTF date or interval as (start, end), the two dates as written; raises StateError."""
    if not isinstance(s, str):
        raise StateError(f"{s!r}: not a date or interval")
    a, sep, b = s.partition("/")
    b = b if sep else a
    if bounds(a)[0] > bounds(b)[1]:
        raise StateError(f"{s!r}: the start is after the end")
    return a, b


def valid(s):
    try:
        parse(s)
        return True
    except StateError:
        return False


def interval(dates):
    """The EDTF interval from the earliest to the latest of EDTF dates or intervals, or None if there are none."""
    parts = [parse(d) for d in dates if d]
    if not parts:
        return None
    start = min((a for a, _ in parts), key=lambda x: (bounds(x)[0], bounds(x)[1]))
    end = max((b for _, b in parts), key=lambda x: (bounds(x)[1], bounds(x)[0]))
    return start if start == end else f"{start}/{end}"


def input_name(ref, descs=None):
    """'inputs:<source>/<name>[/<path>]' -> '<source>/<name>' (the described input), or None."""
    if not isinstance(ref, str) or not ref.startswith("inputs:"):
        return None
    try:
        return inputs.find(ref[len("inputs:"):], descs)[0]
    except inputs.InputError:
        return None


def version_ref(ref):
    """'<slug>/<version>[/<path>]' -> (slug, version), or None (inputs, repository files, runs)."""
    if not isinstance(ref, str) or ref.startswith(("inputs:", "repo:")):
        return None
    slug, _, rest = ref.partition("/")
    vid = rest.partition("/")[0]
    if not slug or not vid or runs.is_run_id(vid):
        return None
    return slug, vid


class States:
    """The bases and data states of the versions of a catalogue (computed once each).

    Not bases: the corrections applied to a run's inputs (they only take statements away, 0023), and the inputs a
    generator reads only to choose records or to keep or replace IRIs (its SELECTION, recorded in the run record as
    "selection": patterns of input names as in fnmatch)."""

    def __init__(self, cat, descs=None, records=None, extra=None):
        self.cat = cat
        self.descs = descs
        self.records = records   # {(slug, version): record} for tests; default: generators/<slug>/runs/
        self.extra = extra or {}   # {(slug, version): record} of versions being made (add-version)
        self._inputs = {}
        self._state = {}

    def record(self, slug, vid):
        if (slug, vid) in self.extra:
            return self.extra[(slug, vid)]
        if self.records is not None:
            return self.records.get((slug, vid))
        return runs.version_record(slug, vid)

    def input(self, name):
        if name not in self._inputs:
            self._inputs[name] = inputs.load(name, self.descs)
        return self._inputs[name]

    def rests_on(self, slug, vid):
        """`rests_on` of the version table (versions made outside the framework), or []."""
        e = self.cat.get(slug)
        v = e.version(vid) if e else None
        return (v.get("rests_on") or []) if v is not None else []

    def refs(self, slug, vid):
        """What a version used: [(input name, ref)] of its run record, else its `rests_on` as [(None, ref)]."""
        rec = self.record(slug, vid) or {}
        out = [(str(i.get("name", "")), i.get("ref")) for i in rec.get("inputs") or [] if isinstance(i, dict)]
        return out or [(None, r) for r in self.rests_on(slug, vid)]

    def _selected(self, slug, vid, name):
        rec = self.record(slug, vid) or {}
        return name is not None and any(fnmatch.fnmatchcase(name, pat) for pat in rec.get("selection") or ())

    def direct(self, slug, vid):
        """What a version used directly, besides what it read only to choose records or keep IRIs:
        ([input names], [(slug, version)])."""
        names, versions = [], []
        for name, ref in self.refs(slug, vid):
            if self._selected(slug, vid, name):
                continue
            n, v = input_name(ref, self.descs), version_ref(ref)
            if n and n not in names:
                names.append(n)
            if v and v not in versions:
                versions.append(v)
        return names, versions

    def notes(self, slug, vid):
        """The earlier versions of the same dataset a version used: [{"version", "use": "made from" | "iris"}]."""
        out = []
        for name, ref in self.refs(slug, vid):
            v = version_ref(ref)
            if v and v[0] == slug and v[1] != vid:
                use = "iris" if self._selected(slug, vid, name) else "made from"
                if not any(o["version"] == v[1] for o in out):
                    out.append({"version": v[1], "use": use})
        return out

    def walk(self, names):
        """The inputs reached from these inputs through `from` (these included), and the versions they name:
        ([input names], [(slug, version)]), in the order found."""
        seen, versions, todo = [], [], list(names)
        while todo:
            n = todo.pop(0)
            if n in seen:
                continue
            seen.append(n)
            d = self.input(n)
            if d.get("kind") == "made":
                for ref in d.get("from") or []:
                    if ref.startswith("inputs:"):
                        todo.append(ref[len("inputs:"):].strip("/"))
                    else:
                        v = version_ref(ref)
                        if v and v not in versions:
                            versions.append(v)
        return seen, versions

    def bases(self, slug, vid, _seen=None):
        """The bases of a version: [{"input": name, "title", "date"}] (external inputs, also through made ones) and
        [{"version": (slug, version), "state"}] (other datasets, directly or through made inputs). An earlier
        version of the same dataset it was made from gives its own bases instead."""
        seen = (_seen or set()) | {(slug, vid)}
        names, versions = self.direct(slug, vid)
        reached, through = self.walk(names)
        out = []
        for n in reached:
            d = self.input(n)
            if d.get("kind") == "external":
                out.append({"input": n, "title": d.get("title"), "date": d.get("date")})
        for v in versions + [v for v in through if v not in versions]:
            if v[0] == slug:
                if v not in seen:
                    out += self.bases(*v, _seen=seen)
            else:
                out.append({"version": v, "state": self.state(*v)})
        uniq, keys = [], set()
        for b in out:
            k = b.get("input") or b.get("version")
            if k not in keys:
                keys.add(k)
                uniq.append(b)
        return uniq

    def state(self, slug, vid):
        """The data state of a version (an EDTF date or interval), or None if it has no dated bases: the interval of
        the dates of the external inputs reachable from it. Datasets made together that read each other (the
        authority datasets) share their bases."""
        key = (slug, vid)
        if key not in self._state:
            dates, seen, todo = [], set(), [key]
            while todo:
                k = todo.pop()
                if k in seen:
                    continue
                seen.add(k)
                names, versions = self.direct(*k)
                reached, through = self.walk(names)
                dates += [self.input(n).get("date") for n in reached if self.input(n).get("kind") == "external"]
                todo += versions + through
            self._state[key] = interval(d for d in dates if d)
        return self._state[key]

    def closure(self, slug, vid):
        """Everything the data state of a version depends on: ({dataset slugs}, {input names}), the version's own
        dataset included."""
        slugs, names, todo, done = {slug}, set(), [(slug, vid)], set()
        while todo:
            s, v = todo.pop()
            if (s, v) in done:
                continue
            done.add((s, v))
            slugs.add(s)
            direct, versions = self.direct(s, v)
            reached, through = self.walk(direct)
            names.update(reached)
            todo.extend(versions + through)
        return slugs, names

    def order(self):
        """Every version of the catalogue, each after the versions it rests on: [(slug, version)]."""
        out, done = [], set()

        def visit(key, stack):
            if key in done or key in stack:
                return
            stack.add(key)
            names, versions = self.direct(*key)
            for dep in versions + self.walk(names)[1]:
                if self.cat.get(dep[0]) and self.cat.get(dep[0]).version(dep[1]) is not None:
                    visit(dep, stack)
            stack.discard(key)
            done.add(key)
            out.append(key)

        for slug, e in sorted(self.cat.entries.items()):
            for v in e.versions():
                visit((slug, v["version"]), set())
        return out
