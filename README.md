**Fall 2026 Semester \| Independent Study**

**Medical LLM Evaluation:** How do general-purpose and medical-specific LLMs compare in agreement with reference diagnoses, and with each other, on the same symptom-based cases?

**Authors:** Yuqi Huang, Maryam Jadoon, Kunwoo Kim, Aryan Patil, Junwoo Seo

**Advisor:** Dr. Sehrish Basir Nizamani

**Abstract:** Large language models (LLMs) are increasingly used to suggest medical diagnoses, and smaller medical-specific models are promoted as a safer, locally run alternative to large general-purpose models. We compared a large general model, Gemma 3 27B, with a small medical model, MedGemma 4B, on 100 hard clinical cases with published reference diagnoses. Each model answered every case five times, and each top-1 diagnosis was scored as a match, a close (broader) answer, or a miss. Gemma's top-1 diagnosis was correct in 60% of cases (95% CI 50–69%) and MedGemma's in 40% (30–49%). On the 26 cases where the models disagreed, Gemma was right in 23 (McNemar exact test, p \< 0.001). MedGemma left the correct diagnosis out of its top three in 46% of responses, compared with 26% for Gemma. Repetition and agreement were weak signals of correctness: Gemma repeated the same wrong diagnosis in all five runs on 26 cases, and the two models named the same wrong diagnosis in 17 cases, usually a common lookalike of a rarer disease. In this setup, the larger general model outperformed the smaller medical model, but both missed more than a third of the hard cases. Because the models differ in size, prompt and decoding, a matched comparison with Gemma 3 4B is needed to isolate the effect of medical training. These results are preliminary and use automatic scoring with hand-reviewed rules.

**Research Questions:**

1. How do general-purpose and medical-specific LLMs compare in agreement with reference diagnoses, and with each other, on the same symptom-based cases?  
2. How consistent is each model’s primary diagnosis across repeated runs of the identical prompt?

**Research Findings (from the poster):**

- Gemma led MedGemma by 20 points in the top-1 accuracy (gemma-3-27b-it got the top diagnosis correct in 60% of the clinical cases compared to MedGemma 4B’s rate of 40%). The general model was more accurate than the medical model, however, it needs to be kept in mind that the parameters of the general model were far larger than the medical model. Each model was given repeated runs of the clinical cases, and the model did not return the same diagnosis in every case. Both the general and the medical models missed 37 cases and in those, 17 of them gave the same incorrect response. 

**What is in each folder:** 

00\_README

- The README file includes the authors, advisor, and purpose of the research study. The README includes how to rerun the study and analysis, which models were used, what is incomplete or incorrect, and the GitHub link. 

01\_Reports

- The reports section includes all submitted assignments, the final poster as a PDF and a link, the abstract, and the handout as a PDF and a link. 

02\_Code

- The code file has all the pipeline code and files, as well as the ZIP of the GitHub repository. 

03\_Data

- The data file includes the data produced by the running code, the responses, logs, and outputs. 

04\_Results

- The results file has all the tables and figures that were generated using the analysis done on the study. The tables and figures (as CSV and PNG, PDF, etc) are included. 

05\_Materials

- The materials file has the prompts provided to LLM, the clinical cases, rubrics, and everything used to conduct the research study. 

06\_Logs

- The logs file includes the cost and usage records and any notes or discussion on how the study changed after the initial plan. 

**How to rerun the study and analysis:** 

1. Install: Python 3 with `pip install openai pandas scipy matplotlib`.  
2. Serve a model: in LM Studio, run `lms server start`, then `lms load <model>`. Check that `curl http://127.0.0.1:<port>/v1/models` lists the model, and set `base_url` in the run notebook to that port.  
3. Run the cases: use the run notebooks in `02_Code` (`Gemma_27B_Run.ipynb`, `MedGemma_4B_Run.ipynb`, and the Gemma 3 4B run notebook). They read the cases from `inference_stage1_30.csv` and `inference_stage2_70.csv` and the reference diagnoses from `harder_cases_master.csv`. Each call is appended to a `.jsonl` file in `03_Data`, and a stopped run resumes without repeating finished calls.  
4. Score: the two-rater review files and scripts are in `Gemma_Part6_Review` (`reproduce_extraction.py`, `finalize_reviews.py`).  
5. Analyze: `Part4_Charts.ipynb` produces the accuracy, McNemar, consistency and token figures, `Error_Analysis.ipynb` the error-type table, and `MedGemma_4B_Comparison.ipynb` the matched 4B McNemar test. Outputs go to `04_Results`.

**Models used:**

* Gemma 2 27B IT (`gemma-3-27b-it`): General model locally run with LM Studeio  
* MedGemma 4B IT**:** medical model used in the poster, run with PyTorch on Virginia Tech ARC (`tc-dgx007`, NVIDIA A100-SXM4-80GB).   
* **Gemma 3 4B IT and MedGemma 4B IT** (GGUF, Q4\_K\_M): the matched follow-up pair, served with LM Studio using an identical prompt and settings (temperature 0.7, top\_p 0.95, top\_k 40, 5 runs per case). 

**What is incomplete or known to be wrong:**

* The main comparison isn't matched. Gemma 3 27B and MedGemma 4B differ in size, prompt, decoding and inference software, so their accuracy gap can't be attributed to medical training.  
* The matched 4B comparison isn't in the poster. Gemma 3 4B vs MedGemma 4B was run (data in `03_Data`) but scored only by automatic keyword matching, which gave 22% vs 29% top-1 (McNemar p \= 0.19). These numbers aren't directly comparable with the poster's match/close/miss scoring.  
* Scoring is preliminary. It is automatic matching with hand-reviewed rules, and keyword matching misses correct answers written differently. Not every run has full two-rater scoring.  
* The memorization check is incomplete. The 5 rewritten cases (RW01–RW05) were not run for every model.  
* Extracted diagnoses can include extra text. The extractor saved whole `Top N` lines, explanations included. The analysis strips them, and earlier 4B results computed before this fix are superseded (see `06_Logs/Deviation Log.md`).  
* The study is narrow. It uses 100 cases from a single public source (MedQA-USMLE), one prompt, and small quantized local models. Public cases may have been seen in training.  
* **This study does not evaluate clinical use.**

**GitHub Repository Link:** [https\://github.com/Kunwoo03/Medical-LLM-Evaluation](https://github.com/Kunwoo03/Medical-LLM-Evaluation)

Who Did what: 

* Matyam Jadoon: Readme, File organization  
* Junwoo Seo: Readme, File Organization  
* Aryan Patil: Fetching files for the rater scoring and analysis  
* Kunwoo Kim: Finding and organizing necessary files for logs and models.  
* Yuqi Huang:  Finding and organizing necessary files for logs and models.