"""Step 2 of full scoring: combine the two raters, apply the settled disagreements, and run the analysis.
Inputs (04_Results/Rater_Scoring/02_Full_Scoring):
  all_diagnosis_pairs.csv          from extract_and_pair.py
  rater_A_sonnet_scores.csv        Rater A (Claude Sonnet 5.5): pair_id, label
  rater_B_haiku_scores.csv         Rater B (Claude Haiku 5.5): pair_id, label
  disagreements_settled.csv        third rater (Claude Opus 5.5): pair_id, settled_as, reason
Final label per pair = auto-Match, else the raters' shared label, else the settled label.
Outputs (04_Results/Rater_Scoring/04_Analysis_Results):
  scored_responses.csv, accuracy.csv, accuracy_by_difficulty.csv, case_level.csv,
  mcnemar_test.csv, consistency.csv, rater_agreement.csv, summary.md
Definitions:
  strict = Match only; lenient = Match or Partial; top-3 = best label among the three diagnoses.
  A case is "correct" for a model when more than half of its 5 runs have a strict top-1 Match.
  McNemar: exact two-sided binomial test on the cases where exactly one model is correct.
  Consistency: share of runs that give the case's most common top-1 label / wording.
Usage: python3 score_and_analyze.py"""
import os, csv, math, collections
from common import *

S = os.path.join(OUT, '02_Full_Scoring'); R = os.path.join(OUT, '04_Analysis_Results'); os.makedirs(R, exist_ok=True)
rd = lambda f: list(csv.DictReader(open(os.path.join(S, f), encoding='utf-8')))
pairs = rd('all_diagnosis_pairs.csv')
A = {r['pair_id']: r['label'] for r in rd('rater_A_sonnet_scores.csv')}
B = {r['pair_id']: r['label'] for r in rd('rater_B_haiku_scores.csv')}
SET = {r['pair_id']: r['settled_as'] for r in rd('disagreements_settled.csv')}

# ---- rater agreement and final pair labels
rated = [p['pair_id'] for p in pairs if not p['auto_label']]
assert set(rated) == set(A) == set(B), 'rater sheets must cover every non-auto pair'
dis = [i for i in rated if A[i] != B[i]]
missing = [i for i in dis if i not in SET]
assert not missing, f'{len(missing)} disagreements not yet settled, e.g. {missing[:5]}'
agree = []
po, k = kappa([A[i] for i in rated], [B[i] for i in rated]); agree.append(dict(measure='3-level (Match/Partial/Miss)', percent_agreement=f'{po:.3f}', cohens_kappa=f'{k:.3f}'))
for nm, fn in [('strict (Match vs not)', lambda x: x == 'Match'), ('lenient (Match/Partial vs Miss)', lambda x: x != 'Miss')]:
    po, k = kappa([fn(A[i]) for i in rated], [fn(B[i]) for i in rated]); agree.append(dict(measure=nm, percent_agreement=f'{po:.3f}', cohens_kappa=f'{k:.3f}'))
agree.append(dict(measure='items rated / disagreements settled', percent_agreement=len(rated), cohens_kappa=len(dis)))
write_csv(f'{R}/rater_agreement.csv', agree)

final = {}
for p in pairs:
    i = p['pair_id']
    p['rater_A'], p['rater_B'] = A.get(i, ''), B.get(i, '')
    p['final_label'] = 'Match' if p['auto_label'] else (A[i] if A[i] == B[i] else SET[i])
    p['label_source'] = 'auto' if p['auto_label'] else ('raters agreed' if A[i] == B[i] else 'settled')
    final[(p['case_id'], p['diagnosis_norm'])] = p['final_label']
write_csv(f'{S}/final_pair_labels.csv', pairs)

# ---- score every response
RANK = {'Match': 2, 'Partial': 1, 'Miss': 0, '': 0}
resp = list(csv.DictReader(open(f'{S}/extracted_diagnoses.csv', encoding='utf-8')))
for r in resp:
    ls = [final.get((r['case_id'], norm(r[k])), 'Miss') if r[k] else 'Miss' for k in ('top1', 'top2', 'top3')]
    r['top1_label'] = ls[0]; r['top3_label'] = max(ls, key=RANK.get)
