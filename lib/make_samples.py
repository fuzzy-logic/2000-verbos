"""Build the two sample verb spreadsheets that show the row-unit choice.

Sample A: one row per verb SENSE.    Sample B: one row per INFINITIVE.
Same eight verbs, same five tenses, every example sentence hand-written.
"""
import csv
import sys

sys.path.insert(0, 'lib')
import pron

TENSES = [('pres', 'present'), ('pret', 'preterite'), ('imperf', 'imperfect'),
          ('fut', 'future'), ('subj', 'subjunctive')]

PEOPLE = ['yo', 'vos', 'tú', 'él, ella, usted', 'nosotros', 'ustedes, ellos']

# ---------------------------------------------------------------- sample A
# verb -> list of (sense_id, sense_en, {tense: (es, en)})
SENSES = {
 'hablar': [(1, 'to speak', {
   'pres':   ('Hablo muy poco español todavía.', 'I speak very little Spanish still.'),
   'pret':   ('Ayer hablé con el dueño.', 'Yesterday I spoke with the owner.'),
   'imperf': ('De chico hablaba guaraní en casa.', 'As a kid I spoke Guaraní at home.'),
   'fut':    ('Mañana hablaré con el jefe.', "Tomorrow I'll speak with the boss."),
   'subj':   ('Quiere que hablemos en español.', 'He wants us to speak in Spanish.')})],

 'vivir': [(1, 'to live', {
   'pres':   ('Vivo cerca del centro.', 'I live near the centre.'),
   'pret':   ('Viví dos años en Encarnación.', 'I lived two years in Encarnación.'),
   'imperf': ('Antes vivíamos en el campo.', 'We used to live in the countryside.'),
   'fut':    ('El año que viene viviré solo.', "Next year I'll live on my own."),
   'subj':   ('Ojalá vivas muchos años.', 'I hope you live many years.')})],

 'comer': [(1, 'to eat', {
   'pres':   ('Comemos a las doce.', 'We eat at twelve.'),
   'pret':   ('¿Ya comiste?', 'Have you eaten yet?'),
   'imperf': ('De chica comía mucha fruta.', 'As a girl she ate a lot of fruit.'),
   'fut':    ('Comeremos en casa de mi hermana.', "We'll eat at my sister's."),
   'subj':   ('No creo que coman carne.', "I don't think they eat meat.")})],

 'conocer': [
  (1, 'to know (people, places)', {
   'pres':   ('¿Conocés un buen lugar para comer?', 'Do you know a good place to eat?'),
   'pret':   ('Conocí la casa de sus padres el sábado.',
              "I saw their parents' house for the first time on Saturday."),
   'imperf': ('Ya conocía ese camino.', 'I already knew that road.'),
   'fut':    ('Pronto conocerás el país entero.', "Soon you'll know the whole country."),
   'subj':   ('No creo que conozca el lugar.', "I don't think he knows the place.")}),
  (2, 'to meet', {
   'pres':   ('Hoy conozco a sus padres.', 'Today I meet their parents.'),
   'pret':   ('Ayer conocí a tu hermano.', 'I met your brother yesterday.'),
   'imperf': ('En esa época conocía gente nueva cada semana.',
              'Back then I met new people every week.'),
   'fut':    ('La conocerás en la fiesta.', "You'll meet her at the party."),
   'subj':   ('Quiero que conozcas a mi familia.', 'I want you to meet my family.')})],

 'parecer': [
  (1, 'to seem', {
   'pres':   ('Me parece una buena idea.', 'That seems like a good idea to me.'),
   'pret':   ('Me pareció raro.', 'It seemed odd to me.'),
   'imperf': ('Parecía más joven.', 'She seemed younger.'),
   'fut':    ('Te parecerá caro al principio.', "It'll seem expensive to you at first."),
   'subj':   ('No creo que parezca difícil.', "I don't think it seems hard.")}),
  (2, 'to look like', {
   'pres':   ('Parece que va a llover.', "It looks like it's going to rain."),
   'pret':   ('Pareció que nos iban a atender.',
              'It looked like they were going to serve us.'),
   'imperf': ('Parecías cansado ayer.', 'You looked tired yesterday.'),
   'fut':    ('Parecerá otra casa con pintura nueva.',
              "It'll look like a different house with new paint."),
   'subj':   ('Aunque parezca mentira, llegó temprano.',
              'Hard as it is to believe, he arrived early.')})],

 'llevar': [
  (1, 'to carry, to take', {
   'pres':   ('¿Me llevás hasta la esquina?', 'Can you take me to the corner?'),
   'pret':   ('Llevé las sillas al patio.', 'I took the chairs out to the patio.'),
   'imperf': ('Siempre llevaba el termo consigo.', 'He always carried his thermos with him.'),
   'fut':    ('Te llevaré al aeropuerto.', "I'll take you to the airport."),
   'subj':   ('Quiere que llevemos el tereré.', 'She wants us to bring the tereré.')}),
  (2, 'to wear', {
   'pres':   ('Lleva una camisa blanca.', "He's wearing a white shirt."),
   'pret':   ('Llevé el vestido rojo a la fiesta.', 'I wore the red dress to the party.'),
   'imperf': ('Siempre llevaba sombrero.', 'He always wore a hat.'),
   'fut':    ('Llevaré algo más fresco.', "I'll wear something cooler."),
   'subj':   ('No creo que lleve corbata.', "I don't think he'll wear a tie.")})],

 'quedar': [
  (1, 'to stay, to be left', {
   'pres':   ('Todo queda como estaba.', 'Everything stays as it was.'),
   'pret':   ('La casa quedó vacía.', 'The house was left empty.'),
   'imperf': ('El pueblo quedaba lejos de todo.', 'The town was far from everything.'),
   'fut':    ('Quedará todo listo para el lunes.', "It'll all be ready by Monday."),
   'subj':   ('Espero que quede todo en orden.', 'I hope everything stays in order.')}),
  (2, 'to suit, to fit', {
   'pres':   ('Te queda bien ese color.', 'That colour suits you.'),
   'pret':   ('El pantalón me quedó chico.', 'The trousers were too small for me.'),
   'imperf': ('Ese saco le quedaba grande.', 'That jacket was too big on him.'),
   'fut':    ('Te quedará mejor con zapatos negros.',
              "It'll look better on you with black shoes."),
   'subj':   ('No creo que te quede bien.', "I don't think it suits you.")}),
  (3, 'to have left', {
   'pres':   ('Me quedan dos días.', 'I have two days left.'),
   'pret':   ('No me quedó nada.', 'I had nothing left.'),
   'imperf': ('Nos quedaba poca plata.', 'We had little money left.'),
   'fut':    ('Te quedarán unas monedas.', "You'll have a few coins left."),
   'subj':   ('Ojalá nos queden entradas.', 'I hope we have tickets left.')})],

 'deber': [
  (1, 'must, to have to', {
   'pres':   ('Debo ir al banco mañana.', 'I have to go to the bank tomorrow.'),
   'pret':   ('Debí salir más temprano.', 'I should have left earlier.'),
   'imperf': ('Debía trabajar los sábados.', 'I had to work on Saturdays.'),
   'fut':    ('Deberás presentar el documento.', "You'll have to present the document."),
   'subj':   ('No creo que deba pagar hoy.', "I don't think he has to pay today.")}),
  (2, 'to owe', {
   'pres':   ('Te debo un favor.', 'I owe you a favour.'),
   'pret':   ('Le debí plata un tiempo.', 'I owed him money for a while.'),
   'imperf': ('Me debían el sueldo de un mes.', "They owed me a month's pay."),
   'fut':    ('Le deberé el almuerzo.', "I'll owe him lunch."),
   'subj':   ('No quiero que me debas nada.', "I don't want you to owe me anything.")}),
  (3, 'to be indebted to', {
   'pres':   ('Le debo mucho a esa gente.', 'I owe those people a lot.'),
   'pret':   ('Le debí mi primer trabajo.', 'I owed him my first job.'),
   'imperf': ('Le debía todo a su abuela.', 'She owed everything to her grandmother.'),
   'fut':    ('Le deberemos el favor para siempre.', "We'll be indebted to him forever."),
   'subj':   ('No creo que le deba nada.', "I don't think he's indebted to her.")}),
  (4, 'to be due', {
   'pres':   ('Debe llegar a las ocho.', "It's due to arrive at eight."),
   'pret':   ('Debió llegar ayer.', 'It was due to arrive yesterday.'),
   'imperf': ('El pago debía salir el viernes.', 'The payment was due to go out on Friday.'),
   'fut':    ('El tren deberá salir a horario.', 'The train is due to leave on time.'),
   'subj':   ('No creo que deba llegar hoy.', "I don't think it's due to arrive today.")})],
}

