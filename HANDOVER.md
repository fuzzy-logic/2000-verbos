# Handover — 2000 Verbos, session of 2026-12-20

Paste this into the session that should carry the work on. It covers what was
decided, what was built, what is still open, and the three things that will
bite whoever picks it up.

Everything below was verified in that session by running it, not recalled.

---

## 1. Where things are

| | |
|---|---|
| Repo | `github.com/fuzzy-logic/2000-verbos` |
| Working directory | `/home/user/2000-verbos` |
| Deploy | https://2kspanish.netlify.app — Netlify, publishes `dist/`, **no build step** |
| Deploys from | branch `master` |
| Work branch this session | `master-yqck30` |

**The session's five commits are NOT live.** `origin/master` is still on
`17287fd`; `master-yqck30` is five commits ahead at `48bc564`. The live build
stamp and the locally built `dist/build.json` are both `89ff62c73047`, i.e.
identical — none of this work changed a single byte of the served site, which
was checked by hashing every file in `dist/` before and after. Fast-forwarding
`master` would therefore redeploy the same site. It was deliberately not done:
pushing to `master` is a deploy, and the user had not asked for one.

### The five commits

```
48bc564  Pick a verb's base sense by rank, not by file-glob accident
f1e5dcc  Make the verb spreadsheet the seed the app is built from
13ab95e  Build the sense-level verb index, with pronunciation
41b086c  Add two sample verb sheets for the row-unit decision
9fe68d9  Record that the approved core data model gates all code
```

---

## 2. The process rules the user set (now in CLAUDE.md)

These are standing instructions, not suggestions. They were added or
reinforced during this session and the user corrected me twice to get them
right.

**Order of work: data model first, application later.** The model is
validated **in the spreadsheet** — the user reads the TSV and says whether the
data is right. A data question is never validated with a wireframe, a mockup
or a screen; those answer a different question and come much later. Only once
the model is agreed does application work start.

