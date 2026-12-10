"""Step 1 of full scoring: extract the top-3 diagnoses from every response and build the rating list.
Data: Gemma 3 27B (gemma_3_27b_results_run2.jsonl) and MedGemma 4B final run
(medgemma_final_500_calls_chattemplate (1).csv), 100 cases x 5 runs each.
Every distinct (case, diagnosis) pair is rated once and the label is applied to every response that gave it.
Pairs whose normalized text equals the reference or an accepted synonym are auto-labeled Match;
all other pairs go to the two raters, blinded to model.
Usage: python3 extract_and_pair.py"""
import os, json, collections
from common import *

D = os.path.join(OUT, '02_Full_Scoring'); os.makedirs(D, exist_ok=True)
MS = master()
resp = load_gemma() + load_medgemma(MEDGEMMA_FINAL)

ext = []
for r in resp:
    t = extract_top3(r['response'])
    ext.append(dict(model=r['model'], case_id=r['case_id'], run=r['run'], top1=t[0], top2=t[1], top3=t[2],
                    reference=MS[r['case_id']]['reference_diagnosis'], difficulty=MS[r['case_id']]['difficulty']))
ext.sort(key=lambda x: (x['model'], x['case_id'], x['run']))
write_csv(f'{D}/extracted_diagnoses.csv', ext)

pairs = collections.OrderedDict()
for e in ext:
    for k in ('top1', 'top2', 'top3'):
        if e[k]: pairs.setdefault((e['case_id'], norm(e[k])), e[k])
rows, n_auto = [], 0
for (c, n), dx in sorted(pairs.items()):
    m = MS[c]; ok = {norm(m['reference_diagnosis'])} | {norm(s) for s in json.loads(m['accepted_synonyms'])}
    auto = n in ok; n_auto += auto
    rows.append(dict(pair_id=f'P{len(rows) + 1:04d}', case_id=c, diagnosis=dx, diagnosis_norm=n,
                     reference=m['reference_diagnosis'], accepted_synonyms='; '.join(json.loads(m['accepted_synonyms'])),
                     auto_label='Match' if auto else ''))
write_csv(f'{D}/all_diagnosis_pairs.csv', rows)
print(f'responses {len(ext)}; distinct (case, diagnosis) pairs {len(rows)}; auto-Match {n_auto}; to raters {len(rows) - n_auto}')
print('missing top-1:', sum(not e['top1'] for e in ext), ' missing any of top-3:', sum(not (e['top1'] and e['top2'] and e['top3']) for e in ext))