# ---------------------------------------------------------------- sample B
# One merged English, and ONE example per tense for the whole verb. Each
# example is lifted unchanged from sample A, so you can see which sense won
# the cell and which senses got nothing.
MERGED = {
 'hablar':  ('to speak',                         {'pres': (1,), 'pret': (1,), 'imperf': (1,), 'fut': (1,), 'subj': (1,)}),
 'vivir':   ('to live',                          {'pres': (1,), 'pret': (1,), 'imperf': (1,), 'fut': (1,), 'subj': (1,)}),
 'comer':   ('to eat',                           {'pres': (1,), 'pret': (1,), 'imperf': (1,), 'fut': (1,), 'subj': (1,)}),
 'conocer': ('to know (people, places) / to meet',
             {'pres': (1,), 'pret': (2,), 'imperf': (1,), 'fut': (2,), 'subj': (2,)}),
 'parecer': ('to seem / to look like',
             {'pres': (1,), 'pret': (1,), 'imperf': (2,), 'fut': (1,), 'subj': (2,)}),
 'llevar':  ('to carry / to take / to wear',
             {'pres': (1,), 'pret': (1,), 'imperf': (2,), 'fut': (1,), 'subj': (1,)}),
 'quedar':  ('to stay / to suit / to have left',
             {'pres': (2,), 'pret': (1,), 'imperf': (3,), 'fut': (1,), 'subj': (2,)}),
 'deber':   ('must / to owe / to be due',
             {'pres': (1,), 'pret': (1,), 'imperf': (1,), 'fut': (1,), 'subj': (1,)}),
}

