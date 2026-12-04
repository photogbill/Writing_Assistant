# Writing Workshop — build plan, 2026-12-03

> Bill asked: *"look at the writing assistant comprehensively and identify
> ways in which we can improve it… perhaps some additional tabs for report
> writing… What would you do to make yourself write better if you were a
> small model?"* Then, after the first answer: fiction stays his creative
> writing tool; non-fiction is an ADDITIONAL side; add a chapter interview
> in two stages, uncapped, tailored to the author style selected (blends
> included), with a "Just write it" button; and *"a build plan for every
> single idea."*
>
> **This file is that plan. No code was changed.** Each item has an ID so a
> later build can mark it ✅ in place, the way the 2026-09-05 and 2026-10-28
> reviews were.
>
> **What was read to write it.** The engine README, the 2026-10-28 review,
> `doctypes.py`, `room/`, `context/__init__.py`, the craft registry; on the
> ATK side `drafting.py` (brief, rules, prompts, Autopilot), the design
> notes of `continuation.py`, the voice card and blend code in
> `authors.py`, `writing_host.py`, `structured.py`'s entry points, and the
> page list in `writing_panel.py`. NOT read line by line: `storyline.py`,
> most of `writing_panel.py`, the Codex internals, the tests. A builder
> must read the module an item touches before starting it; where this plan
> names a function it was seen, and where it says "check" it was not.

> **BUILD, 2026-12-03 (same evening).** Bill: *"Go ahead and build it if
> you can."* Built: **the chapter interview, F-I**, except FI-9. Everything
> else in this plan is NOT built. Each item below carries a ✅ or ◐ line
> saying what was done. **Nothing was committed.** No engine change, so
> the engine stays 1.4.0; every change is on the ATK side.
>
> The interview was built before Phase 0 because nothing in it depends on
> Phase 0, and it is the part that was asked for by name.
>
> Files: new `atk/core/interview.py`, `tests/test_interview.py` (64
> tests), `tests/test_interview_page.py` (19, offscreen Qt against a real
> project on disk). Changed: `atk/core/storyline.py` (`Chapter.card`),
> `drafting.py` (the card in the brief, the scene prompt, `check_draft`,
> `RunOptions.without_card`, the run), `continuation.py` (the last
> stretch's destination), `writing.py` (`PAGE_LABELS`),
> `writing_routes.py` (the "interview" stage), `ui/writing_panel.py`
> (`InterviewPage`; the Draft page's "Interview first…" button and the
> whole-book card choice), and two existing tests that named nine tabs.
>
> Tests, run in a Linux VM on Bill's machine with PySide6 offscreen: the
> 83 new ones pass, and so do the existing writing suites that were run —
> `test_drafting`, `test_storyline`, `test_drafting_review_fixes`,
> `test_writing_workshop`, `test_writing_pages_build`, `test_draft_guard`,
> `test_writing_continuity`, `test_writing_features`,
> `test_writing_safety`, `test_structured_calls`, `test_continuation`,
> `test_author_styles`. **Not run on Windows, and stage two has not been
> run against a real model** — only against a stub that returns JSON.
>
> Found while building, and fixed before it shipped:
> * "What is Mara hiding…?" and the same question about Tom shared enough
>   words to be dropped as a repeat. Two questions whose names or numbers
>   differ are now never the same question.
> * The last stretch of a scene is never shown its `leaves_at`, so handing
>   it the author's "ends on" that way did nothing. `unit_prompt` now takes
>   the chapter's ending as its own argument.
> * "Add my facts to the Codex" compared facts by object identity, so a
>   disagreement with canon was reported as "already there".

> **BUILD, run 3 (2026-12-04, 00:25 → evening; finished).** Bill: *"Can you
> finish building the rest?"* Every item's own line says what was built
> and which tests pin it. In BUILD ORDER:
>
> * **F-I's open items** — FI-9 several voices with weights (Mix…),
>   dictation on the Interview tab, FI-7 keep / supersede / deliberate, the
>   FI-8 per-chapter tilt. ✅
> * **Phase 2** — FC1 chapter records, FS5 fix loop, FC7 canon gate, FC9
>   "Questions for you", FC4 cards and anchors, FC10 locked canon sources.
>   ✅
> * **Phase 3** — FS9 drift line, FS3 slim brief, FS8 first line, FS7
>   model tics, FS6 best of three, FS4 exemplars. ✅
> * **Phase 4** — FC3 who knows what, FC5 story clock, FC6 promises
>   ledger, FC8 canon lawyer. ✅
> * **Phase 5** — N2 Sources ✅, N3 Report ◐ (**PDF export not built**;
>   the section form is the Report tab's own four fields rather than the
>   F-I interview engine, and its repair loop is fidelity-graded rather
>   than FS5's), N6 two Room readers ✅, N4 Derive ✅. N1 is finished
>   (✅): "Open in Report" exists now.
> * **Phase 6** — N5 Overview ✅ (a tile opens its page, not the exact
>   finding; only the Craft tab's findings take the origin colours), H2
>   round-trip and fuzz tests ✅.
>
> New tabs, in order after Versions: **Sources, Report, Derive, Overview**
> (appended, so every existing tab keeps its place).
>
> **Engine 1.4.0 → 1.5.0** at FC4; everything since went under the same
> version (`version.py` lists it). ATK's `MIN_ENGINE` is 1.5.0. *If ATK on
> Windows loads the engine from an installed copy rather than this folder,
> it will refuse it until that copy is updated.*
>
> **Reviews.** Five independent reviewers in this run (F-I + Phase 2: 7
> defects; Phase 3: 10; Phase 4: 10; Phase 5: 16 — plus Phase 0's 6 + 2 in
> run 2). Every defect was reproduced by the reviewer, fixed, and pinned
> by a test that fails against the code as first built — see the "Review
> of run 3" blocks below. **Phase 6 (N5, H2) was not independently
> reviewed.** H2's fuzz found one behaviour and it was kept as designed:
> a whitespace-only change between two unchanged sentences is not a diff
> hunk (documented and pinned).
>
> **Tests, last full pass (2026-12-04, evening), Linux VM, CPython 3.11,
> PySide6 offscreen:** engine **430 OK**; ATK writing suites **809
> unittest OK (1 skipped: llama-cpp-python not installed)** plus the
> 5-test pytest draft guard, `test_storyline` (82) and
> `test_writing_continuity`. `atk.core.fidelity` is shared with other
> tabs, so its other users' suites were re-run too: all pass except one
> test that needs `pypdf`, which is not installed in the VM (unrelated).
> One plan-file accident in this run: a status command was given the plan
> itself as its text and duplicated the whole plan under FC6; it was
> detected at the next edit and the original was reconstructed exactly
> (checked by size and content) before anything else was written.
>
> **NOT run:** anything on Windows or in ATK's own environment
> (`envs\atk_core`); anything against a real model — **every model call in
> every test is a stub**, so none of the prompts in this plan has been
> seen by a real model; ATK's whole suite (only the writing suites and the
> fidelity users). Nothing committed or pushed.

> **BUILD, run 2 (2026-12-03 night → 12-04).** Asked to work the whole plan
> unattended. **Built:** Phase 0 except two parts — FS2 ✅, FS1 ✅, FC2 ✅,
> FC4 alias half (◐, as Phase 0 asks; cards/anchors are Phase 2), N1 ◐ (no
> "Open in Report" button until the Report tab exists), H1 ◐ (README count
> fixed; `untrack_generated.bat` left for Bill). From F-I's open items:
> the card list in the whole-book confirmation (FI-10 now ✅).
> **NOT built, in order, for the next session:** FI-9; dictation on the
> Interview tab; the keep / supersede / deliberate choice (FI-7);
> `voice_lead` as a per-chapter tilt for `drafting_voice` (FI-8); then
> Phases 2–6 exactly as BUILD ORDER lists them. The run stopped there to
> keep enough room to finish cleanly, not because anything was blocked.
> **No engine change was needed**, so the engine stays **1.4.0** and ATK's
> required version did not move. **Nothing was committed or pushed.**
>
> Files. New: `atk/core/reporting.py`; tests `test_writing_samplers.py`
> (12), `test_fs1_rules.py` (12), `test_fc2_timeline.py` (12),
> `test_fc4_aliases.py` (9), `test_reporting_guard.py` (6),
> `test_fi10_card_plan.py` (5). Changed: `writing_routes.py`,
> `structured.py`, `drafting.py`, `claims.py`, `storyline.py`,
> `continuation.py`, `interview.py`, `ui/writing_panel.py`,
> `ui/writing_tools.py`, `tests/test_drafting.py` (one test reworded, with
> a comment), and in the engine folder only `README.md` (test count) and
> this plan.
>
> Tests, Linux VM, CPython 3.11.18, PySide6 6.12.1 offscreen: the 14
> writing suites **550 → 550 pass (1 skip, llama-cpp-python)**, plus the
> 56 new tests = **605 pass, 1 skip** before the review, **618 / 1 skip**
> after it (see below); engine **368 OK** (unchanged). Every
> new test that pins new behaviour was run against the pre-change code
> and failed there, except FS2's (no copy of the old files was kept —
> stated in its line).
>
> **NOT run:** anything on Windows (`envs\atk_core` cannot be started from
> the session's Linux shell — see BASELINE below); anything against a real
> model (the sampler values were checked arriving at a stub engine, not
> their effect on prose); ATK's whole test suite (not asked for).
>
> **Phase 0 review (2026-12-04).** An independent reviewer that did not
> write the code reproduced six defects and two minor ones. All are fixed;
> each has a test in `tests/test_phase0_review_fixes.py` (12 tests; 11 fail
> against the code as first built, the 12th is a positive control).
>
> * **R1** Continuity → "States by chapter" dropped superseded claims —
>   which are exactly the earlier values. Now kept, marked "(earlier)",
>   latest marked "← now".
> * **R2** The same view sorted by position inside a file, so chapters
>   mixed. Now chapter number (from `source_ref`), then file, then position.
> * **R3** Aliases in `WorkshopState.cast()` made the engine's name-drift
>   check warn about a declared alias ("Katherine" / "Kate"). The engine
>   cast is main names only again; aliases still reach the brief, the carry
>   and `check_draft`.
> * **R4** Aliases went through `mentions` (first/last word, "the"
>   dropped), so "the old man" matched any "man" and "the smith" matched
>   "Agnes Smith". Aliases now match as whole phrases
>   (`drafting.alias_named`), in `check_draft` and the carry.
> * **R5** The new FS1 checks fired on sound prose: cast and place names
>   counted as key words, and a negated near-resolution counted. Names are
>   now removed, both bars are 80%, and a negated paragraph is not a
>   resolution.
> * **R6** `TRAIT_WORDS` matched substrings ("son" in "imprisoned",
>   "age" in "engaged", "scar" in "scared"), so a freed prisoner was a
>   contradiction. Now whole words, plurals allowed.
> * Minor: top_k typed as "40.0" vanished on save (now kept); the "draft"
>   default temperature 0.85 overrode jobs that deliberately pass less (a
>   rewrite at 0.6). Defaults no longer carry a temperature.
>
> Tests after the fixes: **618 pass, 1 skip** (the 550 existing + 68 new),
> engine 368 OK.
>
> **Review of run 3 — F-I leftovers and Phase 2 (2026-12-04).** A second
> independent reviewer reproduced seven defects; all are fixed, each with a
> test (`tests/test_phase2_review_fixes.py`, 8 — 6 fail against the code
> as first built, 2 are controls; engine `tests/test_cards_review.py`, 3 —
> 2 fail, 1 control).
>
> * **R1 (high)** A "contradicts canon" fix could never land: the fix
>   loop's fidelity check reverted any fix that changed a number, date or
>   name, which is exactly what such a fix must do. `fixloop.EXEMPT` now
>   lets a fix change the value the finding names as wrong; any other loss
>   still reverts it.
> * **R2** A fix that brought in one of two missing people was reported as
>   "fixed". It is now "partly fixed" (the better draft is kept).
> * **R3** The canon gate re-sent every fixable finding the first loop had
>   already given up on (each attempt also costing a harvest). It now sends
>   back only canon findings (`fixloop.run(only=)`).
> * **R4** `Ledger.probe` missed two values for one new key in the same
>   chapter, which `Ledger.add` then recorded. It checks a batch against
>   itself now, with the same state rules.
> * **R5** "Questions for you" could answer over locked canon-source canon
>   (or any accepted claim), and an answer equal to the draft's guess left
>   the invented proposal open beside a duplicate. `invented.settle` now
>   refuses a locked or differing accepted value (and says where to change
>   it), and accepts the proposal itself when the value is the same.
> * **R6** The engine's `cards.kind_of` matched substrings ("originally"
>   as "ally", "midwife's" as "wife", "statement" as a state). Whole words
>   now; "where", "state" and "status" dropped from the state list.
> * **R7** `cards.relocate` orphaned a claim quoted with straight quotes
>   against a curly-quoted manuscript. Typography is folded on both sides,
>   one character for one, so positions stay true.
>
> **Review of run 3 — Phase 3 (2026-12-04).** A third independent reviewer
> reproduced ten defects; all are fixed, each with a test
> (`tests/test_phase3_review_fixes.py`, 6 — all fail against the code as
> first built; engine `tests/test_phase3_review_engine.py`, 6).
>
> * **R1** Best of three, scene by scene, judged every scene against the
>   CHAPTER's target and scored an unmeasurable stub as distance 0, so "Mara
>   and Tom waited." beat a 500-word scene. Scenes are judged against their
>   own target; an unmeasured distance ranks worst (and is logged); a
>   candidate under 40% of its target ranks below any full-length one.
> * **R2** A passage too short to measure was reported as "less like you
>   than 0%". `percentile` returns None there.
> * **R3** The slim brief kept "WHAT THIS RUN HAS ALREADY ESTABLISHED"
>   whole (the prefix "WHAT THIS " matched it). The chapter heading is now
>   exact and generated facts are filtered to the scene's cast.
> * **R4** That filter matched names inside words ("Tom" in "tomorrow")
>   and against the whole line. Whole names, against the fact's subject.
> * **R5** A first stretch that came back empty left every later stretch
>   with only the slim brief and no opening. Keyed to "nothing written yet"
>   now, not "stretch 1".
> * **R6** An "OPEN:" own line went into the brief with its prefix and was
>   then reported missing (and the fix loop asked for it, prefix and all).
>   The marker is stripped everywhere (`interview.own_text`).
> * **R7** `begin_with` doubled the opening on curly-vs-straight
>   apostrophes or a run-on sentence, ate a word after a paragraph break,
>   and dropped the break. Typography and case folded, run-ons trimmed,
>   the break kept.
> * **R8** The slop ledger counted "didn't" and "didn’t" as different
>   words — false tics, hidden real ones. Folded before counting (engine
>   and host fallback).
> * **R9** The ledger counted earlier runs' prose and The Room's passages
>   as the author's own. It now uses only paragraphs that are not recorded
>   influences, as exemplars do.
> * **R10** Exemplars found nothing for authors who write long paragraphs
>   (a group past 260 words was thrown away), and single-quote dialogue was
>   "action". Overflow starts the next window, a long paragraph is cut at
>   sentences, ‘…’ counts as dialogue, and an empty result with enough text
>   is logged.

> **Review of run 3 — Phase 4, FC6 and FC8 (2026-12-04).** A fourth
> independent reviewer reproduced ten defects; all are fixed, each with a
> test (`tests/test_phase4_review_fixes.py`, 10 — all fail against the
> code as first built). FC3 and FC5 were reviewed with Phase 3 above.
>
> * **R1** A promise's words matched inside other words ("War" paid by
>   "toward"; "ring" swallowed "a string of pearls"). Whole words now.
> * **R2** An overdue, unpaid promise vanished from every later brief. It
>   stays PAY HERE, marked overdue, until something pays it.
> * **R3** The chapter that plants a promise, and any promise with planted
>   0, got no line at all. They get DO NOT PAY YET (or PAY HERE when due).
> * **R4** A due chapter past the last chapter was never reported unpaid.
>   It is clamped to the end and reported as "due after the end".
> * **R5** A declared promise named like a thread was listed and reported
>   twice. One entry; the author's declaration wins.
> * **R6** A hand-edited `"planted": "two"` crashed every brief.
>   `from_dict` reads such a field as 0 and logs it.
> * **R7** A malformed chapter record (a string row, a non-list, a
>   non-dict record, a non-numeric key) crashed the ledger. Skipped and
>   logged.
> * **R8** The lawyer accepted any substring as its quote: across two
>   paragraphs, one word, the inside of a word. A quote must now sit on
>   word boundaries inside ONE paragraph and be at least three words.
> * **R9** `"breaks": "false"` counted as a break. Parsed strictly.
> * **R10** A first paragraph over the 6,000-character budget was sent
>   whole and unlogged. It is cut at a sentence end and the cut is logged.
>
> Noted, not a defect yet: lawyer findings are told apart only by their
> title until N5 adds the measured / model-read / declared colours.

