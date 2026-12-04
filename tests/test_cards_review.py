"""Review of run 3 (2026-12-04), R6 and R7 in `codex.cards`."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from writing_workshop import Manuscript
from writing_workshop.codex import cards as K
from writing_workshop.types import ACCEPTED, Claim


class R6WholeWords(unittest.TestCase):
    def test_substrings_no_longer_misfile(self):
        for pred in ("originally from", "arrival date", "person of interest",
                     "usually wears", "midwife's name", "unemployed since",
                     "preserves", "statement", "where born", "home state"):
            self.assertEqual(K.kind_of(pred), "trait", pred)

    def test_the_real_ones_still_do(self):
        self.assertEqual(K.kind_of("sister of"), "relationship")
        self.assertEqual(K.kind_of("friends with"), "relationship")
        self.assertEqual(K.kind_of("location"), "state")
        self.assertEqual(K.kind_of("carrying"), "state")


class R7Typography(unittest.TestCase):
    def test_straight_quotes_find_the_curly_sentence(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = "Mara said, “I don’t know the way,” and left."
            (Path(tmp) / "01.md").write_text(f"# One\n\n{text}\n",
                                             encoding="utf-8")
            doc = Manuscript.load(tmp)
            c = Claim(subject="Mara", kind="attribute", predicate="said",
                      value="x", state=ACCEPTED,
                      quote='Mara said, "I don\'t know the way," and left.')
            found = K.relocate([c], doc)
            self.assertEqual(found.orphaned, [])
            (_c, span), = found.moved
            self.assertEqual(doc.prose_of_file("01.md")[span.start:span.end],
                             text)


if __name__ == "__main__":
    unittest.main()
