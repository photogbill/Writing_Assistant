"""A story clock (build plan 2026-12-03, FC5). Each conflict kind with a
positive and a negative case."""

from __future__ import annotations

import unittest

from writing_workshop.continuity import clock as K


def ev(label, order, day, time="", place="", people=(), opening=""):
    return K.Event(label, order, day, time, place, list(people), opening)


def kinds(events, **kw):
    return [c.kind for c in K.check(events, **kw)[0]]


class Clock(unittest.TestCase):
    def test_two_places_at_once(self):
        a = ev("ch 1", 1, 3, "evening", "the forge", ["Mara"])
        self.assertIn("two places", kinds(
            [a, ev("ch 2", 2, 3, "evening", "the harbour", ["Mara"])]))
        self.assertNotIn("two places", kinds(
            [a, ev("ch 2", 2, 3, "night", "the harbour", ["Mara"])]))
        self.assertNotIn("two places", kinds(
            [a, ev("ch 2", 2, 3, "evening", "the harbour", ["Tom"])]))

    def test_too_fast(self):
        travel = {("the forge", "the capital"): 4}
        a = ev("ch 1", 1, 1, "", "the forge", ["Mara"])
        self.assertIn("too fast", kinds(
            [a, ev("ch 2", 2, 3, "", "the capital", ["Mara"])],
            travel=travel))
        self.assertNotIn("too fast", kinds(
            [a, ev("ch 2", 2, 6, "", "the capital", ["Mara"])],
            travel=travel))

    def test_elapsed_phrase(self):
        a = ev("ch 1", 1, 1)
        self.assertIn("elapsed", kinds(
            [a, ev("ch 2", 2, 2, opening="Three days later, the rain.")]))
        self.assertNotIn("elapsed", kinds(
            [a, ev("ch 2", 2, 4, opening="Three days later, the rain.")]))
        self.assertNotIn("elapsed", kinds(
            [a, ev("ch 2", 2, 2, opening="The next morning was cold.")]))

    def test_ages(self):
        self.assertIn("age", kinds([], ages=[("Mara", 30, 1, "ch 1"),
                                             ("Mara", 33, 40, "ch 5")]))
        self.assertNotIn("age", kinds([], ages=[("Mara", 30, 1, "ch 1"),
                                                ("Mara", 31, 380, "ch 9")]))

    def test_unset_is_reported_not_guessed(self):
        conflicts, unset = K.check([ev("ch 1", 1, 1), ev("ch 2", 2, None)])
        self.assertEqual(unset, ["ch 2"])
        self.assertEqual(conflicts, [])

    def test_parse_when(self):
        self.assertEqual(K.parse_when("Day 3, evening"), (3, "evening"))
        self.assertEqual(K.parse_when(""), (None, ""))


if __name__ == "__main__":
    unittest.main()
