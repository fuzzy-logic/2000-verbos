"""Generate data/forms.tsv: every verb, every tense, every person.

One canonical tense vocabulary, defined here and nowhere else. examples.tsv
must use the same ids, which lib/check_grid.py enforces - the files were
briefly out of step ("imp" against "imperf") and a written example silently
read as missing.
"""
import csv, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'lib'))
from conjugate import paradigm                                   # noqa: E402
from pron import say                                             # noqa: E402

# id, label, and whether vos and tú are different words in it
TENSES = [
    ('pres',   'present',     True),
    ('imper',  'imperative',  True),
    ('going',  'voy a + inf', False),
    ('pret',   'preterite',   False),
    ('imperf', 'imperfect',   False),
    ('perf',   'perfect',     False),
    ('fut',    'future',      False),
    ('cond',   'conditional', False),
    ('subj',   'subjunctive', False),
    ('ger',    'gerund',      False),
    ('part',   'participle',  False),
]
TENSE_IDS = [t[0] for t in TENSES]
SPLIT = {t[0] for t in TENSES if t[2]}          # vos/tú differ only in these two
PERSONS = ['1s', '2s', '3s', '1p', '3p']
LABEL = {'1s': 'yo', '2s': 'vos / tú', '2s-vos': 'vos', '2s-tu': 'tú',
         '3s': 'él, ella, usted', '1p': 'nosotros', '3p': 'ustedes, ellos',
         '-': '—'}
HABER = {'1s': 'he', '2s': 'has', '3s': 'ha', '1p': 'hemos', '3p': 'han'}
VOY = {'1s': 'voy', '2s': 'vas', '3s': 'va', '1p': 'vamos', '3p': 'van'}


def verbs():
    """-> {entry: best rank}, read from the seed.

    A verb's rank is the lowest of its senses', so quedar ranks 18 rather
    than 384. setdefault over a rank-sorted read gives that.
    """
    out = {}
    seed = os.path.join(ROOT, 'data', 'verbs-by-sense.tsv')
    with open(seed, encoding='utf-8') as fh:
        rows = sorted(csv.DictReader(fh, delimiter='\t'),
                      key=lambda r: int(r['rank']))
    for r in rows:
        out.setdefault(r['entry'].strip(), int(r['rank']))
    return out


def cells(verb):
    """-> list of (tense, person, form) for one verb."""
    p = paradigm(verb)
    inf = verb
    out = []
    for t in ('pres', 'pret', 'imperf', 'fut', 'cond', 'subj'):
        for k in PERSONS:
            if t == 'pres' and k == '2s':
                for sub, key in (('2s-vos', 'pres-2s'), ('2s-tu', 'pres-2s-tu')):
                    f = p.get(key)
                    if f:
                        out.append((t, sub, f))
                continue
            f = p.get(f'{t}-{k}')
            if f:
                out.append((t, k, f))
    # the imperative keeps the vos/tu split; yo has none
    for key, k in (('cmd-vos', '2s-vos'), ('cmd-tu', '2s-tu'),
                   ('cmd-ud', '3s'), ('cmd-uds', '3p')):
        f = p.get(key)
        if f:
            out.append(('imper', k, f))
    # periphrastic and perfect are built, not stored in the paradigm
    part = p.get('part')
    for k in PERSONS:
        out.append(('going', k, f'{VOY[k]} a {inf}'))
        if part:
            out.append(('perf', k, f'{HABER[k]} {part}'))
    for t, key in (('ger', 'ger'), ('part', 'part')):
        f = p.get(key)
        if f:
            out.append((t, '-', f))
    return out


def main():
    vs = verbs()
    rows = []
    for v, rank in sorted(vs.items(), key=lambda kv: kv[1]):
        for t, k, f in cells(v):
            rows.append([v, rank, t, k, LABEL.get(k, k), f, say(f)])
    path = os.path.join(ROOT, 'data', 'forms.tsv')
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['verb', 'rank', 'tense', 'person', 'person_label', 'form', 'pron'])
        w.writerows(rows)
    print(f'{len(rows)} rows for {len(vs)} verbs -> data/forms.tsv '
          f'({os.path.getsize(path)/1e6:.1f} MB, {len(rows)/len(vs):.0f} cells per verb)')


if __name__ == '__main__':
    main()
