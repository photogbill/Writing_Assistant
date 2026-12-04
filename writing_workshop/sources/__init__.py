# SPDX-License-Identifier: Apache-2.0
"""The source ledger (N2, build plan 2026-12-03).

Nothing else in the workshop knows what a source is: the Codex records
what the manuscript SAYS, not what outside evidence SUPPORTS. For a
report that is the whole question, and for a small model it is the
strongest guard against invention — it may state only what this ledger
holds.

A source has an id (S1, S2 …), a title, author, date, a path, the file's
SHA-256, and an optional reliability grade only the author sets. Claims
read from a source are PROPOSALS carrying the exact quote and where it
is; nothing here accepts one. A source whose file changed is marked and
its claims re-checked against the new text; a source whose file is gone
is reported, never silently dropped.

The ledger lives at `<project>/.workshop/sources.json`.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

LEDGER_FILE = "sources.json"
PROPOSED, ACCEPTED, REJECTED, ORPHANED = ("proposed", "accepted",
                                          "rejected", "orphaned")
#: A file state, not a grade.
OK, CHANGED, MISSING = "ok", "changed", "missing"
GRADES = ("", "A", "B", "C", "D", "E", "F")

#: `[S3]`, `[S3 p.12]`, `[S3, p 12]`, `[S3 pp.12-14]`, and (review R1)
#: several sources in one marker: `[S1, S2]`, `[S1; S3 p.4]`.
MARKER = re.compile(
    r"\[(S\d+(?:\s*[,;]\s*S\d+)*)"
    r"(?:[,;\s]+pp?\.?\s*(\d+)(?:\s*[-–]\s*\d+)?)?\]")
_ID = re.compile(r"S(\d+)")
#: Review R4: a full stop after one of these does not end a sentence.
from ..units import ABBREVIATIONS  # noqa: E402
#: What a drafter writes for a fact nobody gave it (N3). A defect.
NEEDS = re.compile(r"\[NEEDS SOURCE:?[^\]]*\]", re.IGNORECASE)

_log = logging.getLogger("writing_workshop.sources")


@dataclass
class SourceClaim:
    id: int
    quote: str
    #: Character offset of the quote in the source's text, and the page
    #: when the reader knows pages ("" otherwise).
    at: int = 0
    page: str = ""
    #: What the claim is about, when arithmetic could read it.
    subject: str = ""
    value: str = ""
    state: str = PROPOSED


@dataclass
class Source:
    id: str
    title: str = ""
    author: str = ""
    date: str = ""
    path: str = ""
    sha256: str = ""
    grade: str = ""
    status: str = OK
    claims: list = field(default_factory=list)

    def accepted(self) -> list:
        return [c for c in self.claims if c.state == ACCEPTED]


def file_hash(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _flat(text: str) -> str:
    text = (text or "").translate(str.maketrans({
        "‘": "'", "’": "'", "“": '"', "”": '"',
        "–": "-", "—": "-", " ": " "}))
    return " ".join(text.split()).lower()


def sentence_spans(text: str) -> list:
    """(start, end) of each sentence. Plain and deterministic.

    Review R4: a full stop after a common abbreviation ("approx.", "Dr.",
    "e.g.") is not an end. Review R5: a source marker straight after the
    full stop ("… 45 Nm. [S1]") belongs to the sentence before it."""
    text = text or ""
    out, start = [], 0
    for m in re.finditer(r"[.!?](?=[\s\"”’')\]]|$)|\n\s*\n", text):
        end = m.end()
        if m.group(0) == ".":
            word = re.search(r"([A-Za-z][A-Za-z.]*)$", text[start:m.start()])
            if word and word.group(1).lower().rstrip(".") in ABBREVIATIONS:
                continue
        tail = re.match(r"[\"”’')\]]*", text[end:])
        end += tail.end() if tail else 0
        mk = MARKER.match(text, end + len(text[end:]) - len(
            text[end:].lstrip(" \t")))
        if mk:
            end = mk.end()
        if end <= start:
            continue
        if text[start:end].strip():
            out.append((start, end))
        start = end
    if text[start:].strip():
        out.append((start, len(text)))
    return out


_sentences = sentence_spans


def read_claims(text: str, start_id: int = 1) -> list:
    """Arithmetic proposals: every sentence stating a quantity, with the
    sentence as its exact quote. Never accepted here."""
    from ..units import quantities
    out, n = [], start_id
    for a, b in _sentences(text):
        sentence = text[a:b]
        lead = len(sentence) - len(sentence.lstrip())
        quote = sentence.strip()
        for q in quantities(quote):
            out.append(SourceClaim(id=n, quote=quote, at=a + lead,
                                   subject=q.key, value=q.text))
            n += 1
    return out


class Ledger:
    """The project's sources. `reader(path) -> str` turns a file into text
    — the host's port, so PDFs and graph entities come from the host."""

    def __init__(self, workshop_dir, reader=None) -> None:
        self.dir = Path(workshop_dir)
        self.path = self.dir / LEDGER_FILE
        self.reader = reader or TextReader()
        self.sources: list = []
        self.problem = ""
        self.load()

    # -- storage ------------------------------------------------------------

    def load(self) -> None:
        self.sources = []
        if not self.path.exists():
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            self._broken(f"{self.path.name} could not be read: {exc}")
            return
        rows = raw.get("sources") if isinstance(raw, dict) else None
        if not isinstance(rows, list):
            # Review R3: reported, not a TypeError.
            self._broken(f"{self.path.name} has no list of sources")
            return
        for row in rows:
            if not isinstance(row, dict) or not row.get("id"):
                _log.info("sources: a malformed source row skipped")
                continue
            raw_claims = row.get("claims") or []
            if not isinstance(raw_claims, list):
                _log.info("sources: %s claims are not a list — skipped",
                          row.get("id"))
                raw_claims = []
            claims = []
            for c in raw_claims:
                if not isinstance(c, dict):
                    continue
                try:
                    claims.append(SourceClaim(
                        id=int(c.get("id", 0)), quote=str(c.get("quote", "")),
                        at=int(c.get("at", 0) or 0),
                        page=str(c.get("page", "") or ""),
                        subject=str(c.get("subject", "") or ""),
                        value=str(c.get("value", "") or ""),
                        state=str(c.get("state", PROPOSED))))
                except (TypeError, ValueError):
                    _log.info("sources: a malformed claim in %s skipped",
                              row.get("id"))
            self.sources.append(Source(
                id=str(row["id"]), title=str(row.get("title", "")),
                author=str(row.get("author", "")),
                date=str(row.get("date", "")), path=str(row.get("path", "")),
                sha256=str(row.get("sha256", "")),
                grade=str(row.get("grade", "") or ""),
                status=str(row.get("status", OK) or OK), claims=claims))

    def _broken(self, why: str) -> None:
        """Review R2: a ledger that could not be read is KEPT — copied
        aside — and this ledger refuses to write, so the next import cannot
        save over the author's sources and reuse S1 for another file."""
        self.problem = (why + " — kept as it is; nothing will be written to "
                        "it until it is fixed by hand")
        try:
            aside = self.path.with_name(self.path.name + ".unreadable")
            if not aside.exists():
                from ..state import write_atomic
                write_atomic(aside, self.path.read_text(encoding="utf-8",
                                                        errors="replace"))
        except OSError:
            _log.warning("sources: could not copy %s aside", self.path,
                         exc_info=True)
        _log.warning("sources: %s", self.problem)

    def save(self) -> None:
        if self.problem:
            raise ValueError(self.problem)
        text = json.dumps({"sources": [asdict(s) for s in self.sources]},
                          ensure_ascii=False, indent=1)
        from ..state import write_atomic
        self.dir.mkdir(parents=True, exist_ok=True)
        write_atomic(self.path, text)

    def rows(self) -> list:
        """The ledger as plain dicts — what a craft check is given."""
        return [asdict(s) for s in self.sources]

    # -- reading ------------------------------------------------------------

    def get(self, sid: str):
        sid = str(sid).upper()
        return next((s for s in self.sources if s.id.upper() == sid), None)

    def next_id(self) -> str:
        nums = [int(s.id[1:]) for s in self.sources
                if s.id[:1].upper() == "S" and s.id[1:].isdigit()]
        return f"S{max(nums, default=0) + 1}"

    def add(self, path, *, title: str = "", author: str = "",
            date: str = "") -> Source:
        """Import a file: hash it, read it, propose its quantity claims."""
        path = Path(path)
        text = self.reader(path)
        src = Source(id=self.next_id(), title=title or path.stem,
                     author=author, date=date, path=str(path),
                     sha256=file_hash(path))
        src.claims = read_claims(text)
        self.sources.append(src)
        self.save()
        _log.info("sources: %s imported from %s — %d claim(s) proposed",
                  src.id, path.name, len(src.claims))
        return src

    def text_of(self, src) -> str:
        return self.reader(Path(src.path))

    def refresh(self) -> list:
        """Re-hash every source. [(Source, status)] for each not OK.

        A missing file is MISSING (kept, reported). A changed file is
        CHANGED, and each claim is re-checked: a quote no longer in the
        new text is ORPHANED; one still there gets its new offset."""
        out = []
        for src in self.sources:
            p = Path(src.path)
            if not p.exists():
                src.status = MISSING
                _log.warning("sources: %s — %s is gone", src.id, src.path)
                out.append((src, MISSING))
                continue
            digest = file_hash(p)
            if digest == src.sha256:
                if src.status == MISSING:
                    src.status = OK
                if src.status != OK:
                    out.append((src, src.status))
                continue
            src.status, src.sha256 = CHANGED, digest
            try:
                text = self.reader(p)
            except Exception:                             # noqa: BLE001
                _log.warning("sources: %s could not be re-read", src.id,
                             exc_info=True)
                out.append((src, CHANGED))
                continue
            flat = _flat(text)
            lost = 0
            for c in src.claims:
                if _flat(c.quote) in flat:
                    i = text.find(c.quote)
                    c.at = i if i >= 0 else c.at
                elif c.state != REJECTED:
                    c.state = ORPHANED
                    lost += 1
            _log.warning("sources: %s changed — %d claim(s) no longer in it",
                         src.id, lost)
            out.append((src, CHANGED))
        self.save()
        return out

    def acknowledge(self, sid: str) -> None:
        """The author has looked at a changed source."""
        src = self.get(sid)
        if src is not None and src.status == CHANGED:
            src.status = OK
            self.save()

    def decide(self, sid: str, claim_id: int, state: str) -> bool:
        """The author's act on one claim. Nothing else calls this."""
        if state not in (ACCEPTED, REJECTED, PROPOSED):
            raise ValueError(state)
        src = self.get(sid)
        claim = next((c for c in (src.claims if src else [])
                      if c.id == int(claim_id)), None)
        if claim is None or claim.state == ORPHANED:
            return False
        claim.state = state
        self.save()
        return True

    def set_grade(self, sid: str, grade: str) -> None:
        grade = (grade or "").strip().upper()
        if grade not in GRADES:
            raise ValueError(grade)
        src = self.get(sid)
        if src is not None:
            src.grade = grade
            self.save()


