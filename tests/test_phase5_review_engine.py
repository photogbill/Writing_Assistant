"""Independent review of run 3, Phase 5 — the engine's defects, one test
each. Every one was reproduced by the reviewer and fails against the code
as first built."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from writing_workshop import craft
from writing_workshop.document import Manuscript
from writing_workshop.room.personas import skim
from writing_workshop.sources import Ledger, markers, read_claims

ROWS = [{"id": "S1", "title": "Spec", "claims": [
    {"id": 1, "quote": "Tighten the wheel nuts to 110 Nm.",
     "state": "accepted"}]},
    {"id": "S2", "title": "Two", "claims": []}]


def run(text, name, rows=ROWS):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "b"
        root.mkdir()
        (root / "01.md").write_text(text, encoding="utf-8")
        rep = craft.run(Manuscript.load(root), "report", only=[name],
                        options={"sources": rows})
    return [f for f in rep.findings if f.check == name]


class Engine(unittest.TestCase):
    def test_r1_several_sources_in_one_marker(self):
        self.assertEqual([m[0] for m in markers("a [S1, S2] b [S1; S3] "
                                                "c [S01]")],
                         ["S1", "S2", "S1", "S3", "S1"])
        out = run("# A\n\nThe plant closed [S1, S2].\n", "citations")
        self.assertFalse([f for f in out if "never cited" in f.title])

    def test_r2_an_unreadable_ledger_is_kept_and_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / ".workshop"
            ws.mkdir()
            (ws / "sources.json").write_text('{"sources": [{"id": "S1", '
                                             '"title": "Old precious"',
                                             encoding="utf-8")
            src = Path(tmp) / "a.md"
            src.write_text("x\n", encoding="utf-8")
            led = Ledger(ws)
            self.assertTrue(led.problem)
            with self.assertRaises(ValueError):
                led.add(src)
            self.assertIn("Old precious",
                          (ws / "sources.json").read_text(encoding="utf-8"))
            self.assertTrue((ws / "sources.json.unreadable").exists())

    def test_r3_wrong_shapes_are_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / "sources.json").write_text('{"sources": null}',
                                             encoding="utf-8")
            self.assertTrue(Ledger(ws).problem)
            (ws / "sources.json.unreadable").unlink()
            (ws / "sources.json").write_text(json.dumps(
                {"sources": [{"id": "S1", "claims": 5}]}), encoding="utf-8")
            led = Ledger(ws)
            self.assertEqual((led.problem, led.get("S1").claims), ("", []))

    def test_r4_abbreviations_do_not_end_a_sentence(self):
        self.assertEqual(len(read_claims(
            "Tighten the wheel nuts to approx. 110 Nm for safety.")), 1)

    def test_r5_a_marker_after_the_full_stop_belongs_to_the_sentence(self):
        self.assertEqual(len(run("# A\n\nTighten the wheel nuts to 45 Nm. "
                                 "[S1]\n", "quote_drift")), 1)

    def test_r6_may_and_march_are_not_dates(self):
        self.assertEqual(run("# A\n\nWe may proceed now. They march on.\n",
                             "unsupported"), [])
        self.assertEqual(len(run("# A\n\nIt opened on 3 May.\n",
                                 "unsupported")), 1)

    def test_r7_a_quoted_capital_is_not_a_name(self):
        self.assertEqual(run('# A\n\nThe guard said, "Stop here."\n',
                             "unsupported"), [])

    def test_r8_summary_paragraph_starts_and_thousands(self):
        text = ("# Summary\n\nWe recommend the plan.\n\nApprove the purchase "
                "today. It costs 1,200 dollars.\n\n# Body\n\nThe plan costs "
                "1200 dollars.\n")
        self.assertEqual(run(text, "summary_agrees"), [])

    def test_r16_skim(self):
        a = skim("# Head\nThe opening must be replaced by Friday.\n\nBody "
                 "one.\n\nEnd.\n")
        self.assertIn("FIRST PARAGRAPH:\nThe opening must be replaced", a)
        b = skim("Title\n=====\n\nFirst.\n\nLast.\n")
        self.assertIn("TITLE: Title", b)
        self.assertNotIn("====", b)
        c = skim("# T\n\nFirst 5**2.\n\nSECRET BODY PARAGRAPH **x**.\n\n"
                 "Mid.\n\nLast.\n")
        self.assertNotIn("SECRET", c)


if __name__ == "__main__":
    unittest.main()
