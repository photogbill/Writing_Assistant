# SPDX-License-Identifier: Apache-2.0
"""Canon cards and anchors (build plan 2026-12-03, FC4).

CARDS. `compile` builds one card per subject BY CODE from the Codex's
claims: what never changes (traits), where things stand now (states),
who they are to whom (relationships), and every superseded value as
history. A card is a view — nothing here writes a claim — and it is only
as true as what the author accepted: proposed claims are counted, never
shown as canon.

ONE NAME VOCABULARY. A subject goes by several names ("Mara", "Dr.
Ruiz"). The HOST owns that list (ATK's Storyline aliases); `compile`
takes it as `names`, so a claim about "Dr. Ruiz" lands on Mara's card.

ANCHORS. A claim already stores the exact sentence it came from
(`quote`). `relocate` finds that sentence in the manuscript as it is now —
whitespace and line breaks ignored — so a paragraph that MOVED keeps its
claims, and a claim whose sentence is GONE is ORPHANED: listed, for the
author or `reconsider`, never silently kept as if still evidenced. No
schema change: the quote is the anchor.

Engine boundary: no `atk`, no Qt.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from writing_workshop.types import ACCEPTED, PROPOSED, SUPERSEDED, Span

#: Predicates that are expected to move. The host has its own list for its
#: ledger; this one only decides which section of a card a claim sits in.
#: WHOLE WORDS (review 2026-12-04, R6 — the host fixed the same class of
#: bug): as substrings, "statement" and "home state" were states and
#: "where born" a current state. "where", "state" and "status" are gone.
STATE_WORDS = ("location", "whereabouts", "mood", "feeling", "injury",
               "injured", "wound", "wounded", "wearing", "carrying",
               "holding", "condition", "doing")
#: Predicates that relate the subject to someone else.
RELATION_WORDS = ("sister", "brother", "mother", "father", "son of",
                  "daughter", "married", "wife", "husband", "friend",
                  "enemy", "rival", "works for", "member of", "leads",
                  "serves", "partner", "ally", "lover", "child of",
                  "parent of", "employ")


def _low(text) -> str:
    return " ".join(str(text or "").lower().split())


def _words_re(words):
    return re.compile(r"\b(?:" + "|".join(re.escape(w) for w in words)
                      + r")(?:s|es)?\b")


_RELATION_RE = _words_re(RELATION_WORDS)
_STATE_RE = _words_re(STATE_WORDS)


def kind_of(predicate: str) -> str:
    """"relationship" | "state" | "trait" — by the predicate's WHOLE words
    ("ally" is not inside "originally", "wife" not inside "midwife's")."""
    low = _low(predicate)
    if _RELATION_RE.search(low):
        return "relationship"
    if _STATE_RE.search(low):
        return "state"
    return "trait"


@dataclass
class Card:
    subject: str
    names: list = field(default_factory=list)
    traits: dict = field(default_factory=dict)        # predicate -> Claim
    states: dict = field(default_factory=dict)        # predicate -> Claim
    relationships: list = field(default_factory=list)
    history: list = field(default_factory=list)       # (pred, old, new)
    proposed: int = 0

    @property
    def empty(self) -> bool:
        return not (self.traits or self.states or self.relationships)

    def lines(self) -> list:
        """The card as text, for a brief or a view."""
        head = self.subject + (f" (also: {', '.join(self.names[1:])})"
                               if len(self.names) > 1 else "")
        out = [head]
        for label, rows in (("is", self.traits), ("now", self.states)):
            for pred, claim in sorted(rows.items()):
                out.append(f"  {label} · {pred}: {claim.value}")
        for claim in self.relationships:
            out.append(f"  to others · {claim.predicate}: {claim.value}")
        for pred, old, new in self.history:
            out.append(f"  was · {pred}: {old}" + (f" (now {new})"
                                                   if new else ""))
        if self.proposed:
            out.append(f"  ({self.proposed} proposed claim(s) not yet "
                       f"accepted — not canon)")
        return out


def compile(claims, subject: str, names=()) -> Card:   # noqa: A001
    """The card for `subject`, from `claims` (any states)."""
    wanted = [subject] + [n for n in names or () if _low(n) != _low(subject)]
    keys = {_low(n) for n in wanted if str(n).strip()}
    card = Card(subject=subject, names=[str(n).strip() for n in wanted
                                        if str(n).strip()])
    by_id = {getattr(c, "id", 0): c for c in claims or ()}
    for claim in claims or ():
        if _low(claim.subject) not in keys:
            continue
        if claim.state == PROPOSED:
            card.proposed += 1
            continue
        kind = kind_of(claim.predicate)
        if claim.state == ACCEPTED:
            if kind == "relationship":
                card.relationships.append(claim)
            else:
                (card.states if kind == "state" else card.traits)[
                    claim.predicate] = claim
        elif claim.state == SUPERSEDED:
            new = by_id.get(getattr(claim, "superseded_by", 0))
            card.history.append((claim.predicate, claim.value,
                                 getattr(new, "value", "")))
    return card


def compile_all(claims, cast) -> list:
    """Cards for a cast given as [(name, [aliases…])], empty ones left out."""
    out = []
    for name, aliases in cast or ():
        card = compile(claims, name, aliases)
        if not card.empty or card.history:
            out.append(card)
    return out


# ---------------------------------------------------------------------------
# anchors
# ---------------------------------------------------------------------------

#: Review R7: typography folded on BOTH sides, one character for one, so
#: positions in the folded prose are positions in the real prose. A quote
#: copied with straight quotes is the manuscript's curly-quoted sentence.
_FOLD = str.maketrans({"\u2019": "'", "\u2018": "'", "\u201c": '"',
                       "\u201d": '"', "\u2014": "-", "\u2013": "-",
                       "\u00a0": " ", "\u2026": "."})


def _fold(text: str) -> str:
    return str(text or "").translate(_FOLD)


def _pattern(quote: str):
    folded = _fold(str(quote or "").replace("...", "\u2026"))
    words = folded.split()
    if len(words) < 3:
        return None          # too short to anchor on — never guessed
    return re.compile(r"\s+".join(re.escape(w) for w in words), re.I)


@dataclass
class Relocated:
    moved: list = field(default_factory=list)      # (claim, new Span)
    found: list = field(default_factory=list)      # claims still in place
    orphaned: list = field(default_factory=list)   # quote no longer there
    unanchored: list = field(default_factory=list)  # no usable quote


def relocate(claims, doc) -> Relocated:
    """Find each claim's sentence in `doc` (a `Manuscript`) as it is now.

    Rejected claims are skipped. A claim with no quote, or one too short
    to anchor on, is `unanchored` — reported, not guessed at."""
    out = Relocated()
    prose = {f.rel: _fold(doc.prose_of_file(f.rel) or "")
             for f in doc.files if not getattr(f, "derived", False)}
    for claim in claims or ():
        if claim.state not in (ACCEPTED, PROPOSED):
            continue
        rx = _pattern(claim.quote)
        if rx is None:
            out.unanchored.append(claim)
            continue
        hit = None
        old = getattr(claim, "span", None)
        order = sorted(prose, key=lambda rel: rel != getattr(old, "path", ""))
        for rel in order:
            m = rx.search(prose[rel])
            if m:
                hit = Span(rel, m.start(), m.end())
                break
        if hit is None:
            out.orphaned.append(claim)
        elif old is None or (old.path, old.start) != (hit.path, hit.start):
            out.moved.append((claim, hit))
        else:
            out.found.append(claim)
    return out
