# Notes for Claude

## Order of work: data model first, application later

**Get the data model right before anything is designed or built.** The model
is validated **in the spreadsheet** — the user reads the TSV and says whether
the data is right. Do not validate a data question with a wireframe, a mockup
or a screen; those answer a different question and come much later.

Only once the model is agreed does application work start, and that work then
follows the design cycle below.

### What the approved core data model has to contain

**No code is written until the user has approved a single spreadsheet** that
holds, for the verbs in scope:

- every **verb** (the infinitive, which is what every conjugation resolves
  back to)
- its **English translation**
- every **tense** we carry, for every person
- a **contextual example sentence** for *every single tense case*, not just
  the present
- the **pronunciation of that Spanish sentence**, from `lib/pron.py`'s
  `sentence()` — never hand-written, never a second copy of the rules
- the **English translation of each example sentence**

**One row is one verb sense, not one infinitive.** Decided 2026-12-20 by
reading `validation/sample-A-per-sense.tsv` against
`validation/sample-B-per-verb.tsv`. `conocer` is two rows, `quedar` three:
each sense keeps its own English and its own sentences, so the preterite of
`conocer` can mean *met* in the row where that is true. The conjugated forms
repeat across a verb's senses; that duplication is the price and it is worth
paying. 74 of 1,919 verbs are affected, 2,000 sense rows in all.

That spreadsheet is the thing that drives the app. It is reviewed as a
spreadsheet, row by row, and approved as a spreadsheet. Partial coverage is
not an approved model: a tense with no example sentence is an unfinished
cell, not an acceptable gap.

### The seed: data/verbs-by-sense.tsv

**The app is built from this spreadsheet.** It is hand-owned source, 2,000
sense rows, and `lib/corpus.py` and `lib/make_forms.py` read it. The eleven
`data/verbs_*.tsv` files are no longer the source; they are kept only so the
round-trip gate has something to check against.

- `lib/import_verb_index.py` built it once from those files and **refuses to
  run again** without `--force`, which would discard every hand edit.
- `lib/check_verb_index.py` is the gate, run by `build.py`. It rebuilds each
  `verbs_*.tsv` from the seed field by field and fails on any mismatch, so an
  edit that drops a column cannot reach a build. It also rejects a duplicate
  `sense_key`.
- `sense_id` is **frozen** — assigned once, hand-owned after that, never
  recomputed. Merging a sense deletes its row and leaves a gap in the
  numbering by design. A gap is fine; a repeat is not.
- `source_file` preserves the original glob order of those eleven files,
  which decides which sense an extra sentence hangs off. Five verbs differ
  between glob order and rank order, so it is load-bearing, not cosmetic.

An entry string is not always a bare infinitive, and only one part of it
conjugates: `picar (cocina)` conjugates as `picar` (the parenthesis is an
editorial note, not Spanish), `pertenecer a` as `pertenecer`, `ponerse` as
`poner` with a pronoun in front. The seed splits these into `conjugates_as`,
`complement`, `qualifier` and `reflexive`.

## The design cycle — for the application, when we get there

**The existing app is the design basis.** The user is happy with how it looks
and feels, so new screens evolve it rather than reinventing it. Do not propose
a visual redesign.

Four stages **in order**, each **gated by the user's explicit approval** before
the next begins. Do not run ahead, combine stages, or start the next one "to
save time".

1. **Validate the goal.** Agree what the user is trying to achieve, in a
   formal written document. Nothing else happens until that document is
   approved.
2. **Static wireframes.** Produce **3–4 different low-fidelity static**
   wireframes exploring genuinely different approaches. The user picks one.
   Only an approved pick moves on.
3. **Interactive wireframes.** Evolve the chosen direction into interactive
   wireframes, iterating until the user approves.
4. **Code.** Only once interactive wireframes are fully approved. Verify
   locally, and only then deploy to production.

Writing production data (corpus rows, examples, classification) counts as
stage 4, not research. It waits for the gate like everything else.

## Asking the user things

Always ask as **multiple choice, one question at a time**. Never stack several
questions into one message, and never ask open-ended ones where a set of
options would do. Wait for the answer before asking the next.

**Always end a round of questions by asking for approval.** An answer to a
question is not permission to act on it. When the questions are answered,
put the resulting decision back to the user in one final approval question
and wait for a yes before doing the work. The user may have picked wrong,
and the cheap moment to find that out is before anything is built on it.

## Building an audio pack

All 36 packs are built and committed: 34 scene tracks (180 MB), `conj.mp3`
(every one of the 6,399 forms in `data/conjugations.tsv`, 116 min, 29 MB,
with a `verb|slot` seek index) and `tables.mp3`. **Do not rebuild them**
without a reason — a full topic rebuild is ~14,000 clips and about an hour.

```sh
audio/build_all.sh                    # every topic pack, then build.py
CONC=6 audio/build_all.sh             # on a home connection

.venv/bin/python3 audio/make_track.py --topic study-school --concurrency 10
.venv/bin/python3 audio/make_conj_track.py --concurrency 10   # only if conjugations.tsv changed
```

**Topic packs must be rebuilt whenever sentences move between topics**, or a
sentence's audio is stranded in its old topic's pack and its new topic's
walking track is missing it. `build.py` does not catch this; check it with
the pack/deck comparison in the commit for the re-sort.

Safe to re-run: clips are cached by `sha1(voice|rate|text)`. Delete any
`audio/clips/*.part` first if a run was interrupted.