**The approved core data model must contain**, for the verbs in scope: every
verb (the infinitive), its English, every tense for every person, a
**contextual example sentence for every single tense case** (not just the
present), the **pronunciation of each Spanish sentence** (from
`lib/pron.py`'s `sentence()`, never hand-written), and the English of each
example sentence. Partial coverage is not an approved model — a tense with no
example sentence is an unfinished cell, not an acceptable gap.

**The design cycle, for when the application work starts.** Four stages, in
order, each gated by the user's explicit approval. Do not run ahead, combine
stages, or start the next one "to save time".

1. Validate the goal, in a formal written document. Nothing else happens
   until that document is approved.
2. **3–4 different low-fidelity static wireframes** exploring genuinely
   different approaches. The user picks one.
3. Interactive wireframes, iterating until approved.
4. Code. Only then. Verify locally, then deploy.

Writing production data (corpus rows, examples, classification) counts as
stage 4, not research. It waits for the gate like everything else.

**The existing app is the design basis.** The user is happy with how it looks
and feels. New screens evolve it. Do not propose a visual redesign.

**Asking the user things.** Always **multiple choice, one question at a
time**. Never stack questions. Never ask open-ended where options would do.
**Always end a round of questions by asking for approval** — an answer to a
question is not permission to act on it. The user may have picked wrong, and
the cheap moment to find that out is before anything is built on it. (This
last rule was added because the user did pick wrong and had to reverse it.)

---

## 3. The UX problem being solved

Stated by the user, and unchanged:

> A user wants to find a specific verb case rapidly and understand all of its
> variations in as few clicks as possible.

Supporting detail from the same brief:

- Learners usually pull the thread **from English** early on ("to have" →
  `tener`), and later start **from Spanish** needing a reminder of a specific
  tense.
- Spanish conjugation always resolves back to the infinitive.
- The data is a multi-dimensional table; the dimensions had to be worked out
  before any screen was designed.
- **Every single tense case needs a short concise example.** The old app gave
  an example for the present only.
- A restricted default tense set, which the user must be able to extend,
  because the full set is overwhelming.
- Efficient use of a mobile screen.
- Aim: see multiple variations of a verb in its tenses at once, each with an
  example sentence.

Three documents exist from the earlier stage-1 work and are still awaiting
approval:

- Verb grid UX brief — https://claude.ai/artifact/7Qv5m7y3ci5i3DixCAN8n3
- Verb grid data model — https://claude.ai/artifact/5tqnmRKCSfwQuoP1nvRpgv
- Verb grid journeys — https://claude.ai/artifact/5oE2o553duxdnMto7HvSQM

These are separate artifacts, **not mirrored into the repo**. `UX-BRIEF.md`,
`UX-MODEL.md` and `UX-STORIES.md` in the repo are the earlier local copies.

---

## 4. The data model decision, and how it was reached

### The question: what is one row?

The corpus holds **2,000 ranked rows over 1,919 distinct entries**. 74 verbs
appear more than once, always as genuinely different senses with their own
example sentence. `quedar` is three rows (to stay / to suit / to have left),
`deber` is four. Conjugation is identical across a verb's senses; English and
example sentences are not.

The user did not want to decide from an argument, so two sample sheets were
built — same eight verbs, same five tenses, every example sentence
hand-written, nothing blank:

- `validation/sample-A-per-sense.tsv` — 80 rows, one per sense
- `validation/sample-B-per-verb.tsv` — 40 rows, one per infinitive

`conocer` is the case that settled it. In B, the English column reads "to
know / to meet" on every row and only one sentence fits per tense, so the
meaning silently flips from *know* to *met* between the present and the
preterite with nowhere to say why. That flip is a real rule about `conocer`,
and B cannot express it.

Cost comparison at full scale (1,919 infinitives, 2,000 senses, 11 tenses):

| | sentences to write | senses with their own sentence in every tense |
|---|---|---|
| A, per sense | 22,000 | all 2,000 |
| B, per infinitive | 21,109 | 1,845 of 2,000 |

B is 4% cheaper and leaves 155 senses across 74 verbs with no sentence of
their own. **The user chose A.**

### The key scheme

`sense_key` is `entry#n` — `quedar#1`, `quedar#2`, `quedar#3`.

`sense_id` is **frozen**: assigned once by the importer, hand-owned after
that, **never recomputed**. This matters because the 74-verb sense review is
deferred (see §6). When a sense is merged away later, its row is deleted and a
**gap is left in the numbering by design** — `deber#3` keeps meaning what it
meant. A gap is fine; a repeat is not, and the gate rejects repeats.

The user first chose the recomputed variant, then reversed it on seeing that
merging a sense would renumber its siblings and silently re-point anything
referencing them. That reversal is why the "always ask for approval at the
end" rule now exists.

---

## 5. What was built

### `data/verbs-by-sense.tsv` — the seed, 2,000 rows

**This is the source of truth. The app is built from it.** `lib/corpus.py`
and `lib/make_forms.py` read it. `build.py` no longer reads
`data/verbs_*.tsv`; those eleven files are kept **only** so the round-trip
gate has something to check against.

Before this change the sheet was a dead-end leaf: generated from the corpus
files and read by nothing, so a hand edit would have been silently
overwritten on the next generator run. The arrow now points the other way.

Columns: `sense_key, rank, entry, conjugates_as, complement, qualifier,
reflexive, sense_id, sense_en, sentence_es, sentence_pron, sentence_en, note,
form, verb_token, topic, source_file, issue, needs_review`.

Two columns need explaining:

- **`conjugates_as`** — an entry string is not always a bare infinitive, and
  only one part of it conjugates. `picar (cocina)` conjugates as `picar` (the
  parenthesis is an editorial note saying which sense is meant; it is not
  Spanish). `pertenecer a` conjugates as `pertenecer` with `a` alongside.
  `ponerse` conjugates as `poner` with a reflexive pronoun in front. 147
  entries are affected. 1,919 entries reduce to **1,513 distinct
  infinitives**, because ~400 reflexive/non-reflexive pairs share a paradigm.
- **`source_file`** — preserves the glob order of the eleven corpus files.
  Load-bearing, not cosmetic; see §7.

### Supporting code

| file | what it does |
|---|---|
| `lib/import_verb_index.py` | Built the seed once from `verbs_*.tsv`. **Refuses to run again** without `--force`, which would discard every hand edit. |
| `lib/check_verb_index.py` | The gate. Rebuilds every `verbs_*.tsv` row from the seed **field by field** and fails on any mismatch. Also rejects duplicate `sense_key`. Run by `build.py`, not on request — "a check you have to remember is not a guarantee". |
| `lib/make_samples.py` | Regenerates the two sample sheets. |
| `lib/make_verb_index.py` | **Deleted.** Replaced by the importer. |

The first version of the seed **dropped four columns** — `form`, `note`,
`verb_token`, `topic`, including **320 hand-written notes**. A sheet you
cannot rebuild the corpus from is a report, not a seed. All four are carried
now and the gate enforces it. This is the same class of bug that once
destroyed 52 hand-made decisions in `sentences_extra.tsv` while every gate
passed.

---

## 6. Open items, in the order they block things

**1. An unanswered question — how far to consolidate the remaining sources.**
The user's directive was: *"all data in the app must flow from the original
source spreadsheet which is the source of truth"*. The question was put and
not yet answered. Still hand-owned outside the seed:

| file | rows | what it is |
|---|---|---|
| `data/sentences_extra.tsv` | 766 | extra sentences per verb |
| `data/classification.tsv` | 2,766 | scene + tags, joined to sentences **by key across files** |
| `data/edges-manual.tsv` | 116 | hand-written verb links |
| `data/topics/_index.tsv` | 34 | scene definitions |
| `data/tables/*.tsv` | 19 files | Basics tab — greetings, numbers, colours |

`forms.tsv`, `conjugations.tsv` and `edges.tsv` are **generated** from the
seed and are fine as outputs.

The three options offered were: (a) one sheet per entity — merging
`sentences_extra` and `classification` into a single 2,766-row sentences
sheet with scene and tags inline, killing the cross-file key join; (b) one
single sheet at sentence grain, which repeats a verb's English on every one
of its sentences and invites silent inconsistency; (c) leave the split and
just add gates. (a) was recommended. **The Basics reference tables are not
verb data and stay separate under every option.**

**2. The example-writing job.** This is the bulk of the remaining work. The
agreed model needs an example sentence and its English and pronunciation for
every sense × tense. `data/examples.tsv` currently holds 1,480 rows (1,416
seeded from the corpus, 64 hand-written). `validation/grid-top100.tsv` is the
review sheet: 1,100 rows of which **431 have an example and 669 are empty**.
The user earlier chose "Top 100 verbs, all tenses first", in verifiable
batches. **Batch 1 of 64 has not yet been reviewed** — the pending ask was
whether the sentences are the right length before 569 more are written.

**3. The 74-verb sense review, deliberately deferred.** The user's condition
for deferring was that the app can be rebuilt from the spreadsheet as a seed,
which is now true, so this is genuinely safe to leave. 155 rows across 74
verbs are flagged `needs_review` in the seed. Some splits look wrong —
`deber` carries both *to owe* and *to be indebted to*, which are arguably one
sense.

**4. Older open items**, unchanged: family-tree SVGs for the ~20 prefix
families; more hand-written edges in `data/edges-manual.tsv` (116 pairs, only
179 of 1,919 verbs have three real links); no reverse form index for
search-by-conjugated-form.

---

## 7. Three things that will bite you

**Four recordings in `conj.mp3` are wrong.** `hacer` shipped `hazca` /
`no hazcas` and `decir` shipped `dizca` / `no dizcas` for about a year, live
on the site. The code bug is fixed; the **audio is not**. Fixing it needs a
pack rebuild (~1 hour, ~135 MB added to `.git` that cannot be reclaimed
without squashing history again). **Batch audio changes** rather than
drip-feeding them.

**`forms.tsv` has two known bugs, recorded per-row in its `issue` column
rather than silently fixed.** Neither is live — `forms.tsv` is a new layer and
the deployed app still reads `conjugations.tsv` — but both must be fixed
before sentences are written against them:

- `reflexive_pronoun_missing` — **446 sense rows / 398 verbs, 21% of the
  corpus.** `ponerse` yo comes out `pongo`; it should be `me pongo`.
- `qualifier_conjugated` — 76 sense rows. `picar (cocina)` yo came out
  `pico (cocina)`. The qualifier is an editorial note, not Spanish, and must
  not be glued to the form.

**Glob order is load-bearing.** `sorted(glob('data/verbs_*.tsv'))` puts
`verbs_1001-1200` *before* `verbs_101-250`. `corpus.py` used to pick a
multi-sense verb's base row by first-seen in that order, so `importar`,
`desatar`, `juntar`, `rezar` and `reconciliarse` each hung off a rare
high-ranked sense instead of their common one. An extra sentence inherits its
base's rank and **is keyed on it**, so the first of those five to gain an
extra would have been filed under the wrong sense with nothing failing.
Commit `48bc564` fixed the selection to use the lowest rank; `source_file`
preserves the original order in the seed so nothing else moves.

---

## 8. Gates — all passing as of `48bc564`

```sh
python3 -I lib/test_conjugate.py     # 140/140, 41/41, 1919/1919
python3 -I lib/test_pron.py          # 2766/2766 corpus
python3 -I lib/test_paradigm.py      # 45 hand-checked + 1919/1919 full grids
python3 -I lib/check_extra.py
python3 -I lib/check_grid.py         # 90,192 forms, 1,480 examples, 11 tenses
python3 -I lib/check_verb_index.py   # 2,000 rows round-trip, 320 notes carried
python3 build.py                     # runs check_classification + check_verb_index

cd dist && python3 -m http.server 8137 &
node test/site.mjs --base http://localhost:8137   # 150/150
node test/site.mjs                                # the live deploy
```

`dist` was hashed before and after the seed inversion and is **byte-for-byte
identical**. `forms.tsv` changed only in its `rank` column and only for the
five verbs above, which now carry their lowest sense rank (`juntar`
1126 → 206). No form, pronunciation or label changed — this was verified by
comparing all 90,192 cells.

---

## 9. Suggested first move in the new session

Read `CLAUDE.md` first; it holds all the standing rules above. Then answer the
open consolidation question in §6.1, because the shape of the remaining source
files determines where the ~22,000 example sentences get written — and writing
them is by far the largest remaining task. Do not start writing examples
before that is settled.
