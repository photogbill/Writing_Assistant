"""Exemplars of the author's own prose (build plan 2026-12-03, FS4)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from writing_workshop import Manuscript
from writing_workshop import exemplars as EX
from writing_workshop.types import Span

TALK = ("“Where were you?” Mara asked.\n\n“Out,” Tom said. “Walking.”\n\n"
        "“In the rain?” she said. “All night, in the rain?”\n\n"
        "“It stopped,” he said. “Around three.”\n\n") * 16
SCENERY = ("The valley lay under a long grey light that came in from the "
           "sea and settled on the slate roofs, the wet hedges and the "
           "orchard where the last of the apples had split on the grass.\n\n"
           ) * 16
ROOM = ("This passage came from The Room and was accepted by the author "
        "after a long and careful afternoon of rewriting the whole scene.\n\n"
        ) * 10


def manuscript(tmp, extra=""):
    root = Path(tmp)
    for i in range(6):
        (root / f"0{i}-ch.md").write_text(
            f"# Chapter {i}\n\n{TALK if i % 2 else SCENERY}", encoding="utf-8")
    if extra:
        (root / "09-room.md").write_text(f"# Room\n\n{extra}",
                                         encoding="utf-8")
    return Manuscript.load(root)


class Exemplars(unittest.TestCase):
    def test_classified_by_measurement(self):
        self.assertEqual(EX.classify(TALK[:600]), "dialogue")
        self.assertEqual(EX.classify(SCENERY[:600]), "description")

    def test_a_dialogue_scene_gets_dialogue_heavy_windows(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = manuscript(tmp)
            picked = EX.choose(doc, EX.kind_of_scene("Mara confronts Tom"))
            self.assertTrue(picked)
            self.assertTrue(all(w.kind == "dialogue" for w in picked))

    def test_an_influenced_span_never_appears(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = manuscript(tmp, extra=ROOM)
            prose = doc.prose_of_file("09-room.md")
            span = Span("09-room.md", 0, len(prose))
            for kind in EX.KINDS:
                for w in EX.choose(doc, kind, exclude=[span], n=10):
                    self.assertNotIn("came from The Room", w.text)

    def test_too_little_clean_text_gives_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "01.md").write_text("# One\n\n" + TALK[:800],
                                             encoding="utf-8")
            self.assertEqual(EX.choose(Manuscript.load(tmp), "dialogue"),
                             [])

    def test_the_scene_kind_comes_from_the_authors_purpose(self):
        self.assertEqual(EX.kind_of_scene("They fight on the bridge"),
                         "action")
        self.assertEqual(EX.kind_of_scene("She remembers the winter"),
                         "interior")
        self.assertEqual(EX.kind_of_scene("Dawn over the valley"),
                         "description")


if __name__ == "__main__":
    unittest.main()
