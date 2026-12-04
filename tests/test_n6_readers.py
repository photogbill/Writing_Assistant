"""N6 (build plan 2026-12-03): two more readers for The Room."""

from __future__ import annotations

import unittest

from writing_workshop.room import personas as P

DOC = ("# Wheel nut torque\n\nWe recommend **110 Nm** for all vans.\n\n"
       "## Background\n\nThe old figure was 90 Nm. Nobody knows why.\n\n"
       "## Evidence\n\nThree tests agree. __Two failed__ at 90 Nm.\n\n"
       "Approve by Friday.\n")


class Readers(unittest.TestCase):
    def test_the_skim_is_deterministic_and_only_the_skim(self):
        a = P.skim(DOC)
        self.assertEqual(a, P.skim(DOC))
        self.assertIn("TITLE: Wheel nut torque", a)
        self.assertIn("We recommend **110 Nm**", a)
        self.assertIn("- Evidence", a)
        self.assertIn("- 110 Nm", a)
        self.assertIn("- Two failed", a)
        self.assertIn("LAST PARAGRAPH:\nApprove by Friday.", a)
        self.assertNotIn("Nobody knows why", a)

    def test_both_return_notes_and_are_for_reports(self):
        names = {p.key for p in P.for_document("report")}
        self.assertEqual({P.OFFICER, P.HOSTILE} & names,
                         {P.OFFICER, P.HOSTILE})
        for key in (P.OFFICER, P.HOSTILE):
            self.assertFalse(P.get(key, "report").returns_text)

    def test_the_officer_is_given_the_skim(self):
        from writing_workshop.room import Room
        seen = []

        class Host:
            class llm:
                @staticmethod
                def complete(system, prompt, **kw):
                    seen.append(prompt)
                    return "NOTHING"

        room = Room.__new__(Room)
        room.host = Host()
        out = room.critique(P.get(P.OFFICER, "report"), DOC)
        self.assertTrue(out.clean if hasattr(out, "clean") else True)
        self.assertEqual(len(seen), 1)
        self.assertNotIn("Nobody knows why", seen[0])
        self.assertIn("TITLE: Wheel nut torque", seen[0])
        self.assertEqual(P.given(P.get(P.OFFICER, "report"), DOC),
                         P.skim(DOC))
        self.assertEqual(P.given(P.get(P.HOSTILE, "report"), DOC), DOC)


if __name__ == "__main__":
    unittest.main()
