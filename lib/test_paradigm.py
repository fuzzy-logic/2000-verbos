"""Checks for the full paradigm. Run: python3 lib/test_paradigm.py

conjugate.paradigm() produces every tense across every person - the grid the
verb screen is built on. forms() only ever exposed sixteen slots of it, so
most of this went unchecked for a year, and two verbs shipped a wrong
subjunctive the whole time ("hazca" for hacer, "dizca" for decir).

The subjunctive block below is the one that caught it. Two rules fight:

  - a stem change does NOT survive into nosotros, because the stress moves
    to the ending: pienso -> pensemos, vuelvo -> volvamos, duermo -> durmamos
  - a stem from the irregular table is not a stem change and MUST survive:
    tengo -> tengamos, hago -> hagamos, salgo -> salgamos

Getting one right while getting the other wrong is the easy failure, so both
sides are listed here.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conjugate import paradigm  # noqa: E402

P5 = ['1s', '2s', '3s', '1p', '3p']

# verb -> tense -> [1s, 2s, 3s, 1p, 3p]. Hand-written from the forms a
# Paraguayan speaker would use, not generated from the engine.
CASES = {
    'hablar': {
        'pres':   ['hablo', 'hablás', 'habla', 'hablamos', 'hablan'],
        'pret':   ['hablé', 'hablaste', 'habló', 'hablamos', 'hablaron'],
        'imperf': ['hablaba', 'hablabas', 'hablaba', 'hablábamos', 'hablaban'],
        'fut':    ['hablaré', 'hablarás', 'hablará', 'hablaremos', 'hablarán'],
        'cond':   ['hablaría', 'hablarías', 'hablaría', 'hablaríamos', 'hablarían'],
        'subj':   ['hable', 'hables', 'hable', 'hablemos', 'hablen'],
    },
    # irregular yo stem: survives into nosotros
    'tener': {
        'pres':   ['tengo', 'tenés', 'tiene', 'tenemos', 'tienen'],
        'pret':   ['tuve', 'tuviste', 'tuvo', 'tuvimos', 'tuvieron'],
        'imperf': ['tenía', 'tenías', 'tenía', 'teníamos', 'tenían'],
        'fut':    ['tendré', 'tendrás', 'tendrá', 'tendremos', 'tendrán'],
        'cond':   ['tendría', 'tendrías', 'tendría', 'tendríamos', 'tendrían'],
        'subj':   ['tenga', 'tengas', 'tenga', 'tengamos', 'tengan'],
    },
    'hacer': {
        'pres':   ['hago', 'hacés', 'hace', 'hacemos', 'hacen'],
        'pret':   ['hice', 'hiciste', 'hizo', 'hicimos', 'hicieron'],
        'subj':   ['haga', 'hagas', 'haga', 'hagamos', 'hagan'],
    },
    'decir': {
        'pres':   ['digo', 'decís', 'dice', 'decimos', 'dicen'],
        'pret':   ['dije', 'dijiste', 'dijo', 'dijimos', 'dijeron'],
        'subj':   ['diga', 'digas', 'diga', 'digamos', 'digan'],
    },
    'salir': {
        'subj':   ['salga', 'salgas', 'salga', 'salgamos', 'salgan'],
        'fut':    ['saldré', 'saldrás', 'saldrá', 'saldremos', 'saldrán'],
    },
    'poner': {'subj': ['ponga', 'pongas', 'ponga', 'pongamos', 'pongan']},
    'venir': {'subj': ['venga', 'vengas', 'venga', 'vengamos', 'vengan']},
    # stem change: does NOT survive into nosotros
    'pensar': {'subj': ['piense', 'pienses', 'piense', 'pensemos', 'piensen']},
    'volver': {'subj': ['vuelva', 'vuelvas', 'vuelva', 'volvamos', 'vuelvan']},
    'dormir': {
        'pret':   ['dormí', 'dormiste', 'durmió', 'dormimos', 'durmieron'],
        'subj':   ['duerma', 'duermas', 'duerma', 'durmamos', 'duerman'],
    },
    'pedir': {
        'pret':   ['pedí', 'pediste', 'pidió', 'pedimos', 'pidieron'],
        'subj':   ['pida', 'pidas', 'pida', 'pidamos', 'pidan'],
    },
    # the -cer/-cir rule, which must still apply where it genuinely belongs
    'conocer':  {'subj': ['conozca', 'conozcas', 'conozca', 'conozcamos', 'conozcan']},
    'traducir': {'subj': ['traduzca', 'traduzcas', 'traduzca', 'traduzcamos', 'traduzcan']},
    # -ar orthography before an e ending
    'sacar': {'subj': ['saque', 'saques', 'saque', 'saquemos', 'saquen']},
    'pagar': {'subj': ['pague', 'pagues', 'pague', 'paguemos', 'paguen']},
    'cruzar': {'subj': ['cruce', 'cruces', 'cruce', 'crucemos', 'crucen']},
    'coger': {'subj': ['coja', 'cojas', 'coja', 'cojamos', 'cojan']},
    # wholly irregular
    'ser': {
        'pres':   ['soy', 'sos', 'es', 'somos', 'son'],
        'pret':   ['fui', 'fuiste', 'fue', 'fuimos', 'fueron'],
        'imperf': ['era', 'eras', 'era', 'éramos', 'eran'],
        'subj':   ['sea', 'seas', 'sea', 'seamos', 'sean'],
    },
    'ir': {
        'pres':   ['voy', 'vas', 'va', 'vamos', 'van'],
        'pret':   ['fui', 'fuiste', 'fue', 'fuimos', 'fueron'],
        'imperf': ['iba', 'ibas', 'iba', 'íbamos', 'iban'],
        'subj':   ['vaya', 'vayas', 'vaya', 'vayamos', 'vayan'],
    },
    'ver': {'imperf': ['veía', 'veías', 'veía', 'veíamos', 'veían']},
    'construir': {
        'pret': ['construí', 'construiste', 'construyó', 'construimos', 'construyeron'],
        'subj': ['construya', 'construyas', 'construya', 'construyamos', 'construyan'],
    },
}


def cases():
    bad = n = 0
    for verb, tenses in CASES.items():
        p = paradigm(verb)
        for tense, want in tenses.items():
            got = [p.get(f'{tense}-{k}') for k in P5]
            n += 1
            if got != want:
                bad += 1
                print(f'  {verb} {tense}')
                for k, g, w in zip(P5, got, want):
                    if g != w:
                        print(f'      {k:3s} want {w!r}, got {g!r}')
    return bad, n


def completeness():
    """Every verb in the corpus must produce a full grid, with no empty cell
    and no form that still carries a placeholder."""
    import csv
    import glob
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    verbs = set()
    for path in glob.glob(os.path.join(root, 'data', 'verbs_*.tsv')):
        with open(path, encoding='utf-8') as fh:
            for r in csv.DictReader(fh, delimiter='\t'):
                verbs.add(r['verb_es'].strip())
    # haber is an auxiliary and an impersonal (hay, hubo). Nobody commands
    # anyone to haber, so an empty imperative is the right answer, not a gap.
    NO_IMPERATIVE = {'haber'}
    finite = [f'{t}-{k}' for t in ('pres', 'pret', 'imperf', 'fut', 'cond', 'subj')
              for k in P5] + ['ger', 'part']
    bad = 0
    for v in sorted(verbs):
        try:
            p = paradigm(v)
        except Exception as e:                                   # noqa: BLE001
            print(f'  {v}: raised {e}')
            bad += 1
            continue
        need = finite + ([] if v in NO_IMPERATIVE else ['cmd-vos'])
        missing = [s for s in need if not (p.get(s) or '').strip()]
        if missing:
            print(f'  {v}: missing {missing[:6]}')
            bad += 1
    return bad, len(verbs)


if __name__ == '__main__':
    total = 0
    for name, fn in (('hand-checked paradigms', cases),
                     ('every corpus verb makes a full grid', completeness)):
        b, n = fn()
        total += b
        print(f'{"FAIL" if b else "ok  "}  {name}: {n - b}/{n}')
    sys.exit(1 if total else 0)