class TextReader:
    """The default reader: .md, .txt (and anything plain) and .docx."""

    def __call__(self, path) -> str:
        path = Path(path)
        if path.suffix.lower() == ".docx":
            from ..formats import read_docx
            return read_docx(path)
        if path.suffix.lower() in (".md", ".txt", ".markdown", ".text", ""):
            from ..document import decode
            return decode(path.read_bytes())[0]
        raise ValueError(f"no reader for {path.suffix} — the host reads "
                         f"PDFs and graph entities")


# ---------------------------------------------------------------------------
# markers and the reference list
# ---------------------------------------------------------------------------

def markers(text: str) -> list:
    """[(source id, page, start, end)] in order — one row per id, so
    `[S1, S2]` cites both. Ids are normalised: `S01` is `S1`."""
    out = []
    for m in MARKER.finditer(text or ""):
        for n in _ID.findall(m.group(1)):
            out.append((f"S{int(n)}", m.group(2) or "", m.start(), m.end()))
    return out


def references(text: str, rows) -> list:
    """The reference list, by code, in order of first citation.
    `rows` is `Ledger.rows()`. A marker with no source is left out (the
    citations check reports it)."""
    by_id = {str(r.get("id", "")).upper(): r for r in rows or ()}
    seen, out = set(), []
    for sid, _page, _a, _b in markers(text):
        if sid in seen or sid not in by_id:
            continue
        seen.add(sid)
        r = by_id[sid]
        bits = [b for b in (r.get("author"), r.get("title"),
                            r.get("date")) if b]
        out.append(f"[{sid}] " + ". ".join(bits) + ".")
    return out


__all__ = ["Ledger", "Source", "SourceClaim", "TextReader", "markers",
           "references", "read_claims", "MARKER", "NEEDS", "PROPOSED",
           "ACCEPTED", "REJECTED", "ORPHANED", "OK", "CHANGED", "MISSING",
           "GRADES", "file_hash"]