### Concatenate by stream copy, never by re-encode

`-c copy`, which is what both builders now do. Re-encoding on concat decodes
each input first, and the decoder honours the LAME gapless tags, so **every
input loses one frame** — 0.048s at 24 kHz. Over the 12,798 clips and gaps in
conj.mp3 that was 757 seconds of index drift, and the seek index was useless.

The 33 topic packs do not show this because they were built on a machine
whose ffmpeg did not trim. On ffmpeg 6.1 the same script drifts. If a drift
figure comes out large and negative, this is why.

Stream copy also keeps the audio first-generation and joins in seconds. The
Xing header survives it, so browsers still seek accurately.

**`audio/clips/` does not travel.** It is gitignored and container-local
(~146 MB when full). A fresh container re-synthesises every clip.

### Prerequisites that have each cost an hour

- `edge-tts >= 7.3.1`. 7.2.8 returns 403 on everything: Microsoft rotated the
  Sec-MS-GEC token in October 2026 and 7.3.0 fixed it.
  `python3 -m venv .venv && .venv/bin/pip install 'edge-tts>=7.3.1'`
- `ffmpeg` and `ffprobe` must be on PATH. If the environment lacks them, say
  so rather than working around it.
- **In a cloud container**, edge-tts pins its own CA bundle via certifi, so
  the agent proxy's CA has to be appended to it or every request fails TLS
  verification:
  ```sh
  cat /root/.ccr/ca-bundle.crt >> $(.venv/bin/python3 -c "import certifi;print(certifi.where())")
  ```
  `SSL_CERT_FILE` alone does not work. Concurrency 10 is fine through the
  proxy (~180 clips/min, vs ~56/min at 6 locally).

### Verifying a pack

Index drift under 0.5s (the script prints it), every `conjugations.tsv` row
present in the map, and sample offsets:

```sh
ffmpeg -v info -ss START -t DUR -i conj.mp3 -af volumedetect -f null -
```

Speech reads about -20 dB mean, silence about -91. `-v error` suppresses
volumedetect output — it reports at info level. That mistake has been made
twice now.

## Gates

```sh
python3 -I lib/test_conjugate.py
python3 -I lib/test_pron.py
python3 -I lib/check_extra.py
python3 build.py              # fails loudly on broken references
```

And the browser suite, which drives the built site in Chromium:

```sh
cd dist && python3 -m http.server 8137 &
node test/site.mjs --base http://localhost:8137   # before pushing
node test/site.mjs                                # the live deploy
```

150 checks over 15 suites; `--only <suite>` narrows it, `--headed` shows it.
See TEST-PLAN.md for what it covers and what it deliberately does not.

`lib/pron.py` is the only respeller — it feeds the Forms panel, the Verbs tab
and, via `dist/pron.json`, every card. Do not add a JavaScript copy of the
rules; the page reads the generated file. `say()` always marks the stress;
`sentence()` is the one that leaves grammatical and one-syllable words alone.

## Repo conventions

- Netlify deploys from `master`; keep the working branch fast-forwarded into
  it or the site does not update.
- `dist/audio` is tracked in git because Netlify serves it from the repo.
  `.git` is ~140 MB, of which ~135 MB is that audio. The history was squashed
  to a single commit on 2026-11-14 to drop two dead generations of packs;
  HISTORY.md holds the 59 old commit messages. **A rebuild of all packs adds
  roughly another 135 MB that cannot be reclaimed without squashing again**,
  so batch audio changes rather than drip-feeding them.
- Never commit `PLAN.local.md` — gitignored, holds personal details.

## Classification

`data/classification.tsv` is the single owner of what a sentence is about,
keyed by sentence key, hand-made, **generated by nothing**. Two axes:

- `scene` — one per sentence, compulsory. What it browses under, and what
  drives the Deck, the audio packs and the walking tracks.
- `tags` — zero or more. A second scene it also touches, or `drill:<family>`
  for the six core-verb families. 832 of 2,766 sentences carry one.

The Deck's picker has a third view, **By verb family**, built from the tags,
and every card and deck row shows its scene and tags as chips that jump to
that group. `DRILL_TITLE` in the template holds the six family names, since
they are no longer in `_index.tsv`.

34 scenes in `data/topics/_index.tsv`. The six core-verb families
(being-feeling, doing-handling, yes-no-maybe, seeing-noticing,
thinking-knowing, change-cause) are **tags, not scenes** — their sentences
live in the scene each is about, so "Hace mucho calor" is Weather and carries
`drill:being-feeling`.

`lib/assign_topics.py` and the `topic` columns in the source files are now
dead for classification purposes; do not resurrect them as a second source of
truth.

**Never let a generator own a file's schema.** `check_extra.py` once rewrote
`sentences_extra.tsv` from a hardcoded column list with
`extrasaction='ignore'`, deleting a hand-added topic column and 52 decisions
with it, silently, while every gate passed. `lib/check_classification.py`
round-trips against the file to make that class of bug loud; `build.py` runs
it.

## Still open

- Family trees: small radial SVGs for the ~20 prefix families with 3+ members
  (tener -> mantener/detener/retener/sostener), which share a conjugation.
- More hand-written edges. `data/edges-manual.tsv` has 116 pairs; the graph is
  still thin, and Wander tops up from the same topic because only 179 of 1,919
  verbs have three real links. Every pair added there is a door that means
  something. `build.py` fails loudly if either end is not in the corpus.
