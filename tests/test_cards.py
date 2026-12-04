"""Canon cards and anchors (build plan 2026-12-03, FC4). No Qt, no model."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from writing_workshop import Manuscript
from writing_workshop.codex import cards as K
from writing_workshop.types import (ACCEPTED, PROPOSED, REJECTED,
                                    SUPERSEDED, Claim, Span)


def claim(subject, predicate, value, state=ACCEPTED, cid=0, by=0,
          quote="", span=None):
    return Claim(subject=subject, kind="attribute", predicate=predicate,
                 value=value, state=state, id=cid, superseded_by=by,
                 quote=quote, span=span)


class Cards(unittest.TestCase):
    def test_a_claim_about_an_alias_lands_on_the_card(self):
        card = K.compile([claim("Dr. Ruiz", "eye colour", "grey")], "Mara",
                         ["Dr. Ruiz"])
        self.assertEqual(card.traits["eye colour"].value, "grey")
        self.assertEqual(card.names, ["Mara", "Dr. Ruiz"])

    def test_traits_states_relationships_and_history(self):
        claims = [claim("Mara", "eye colour", "grey"),
                  claim("Mara", "location", "the harbour", cid=2),
                  claim("Mara", "location", "the lighthouse",
                        state=SUPERSEDED, by=2),
                  claim("Mara", "sister of", "Ilse"),
                  claim("Mara", "age", "40", state=PROPOSED),
                  claim("Mara", "hair", "red", state=REJECTED),
                  claim("Tom", "eye colour", "blue")]
        card = K.compile(claims, "Mara")
        self.assertEqual(list(card.traits), ["eye colour"])
        self.assertEqual(card.states["location"].value, "the harbour")
        self.assertEqual([c.value for c in card.relationships], ["Ilse"])
        self.assertEqual(card.history,
                         [("location", "the lighthouse", "the harbour")])
        self.assertEqual(card.proposed, 1)
        text = "\n".join(card.lines())
        self.assertIn("now · location: the harbour", text)
        self.assertIn("was · location: the lighthouse (now the harbour)",
                      text)
        self.assertNotIn("red", text)
        self.assertNotIn("40", text)

    def test_compile_all_leaves_out_people_with_nothing(self):
        cards = K.compile_all([claim("Mara", "eye colour", "grey")],
                              [("Mara", []), ("Tom", [])])
        self.assertEqual([c.subject for c in cards], ["Mara"])


QUOTE = "Mara kept the bronze sword under the anvil."


class Anchors(unittest.TestCase):
    def doc(self, text):
        self._t = tempfile.TemporaryDirectory()
        root = Path(self._t.name)
        (root / "01-one.md").write_text(text, encoding="utf-8")
        self.addCleanup(self._t.cleanup)
        return Manuscript.load(root)

    def test_moving_a_paragraph_keeps_its_claims(self):
        before = self.doc(f"# One\n\nThe forge was cold.\n\n{QUOTE}\n")
        c = claim("Mara", "keeps", "the sword", quote=QUOTE)
        (_c, span), = K.relocate([c], before).moved
        c.span = span
        after = self.doc(f"# One\n\n{QUOTE}\n\nThe forge was cold.\n")
        moved = K.relocate([c], after)
        self.assertEqual(moved.orphaned, [])
        self.assertEqual(len(moved.moved), 1)
        self.assertLess(moved.moved[0][1].start, span.start)

    def test_a_reflowed_sentence_is_still_found(self):
        doc = self.doc("# One\n\nMara kept the bronze\nsword under the "
                       "anvil.\n")
        c = claim("Mara", "keeps", "the sword", quote=QUOTE)
        self.assertEqual(K.relocate([c], doc).orphaned, [])

    def test_deleting_the_sentence_orphans_the_claim(self):
        doc = self.doc("# One\n\nThe forge was cold.\n")
        c = claim("Mara", "keeps", "the sword", quote=QUOTE)
        self.assertEqual(K.relocate([c], doc).orphaned, [c])

    def test_no_usable_quote_is_reported_not_guessed(self):
        doc = self.doc("# One\n\nMara.\n")
        c = claim("Mara", "is", "here", quote="Mara.")
        self.assertEqual(K.relocate([c], doc).unanchored, [c])

    def test_unchanged_is_found_in_place(self):
        doc = self.doc(f"# One\n\n{QUOTE}\n")
        c = claim("Mara", "keeps", "the sword", quote=QUOTE)
        (_c, span), = K.relocate([c], doc).moved
        c.span = span
        self.assertEqual(K.relocate([c], doc).found, [c])


if __name__ == "__main__":
    unittest.main()