ORDER = ['hablar', 'vivir', 'comer', 'conocer', 'parecer', 'llevar', 'quedar', 'deber']
RANK = {'deber': 15, 'parecer': 17, 'quedar': 18, 'hablar': 20, 'llevar': 21,
        'conocer': 31, 'vivir': 32, 'comer': 106}


def load_forms():
    g = {}
    with open('data/forms.tsv', newline='', encoding='utf-8') as fh:
        for r in csv.DictReader(fh, delimiter='\t'):
            if r['verb'] in SENSES and r['tense'] in dict(TENSES):
                g.setdefault((r['verb'], r['tense']), {})[r['person_label']] = r['form']
    return g


def cells(g, verb, tense):
    """Six person columns, splitting the vos/tú label where the pivot joined it."""
    src = g[(verb, tense)]
    out = []
    for p in PEOPLE:
        if p in src:
            out.append(src[p])
        elif p in ('vos', 'tú') and 'vos / tú' in src:
            out.append(src['vos / tú'])
        else:
            out.append('')
    return out


def main():
    g = load_forms()

    with open('validation/sample-A-per-sense.tsv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['rank', 'verb', 'sense_id', 'sense_en', 'tense', 'tense_label']
                   + PEOPLE + ['example_es', 'example_pron', 'example_en'])
        for verb in ORDER:
            for sid, sen, ex in SENSES[verb]:
                for t, label in TENSES:
                    es, en = ex[t]
                    w.writerow([RANK[verb], verb, sid, sen, t, label]
                               + cells(g, verb, t)
                               + [es, pron.sentence(es), en])

    with open('validation/sample-B-per-verb.tsv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['rank', 'verb', 'verb_en', 'tense', 'tense_label']
                   + PEOPLE + ['example_es', 'example_pron', 'example_en',
                               'sense_the_example_shows',
                               'senses_with_no_example'])
        for verb in ORDER:
            merged_en, pick = MERGED[verb]
            all_senses = {sid: sen for sid, sen, _ in SENSES[verb]}
            for t, label in TENSES:
                sid = pick[t][0]
                ex = dict((s, e) for s, _, e in SENSES[verb])[sid]
                missing = sorted(set(all_senses) - {sid})
                es, en = ex[t]
                w.writerow([RANK[verb], verb, merged_en, t, label]
                           + cells(g, verb, t)
                           + [es, pron.sentence(es), en]
                           + [all_senses[sid],
                              '; '.join(all_senses[m] for m in missing)])


if __name__ == '__main__':
    main()
