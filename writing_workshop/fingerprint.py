# SPDX-License-Identifier: Apache-2.0
"""The style fingerprint — the addition worth arguing hardest for.

Every AI writing tool has the same unadmitted defect: **use it long enough
and the prose converges on the model's voice.** Not through any single bad
suggestion — each one looks like an improvement — but cumulatively, because
the model has a house style and every accepted edit moves one sentence
toward it. The author ends up with a manuscript that reads competent and
anonymous and cannot point at where it happened.

This matters MORE for a technical manual than for a novel, not less: an
organisation's documentation has a voice, a register and conventions that
exist for reasons, and a model flattens all three while appearing to help.

The defence is arithmetic. Fit a measurable fingerprint on writing the
author has already done and accepted, score every suggestion against it
BEFORE it is offered, and show the drift in specifics:

    *This rewrite is cleaner. It is also 40% shorter per sentence than
    your baseline, drops two of the three subordinate clauses, and
    replaces one word you use often with one you have never used. Accept
    it as a simplification, not as your voice.*

**The measurement decision that makes this work: metrics are fitted PER
WINDOW, not over the whole document.** A 120,000-word baseline and a
sixty-word suggestion are not comparable quantities — the long text's
averages are far more stable, so a naive z-score calls every suggestion an
outlier. Fitting on windows of a few sentences each gives a spread at the
size a suggestion actually is, and the score means something.

The fingerprint is also the honest answer to *"can it write like me?"*: it
cannot, and it should say so — but it can tell you when it is not.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import statistics as stats

from . import textio as T
from .types import Drift, Fingerprint, Span

#: Sentences per fitting window. Small enough that a suggestion is one
#: window, large enough that a single short sentence does not dominate.
WINDOW_SENTENCES = 6

SUBORDINATORS = {
    "although", "though", "because", "since", "while", "whereas", "unless",
    "until", "when", "whenever", "after", "before", "if", "whether",
    "which", "who", "whom", "whose", "where", "that", "as", "so",
}
ARTICLES = {"a", "an", "the"}

#: Metrics that are COUNTS expressed per 1000 words. On a sixty-word
#: suggestion one semicolon is 16.7 per 1000, so a single occurrence can
#: look like a wild departure from a baseline of zero. Below two
#: occurrences' worth of difference there is no evidence of a voice, only
#: of a coin flip, and the fingerprint says nothing rather than shouting.
COUNT_RATES = {"semicolons", "dashes", "adverbs", "similes"}
NOISE_OCCURRENCES = 2.0
_SIMILE = re.compile(r"\b(?:like a|like an|as if|as though|as \w+ as)\b",
                     re.I)
#: `\w{4,}ly` needed SIX letters, not four: the quantifier runs
#: BEFORE the literal "ly", so "badly", "sadly", "aptly" and
#: "wryly" were never adverbs as far as this package was concerned.
#: Two letters plus "ly" is the rule that was meant.
_LY = re.compile(r"\b[a-z]{2,}ly\b", re.I)
_LY_KEEP = {"only", "early", "family", "reply", "supply", "apply", "likely",
            "lonely", "holy", "ugly", "silly", "daily", "weekly", "monthly",
            "yearly", "friendly", "lovely", "assembly"}
_QUOTED = re.compile(r"[\"“]([^\"“”]{2,600}?)[\"”]", re.S)

#: (key, human label, "higher means…") — the label is what the author
#: reads, so it says what the number MEANS rather than what it is.
METRICS: tuple[tuple[str, str, str, str], ...] = (
    ("sentence_words", "sentence length", "longer", "shorter"),
    ("sentence_spread", "variety in sentence length", "more varied",
     "flatter"),
    ("comma_density", "commas per 100 words", "more punctuated", "plainer"),
    ("semicolons", "semicolons per 1000 words", "more", "fewer"),
    ("dashes", "dashes per 1000 words", "more", "fewer"),
    ("subordination", "subordinate clauses per sentence", "more layered",
     "flatter"),
    ("rarity", "share of uncommon words", "rarer vocabulary",
     "plainer vocabulary"),
    ("ttr", "vocabulary variety", "more varied", "more repetitive"),
    ("adverbs", "-ly adverbs per 1000 words", "more", "fewer"),
    ("article_openings", "sentences opening with a/an/the", "more", "fewer"),
    ("similes", "similes per 1000 words", "more", "fewer"),
    ("dialogue", "share of words in dialogue", "more dialogue",
     "less dialogue"),
)
LABELS = {key: label for key, label, _u, _d in METRICS}


def measure(text: str) -> dict[str, float]:
    """Every metric for one piece of text. Pure arithmetic."""
    spans = T.sentences(text)
    words = T.word_list(text)
    n_words = len(words)
    if not spans or n_words < 5:
        return {}
    lengths = [len(T.word_list(text[s:e])) for s, e in spans]
    lengths = [n for n in lengths if n]
    if not lengths:
        return {}
    lowered = [T.normalise(w).strip("'-") for w in words]
    per_1000 = 1000.0 / n_words

    subordinate = sum(1 for w in lowered if w in SUBORDINATORS)
    opens = 0
    for s, e in spans:
        toks = T.word_list(text[s:e])
        if toks and T.normalise(toks[0]) in ARTICLES:
            opens += 1
    quoted = sum(len(T.word_list(m.group(1))) for m in _QUOTED.finditer(text))

    return {
        "sentence_words": stats.fmean(lengths),
        "sentence_spread": (stats.pstdev(lengths) / stats.fmean(lengths)
                            if len(lengths) > 1 and stats.fmean(lengths)
                            else 0.0),
        "comma_density": 100.0 * text.count(",") / n_words,
        "semicolons": text.count(";") * per_1000,
        "dashes": (text.count("—") + text.count(" - ")
                   + text.count("–")) * per_1000,
        "subordination": subordinate / len(lengths),
        "rarity": sum(1 for w in lowered if not T.is_common(w)) / n_words,
        "ttr": mattr(lowered),
        "adverbs": sum(1 for w in lowered
                       if _LY.fullmatch(w) and w not in _LY_KEEP) * per_1000,
        "article_openings": opens / len(spans),
        "similes": len(_SIMILE.findall(text)) * per_1000,
        "dialogue": quoted / n_words,
        # Carried so `score` can tell a voice from a coin flip. Not
        # metrics: they never appear in METRICS and are never fitted.
        "_words": float(n_words),
        "_sentences": float(len(lengths)),
    }


#: Metrics that describe a DISTRIBUTION over sentences, and so say nothing
#: about a text with too few of them. One sentence has a length spread of
#: exactly 0 — so every one-sentence suggestion used to read as "flatter
#: than you", and scored past the threshold on that alone.
NEEDS_SENTENCES = {"sentence_spread": 3, "article_openings": 3,
                   "subordination": 2}
#: MATTR's window is 50 words; below that it is measuring the text's length.
NEEDS_WORDS = {"ttr": 50}


def mattr(tokens: list[str], window: int = 50) -> float:
    """Moving-average type-token ratio.

    Plain TTR is a length measurement wearing a vocabulary costume — every
    text gets a lower score the longer it is, so a chapter always looks
    "more repetitive" than a paragraph. A fixed window removes the length
    dependence, which is the whole reason a baseline and a suggestion can
    be compared at all.
    """
    if not tokens:
        return 0.0
    if len(tokens) <= window:
        return len(set(tokens)) / len(tokens)
    ratios = []
    for i in range(0, len(tokens) - window + 1, max(1, window // 2)):
        chunk = tokens[i:i + window]
        ratios.append(len(set(chunk)) / len(chunk))
    return stats.fmean(ratios) if ratios else 0.0


def windows(text: str, sentences: int = WINDOW_SENTENCES) -> list[str]:
    """Fitting windows over one text.

    The final short group is dropped -- a two-sentence tail is not a
    sample of anything. But a text SHORTER than one window still yields
    one window rather than none: silently returning an empty fingerprint
    for a short piece meant `score()` returned [], `drift_score()` returned
    0.0, and the panel showed "sounds like you" for a suggestion it had
    never measured. A baseline that is thin says it is thin; one that
    quietly says nothing is the failure mode this whole module exists to
    prevent.
    """
    spans = T.sentences(text)
    if not spans:
        return []
    out = []
    for i in range(0, len(spans), sentences):
        group = spans[i:i + sentences]
        if len(group) < max(2, sentences // 2):
            continue
        out.append(text[group[0][0]:group[-1][1]])
    if not out and len(T.word_list(text)) >= 20:
        out.append(text[spans[0][0]:spans[-1][1]])
    return out


def fit(texts: list[str], *, fitted_on: str = "",
        sentences: int = WINDOW_SENTENCES) -> Fingerprint:
    """Fit on writing the author has already done and ACCEPTED.

    "Accepted" is load-bearing. Fitting on a draft that already contains
    the model's rewrites bakes the drift into the baseline, and the tool
    then reports that everything matches beautifully — the exact failure
    it exists to prevent.
    """
    rows: list[dict[str, float]] = []
    n_words = 0
    n_sent = 0
    for text in texts:
        n_words += len(T.word_list(text))
        n_sent += len(T.sentences(text))
        for window in windows(text, sentences):
            row = measure(window)
            if row:
                rows.append(row)
    fp = Fingerprint(n_words=n_words, n_sentences=n_sent,
                     fitted_on=fitted_on)
    if not rows:
        return fp
    for key, _label, _u, _d in METRICS:
        values = [row[key] for row in rows if key in row]
        if not values:
            continue
        fp.metrics[key] = round(stats.fmean(values), 5)
        fp.spread[key] = round(stats.pstdev(values), 5) if len(values) > 1 \
            else 0.0
    fp.metrics["_windows"] = len(rows)
    return fp


def _clamp(value: float, limit: float) -> float:
    return max(-limit, min(limit, value))


def score(fp: Fingerprint, text: str) -> list[Drift]:
    """How far one piece of text sits from the author's own baseline."""
    row = measure(text)
    if not row or not fp.metrics:
        return []
    out: list[Drift] = []
    for key, label, up, down in METRICS:
        if key not in row or key not in fp.metrics:
            continue
        if row.get("_sentences", 99) < NEEDS_SENTENCES.get(key, 0):
            continue
        if row.get("_words", 999) < NEEDS_WORDS.get(key, 0):
            continue
        base = fp.metrics[key]
        sd = fp.spread.get(key, 0.0)
        value = row[key]
        # TWO WAYS TO GET A MEANINGLESS NUMBER HERE, and both produced one.
        #
        # A baseline with NO spread on a metric cannot say how unusual a
        # value is -- only whether it differs. Reporting a flat +/-3 for
        # any difference at all made a passage score 3.0 against a
        # baseline fitted on ITSELF. So a flat metric is scored on the
        # relative difference and capped at 3: a 10% difference reads as
        # 0.3, a doubling as 3.
        #
        # And a baseline with a NEARLY flat spread is worse than a flat
        # one: dividing by 0.0001 produced z = 55.6, which then swamped
        # the root-mean-square and made every other measure invisible.
        # Anything under 2% of the baseline counts as flat, and every real
        # z is clamped to +/-6 -- past that the number has stopped meaning
        # anything and is only distorting the summary.
        if key in COUNT_RATES:
            words = row.get("_words", 0.0)
            noise = NOISE_OCCURRENCES * 1000.0 / max(words, 1.0)
            if abs(value - base) < noise:
                out.append(Drift(metric=key, label=label,
                                 baseline=round(base, 4),
                                 value=round(value, 4), z=0.0,
                                 direction="within counting noise"))
                continue
        flat = sd <= max(1e-9, abs(base) * 0.02)
        if flat:
            scale = max(abs(base), 1e-6)
            z = _clamp(3.0 * (value - base) / scale, 3.0)
        else:
            z = _clamp((value - base) / sd, 6.0)
        out.append(Drift(metric=key, label=label, baseline=round(base, 4),
                         value=round(value, 4), z=round(z, 2),
                         direction=up if value > base else down))
    out.sort(key=lambda d: -abs(d.z))
    return out


