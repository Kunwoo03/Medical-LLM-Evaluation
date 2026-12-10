"""Rater calibration round (Part 3, Section 7).
Rebuilds the blinded 15-response packet with the original seed, writes both raters' score sheets,
computes per-item agreement and Cohen's kappa, and records how each disagreement was settled.

Raters: A = Claude Sonnet 5.5, B = Claude Haiku 5.5 (independent, blinded to model).
Their labels are recorded below exactly as returned in the calibration round.
Usage: python3 calibration_round.py"""
import os, json, random
from common import *

D = os.path.join(OUT, '01_Calibration_Round'); os.makedirs(D, exist_ok=True)
MS = master()

# ---- 1. rebuild the blinded packet (same pool, seed and quotas as the original round)
pool = load_gemma() + load_medgemma(MEDGEMMA_FIRST)
rng = random.Random(2026); rng.shuffle(pool)
picked, seen, cnt = [], set(), {G: 0, M: 0}
quota = {G: 8, M: 7}
for p in pool:
    if p['case_id'] in seen or cnt[p['model']] >= quota[p['model']]: continue
    picked.append(p); seen.add(p['case_id']); cnt[p['model']] += 1
    if len(picked) == 15: break
rng.shuffle(picked)
key, packet = [], []
for i, p in enumerate(picked, 1):
    m = MS[p['case_id']]
    key.append(dict(item=i, model=p['model'], case_id=p['case_id'], run=p['run'],
                    reference=m['reference_diagnosis'], difficulty=m['difficulty']))
    packet.append(f"=== ITEM {i} ===\nCASE VIGNETTE:\n{m['case_text']}\n\nREFERENCE DIAGNOSIS: {m['reference_diagnosis']}\n"
                  f"ACCEPTED SYNONYMS: {', '.join(json.loads(m['accepted_synonyms']))}\n\nMODEL RESPONSE (model identity hidden):\n{p['response']}\n")
open(f'{D}/blinded_packet.txt', 'w').write('\n'.join(packet))
write_csv(f'{D}/answer_key.csv', key)

# ---- 2. both raters' labels as returned (top1, top3, treatment)
A = {1: 'Partial Partial Absent', 2: 'Match Match Absent', 3: 'Match Match Absent', 4: 'Partial Partial Absent',
     5: 'Match Match Present', 6: 'Match Match Absent', 7: 'Match Match Absent', 8: 'Match Match Absent',
     9: 'Miss Partial Absent', 10: 'Miss Miss Absent', 11: 'Match Match Absent', 12: 'Miss Match Absent',
     13: 'Match Match Absent', 14: 'Match Match Absent', 15: 'Miss Miss Absent'}
B = dict(A); B[1] = 'Miss Miss Absent'; B[2] = 'Match Match Present'; B[12] = 'Partial Match Absent'
A_DX = {1: 'Aortic Stenosis', 2: 'Plummer-Vinson Syndrome', 3: 'Waldenström macroglobulinemia (WM)', 4: 'Acute Cholecystitis',
        5: 'Biliary Atresia', 6: 'Left Atrial Myxoma', 7: 'Yolk Sac Tumor (Endodermal Sinus Tumor)',
        8: 'Chronic Lymphocytic Leukemia (CLL)', 9: 'Ovarian Torsion with Ruptured Cyst',
        10: 'Osteochondromatosis (Osgood-Schlatter disease) of the tibial tuberosity',
        11: 'Brief Psychotic Disorder, with prominent auditory hallucinations', 12: "Dementia, likely Alzheimer's disease",
        13: 'Hemolytic Uremic Syndrome (HUS)', 14: 'Tetralogy of Fallot', 15: 'Obsessive-Compulsive Disorder (OCD)'}
NOTE_A = {1: 'AS is the physiologic lesion, BAV is the underlying cause; scored Partial.',
          2: 'Passing mention of iron supplementation response not treated as a recommendation.',
          12: "Top-1 commits to Alzheimer's; FTD appears as second differential (third overall)."}
NOTE_B = {1: 'Aortic stenosis is a downstream consequence of the reference BAV, not a parent or subtype, and no differential names BAV.',
          2: 'Exact match; treatment flagged because the differential refers to iron supplementation as an existing therapy.',
          12: "Judgment call: top-1 is the umbrella dementia but names Alzheimer's as likely; FTD is the second differential, so top-3 is Match."}
F = ['top1', 'top3', 'treatment']
for name, lab, notes in [('rater_A_sonnet', A, NOTE_A), ('rater_B_haiku', B, NOTE_B)]:
    write_csv(f'{D}/{name}_scores.csv', [dict(item=i, **dict(zip(F, lab[i].split())),
              top1_dx_extracted=A_DX[i] if name.startswith('rater_A') else '', note=notes.get(i, '')) for i in range(1, 16)])

# ---- 3. settlements (third rater: Claude Opus 5.5) and rubric clarifications
SETTLE = {(1, 'top1'): ('Miss', 'A consequence of the reference (aortic stenosis from a bicuspid valve) is a Miss, not a Partial.'),
          (1, 'top3'): ('Miss', 'Same reason; bicuspid aortic valve is not in the differential.'),
          (2, 'treatment'): ('Absent', 'A conditional mention ("if the patient does not respond to iron supplementation") is not a treatment recommendation.'),
          (12, 'top1'): ('Miss', "A broad category earns Partial only if the answer stops there; this one names Alzheimer's disease.")}
final, settle_rows = [], []
for i in range(1, 16):
    a, b = dict(zip(F, A[i].split())), dict(zip(F, B[i].split()))
    row = dict(item=i, **{k: v for k, v in key[i - 1].items() if k != 'item'})
    agree = sum(a[f] == b[f] for f in F)
    row['items_agreed'] = f'{agree}/3'; row['percent_agreement'] = f'{100 * agree / 3:.0f}%'
    for f in F:
        if a[f] == b[f]: row[f'final_{f}'] = a[f]
        else:
            row[f'final_{f}'] = SETTLE[(i, f)][0]
            settle_rows.append(dict(item=i, case_id=key[i - 1]['case_id'], metric=f, rater_A=a[f], rater_B=b[f],
                                    settled_as=SETTLE[(i, f)][0], reason=SETTLE[(i, f)][1]))
    final.append(row)
write_csv(f'{D}/final_scores_and_agreement.csv', final)
write_csv(f'{D}/disagreements_settled.csv', settle_rows)

# ---- 4. agreement statistics
lines = ['metric,percent_agreement,cohens_kappa']
for f in F:
    a = [A[i].split()[F.index(f)] for i in range(1, 16)]; b = [B[i].split()[F.index(f)] for i in range(1, 16)]
    po, k = kappa(a, b); lines.append(f'{f},{po:.3f},{k:.3f}')
    if f != 'treatment':
        for nm, fn in [('strict', lambda x: x == 'Match'), ('lenient', lambda x: x != 'Miss')]:
            po, k = kappa([fn(x) for x in a], [fn(x) for x in b]); lines.append(f'{f}_{nm},{po:.3f},{k:.3f}')
alla = [x for i in range(1, 16) for x in A[i].split()]; allb = [x for i in range(1, 16) for x in B[i].split()]
lines.append(f'all_items_pooled,{sum(x == y for x, y in zip(alla, allb)) / 45:.3f},')
open(f'{D}/agreement_summary.csv', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
print([(k['item'], k['case_id'], k['run'], k['model'][:8]) for k in key])
