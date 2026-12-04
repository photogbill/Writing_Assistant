# SPDX-License-Identifier: Apache-2.0
"""Source checks for reports (N2, build plan 2026-12-03). All arithmetic.

The ledger reaches a check through `ctx.options["sources"]` — the rows of
`sources.Ledger.rows()` the host passes in. With no ledger the checks say
so (a NOTE) rather than reporting every sentence of the book.

* `citations`   — a marker pointing at no source: defect; a
  `[NEEDS SOURCE: …]` gap: defect; a source never cited: note.
* `unsupported` — a sentence stating a number, a date or a named actor
  with no marker in it or its paragraph: warning.
* `quote_drift` — a cited number that differs from the cited source's own
  for the same quantity (through `units`): defect.
"""

from __future__ import annotations

import re

from . import check
from ..sources import MARKER, NEEDS, markers, sentence_spans
from ..types import DEFECT, NOTE, WARN, CraftReport, Finding

REPORT = "report"

_MONTHS = ("January|February|March|April|May|June|July|August|September|"
           "October|November|December")
#: Review R6: a month counts only next to a day or a year, and capitalised
#: — "we may proceed" and "march on" are not dates.
_DATE = re.compile(rf"\b\d{{1,2}}\s+(?:{_MONTHS})\b|\b(?:{_MONTHS})\s+\d"
                   rf"|\b(?:1[6-9]|20)\d\d\b|\b\d{{1,2}}/\d{{1,2}}/"
                   rf"\d{{2,4}}\b")
_NUMBER = re.compile(r"\d")
#: A capitalised word that is not the first word of its sentence: the
#: plainest arithmetic for "a named actor". Pronoun I, and words that are
#: capitalised for grammar rather than naming, are left out.
#: Review R7: nor is the first word inside a quotation or a bracket.
_NAMED = re.compile(r"(?<![.!?:]\s)(?<![\"“‘'(\[])(?<!^)\b[A-Z][a-z]+"
                    r"(?:\s+[A-Z][a-z]+)*")
_NOT_NAMES = {"I", "I'm", "I've", "Mr", "Mrs", "Ms", "Dr"}


def _rows(ctx):
    rows = ctx.options.get("sources")
    return rows if isinstance(rows, list) else None


def _no_ledger(rep: CraftReport, name: str) -> CraftReport:
    rep.findings.append(Finding(
        name, NOTE, "No source ledger",
        "This project has no sources yet, so nothing can be checked "
        "against one. Import sources on the Sources tab."))
    return rep


def _sentences(text: str):
    return sentence_spans(text)


def _names_in(text: str) -> list:
    """Named actors: capitalised words that do not start a sentence."""
    out = []
    for a, b in sentence_spans(text):
        s = MARKER.sub("", text[a:b]).strip()
        out += [n for n in _NAMED.findall(" " + s[1:])
                if n not in _NOT_NAMES]
    return out


def _digits(text: str) -> set:
    """Numbers as written, with thousands separators taken out (R8)."""
    return {n.replace(",", "") for n in
            re.findall(r"\d+(?:[.,]\d+)*", MARKER.sub("", text))}


@check("citations", "Citations point at real sources", REPORT,
       languages=("*",))
