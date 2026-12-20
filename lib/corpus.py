"""The merged corpus: the 2000 ranked sentences plus the extra forms.

build.py and the audio builders must agree exactly on what the deck contains
and on the key of every sentence, so the merge lives here rather than in both.
"""
import csv
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(root=ROOT):
    """-> list of rows, sorted, each with a unique key `k`.

    A sentence's key is its rank for the 2000 originals and <rank>x<n> for an
    extra form, because the extra forms share their verb's rank. Progress
    marks and audio indexes are keyed on it.
    """
    rows, seen = [], {}
    name = 'verbs-by-sense.tsv'
    seed = os.path.join(root, 'data', name)

    # The seed is the source. Rows come back in the order the eleven
    # verbs_*.tsv files were globbed in, because `base` below is first-seen
    # and that order decides which sense an extra sentence hangs off. Five
    # verbs differ between glob order and rank order, so this is not
    # cosmetic. source_file carries the order through the seed.
    with open(seed, encoding='utf-8') as fh:
        src = list(csv.DictReader(fh, delimiter='\t'))
    src.sort(key=lambda r: (r.get('source_file', ''), int(r['rank'])))

    for i, r in enumerate(src, start=2):
        try:
            rank = int(r['rank'])
        except (KeyError, ValueError, TypeError):
            sys.exit(f'{name}:{i}: bad or missing rank')
        for col in ('entry', 'sense_en', 'sentence_es', 'sentence_en'):
            if not (r.get(col) or '').strip():
                sys.exit(f'{name}:{i}: empty {col}')
        if rank in seen:
            sys.exit(f'{name}:{i}: duplicate rank {rank} '
                     f'(already on line {seen[rank]})')
        seen[rank] = i
        rows.append({
            'r': rank, 'v': r['entry'].strip(), 've': r['sense_en'].strip(),
            's': r['sentence_es'].strip(), 't': r['sentence_en'].strip(),
            'n': (r.get('note') or '').strip(),
            'tp': (r.get('topic') or '').strip(),
            'f': (r.get('form') or '').strip(),
            'vt': (r.get('verb_token') or '').strip(),
            'sq': 0, 'k': str(rank),
        })

    # Extra forms inherit their verb's rank, topic and gloss, and sort directly
    # after it, so a verb and its other tenses are read together.
    xpath = os.path.join(root, 'data', 'sentences_extra.tsv')
    extra = 0
    if os.path.exists(xpath):
        # A verb's base sense is its LOWEST-RANKED one, which is the commonest
        # and the one a reader meets first. This used to be whichever sense
        # the eleven corpus files happened to yield first, and sorted() put
        # verbs_1001-1200 ahead of verbs_101-250, so importar, desatar,
        # juntar, rezar and reconciliarse each hung off a rare high-ranked
        # sense instead. An extra sentence inherits its base's rank and gloss
        # and is KEYED on that rank, so the first of those five to gain one
        # would have been filed under the wrong sense, silently.
        base = {}
        for r in sorted(rows, key=lambda x: x['r']):
            base.setdefault(r['v'], r)
        seq = {}
        with open(xpath, encoding='utf-8') as fh:
            for i, r in enumerate(csv.DictReader(fh, delimiter='\t'), start=2):
                verb = r['verb'].strip()
                b = base.get(verb)
                if not b:
                    sys.exit(f'sentences_extra.tsv:{i}: {verb!r} is not in the corpus')
                for col in ('form', 'sentence_es', 'sentence_en'):
                    if not (r.get(col) or '').strip():
                        sys.exit(f'sentences_extra.tsv:{i}: empty {col} for {verb}')
                seq[verb] = seq.get(verb, 0) + 1
                rows.append({
                    'r': b['r'], 'v': verb, 've': b['ve'],
                    's': r['sentence_es'].strip(), 't': r['sentence_en'].strip(),
                    'n': (r.get('note') or '').strip(),
                    # An extra inherits its verb's topic unless it names its
                    # own. Most should inherit: the column is for the sentence
                    # that wandered off, like tomar's "Tomé el colectivo
                    # equivocado" sitting under the verb's Ordering & eating.
                    'tp': (r.get('topic') or '').strip() or b['tp'],
                    'f': r['form'].strip(),
                    'vt': (r.get('verb_token') or '').strip(),
                    'sq': seq[verb], 'k': f"{b['r']}x{seq[verb]}",
                })
                extra += 1

    rows.sort(key=lambda x: (x['r'], x['sq']))

    # data/classification.tsv is the single owner of what a sentence is about.
    # It is hand-made, keyed by sentence key, and nothing generates or rewrites
    # it - the topic columns in the source files were lost once to a generator
    # that rebuilt a file from a fixed column list. `scene` is the one category
    # a sentence browses under; `tags` are everything else that is also true.
    cpath = os.path.join(root, 'data', 'classification.tsv')
    if os.path.exists(cpath):
        with open(cpath, encoding='utf-8') as fh:
            cls = {r['key']: r for r in csv.DictReader(fh, delimiter='\t')}
        for r in rows:
            c = cls.get(r['k'])
            if c:
                if (c.get('scene') or '').strip():
                    r['tp'] = c['scene'].strip()
                r['tg'] = [t for t in (c.get('tags') or '').split(',') if t.strip()]
            else:
                r['tg'] = []
    else:
        for r in rows:
            r['tg'] = []
    return rows, extra


def topics(root=ROOT):
    """-> ordered list of topic dicts from data/topics/_index.tsv."""
    path = os.path.join(root, 'data', 'topics', '_index.tsv')
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as fh:
        meta = sorted(csv.DictReader(fh, delimiter='\t'), key=lambda r: int(r['order']))
    return [{'slug': t['slug'], 'section': t['section'], 'title': t['title'],
             'blurb': (t.get('blurb') or '').strip()} for t in meta]