def drift_score(drifts: list[Drift]) -> float:
    """One number to put beside a suggestion. Quiet, per decision 4.

    Root-mean-square of EVERY measured z-score. 0 is "sounds like you";
    above about 1.5 is "this does not".

    IT WAS THE RMS OF ONLY THE NOTABLE ONES until 2026-10-28 — so the
    moment any one of twelve metrics crossed 1.5, the whole score was at
    least 1.5. With a dozen metrics one of them nearly always does by
    chance: fitted on 20,000 words and scored on its OWN windows, two
    thirds of the author's writing read as "not you". A number that calls
    the author's own prose a stranger's teaches them to ignore it. Which
    metrics moved is still said, by `describe`; this is the overall size.
    """
    measured = [d.z for d in drifts]
    if not measured:
        return 0.0
    return round((sum(z * z for z in measured) / len(measured)) ** 0.5, 2)


def describe(fp: Fingerprint, drifts: list[Drift], limit: int = 3) -> str:
    """The sentence the author reads. Specific, or it says nothing."""
    if not drifts:
        return ""
    if not fp.trustworthy:
        head = (f"Baseline fitted on only {fp.n_words:,} words, so treat "
                f"this as indicative: ")
    else:
        head = ""
    notable = [d for d in drifts if d.notable][:limit]
    if not notable:
        return head + "This sits inside your usual range on every measure."
    parts = []
    for drift in notable:
        if drift.baseline:
            pct = abs(drift.value - drift.baseline) / abs(drift.baseline)
            parts.append(f"{pct:.0%} {drift.direction} on "
                         f"{drift.label}")
        else:
            parts.append(f"{drift.direction} on {drift.label}")
    return (head + "Against your own writing this is "
            + ", ".join(parts[:-1])
            + (" and " if len(parts) > 1 else "") + parts[-1]
            + ". Accept it as a change, not as your voice.")