def citations(ctx) -> CraftReport:
    rep = CraftReport()
    rows = _rows(ctx)
    if rows is None:
        return _no_ledger(rep, "citations")
    known = {str(r.get("id", "")).upper() for r in rows}
    cited = set()
    for para in ctx.doc.paragraphs():
        for sid, page, a, b in markers(para.text):
            cited.add(sid)
            if sid not in known:
                rep.findings.append(Finding(
                    "citations", DEFECT, f"[{sid}] points at no source",
                    f"The marker “{para.text[a:b]}” names a source the "
                    f"ledger does not hold.", section_id=para.section_id,
                    span=para.span, evidence=[para.text[:200]],
                    data={"source": sid}))
        for m in NEEDS.finditer(para.text):
            rep.findings.append(Finding(
                "citations", DEFECT, "A fact still needs a source",
                f"“{m.group(0)}” — the drafter needed a fact nobody gave "
                f"it. Supply the source or cut the sentence.",
                section_id=para.section_id, span=para.span,
                evidence=[para.text[:200]]))
    for r in rows:
        sid = str(r.get("id", "")).upper()
        if sid and sid not in cited:
            rep.findings.append(Finding(
                "citations", NOTE, f"{sid} is never cited",
                f"“{r.get('title') or sid}” is in the ledger and no marker "
                f"points at it.", data={"source": sid}))
    rep.metrics["citations"] = len(cited)
    return rep


@check("unsupported", "Factual sentences with no source", REPORT)
def unsupported(ctx) -> CraftReport:
    rep = CraftReport()
    if _rows(ctx) is None:
        return _no_ledger(rep, "unsupported")
    cast = {c.lower() for c in ctx.cast}
    for para in ctx.doc.paragraphs():
        if MARKER.search(para.text) or NEEDS.search(para.text):
            continue                  # the paragraph carries its support
        for a, b in _sentences(para.text):
            s = para.text[a:b].strip()
            body = MARKER.sub("", s)
            why = ""
            if _DATE.search(body):
                why = "a date"
            elif _NUMBER.search(body):
                why = "a number"
            else:
                names = [n for n in _NAMED.findall(" " + body[1:])
                         if n not in _NOT_NAMES]
                if names or any(c and c in body.lower() for c in cast):
                    why = "a named actor"
            if why:
                rep.findings.append(Finding(
                    "unsupported", WARN, f"States {why} with no source",
                    "Neither this sentence nor its paragraph carries a "
                    "source marker.", section_id=para.section_id,
                    span=para.span, evidence=[s[:200]],
                    data={"kind": why}))
    return rep


@check("quote_drift", "Cited numbers that differ from the source", REPORT)
def quote_drift(ctx) -> CraftReport:
    from ..units import conflict, quantities
    rep = CraftReport()
    rows = _rows(ctx)
    if rows is None:
        return _no_ledger(rep, "quote_drift")
    own = {}
    for r in rows:
        sid = str(r.get("id", "")).upper()
        for c in r.get("claims") or []:
            if not isinstance(c, dict) or c.get("state") in ("rejected",
                                                             "orphaned"):
                continue
            for q in quantities(str(c.get("quote", ""))):
                own.setdefault((sid, q.key), []).append((q, c))
    for para in ctx.doc.paragraphs():
        for a, b in _sentences(para.text):
            s = para.text[a:b]
            sids = {sid for sid, *_ in markers(s)}
            if not sids:
                continue
            for q in quantities(MARKER.sub("", s)):
                for sid in sids:
                    theirs = own.get((sid, q.key), [])
                    if not theirs or not any(
                            conflict(q.number, q.unit, t.number, t.unit)
                            for t, _c in theirs):
                        continue
                    if any(not conflict(q.number, q.unit, t.number, t.unit)
                           for t, _c in theirs):
                        continue      # the source states this value too
                    t, c = theirs[0]
                    rep.findings.append(Finding(
                        "quote_drift", DEFECT,
                        f"{q.text} differs from {sid}",
                        f"The text says {q.text}; {sid} says {t.text} for "
                        f"the same {q.quantity}.",
                        section_id=para.section_id, span=para.span,
                        evidence=[s.strip()[:200], str(c.get("quote"))[:200]],
                        data={"source": sid}))
    return rep


_SUMMARY = re.compile(r"\b(summary|bottom line|bluf|abstract|key "
                      r"findings|overview)\b", re.IGNORECASE)


