"""Write validation/grid-top<N>.tsv: the grid in the shape a human checks.

forms.tsv is long and canonical; this is the same data pivoted wide - one row
per verb and tense, persons across, the example beside them - so the model can
be read and corrected in a spreadsheet.
"""
import csv, os, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'lib'))
from make_forms import TENSES, SPLIT                             # noqa: E402

COLS = [('1s', 'yo'), ('2s-vos', 'vos'), ('2s-tu', 'tú'),
        ('3s', 'él/ella/ud'), ('1p', 'nosotros'), ('3p', 'uds/ellos')]


def main(n=100):
    forms = collections.defaultdict(dict)
    rank = {}
    with open(os.path.join(ROOT, 'data', 'forms.tsv'), encoding='utf-8') as fh:
        for r in csv.DictReader(fh, delimiter='\t'):
            forms[r['verb']][(r['tense'], r['person'])] = r['form']
            rank[r['verb']] = int(r['rank'])
    ex = {}
    with open(os.path.join(ROOT, 'data', 'examples.tsv'), encoding='utf-8') as fh:
        for r in csv.DictReader(fh, delimiter='\t'):
            ex[(r['verb'], r['tense'])] = r
    top = [v for v, _ in sorted(rank.items(), key=lambda kv: kv[1])[:n]]
    out = []
    for v in top:
        f = forms[v]
        for tid, tlabel, _ in TENSES:
            cells = []
            for k, _ in COLS:
                if tid in ('ger', 'part'):
                    cells.append(f.get((tid, '-'), '') if k == '1s' else '')
                elif tid in SPLIT:
                    cells.append(f.get((tid, k), ''))
                else:
                    kk = '2s' if k in ('2s-vos', '2s-tu') else k
                    cells.append(f.get((tid, kk), ''))
            if not any(cells):
                continue
            e = ex.get((v, tid))
            out.append([rank[v], v, tlabel] + cells +
                       [e['es'] if e else '', e['en'] if e else '',
                        '' if e else 'NEEDS EXAMPLE', e['source'] if e else ''])
    os.makedirs(os.path.join(ROOT, 'validation'), exist_ok=True)
    path = os.path.join(ROOT, 'validation', f'grid-top{n}.tsv')
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['rank', 'verb', 'tense'] + [c[1] for c in COLS] +
                   ['example_es', 'example_en', 'todo', 'example_source'])
        w.writerows(out)
    need = sum(1 for r in out if r[-2] == 'NEEDS EXAMPLE')
    print(f'{path}: {len(out)} rows, {len(top)} verbs')
    print(f'   with an example: {len(out)-need}   needing one: {need}')


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