# ---------------------------------------------------------------------------
# fitting from a manuscript, and persistence
# ---------------------------------------------------------------------------


def from_manuscript(doc, *, sections=None, fitted_on: str = "",
                    exclude=None) -> Fingerprint:
    """Fit on the manuscript, optionally MINUS what The Room contributed.

    `exclude` takes the spans from `influence.Influences.spans_in(doc)`.
    Passing them is what makes this module's central claim true rather
    than aspirational: a baseline fitted on a draft that already contains
    the model's rewrites reports that everything matches beautifully,
    which is the precise failure the fingerprint exists to prevent, and
    it gets quietly worse the more the author uses The Room.
    """
    from .influence import blank
    spans = list(exclude or [])
    texts = []
    for sec in (sections if sections is not None else doc.sections):
        body = doc.prose(sec)
        if spans:
            body = blank(body, [
                Span(sec.path, s.start - sec.body.start,
                     s.end - sec.body.start)
                for s in spans if s.path == sec.path], sec.path)
        body = body.strip()
        if body:
            texts.append(body)
    note = fitted_on or f"{len(texts)} sections"
    if spans:
        note += f", {len(spans)} accepted passages excluded"
    # FS9: calibrated against its own windows, so a short passage is
    # ranked against short passages of the author's, not a fixed number.
    return calibrate(fit(texts, fitted_on=note), texts)


