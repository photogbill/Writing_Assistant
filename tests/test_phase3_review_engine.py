"""Review of Phase 3 (2026-12-04): R2, R8 and R10, engine side."""

from __future__ import annotations

import random
import tempfile
import unittest
from pathlib import Path

from writing_workshop import Manuscript
from writing_workshop import exemplars as EX
from writing_workshop import fingerprint as FP
from writing_workshop import slop as S

WORDS = ("the old forge was cold and the smith waited by the door while rain "
         "came down on the yard and the boy watched her hands").split()


def prose(n, seed):
    rnd = random.Random(seed)
    return " ".join((" ".join(rnd.choice(WORDS) for _ in range(
        rnd.randint(8, 16)))).capitalize() + "." for _ in range(n))


class R2Unmeasurable(unittest.TestCase):
    def test_too_short_to_measure_is_none_not_zero(self):
        texts = [prose(60, i) for i in range(5)]
        fp = FP.calibrate(FP.fit(texts), texts)
        self.assertIsNone(FP.percentile(fp, "Hello."))
        self.assertIsNone(FP.percentile(fp, "Yes. No."))


class R8Typography(unittest.TestCase):
    def test_curly_and_straight_apostrophes_are_one_word(self):
        author = "She didn't look back at the forge. " * 40
        model = "She didn’t look back at the forge. " * 40
        self.assertEqual(S.over_represented(model, author), [])

    def test_count_in_finds_the_curly_form(self):
        self.assertEqual(S.count_in("She didn’t look back.",
                                    ["didn't look back"]),
                         [("didn't look back", 1)])


class R10LongParagraphs(unittest.TestCase):
    def _doc(self, tmp, paras):
        for i in range(4):
            (Path(tmp) / f"0{i}.md").write_text(
                f"# C{i}\n\n" + "\n\n".join(paras), encoding="utf-8")
        return Manuscript.load(tmp)

    def test_285_word_paragraphs_still_give_windows(self):
        para = " ".join(f"Sentence number {i} runs on about the yard and "
                        f"the rain." for i in range(26))       # ~286 words
        with tempfile.TemporaryDirectory() as tmp:
            doc = self._doc(tmp, [para] * 6)
            self.assertGreater(len(EX.windows(doc)), 0)
            self.assertTrue(EX.choose(doc, "description"))

    def test_alternating_110_and_160_word_paragraphs(self):
        a = " ".join(["word"] * 109) + "."
        b = " ".join(["word"] * 159) + "."
        with tempfile.TemporaryDirectory() as tmp:
            doc = self._doc(tmp, [a, b] * 6)
            self.assertGreater(len(EX.windows(doc)), 0)

    def test_single_quote_dialogue_is_dialogue(self):
        text = "‘Where were you?’ she asked. ‘Out,’ he said. " * 20
        self.assertEqual(EX.classify(text), "dialogue")


if __name__ == "__main__":
    unittest.main()
