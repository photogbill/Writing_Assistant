"""N2 (build plan 2026-12-03): the source ledger and the source checks."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from writing_workshop import craft
from writing_workshop.document import Manuscript
from writing_workshop.sources import (ACCEPTED, CHANGED, MISSING, ORPHANED,
                                      Ledger, markers, references)


def doc(text: str, tmp: str) -> Manuscript:
    root = Path(tmp) / "book"
    root.mkdir(exist_ok=True)
    (root / "01.md").write_text("# Findings\n\n" + text, encoding="utf-8")
    return Manuscript.load(root)


def run(text, rows, name, tmp):
    rep = craft.run(doc(text, tmp), "report", only=[name],
                    options={"sources": rows})
    return [f for f in rep.findings if f.check == name]


class TheLedger(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = Path(self._t.name)
        self.src = self.tmp / "spec.md"
        self.src.write_text("Tighten the wheel nuts to 110 Nm. The cover "
                            "is blue.\n", encoding="utf-8")
        self.led = Ledger(self.tmp / ".workshop")

    def tearDown(self):
        self._t.cleanup()

    def test_import_ids_hash_and_proposed_claims(self):
        s = self.led.add(self.src, title="Spec", author="Acme")
        self.assertEqual(s.id, "S1")
        self.assertEqual(len(s.sha256), 64)
        self.assertEqual(len(s.claims), 1)
        self.assertEqual(s.claims[0].state, "proposed")
        self.assertIn("110 Nm", s.claims[0].quote)
        again = Ledger(self.tmp / ".workshop")
        self.assertEqual(again.get("s1").title, "Spec")
        self.assertEqual(again.add(self.src).id, "S2")

    def test_a_moved_source_is_reported_not_dropped(self):
        self.led.add(self.src)
        self.src.rename(self.tmp / "elsewhere.md")
        with self.assertLogs("writing_workshop.sources", "WARNING"):
            out = self.led.refresh()
        self.assertEqual([(s.id, st) for s, st in out], [("S1", MISSING)])
        self.assertEqual(len(Ledger(self.tmp / ".workshop").sources), 1)

    def test_a_changed_source_rechecks_its_claims(self):
        self.led.add(self.src)
        self.assertTrue(self.led.decide("S1", 1, ACCEPTED))
        self.src.write_text("Tighten the wheel nuts to 120 Nm.\n",
                            encoding="utf-8")
        (_s, status), = self.led.refresh()
        self.assertEqual(status, CHANGED)
        self.assertEqual(self.led.get("S1").claims[0].state, ORPHANED)
        self.assertFalse(self.led.decide("S1", 1, ACCEPTED))

    def test_markers_and_reference_list_in_first_citation_order(self):
        text = "A [S2 p.12]. B [S1]. C [S2]. D [S9]."
        self.assertEqual([m[:2] for m in markers(text)],
                         [("S2", "12"), ("S1", ""), ("S2", ""), ("S9", "")])
        rows = [{"id": "S1", "title": "One", "author": "Ann"},
                {"id": "S2", "title": "Two", "date": "2020"}]
        self.assertEqual(references(text, rows),
                         ["[S2] Two. 2020.", "[S1] Ann. One."])


ROWS = [{"id": "S1", "title": "Spec", "claims": [
    {"id": 1, "quote": "Tighten the wheel nuts to 110 Nm.",
     "state": "accepted"}]}]


class TheChecks(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = self._t.name

    def tearDown(self):
        self._t.cleanup()

    def test_citations(self):
        bad = run("The nuts take 110 Nm [S4].\n", ROWS, "citations",
                  self.tmp)
        self.assertTrue(any(f.severity == "defect" and "S4" in f.title
                            for f in bad))
        self.assertTrue(any("S1 is never cited" in f.title for f in bad))
        good = run("The nuts take 110 Nm [S1].\n", ROWS, "citations",
                   self.tmp)
        self.assertEqual(good, [])
        gap = run("The date was [NEEDS SOURCE: the date].\n", ROWS,
                  "citations", self.tmp)
        self.assertTrue(any(f.severity == "defect" for f in gap))

    def test_unsupported(self):
        bad = run("The test ran on 4 March 2024.\n", ROWS, "unsupported",
                  self.tmp)
        self.assertEqual(len(bad), 1)
        good = run("The test ran on 4 March 2024 [S1].\n\nIt went well.\n",
                   ROWS, "unsupported", self.tmp)
        self.assertEqual(good, [])

    def test_quote_drift(self):
        bad = run("Tighten the wheel nuts to 120 Nm [S1].\n", ROWS,
                  "quote_drift", self.tmp)
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0].severity, "defect")
        good = run("Tighten the wheel nuts to 110 Nm [S1].\n", ROWS,
                   "quote_drift", self.tmp)
        self.assertEqual(good, [])

    def test_no_ledger_is_said_not_guessed(self):
        out = craft.run(doc("It cost 5 dollars.\n", self.tmp), "report",
                        only=["unsupported"])
        self.assertEqual([f.title for f in out.findings],
                         ["No source ledger"])

    def test_technical_documents_do_not_get_source_checks(self):
        names = {r.name for r in craft.checks_for("technical")}
        self.assertFalse({"citations", "unsupported",
                          "quote_drift"} & names)


if __name__ == "__main__":
    unittest.main()
