"""One-time import: data/verbs_*.tsv -> data/verbs-by-sense.tsv.

The sense sheet is the SEED. Once it exists it is hand-owned, and nothing
regenerates it - that is the whole point of it being a seed, and this script
refuses to overwrite an existing one without --force.

Read lib/check_verb_index.py next: it is the gate that proves the seed still
reproduces the corpus files exactly, so a hand edit that loses a column is
loud rather than silent.

`sense_id` is assigned here ONCE, in rank order, and is a stored value from
then on. It is never recomputed. Merging a sense later deletes that row and
leaves its siblings' ids alone, so a key like deber#3 keeps meaning what it
meant.
"""
import csv
import glob
import os
import re
import sys
import collections

sys.path.insert(0, 'lib')   # -I drops the script's own directory from the path
import pron

SEED = 'data/verbs-by-sense.tsv'

COLUMNS = [
    'sense_key', 'rank', 'entry', 'conjugates_as', 'complement', 'qualifier',
    'reflexive', 'sense_id', 'sense_en',
    'sentence_es', 'sentence_pron', 'sentence_en', 'note',
    'form', 'verb_token', 'topic',
    'source_file', 'issue', 'needs_review',
]

# These come straight from the corpus row and must survive the round trip
# untouched. `note` holds 320 hand-written remarks; losing it silently is
# the exact failure check_extra.py once caused.
PASSTHROUGH = {'note': 'note', 'form': 'form',
               'verb_token': 'verb_token', 'topic': 'topic'}

INFINITIVE = re.compile(r'^[a-záéíóúñü]+(?:ar|er|ir|ír)(se)?$')
PARTICLE = re.compile(r'(a|con|de|en|por|para|ante|sobre)')


def split_entry(entry):
    """-> (conjugates_as, complement, qualifier, reflexive)

    Only ONE part of an entry string conjugates. `picar (cocina)` conjugates
    as picar; the parenthesis is an editorial note saying which sense is
    meant and is not Spanish. `pertenecer a` conjugates as pertenecer and
    carries `a` alongside. `ponerse` conjugates as poner and takes a
    reflexive pronoun in front of every form.
    """
    qualifier = ''
    m = re.search(r'\s*\(([^)]*)\)\s*$', entry)
    if m:
        qualifier = m.group(1)
        entry = entry[:m.start()].strip()

    head, _, rest = entry.partition(' ')
    complement = rest.strip()

    reflexive = bool(INFINITIVE.match(head) and head.endswith('se'))
    conjugates_as = head[:-2] if reflexive else head
    return conjugates_as, complement, qualifier, reflexive


def issues_for(reflexive, qualifier, complement):
    out = []
    if reflexive:
        out.append('reflexive_pronoun_missing')
    if qualifier:
        out.append('qualifier_conjugated')
    if complement and not PARTICLE.fullmatch(complement):
        out.append('fixed_phrase')
    return out


def corpus_rows():
    """Rows in the ORDER build.py has always seen them, which is the glob
    order of the file names, not rank order: sorted() puts verbs_1001-1200
    ahead of verbs_101-250. corpus.py picks a multi-sense verb's base row by
    first-seen, so that order is load-bearing for five verbs today and would
    silently move an extra sentence's key if it changed. source_file keeps
    it reproducible from the seed.
    """
    rows = []
    for f in sorted(glob.glob('data/verbs_*.tsv')):
        name = os.path.basename(f)
        with open(f, newline='', encoding='utf-8') as fh:
            for i, r in enumerate(csv.DictReader(fh, delimiter='\t')):
                r['_file'], r['_pos'] = name, i
                rows.append(r)
    return rows


def build():
    rows = corpus_rows()
    seen = collections.Counter()
    out = []
    for r in rows:
        entry = r['verb_es']
        seen[entry] += 1
        sid = seen[entry]
        conj, comp, qual, refl = split_entry(entry)
        rec = {
            'sense_key': f'{entry}#{sid}',
            'rank': r['rank'],
            'entry': entry,
            'conjugates_as': conj,
            'complement': comp,
            'qualifier': qual,
            'reflexive': 'y' if refl else '',
            'sense_id': sid,
            'sense_en': r['verb_en'],
            'sentence_es': r['sentence_es'],
            'sentence_pron': pron.sentence(r['sentence_es']),
            'sentence_en': r['sentence_en'],
            'issue': ';'.join(issues_for(refl, qual, comp)),
            'needs_review': 'y' if sum(
                1 for x in rows if x['verb_es'] == entry) > 1 else '',
        }
        rec['source_file'] = r['_file']
        for dst, src in PASSTHROUGH.items():
            rec[dst] = r.get(src, '')
        out.append(rec)
    return out


def main():
    force = '--force' in sys.argv
    if os.path.exists(SEED) and not force:
        sys.exit(f'{SEED} already exists and is hand-owned. This importer '
                 f'runs once. Pass --force only to rebuild it from the corpus '
                 f'files, which DISCARDS every hand edit made to the seed.')

    out = build()
    with open(SEED, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, COLUMNS, delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(out)

    print(f'{SEED}: {len(out)} sense rows, '
          f'{len({r["entry"] for r in out})} entries, '
          f'{len({r["conjugates_as"] for r in out})} infinitives')
    tally = collections.Counter()
    for r in out:
        for i in filter(None, r['issue'].split(';')):
            tally[i] += 1
    for k, v in tally.most_common():
        print(f'  {k:<28} {v}')
    print(f'  notes carried through         '
          f'{sum(1 for r in out if r["note"].strip())}')


if __name__ == '__main__':
    main()
