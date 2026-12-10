"""Error analysis (Part 4): 20 incorrect top-1 answers, 10 per model, labeled by two raters.
Input: 04_Results/Rater_Scoring/03_Error_Analysis/labeled_errors_both_raters.csv
  (one row per item: both raters' labels, the quote from the response, the final label and how it was settled).
Sample: drawn with seed 20261120 from responses whose top-1 was not a strict Match in the first-round
scoring (Gemma 3 27B, 500 responses; MedGemma 4B first run, 246 responses), 10 per model, one per case.
Raters: A = Claude Sonnet 5.5, B = Claude Haiku 5.5; disagreements settled by Claude Opus 5.5.
This script checks each quote word-for-word against the original response, splits the sheet into
one file per rater, and writes agreement + the error-type table by model.
Usage: python3 error_analysis.py"""
import os, csv, re, collections
from common import *

D = os.path.join(OUT, '03_Error_Analysis')
rows = list(csv.DictReader(open(f'{D}/labeled_errors_both_raters.csv', encoding='utf-8')))
resp = {(r['case_id'], str(r['run']), 'Gemma'): r['response'] for r in load_gemma()}
resp.update({(r['case_id'], str(r['run']), 'MedGemma'): r['response'] for r in load_medgemma(MEDGEMMA_FIRST)})


def flat(s):
    s = re.sub(r'[–—]', '-', s.replace('’', "'").replace('*', ''))
    return re.sub(r'-+', '-', re.sub(r'\s+', ' ', s)).strip()


ok = 0
for r in rows:
    src = resp[(r['case_id'], r['run'], 'MedGemma' if 'MedGemma' in r['model'] else 'Gemma')]
    r['quote_verified'] = 'yes' if flat(r['quote']) in flat(src) else 'NO'
    ok += r['quote_verified'] == 'yes'
print(f'quotes verified word-for-word: {ok}/{len(rows)}')

CODES = {'TG': 'Too generic', 'MD': 'Missed a key detail', 'PA': 'Plausible alternative',
         'WS': 'Wrong body system', 'PW': 'Part instead of whole', 'OT': 'Other'}
base = ['item', 'case_id', 'run', 'model', 'difficulty', 'reference', 'top1', 'quote']
write_csv(f'{D}/rater_A_sonnet_labels.csv', [{**{k: r[k] for k in base}, 'label': r['rater_A']} for r in rows])
write_csv(f'{D}/rater_B_haiku_labels.csv', [{**{k: r[k] for k in base}, 'label': r['rater_B']} for r in rows])
write_csv(f'{D}/disagreements_settled.csv', [dict(item=r['item'], case_id=r['case_id'], rater_A=r['rater_A'], rater_B=r['rater_B'],
          settled_as=r['final_label'], reason=r['notes']) for r in rows if r['rater_A'] != r['rater_B']])
write_csv(f'{D}/final_labels.csv', rows)

po, k = kappa([r['rater_A'] for r in rows], [r['rater_B'] for r in rows])
ca, cb = collections.Counter(r['rater_A'] for r in rows), collections.Counter(r['rater_B'] for r in rows)
pe = sum(ca[c] * cb[c] for c in CODES) / len(rows) ** 2
table = []
for c, n in CODES.items():
    g = sum(r['final_label'] == c and 'MedGemma' not in r['model'] for r in rows)
    m = sum(r['final_label'] == c and 'MedGemma' in r['model'] for r in rows)
    table.append(dict(error_type=f'{c} - {n}', gemma_3_27b=g, medgemma_4b=m, total=g + m))
table.append(dict(error_type='Total', gemma_3_27b=10, medgemma_4b=10, total=20))
write_csv(f'{D}/error_type_table_by_model.csv', table)
summary = (f'Items: {len(rows)}\nAgreed: {sum(r["rater_A"] == r["rater_B"] for r in rows)}/{len(rows)} ({po:.0%})\n'
           f'Chance agreement pe: {pe:.2f}\nCohen kappa: {k:.3f}\n')
open(f'{D}/agreement_summary.txt', 'w').write(summary)
print(summary)
for t in table: print(t)