@check("summary_agrees", "The summary agrees with the body", REPORT)
def summary_agrees(ctx) -> CraftReport:
    """Every number and named actor in the summary appears in the body,
    with the same value. Arithmetic through `units`."""
    from ..units import conflict, quantities
    rep = CraftReport()
    secs = [s for s in ctx.doc.sections if _SUMMARY.search(s.title or "")]
    if not secs:
        rep.findings.append(Finding(
            "summary_agrees", NOTE, "No summary section",
            "No heading names a summary (summary, bottom line, BLUF, "
            "abstract, key findings, overview), so nothing was compared."))
        return rep
    summary = secs[0]
    inside = {s.id for s in ctx.doc.subtree(summary)}
    s_text = "\n\n".join(p.text for p in ctx.doc.paragraphs()
                         if p.section_id in inside)
    b_text = "\n\n".join(p.text for p in ctx.doc.paragraphs()
                         if p.section_id not in inside)
    body_q = quantities(MARKER.sub("", b_text))
    for q in quantities(MARKER.sub("", s_text)):
        same = [b for b in body_q if b.key == q.key]
        if not same:
            rep.findings.append(Finding(
                "summary_agrees", WARN, f"{q.text} is only in the summary",
                f"The summary states {q.text}; the body never states the "
                f"same {q.quantity}.", section_id=summary.id,
                evidence=[q.text]))
        elif all(conflict(q.number, q.unit, b.number, b.unit) for b in same):
            rep.findings.append(Finding(
                "summary_agrees", DEFECT, f"{q.text} differs from the body",
                f"The summary states {q.text}; the body states "
                f"{same[0].text}.", section_id=summary.id,
                evidence=[q.text, same[0].text]))
    # Numbers `quantities` could not attach to a quantity ("we recommend
    # 40 Nm for the nuts"): the number itself must be somewhere in the body.
    read = {q.number.replace(",", "")
            for q in quantities(MARKER.sub("", s_text))}
    body_numbers = _digits(b_text)
    for num in sorted(_digits(s_text)):
        if num in read or num in body_numbers:
            continue
        rep.findings.append(Finding(
            "summary_agrees", WARN, f"{num} is only in the summary",
            f"The summary states {num}; the body never does.",
            section_id=summary.id, evidence=[num]))
    low_body = b_text.lower()
    for name in sorted(set(_names_in(s_text))):
        if name in _NOT_NAMES or len(name) < 3:
            continue
        if not re.search(rf"(?<!\w){re.escape(name.lower())}(?!\w)",
                         low_body):
            rep.findings.append(Finding(
                "summary_agrees", WARN, f"“{name}” is only in the summary",
                "A named actor the summary mentions and the body never "
                "does.", section_id=summary.id, evidence=[name]))
    return rep


_ANSWER = re.compile(
    r"\b(recommend\w*|should|must|propose\w*|conclude\w*|conclusion|"
    r"found|finding\w*|decision|decide\w*|request\w*|approve\w*|the answer|"
    r"in short|bottom line)\b", re.IGNORECASE)


@check("answer_first", "The answer comes first", REPORT)
def answer_first(ctx) -> CraftReport:
    """The first section states a recommendation or finding within its
    first N words (`answer_words`, default 60)."""
    rep = CraftReport()
    n = int(ctx.opt("answer_words", 60))
    paras = ctx.doc.paragraphs()
    if not paras:
        return rep
    first = paras[0].section_id
    words = " ".join(p.text for p in paras
                     if p.section_id == first).split()[:n]
    head = " ".join(words)
    rep.metrics["answer_words"] = n
    if not _ANSWER.search(head):
        sec = ctx.doc.section(first)
        rep.findings.append(Finding(
            "answer_first", WARN, "No answer in the opening",
            f"The first {n} words of "
            f"{ctx.doc.label(sec) if sec else 'the first section'} state no "
            f"recommendation, finding or decision. A reader with ninety "
            f"seconds stops here.", section_id=first,
            evidence=[head[:200]], data={"words": n}))
    return rep
