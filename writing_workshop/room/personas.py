# SPDX-License-Identifier: Apache-2.0
"""The cast of The Room.

Four readers, and the fourth is the one worth adding. A line editor and an
expander exist in every writing tool on earth; an ADVERSARIAL READER —
*the tired technician at 3am who will misread this step*, *the reader
skimming on a train who has forgotten who Mira is* — finds real defects and
is not a stylist, which means it cannot flatten the prose while helping.

Two properties every persona here has, and they are structural rather than
polite:

* **`returns_text` says what the output IS.** A persona that rewrites goes
  to the diff surface where the author accepts sentence by sentence. A
  persona that criticises returns notes and can never be "applied". Getting
  this wrong is how a critique ends up pasted into a manuscript.
* **No persona ever sees another's output.** Isolation is architectural,
  not a system prompt — the Athena lesson, learned the expensive way: a
  shared conversation and KV cache leak between voices whatever the prompt
  says, and the whole point of a second opinion is that it is second.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

LINE_EDITOR = "line_editor"
CONTINUITY_READER = "continuity_reader"
EXPANDER = "expander"
ADVERSARY = "adversary"
OFFICER = "officer"
HOSTILE = "hostile_reviewer"


@dataclass(frozen=True)
class Persona:
    key: str
    label: str
    blurb: str
    system: str
    instruction: str
    returns_text: bool
    temperature: float = 0.3
    wants_claims: bool = False
    doc_types: tuple[str, ...] = ("technical", "fiction")
    #: N6: what the persona is GIVEN, made by code: "" = the passage as it
    #: is; "skim" = only what a skimmer sees (`skim`).
    sees: str = ""


_LINE = Persona(
    LINE_EDITOR, "The Line Editor",
    "Syntax, active voice, rhythm. Returns revised text and nothing else.",
    "You are a line editor. You return revised prose and never commentary. "
    "You preserve the author's vocabulary, register and sentence rhythm; "
    "you are not here to make the writing sound like you. You never add "
    "facts, never remove information, and never change a number, a name or "
    "a unit.",
    "Revise the passage below. Return ONLY the revised passage, with no "
    "preamble, no explanation and no markdown fence.",
    returns_text=True, temperature=0.25)

_CONTINUITY = Persona(
    CONTINUITY_READER, "The Continuity Reader",
    "Reads the passage against the Codex and reports what disagrees.",
    "You check a passage against a list of established facts. You report "
    "disagreements and nothing else. You do not rewrite, you do not "
    "improve, and you never assert a fact that is not in the list or in "
    "the passage.",
    "List anything in the passage that disagrees with the established "
    "facts. For each, quote the exact phrase and name the fact it "
    "contradicts. If nothing disagrees, answer exactly: NOTHING.",
    returns_text=False, temperature=0.0, wants_claims=True,
    doc_types=("technical", "fiction", "lyrics"))

_EXPANDER = Persona(
    EXPANDER, "The Expander",
    "Beats into prose, with the governing facts already in view.",
    "You turn notes and beats into prose in the author's own voice. You "
    "use only what the notes and the established facts give you. You "
    "invent no names, no numbers and no events.",
    "Write the passage the notes below describe. Match the surrounding "
    "prose. Return ONLY the prose.",
    returns_text=True, temperature=0.6, wants_claims=True)

_ADVERSARY_TECH = Persona(
    ADVERSARY, "The Adversarial Reader",
    "The tired technician at 3am who will misread this step.",
    "You are a technician reading a procedure at three in the morning, "
    "tired, with cold hands and a torch in your teeth. You are competent "
    "and you are not careful. You report every place this text could be "
    "MISREAD, not every place it could be improved.",
    "Read the passage as that technician. List each place you could take "
    "the wrong action, quoting the exact words and saying what you would "
    "do instead. If there is nowhere, answer exactly: NOTHING.",
    returns_text=False, temperature=0.2, doc_types=("technical",))

_ADVERSARY_FIC = Persona(
    ADVERSARY, "The Adversarial Reader",
    "The reader skimming on a train who has forgotten who Mira is.",
    "You are a reader on a train, half attending, four chapters since you "
    "last picked the book up. You report every place you would be LOST or "
    "would have to turn back, not every place the prose could be better.",
    "Read the passage as that reader. List each place you would lose the "
    "thread — an unexplained name, an unclear who-is-speaking, a "
    "reference to something you no longer remember. Quote the words. If "
    "there is nowhere, answer exactly: NOTHING.",
    returns_text=False, temperature=0.2, doc_types=("fiction",))

#: LYRICS GOT NO READERS AT ALL until 2026-10-28 — `for_document("lyrics")`
#: returned an empty list and The Room showed an empty picker with no word
#: of why. A lyric has its own two: an editor who keeps the tune, and the
#: singer, who is to a lyric what the 3am technician is to a procedure.
_LINE_LYRIC = Persona(
    LINE_EDITOR, "The Line Editor",
    "Tightens a lyric without breaking the tune: syllables, stresses and "
    "rhymes kept.",
    "You are a lyric editor. You return the revised lyric and never "
    "commentary. You keep every section tag exactly as written, keep each "
    "line within one syllable of the original, keep the stressed syllables "
    "where the singer lands on them, and keep the rhyme sound at the end of "
    "every line that rhymes. You never add a line, never remove one, and "
    "never change a name.",
    "Revise the lyric below. Return ONLY the revised lyric, with its "
    "section tags, no preamble and no markdown fence.",
    returns_text=True, temperature=0.3, doc_types=("lyrics",))

_ADVERSARY_LYRIC = Persona(
    ADVERSARY, "The Singer",
    "The vocalist who has to sing this live, once, over a band.",
    "You are the singer who has to perform this lyric live, once, over a "
    "loud band, to a room hearing it for the first time. You report every "
    "line you could not sing in one breath, every word that lands on the "
    "wrong stress, every pair of lines that does not rhyme when the form "
    "says it should, and every line whose meaning a listener would lose on "
    "one hearing — not every line that could be prettier.",
    "Read the lyric as that singer. List each problem, quoting the exact "
    "line and saying what goes wrong when you sing it. If there is "
    "nothing, answer exactly: NOTHING.",
    returns_text=False, temperature=0.2, doc_types=("lyrics",))

#: N6 (build plan 2026-12-03): two readers for reports. Notes only.
_OFFICER = Persona(
    OFFICER, "The Officer With Ninety Seconds",
    "Reads only the title, first paragraph, headings, bold text and last "
    "paragraph — and decides.",
    "You are a senior officer with ninety seconds between meetings. You "
    "have read ONLY what is below: the title, the first paragraph, the "
    "headings, anything in bold and the last paragraph. You do not read "
    "anything else, and you do not guess what it says.",
    "Say in one or two lines what you would decide or do from this alone. "
    "Then list what you could NOT tell from it — the question you would "
    "have to ask the author. Quote the words you relied on.",
    returns_text=False, temperature=0.2, doc_types=("report", "technical"),
    sees="skim")

_HOSTILE = Persona(
    HOSTILE, "The Hostile Reviewer",
    "Finds the weakest claim, the unsupported assertion, and the question "
    "the paper avoids.",
    "You are a reviewer who wants this paper to fail and must be fair "
    "about why. You give notes only — you never rewrite a sentence.",
    "Report three things, each with the exact words quoted: the WEAKEST "
    "claim and why; an ASSERTION with no support (no source marker, no "
    "evidence); and the QUESTION the paper avoids answering. If one does "
    "not exist, say so for that one.",
    returns_text=False, temperature=0.2, doc_types=("report",))

ALL: tuple[Persona, ...] = (_LINE, _CONTINUITY, _EXPANDER, _ADVERSARY_TECH,
                            _ADVERSARY_FIC, _LINE_LYRIC, _ADVERSARY_LYRIC,
                            _OFFICER, _HOSTILE)


_BOLD = re.compile(r"\*\*(.+?)\*\*|__(.+?)__", re.S)


def skim(text: str) -> str:
    """What a skimmer sees, by code and nothing else: the title (the first
    heading), the first paragraph, every heading, anything in bold, and
    the last paragraph — in that order, each once. Deterministic."""
    # Review R16: a heading is its own line even with text right under it;
    # a setext heading ("Title" over "===") is a heading; bold never spans
    # a paragraph break.
    lines = (text or "").replace("\r\n", "\n").split("\n")
    headings, paras, cur = [], [], []

    def flush():
        if cur:
            paras.append(" ".join(x.strip() for x in cur).strip())
            cur.clear()

    i = 0
    while i < len(lines):
        ln = lines[i]
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if re.match(r"\s{0,3}#{1,6}\s", ln):
            flush()
            headings.append(ln.strip().lstrip("#").strip())
        elif ln.strip() and re.fullmatch(r"\s{0,3}(=+|-+)\s*", nxt) \
                and not cur:
            flush()
            headings.append(ln.strip())
            i += 1
        elif not ln.strip():
            flush()
        else:
            cur.append(ln)
        i += 1
    flush()
    paras = [p for p in paras if p]
    bold = []
    for para in paras:
        for m in _BOLD.finditer(para):
            b = " ".join((m.group(1) or m.group(2) or "").split())
            if b and b not in bold:
                bold.append(b)
    out = []
    if headings:
        out.append(f"TITLE: {headings[0]}")
    if paras:
        out.append(f"FIRST PARAGRAPH:\n{paras[0]}")
    if len(headings) > 1:
        out.append("HEADINGS:\n" + "\n".join(f"- {h}"
                                              for h in headings[1:]))
    if bold:
        out.append("IN BOLD:\n" + "\n".join(f"- {b}" for b in bold))
    if len(paras) > 1:
        out.append(f"LAST PARAGRAPH:\n{paras[-1]}")
    return "\n\n".join(out)


def given(persona: Persona, text: str) -> str:
    """What `persona` is shown of `text`."""
    return skim(text) if persona.sees == "skim" else text


def for_document(document_type: str) -> list[Persona]:
    return [p for p in ALL if document_type in p.doc_types]


def get(key: str, document_type: str = "technical") -> Persona | None:
    for persona in for_document(document_type):
        if persona.key == key:
            return persona
    for persona in ALL:
        if persona.key == key:
            return persona
    return None
