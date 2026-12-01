"""The data state of a version from its external inputs (decision 0054)."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jl import datastate, inputs, meta  # noqa: E402


class Entry:
    def __init__(self, versions):
        self._v = versions

    def version(self, vid):
        return next((v for v in self._v if v["version"] == vid), None)

    def versions(self):
        return self._v


class Cat:
    def __init__(self, entries):
        self.entries = entries

    def get(self, slug):
        return self.entries.get(slug)


def ext(date):
    return {"title": "t", "kind": "external", "origin": "o", "description": "d", "date": date}


class Dates(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(datastate.parse("2020"), ("2020", "2020"))
        self.assertEqual(datastate.parse("2020-06-15/2021-01"), ("2020-06-15", "2021-01"))
        for bad in ("2020-13", "2021-02-29", "2021/2020", "20", "2020-06-15/", None):
            self.assertFalse(datastate.valid(bad), bad)

    def test_interval(self):
        self.assertEqual(datastate.interval(["2020-06-15", "2023", "2021-01-19"]), "2020-06-15/2023")
        self.assertEqual(datastate.interval(["2020-06-15/2021-01-19", "2014"]), "2014/2021-01-19")
        self.assertEqual(datastate.interval(["2020", "2020-06-15"]), "2020")   # the year contains the day
        self.assertEqual(datastate.interval(["2020-06-15", "2020-06-15"]), "2020-06-15")
        self.assertIsNone(datastate.interval([None]))

    def test_literals(self):
        self.assertTrue(meta.edtf_literal("2020").datatype.endswith("#gYear"))
        self.assertTrue(meta.edtf_literal("2020-06").datatype.endswith("#gYearMonth"))
        self.assertTrue(meta.edtf_literal("2020-06-15").datatype.endswith("#date"))


class States(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.descs = Path(self.tmp.name) / "inputs"
        w = lambda name, texts: inputs.write(name, texts, {}, self.descs)
        w("cm/ocr-xml", ext("2020-06-15"))
        w("cm/mods", ext("2020-06-15"))
        w("cm/fulltext", {"title": "t", "kind": "made", "origin": "o", "description": "d", "date": "2026-10-05",
                          "from": ["inputs:cm/ocr-xml", "inputs:cm/mods"]})
        w("wp/dump", ext("2023"))
        w("x/lists", ext("2018"))
        w("old/crawl", ext("2014/2018-10-22"))
        self.cat = Cat({"cm": Entry([{"version": "2026"}]), "tagme": Entry([{"version": "2026"}]),
                        "old": Entry([{"version": "2019", "rests_on": ["inputs:old/crawl"]}]),
                        "re": Entry([{"version": "1", "rests_on": ["inputs:wp/dump", "old/2019"]}, {"version": "2"},
                                     {"version": "3"}]),
                        "fix": Entry([{"version": "1"}]), "auth": Entry([{"version": "1"}]),
                        "a": Entry([{"version": "1"}]), "b": Entry([{"version": "1"}])})
        self.records = {
            ("cm", "2026"): {"inputs": [{"name": "text", "ref": "inputs:cm/fulltext/docs.jsonl.gz"},
                                        {"name": "meta", "ref": "inputs:cm/mods/mods.xml"}],
                             "corrections": [{"ref": "fix/1/deletions.tsv"}]},
            ("tagme", "2026"): {"inputs": [{"name": "cm", "ref": "cm/2026/cm.ttl.gz"},
                                           {"name": "wp", "ref": "inputs:wp/dump/x.xml"}]},
            ("fix", "1"): {"inputs": [{"name": "old", "ref": "old/2019/old.ttl.gz"}]},
            ("auth", "1"): {"inputs": [{"name": "dump", "ref": "inputs:wp/dump/x.xml"},
                                       {"name": "linked_old", "ref": "old/2019/old.ttl.gz"},
                                       {"name": "lists", "ref": "inputs:x/lists/l.csv"}],
                            "selection": ["linked_*", "lists"]},
            ("re", "2"): {"inputs": [{"name": "previous", "ref": "re/1/re.ttl.gz"}]},
            ("re", "3"): {"inputs": [{"name": "previous", "ref": "re/2/re.ttl.gz"},
                                     {"name": "lists", "ref": "inputs:x/lists/l.csv"}], "selection": ["previous"]},
            ("a", "1"): {"inputs": [{"name": "o", "ref": "b/1/b.ttl.gz"}, {"name": "d", "ref": "inputs:x/lists/"}]},
            ("b", "1"): {"inputs": [{"name": "o", "ref": "a/1/a.ttl.gz"}, {"name": "d", "ref": "inputs:wp/dump/"}]},
        }
        self.s = datastate.States(self.cat, self.descs, self.records)

    def tearDown(self):
        self.tmp.cleanup()

    def test_chain(self):
        # made inputs lead to their external inputs; their own date does not count; corrections are no bases
        self.assertEqual(self.s.state("cm", "2026"), "2020-06-15")
        self.assertEqual([b["input"] for b in self.s.bases("cm", "2026") if "input" in b],
                         ["cm/mods", "cm/ocr-xml"])
        # the state goes up the chain: tagme rests on cm (2020-06-15) and a dump of 2023
        self.assertEqual(self.s.state("tagme", "2026"), "2020-06-15/2023")
        self.assertEqual(self.s.state("old", "2019"), "2014/2018-10-22")   # rests_on of the version table

    def test_own_versions(self):
        # made from an earlier version of the same dataset: its bases, noted, never the version itself
        self.assertEqual(self.s.state("re", "2"), "2014/2023")
        self.assertEqual([b.get("input") or b.get("version") for b in self.s.bases("re", "2")],
                         ["wp/dump", ("old", "2019")])
        self.assertEqual(self.s.notes("re", "2"), [{"version": "1", "use": "made from"}])
        # read only for its IRIs: no basis, noted
        self.assertEqual(self.s.state("re", "3"), "2018")
        self.assertEqual([b.get("input") for b in self.s.bases("re", "3")], ["x/lists"])
        self.assertEqual(self.s.notes("re", "3"), [{"version": "2", "use": "iris"}])

    def test_selection(self):
        self.assertEqual(self.s.state("auth", "1"), "2023")
        rec = dict(self.records[("auth", "1")])
        del rec["selection"]
        s = datastate.States(self.cat, self.descs, {**self.records, ("auth", "1"): rec})
        self.assertEqual(s.state("auth", "1"), "2014/2023")

    def test_cycle(self):
        # made together, reading each other: both rest on both
        self.assertEqual(self.s.state("a", "1"), "2018/2023")
        self.assertEqual(self.s.state("b", "1"), "2018/2023")

    def test_closure_and_order(self):
        slugs, names = self.s.closure("tagme", "2026")
        self.assertEqual(slugs, {"tagme", "cm"})   # corrections are no bases
        self.assertEqual(names, {"wp/dump", "cm/fulltext", "cm/mods", "cm/ocr-xml"})
        order = self.s.order()
        self.assertLess(order.index(("cm", "2026")), order.index(("tagme", "2026")))

    def test_check_description(self):
        bad = {"title": "t", "kind": "made", "origin": "o", "description": "d", "date": "2026-10-05",
               "from": ["inputs:cm/nope", "cm/2026/x.ttl"]}
        problems = inputs.check_description("cm/x", bad, self.cat, self.descs)
        self.assertEqual(problems, ["from: inputs:cm/nope: no such input",
                                    "from: cm/2026/x.ttl: give inputs:<source>/<name> or <slug>/<version>"])
        self.assertIn("kind: one of external, made is required",
                      inputs.check_description("cm/x", {"date": "2020"}, self.cat, self.descs))


if __name__ == "__main__":
    unittest.main()
