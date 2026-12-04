"""FS9 (build plan 2026-12-03): a calibrated drift number."""

from __future__ import annotations

import random
import tempfile
import unittest
from pathlib import Path

from writing_workshop import fingerprint as FP

random.seed(7)
WORDS = ("the old forge was cold and the smith waited by the door while rain "
         "came down on the yard and the boy watched her hands").split()


def prose(n_sentences: int, seed: int) -> str:
    rnd = random.Random(seed)
    out = []
    for _ in range(n_sentences):
        n = rnd.randint(8, 16)
        s = " ".join(rnd.choice(WORDS) for _ in range(n))
        out.append(s[0].upper() + s[1:] + ".")
    return " ".join(out)


TEXTS = [prose(60, i) for i in range(6)]


class Calibration(unittest.TestCase):
    def setUp(self):
        self.fp = FP.calibrate(FP.fit(TEXTS), TEXTS)

    def test_the_baselines_own_windows_score_in_the_middle(self):
        pcts = [FP.percentile(self.fp, w)
                for t in TEXTS[:3] for w in FP.windows(t, 4)]
        middle = sorted(pcts)[len(pcts) // 2]
        self.assertTrue(25 <= middle <= 75, middle)

    def test_a_foreign_passage_ranks_high(self):
        foreign = ("Indubitably, notwithstanding considerable epistemological "
                   "reservations, the committee unanimously ratified "
                   "comprehensive procedural amendments. Subsequently, "
                   "administrative implementation commenced expeditiously. "
                   "Nevertheless, multifarious stakeholders articulated "
                   "substantive objections regarding jurisdictional "
                   "boundaries.")
        self.assertGreaterEqual(FP.percentile(self.fp, foreign), 90)

    def test_short_passages_are_ranked_against_short_windows(self):
        self.assertIn("2", self.fp.calibration)
        self.assertIn("16", self.fp.calibration)

    def test_no_calibration_says_none_never_a_guess(self):
        self.assertIsNone(FP.percentile(FP.fit(TEXTS), TEXTS[0][:200]))

    def test_it_survives_save_and_load_and_old_files_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = FP.save(self.fp, Path(tmp) / "fp.json")
            back = FP.load(path)
            self.assertEqual(back.calibration, self.fp.calibration)
            old = Path(tmp) / "old.json"
            old.write_text('{"metrics": {}, "spread": {}}', encoding="utf-8")
            self.assertEqual(FP.load(old).calibration, {})


if __name__ == "__main__":
    unittest.main()
