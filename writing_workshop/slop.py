# SPDX-License-Identifier: Apache-2.0
"""A slop ledger per model (build plan 2026-12-03, FS7).

A model cannot see its own tics; they can be counted. After a run, every
3- to 5-word phrase in the GENERATED text is compared with the author's
own clean text. A phrase the model uses far more often than the author
does is a tic of that model: the most over-represented are kept per model
file name, and the host puts the top ones in the prompt (one AVOID line),
in its draft checks (a finding with counts) and in its best-of-N score.

The ledger is plain data; the host decides where it lives (ATK keeps it
beside the author profiles, never under C:\\ or a user profile).
Arithmetic only — no model reads its own output here.
"""

from __future__ import annotations

import re
from collections import Counter

#: Phrases of these lengths, in words.
SIZES = (3, 4, 5)
#: A phrase must occur at least this often in the generated text to count.
MIN_COUNT = 4
#: ...and at least this many times more often (per word) than the author.
MIN_RATIO = 4.0
#: Words that make a phrase meaningless on their own.
_FILLER = frozenset("the a an and of to in on at it is was he she they i you "
                    "his her their its that this with for as by".split())
TOP = 20


#: Review R8: typography folded before counting, so the author's "didn't"
#: and the model's "didn’t" are one word, not a false tic.
_FOLD = str.maketrans({"\u2019": "'", "\u2018": "'", "\u201c": '"',
                       "\u201d": '"', "\u2014": "-", "\u2013": "-"})


def _fold(text: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKC", str(text or "")).translate(_FOLD)


def _words(text: str) -> list:
    return re.findall(r"[a-z']+", _fold(text).lower())


def phrases(text: str, sizes=SIZES) -> Counter:
    """Counts of every phrase that is not only filler words. A phrase never
    crosses a sentence or a line: "her spine. The rain" is not a phrase."""
    out: Counter = Counter()
    for piece in re.split(r"[.!?;:\n\u2026]+", text or ""):
        words = _words(piece)
        for n in sizes:
            for i in range(len(words) - n + 1):
                gram = words[i:i + n]
                if all(w in _FILLER for w in gram):
                    continue
                out[" ".join(gram)] += 1
    return out


def over_represented(generated: str, author: str, *,
                     min_count: int = MIN_COUNT,
                     min_ratio: float = MIN_RATIO) -> list:
    """[(phrase, generated count, author count, ratio)], worst first.

    Rates are per word of each text, with one phantom occurrence added to
    the author's side so a phrase the author never used is compared with
    a small rate rather than divided by zero. A shorter phrase contained
    in a listed longer one with the same count is dropped (the longer one
    says it)."""
    gen, own = phrases(generated), phrases(author)
    gw, aw = max(1, len(_words(generated))), max(1, len(_words(author)))
    rows = []
    for phrase, n in gen.items():
        if n < min_count:
            continue
        ratio = (n / gw) / ((own.get(phrase, 0) + 1) / aw)
        if ratio >= min_ratio:
            rows.append((phrase, n, own.get(phrase, 0), round(ratio, 1)))
    # Longest first among equals, so a shorter phrase inside a listed
    # longer one with no more uses is dropped below.
    rows.sort(key=lambda r: (-r[3], -r[1], -len(r[0].split()), r[0]))
    kept = []
    for row in rows:
        if any(row[0] in k[0] and row[1] <= k[1] for k in kept):
            continue
        kept.append(row)
    return kept


def merge(entry: dict, rows) -> dict:
    """Fold a run's rows into one model's ledger entry:
    {"phrases": {phrase: {"count", "author", "ratio"}}, "pinned": [],
    "released": []}. Counts accumulate across runs."""
    entry = {"phrases": dict(entry.get("phrases") or {}),
             "pinned": list(entry.get("pinned") or []),
             "released": list(entry.get("released") or [])}
    for phrase, n, own, ratio in rows:
        old = entry["phrases"].get(phrase, {})
        entry["phrases"][phrase] = {
            "count": int(old.get("count", 0)) + int(n),
            "author": int(own), "ratio": max(float(old.get("ratio", 0)),
                                             float(ratio))}
    return entry


def top(entry: dict, n: int = TOP) -> list:
    """The phrases to avoid: pinned first, then the worst, never a
    released one."""
    released = set(entry.get("released") or [])
    pinned = [p for p in entry.get("pinned") or [] if p not in released]
    rest = sorted(((p, v) for p, v in (entry.get("phrases") or {}).items()
                   if p not in released and p not in pinned),
                  key=lambda pv: (-pv[1].get("ratio", 0),
                                  -pv[1].get("count", 0), pv[0]))
    return (pinned + [p for p, _v in rest])[:n]


def count_in(text: str, phrase_list) -> list:
    """[(phrase, count)] of listed phrases found in `text`, most first."""
    low = " ".join(_words(text))
    out = []
    for phrase in [" ".join(_words(p)) for p in phrase_list]:
        n = len(re.findall(rf"(?<![a-z']){re.escape(phrase)}(?![a-z'])",
                           low))
        if n:
            out.append((phrase, n))
    out.sort(key=lambda r: -r[1])
    return out
