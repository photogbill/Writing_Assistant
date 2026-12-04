"""The slop ledger (build plan 2026-12-03, FS7). No Qt, no model."""

from __future__ import annotations

import unittest

from writing_workshop import slop as S

AUTHOR = ("Mara set the tongs down and listened to the rain. " * 40
          + "a shiver ran down her spine. " * 30)
GENERATED = ("Mara turned. A shiver ran down her spine. The rain kept on. "
             "Tom watched, a testament to his patience. " * 30)


class Ledger(unittest.TestCase):
    def test_a_planted_phrase_the_author_never_uses_is_listed(self):
        rows = S.over_represented(GENERATED, AUTHOR)
        self.assertTrue(any("testament to his patience" in r[0]
                            for r in rows), rows)

    def test_a_phrase_the_author_uses_as_often_is_not(self):
        rows = S.over_represented(GENERATED, AUTHOR)
        self.assertFalse(any("shiver ran down" in r[0] for r in rows), rows)

    def test_merge_accumulates_and_top_respects_pins_and_releases(self):
        e = S.merge({}, [("a testament to", 30, 0, 50.0),
                         ("in the end", 5, 0, 8.0)])
        e = S.merge(e, [("a testament to", 10, 0, 40.0)])
        self.assertEqual(e["phrases"]["a testament to"]["count"], 40)
        e["pinned"] = ["the weight of"]
        e["released"] = ["in the end"]
        self.assertEqual(S.top(e), ["the weight of", "a testament to"])

    def test_count_in_finds_whole_phrases(self):
        self.assertEqual(S.count_in("A testament to it. Testament to.",
                                    ["a testament to", "testament to"]),
                         [("testament to", 2), ("a testament to", 1)])


if __name__ == "__main__":
    unittest.main()
