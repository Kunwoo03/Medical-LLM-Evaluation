# Research Deviations Log

This deviation log documents known differences in the research implementation and identifies details that require verification.

## Project Information

- **Project:** Medical LLM Evaluation
- **Semester:** Fall 2026
- **Research Focus:** Evaluation of medical LLMs in diagnostic accuracy, consistency, and reliability.

## 1. Research Design

| Research Component | Original Plan | Actual Implementation |
|---|---|---|
| Case Selection | Evaluate 100 clinical cases | 100 clinical cases were collected from MedQA and evaluated |
| Repeated Runs | Run each case 5 times | Five repetitions were specified for each case |
| Execution Order | Randomize case execution order | Randomized execution was requested for Gemini 3 Flash |
| Model Comparison | Compare general-purpose and medical-specific LLMs | Multiple models were evaluated under the study framework |
| Memorization Check | Compare original and paraphrased clinical cases | Paraphrased cases were included in the research design |

## 2. Technical and Implementation Changes

| Research Component | Deviation | Reason | Impact |
|---|---|---|---|
| Model Execution | Models were executed in different environments (ARC and API) | Different model access and infrastructure requirements | Execution environments and settings must be documented separately |
| Model Differences | Different models produced varying results in diagnostic accuracy and consistency. | Models differed in parameter size, architecture, and underlying capabilities. | Differences in model size and architecture may have influenced the evaluation results and should be considered when comparing model performance. |

## 3. Data Collection and Evaluation
- Data was collected with 5 runs on 100 questions in each model, resulting in 2000 data in total.
- Model responses, including failed or incomplete calls, were retained whenever they occur.
- Repeated runs should were identified using case IDs and run numbers.
- Any missing responses, reruns, or scoring changes were documented separately.


## 4. Known Limitations and Missing Records

- Med-gemma’s default setting caused the same result for all runs of the individual cases
- For the LLMs: The cases came from the public MedQA dataset. The models may have encountered these vignettes during training, which could inflate measured accuracy.