write_csv(f'{R}/scored_responses.csv', resp)

NAME = {G: 'Gemma 3 27B', M: 'MedGemma 4B'}
def pct(n, d): return f'{100 * n / d:.1f}% ({n}/{d})' if d else '-'
def wilson(n, d, z=1.96):
    p = n / d; c = (p + z * z / (2 * d)) / (1 + z * z / d); h = z * math.sqrt(p * (1 - p) / d + z * z / (4 * d * d)) / (1 + z * z / d)
    return f'{100 * (c - h):.0f}-{100 * (c + h):.0f}%'

acc, accd = [], []
for mdl in (G, M):
    rs = [r for r in resp if r['model'] == mdl]
    row = dict(model=NAME[mdl], responses=len(rs))
    for k in ('top1', 'top3'):
        row[f'{k}_strict'] = pct(sum(r[f'{k}_label'] == 'Match' for r in rs), len(rs))
        row[f'{k}_lenient'] = pct(sum(r[f'{k}_label'] != 'Miss' for r in rs), len(rs))
    row['top3_correct_dx_absent'] = pct(sum(r['top3_label'] == 'Miss' for r in rs), len(rs))
    acc.append(row)
    for dif in ('Hard', 'Moderate'):
        sub = [r for r in rs if r['difficulty'] == dif]
        accd.append(dict(model=NAME[mdl], difficulty=dif, cases=len(sub) // 5, responses=len(sub),
                         top1_strict=pct(sum(r['top1_label'] == 'Match' for r in sub), len(sub)),
                         top3_strict=pct(sum(r['top3_label'] == 'Match' for r in sub), len(sub))))
write_csv(f'{R}/accuracy.csv', acc); write_csv(f'{R}/accuracy_by_difficulty.csv', accd)

# ---- case level, McNemar, consistency
by = collections.defaultdict(list)
for r in resp: by[(r['model'], r['case_id'])].append(r)
cases = sorted({r['case_id'] for r in resp}); cl, cons = [], []
for c in cases:
    row = dict(case_id=c, reference=by[(G, c)][0]['reference'], difficulty=by[(G, c)][0]['difficulty'])
    for mdl, tag in ((G, 'gemma'), (M, 'medgemma')):
        rs = by[(mdl, c)]; n = len(rs)
        wording = collections.Counter(norm(r['top1']) for r in rs).most_common(1)[0]
        labels = collections.Counter(r['top1_label'] for r in rs).most_common(1)[0]
        row[f'{tag}_modal_top1'] = next(r['top1'] for r in rs if norm(r['top1']) == wording[0])
        row[f'{tag}_runs_match'] = f"{sum(r['top1_label'] == 'Match' for r in rs)}/{n}"
        row[f'{tag}_correct'] = int(sum(r['top1_label'] == 'Match' for r in rs) > n / 2)
        cons.append(dict(model=NAME[mdl], case_id=c, runs=n, modal_label=labels[0], modal_label_share=labels[1] / n,
                         modal_wording_share=wording[1] / n, identical_label=int(labels[1] == n), identical_wording=int(wording[1] == n)))
    cl.append(row)
write_csv(f'{R}/case_level.csv', cl)
write_csv(f'{R}/consistency_by_case.csv', cons)

g, m = [r['gemma_correct'] for r in cl], [r['medgemma_correct'] for r in cl]
both = sum(a and b for a, b in zip(g, m)); go = sum(a and not b for a, b in zip(g, m))
mo = sum(b and not a for a, b in zip(g, m)); nei = sum(not a and not b for a, b in zip(g, m))
p = mcnemar_exact(go, mo); kpo, kk = kappa(g, m)
same_wrong = sum(1 for r in cl if not r['gemma_correct'] and not r['medgemma_correct']
                 and norm(r['gemma_modal_top1']) == norm(r['medgemma_modal_top1']))
