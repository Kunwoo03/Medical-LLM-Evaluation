# Rater scoring, calibration, disagreements and analysis

Two independent LLM raters scored the model answers: **Rater A = Claude Sonnet 5.5** and
**Rater B = Claude Haiku 5.5**. They worked separately, saw no model names, and used the same written
rubric. A third rater, **Claude Opus 5.5**, settled every disagreement and recorded the reason.

Code: `02_Code/Rater_Scoring/` (Python 3 standard library only, no installs needed).

```bash
cd 02_Code/Rater_Scoring
python3 calibration_round.py   # 01_Calibration_Round
python3 error_analysis.py      # 03_Error_Analysis
python3 extract_and_pair.py    # 02_Full_Scoring: extraction + rating list
python3 score_and_analyze.py   # 02_Full_Scoring final labels + 04_Analysis_Results
```

## 01_Calibration_Round (Part 3, Section 7)

15 responses (8 Gemma 3 27B, 7 MedGemma 4B, each from a different case), drawn with seed 2026.
Each rater scored top-1 (Match/Partial/Miss), top-3 and unrequested treatment.

| File | Contents |
|---|---|
| `blinded_packet.txt` | What the raters saw (vignette, reference, synonyms, response; model hidden) |
| `answer_key.csv` | Item → model, case, run |
| `rater_A_sonnet_scores.csv`, `rater_B_haiku_scores.csv` | Each rater's score sheet |
| `final_scores_and_agreement.csv` | Final labels and per-item agreement |
| `disagreements_settled.csv` | The 4 disagreements (items 1, 2, 12) and how each was settled |
| `agreement_summary.csv` | Percent agreement and Cohen's kappa per measure |

Result: 41/45 item-level labels agreed (91.1%); top-1 kappa 0.76, top-3 kappa 0.87, treatment kappa 0.63.
The disagreements led to rubric v2 (see `02_Full_Scoring/scoring_rubric_v2.md`).

## 02_Full_Scoring

All 1,000 responses: Gemma 3 27B (`03_Data/gemma_3_27b_results_run2.jsonl`) and the final MedGemma 4B
run (`03_Data/medgemma_final_500_calls_chattemplate (1).csv`), 100 cases × 5 runs each.
The top-3 diagnoses were extracted from each response. Every distinct (case, diagnosis) pair was rated
once and the label applies to every response that gave it. 68 pairs that exactly match the reference or an
accepted synonym were auto-labeled Match; the other 625 went to both raters.

| File | Contents |
|---|---|
| `scoring_rubric_v2.md` | Rubric given to the raters |
| `extracted_diagnoses.csv` | Top-1/2/3 extracted from each of the 1,000 responses |
| `all_diagnosis_pairs.csv` | The 693 distinct (case, diagnosis) pairs |
| `blinded_rating_packet.txt` | What the raters saw |
| `rater_A_sonnet_scores.csv`, `rater_B_haiku_scores.csv` | Each rater's 625 labels |
| `disagreements_settled.csv` | The 180 disagreements, the settled label and the reason |
| `final_pair_labels.csv` | Both raters' labels, final label and its source for every pair |

Agreement: 71.2% three-level (kappa 0.35); strict Match vs not 97.6% (kappa 0.79).
Most disagreements (165 of 180) were Rater B calling a competing diagnosis in the same organ system
"Partial" (for example TTP for HUS), which the rubric scores as Miss. All 165 were settled as Miss.
Strict accuracy, the main measure, depends only on Match labels, where the raters agreed closely.

## 03_Error_Analysis (Part 4)

20 incorrect top-1 answers (10 per model, one per case), drawn with seed 20261120 from the first-round
scoring (Gemma 500 responses; MedGemma first run, `03_Data/medgemma_4b_first_run_246.csv`).
Codebook: TG too generic, MD missed a key detail, PA plausible alternative, WS wrong body system,
PW part instead of whole, OT other. Tie-break order: PW, TG, WS, MD, PA.

| File | Contents |
|---|---|
| `labeled_errors_both_raters.csv` | Both raters' labels, quote, final label and notes per item |
| `rater_A_sonnet_labels.csv`, `rater_B_haiku_labels.csv` | Each rater's sheet |
| `disagreements_settled.csv` | Items 2 (PA vs MD → MD) and 5 (PA vs PW → PW) |
| `final_labels.csv` | Final labels; `quote_verified` = quote found word-for-word in the response |
| `error_type_table_by_model.csv`, `agreement_summary.txt` | Table by model; 18/20 agreed, kappa 0.83 |

Final counts: MD 12 (Gemma 5, MedGemma 7), TG 4 (3, 1), PW 4 (2, 2), PA/WS/OT 0.

## 04_Analysis_Results

See `summary.md` for all tables. Main results (rater-scored):

| Measure | Gemma 3 27B | MedGemma 4B |
|---|---|---|
| Top-1 strict (responses) | 58.0% | 40.0% |
| Top-3 strict | 71.8% | 52.0% |
| Cases correct (majority of 5 runs) | 58/100 | 40/100 |
| Cases with the same top-1 label in all 5 runs | 92/100 | 100/100 (greedy decoding) |

Exact McNemar test on case-level correctness: Gemma-only 22, MedGemma-only 4, p = 0.00053.

Files: `accuracy.csv`, `accuracy_by_difficulty.csv`, `case_level.csv`, `mcnemar_test.csv`,
`consistency.csv`, `consistency_by_case.csv`, `rater_agreement.csv`, `scored_responses.csv`.

## Notes and limitations

- The raters are LLMs, not clinicians.
- The calibration round and error analysis used the earlier MedGemma run (246 responses, greedy decoding).
  The full scoring uses the final 500-call MedGemma run that the poster uses.
- The calibration and error-analysis labels were rebuilt from the recorded results of those rounds; the
  original raw rater output files were not kept.
- MedGemma used greedy decoding, so its consistency is 100% by design and not comparable with Gemma's
  sampled runs (temperature 0.7).
- The Gemini 3 Flash log is excluded: 360 of its 500 rows are the placeholder "Clinical diagnosis for HCxxx"
  and it has no response text.
