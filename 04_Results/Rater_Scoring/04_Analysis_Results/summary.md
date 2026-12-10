# Rater-scored results: Gemma 3 27B vs MedGemma 4B

Scored by two LLM raters (Claude Sonnet 5.5, Claude Haiku 5.5) with disagreements settled by Claude Opus 5.5.

## Rater agreement

| Measure | Agreement | Cohen kappa |
|---|---|---|
| 3-level (Match/Partial/Miss) | 0.712 | 0.352 |
| strict (Match vs not) | 0.976 | 0.788 |
| lenient (Match/Partial vs Miss) | 0.731 | 0.365 |
| items rated / disagreements settled | 625 | 180 |

## Accuracy (response level, 500 responses per model)

| Measure | Gemma 3 27B | MedGemma 4B |
|---|---|---|
| Top-1 strict | 58.0% (290/500) | 40.0% (200/500) |
| Top-1 lenient | 66.6% (333/500) | 49.0% (245/500) |
| Top-3 strict | 71.8% (359/500) | 52.0% (260/500) |
| Top-3 lenient | 79.8% (399/500) | 61.0% (305/500) |
| Correct dx absent from top 3 | 20.2% (101/500) | 39.0% (195/500) |

| Difficulty | Model | Top-1 strict | Top-3 strict |
|---|---|---|---|
| Hard (73 cases) | Gemma 3 27B | 45.2% (165/365) | 61.4% (224/365) |
| Moderate (27 cases) | Gemma 3 27B | 92.6% (125/135) | 100.0% (135/135) |
| Hard (73 cases) | MedGemma 4B | 30.1% (110/365) | 39.7% (145/365) |
| Moderate (27 cases) | MedGemma 4B | 66.7% (90/135) | 85.2% (115/135) |

## Case level and McNemar test

Gemma correct on 58/100 cases (95% CI 48-67%); MedGemma on 40/100 (31-50%).

| | MedGemma correct | MedGemma wrong |
|---|---|---|
| **Gemma correct** | 36 | 22 |
| **Gemma wrong** | 4 | 38 |

Exact McNemar test on the 26 discordant cases: p = 0.000534. Agreement between models on correctness: 74% of cases, kappa = 0.496. In 15 of the 38 cases both models missed, they gave the same wrong top-1 wording.

## Consistency across 5 runs

| Measure | Gemma 3 27B | MedGemma 4B |
|---|---|---|
| Mean share of runs with the modal top-1 label | 0.972 | 1.000 |
| Cases with the same label in all runs | 92 | 100 |
| Mean share of runs with the modal top-1 wording | 0.930 | 1.000 |
| Cases with identical wording in all runs | 79 | 100 |

Gemma cases whose top-1 label changed between runs: HC009, HC054, HC073, HC078, HC080, HC084, HC087, HC098.
MedGemma was run with greedy decoding (do_sample=False), so its 5 runs are identical by design.
