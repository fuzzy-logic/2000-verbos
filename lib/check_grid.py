"""Gate for the verb grid: data/forms.tsv and data/examples.tsv.

Run: python3 lib/check_grid.py

The check that matters is the shared vocabulary. These two files are written
by different means - one generated, one by hand - and nothing but this stops
them drifting apart. They did: forms said "imperf" while examples said "imp",
so a written example read as missing and the row showed a gap that was not
there. A mismatch is silent in every other gate.
"""
import csv, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'lib'))
from make_forms import TENSE_IDS, SPLIT                          # noqa: E402

F = os.path.join(ROOT, 'data', 'forms.tsv')
E = os.path.join(ROOT, 'data', 'examples.tsv')


def main():
    bad = 0
    forms = list(csv.DictReader(open(F, encoding='utf-8'), delimiter='\t'))
    ex = list(csv.DictReader(open(E, encoding='utf-8'), delimiter='\t'))

    verbs = {r['verb'] for r in forms}
    ftenses = {r['tense'] for r in forms}
    etenses = {r['tense'] for r in ex}

    unknown = sorted(ftenses - set(TENSE_IDS))
    if unknown:
        print(f'FAIL  forms.tsv uses tenses not in the vocabulary: {unknown}')
        bad += len(unknown)
    stray = sorted(etenses - set(TENSE_IDS))
    if stray:
        print(f'FAIL  examples.tsv uses tenses not in the vocabulary: {stray}')
        bad += len(stray)

    nov = sorted({r['verb'] for r in ex} - verbs)
    if nov:
        print(f'FAIL  {len(nov)} example(s) for verbs with no forms: {nov[:5]}')
        bad += len(nov)

    # an example must point at a tense the verb actually has
    have = {(r['verb'], r['tense']) for r in forms}
    orphan = [(r['verb'], r['tense']) for r in ex if (r['verb'], r['tense']) not in have]
    if orphan:
        print(f'FAIL  {len(orphan)} example(s) on a tense the verb does not have: {orphan[:5]}')
        bad += len(orphan)

    # one example per verb+tense at most
    seen, dupe = set(), []
    for r in ex:
        k = (r['verb'], r['tense'])
        if k in seen:
            dupe.append(k)
        seen.add(k)
    if dupe:
        print(f'FAIL  {len(dupe)} duplicate example rows: {dupe[:5]}')
        bad += len(dupe)

    # vos and tú are separate words only in the present and the imperative
    for r in forms:
        if r['person'] in ('2s-vos', '2s-tu') and r['tense'] not in SPLIT:
            print(f"FAIL  {r['verb']} {r['tense']}: vos/tú split outside {sorted(SPLIT)}")
            bad += 1
            break

    print(f'{"FAIL" if bad else "ok  "}  grid: {len(forms)} forms, {len(ex)} examples, '
          f'{len(verbs)} verbs, {len(ftenses)} tenses')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