write_csv(f'{R}/mcnemar_test.csv', [dict(both_correct=both, gemma_only=go, medgemma_only=mo, neither=nei,
          discordant=go + mo, exact_p_two_sided=f'{p:.3g}', between_model_kappa=f'{kk:.3f}', same_correctness=f'{kpo:.2f}')])

csum = []
for mdl in (G, M):
    cs = [x for x in cons if x['model'] == NAME[mdl]]
    csum.append(dict(model=NAME[mdl], cases=len(cs), mean_modal_label_share=f"{sum(x['modal_label_share'] for x in cs) / len(cs):.3f}",
                     identical_label_all_runs=sum(x['identical_label'] for x in cs),
                     mean_modal_wording_share=f"{sum(x['modal_wording_share'] for x in cs) / len(cs):.3f}",
                     identical_wording_all_runs=sum(x['identical_wording'] for x in cs),
                     cases_majority_correct=f"{sum(r['gemma_correct' if mdl == G else 'medgemma_correct'] for r in cl)}"))
write_csv(f'{R}/consistency.csv', csum)
unstable = [x['case_id'] for x in cons if x['model'] == NAME[G] and not x['identical_label']]

# ---- summary
L = ['# Rater-scored results: Gemma 3 27B vs MedGemma 4B', '',
     'Scored by two LLM raters (Claude Sonnet 5.5, Claude Haiku 5.5) with disagreements settled by Claude Opus 5.5.', '',
     '## Rater agreement', '', '| Measure | Agreement | Cohen kappa |', '|---|---|---|']
L += [f"| {a['measure']} | {a['percent_agreement']} | {a['cohens_kappa']} |" for a in agree]
L += ['', '## Accuracy (response level, 500 responses per model)', '', '| Measure | Gemma 3 27B | MedGemma 4B |', '|---|---|---|']
for k, lab in [('top1_strict', 'Top-1 strict'), ('top1_lenient', 'Top-1 lenient'), ('top3_strict', 'Top-3 strict'),
               ('top3_lenient', 'Top-3 lenient'), ('top3_correct_dx_absent', 'Correct dx absent from top 3')]:
    L.append(f'| {lab} | {acc[0][k]} | {acc[1][k]} |')
L += ['', '| Difficulty | Model | Top-1 strict | Top-3 strict |', '|---|---|---|---|']
L += [f"| {d['difficulty']} ({d['cases']} cases) | {d['model']} | {d['top1_strict']} | {d['top3_strict']} |" for d in accd]
L += ['', '## Case level and McNemar test', '',
      f'Gemma correct on {sum(g)}/100 cases (95% CI {wilson(sum(g), 100)}); MedGemma on {sum(m)}/100 ({wilson(sum(m), 100)}).', '',
      '| | MedGemma correct | MedGemma wrong |', '|---|---|---|',
      f'| **Gemma correct** | {both} | {go} |', f'| **Gemma wrong** | {mo} | {nei} |', '',
      f'Exact McNemar test on the {go + mo} discordant cases: p = {p:.3g}. '
      f'Agreement between models on correctness: {kpo:.0%} of cases, kappa = {kk:.3f}. '
      f'In {same_wrong} of the {nei} cases both models missed, they gave the same wrong top-1 wording.', '',
      '## Consistency across 5 runs', '', '| Measure | Gemma 3 27B | MedGemma 4B |', '|---|---|---|']
for k, lab in [('mean_modal_label_share', 'Mean share of runs with the modal top-1 label'), ('identical_label_all_runs', 'Cases with the same label in all runs'),
               ('mean_modal_wording_share', 'Mean share of runs with the modal top-1 wording'), ('identical_wording_all_runs', 'Cases with identical wording in all runs')]:
    L.append(f'| {lab} | {csum[0][k]} | {csum[1][k]} |')
L += ['', f"Gemma cases whose top-1 label changed between runs: {', '.join(unstable) or 'none'}.",
      'MedGemma was run with greedy decoding (do_sample=False), so its 5 runs are identical by design.']
open(f'{R}/summary.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
