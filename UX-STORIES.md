# User stories and journeys

Working document, paired with `UX-MODEL.md` (the data) and
`wireframe/verb-grid.html` (the screens).

## The problem, in one paragraph

A learner meets a verb — usually in English, later in Spanish — and needs to
see **how that verb behaves across its tenses, with a real sentence for each**,
in as few taps as possible. Spanish conjugation always resolves back to the
infinitive, so the infinitive is the index key: *to have* → `tener` → the whole
grid. Today the app answers "which sentences use this verb" well and "how does
this verb conjugate" badly: the grid is present-tense-deep and 86% of its cells
have no example, so the form sits there with no clue how it lands in a sentence.

**The job: infinitive in, grid out, every row carrying a sentence.**

## Non-goals

- Not a dictionary. Meaning is a one-line gloss, not senses and registers.
- Not a drill app in this flow. Listen/Recall/Wander stay as they are.
- Not exhaustive. Six tenses by default; the rest on request.

---

## J1 — Pulling the thread from English

The commonest journey. The learner knows the English and wants the Spanish.

> **Given** I am anywhere in the app
> **When** I type `hav` into search
> **Then** I see `tener · to have` within the first few results, ranked by frequency
> **And** English and Spanish are matched together — I do not choose a language first

> **Given** results are showing
> **When** I tap `tener`
> **Then** I land on the verb grid with every default tense visible
> **And** each tense row shows all its persons
> **And** each tense row shows one example sentence
> **And** I have spent **one tap** since typing

**Acceptance:** typing ≤ 4 characters surfaces the target verb for the top 200
verbs. One tap from result to a fully populated grid. No empty example rows
among the default tenses for the top 100 verbs.

**Data needed:** verb ↔ English gloss index; forms for every default tense ×
person; one example per (verb, tense).

---

## J2 — Starting from the Spanish, needing one tense

The later-stage journey. The learner has met a conjugated form in the wild.

> **Given** I half-remember seeing `tuvo`
> **When** I type `tuv`
> **Then** I see `tener` even though `tuv` is not the infinitive
> **And** the result tells me which form matched, so I know why it is there

> **Given** I am on `tener`'s grid
> **When** I look for the preterite
> **Then** it is visible without scrolling past more than two other tenses
> **And** `tuvo` is identifiable as the él/ella/usted cell

**Acceptance:** search matches **conjugated forms**, not just infinitives —
otherwise the commonest real-world entry point fails. 19,600 forms is a big
index; it ships as a separate fetched file, not inlined.

**Data needed:** reverse index from every form to its (verb, tense, person).

---

## J3 — Not being overwhelmed, but not being blocked

> **Given** I am new and nine tenses is too much
> **When** I open any verb
> **Then** I see six by default (present, imperative, *voy a*, preterite, imperfect, perfect)
> **And** the three I am not ready for are one tap away, not hidden in a menu

> **Given** I need the subjunctive today
> **When** I tap `B1`
> **Then** three more rows appear in place, nothing navigates, nothing reloads
> **And** the choice is remembered next time

**Acceptance:** extending costs **one tap** and no screen change. The control is
visible on arrival, not behind a settings sheet.

---

## J4 — The sentence is the point

The journey that fails today.

> **Given** I am looking at `tendré`
> **When** I read the row
> **Then** a short sentence shows that form, or a near neighbour, in use
> **And** the English is there so I can check I have understood

> **Given** no example has been written for that cell yet
> **When** I read the row
> **Then** the gap is **marked honestly** rather than left blank or faked

**Acceptance:** an example is attached to (verb, tense), not to every person —
one sentence per row, not five. Missing examples are visibly missing.

---

## J5 — Hearing it

> **Given** I am unsure how `tuvieron` sounds
> **When** I tap the form
> **Then** it plays — from the downloaded pack if present, the device voice if not
> **And** the respelling is already on screen without tapping

**Data needed:** `conj.mp3` is keyed `verb|slot` on the old 16 slots. A move to
tense × person **invalidates that index** and needs the pack rebuilt against the
new keys. That is the audio cost of this change and it is not small.

---

## J6 — Arriving from inside the app

> **Given** I am on a Deck card using `tuve`
> **When** I tap the verb name on the card
> **Then** I land on that verb's grid with the preterite row already in view
> **And** going back returns me to the card I was on

**Acceptance:** the grid is reachable from every surface that names a verb —
card, deck row, Wander, Verbs tab — not only from search.

---

## J7 — Nothing matches

> **Given** I type something that is not in the corpus
> **When** no verb matches
> **Then** I am told plainly, and shown the nearest few by spelling
> **And** if the word is a noun or adjective, I am told that it is not a verb

---

## J8 — Offline, on the bus

> **Given** I have no signal
> **When** I search and open a verb
> **Then** it works, because forms and examples are precached like the rest

**Acceptance:** the forms index and examples file join the service worker's
precache list and the round-trip gate.

---

## What this costs

| | |
|---|---|
| Example sentences to write | ~3,100 (into `data/examples.tsv`, reviewable) |
| Forms to generate | ~19,600 (engine work: preterite is the hard tense) |
| Reverse form index | generated, ships as a fetched file |
| Audio | `conj.mp3` re-keyed and rebuilt, ~1h and ~135 MB of git |
| New gates | examples coverage; forms completeness; form→verb index integrity |

## Open questions

1. Which verbs get examples first, and how many tenses deep.
2. Whether the grid replaces the Verbs tab or sits beside it.
3. Whether search becomes the app's front door or a sixth tab.
