# SPDX-License-Identifier: Apache-2.0
"""Exemplars of the author's own prose (build plan 2026-12-03, FS4).

A voice card is adjectives and measurements. For the author's OWN voice,
two or three real passages are the strongest lever there is — so the
manuscript is cut into windows, each window is classified BY MEASUREMENT
(dialogue share, sentence length, interior-thought words) as dialogue,
action, description or interior, and the best matches for the scene to be
written are chosen.

ONLY TEXT THE AUTHOR WROTE. The caller passes `exclude` — the spans The
Room contributed and the paragraphs a draft run wrote, both found by
`influence.Influences.spans_in` — and any window touching one is never a
candidate. Under `MIN_CLEAN_WORDS` of clean text there are no exemplars at
all, and the host says so.

No model, no Qt, no host import.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

KINDS = ("dialogue", "action", "description", "interior")
MIN_CLEAN_WORDS = 2000
WINDOW_WORDS = (120, 260)          # a window is this long, in words
_INTERIOR = re.compile(
    r"\b(thought|wondered|remembered|knew|felt|realised|realized|wished|"
    r"feared|hoped|imagined|believed|doubted|supposed)\b", re.I)
#: Review R10: British single-quote dialogue (‘…’) counts as dialogue too.
_QUOTED = re.compile(r"[“\"‘]([^”\"’]*)[”\"’]")

#: Purpose words that say what kind of scene is coming. Arithmetic on the
#: author's own scene purpose and feel, nothing more.
_KIND_WORDS = {
    "dialogue": ("argue", "argues", "talk", "talks", "tell", "tells", "ask",
                 "asks", "confront", "confronts", "confess", "confesses",
                 "negotiate", "conversation", "interrogate", "persuade"),
    "action": ("fight", "fights", "run", "runs", "chase", "escape",
               "escapes", "attack", "attacks", "flee", "flees", "race",
               "storm", "battle", "struggle", "rescue"),
    "interior": ("remember", "remembers", "decide", "decides", "realise",
                 "realises", "realize", "realizes", "grieve", "grieves",
                 "doubt", "doubts", "alone", "reflect", "reflects"),
}


@dataclass
class Window:
    text: str
    path: str
    start: int
    end: int
    kind: str
    words: int
    dialogue: float
    sentence_words: float


def measure(text: str) -> dict:
    words = len(text.split())
    quoted = sum(len(m.group(1)) for m in _QUOTED.finditer(text))
    sentences = [s for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s]
    return {"words": words,
            "dialogue": quoted / max(1, len(text)),
            "sentence_words": words / max(1, len(sentences)),
            "interior": 100.0 * len(_INTERIOR.findall(text)) / max(1, words)}


def classify(text: str) -> str:
    m = measure(text)
    if m["dialogue"] >= 0.35:
        return "dialogue"
    if m["interior"] >= 1.5:
        return "interior"
    if m["sentence_words"] <= 12:
        return "action"
    return "description"


def kind_of_scene(purpose: str, feel: str = "") -> str:
    low = f"{purpose} {feel}".lower()
    words = set(re.findall(r"[a-z]+", low))
    for kind in ("dialogue", "action", "interior"):
        if words & set(_KIND_WORDS[kind]):
            return kind
    return "description"


def _overlaps(path, start, end, spans) -> bool:
    return any(s.path == path and s.start < end and start < s.end
               for s in spans)


def _window(pieces, path) -> Window:
    """pieces: [(text, start, end)] in order."""
    text = "\n\n".join(p[0].strip() for p in pieces)
    m = measure(text)
    return Window(text, path, pieces[0][1], pieces[-1][2], classify(text),
                  m["words"], round(m["dialogue"], 3),
                  round(m["sentence_words"], 1))


def _pieces(para) -> list:
    """A paragraph as (text, start, end) pieces no longer than the window:
    a single long paragraph is cut at sentence boundaries (review R10)."""
    text, start = para.text, para.span.start
    if len(text.split()) <= WINDOW_WORDS[1]:
        return [(text, start, para.span.end)]
    out, cur, cur_start, pos = [], [], start, 0
    for m in re.finditer(r".+?(?:[.!?…]+[\"”’)]*\s+|$)", text, re.S):
        sentence = m.group(0)
        if cur and len(" ".join(cur + [sentence]).split()) > WINDOW_WORDS[1]:
            out.append((" ".join(cur).strip(), cur_start, start + pos))
            cur, cur_start = [], start + pos
        cur.append(sentence)
        pos = m.end()
    if cur:
        out.append((" ".join(cur).strip(), cur_start, start + pos))
    return out


def windows(doc, exclude=()) -> list:
    """Paragraphs grouped into windows of WINDOW_WORDS, per file, none
    touching an excluded span. A paragraph that would overflow a window
    starts the next one instead of being thrown away (review R10)."""
    out = []
    spans = list(exclude or ())
    for src in doc.files:
        if getattr(src, "derived", False):
            continue
        group: list = []
        for para in doc.paragraphs():
            if para.span.path != src.rel:
                continue
            if _overlaps(para.span.path, para.span.start, para.span.end,
                         spans):
                group = []          # a window never straddles excluded text
                continue
            for piece in _pieces(para):
                words = len(piece[0].split())
                total = sum(len(p[0].split()) for p in group)
                if group and total + words > WINDOW_WORDS[1]:
                    if total >= WINDOW_WORDS[0]:
                        out.append(_window(group, src.rel))
                    group = []
                group.append(piece)
                if sum(len(p[0].split()) for p in group) >= WINDOW_WORDS[0]:
                    out.append(_window(group, src.rel))
                    group = []
    return out


def clean_words(doc, exclude=()) -> int:
    spans = list(exclude or ())
    return sum(len(p.text.split()) for p in doc.paragraphs()
               if not _overlaps(p.span.path, p.span.start, p.span.end,
                                spans))


def choose(doc, kind: str, *, exclude=(), n: int = 3) -> list:
    """Up to `n` windows for a scene of `kind`, matching kind first, then
    nearest to the middle of the window length; [] under MIN_CLEAN_WORDS.
    Deterministic: the same manuscript gives the same exemplars."""
    if clean_words(doc, exclude) < MIN_CLEAN_WORDS:
        return []
    mid = sum(WINDOW_WORDS) / 2
    pool = windows(doc, exclude)
    if not pool:
        import logging
        logging.getLogger("writing_workshop.exemplars").warning(
            "exemplars: enough clean text but no window could be cut from "
            "it")
    pool.sort(key=lambda w: (w.kind != kind, abs(w.words - mid), w.path,
                             w.start))
    picked, seen_files = [], set()
    for w in pool:
        if len(picked) >= n:
            break
        if w.path in seen_files and len(seen_files) < len(
                {x.path for x in pool}):
            continue                # spread across chapters when possible
        picked.append(w)
        seen_files.add(w.path)
    return picked
