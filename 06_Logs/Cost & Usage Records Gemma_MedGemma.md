# Cost & Usage Records: Gemma 3 4B and MedGemma 4B

All figures are computed from the run logs `gemma_4b_results_run_final.jsonl` and
`medgemma_4b_results_run_final.jsonl` (one JSON line per call).

## Summary

| Item | Gemma 3 4B IT | MedGemma 4B IT |
|---|---|---|
| Run date (UTC) | 2026-11-17, 08:31–08:52 | 2026-11-17, 09:11–09:18 |
| Wall-clock duration | 20.8 min | 7.0 min |
| Model ID in log | `google/gemma-3-4b` (server reported `gemma-3-4b-it`) | `medgemma-4b-it` |
| Weights | GGUF, Q4_K_M | GGUF (`lmstudio-community/medgemma-4b-it-GGUF`), Q4_K_M |
| Cases × runs | 100 × 5 | 100 × 5 |
| Calls logged | 500 | 501 |
| Usable responses | 500 | 500 |
| Model failures | 0 (0.0%) | 0 (0.0%) |
| Infrastructure failures (retried) | 0 | 1 (HC023 run 4, interrupted; retried successfully) |
| Finish reason | `stop` for all usable calls | `stop` for all usable calls |
| Prompt tokens (total) | 112,760 | 112,760 |
| Completion tokens (total) | 142,781 | 35,203 |
| Total tokens | 255,541 | 147,963 |
| Completion tokens per response, median (min–max) | 280 (183–531) | 41 (23–546) |
| Seconds per call, median (max) | 2.43 (4.53) | 0.48 (4.71) |
| Summed request time | 1,243.9 s | 375.6 s |
| API cost | $0 | $0 |

## Settings (identical for both runs)

| Setting | Value |
|---|---|
| Temperature | 0.7 |
| top_p | 0.95 |
| top_k | 40 |
| Max output tokens | 8,000 |
| Runs per case | 5 |
| Call order | Shuffled, seed 20261108 |
| Prompt | "Give three ranked diagnoses using this format: Top 1 / Top 2 / Top 3" followed by the case text |
| Serving | LM Studio OpenAI-compatible API; requests sent from a Virginia Tech ARC Jupyter session (node `tc-xe003`) |

## Cost notes

- **No paid API was used**, so there is no per-token charge for either model.
- **No ARC GPU time was used.** The ARC Jupyter session only sent requests and saved responses; the
  models were served by LM Studio.
- Both runs used the same 100 cases and prompt, so prompt-token totals are identical. The difference
  in total tokens comes from response length: MedGemma 4B's median response was about 7 times shorter.
- The 25 rewrite calls (RW01–RW05 × 5 runs per model) are not included; they had not been run when these
  records were made.
