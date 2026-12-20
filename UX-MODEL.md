# The verb grid: data model

Working document. Nothing built yet.

## 1. What is actually wrong today

| | |
|---|---|
| Conjugation cells | 6,399 (400 verbs × 16 slots) |
| Cells with an example sentence | **923 (14.4%)** |
| Slots with **zero** examples | fut-1s, imp-1s, subj-1s, ger, going-1s, cmd-vos-neg, pres-2s-tu |
| Slots with one | cond-1s |

And the grid is ragged: **the present has all six persons, every other tense has only `yo`.** "Vos, preterite" is not a question the data can answer.

The engine has the same hole. `forms()` computes six persons for the present and exactly one for everything else.

## 2. The dimensions

Three navigational axes, one payload:

1. **Verb** — 400 with tables, 1,919 in the corpus
2. **Tense/mood** — 10
3. **Person** — 6

The **example sentence is the payload of a cell, not an axis.** That is why it felt like a different kind of thing. It becomes a shallow fourth axis only if a cell may hold more than one example.

Level (A1/A2/B1), scene, drill family, audio and pronunciation are **attributes and filters**, not dimensions.

## 3. The grid is not 6 × 10

`vos` and `tú` differ **only in the present and the imperative**. Everywhere else they are the same word:

| tense | vos | tú |
|---|---|---|
| present | ten**és** | t**ie**nes |
| imperative | ten**é** | t**e**n |
| preterite | tuviste | tuviste |
| imperfect | tenías | tenías |
| future | tendrás | tendrás |
| subjunctive | tengas | tengas |

So the person axis is **6 wide in two tenses and 5 wide in the rest**, and the UI can merge the column to `vos / tú` outside those two. That is one fewer column to fit on a phone for 80% of the table.

Cells per verb:

| block | persons | cells |
|---|---|---|
| present | 6 | 6 |
| imperative (no yo) | 5 | 5 |
| preterite, imperfect, perfect, future, conditional, subjunctive | 5 each | 30 |
| *voy a* + infinitive | 5 | 5 |
| gerund, participle, infinitive | — | 3 |
| **total** | | **49** |

**400 verbs × 49 ≈ 19,600 cells.**

## 4. The decision this forces

19,600 cells cannot each have a hand-written example. 6,399 cells already can't — 86% are empty after a year of work.

So **the example attaches to (verb, tense), not to (verb, tense, person)**: one sentence per row, showing that tense in use, in whichever person reads most naturally. That is **400 × 10 = ~4,000 examples**, of which ~900 exist.

This is the real cost of the whole redesign: **~3,100 example sentences.** Everything else is generated.

## 5. Schema

Two tables, replacing the flat 16-slot `conjugations.tsv`.

**`forms.tsv`** — generated, never hand-edited

```
verb     tense     person    form          pron
tener    pres      1s        tengo         TEN-goh
tener    pres      2s-vos    tenés         teh-NES
tener    pres      2s-tu     tienes        tee-EH-nes
tener    pres      3s        tiene         tee-EH-neh
tener    pres      1p        tenemos       teh-NEH-mos
tener    pres      3p        tienen        tee-EH-nen
tener    pret      1s        tuve          TOO-beh
tener    pret      2s        tuviste       too-BIS-teh
...
tener    ger       -         teniendo      teh-nee-EN-doh
```

`person` is `-` for non-finite forms, and `2s` (not `2s-vos`/`2s-tu`) wherever the two collapse. That collapse is data, not a UI trick — it is what makes the table honest.

**`examples.tsv`** — hand-written, the expensive part

```
verb     tense    person    es                              en
tener    pres     1s        Tengo que irme, ya es tarde.    I have to go, it's late.
tener    pret     1s        Ayer tuve un problema.          Yesterday I had a problem.
tener    fut      1s        Tendré que esperar.             I'll have to wait.
tener    subj     1s        Espero que tengas razón.        I hope you're right.
```

`person` records which person the sentence happens to use, so the UI can highlight the matching cell. One row per (verb, tense) is the target; more than one is allowed and becomes the shallow fourth axis.

## 6. Sample: the whole of `tener`

What one verb looks like under this model. Forms marked ✓ are what the engine already produces; the rest it would need to be taught.

| tense | yo | vos / tú | él, ella, usted | nosotros | ustedes, ellos | example |
|---|---|---|---|---|---|---|
| **present** | tengo ✓ | tenés ✓ / tienes ✓ | tiene ✓ | tenemos ✓ | tienen ✓ | Tengo que irme, ya es tarde. |
| **preterite** | tuve ✓ | tuviste | tuvo | tuvimos | tuvieron | Ayer tuve un problema con la moto. |
| **imperfect** | tenía ✓ | tenías | tenía | teníamos | tenían | Antes tenía otro teléfono. |
| **perfect** | he tenido ✓ | has tenido | ha tenido | hemos tenido | han tenido | Nunca he tenido dengue, por suerte. |
| **future** | tendré ✓ | tendrás | tendrá | tendremos | tendrán | *missing* |
| **conditional** | tendría ✓ | tendrías | tendría | tendríamos | tendrían | *missing* |
| **subjunctive** | tenga ✓ | tengas | tenga | tengamos | tengan | *missing* |
| **imperative** | — | tené ✓ / ten | tenga | tengamos | tengan | Tené cuidado con el perro. |
| **voy a** | voy a tener ✓ | vas a tener | va a tener | vamos a tener | van a tener | *missing* |
| **non-finite** | teniendo ✓ · tenido ✓ · tener | | | | | *missing* |

Five of ten rows have no example. That is the pattern across all 400 verbs.

## 7. What the engine needs

| tense | all persons from what exists | difficulty |
|---|---|---|
| imperfect | regular for all but ser/ir/ver | trivial |
| future, conditional | `future_stem()` + regular endings | trivial |
| perfect | `participle()` + haber | trivial |
| subjunctive | regular from the 1s stem | easy |
| imperative | partly from subjunctive | easy |
| **preterite** | irregular stems (tuve, hice, fui, dije…) | **the real work** |

Preterite is both the hardest to generate and the one a learner reaches for most.