def by_group(doc, assign, *, sections=None) -> dict[str, Fingerprint]:
    """One baseline per group, where `assign(section) -> str` names it.

    ONE baseline per project is a simplification the code never admitted
    to. A manual's procedures and its explanatory prose have legitimately
    different shapes — short imperative steps against long subordinate
    sentences — so a single fingerprint splits the difference and reports
    both halves as drifting from a mean neither of them is. The same is
    true of two characters' dialogue.

    `assign` returning "" drops the section, which is how a caller says
    "not this one" without filtering the list first.
    """
    buckets: dict[str, list[str]] = {}
    for sec in (sections if sections is not None else doc.sections):
        name = assign(sec)
        if not name:
            continue
        body = doc.prose(sec).strip()
        if body:
            buckets.setdefault(name, []).append(body)
    return {name: fit(texts, fitted_on=f"{name}: {len(texts)} sections")
            for name, texts in buckets.items()}


def by_speaker(doc, cast: list[str] | None = None,
               minimum_words: int = 200) -> dict[str, Fingerprint]:
    """A baseline per speaking character, from their dialogue alone.

    The measurement that answers "does everybody in this book sound the
    same" — which is the commonest note a first novel gets and the one no
    metric in this package could previously produce. Characters under
    `minimum_words` are left out rather than fitted on nothing; a thin
    baseline that says it is thin is fine, one built from four lines is
    not.
    """
    from . import cast as _cast
    from . import readaloud
    who = list(cast or []) or _cast.detect(doc)
    lines: dict[str, list[str]] = {}
    for sec in doc.sections:
        for line in readaloud.passages(doc, sec, cast=who):
            if line.speaker:
                # THE DIALOGUE, not the passage around it. A passage is up
                # to 900 characters of narration with one line of speech in
                # it, and fitting on that measured the narrator's voice
                # under every character's name — so everybody "sounded the
                # same" because they were all the narrator.
                said = [m.group(1) for m in
                        readaloud._QUOTED.finditer(line.text)]
                if said:
                    lines.setdefault(line.speaker, []).extend(said)
    out = {}
    for name, said in lines.items():
        text = " ".join(said)
        if len(text.split()) < minimum_words:
            continue
        out[name] = fit([text], fitted_on=f"{name}: {len(said)} lines")
    return out