> **Review of run 3 — Phase 5, N2 N3 N4 N6 (2026-12-04).** A fifth
> independent reviewer reproduced sixteen defects; all are fixed, each with
> a test (engine `tests/test_phase5_review_engine.py`, 9; ATK
> `tests/test_phase5_review_fixes.py`, 7 — all 16 fail against the code as
> first built).
>
> * **R1** `[S1, S2]`, `[S1; S3]` and `[S01]` were not read as citations.
>   One row per id now, ids normalised.
> * **R2** An unreadable `sources.json` left an empty ledger that the next
>   import saved over — the old sources lost and S1 reused for another file.
>   The file is now copied aside (`sources.json.unreadable`) and the ledger
>   refuses to write until it is fixed.
> * **R3** `{"sources": null}` or `"claims": 5` raised a TypeError. Reported
>   (and, for claims, skipped and logged).
> * **R4** "approx." and "Dr." ended a sentence, so the claim was never
>   proposed. A short list of abbreviations is shared by `units` and
>   `sources` (words that also end ordinary sentences, like "no", are left
>   out on purpose).
> * **R5** A marker after the full stop ("… 45 Nm. [S1]") was its own
>   sentence, so a drifted number went unflagged. It belongs to the
>   sentence before.
> * **R6** "may" and "march" counted as dates. A month counts only
>   capitalised and next to a day or year.
> * **R7** The first word inside a quotation counted as a named actor.
> * **R8** `summary_agrees` took each summary paragraph's first word for a
>   name, and "1,200" differed from "1200". Names are read per sentence;
>   thousands separators are ignored.
> * **R9** `clean_reply` left a fence's language tag ("markdown") and ate a
>   first line starting "#1 priority". Whole fence lines go; only a real
>   heading ("# " with a space) is dropped.
> * **R10** A repair that threw away the answer scored as perfect, because
>   only added or changed facts counted. A repair is now kept only if it
>   fixes something AND leaves out nothing the kept text still had; what a
>   section leaves out is listed beside it.
> * **R11** With an empty ledger, a named source was never reported
>   missing.
> * **R12** Derive flagged "3 May 2024" as a dropped "may", and "10 June
>   2024" → "10 June" as an added quantity. `atk.core.fidelity` masks dates
>   before counting modals and reads a day and month as a date (a shared
>   module: its other users' suites were re-run and pass), and a shortened
>   date is not an addition.
> * **R13** A hand-edited draft or answer was lost when the author switched
>   sections. Leaving a section saves it.
> * **R14** A project name with `:` or `?` made a filename Windows refuses,
>   and the write error was not caught. Cleaned, and caught.
> * **R15** The Room listed readers by base type, so a report never saw The
>   Hostile Reviewer. A type's own readers come first, then its base's.
> * **R16** The skim put a paragraph written right under a heading into the
>   headings, missed setext headings, and let bold span paragraphs (leaking
>   body text). Fixed; the skim is built line by line.
>
> Found while fixing R2: the engine's boundary test (nothing but the named
> modules writes a file) caught the first version of the copy-aside, which
> used `write_bytes`. It goes through `state.write_atomic` like every other
> side file; the guard was not changed.

