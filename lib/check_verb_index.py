"""Gate: the seed must still reproduce the corpus files, and keep its keys.

data/verbs-by-sense.tsv is hand-owned and drives the build. Two ways that
can go wrong quietly, and this makes both loud:

1. A hand edit, or a generator run by someone who forgot the seed is source,
   drops a column. check_extra.py once did exactly that to
   sentences_extra.tsv and deleted 52 decisions while every gate passed.
   So: rebuild the content of every data/verbs_*.tsv from the seed and
   compare field by field.

2. A sense key is reused or duplicated. sense_id is FROZEN - assigned once
   by import_verb_index.py and hand-owned after that - so merging a sense
   leaves a gap in the numbering by design. A gap is fine. A repeat is not,
   because two rows would then claim the same key and whatever points at it
   (a sentence, a clip, a classification row) silently picks one.

Run from build.py. Exits non-zero with the offending row on any mismatch.
"""
import csv
import glob
import os
import sys
import collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = os.path.join(ROOT, 'data', 'verbs-by-sense.tsv')

# seed column -> corpus column. Everything the corpus files hold must appear
# on the left, or the seed is not a seed.
TO_CORPUS = {
    'rank': 'rank',
    'entry': 'verb_es',
    'sense_en': 'verb_en',
    'sentence_es': 'sentence_es',
    'sentence_en': 'sentence_en',
    'note': 'note',
    'topic': 'topic',
    'form': 'form',
    'verb_token': 'verb_token',
}


def load_seed(path=SEED):
    with open(path, newline='', encoding='utf-8') as fh:
        rows = list(csv.DictReader(fh, delimiter='\t'))
    if not rows:
        sys.exit('verbs-by-sense.tsv is empty')
    return rows


def check_keys(rows):
    seen = {}
    for i, r in enumerate(rows, start=2):
        k = r['sense_key']
        if not k.strip():
            sys.exit(f'verbs-by-sense.tsv:{i}: empty sense_key')
        if k in seen:
            sys.exit(f'verbs-by-sense.tsv:{i}: duplicate sense_key {k!r} '
                     f'(already on line {seen[k]}). sense_id is frozen, so a '
                     f'gap in the numbering is fine but a repeat is not.')
        seen[k] = i
        want = f"{r['entry']}#{r['sense_id']}"
        if k != want:
            sys.exit(f'verbs-by-sense.tsv:{i}: sense_key {k!r} does not match '
                     f'entry and sense_id ({want!r})')

    ranks = collections.Counter(r['rank'] for r in rows)
    dup = [k for k, n in ranks.items() if n > 1]
    if dup:
        sys.exit(f'verbs-by-sense.tsv: duplicate ranks {sorted(dup)[:5]}')
    return len(seen)


def check_round_trip(rows):
    """Every corpus row must be reconstructible from the seed, exactly."""
    by_file = collections.defaultdict(list)
    for r in rows:
        by_file[r['source_file']].append(r)

    files = sorted(glob.glob(os.path.join(ROOT, 'data', 'verbs_*.tsv')))
    if not files:
        print('  (no data/verbs_*.tsv to compare against - seed stands alone)')
        return 0

    checked = 0
    for path in files:
        name = os.path.basename(path)
        with open(path, newline='', encoding='utf-8') as fh:
            original = list(csv.DictReader(fh, delimiter='\t'))
        rebuilt = by_file.get(name, [])

        if len(original) != len(rebuilt):
            sys.exit(f'{name}: {len(original)} rows on disk but {len(rebuilt)} '
                     f'in the seed')

        for i, (o, s) in enumerate(zip(original, rebuilt), start=2):
            for seed_col, corpus_col in TO_CORPUS.items():
                a = (s.get(seed_col) or '').strip()
                b = (o.get(corpus_col) or '').strip()
                if a != b:
                    sys.exit(f'{name}:{i}: {corpus_col} is {b!r} on disk but '
                             f'the seed says {a!r} (sense_key {s["sense_key"]})')
            checked += 1

        unknown = set(original[0].keys()) - set(TO_CORPUS.values())
        if unknown:
            sys.exit(f'{name}: column(s) {sorted(unknown)} exist on disk but '
                     f'the seed has nowhere to hold them, so the seed would '
                     f'lose them. Add them to verbs-by-sense.tsv first.')
    return checked


def main():
    rows = load_seed()
    keys = check_keys(rows)
    checked = check_round_trip(rows)
    print(f'ok    verb seed: {len(rows)} sense rows, {keys} unique keys, '
          f'{checked} rows round-trip to data/verbs_*.tsv')
    print(f'ok    carried: {sum(1 for r in rows if r["note"].strip())} notes, '
          f'{len({r["entry"] for r in rows})} entries, '
          f'{len({r["conjugates_as"] for r in rows})} infinitives')


if __name__ == '__main__':
    main()