def speaker_report(doc, cast: list[str] | None = None,
                   minimum_words: int = 200) -> dict:
    """"Does everybody in this book sound the same?" — answered.

    Each speaker's dialogue is scored against every OTHER speaker's
    fingerprint. A character whose lines sit close to someone else's
    baseline is one a reader cannot tell apart by voice alone. Returns
    {speakers: [{name, words, nearest, distance}], alike: [(a, b,
    distance)], thin: [names left out], verdict}.

    `distance` is the same RMS drift the Room shows: under ~1.0 two voices
    are statistically indistinguishable on these measures; over ~2.0 they
    are clearly different. It measures rhythm and diction, not content —
    two characters who say different things in the same shape score close.
    """
    from . import cast as _cast
    from . import readaloud
    who = list(cast or []) or _cast.detect(doc)
    prints = by_speaker(doc, who, minimum_words=minimum_words)
    said: dict[str, list[str]] = {}
    for sec in doc.sections:
        for line in readaloud.passages(doc, sec, cast=who):
            if line.speaker in prints:
                said.setdefault(line.speaker, []).extend(
                    m.group(1) for m in readaloud._QUOTED.finditer(line.text))
    rows, alike = [], []
    for name, fp in prints.items():
        text = " ".join(said.get(name, []))
        best, best_d = "", None
        for other, ofp in prints.items():
            if other == name:
                continue
            d = drift_score(score(ofp, text))
            if best_d is None or d < best_d:
                best, best_d = other, d
        # None, not 0.0, when there is nobody to compare with: a host
        # showed the lone speaker as "nearest voice at 0.0" — an alarm.
        rows.append({"name": name, "words": fp.n_words, "nearest": best,
                     "distance": best_d})
        if best_d is not None and best_d < 1.0:
            pair = tuple(sorted((name, best)))
            if pair not in [(a, b) for a, b, _d in alike]:
                alike.append((pair[0], pair[1], best_d))
    spoken = {n for n in who if n in said or n in prints}
    thin = sorted(n for n in spoken if n not in prints)
    if len(prints) < 2:
        verdict = ("Fewer than two characters have enough dialogue "
                   f"({minimum_words}+ words) to compare.")
    elif alike:
        verdict = "These sound alike: " + "; ".join(
            f"{a} and {b} ({d:.1f})" for a, b, d in alike)
    else:
        verdict = (f"{len(prints)} speaking voices, and each is "
                   f"distinguishable from the nearest other one.")
    return {"speakers": sorted(rows, key=lambda r: (r["distance"] is None,
                                                    r["distance"] or 0.0)),
            "alike": alike, "thin": thin, "verdict": verdict}