> **BASELINE, run 2 (2026-12-03, late evening).** Bill asked for the suites
> on Windows in ATK's own environment (`envs\atk_core`). **That was not
> possible from this session**: the only shell reachable on his machine is
> the Linux VM, which cannot start a Windows `python.exe`. ⏸ *Windows
> baseline: blocked — run `run_tests.bat`, or the files below with
> `envs\atk_core\Scripts\python.exe -m unittest`, and send the failures.*
> What was run instead, in the Linux VM with CPython 3.11.18 (a throwaway
> venv in the VM's `/tmp`, nothing written to C:\), PySide6 6.12.1
> offscreen, pillow, pyyaml, python-docx and pytest:
>
> | Suite | Tests | Result |
> |---|---|---|
> | test_interview | 64 | OK |
> | test_interview_page | 19 | OK |
> | test_drafting | 59 | OK |
> | test_storyline | 82 | OK |
> | test_drafting_review_fixes | 30 | OK |
> | test_writing_workshop | 29 | OK |
> | test_writing_pages_build | 9 | OK |
> | test_writing_features | 39 | OK |
> | test_writing_safety | 14 | OK |
> | test_continuation | 60 | OK |
> | test_structured_calls | 13 | OK (1 skipped: llama-cpp-python not installed) |
> | test_author_styles | 113 | OK |
> | test_draft_guard (pytest-style file) | 5 | OK |
> | test_writing_continuity | 14 | OK |
> | **ATK writing total** | **550** | **549 pass, 1 skip** |
> | Engine `unittest discover -s tests -t tests` | **368** | OK |
>
> Notes: `test_draft_guard.py` is pytest-style, so `python -m unittest`
> finds 0 tests in it; run it with pytest. Without pillow/pyyaml four
> workspace tests and without python-docx four Word tests SKIP rather than
> fail. `tests\test_interview.py.new` is a 0-byte stray left by the last
> session; it is harmless and was not deleted (deleting is off in that
> folder) — delete it by hand.

---

## 0. Ground rules for every build under this plan

1. **Fiction is the creative tool and is not being repurposed.** Storyline,
   Draft, and everything under track F serve fiction. Non-fiction gets its
   own module and its own tabs (track N). Neither set of prompts may be
   edited into the other; a test enforces it (N1).
2. **The workshop's four rules still hold.** Nothing writes into the
   manuscript but the author's own action; extraction proposes and never
   asserts; refuse rather than silently degrade; say what was not done.
3. **Arithmetic grades, models never grade models.** Every new check that
   decides something (pick a candidate, accept a fix, drop a question) is
   measurement. A model may PROPOSE a finding; its quote must exist
   verbatim in the text or the finding is dropped.
4. **One narrow job per model call.** Every new call asks one question
   about one thing, under a GBNF grammar where the answer is structured
   (`atk/core/structured.py: ask_json`).
5. **Engine boundary.** Nothing under `writing_workshop/**` imports `atk.*`
   or PySide6 (`tests/test_boundary.py`). Engine-side items say so.
6. **House rules.** Edit only `D:\Analyst_Toolkit\ATK` and this folder,
   never `ATK - Current_test`. Nothing is written to `C:\` or a user
   profile folder: project data goes in the project's `.workshop\`,
   cross-project data beside the author profiles
   (`authors.profile_home`). Every fallback and every dropped item gets a
   log line through `atk.core.logs.get("writing")`.
7. **Tests are `unittest`-style** on the engine side, offscreen Qt against
   a real project on disk on the ATK side, and every test that pins a
   defect is run against the old code first.
8. **Versions.** Engine 1.4.0 → 1.5.0 at the first engine change; ATK's
   required version moves with it.

### Decisions already taken (tell Claude in chat to change one)

* The interview is its **own tab**, "Interview", between Storyline and
  Draft. A long, uncapped form needs the room.
* The **fix loop is on** by default at two rounds (FS5).
* **Best-of-three is off** by default; it is a tick box for overnight runs
  (FS6).
* Canon views live where canon already lives: cards in **Codex**; the
  timeline, who-knows-what and promises under **Continuity**.
* Tab order after this plan: Manuscript, Storyline, Interview, Draft,
  Codex, Continuity, Craft, The Room, Author Styles, Sources, Report,
  Derive, Overview, Versions. `atk/core/writing.py: PAGE_LABELS` and
  `writing_panel.PAGES` must match; a test already proves they do.
* *(run 2)* **FS1 keeps the voice-type rule in the prompt.** The plan lists voice types as "already checked" and so removable, but it is Bill's standing rule, `test_drafting` and `test_continuation` require it "asked for in the prompt AND checked", and a miss corrupts songs and cast notes. Five rules, not four. Easy to undo: delete one tuple entry.
* *(run 2)* **FS2: a stage's sampler row is for its PROSE calls.** Structured calls of the same stage keep the job's own low temperature as a ceiling and send `repeat_penalty=1.0`. "Use Setup's" sends only the temperature the job always sent. Easy to undo: `writing_routes.sampling_for`.
* *(run 2)* **H1: `untrack_generated.bat` not run from the session** — git would leave a stale `index.lock` the session cannot delete. Bill runs it.
* *(run 2)* **N1: memoir stays with the Draft tab.** `reporting.REPORT_FORMS` is report, manual and course only; "Memoir / narrative non-fiction" is written in scenes from a point of view, which is what the fiction drafter does. Easy to undo: add it to the set.
* *(run 2)* **N1: no "Open in Report" button yet** — there is no Report tab until N3. The Draft page says where non-fiction drafting lives instead.
* *(run 2, revised after review R3)* **FC4: aliases are NOT in `WorkshopState.cast()`.** Put there, they made the engine's name-drift check warn about declared aliases. They reach the brief, the carry and `check_draft` (as whole phrases) instead; one identity per alias in the engine is the cards half.
* *(run 3)* **FC4 anchors: no schema change.** A claim's stored `quote` is its anchor; `relocate` re-finds it (whitespace-insensitive) instead of storing a separate hash and section column. Easy to undo: add the column later if re-finding proves slow on a long book.
* *(run 3)* **FS5 fixes at chapter level** for now — the whole chapter is the unit sent back. Scene/stretch-level fixing is listed as not done on FS5's line.
* *(run 3)* **FS8: which sentence is the literal opening.** An own line starting "OPEN:", or an "opens on" answer written in quotes. The interview's "opens on" is normally a description, and using it as prose would put "on the cold forge" at the top of the chapter. Easy to undo: `drafting.literal_opening`.

---

# TRACK F — FICTION

## F-I. The chapter interview

Today a chapter reaches the drafter as a one-line purpose, a cast list, a
feel and an optional note (`storyline.Chapter`, `RunOptions.note`). The
model invents everything else, and what a model invents unprompted is the
most probable thing. The interview closes that gap with the author's own
specifics.

**New module `atk/core/interview.py`.** It asks QUESTIONS and never prose,
and it is separate from `drafting.py` for the same reason `storyline.py`
is: a test asserts that no prompt it builds asks for a scene.

### FI-1. The chapter card (data)

✅ **Built.** `Chapter.card` is a plain dict owned by `interview.py`. One change from the design: `opens_on`, `ends_on`, `must_include`, `must_not`, `wants` and `voice_lead` are DERIVED from the answers by `interview.view` instead of stored beside them, so an answer and its summary cannot disagree. Saving a card pins the chapter; tests cover the JSON round-trip, an outline pass, a renumber and `merge_run`.

* `storyline.ChapterCard`, held on `Chapter.card`, saved in
  `storyline.json`: `opens_on`, `ends_on`, `must_include: list`,
  `must_not: list`, `wants: {character: text}`, `own_lines: list` (text
  the author wrote, used verbatim), `voice_lead`, `voice_weights`
  (FI-8), `answers: list` (every question with its group, the answer, and
  where the question came from), `skipped: list`, `updated`.
* A card is the author's and is treated as PINNED: no Storyline pass may
  rewrite it, and `merge_run` keeps the author's side.
* `renumber` moves the card with its chapter (the D17 lesson).
* Tests: round-trip through `storyline.json`; a pass over a chapter with a
  card leaves the card byte-identical; delete/move a chapter and the card
  follows.

### FI-2. Stage one — the standing set (no model)

✅ **Built** (`interview.standing`). Gaps covered: no purpose, no place, a place with no detail, no point of view, a scene with no purpose, a thread landing or in play, a listed name with no cast entry, and a want per character present. NOT yet: the setup-due and secret gaps, which wait for FC6 and FC3.

Instant, deterministic, the same shape every chapter:

* **Craft questions** every chapter needs: how it opens, what changes by
  the end, what the reader must learn, what must not happen yet, the image
  or object that must appear, how it ends.
* **Gap questions**, found by arithmetic over the outline: a character
  listed with no want in this chapter; a thread in play with no stated
  movement here; a thread whose last listed chapter is this one (how does
  it land?); no place, or a place with no detail; a point-of-view
  character not named; a scene with no purpose; a setup due here (FC6);
  a secret the point-of-view character does not yet hold (FC3).
* **Voice questions** when an author style is selected (FI-8).
* Each question carries `group` (Characters, Plot, Canon, Voice, Ending),
  `about` (the entities it concerns), and `why` (the gap that produced
  it), shown in small text so the author can see it is not filler.
* Tests: each gap kind produces exactly its question and no other; a
  chapter with nothing missing gets the craft set only.

### FI-3. Stage two — the tailored set (model)

✅ **Built** (`tailor_prompt`, `parse_questions`, the page's "Ask me more"). One grammar-bound call per group, no number asked for, and the "interview" stage is in `writing_routes.STAGES`. It reads accepted claims directly until canon cards (FC4) exist.

After stage one, the model reads the answers, the chapter's brief, the
canon cards for everyone present (FC4) and the voice card (FI-8), and asks
what it still needs.

* **One call per group**, grammar-bound array:
  `[{question, why, about: [..], options: [..]}]`. Narrow calls are the
  point; a single "ask everything" call from a 7–9B model returns generic
  questions.
* **No cap on count.** The prompt asks for every question whose answer
  would change the chapter, not for a number.
* **"Ask me more"** runs another round over the answers so far, as often
  as the author presses it.
* Routed through a new stage `("interview", "The interview")` in
  `writing_routes.STAGES`, so a model can be assigned to it.
* Tests: with a stub LLM, answers from stage one appear in the stage-two
  prompt; a malformed reply yields zero questions and a log line, never an
  exception.

### FI-4. Filter, not cap

✅ **Built** (`filter_questions`). One difference: a question already answered by canon is listed under the buttons with the answer, not in a collapsed row that can be opened and overruled.

An uncapped list from a small model fills with repeats and with questions
canon already answers. Before a question is shown, arithmetic drops it if:

* it duplicates one already asked or answered in this card (normalised
  text, then shared content words above a threshold);
* every entity in `about` plus the predicate it asks for already has an
  ACCEPTED Codex claim (the answer is shown instead, as "already canon:
  …", in a collapsed row the author can open and overrule);
* it trips the selected profile's blocklist (`authors.leakage`), so a
  question can never suggest borrowing an author's own characters or
  places.

Every drop is counted on the page ("7 not shown: 4 repeats, 3 already
canon") and logged. Tests for each rule, plus a negative control: a
question that only resembles canon must survive.

### FI-5. The Interview tab

✅ **Built; the microphone added in run 3** — every question has a 🎤 button: the Manuscript editor's `VoiceRecorder` + local Whisper with the cast as vocabulary, one recording at a time; the words are ADDED to that answer (never replacing what was typed) and autosave like typing; words that arrive after the question has gone are shown, not lost. Tests: `tests/test_interview_dictation.py` (4; all fail against the pre-change page). Not run with a real microphone or Whisper here. Previously: The tab, the chapter marks, the grouped form with options and Skip, the own-lines box, autosave after two seconds, "Ask me more", "Just write it", and the Draft page's "Interview first…". Dictation is not wired in. The card summary on the Draft page is the brief's own IN / NOT IN line, not a separate widget. Saving re-reads `storyline.json`, changes one chapter's card and writes that; an outline it cannot read is never written over.

* Left: chapter list with a mark per chapter — no card, card started,
  card complete — so it never reads like an inbox.
* Right: questions grouped under headings, each with tickable suggested
  answers, a free-text box, **Skip**, and a microphone button (reuse
  `VoiceRecorder` + Whisper with the cast as the prompt, as the
  Manuscript editor's Dictate does).
* A box at the top: **"Lines and moments I already have"** → `own_lines`.
* **Autosave as you go** to the card (2 s after typing stops, the I7
  pattern); nothing is lost by leaving the page.
* **"Just write it"** is on screen at all times, here and on the Draft
  page. It drafts from whatever the card holds, including nothing.
* **"Ask me more"**, and a line saying what the filter dropped.
* Draft page: a one-line card summary per chapter and an "Interview
  first…" button that opens this tab on that chapter.
* Tests (offscreen Qt): answer, leave, return, answers are there; "Just
  write it" with an empty card drafts exactly as today.

### FI-6. Answers reach the brief verbatim

✅ **Built.** The card sits directly under the frame and is in no trim order. A missing own line is a warning. A `must_not` is a NOTE asking for the author's eye, because key words being present does not prove the thing happened. `ends_on` reaches the last scene's prompt and the chapter's final stretch; `opens_on` reaches the first scene's prompt (the literal first line is FS8, not built). "Refuse if it will not fit" was not added: the brief says it is over budget, as before.

* `drafting.build_brief` gains an **AUTHOR'S CHAPTER CARD** section,
  placed directly under the frame and above everything else, and LAST to
  be dropped by `fit_brief` (if it will not fit, refuse and say so).
* The answers are slotted as written. **No model paraphrases them** into
  a "refined prompt": a small model asked to restate ten answers returns
  seven.
* `own_lines` go in under "USE THESE LINES EXACTLY AS WRITTEN"; a new
  `check_draft` finding reports any that did not appear verbatim.
* `must_not` items become a `check_draft` finding when their key terms
  appear; `ends_on` becomes the last stretch's `Unit.leaves_at` in
  `continuation.py`, and `opens_on` feeds FS8.
* `Brief.manifest()` names the card and how many answers it carried.
* Tests: a card's text appears in the brief unchanged; trimming never
  drops it; an unused own line is reported.

### FI-7. Answers become canon

✅ **Built (run 3).** "Add my facts to the Codex" now puts every collision to the author in a dialog (`writing_tools.CollisionDialog`): both sides shown, and **keep canon** / **use my answer** (`Codex.supersede` — the old value is kept, marked and linked as history) / **it is deliberate** (a reason is required). "Decide later" or Cancel leaves it undecided and NOT added. Keep and deliberate are remembered on the card (`card["decisions"]`, keyed to that exact answer and claim, carried through autosave) so the same answer is not asked about again; changing the answer reopens it. Logic in `interview.open_collisions` / `decide`. Tests: `tests/test_fi7_collisions.py` (5, real Codex, offscreen; all fail against the pre-change code); `test_interview_page`'s facts test now answers the dialog with "decide later" (changed deliberately, with a comment — without that it blocked on the dialog offscreen).

* Each answer that states a fact (who, what, where, a property) is
  proposed to the Codex through `Codex.author(...)` with origin
  "interview", carrying the question as its provenance.
* **Bulk accept** per chapter: one button, with the list visible, because
  item-by-item acceptance is slower than fixing the odd wrong one later.
* An answer that **collides with an accepted claim** is flagged by
  arithmetic before drafting, with both sides shown and three choices:
  keep canon, supersede canon with this answer, or it is deliberate
  (dismiss with a reason).
* Once accepted, FI-4 stops the question being asked again in any later
  chapter.
* Tests: a colliding answer blocks nothing but is listed; superseding
  keeps the history.

### FI-8. Tailored to the author style, blends included

✅ **Built** (`voices_for`, `voice_questions`). The voice is the one chosen on the Draft tab; a saved blend is unpacked into its components, which ask in proportion to weight, the lighter voice about different traits first. "Which voice leads" is stored on the card and reaches the brief as a line. *(run 3)* `voice_lead` now tilts the voice for that chapter: `authors.tilt` lifts the leading component to at least ×1.5 and above every other voice, through `Autopilot.voice_block_for(chapter)` and the Draft page's `voice_block`; a plain profile or an unknown lead is left unchanged and logged. Tested in `tests/test_fi9_voices.py`.

`RunOptions.author_key` names one profile today, and a mixture has to be a
saved blend (`AuthorProfile.kind == "blend"`, `components: [{key,
weight}]`, at most `MAX_BLEND` = 4).

* **Stage one, Voice group, no model.** For each of the nine traits the
  selected profile actually has (`authors.TRAITS`: syntax, diction,
  rhythm, imagery, register, humour, pacing, dialogue, structure), a
  template question built from the profile's own words — e.g. for
  `humour`: *"This voice's humour: «…». Where in this chapter should it
  land, and where must it stay out?"*; for `pacing`: *"…Where should this
  chapter linger?"*; for `imagery`: *"…What in this chapter is worth an
  image, and drawn from where?"*. A trait the profile lacks produces no
  question.
* **Stage two.** The group prompts receive `authors.voice_card(profile)`
  and are told to ask what THAT voice needs in order to do its work in
  this chapter. `DRAFT_VOICE_RULES` apply to the questions too: the voice
  governs how it is written, never what happens, and never the author's
  own subjects.
* **Blends.** Questions are generated per component, in proportion to
  weight, heaviest first, each labelled with the voice it serves. One
  extra question: *"Which voice leads this chapter?"* — default the
  heaviest. The answer is stored as `voice_lead` / `voice_weights` on the
  card and handed to `drafting_voice` as a per-chapter tilt. The existing
  rule stands: one voice, mixed, never alternating by paragraph.
* **No profile selected** → no Voice group, and the page says the chapter
  will be drafted in the story's own voice.
* A deleted profile costs the Voice group, not the interview (the
  `_load_voice` rule).
* Tests: a profile with three traits yields three voice questions; a
  60/40 blend yields more questions for the 60; a blocklisted name never
  appears in a question or an option.

### FI-9. Pick several authors on the Draft page

✅ **Built (run 3).** The Draft page keeps its picker and gains **"Mix…"** (`writing_tools.MixDialog`): up to four saved voices with a weight each, used as a transient blend (`authors.resolve_voice`), with "Save this blend…" offered, never required. `RunOptions.author_keys` / `author_weights` win over `author_key`, which keeps working for old run files. The Interview tab reads the same choice (`DraftPage.voice_keys` / `voice_profile`), so a mix asks per component. A fifth pick is refused with the blend's own reason. Tests: `tests/test_fi9_voices.py` (12, incl. 3 offscreen page tests); 11 fail against the pre-change code (the 12th is the "story's own voice" control).

* The Draft page's author picker becomes multi-select (up to 4) with a
  weight per pick. More than one → a transient blend through
  `authors.blend(...)`, with "Save this blend…" offered but not required.
* `RunOptions` gains `author_keys: list` and `author_weights: list`;
  `author_key` keeps working for old run files.
* Tests: one pick behaves exactly as today; a fifth pick is refused with
  the blend's own reason.

### FI-10. The overnight run and the interview

✅ **Built.** `RunOptions.without_card` (draft / skip / stop), a picker beside "Write the whole book", and `ChapterResult.card`. *(run 2)* The confirmation box now lists which chapters have a card and what happens to the rest under the chosen setting (`interview.card_plan_line`; a card of skipped questions is not a card). Tests: `tests/test_fi10_card_plan.py` (5, incl. an offscreen check of the box's text with the dialog intercepted); all 5 fail against the pre-change code (run this session).

* `RunOptions.without_card`: `"draft"` (as today), `"skip"`, or `"stop"`.
  The plan shown before the run lists which chapters have a card.
* The run report says, per chapter, whether it was drafted from a card.
* Chapters skipped for lack of a card appear on the Interview tab's list,
  marked.

---

## F-S. Making a small model write better

### FS1. Fewer rules, stated positively

✅ **Built (run 2), with one recorded exception.** `DRAFT_RULES` is now four positive rules plus Bill's standing voice-type rule (kept in the prompt as well as the check — see "Decisions already taken"). Removed rules and the check that now enforces each: headings/labels/preamble/commentary → the existing shape findings; placeholders → "placeholder left in"; restating the purpose → "purpose restated", extended to an opening that paraphrases it (≥70% of the purpose's key words in the first two sentences); resolving a held thread → new "thread resolved early" (≥60% of the thread's own `resolves` key words in one paragraph, only while the brief says DO NOT RESOLVE HERE). Tests: `tests/test_fs1_rules.py` (12; the three that pin new behaviour FAIL against the old `drafting.py`, run this session), and `test_drafting`'s placeholder test reworded deliberately with a comment.

`DRAFT_RULES` is eight rules, most of them negations, and the
continuation module already records that negations are the weakest
instruction and weaken with model size.

* Cut the prompt rules to four the model can satisfy: write the prose
  itself; hold the stated point of view and tense; treat ESTABLISHED
  FACTS as true and write around what is missing; stop at a clean
  sentence.
* **A rule leaves the prompt only when a check enforces it.** Already
  checked in `check_draft`: voice types, headings left in, placeholders.
  To add: the purpose line restated (similarity of the opening to the
  purpose); a thread resolved that THREADS said to leave open (resolution
  keywords from the thread's `resolution` text).
* Tests: every removed rule has a failing-draft test that produces its
  finding.

### FS2. Sampler settings per stage

✅ **Built (run 2).** `writing_routes.SAMPLER_KEYS / DEFAULT_SAMPLERS / sampler_row / set_samplers / sampling_for`; "Models per stage…" (`RoutesDialog`) gains a sampler grid per stage with a "use Setup's" box. **Checked first:** the engine already merges Setup's per-model profile under any unset key (`LLMEngine._sampling_kwargs`), so a blank box falls through to Setup and the dialog says so. `structured.ask_json` / `ask_prose` take `sampling=` and log every value used; wired from `DraftPage.ask` (stage "draft"), the Storyline passes ("outline") and the interview's "Ask me more" ("interview"). Structured calls never go above the job's own temperature and send repeat_penalty 1.0. After review: the defaults carry no temperature (a job's own temperature stands unless the author sets one), and a decimal top_k is kept. NOT wired: the Room and Codex calls still send temperature only. Tests: `tests/test_writing_samplers.py` (12, incl. two offscreen Draft-page tests). They were not run against the pre-change code (no copy was kept); the old `ask_json`/`ask_prose` had no `sampling` parameter and the old page sent only a temperature, so they cannot pass there.

The Draft page sends temperature and nothing else, though
`llm_engine.chat_stream` accepts `min_p`, `top_p`, `top_k` and
`repeat_penalty`.

* "Models per stage…" gains a sampler row per stage: temperature, min_p,
  top_p, top_k, repeat_penalty, with defaults (prose: 0.85 / min_p 0.05;
  structured and extraction: low temperature, no penalty) and a
  "use Setup's" choice.
* Thread them through `DraftPage.ask` → `structured.ask_prose` /
  `ask_json` → `chat_stream`. **Check first** whether Setup already
  applies defaults for the unset ones; if it does, say so in the dialog.
* Every call logs the values used.
* Tests: the values set for a stage are the values the engine receives.

### FS3. A slim brief per stretch (the rest of I3)

✅ **Built (run 3).** `Brief.parts` keeps the brief's sections; `drafting.slim_brief(brief, story, scene)` keeps THE PROJECT (point of view and tense), the author's card, what the chapter must do, who is in it, canon cards, and ESTABLISHED FACTS filtered to lines about who is in the scene (by any name). `continuation.write_scene(slim_text=)` sends the full brief to a scene's FIRST stretch and the slim one to the rest; the whole-book run and the Draft page's stretch mode both pass it. `Brief.omitted` gains one line naming what later stretches did not see. On a realistic outline (10 chapters, 6 characters, 4 threads, 20 claims, recall and previous prose) a later stretch's prompt is about 42% of the first's; the test pins ≤ 50%. Tests: `tests/test_fs3_slim_brief.py` (5; 4 fail against the pre-change code — the fifth, "no slim text means the full brief every time", is the unchanged-behaviour control).

* A stretch gets: the chapter card, this scene, the carry, the cast
  present, the facts about them, the voice. The full brief is sent once
  per scene, not once per stretch.
* `Brief.omitted` lists what a stretch did not see.
* Tests: stretch prompt size is a stated fraction of the scene prompt on
  the review's "realistic outline" fixture.

### FS4. Show the voice — exemplars of the author's own prose

✅ **Built (run 3; engine 1.5.0).** Engine `writing_workshop/exemplars.py`: the manuscript is cut into windows of 120–260 words (paragraphs, per file, never across excluded text); each is classified by measurement — dialogue share ≥0.35 → dialogue, interior-thought words ≥1.5 per 100 → interior, mean sentence ≤12 words → action, else description; the scene's kind comes from the author's own scene (or chapter) purpose and feel; `choose` takes kind matches first, then the window length nearest the middle, spread across chapters, deterministically. **Only the author's text:** the draft run now RECORDS each paragraph it writes as an influence (persona "draft run", `_DraftPorts._note_run_text`), so The Room's accepted passages and un-rewritten run paragraphs are both excluded via `Influences.spans_in`; a paragraph the author rewrites is no longer found and becomes theirs again. Under 2,000 clean words → none, and the manifest says how many there were. Never with a borrowed voice (one profile or a mix). In the brief as "THE AUTHOR'S OWN PROSE" (voice only — never their events, names or sentences), and in `BRIEF_TRIM_ORDER` right after O.W.L.'s recall and before the cast. Both the whole-book run and the Draft page's brief use it. Known edge: a run that writes the same paragraph twice word for word has only the first copy excluded (the tracker records each text once). Tests: engine `tests/test_exemplars.py` (5); ATK `tests/test_fs4_exemplars.py` (6, incl. a control proving the run's text WOULD be chosen without the exclusion; 5 fail against the pre-change code).

The voice card is adjectives and measurements. That is deliberate for a
third-party author (a profile holds no sentences). For the author's OWN
voice, two or three real passages are the strongest lever there is.

* Engine: `writing_workshop/exemplars.py`. Windows of the manuscript are
  classified by measurement (dialogue share, sentence length, verb
  density → dialogue / action / description / interior) and the best
  matches for the scene's kind and feel are chosen.
* **Only text the author wrote.** Spans recorded by `Influences.spans_in`
  are excluded, and so is any chapter a draft run wrote that the author
  has not since edited. Draft runs do not record what they wrote today:
  the only `Influences.record` call in ATK is The Room's accept
  (`writing_panel.py`). Add the record at the point a run writes a
  chapter, and clear it for the spans the author later rewrites.
* Fewer than 2,000 clean words → no exemplars, and the manifest says so.
* Never used when a third-party author profile is selected.
* Budgeted: a named section in `fit_brief`, dropped before the cast and
  after recall.
* Tests: an influenced span never appears in an exemplar; a dialogue
  scene gets dialogue-heavy windows.

### FS5. The fix loop

✅ **Built (run 3), at chapter level.** New `atk/core/fixloop.py`: fixable findings are DATA (`FIXES`, `register(kind, instruction)`) — cast missing, placeholder, heading, preamble, commentary, purpose restated, thread resolved early, voice type invented, the author's missing line. Each goes back ONCE per round as one `rewrite_prompt` with one instruction; a fix is kept only if that finding cleared, no new defect kind appeared, and `fidelity.compare` reports no quantity, date, name or prohibition lost or changed — otherwise the original stands. `RunOptions.fix_rounds = 2` (0 = the old single pass); round three never happens. `ChapterResult.fixes` lists fixed / tried-and-reverted / left, the run log prints it, and both versions of every attempt go to the chapter's `.workshop/thinking/` sidecar. NOT done: fixing on the smallest unit (scene or stretch) rather than the whole chapter, and the Draft page's single-chapter path (only the whole-book run loops). Tests: `tests/test_fs5_fixloop.py` (9); the two run-level tests fail against the pre-change `drafting.py`. After review: a fix may change the value its finding names as wrong (`EXEMPT`, R1), a partial fix is reported as partly fixed (R2), and the canon gate sends back only canon findings (`only=`, R3).

Drafting is one pass: the checks find a missing character and tell the
author, and the finding never returns to the model.

* After a scene or chapter is drafted, each FIXABLE finding
  (`check_draft`, the canon gate FC7, the card checks in FI-6) becomes one
  `rewrite_prompt` on the smallest unit that contains it, with one
  instruction.
* A fix is **kept only if** the finding cleared, no new defect appeared,
  and `atk.core.fidelity` reports no number, name, date or negation lost
  against the unit it replaced. Otherwise the original stands and the
  finding stays.
* `RunOptions.fix_rounds = 2`. The run report lists what was fixed, what
  was tried and reverted, and what is left.
* Both versions go to `.workshop\thinking\` so a bad fix can be seen.
* Tests: a draft missing a listed character is fixed in one round; a fix
  that drops a number is reverted; round three never happens.

### FS6. Best of three, chosen by measurement

✅ **Built (run 3), per chapter or scene.** `RunOptions.candidates` (1 = off); the Draft page's **"Best of three"** box sets 3. `Autopilot._generate` drafts the chapter (or each scene) N times and keeps the best BY MEASUREMENT, in order: severity-weighted findings from `check_draft` (defect 10, warning 1), then distance from the voice (`ports.voice_distance` — the chosen profile's `score_against`, else the story's fingerprint; lower is closer), then the model's tics (FS7). The losers go to the chapter's thinking sidecar with their scores. The plan before a run multiplies the drafting calls by N and says so ("best of 3 … 3× the drafting calls"). Not done: per STRETCH (stretch mode drafts each stretch once), and different seeds per candidate (the port takes none; candidates differ by sampling at the prose temperature). Tests: `tests/test_fs6_best_of.py` (5, incl. every arrival order of one clean and two defective drafts; all fail against the pre-change code).

* `RunOptions.candidates = 1` (3 when the box is ticked). Per stretch or
  scene, N generations with different seeds.
* Score, in order: defect count (weighted by severity); distance from the
  voice (`fingerprint.score` for the story's own voice, or
  `authors.score_against` for a profile; uses FS9); slop count (FS7).
* The losers are kept beside the thinking sidecar with their scores.
* The plan shown before a run prices it honestly: three times the
  generations.
* Tests: with a stub LLM returning one clean and two defective drafts,
  the clean one is chosen whatever order they arrive in.

### FS7. A slop ledger per model

✅ **Built (run 3; engine 1.5.0).** Engine `writing_workshop/slop.py`: every 3–5-word phrase in a run's generated text, never across a sentence or line, against the author's own text; a phrase is a tic when it occurs ≥4 times and ≥4× as often per word as in the author's text; a shorter phrase inside a listed longer one is dropped; `merge` accumulates per model, `top` puts pinned first and never a released one. ATK `atk/core/tics.py` keeps the ledger as `model_tics.json` BESIDE THE AUTHOR PROFILES (`authors.profile_home`), keyed by model file name, and counts a run only with ≥2,000 words of the author's own text (chapters the run did not write — passages from The Room are not yet excluded; that is FS4's definition). The whole-book run reads the model's top twenty into one AVOID line in every drafting prompt, passes them to `check_draft` (a "model tics" note with counts, also inside the fix loop and the canon gate), and records the run at the end. Craft → **"Model tics…"**: per model, the phrases with counts, Pin / Release / Restore. Not done: FS6's use of it (FS6 not built). Tests: engine `tests/test_slop.py` (4); ATK `tests/test_fs7_tics.py` (9, incl. a page-build test added after the first build put `_tics` in the wrong scope and broke every page — caught by the suites before this line was written).

A model cannot see its own tics; they can be counted.

* Engine: `writing_workshop/slop.py`. After each run, 3–5-word phrases in
  the generated text are compared with the author's own clean text
  (FS4's definition). The most over-represented are stored per model file
  name, beside the author profiles.
* Top twenty go into the prompt as one AVOID line, into `check_draft` as
  a finding with counts, and into FS6's score.
* Craft → Settings gains "Model tics": see the list per model, pin a
  phrase in, release one.
* Tests: a phrase planted 30 times in generated text and never in the
  author's is listed; a phrase the author uses as often is not.

### FS8. A first line to continue from

✅ **Built (run 3).** The chapter's first sentence, when it exists, is written as the start of the chapter byte for byte and the model is told to continue from it (`chapter_prompt` / `scene_prompt(opening=)`, and the first stretch of the first scene treats it as the text it continues; `begin_with` removes a repeat rather than doubling it). Which sentence (decision recorded): an own line beginning "OPEN:", else an "opens on" answer written IN QUOTES — a plain description ("on the cold forge") is never used as prose. Otherwise one grammar-bound call returns up to five candidate first sentences (`opening_prompt` / `parse_openings`), the one closest to the voice is used (`pick_opening` with `_DraftPorts.voice_distance`: the chosen profile's `score_against`, else the story's fingerprint; measurement only), and all are kept in `.workshop/openings.json` and offered — in quotes — as answers to the Interview's "how does this chapter open", so ticking one makes it the literal opening next time. `RunOptions.first_line` (on). Not done: the Draft page's single-chapter path (only the whole-book run uses it). Tests: `tests/test_fs8_first_line.py` (9; 8 fail against the pre-change code).

Stretches after the first open on the tail of the one before
(`continuation.splice`). The first stretch of a chapter starts cold, and
small models continue far better than they begin.

* If the card has `opens_on` or an own line marked as the opening, it is
  the literal first sentence and the model continues from it.
* Otherwise one short call returns five candidate first sentences
  (grammar-bound); the one closest to the voice is used, and all five
  are offered on the Interview tab as a question for next time.
* Tests: an author's opening line is the first sentence of the draft,
  byte for byte.

### FS9. A calibrated drift number (I8)

✅ **Built (run 3; engine 1.5.0).** `fingerprint.calibrate(fp, texts)` scores the baseline against ITSELF in windows of 2, 3, 4, 6, 10 and 16 sentences (a size with fewer than 10 windows is left out) and stores the sorted drift scores on `Fingerprint.calibration` (saved and loaded; an older file loads with none). `fingerprint.percentile(fp, text)` ranks a passage among the author's own windows of the nearest length, 0–100, or returns None — never a guess — when the baseline is uncalibrated. `from_manuscript` now calibrates as it fits. The Room says "less like you than N% of your own passages of this length" and warns at ≥95; an old baseline is shown raw with "refit the baseline to rank it". Tests: engine `tests/test_drift_calibration.py` (5, incl. the baseline's own windows scoring in the middle of the range), ATK `tests/test_fs9_drift_line.py` (3); all fail against the pre-change code. Not done: `authors.score_against` (third-party profiles hold no text to calibrate on) is still a raw number.

* Report a passage's percentile against the baseline's own windows of the
  same length, instead of a fixed threshold. FS6 depends on it, because
  short candidates are exactly where the fixed number misleads.
* Tests: the baseline's own windows score inside the middle of the range.

---

## F-C. Keeping canon straight over a whole book

### FC1. Chapter records — what was written, not what was planned

✅ **Built (run 3).** New `atk/core/records.py`: arithmetic (who and where named, word count, first and last sentence, text hash) plus one grammar-bound call per field (`events`, `state_changes`, `reveals` with `learned_by`, `setups`, `payoffs`, `time`); a row whose quote is not verbatim in the chapter is dropped and logged. Saved as `.workshop/records/ch-NNN.json` (keyed by chapter number; a changed hash OR title makes it STALE). `build_brief(records=, stale=)` labels each earlier chapter "as written" (from the record) or "as planned" (purpose), and names stale records in the manifest. The whole-book run records each chapter after writing it (`RunOptions.records`, on; a failure costs the record, never the chapter) and reads fresh records for every brief; the Draft page's brief does too, and **"Record chapters"** rebuilds missing or stale ones (arithmetic only, and says so, when no model is running). Not done: an automatic rebuild of stale records at the START of a run (they are named and the run falls back to "as planned"). Tests: `tests/test_fc1_records.py` (11); the 4 that exercise the brief and the run fail against the pre-change `drafting.py`.

"What already happened" in the brief is built from the author's chapter
PURPOSES. Once a chapter exists, the plan line is the wrong source.

* After a chapter is saved (by a run or by the author), build
  `.workshop\records\<chapter-id>.json`:
  * by arithmetic: who and where is named, word count, first and last
    sentence, file hash;
  * by one grammar-bound call per field: `events`, `state_changes`,
    `reveals: [{fact, learned_by}]`, `setups`, `payoffs`, `time`,
    each with a `quote` that must match the text exactly or the row is
    dropped (the test `parse_harvest` applies today).
* A record whose file hash no longer matches is STALE, shown as such, and
  rebuilt on request or at the start of a run.
* `build_brief` uses the record where one exists and the purpose line
  where none does, and labels each ("as written" / "as planned").
* Tests: an edited chapter marks its record stale; a row with an invented
  quote never reaches the record.

### FC2. A state timeline (I9)

✅ **Built (run 2).** The ledger already split traits from states by a predicate word list (`claims.STATE_WORDS`); this adds: `Fact.kind` ("trait" / "state", asked for in `harvest_prompt`, read by `parse_harvest`, junk dropped); `claims.TRAIT_WORDS` and `moves()` — arithmetic decides first, the model's tag only where neither list has an opinion, and that is logged; `Ledger.history` / `Ledger.timeline()`; a state renders as "NOW: value (since N)" so the run's brief carries the latest value with its chapter; Continuity → **"States by chapter"** (`claims.state_timeline` over the Codex's claims, document order, proposed marked, rejected/superseded left out). Tests: `tests/test_fc2_timeline.py` (12). Run against the pre-change `claims.py`/`drafting.py`: 12 fail (10 on the new `kind` field, 2 on missing behaviour). Honest note: "a location change is not a contradiction / an eye-colour change is" already held before this run via `STATE_WORDS`; what is new is that a model's tag cannot excuse a trait, the history, and the views.

* The harvest tags each fact `kind: trait | state`. Traits are
  clash-checked; states are expected to move.
* The run Ledger renders each state's LATEST value with its chapter, so
  chapter 12 is told where a character is now.
* Continuity → "Timeline" shows state by chapter per character.
* Tests: a location change is not a contradiction; an eye-colour change
  is.

### FC3. Who knows what

✅ **Built (run 3), except adding a secret FROM the interview.** Storyline gains **Secrets** (`storyline.Secret`: name, truth, words that give it away, who knows from the start, who learns it and when — "Tom 5, Ilse 9"), an editable kind like threads: it is listed on the Storyline tab, in the Add picker, saved in `storyline.json`, and a hand-edited string list loads. New `atk/core/knowledge.py`: a character KNOWS a secret in chapter N when they know it from the start, learned it in an earlier chapter, or an earlier chapter's record (FC1) shows a reveal to them whose words carry most of the secret's terms; in the chapter where they learn it they may think it. The brief gains "WHAT {POV} KNOWS" and "WHAT {POV} DOES NOT KNOW YET" for secrets touching the chapter's cast (or says it cannot, when the chapter's point of view is not a named character). `check_draft` warns "knows too soon" with the quote when a secret's terms appear in NARRATION (dialogue blanked) in a chapter whose point-of-view character does not know yet — all terms in one sentence for a secret with two or fewer, a majority for more. Tests: `tests/test_fc3_knowledge.py` (9; all fail against the pre-change code).

`drafting.NOT_CHECKED` lists "whether the point-of-view character knows
what they are shown knowing". This makes it checkable.

* Storyline gains **Secrets**: name, the truth, key terms, who knows at
  the start. The interview can add one.
* `reveals` in the chapter records (FC1) move knowledge forward.
* The brief gains "WHAT {POV} KNOWS" and "WHAT {POV} DOES NOT KNOW YET",
  limited to secrets that touch this chapter's cast.
* `check_draft`: a secret's key terms in narration outside dialogue, in a
  chapter whose point-of-view character has not learned it → warning with
  the quote.
* Tests: the warning fires before the reveal chapter and not after.

### FC4. Canon cards, one name vocabulary, anchors that survive edits (I6, I5)

✅ **Built (aliases run 2, cards and anchors run 3).** Aliases: `storyline.Character.aliases`, the "Also called" field, `names_of` / `aliases_of`; they reach the brief, the carry and `check_draft` as whole phrases (after review R3/R4 they are NOT in the engine's cast). **Cards (engine 1.5.0):** `writing_workshop/codex/cards.py` — `compile(claims, subject, names)` builds a card by code from ACCEPTED claims: traits, current states, relationships, superseded values as history; proposed claims are counted, never shown as canon; the host passes the name list, so a claim about "Dr. Ruiz" lands on Mara's card. The brief carries a CANON CARDS block for who is present (`_DraftPorts.cards`; governing claims now include alias subjects); a claim no card covers stays under ESTABLISHED FACTS; no cards = byte-identical old brief. **Anchors:** `cards.relocate(claims, doc)` re-finds each claim's quoted sentence as the manuscript now stands, whitespace and line breaks ignored — moved / found / ORPHANED / unanchored (quote under three words). Decision: no schema change — the stored quote IS the anchor (no separate hash column). Codex → **"Canon cards…"**: every card (Storyline cast plus any other subject), then the orphaned claims; double-click goes to the passage. Not done: queueing orphans into `reconsider` automatically (they are listed for the author), and writing a moved claim's new span back to the store (it is re-found on every view). Tests: engine `tests/test_cards.py` (8); ATK `tests/test_fc4_cards.py` (4, all fail against the pre-change ATK code) plus `test_fc4_aliases.py` (9). After review: `kind_of` matches whole words (R6) and `relocate` folds typography (R7).

* **Aliases.** `storyline.Character` gains `aliases`; they flow to
  `WorkshopState.cast()` and from there to every check, the brief, the
  carry and `check_draft`.
* **Cards.** Engine `writing_workshop/codex/cards.py`: `compile(subject)`
  builds a card by code from ACCEPTED claims — traits, current state,
  relationships, and superseded values as history. The brief carries cards
  only for who and what is present.
* **Anchors.** A claim stores a hash of its quoted sentence plus its
  section; on load it is re-located; a claim whose quote has vanished is
  ORPHANED and queued for `reconsider`.
* Codex page: "Canon cards…" view, double-click to the passage.
* Tests: a claim about "Dr. Ruiz" lands on Mara's card; moving a
  paragraph keeps its claims attached; deleting the sentence orphans
  them.

### FC5. A story clock

✅ **Built (run 3; engine 1.5.0).** `Chapter.when` and `Scene.when` ("day 3, evening"; a scene's overrides its chapter's), `Place.travel` ("The Capital 4" — days to each other place), all editable on the Storyline tab and saved. Engine `writing_workshop/continuity/clock.py` (new; `chronology.durations` stays the manuals' check): two places at once (same character, same day and time of day, different places), too fast (a move between places in fewer days than the author's travel time), elapsed time (an opening "three days later" / "the next morning" that disagrees with the clock's gap), ages (two stated ages for one character that disagree with the days between). ATK `atk/core/storyclock.py` builds the events from the Storyline, the chapters' opening lines and the Codex's ACCEPTED numeric "age" claims tied to a chapter. Continuity → **"Clock"**: days on a line, the conflicts, and "NOT ON THE CLOCK" for chapters with no "When" — never guessed. Tests: engine `tests/test_clock.py` (6: each kind positive and negative, unset, parsing); ATK `tests/test_fc5_clock.py` (5, all fail against the pre-change code).

* `Chapter` and `Scene` gain `when` (day index, time of day, optional
  date). Unset is allowed and reported as unset.
* Engine `continuity/chronology.py` (its `durations` has no caller
  today): the same character in two places at overlapping times; travel
  between two places faster than the author's stated travel time; ages
  and elapsed-time phrases ("three days later") that disagree with the
  clock.
* Continuity → "Clock": chapters on a line, conflicts marked.
* Tests: each conflict kind with a positive and a negative case.

### FC6. A promises ledger

✅ **Built (run 3).** New `atk/core/promises.py`: declared Storyline **Promises** (new kind, editable, saved), threads, and chapter-record payoffs/setups. Continuity → **Promises** lists unpaid at the end (only once its due chapter, or the last chapter, is written), paid before planted, paid twice, and recorded setups no promise covers. The brief gains OPEN PROMISES with PAY HERE / DO NOT PAY YET (threads are left to THREADS, which already says this). Tests: `tests/test_fc6_promises.py` (7); all 7 fail against the pre-change code.

* A promise: what was set up, where planted, where it is due, where paid.
  Sources: Storyline threads, the records' `setups` and `payoffs`, and
  anything the author declares.
* The brief gains "OPEN PROMISES" split into "pay here" and "do not pay
  yet".
* Continuity → "Promises": unpaid at the end, paid before planted, paid
  twice.
* Tests: a setup with no payoff by its due chapter is listed.

### FC7. Contradictions fixed per chapter, not reported at the end

✅ **Built (run 3).** In `Autopilot._one`, after the fix loop and BEFORE the chapter is written: its facts are harvested and checked against the run's ledger (seeded with the author's accepted claims) with the new `Ledger.probe` (which records nothing). Each clash becomes a "contradicts canon" finding naming the established value; the kind is registered with FS5, so it goes back through the fix loop (re-harvesting each attempt). Still clashing → `ChapterResult.needs_you`, a "canon — needs you" defect, NEEDS YOU in the run log, and no chapter record (later briefs fall back to its purpose, never its text). The ledger keeps the older value on a clash, so later briefs carry canon, never the draft's. `RunOptions.stop_on_canon` (off) ends the run there. The facts harvested at the gate are reused for the ledger and Codex proposals, so a clean chapter costs no extra call. Tests: `tests/test_fc7_canon_gate.py` (6); 5 fail against the pre-change code — the sixth (chapter 3 never told the draft's value) already held, because the ledger kept the older value before this run.

The overnight run prints "where the draft contradicts itself" when it
finishes, by which time every later chapter has built on the error.

* In `Autopilot._one`, after the harvest: this chapter's facts are checked
  against ACCEPTED Codex claims and the run Ledger. Clashes go to FS5.
* Still clashing after the fix rounds → the chapter is marked "needs
  you", and every later brief carries the ACCEPTED value, never the
  draft's.
* `RunOptions.stop_on_canon` (off): stop the run there instead.
* A generated fact never supersedes an accepted one.
* Tests: a planted contradiction in chapter 2 does not appear in chapter
  3's brief.

### FC8. The canon lawyer

✅ **Built (run 3).** New `atk/core/canon_lawyer.py`; Craft page → **Canon lawyer**. For each character with accepted canon NAMED in a written chapter (by any alias), one JSON-object call on the "codex" stage's sampler row gets that card plus only the paragraphs naming them (6,000-character budget; the cut is logged) and answers `{"breaks": false}` / NOTHING, or a quote and the fact it breaks. A quote not verbatim in those paragraphs is dropped and logged. Findings carry `data["origin"] = "model"`, the title "breaks canon (model-read)" and the quote as evidence, are stamped, and go through the page's ordinary dismiss/restore. Known limit, as specified: a paragraph that refers to the subject only by pronoun is not sent. Tests: `tests/test_fc8_canon_lawyer.py` (5); all 5 fail against the pre-change code.

* For each canon card present in a chapter: that card plus only the
  passages naming that subject (by any alias) go to one call that answers
  NOTHING or quotes a sentence and names the fact it breaks.
* The quote must exist verbatim; otherwise the finding is dropped and
  logged.
* Findings are marked model-read (see N5's colours) and can be dismissed
  like any other.
* Routed through the "codex" stage model.
* Tests: stub LLM returning a real and an invented quote → one finding.

### FC9. "What I had to make up"

✅ **Built (run 3).** New `atk/core/invented.py`. After each chapter the whole-book run makes one call: the facts the draft USED that its brief did not give (`[{subject, predicate, value_used, quote}]`); a row whose quote is not verbatim in the draft is dropped and logged, and a voice type is never kept. Each new one becomes a Codex PROPOSAL with origin "invented" (never accepted) and an entry in `.workshop/questions.json`. Asked ONCE: the same subject and property are not asked again in any later chapter, and nothing already canon is asked. Interview tab → **"Questions for you"** lists them by chapter, then character; per row, or in bulk: answer (the author's words become an ACCEPTED claim, so the next draft is told the real value), accept the draft's guess, or reject (the proposal is rejected). `RunOptions.invented` (on); `ChapterResult.invented`; the run log says how many. Tests: `tests/test_fc9_invented.py` (9); 5 fail against the pre-change code (the 4 that pass there test the new module on its own). After review R5: an answer never overrides locked or other accepted canon, and an answer equal to the guess accepts the proposal itself. `test_drafting`'s "nothing accepts a claim on the author's behalf" guard caught a direct `ACCEPTED` read in `_DraftPorts` and was satisfied by reusing `accepted_claims()` — the guard was not changed.

The rules tell the model to write around a missing fact. It does not
always, and nothing asks it afterwards.

* One call after a draft: list the facts used that were not in
  ESTABLISHED FACTS — `[{subject, predicate, value_used, quote}]`, quotes
  verified.
* Each becomes a Codex proposal with origin "invented" and a question in
  the Interview tab's **"Questions for you"** list, grouped by chapter and
  by character. Bulk accept, bulk reject, or answer.
* An answered question is canon (FI-7) and the next draft of that chapter
  is told the real value.
* Tests: an invented eye colour is listed once, and not again after it is
  answered.

### FC10. Outside canon sources, locked

✅ **Built (run 3).** New `atk/core/canon_sources.py`. A project lists canon source folders in `.workshop/canon_sources.json`; Codex → **"Canon sources…"** adds/removes folders, reads one, and accepts everything from it in bulk. Reading proposes only (origin "canon-source", `source_ref` "canon source: <title> · <file>"): with a model, one harvest call per file with the harvest's quote check; without one, the engine's deterministic readers. An accepted source claim is LOCKED (`is_locked`): the interview's "use my answer" refuses to supersede it and says to change it by hand on the Codex tab; a contradicting harvest never replaces it (the ledger keeps the accepted value; FC7 sends the draft back). Unaccepted source claims never reach a brief (governing and cards read accepted claims only). Not done: `.docx` sources (md/txt only), and re-reading a source whose files changed. Tests: `tests/test_fc10_canon_sources.py` (7; 6 fail against the pre-change code).

For a project whose canon lives somewhere else first (song lyrics, a
series bible):

* A project may list **canon source folders** in `.workshop\`. Claims
  read from them arrive as PROPOSALS tagged with the source and title.
  Source documents can hold material that was never used, so nothing from
  them is accepted automatically; the author bulk-accepts per source.
* Accepted claims from a canon source are LOCKED: a harvest or an
  interview answer cannot supersede one without the author doing it by
  hand on the Codex page.
* Drafts, the canon gate (FC7) and the lawyer (FC8) check against them
  like any other accepted claim.
* Tests: a locked claim survives a contradicting harvest; an unaccepted
  source claim never reaches a brief.

---

# TRACK N — NON-FICTION

The Storyline already offers "Report / white paper", "Technical manual"
and "Course" as forms, and eighteen non-fiction shapes (SCQA, pyramid,
IMRAD, decision memo and the rest of the `reference` family). What does
not exist is a way to DRAFT them: `drafting.py` and `continuation.py`
never look at the form, so a report drafted today is told to hold a point
of view and leave threads open. The fiction drafter is right for fiction
and stays as it is. Non-fiction gets its own.

### N1. The hand-off

✅ **Built (run 2; finished run 3).** New `atk/core/reporting.py` (`REPORT_FORMS` = report, manual, course; `REPORT_RULES`; `handoff_line`; `prompts()`). `DraftPage._ready` refuses a run on a report form before it checks the model, logs it, says in one line where non-fiction drafting lives, and shows **Open in Report**, which brings the Report tab (N3) to the front. Memoir stays with the fiction drafter (decision recorded). Guard: `tests/test_reporting_guard.py` (6), which now also reads N3's section and repair prompts. Against the pre-change page the report-project test did not refuse: it went into the whole-book confirmation dialog and hung offscreen until killed. The button is tested in `tests/test_n3_report.py`.

* The Draft page does not draft a non-fiction form. It says so in one
  line and offers "Open in Report".
* The Storyline's non-fiction shapes stay available for OUTLINING and
  become the Report tab's section list.
* New module `atk/core/reporting.py` holds every non-fiction prompt.
  A test asserts no prompt in it contains "point of view", "THREADS" or
  "scene", and that no prompt in `drafting.py` contains "cite" or
  "source marker" — the same guard that keeps outlining from writing the
  book.
* Tests: a project with form "report" cannot start a Draft-page run; a
  fiction project never sees the hand-off.

### N2. Sources tab

✅ **Built (run 3).** Engine `writing_workshop/sources/` — the ledger at `.workshop/sources.json`: ids S1, S2…, title, author, date, path, SHA-256, author-set grade (A–F), file status. Import reads `.md`/`.txt`/`.docx` (engine `TextReader`) through a new host port (`ports.SourceReader`, `Host.sources`); ATK's `atk/core/sources_host.py` adds PDFs and every other format `documents.text_and_notes` reads, and the project graph as a dated `.workshop/sources/graph-….txt` snapshot through `reports.graph_digest`. Claims are **arithmetic proposals only** — each sentence stating a quantity, with its exact quote and offset; nothing accepts one but the author (no model reads sources yet). Re-check re-hashes: a missing file is MISSING and kept; a changed file is CHANGED and each claim whose quote is gone is ORPHANED (and cannot be accepted). Markers `[S3]`, `[S3 p.12]`; the reference list is generated in order of first citation. New craft checks `citations`, `unsupported`, `quote_drift` (registered for the new built-in `report` document type only, so technical manuals are untouched; with no ledger they say so in one note). ATK passes the ledger to the craft run. New **Sources** tab (after Versions): sources with grade, claim count and citation count; claims on the right; accept/reject in bulk; double-click opens the source in the viewer with the quote selected. Tests: engine `tests/test_sources.py` (9); ATK `tests/test_n2_sources.py` (4). Both are new modules, so every test fails against the pre-change code. `test_writing_workshop`'s tab list was changed deliberately, with a comment.

Nothing in the workshop knows what a source is. The Codex records what
the manuscript says, not what outside evidence supports it. For a report
that is the whole question, and for a small model it is the strongest
guard against invention: it may state only what the ledger holds.

* Engine `writing_workshop/sources/`: a ledger in the project's
  `.workshop\`. A source has an id (S1, S2…), title, author, date, path,
  file hash, and an optional reliability grade the author sets.
* **Import**: `.md`, `.txt`, `.docx` through `formats.py`; PDF and ATK
  project-graph entities through a new host port (`ports.py`, with a
  working default that reads text files), implemented on the ATK side
  with what ATK already has (`reports.graph_digest` for the graph).
* **Claims** read from a source are proposals carrying the exact quote
  and its location, as with the Codex. A source whose file hash changed
  is marked and its claims re-checked.
* **Markers** in report text: `[S3]`, `[S3 p.12]`.
* **Checks** (engine, craft registry, all arithmetic):
  * `citations` — a marker that points at no source: defect; a source
    never cited: note;
  * `unsupported` — a sentence stating a number, a date or a named actor
    with no marker in it or its paragraph: warning;
  * `quote_drift` — a cited number that differs from the source's own
    (through `units.quantities`): defect.
* **Reference list** generated by code, in order of first citation.
* The tab: sources on the left with their grade and a count of claims and
  citations; claims on the right; double-click a claim to open the source
  at the quote.
* Tests: each check with a positive and a negative case; a moved source
  file is reported, not silently dropped.

### N3. Report tab

◐ **Built (run 3) except PDF export.** Five shapes added to `storyline.STRUCTURES` in the `reference` family: `bluf_memo`, `after_action`, `incident_report`, `sitrep`, `capabilities_brief`. New **Report** tab (after Sources): the Storyline's sections on the left; per section a short form (answer or finding, sources, what the reader must do, out of scope) saved to `.workshop/report.json`, with the ACCEPTED claims of the named sources listed to tick. *Draft this section* refuses before any call on a gap (no answer, no source, a source not in the ledger, nothing ticked); otherwise `reporting.draft_section` writes it from the form and the ticked claims only (read fresh from the ledger, so a claim since rejected or orphaned is left out and logged), grades it with `atk.core.fidelity` (markers removed first), and makes up to two repair calls naming each added or changed number, name or date, keeping the version with fewest problems. The draft stays on the tab; **Put in the manuscript** is the author's act. Engine: the built-in `report` type gains `summary_agrees` (numbers and named actors in the summary section must be in the body with the same value) and `answer_first` (a recommendation or finding within the first `answer_words`, default 60). House rules: a rule with `"blocks_export": true` stops Versions → Export until each hit is fixed or dismissed (`export.blockers`); numbered and plain exports of a project with sources carry the reference list (`export.with_references`). **Not as the plan worded it:** the form is the Report tab's own four fields, not the F-I interview engine; the repair loop is the fidelity-graded loop above, not FS5's fix loop (which is built around the fiction checks). **Not built:** PDF export. Tests: ATK `tests/test_n3_report.py` (9; all fail against the pre-change code), engine `tests/test_report_checks.py` (4); `test_writing_workshop`'s tab list changed deliberately, with a comment.

* **Shapes.** The existing `reference` family plus five to add to
  `storyline.STRUCTURES`: bottom-line-up-front memo, after-action report,
  incident report, situation report, capabilities brief. Each is a list
  of sections with a one-line statement of what the section must do.
* **Per section, a short form** (the interview engine from F-I, with
  non-fiction gap rules): what is the answer or finding, which sources
  support it, what the reader must do with it, what is deliberately out
  of scope.
* **Drafting** (`reporting.py`): a section is written from the form's
  answers and the ACCEPTED source claims the author ticked for it, and
  nothing else. Every factual sentence carries its marker. Where the
  model needs a fact it was not given it writes `[NEEDS SOURCE: …]`,
  which the `citations` check reports as a defect, so a gap is visible
  instead of filled.
* **After drafting**: `atk.core.fidelity` between the answers and the
  prose (numbers, names, dates, negations, step order), then FS5's fix
  loop with the non-fiction checks.
* **New built-in document type** `report` (`doctypes.BUILTIN`, base
  technical) with the three source checks plus:
  * `summary_agrees` — every number and named actor in the summary
    appears in the body with the same value;
  * `answer_first` — the first section states a recommendation or
    finding within its first N words (measured, with N a threshold).
* **House rules before export.** A named rule set in `rules.json` can be
  marked "blocks export": for example a list of personal names and terms
  that must not appear in a paper going through official channels. Export
  refuses until each hit is fixed or dismissed with a reason.
* **Export** through Versions → Export: numbered `.docx`, PDF, with the
  generated reference list.
* Tests: a section drafted with two ticked claims cites only those two; a
  `[NEEDS SOURCE]` blocks export; a blocking rule blocks export.

### N4. Derive tab

✅ **Built (run 3).** New **Derive** tab (after Report). It makes an executive summary, a one-page version, a slide outline or a cover note from the open document, one model call each (`reporting.DERIVATIVES` and `derive_prompt`, read by the N1 guard). `reporting.differences` then checks the result against the parent with `atk.core.fidelity`, with source markers removed first. A shorter text may drop numbers, names and dates, but it may not change one, add one, or drop a prohibition or obligation. Every difference is listed beside the text in red. The derivative is saved to the project's `exports\` folder (which the manuscript loader skips) and never into the manuscript. Tests: `tests/test_n4_derive.py` (4; all fail against the pre-change code). One of them pins "40 Nm" → "about forty Nm" as flagged. `test_writing_workshop`'s tab list was changed deliberately, with a comment.

A finished report usually has to become three other things.

* From the open report: executive summary, one-page version, slide
  outline, cover note.
* Each derivative is checked against its parent with `atk.core.fidelity`:
  no number, name, date or negation may differ. Differences are listed
  beside the text.
* Output goes to `exports\`, never into the manuscript.
* Tests: a derivative that rounds "40 Nm" to "about forty" is flagged.

### N5. Overview tab

✅ **Built (run 3).** New **Overview** tab, placed last so every existing tab keeps its position. It has six tiles: Craft (problems, how many were read by a model, and the report's age), Continuity (problems in the last sweep, and its age), Canon (open promises and promise problems, written chapters without a canon card, open "Questions for you", all computed now from the ledgers), Sources (count; unsupported, drifted and uncited from the last Craft run; files changed or missing), Voice drift (The Room's last drift line) and Last run (the newest whole-book run log, and its age). Clicking a tile opens its page. The page shows its page, **not the exact finding**. The tab makes no model call. Colour says how a result was produced: cyan for measured, violet for read by a model, green for declared by the author (`ORIGIN_COLOUR`, `origin_of`). The same colours mark the Craft tab's findings, which is where model-read findings such as the canon lawyer's appear; there the finding's "where" column takes the origin colour and a tooltip says it in words. Other tabs are not recoloured. Every finding on Continuity is measured. Tests: `tests/test_n5_overview.py` (3; all fail against the pre-change code). They check that the craft and continuity tile counts equal their pages' counts, that a tile opens its page, and the origin mapping. `test_writing_workshop`'s tab list was changed deliberately, with a comment.

One screen that says how the document stands, for either kind.

* A tile per family: craft, continuity, canon (contradictions, open
  promises, "Questions for you", chapters without a card), sources
  (unsupported, drifted, uncited), drift from the author's voice, last
  run.
* **Colour says how a result was produced**: measured by arithmetic,
  read by a model, declared by the author. The same three colours mark
  findings on every other page.
* Each tile opens its page at the finding.
* No model call; it reads what the other pages last computed and says
  how old each number is.
* Tests: a tile's count equals its page's count on the fixture projects.

### N6. Two more readers for The Room

✅ **Built (run 3).** Engine `room/personas.py`: **The Officer With Ninety Seconds** (`doc_types=("report", "technical")`) and **The Hostile Reviewer** (`("report",)`), both `returns_text=False`, so their notes can never be applied. A persona now says what it is shown (`Persona.sees`). The Officer's is `"skim"`: `personas.skim` extracts by code the title, the first paragraph, the headings, anything in bold and the last paragraph, and `Room.critique` gives the persona that and nothing else. Tests: engine `tests/test_n6_readers.py` (3; all fail against the pre-change code). They cover: the skim is deterministic and leaves the body out; both readers are listed for reports and return notes; the Officer's model call contains only the skim.

Added to `room/personas.py` with `doc_types=("report",)` (and
"technical" where it fits):

* **The Officer With Ninety Seconds.** Code extracts what a skimmer
  sees — title, first paragraph, headings, anything bold, the last
  paragraph — and that is ALL the persona is given. It reports what it
  would decide from that alone, and what it could not tell.
* **The Hostile Reviewer.** Reports the weakest claim, the assertion
  with no support, and the question the paper avoids. Notes only, never
  a rewrite.
* Tests: the skim extraction is deterministic; both return notes that
  cannot be applied (`returns_text=False`).

---

# HOUSEKEEPING AND WHAT THE LAST REVIEW LEFT OPEN

### H1. Repository hygiene

◐ **Partly (run 2).** `.gitignore` already covers `__pycache__/`, `*.py[cod]` and `*.egg-info/`. README test count corrected to the real 368 (counted this run). NOT done: `untrack_generated.bat` was not run — it rewrites git's index, and git cannot remove its own lock file in this folder from the session's shell (deleting is off), which would leave the repo with a stale `index.lock`; 121 generated files are still tracked. Double-click the bat, then commit. The layout table gains modules as they land.

* 115 `.pyc` files are tracked in this repo. `untrack_generated.bat`
  exists; run it and commit, and confirm `.gitignore` covers
  `__pycache__` and `*.egg-info`.
* The README says 337 tests; the 2026-10-28 review says 368. Print the
  real number.
* The README's layout table gains the new modules as they land.

### H2. Round-trip and fuzz tests (I14)

✅ **Built (run 3).** New `tests/test_h2_roundtrip.py` (9) in ATK, fixed seeds so a failure reproduces. It covers: `apply(old, diff(old, new)) == new` over 300 random paragraph, heading and sentence edits; taking no hunk gives back the old text (100); `merge_into_file` keeps the heading, keeps the draft and is idempotent (200); Save (`_write_text`) over random edits keeps a BOM, CRLF or LF, and the text (150); and round-trips of each new writer: chapter records, the source ledger, the slop ledger (under the configured profile home) and Storyline promises.

**Found by the fuzz:** a whitespace-only change between two unchanged sentences (an extra blank line) is not a hunk. `diff` matches sentences with whitespace normalised on purpose, so `apply` keeps the old spacing. This is kept as designed. The engine docstring's property claim was narrowed to say so, and a test pins the behaviour.

**Not covered:** version save/restore is still tested only by the engine's existing suite, and chapter cards have no writer (they are compiled each time).

* `apply(old, diff(old, new)) == new`, version save and restore,
  `merge_into_file`, and Save over random heading, blank-line, BOM and
  CRLF edits.
* Add the new writers: chapter cards, chapter records, the source ledger,
  the slop ledger.

### Open items from the 2026-10-28 review, and where they now live

| Review item | Here |
|---|---|
| I3, slim brief per stretch | FS3 |
| I5, claim anchors that survive edits | FC4 |
| I6, one name vocabulary with aliases | FC4 |
| I8, calibrated drift number | FS9 |
| I9, trait versus state timeline | FC2 |
| I14, round-trip and fuzz tests | H2 |

---

# BUILD ORDER

Each phase leaves the workspace working. Items inside a phase can be
built in any order unless a dependency is named.

**Phase 0 — small, and everything else leans on them.**
H1 · FS2 sampler settings · FS1 rules · FC2 state timeline · FC4 aliases
(the alias half only) · N1 hand-off.

**Phase 1 — the interview.**
FI-1 card → FI-2 standing set → FI-5 tab → FI-6 brief → FI-3 tailored
set → FI-4 filter → FI-7 canon → FI-8 author style → FI-9 several
authors → FI-10 overnight.
*Usable after FI-6: stage one, the tab, and the card in the brief need no
model at all.*

**Phase 2 — canon that holds across a run.**
FC1 chapter records → FS5 fix loop → FC7 per-chapter gate → FC9 "what I
had to make up" → FC4 cards and anchors → FC10 outside sources.

**Phase 3 — prose quality.**
FS3 slim brief · FS9 calibrated drift → FS4 exemplars · FS8 first line ·
FS6 best of three · FS7 slop ledger.

**Phase 4 — canon in depth.**
FC3 who knows what · FC5 story clock · FC6 promises · FC8 canon lawyer.
(FC3 and FC6 read the records from FC1.)

**Phase 5 — non-fiction.**
N2 Sources → N3 Report → N6 readers → N4 Derive.

**Phase 6 — the view over all of it.**
N5 Overview · H2 fuzz tests.

### Dependencies worth stating once

* FI-3 and FI-4 read canon cards (FC4); until those exist they read
  accepted claims directly.
* FS5 is used by FC7 and N3. Build it once, in Phase 2, with the list of
  fixable findings as data so each track adds its own.
* FS6 needs FS9 for short passages and is better with FS7.
* FC3 and FC6 need FC1.
* N3 reuses the interview engine (F-I) and the fix loop (FS5).
* N5 only reads; build it last so it has something to show.

---

# EVERY IDEA, AND WHERE IT IS

| Idea, as discussed | Item |
|---|---|
| Two-stage interview: standing set, then tailored | FI-2, FI-3 |
| No cap on questions; "Ask me more" | FI-3 |
| Filter repeats and what canon already answers | FI-4 |
| Gaps found by arithmetic, model words the questions | FI-2, FI-3 |
| A form with suggested answers, grouped, saved as you go | FI-5 |
| Answer by dictating | FI-5 |
| "Just write it" always on screen | FI-5 |
| A box for lines already written, used verbatim | FI-5, FI-6 |
| Answers go in verbatim, never paraphrased | FI-6 |
| "Ends on" feeds the stretch planner | FI-6 |
| Answers become canon, bulk accept | FI-7 |
| Follow-up when an answer collides with canon | FI-7 |
| Interview tailored to the author style | FI-8 |
| Several authors as a mixture | FI-8, FI-9 |
| Card saved with the outline; overnight run uses it | FI-1, FI-10 |
| Fewer, positive rules | FS1 |
| Sampling beyond temperature | FS2 |
| Slim brief per stretch | FS3 |
| Examples of the author's own prose | FS4 |
| A fix loop graded by arithmetic | FS5 |
| Best of three, chosen by measurement | FS6 |
| A slop ledger per model | FS7 |
| A first line to continue from | FS8 |
| Calibrated drift number | FS9 |
| Tell the model what was written, not planned | FC1 |
| State timeline | FC2 |
| Who-knows-what ledger | FC3 |
| Canon cards with aliases; anchors that survive edits | FC4 |
| Story clock | FC5 |
| Promises ledger | FC6 |
| Fix contradictions per chapter | FC7 |
| Canon lawyer, one card at a time | FC8 |
| "What I had to make up" channel | FC9 |
| Songs and other outside sources as locked canon | FC10 |
| Non-fiction forms handed to their own drafter | N1 |
| Sources tab | N2 |
| Report tab, with house rules before export | N3 |
| Derive tab | N4 |
| Overview tab, coloured by how a result was produced | N5 |
| The officer with ninety seconds; the hostile reviewer | N6 |
| `.pyc` files tracked; README test count | H1 |
| Round-trip and fuzz tests | H2 |
