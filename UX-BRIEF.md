# Stage 1 — What the user is trying to achieve

**Status: awaiting approval.** Nothing proceeds to wireframes until this is agreed.

This document is about the problem only. No screens, no schema, no solutions.

---

## 1. Who

One primary user: an English speaker living in Paraguay, learning Spanish from
near-zero toward fluency, studying daily, mostly on a phone, often standing up
and often with one hand. Not a linguist. Not a classroom learner with a
teacher to ask.

Everything below is written for that person. Nobody else is a design target.

## 2. The job

> **I meet a verb. I need to see how it behaves across its tenses, with a real
> sentence for each, in as few taps as possible.**

Two directions into the same job, and they arrive at different stages of
learning:

**A. Pulling the thread from English.** The dominant one early on. *"What's the
Spanish for 'to have'?"* → `tener` → and then, immediately, *"so what does it
do in the past? the future?"* The English is the entry; the grid is the goal.

**B. Checking a form met in the wild.** The later one. A form is seen or heard
— `tuvo`, `tendría` — and the question is *"which verb is that, and which
tense?"* The Spanish is the entry; the answer is a position in the grid.

Both resolve to the same place because of how Spanish works: **conjugation
always goes back to the infinitive.** *To have* → `tener`, and everything
hangs off that. The infinitive is the index key for the whole product.

## 3. Why the current app fails this

It was built around a different job — *read and hear 2,000 sentences in
frequency order* — and it does that well. It does **not** do the job above.

| | |
|---|---|
| Conjugation cells with an example sentence | **14.4%** (923 of 6,399) |
| Slots with **no** example at all | future, imperfect, subjunctive, gerund, *voy a*, negative command, tú-present |
| Tenses with more than one person | **the present only.** Everything else is `yo` |
| Search matches conjugated forms | **no** — so direction B fails at the first step |

So: you can reach a verb, but you cannot see it behave; and the one place a
form appears, it appears without a sentence, which is where the ambiguity
actually bites.

## 4. What "good" means

Measurable, so we can tell whether a design succeeded:

1. **Reaching the grid costs one tap after typing.** Type a few letters of
   either language, tap the verb, see the grid. No language chooser, no tab
   to find first.
2. **A partial word is enough.** Three or four characters surfaces the
   intended verb for the verbs a learner actually meets.
3. **Every tense shown carries a sentence.** A tense with a form but no
   example is a failed row — that is the complaint that started this.
4. **The default view does not overwhelm.** A beginner sees a restricted set
   of tenses on arrival.
5. **Extending is one tap and does not navigate.** If the tense you want
   isn't shown, you get it without leaving the screen or opening a menu.
6. **Direction B works.** Typing a conjugated form finds its verb and shows
   which cell it is.
7. **It survives a phone.** Usable one-handed at ~390px, without the main
   content scrolling sideways.

## 5. Scope

**In scope**
- Finding a verb from English or Spanish, including from a conjugated form.
- Seeing one verb's tenses together, with an example for each.
- Controlling how much of the grid is shown.

**Out of scope**
- Replacing Listen, Recall, Wander, Deck or Basics. They serve a different
  job and stay as they are.
- Becoming a dictionary: meaning stays a one-line gloss.
- Grammar teaching: the app shows behaviour, it does not explain rules.
- Non-verbs. The Basics tables already cover those.

## 6. Assumptions I need confirmed

These are my reading of what you said, not established fact. **Each one
changes the design if it's wrong.**

1. **The grid is the destination, not the sentence list.** Arriving at a verb
   should land on its conjugation grid, not on the existing cards.
2. **One example per tense is enough** — not one per person. Five sentences
   per tense is noise; one that shows the tense in use is the need.
3. **Seeing beats drilling here.** This flow is for looking something up and
   understanding it, not for practising it. Practice already exists elsewhere.
4. **Search becomes the front door.** Today the app opens on Listen. This job
   implies opening on, or one tap from, a search field.
5. **Paraguayan register throughout**, as everywhere else: voseo first, with
   tú available but secondary.

## 7. Known costs, so the goal is agreed with eyes open

Not a solution, but the goal implies these, and they're large enough that you
should agree the goal knowing them:

- **~633 example sentences** to write for the top 100 verbs (down from ~1,000,
  because existing corpus sentences cover 367 of those cells).
- **The conjugation engine must learn five more tenses across all persons.**
  Preterite is genuinely hard — irregular stems — and it's the one most wanted.
- **The audio pack is keyed to the current 16 slots.** Changing the grid
  invalidates its seek index and needs a rebuild: ~1 hour and ~135 MB of git
  that can't be reclaimed without another squash.

## 8. Work already done, out of sequence

Flagged for honesty. This session ran ahead of the process before it was
agreed:

- `UX-MODEL.md` and `UX-STORIES.md` — analysis and journeys. Useful input,
  but they presuppose a solution shape that stage 2 should be free to reject.
- `wireframe/verb-grid.html` — an **interactive** wireframe. That is stage 3
  work produced before stage 2.
- `data/examples.tsv` — 64 sentences written into the corpus. That is stage 4
  output. **Treat it as a spike, not production**, until the cycle reaches it.

None of it should constrain the wireframes. If stage 2 picks a direction that
makes them wrong, they get thrown away.

---

## Approval

Approve this and I'll produce **3–4 low-fidelity static wireframes** exploring
genuinely different approaches to §2, for you to choose from.