def save(fp: Fingerprint, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "metrics": fp.metrics, "spread": fp.spread, "n_words": fp.n_words,
        "n_sentences": fp.n_sentences, "fitted_on": fp.fitted_on,
        "version": fp.version, "calibration": fp.calibration}, indent=2),
        encoding="utf-8")
    return path


def load(path: str | Path) -> Fingerprint | None:
    path = Path(path)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, OSError):
        return None
    return Fingerprint(metrics=data.get("metrics") or {},
                       spread=data.get("spread") or {},
                       n_words=int(data.get("n_words") or 0),
                       n_sentences=int(data.get("n_sentences") or 0),
                       fitted_on=data.get("fitted_on", ""),
                       version=int(data.get("version") or 1),
                       calibration={str(k): sorted(float(x) for x in v)
                                    for k, v in (data.get("calibration")
                                                 or {}).items()
                                    if isinstance(v, list)})



# ---------------------------------------------------------------------------
# FS9 (build plan 2026-12-03): a calibrated drift number
# ---------------------------------------------------------------------------
#
# `drift_score` is a root-mean-square of z-scores, and its meaning depends on
# the length of what is scored: a three-sentence passage of the author's own
# prose routinely scores higher than a twenty-sentence one, because short
# samples are noisy. A fixed threshold ("above 1.5 is not you") is therefore
# wrong in exactly the place it is most used — short candidates. So the
# baseline is scored against ITSELF, in windows of several lengths, and a
# passage is reported as a PERCENTILE among the author's own windows of the
# nearest length: 50 is typical of the author, 95 is unlike nineteen in
# twenty of their own passages.

CALIBRATION_SIZES = (2, 3, 4, 6, 10, 16)


def calibrate(fp: Fingerprint, texts: list[str],
              sizes=CALIBRATION_SIZES) -> Fingerprint:
    """Fill `fp.calibration` from the texts it was fitted on. Sizes with
    fewer than 10 windows are left out (too few to rank against)."""
    table: dict = {}
    for size in sizes:
        scores = []
        for text in texts:
            for window in windows(text, size):
                scores.append(drift_score(score(fp, window)))
        if len(scores) >= 10:
            table[str(size)] = sorted(scores)
    fp.calibration = table
    return fp


def percentile(fp: Fingerprint, text: str) -> float | None:
    """Where `text`'s drift sits among the baseline's own windows of the
    nearest length, 0–100. None when the fingerprint has no calibration —
    the caller says so rather than inventing a number."""
    if not fp.calibration:
        return None
    n = max(1, len(T.sentences(text)))
    sizes = sorted(int(k) for k in fp.calibration)
    size = min(sizes, key=lambda s: (abs(s - n), s))
    table = fp.calibration[str(size)]
    drifts = score(fp, text)
    if not drifts:
        # Review 2026-12-04 (R2): too short to measure is not "very like
        # the author" — it is unmeasured, and says so.
        return None
    value = drift_score(drifts)
    below = sum(1 for x in table if x <= value)
    return round(100.0 * below / len(table), 1)
