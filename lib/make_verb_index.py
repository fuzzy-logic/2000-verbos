"""Build validation/verbs-by-sense.tsv - the verb index of the core data model.

One row per verb SENSE, which is the row unit the user chose after reading
validation/sample-A-per-sense.tsv against sample-B-per-verb.tsv.

The corpus files carry an entry string that is not always a bare infinitive:

    pertenecer a            verb + particle
    picar (cocina)          verb + a sense qualifier, meant for the reader
    encontrarse con         reflexive verb + particle
    dar de baja             a fixed phrase

This splits that string into the parts that mean different things, because
only ONE of them conjugates. `conjugates_as` is the bare infinitive the
engine should be handed; everything else travels alongside the form rather
than through it. forms.tsv currently gets this wrong in two ways, which the
`issue` column records:

  reflexive_pronoun_missing   398 verbs. ponerse yo is "me pongo", not
                              "pongo". The pronoun is part of the form.
  qualifier_conjugated        76 verbs. picar (cocina) yo came out as
                              "pico (cocina)". The qualifier is an editorial
                              note about which sense is meant; it is not
                              Spanish and must not be glued to the form.
"""
import csv
import glob
import re
import collections
import sys

sys.path.insert(0, 'lib')   # -I drops the script's own directory from the path
import pron

OUT = 'validation/verbs-by-sense.tsv'

# The reflexive pronoun that precedes the form, by person.
REFLEXIVE_PRONOUN = {'1s': 'me', '2s': 'te', '3s': 'se',
                     '1p': 'nos', '3p': 'se'}

INFINITIVE = re.compile(r'^[a-záéíóúñü]+(?:ar|er|ir|ír)(se)?$')


def split_entry(entry):
    """-> (conjugates_as, complement, qualifier, reflexive)"""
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


def load_corpus():
    rows = []
    for f in sorted(glob.glob('data/verbs_*.tsv')):
        with open(f, newline='', encoding='utf-8') as fh:
            rows += list(csv.DictReader(fh, delimiter='\t'))
    rows.sort(key=lambda r: int(r['rank']))
    return rows


def main():
    rows = load_corpus()

    # Sense ids are assigned in rank order, so the commonest sense is 1.
    count = collections.Counter(r['verb_es'] for r in rows)
    seen = collections.Counter()

    with open(OUT, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow([
            'sense_key', 'rank', 'entry', 'conjugates_as', 'complement',
            'qualifier', 'reflexive', 'sense_id', 'sense_count', 'sense_en',
            'corpus_sentence_es', 'corpus_sentence_pron', 'corpus_sentence_en',
            'issue', 'needs_review',
        ])
        for r in rows:
            entry = r['verb_es']
            seen[entry] += 1
            sid = seen[entry]
            n = count[entry]

            conj, comp, qual, refl = split_entry(entry)

            issues = []
            if refl:
                issues.append('reflexive_pronoun_missing')
            if qual:
                issues.append('qualifier_conjugated')
            if comp and not re.fullmatch(r'(a|con|de|en|por|para|ante|sobre)',
                                         comp):
                issues.append('fixed_phrase')

            w.writerow([
                f'{entry}#{sid}', r['rank'], entry, conj, comp, qual,
                'y' if refl else '', sid, n, r['verb_en'],
                r['sentence_es'], pron.sentence(r['sentence_es']),
                r['sentence_en'],
                ';'.join(issues), 'y' if n > 1 else '',
            ])

    # A short report, so the numbers in the commit message are measured.
    with open(OUT, newline='', encoding='utf-8') as fh:
        out = list(csv.DictReader(fh, delimiter='\t'))
    print(f'{OUT}: {len(out)} sense rows, '
          f'{len({r["entry"] for r in out})} distinct entries, '
          f'{len({r["conjugates_as"] for r in out})} distinct infinitives')
    tally = collections.Counter()
    for r in out:
        for i in filter(None, r['issue'].split(';')):
            tally[i] += 1
    for k, v in tally.most_common():
        print(f'  {k:<28} {v} sense rows')
    print(f'  needs_review (multi-sense)   '
          f'{sum(1 for r in out if r["needs_review"])} sense rows over '
          f'{len({r["entry"] for r in out if r["needs_review"]})} verbs')


if __name__ == '__main__':
    main()
