"""N3 (build plan 2026-12-03): the report type's own checks, house rules
that block export, and the reference list on export."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from writing_workshop import craft, export, rules as RU
from writing_workshop.document import Manuscript
from writing_workshop.findings import stamp


def doc(text, tmp):
    root = Path(tmp) / "book"
    root.mkdir(exist_ok=True)
    (root / "01.md").write_text(text, encoding="utf-8")
    return Manuscript.load(root)


def run(text, name, tmp, **kw):
    rep = craft.run(doc(text, tmp), "report", only=[name], **kw)
    return [f for f in rep.findings if f.check == name]


class Checks(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = self._t.name

    def tearDown(self):
        self._t.cleanup()

    def test_summary_agrees(self):
        bad = ("# Summary\n\nWe recommend you tighten the wheel nuts to 40 Nm. We met "
               "Acme.\n\n# Body\n\nTighten the wheel nuts to 45 Nm.\n")
        out = run(bad, "summary_agrees", self.tmp)
        self.assertTrue(any("40" in f.title for f in out))
        self.assertTrue(any("Acme" in f.title for f in out))
        keyed = ("# Summary\n\nTighten the wheel nuts to 40 Nm.\n\n# Body"
                 "\n\nTighten the wheel nuts to 45 Nm.\n")
        self.assertTrue(any(f.severity == "defect" for f in
                            run(keyed, "summary_agrees", self.tmp)))
        good = ("# Summary\n\nWe recommend you tighten the wheel nuts to 40 Nm. We met "
                "Acme.\n\n# Body\n\nAcme said to tighten the wheel nuts "
                "to 40 Nm.\n")
        self.assertEqual(run(good, "summary_agrees", self.tmp), [])

    def test_answer_first(self):
        bad = "# Intro\n\n" + "The history of the plant is long. " * 20
        self.assertEqual(len(run(bad, "answer_first", self.tmp)), 1)
        good = "# Intro\n\nWe recommend closing the plant by June.\n"
        self.assertEqual(run(good, "answer_first", self.tmp), [])
        late = "# Intro\n\n" + "Words go here now. " * 10 + "We recommend X."
        self.assertEqual(len(run(late, "answer_first", self.tmp,
                                 options={"answer_words": 20})), 1)


class Export(unittest.TestCase):
    def test_a_blocking_rule_stops_export_until_dismissed(self):
        with tempfile.TemporaryDirectory() as tmp:
            rules = RU.parse([{"id": "no-names", "phrase": "Bill",
                               "blocks_export": True},
                              {"id": "soft", "phrase": "simply"}])
            self.assertEqual(RU.parse(RU.to_json(rules))[0].blocks_export,
                             True)
            rep = craft.run(doc("# A\n\nBill simply did it.\n", tmp),
                            "report", only=["rules"], rules=rules)
            stamp(rep.findings)
            block = export.blockers(rep.findings)
            self.assertEqual([f.data["rule"] for f in block], ["no-names"])
            self.assertEqual(export.blockers(rep.findings,
                                             [block[0].key]), [])

    def test_the_reference_list_is_appended(self):
        md = export.with_references(
            "# A\n\nX [S2]. Y [S1].\n",
            [{"id": "S1", "title": "One"}, {"id": "S2", "title": "Two"}])
        self.assertTrue(md.rstrip().endswith("[S2] Two.\n\n[S1] One."))
        self.assertIn("## References", md)


if __name__ == "__main__":
    unittest.main()
